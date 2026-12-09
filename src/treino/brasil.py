"""Treino e avaliação do modelo do cenário brasileiro, a partir dos mundos do gerador (decisão 0004).

O protocolo é o da decisão 0003 (RN-M08-v2 e RN-M09-v2), o mesmo do IBM, com o que muda nos mundos do gerador:

1. cada mundo de ``[brasil].mundos_treino`` é dividido no tempo: os ``dias_treino`` primeiros dias são o treino e
   o resto é a validação. Os atributos de cada mundo usam só o passado do próprio mundo;
2. o preparador é ajustado só no treino (RN-M10), na representação G2 (decisão 0004, item 3) e com o real como
   moeda base, porque os mundos só têm real;
3. os negativos do treino são subamostrados com peso; a validação fica com a distribuição original;
4. a separação por tentativa vale sempre: a configuração é escolhida pela AP de validação sem a continuação das
   tentativas iniciadas no treino, e o limiar é o de máximo F1 na validação;
5. o artefato vai para ``<pasta_artefatos>/brasil/``; o modelo do IBM não é tocado;
6. :func:`avaliar_brasil` mede o artefato congelado, uma vez, no período de avaliação (depois de ``dias_treino``)
   de mundos que não entraram no treino (``[brasil].mundos_avaliacao``).

Os mundos de confirmação (901 a 905 do gerador 0.3.0) nunca entram no treino. Eles só são gerados e medidos
depois do registro commitado (RN-M12), na etapa 3 da decisão 0004.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

from src.ml import cenarios as cn
from src.ml.ingestao import ErroDados
from src.ml.modelos import CabecaClassificacao, ModeloUnificado, grade_financeira
from src.ml.preparacao import (
    MINUTOS_DIA,
    REPRESENTACAO_G2,
    PreparadorFinanceiro,
    amostrar_treino_financeiro,
    atributos_financeiros,
    minuto_de,
    montar_pipeline_financeiro,
)
from src.treino.avaliacao import calibracao_binaria, limiar_max_f1, metricas_binarias, recall_por_grupo
from src.treino.experimentos import _agora, _log, _proba, _salvar_json
from src.treino.mundos import Mundo, ler_mundo
from src.treino.protocolo import continuacao_de_tentativa

# Mundos de confirmação da decisão 0004 (etapa 3), por versão do gerador: nunca entram no treino.
MUNDOS_DE_CONFIRMACAO: Dict[str, Tuple[int, ...]] = {"0.3.0": (901, 902, 903, 904, 905)}
AVISO = ("Pontuação de lavagem treinada em dados gerados pela própria equipe (sintéticos); não é fraude confirmada, "
         "nem probabilidade calibrada, nem modelo de um banco.")


def pasta_do_cenario(cfg: Dict[str, Any]) -> Path:
    """``<pasta_artefatos>/brasil/``: onde o modelo brasileiro treinado nesta máquina fica (RN-M11-v2)."""
    p = Path(cfg["geral"]["pasta_artefatos"]) / cn.CENARIOS[cn.BRASIL].subpasta
    p.mkdir(parents=True, exist_ok=True)
    return p


def _ler(pastas: Sequence[str], chave: str) -> List[Mundo]:
    if not pastas:
        raise ErroDados(f"Configure [brasil].{chave} no ml_config.local.toml com as pastas dos mundos gravados por "
                        "pesquisa/gerador_brasil/gerar_dados.py.")
    mundos = [ler_mundo(p) for p in pastas]
    if len({m.sha256 for m in mundos}) < len(mundos):
        raise ErroDados(f"[brasil].{chave} cita o mesmo mundo mais de uma vez.")
    return mundos


def _data(minuto: int) -> str:
    return pd.Timestamp(int(minuto) * 60, unit="s").strftime("%Y-%m-%d")


def _dias(minutos: np.ndarray) -> np.ndarray:
    return pd.to_datetime(np.asarray(minutos, dtype=np.int64) * 60, unit="s").strftime("%Y-%m-%d").to_numpy()


def _dividir(m: Mundo, dias_treino: int) -> Tuple[int, np.ndarray, np.ndarray]:
    corte = m.corte(dias_treino)
    minuto = m.trans["minuto"].to_numpy()
    return corte, np.flatnonzero(minuto < corte), np.flatnonzero(minuto >= corte)


def _periodos(m: Mundo, corte: int) -> Dict[str, str]:
    """Limites exclusivos, como os do IBM: o treino vai até antes de ``treino_ate``; a validação, de ``validacao_ate``."""
    fim = minuto_de(m.inicio) + m.dias * MINUTOS_DIA
    return {"inicio": m.inicio, "treino_ate": _data(corte), "validacao_ate": _data(fim)}


# ---------------------------------------------------------------------------
# Treino
# ---------------------------------------------------------------------------
def treinar_brasil(cfg: Dict[str, Any]) -> Dict[str, Any]:
    br = cfg["brasil"]
    semente, n_jobs = cfg["geral"]["semente"], cfg["geral"]["n_jobs"]
    pasta = pasta_do_cenario(cfg)
    mundos = _ler(br["mundos_treino"], "mundos_treino")
    for m in mundos:
        if m.semente in MUNDOS_DE_CONFIRMACAO.get(m.versao_gerador, ()):
            raise ErroDados(f"{m.nome}: o mundo {m.semente} do gerador {m.versao_gerador} é de confirmação "
                            "(decisão 0004) e não entra no treino.")
    versoes = sorted({m.versao_gerador for m in mundos})
    if len(versoes) > 1:
        raise ErroDados(f"Os mundos do treino são de versões diferentes do gerador ({', '.join(versoes)}).")
    dias = int(br["dias_treino"])
    partes = []
    for m in mundos:
        corte, idx_tr, idx_va = _dividir(m, dias)
        y = m.trans["rotulo"].to_numpy()
        if y[idx_tr].sum() == 0 or y[idx_va].sum() == 0:
            raise ErroDados(f"{m.nome}: sem transação de lavagem no treino ou na validação com dias_treino = {dias}.")
        partes.append((m, corte, idx_tr, idx_va))

    trans_treino = pd.concat([m.trans.iloc[idx_tr] for m, _, idx_tr, _ in partes], ignore_index=True)
    prep = PreparadorFinanceiro.ajustar(trans_treino, moeda_base=br["moeda_base"], representacao=REPRESENTACAO_G2)
    if prep.info_cambio["moedas_sem_taxa"]:
        _log(f"brasil: moedas sem taxa até {br['moeda_base']}: {prep.info_cambio['moedas_sem_taxa']} "
             "(os valores delas ficam ausentes, com indicador)")
    Xtr, ytr, pesos, Xva, yva, manter, formato_va = [], [], [], [], [], [], []
    for m, corte, idx_tr, idx_va in partes:
        y = m.trans["rotulo"].to_numpy()
        rel, w = amostrar_treino_financeiro(y[idx_tr], br["fracao_negativos_treino"], semente)
        amostra = idx_tr[rel]
        _log(f"brasil: {m.nome}: atributos point-in-time de {len(amostra) + len(idx_va):,} transações")
        X = atributos_financeiros(m.trans, np.concatenate([amostra, idx_va]), prep)
        Xtr.append(X.iloc[:len(amostra)])
        Xva.append(X.iloc[len(amostra):])
        ytr.append(y[amostra])
        pesos.append(w)
        yva.append(y[idx_va])
        manter.append(~continuacao_de_tentativa(idx_va, m.casados, corte))
        formato_va.append(m.trans["formato"].astype(str).to_numpy()[idx_va])
    Xtr_df, Xva_df = pd.concat(Xtr, ignore_index=True), pd.concat(Xva, ignore_index=True)
    ytr_a, pesos_a, yva_a = np.concatenate(ytr), np.concatenate(pesos), np.concatenate(yva)
    manter_a, formato_a = np.concatenate(manter), np.concatenate(formato_va)
    prep.colunas = list(Xtr_df.columns)
    prep.registrar_quantis(Xtr_df)
    if yva_a[manter_a].sum() == 0:
        raise ErroDados("Sem positivos na validação depois de excluir a continuação de tentativas do treino.")
    separacao = {"linhas_excluidas": int((~manter_a).sum()), "positivos_excluidos": int(yva_a[~manter_a].sum()),
                 "positivos_restantes": int(yva_a[manter_a].sum())}
    _log(f"brasil: separação por tentativa na validação: {separacao}")

    def ap_sem(score: np.ndarray) -> float:
        return float(average_precision_score(yva_a[manter_a], score[manter_a]))

    resultados: List[Dict[str, Any]] = []
    base_va = np.full(len(yva_a), prep.taxa_base)
    resultados.append({"nome": "prevalencia", "familia": "baseline", "params": {}, "validacao": {
        "average_precision": float(average_precision_score(yva_a, base_va)),
        "average_precision_sem_continuacao": ap_sem(base_va)}})
    score_fmt = pd.Series(formato_a).map(prep.taxa_formato).fillna(prep.taxa_base).to_numpy()
    lim_fmt = limiar_max_f1(yva_a, score_fmt)
    resultados.append({"nome": "taxa_do_formato", "familia": "baseline", "params": {}, "validacao": {
        "average_precision": float(average_precision_score(yva_a, score_fmt)),
        "average_precision_sem_continuacao": ap_sem(score_fmt),
        **{f"{k}_no_limiar": v for k, v in lim_fmt.items()}}})
    melhor = None
    for cand in grade_financeira(br["grade"], semente, n_jobs):
        t0 = time.perf_counter()
        pipe = montar_pipeline_financeiro(cand.fabrica(), cand.linear)
        pipe.fit(Xtr_df, ytr_a, modelo__sample_weight=pesos_a)
        s_va = _proba(pipe, Xva_df, [0, 1], br["tamanho_lote_previsao"])[:, 1]
        lim = limiar_max_f1(yva_a, s_va)
        m = {"average_precision": float(average_precision_score(yva_a, s_va)),
             "average_precision_sem_continuacao": ap_sem(s_va),
             **{f"{k}_no_limiar": v for k, v in lim.items()}, "segundos": round(time.perf_counter() - t0, 1)}
        resultados.append({"nome": cand.nome, "familia": cand.familia, "params": cand.params, "validacao": m})
        _log(f"brasil: {cand.nome} AP val={m['average_precision']:.4f}, "
             f"sem continuação={m['average_precision_sem_continuacao']:.4f} ({m['segundos']} s)")
        if melhor is None or m["average_precision_sem_continuacao"] > melhor[0]["average_precision_sem_continuacao"]:
            melhor = (m, cand, pipe, lim)
    med, cand, pipe, lim = melhor

    resumos = []
    for m, corte, idx_tr, idx_va in partes:
        y = m.trans["rotulo"].to_numpy()
        resumos.append({**m.resumo(), **_periodos(m, corte), "treino": [int(len(idx_tr)), int(y[idx_tr].sum())],
                        "validacao": [int(len(idx_va)), int(y[idx_va].sum())]})
    periodos = {tuple(_periodos(m, corte).items()) for m, corte, _, _ in partes}
    limites = dict(next(iter(periodos))) if len(periodos) == 1 else None
    sementes = ", ".join(str(m.semente) for m in mundos)
    versao = f"lavagem-brasil-{_agora()}"
    cab = CabecaClassificacao(
        "lavagem", pipe, [0, 1], prep.colunas, cand.familia, cand.params, lim["limiar"],
        metadados={
            "versao": versao, "cenario": cn.BRASIL,
            "fonte": (f"dados gerados pela própria equipe (gerador brasileiro {versoes[0]}, "
                      f"{'mundo' if len(mundos) == 1 else 'mundos'} {sementes}; sintéticos); alvo = rotulo"),
            "mundos": resumos, "dias_treino": dias, "moeda_base": br["moeda_base"],
            "sha256": mundos[0].sha256 if len(mundos) == 1 else None,
            "sha256_mundos": [m.sha256 for m in mundos],
            "treinado_ate": limites["treino_ate"] if limites else None,
            "limites": limites,
            "criterio_selecao": ("maior average precision na validação sem a continuação de tentativas iniciadas "
                                 "no treino (decisão 0003)"),
            "criterio_limiar": "maior F1 da classe lavagem na validação (sem custos fornecidos)",
            "limiar_validacao": lim, "ap_validacao": med["average_precision"],
            "separar_por_tentativa": True,
            "ap_validacao_sem_continuacao": med["average_precision_sem_continuacao"],
            "continuacao_validacao": separacao,
            "fracao_negativos_treino": br["fracao_negativos_treino"],
            "n_treino_ajuste": int(len(ytr_a)), "positivos_treino": int(ytr_a.sum()),
            "n_treino_periodo": int(sum(len(idx_tr) for _, _, idx_tr, _ in partes)),
            "semente": semente, "grade": br["grade"],
            "limiar_baseline_formato": lim_fmt["limiar"],
            "aviso": AVISO,
        },
    )
    modelo = ModeloUnificado.carregar_ou_novo(pasta)
    modelo.registrar("lavagem", cab, "financeiro", prep)
    modelo.salvar(pasta)
    rel = {
        "tarefa": "lavagem", "cenario": cn.BRASIL, "versao": versao,
        "escolhido": {"nome": cand.nome, "familia": cand.familia, "params": cand.params},
        "limiar": lim, "grade_validacao": resultados, "atributos": prep.colunas,
        "representacao": prep.representacao, "cambio": prep.cambio, "info_cambio": prep.info_cambio,
        "mundos": resumos, "dias_treino": dias, "separacao_por_tentativa": separacao,
    }
    _salvar_json(rel, pasta / "resultados" / "treino_lavagem.json")
    _log(f"brasil: escolhido {cand.nome}; limiar {lim['limiar']:.4f}; modelo em {pasta}")
    return rel


# ---------------------------------------------------------------------------
# Avaliação (uma vez, com o artefato congelado, em mundos que não entraram no treino)
# ---------------------------------------------------------------------------
def avaliar_brasil(cfg: Dict[str, Any]) -> Dict[str, Any]:
    pasta = pasta_do_cenario(cfg)
    modelo = ModeloUnificado.carregar(pasta)
    cab = modelo.cabeca("lavagem")
    prep: PreparadorFinanceiro = modelo.codificadores["financeiro"]
    md = cab.metadados or {}
    if md.get("cenario") != cn.BRASIL:
        raise ErroDados(f"O modelo em {pasta} não foi treinado por `treinar --cenario brasil`.")
    mundos = _ler(cfg["brasil"]["mundos_avaliacao"], "mundos_avaliacao")
    do_treino = set(md.get("sha256_mundos") or [])
    for m in mundos:
        if m.sha256 in do_treino:
            raise ErroDados(f"{m.nome} entrou no treino deste modelo; a avaliação usa mundos que não entraram.")
    dias = int(md["dias_treino"])  # o período de avaliação de cada mundo é o do procedimento congelado
    y_l, s_l, dia_l, manter_l, fmt_l, tipo_l, por_mundo, resumos = [], [], [], [], [], [], {}, []
    for m in mundos:
        corte, _, idx_av = _dividir(m, dias)
        X = atributos_financeiros(m.trans, idx_av, prep)
        s = cab.probabilidades(X[prep.colunas])[:, 1]
        y = m.trans["rotulo"].to_numpy()[idx_av]
        manter = ~continuacao_de_tentativa(idx_av, m.casados, corte)
        tipo = (pd.Series(m.casados.drop_duplicates("id_transacao").set_index("id_transacao")["tipo_padrao"])
                .reindex(idx_av).fillna("sem_padrao").to_numpy())
        dia = np.char.add(f"{m.nome}|", _dias(m.trans["minuto"].to_numpy()[idx_av]).astype(str))
        por_mundo[m.nome] = {
            "n": int(len(y)), "positivos": int(y.sum()),
            "average_precision": float(average_precision_score(y, s)) if y.sum() else None,
            "average_precision_sem_continuacao": (float(average_precision_score(y[manter], s[manter]))
                                                  if y[manter].sum() else None)}
        resumos.append({**m.resumo(), "avaliacao_a_partir_de": _data(corte)})
        _log(f"brasil: {m.nome}: AP={por_mundo[m.nome]['average_precision']}, "
             f"sem continuação={por_mundo[m.nome]['average_precision_sem_continuacao']}")
        for lista, v in ((y_l, y), (s_l, s), (dia_l, dia), (manter_l, manter),
                         (fmt_l, m.trans["formato"].astype(str).to_numpy()[idx_av]), (tipo_l, tipo)):
            lista.append(v)
    y, s, dia, manter = (np.concatenate(v) for v in (y_l, s_l, dia_l, manter_l))
    formato, tipo = np.concatenate(fmt_l), np.concatenate(tipo_l)
    alerta = s >= cab.limiar_alerta
    s_fmt = pd.Series(formato).map(prep.taxa_formato).fillna(prep.taxa_base).to_numpy()
    pos = y == 1
    teste: Dict[str, Any] = {
        "modelo": metricas_binarias(y, s, cab.limiar_alerta, dia),
        "modelo_sem_continuacao": metricas_binarias(y[manter], s[manter], cab.limiar_alerta, dia[manter]),
        "baseline_prevalencia": metricas_binarias(y, np.full(len(y), prep.taxa_base), prep.taxa_base),
        "baseline_formato": metricas_binarias(y, s_fmt, md["limiar_baseline_formato"], dia),
        "calibracao": calibracao_binaria(y, s),
        "padroes": {"recall_por_tipo": recall_por_grupo(pd.Series(tipo[pos]), pd.Series(alerta[pos])),
                    "recall_por_formato": recall_por_grupo(pd.Series(formato[pos]), pd.Series(alerta[pos]))},
        "separacao_por_tentativa": {"linhas_excluidas": int((~manter).sum()),
                                    "positivos_excluidos": int(y[~manter].sum()),
                                    "positivos_restantes": int(y[manter].sum())},
        "mundos": resumos,
    }
    resultado = {"tarefa": "lavagem", "cenario": cn.BRASIL, "versao": md.get("versao"),
                 "escolhido": {"familia": cab.familia, "params": cab.params, "limiar_alerta": cab.limiar_alerta},
                 "teste": teste, "por_mundo": por_mundo}
    _salvar_json(resultado, pasta / "resultados" / "avaliacao_lavagem.json")
    _log(f"brasil: avaliação em {len(mundos)} mundo(s): AP={teste['modelo']['average_precision']}, "
         f"sem continuação={teste['modelo_sem_continuacao']['average_precision']}")
    return resultado
