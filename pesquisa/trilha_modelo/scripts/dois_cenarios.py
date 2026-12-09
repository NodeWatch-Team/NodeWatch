"""Estudo dos dois cenários: um mesmo modelo serve ao IBM AML e ao cenário brasileiro?

O plano está em ``pesquisa/trilha_modelo/DOIS_CENARIOS_REGISTRO.md``, commitado antes da execução. O script:

1. confere o SHA-256 do HI-Small e do LI-Small, lê os dois e descarta tudo a partir de 09/09/2022;
2. confere as contagens do HI-Small e para se alguma não bater;
3. gera os mundos 101 e 102 do gerador brasileiro (versão 0.1.0, 56 dias, 80 tentativas);
4. troca o formato pela categoria e calcula os atributos com o câmbio do treino do HI-Small (G1 e G2);
5. treina IBM-G1, IBM-G2, BR-G2 e JUNTOS-G2 com as 5 sementes do protocolo;
6. mede cada modelo nos quatro conjuntos de avaliação e aplica a regra de leitura do registro.

Uso::

    python pesquisa/trilha_modelo/scripts/dois_cenarios.py --dados D:/RepositorioND/Datasets

Grava ``pesquisa/trilha_modelo/resultados/dois_cenarios.json`` (versionado) e os scores em
``artefatos_ml/trilha_modelo/dois_cenarios/`` (ignorado pelo Git).
"""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import platform
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

RAIZ = Path(__file__).resolve().parents[3]
for caminho in (RAIZ, RAIZ / "pesquisa" / "gerador_brasil"):
    if str(caminho) not in sys.path:
        sys.path.insert(0, str(caminho))

import sklearn  # noqa: E402

import gerar_dados as gerador  # noqa: E402
from src.ml.config import PADRAO  # noqa: E402
from src.ml.ingestao import casar_padroes, ler_hismall, ler_padroes  # noqa: E402
from src.ml.modelos import recriar_estimador  # noqa: E402
from src.ml.preparacao import (  # noqa: E402
    MINUTOS_DIA,
    PreparadorFinanceiro,
    amostrar_treino_financeiro,
    atributos_financeiros,
    estimar_cambio,
    minuto_de,
    montar_pipeline_financeiro,
)
from src.treino.avaliacao import limiar_max_f1, metricas_binarias, recall_por_grupo  # noqa: E402
from src.treino.protocolo import (  # noqa: E402
    SEMENTES_PROTOCOLO,
    blocos_de_tempo,
    bootstrap_pareado_ap,
    continuacao_de_tentativa,
    criterio_de_ganho,
    diferenca_das_medias,
    intervalo_95,
    minutos_por_bloco,
    resumo_entre_sementes,
)

REGISTRO = RAIZ / "pesquisa" / "trilha_modelo" / "DOIS_CENARIOS_REGISTRO.md"
RESULTADO = RAIZ / "pesquisa" / "trilha_modelo" / "resultados" / "dois_cenarios.json"
TRABALHO = RAIZ / "artefatos_ml" / "trilha_modelo" / "dois_cenarios"

FAMILIA = "random_forest"
PARAMS = {"n_estimators": 100, "min_samples_leaf": 50, "max_samples": 0.5}
FRACAO_NEGATIVOS = PADRAO["financeiro"]["fracao_negativos_treino"]
N_JOBS = 4
KS = (50, 100, 500, 1000)

IBM_INICIO, IBM_TREINO_ATE, IBM_CORTE = "2022-09-01", "2022-09-07", "2022-09-09"
ESPERADO_HI = {"linhas_arquivo": 5_078_345, "treino": (3_248_921, 2_530), "validacao": (965_524, 1_036)}
SHA256 = {
    "HI-Small/Dataset/HI-Small_Trans.csv": "b19d39f515523373f991b689c07e11e7b0b95c17a2c27a87d91584ae16c5b040",
    "HI-Small/Rotulos/HI-Small_Patterns.txt": "2c546b5ce6009e73851f0139af053cf845f08bf92f3bc82fe1eb937dec2ef39b",
    "LI-Small/Dataset/LI-Small_Trans.csv": "f7a9940339c78b5d1476071505b5867c0f5319640b9c4279d13f531bf965319d",
    "LI-Small/Rotulos/LI-Small_Patterns.txt": "734c15b7ff4be1a04a3529bd1524b92c1e8b62289d3ce4881423596ee47a208f",
}
MUNDOS_BR = {"br101": 101, "br102": 102}
VERSAO_GERADOR = "0.1.0"  # a do registro; a 0.2.0 gera outros mundos (repita no commit 7e50fde)
PARAMETROS_MUNDO = {"dias": 56, "tentativas": 80}
DIAS_TREINO_BR = 35
FAIXA_M0_AP_VALIDACAO = (0.4719, 0.4983)

# Seção 3 do registro: formato de pagamento -> categoria comum aos dois cenários.
CATEGORIAS = {
    "ACH": "transferencia_varejo", "PIX": "transferencia_varejo",
    "Wire": "transferencia_alto_valor", "TED": "transferencia_alto_valor",
    "Cheque": "documento_de_pagamento", "Boleto": "documento_de_pagamento",
    "Credit Card": "cartao", "Cartão": "cartao",
    "Cash": "especie", "Espécie": "especie",
    "Bitcoin": "cripto",
    "Reinvestment": "reinvestimento",
}
LISTA_CATEGORIAS = sorted(set(CATEGORIAS.values()))
MODELOS = ("IBM-G1", "IBM-G2", "BR-G2", "JUNTOS-G2")
_EPOCA = pd.Timestamp("1970-01-01")


def _log(msg: str) -> None:
    print(f"[{datetime.now():%H:%M:%S}] {msg}", flush=True)


def _sha256(caminho: Path) -> str:
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 22), b""):
            h.update(bloco)
    return h.hexdigest()


def _commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=RAIZ, capture_output=True, text=True,
                              check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "desconhecido"


class Parada(RuntimeError):
    """Conferência do registro que falhou: o estudo para sem treinar."""


# ---------------------------------------------------------------------------
# Conjuntos
# ---------------------------------------------------------------------------
@dataclasses.dataclass
class Conjunto:
    """Transações de um mundo no formato interno, com o período de treino e o de avaliação."""

    nome: str
    cenario: str                 # "ibm" ou "brasil"
    trans: pd.DataFrame          # formato interno de DadosHISmall.trans, com ``formato`` original
    casados: pd.DataFrame        # tentativa, minuto, id_transacao, tipo_padrao
    idx_treino: np.ndarray
    idx_avaliacao: np.ndarray
    inicio_avaliacao: int        # minuto em que começa a avaliação (para a continuação)
    contagens: Dict[str, Any] = dataclasses.field(default_factory=dict)


def categorizar(formato: pd.Series) -> pd.Series:
    """Categoria comum aos dois cenários; formato fora da tabela do registro é erro."""
    texto = formato.astype(str)
    desconhecidos = sorted(set(texto.unique()) - set(CATEGORIAS))
    if desconhecidos:
        raise Parada(f"formatos sem categoria no registro: {desconhecidos}")
    return texto.map(CATEGORIAS)


def _contar(y: np.ndarray, idx: np.ndarray) -> Tuple[int, int]:
    return int(len(idx)), int(y[idx].sum())


def ler_ibm(pasta: Path, prefixo: str, conferir_contagens: bool) -> Conjunto:
    arq_trans = pasta / prefixo / "Dataset" / f"{prefixo}_Trans.csv"
    arq_padroes = pasta / prefixo / "Rotulos" / f"{prefixo}_Patterns.txt"
    for arq in (arq_trans, arq_padroes):
        chave = arq.relative_to(pasta).as_posix()
        if _sha256(arq) != SHA256[chave]:
            raise Parada(f"SHA-256 de {chave} não confere com o registro")
    _log(f"{prefixo}: lendo")
    dados = ler_hismall(arq_trans)
    linhas = len(dados.trans)
    corte = minuto_de(IBM_CORTE)
    t = dados.trans[dados.trans["minuto"].to_numpy() < corte].reset_index(drop=True)
    dados = dataclasses.replace(dados, trans=t)
    minuto = t["minuto"].to_numpy()
    y = t["rotulo"].to_numpy()
    idx_tr = np.flatnonzero((minuto >= minuto_de(IBM_INICIO)) & (minuto < minuto_de(IBM_TREINO_ATE)))
    idx_av = np.flatnonzero(minuto >= minuto_de(IBM_TREINO_ATE))
    contagens = {"linhas_arquivo": linhas, "treino": _contar(y, idx_tr), "validacao": _contar(y, idx_av),
                 "fora_do_periodo": int(len(t) - len(idx_tr) - len(idx_av))}
    if conferir_contagens:
        for chave, valor in ESPERADO_HI.items():
            if tuple(np.atleast_1d(contagens[chave])) != tuple(np.atleast_1d(valor)):
                raise Parada(f"{prefixo}: contagem {chave} = {contagens[chave]}, registro diz {valor}")
    padroes = ler_padroes(arq_padroes)
    padroes = padroes[padroes["minuto"].to_numpy() < corte]
    casados = casar_padroes(dados, padroes).dropna(subset=["id_transacao"])
    casados["id_transacao"] = casados["id_transacao"].astype(np.int64)
    _log(f"{prefixo}: {contagens}")
    return Conjunto(prefixo, "ibm", t, casados[["tentativa", "minuto", "id_transacao", "tipo_padrao"]],
                    idx_tr, idx_av, minuto_de(IBM_TREINO_ATE), contagens)


def mundo_brasileiro(semente: int, nome: str, parametros: Optional[Dict[str, Any]] = None,
                     dias_treino: int = DIAS_TREINO_BR) -> Conjunto:
    """Gera um mundo do gerador brasileiro e o converte para o formato interno."""
    p = gerador.Parametros(**{**PARAMETROS_MUNDO, **(parametros or {}), "semente": semente})
    dados = gerador.gerar(p)
    tr, pad = dados["transacoes"], dados["padroes"]
    ts = pd.to_datetime(tr["timestamp"], format="%Y/%m/%d %H:%M")
    minuto = ((ts - _EPOCA) // pd.Timedelta(minutes=1)).to_numpy(dtype=np.int64)
    origem = tr["banco_origem"].astype(str) + "-" + tr["conta_origem"].astype(str)
    destino = tr["banco_destino"].astype(str) + "-" + tr["conta_destino"].astype(str)
    codigos, _ = pd.factorize(pd.concat([origem, destino], ignore_index=True))
    n = len(tr)
    trans = pd.DataFrame({
        "id_transacao": np.arange(n, dtype=np.int64),
        "minuto": minuto,
        "banco_origem": tr["banco_origem"].to_numpy(dtype=np.int32),
        "conta_origem": codigos[:n].astype(np.int32),
        "banco_destino": tr["banco_destino"].to_numpy(dtype=np.int32),
        "conta_destino": codigos[n:].astype(np.int32),
        "valor_recebido": tr["valor_recebido"].to_numpy(dtype=np.float64),
        "moeda_recebimento": pd.Categorical(tr["moeda_recebimento"]),
        "valor_pago": tr["valor_pago"].to_numpy(dtype=np.float64),
        "moeda_pagamento": pd.Categorical(tr["moeda_pagamento"]),
        "formato": pd.Categorical(tr["formato"]),
        "rotulo": tr["rotulo"].to_numpy(dtype=np.int8),
    })
    posicao = pd.Series(np.arange(n), index=tr["id_transacao"].to_numpy())
    ids = posicao.reindex(pad["id_transacao"].to_numpy()).to_numpy(dtype=np.int64)
    casados = pd.DataFrame({"tentativa": pad["tentativa"].to_numpy(), "minuto": minuto[ids],
                            "id_transacao": ids, "tipo_padrao": pad["tipologia"].to_numpy()})
    inicio = minuto_de(p.inicio)
    corte = inicio + dias_treino * MINUTOS_DIA
    idx_tr = np.flatnonzero(minuto < corte)
    idx_av = np.flatnonzero(minuto >= corte)
    y = trans["rotulo"].to_numpy()
    contagens = {"semente": semente, "versao_gerador": gerador.VERSAO, "parametros": dataclasses.asdict(p),
                 "linhas": n, "treino": _contar(y, idx_tr), "avaliacao": _contar(y, idx_av),
                 "sha256_transacoes": hashlib.sha256(tr.to_csv(index=False).encode("utf-8")).hexdigest()}
    _log(f"{nome}: {contagens['linhas']} transações, treino {contagens['treino']}, avaliação {contagens['avaliacao']}")
    return Conjunto(nome, "brasil", trans, casados, idx_tr, idx_av, corte, contagens)


# ---------------------------------------------------------------------------
# Atributos (seção 3 do registro)
# ---------------------------------------------------------------------------
def preparador_comum(hi: Conjunto) -> PreparadorFinanceiro:
    """Câmbio do treino do HI-Small, categorias fixas e as moedas do treino do HI-Small."""
    tr = hi.trans.iloc[hi.idx_treino]
    cambio, info = estimar_cambio(tr)
    if not np.isfinite(cambio.get(gerador.MOEDA, np.nan)):
        raise Parada("o câmbio do treino do HI-Small não tem taxa para o real")
    moedas = sorted(tr["moeda_pagamento"].astype(str).unique())
    return PreparadorFinanceiro(cambio, info, list(LISTA_CATEGORIAS), moedas, {}, float("nan"))


def atributos(conj: Conjunto, idx: np.ndarray, prep: PreparadorFinanceiro) -> pd.DataFrame:
    """Representação G1 (com as moedas). G2 é G1 sem as colunas de identidade da moeda."""
    t = conj.trans.assign(formato=categorizar(conj.trans["formato"]))
    return atributos_financeiros(t, idx, prep)


def colunas_g2(colunas: Sequence[str], moedas: Sequence[str]) -> List[str]:
    """Tira só as colunas ``moeda_<nome>`` das moedas do treino; ``moeda_diferente`` fica (Emenda 1)."""
    fora = {f"moeda_{m}" for m in moedas}
    return [c for c in colunas if c not in fora]


# ---------------------------------------------------------------------------
# Treino
# ---------------------------------------------------------------------------
def _amostra(y: np.ndarray, semente: int) -> Tuple[np.ndarray, np.ndarray]:
    return amostrar_treino_financeiro(y, FRACAO_NEGATIVOS, semente)


def amostras_com_peso(partes: Sequence[Tuple[pd.DataFrame, np.ndarray]],
                      semente: int) -> Tuple[pd.DataFrame, np.ndarray, np.ndarray]:
    """Amostra de cada parte (cenário); com mais de uma, cada parte soma o mesmo peso total."""
    blocos_x, blocos_y, blocos_w = [], [], []
    for X, y in partes:
        idx, pesos = _amostra(y, semente)
        blocos_x.append(X.iloc[idx])
        blocos_y.append(y[idx])
        blocos_w.append(pesos)
    if len(partes) > 1:
        alvo = blocos_w[0].sum()
        blocos_w = [w * (alvo / w.sum()) for w in blocos_w]
    return pd.concat(blocos_x, ignore_index=True), np.concatenate(blocos_y), np.concatenate(blocos_w)


def treinar(partes: Sequence[Tuple[pd.DataFrame, np.ndarray]], semente: int) -> Any:
    X, y, w = amostras_com_peso(partes, semente)
    pipe = montar_pipeline_financeiro(recriar_estimador(FAMILIA, PARAMS, semente, N_JOBS), linear=False)
    pipe.fit(X, y, modelo__sample_weight=w)
    return pipe


def pontuar(pipe: Any, X: pd.DataFrame, lote: int = 250_000) -> np.ndarray:
    col = list(pipe.classes_).index(1)
    return np.concatenate([pipe.predict_proba(X.iloc[i:i + lote])[:, col] for i in range(0, len(X), lote)])


# ---------------------------------------------------------------------------
# Medidas (seção 5 do registro)
# ---------------------------------------------------------------------------
@dataclasses.dataclass
class Avaliacao:
    """O que é preciso de um conjunto de avaliação para medir qualquer modelo."""

    nome: str
    y: np.ndarray
    minuto: np.ndarray
    dia: np.ndarray
    continuacao: np.ndarray
    grupos: Dict[str, pd.Series]
    categoria: np.ndarray


def preparar_avaliacao(conj: Conjunto) -> Avaliacao:
    idx = conj.idx_avaliacao
    t = conj.trans
    y = t["rotulo"].to_numpy()[idx].astype(int)
    minuto = t["minuto"].to_numpy()[idx]
    ids = t["id_transacao"].to_numpy()[idx]
    cont = continuacao_de_tentativa(ids, conj.casados, conj.inicio_avaliacao)
    tipo = conj.casados.drop_duplicates("id_transacao").set_index("id_transacao")["tipo_padrao"]
    pos = y == 1
    tipologia = pd.Series(tipo.reindex(ids[pos]).to_numpy()).fillna("sem_padrao")
    inicio = np.where(tipologia == "sem_padrao", "sem_padrao",
                      np.where(cont[pos], "iniciada_no_treino", "iniciada_na_avaliacao"))
    grupos = {"formato": pd.Series(t["formato"].astype(str).to_numpy()[idx][pos]),
              "tipologia": tipologia, "inicio_da_tentativa": pd.Series(inicio)}
    dia = pd.to_datetime(minuto // MINUTOS_DIA, unit="D").strftime("%Y-%m-%d").to_numpy()
    return Avaliacao(conj.nome, y, minuto, dia, cont, grupos,
                     categorizar(t["formato"].iloc[idx]).to_numpy())


def _sem_curva(m: Dict[str, Any]) -> Dict[str, Any]:
    saida = {k: v for k, v in m.items() if k not in ("curva_pr_resumida", "por_dia_topk")}
    if "por_dia_topk" in m:
        dias = list(m["por_dia_topk"].values())
        saida["topk_media_dos_dias"] = {
            chave: float(np.nanmean([d[chave] for d in dias if d[chave] is not None]))
            for chave in dias[0] if "@" in chave}
    return saida


def medir(av: Avaliacao, score: np.ndarray, limiar: float) -> Dict[str, Any]:
    manter = ~av.continuacao
    r: Dict[str, Any] = {
        "ap_sem_continuacao": float(average_precision_score(av.y[manter], score[manter])),
        "ap": float(average_precision_score(av.y, score)),
        "limiar": float(limiar),
        "no_limiar": _sem_curva(metricas_binarias(av.y, score, limiar, av.dia, KS)),
        "no_limiar_sem_continuacao": _sem_curva(metricas_binarias(av.y[manter], score[manter], limiar)),
    }
    alerta = pd.Series(score[av.y == 1] >= limiar)
    r["recall_por_grupo"] = {nome: recall_por_grupo(g, alerta) for nome, g in av.grupos.items()}
    return r


def taxa_da_categoria(conj: Conjunto) -> Tuple[Dict[str, float], float]:
    t = conj.trans.iloc[conj.idx_treino]
    cat = categorizar(t["formato"])
    taxa = t["rotulo"].groupby(cat.to_numpy()).mean()
    return {k: float(v) for k, v in taxa.items()}, float(t["rotulo"].mean())


# ---------------------------------------------------------------------------
# Execução
# ---------------------------------------------------------------------------
def executar(hi: Conjunto, li: Conjunto, br_treino: Conjunto, br_outro: Conjunto,
             sementes: Sequence[int] = SEMENTES_PROTOCOLO, reamostras: int = 200,
             faixa_m0: Tuple[float, float] = FAIXA_M0_AP_VALIDACAO) -> Tuple[Dict[str, Any], Dict[str, np.ndarray]]:
    """Treina os 4 modelos com cada semente, mede nos 4 conjuntos e aplica a seção 6 do registro."""
    tempos: Dict[str, float] = {}
    t0 = time.perf_counter()
    prep = preparador_comum(hi)
    X_hi_tr = atributos(hi, hi.idx_treino, prep)
    g1 = list(X_hi_tr.columns)
    g2 = colunas_g2(g1, prep.moedas)
    X_br_tr = atributos(br_treino, br_treino.idx_treino, prep)[g1]
    avaliacoes = {c.nome: (preparar_avaliacao(c), atributos(c, c.idx_avaliacao, prep)[g1])
                  for c in (hi, li, br_treino, br_outro)}
    tempos["atributos_s"] = round(time.perf_counter() - t0, 1)
    _log(f"atributos: G1 com {len(g1)} colunas, G2 com {len(g2)} ({tempos['atributos_s']} s)")
    y_hi_tr = hi.trans["rotulo"].to_numpy()[hi.idx_treino].astype(int)
    y_br_tr = br_treino.trans["rotulo"].to_numpy()[br_treino.idx_treino].astype(int)
    av_hi, X_hi_av = avaliacoes[hi.nome]
    av_br, X_br_av = avaliacoes[br_treino.nome]

    X_hi_tr_g2, X_br_tr_g2 = X_hi_tr[g2], X_br_tr[g2]
    receitas = {
        "IBM-G1": ([(X_hi_tr, y_hi_tr)], g1),
        "IBM-G2": ([(X_hi_tr_g2, y_hi_tr)], g2),
        "BR-G2": ([(X_br_tr_g2, y_br_tr)], g2),
        "JUNTOS-G2": ([(X_hi_tr_g2, y_hi_tr), (X_br_tr_g2, y_br_tr)], g2),
    }
    scores: Dict[str, np.ndarray] = {}
    medidas: Dict[str, Dict[str, Dict[str, Any]]] = {m: {} for m in MODELOS}
    t0 = time.perf_counter()
    for modelo, (partes, colunas) in receitas.items():
        for semente in sementes:
            t1 = time.perf_counter()
            pipe = treinar(partes, semente)
            s = {nome: pontuar(pipe, X[colunas]) for nome, (_, X) in avaliacoes.items()}
            if modelo.startswith("IBM"):
                limiar = limiar_max_f1(av_hi.y, s[hi.nome])["limiar"]
            elif modelo.startswith("BR"):
                limiar = limiar_max_f1(av_br.y, s[br_treino.nome])["limiar"]
            else:
                limiar = limiar_max_f1(np.concatenate([av_hi.y, av_br.y]),
                                       np.concatenate([s[hi.nome], s[br_treino.nome]]))["limiar"]
            chave = f"{modelo}/{semente}"
            medidas[modelo][str(semente)] = {nome: medir(avaliacoes[nome][0], v, limiar) for nome, v in s.items()}
            for nome, v in s.items():
                scores[f"{nome}|{chave}"] = v
            _log(f"{chave}: AP sem continuação " + ", ".join(
                f"{n}={medidas[modelo][str(semente)][n]['ap_sem_continuacao']:.4f}" for n in avaliacoes)
                + f" ({time.perf_counter() - t1:.0f} s)")
    tempos["treino_e_medida_s"] = round(time.perf_counter() - t0, 1)

    baselines = {}
    for origem in (hi, br_treino):
        taxa, base = taxa_da_categoria(origem)
        baselines[f"taxa_da_categoria_{origem.nome}"] = {
            nome: {"ap_sem_continuacao": float(average_precision_score(
                av.y[~av.continuacao], pd.Series(av.categoria[~av.continuacao]).map(taxa).fillna(base).to_numpy())),
                   "prevalencia_sem_continuacao": float(av.y[~av.continuacao].mean())}
            for nome, (av, _) in avaliacoes.items()}

    t0 = time.perf_counter()
    boot: Dict[str, Dict[str, np.ndarray]] = {}
    for nome, (av, _) in avaliacoes.items():
        manter = ~av.continuacao
        minuto = av.minuto[manter]
        blocos = blocos_de_tempo(minuto, minutos_por_bloco(minuto))
        boot[nome] = bootstrap_pareado_ap(
            av.y[manter], {k.split("|", 1)[1]: v[manter] for k, v in scores.items() if k.startswith(nome + "|")},
            blocos, reamostras=reamostras)
        _log(f"bootstrap {nome}: {len(blocos)} blocos")
    tempos["bootstrap_s"] = round(time.perf_counter() - t0, 1)

    def nomes(modelo: str) -> List[str]:
        return [f"{modelo}/{s}" for s in sementes]

    def ap_sc(modelo: str, conjunto: str) -> List[float]:
        return [medidas[modelo][str(s)][conjunto]["ap_sem_continuacao"] for s in sementes]

    def ganha(a: str, b: str, conjunto: str) -> Dict[str, Any]:
        return criterio_de_ganho(ap_sc(a, conjunto), ap_sc(b, conjunto),
                                 diferenca_das_medias(boot[conjunto], nomes(a), nomes(b)))

    variacao = {}
    for modelo in MODELOS:
        variacao[modelo] = {}
        for nome in avaliacoes:
            por_semente = [medidas[modelo][str(s)][nome] for s in sementes]
            media_boot = np.mean([boot[nome][n] for n in nomes(modelo)], axis=0)
            variacao[modelo][nome] = {
                "ap_sem_continuacao": resumo_entre_sementes([m["ap_sem_continuacao"] for m in por_semente]),
                "ap_sem_continuacao_ic95_da_media": intervalo_95(media_boot),
                "ap": resumo_entre_sementes([m["ap"] for m in por_semente]),
                "precisao_no_limiar": resumo_entre_sementes([m["no_limiar"]["precisao"] for m in por_semente]),
                "recall_no_limiar": resumo_entre_sementes([m["no_limiar"]["recall"] for m in por_semente]),
                "alertas_no_limiar": resumo_entre_sementes(
                    [m["no_limiar"]["verdadeiros_positivos"] + m["no_limiar"]["falsos_positivos"] for m in por_semente]),
            }

    ap_g1_hi = float(np.mean([medidas["IBM-G1"][str(s)][hi.nome]["ap"] for s in sementes]))
    leitura = {
        "0_conferencia": {"media_ap_validacao_ibm_g1": ap_g1_hi, "faixa_m0": list(faixa_m0),
                          "dentro_da_faixa_m0": bool(faixa_m0[0] <= ap_g1_hi <= faixa_m0[1])},
        "1_custo_da_moeda": {"ibm_g1_ganha_de_ibm_g2": ganha("IBM-G1", "IBM-G2", hi.nome)},
        "2_transferencia": {
            "br_g2_ganha_de_ibm_g2_no_brasil": ganha("BR-G2", "IBM-G2", br_treino.nome),
            "ibm_g2_ganha_de_br_g2_no_ibm": ganha("IBM-G2", "BR-G2", hi.nome),
        },
        "3_modelo_unico": {
            "ibm_g2_ganha_de_juntos_no_ibm": ganha("IBM-G2", "JUNTOS-G2", hi.nome),
            "br_g2_ganha_de_juntos_no_brasil": ganha("BR-G2", "JUNTOS-G2", br_treino.nome),
        },
        "4_outro_mundo": {modelo: {nome: variacao[modelo][nome]["ap_sem_continuacao"]["media"] for nome in avaliacoes}
                          for modelo in MODELOS},
    }
    leitura["1_custo_da_moeda"]["tirar_a_moeda_custa"] = leitura["1_custo_da_moeda"]["ibm_g1_ganha_de_ibm_g2"]["ganho"]
    t2 = leitura["2_transferencia"]
    t2["ibm_nao_serve_ao_brasil"] = t2["br_g2_ganha_de_ibm_g2_no_brasil"]["ganho"]
    t2["brasil_nao_serve_ao_ibm"] = t2["ibm_g2_ganha_de_br_g2_no_ibm"]["ganho"]
    m3 = leitura["3_modelo_unico"]
    m3["juntos_serve_aos_dois"] = (not m3["ibm_g2_ganha_de_juntos_no_ibm"]["ganho"]
                                   and not m3["br_g2_ganha_de_juntos_no_brasil"]["ganho"])

    resultado = {
        "colunas": {"G1": g1, "G2": g2},
        "cambio": {"taxas_para_dolar": prep.cambio, "real_para_dolar": prep.cambio[gerador.MOEDA]},
        "conjuntos": {c.nome: {"cenario": c.cenario, "contagens": c.contagens,
                               "avaliacao": {"linhas": int(len(avaliacoes[c.nome][0].y)),
                                             "positivos": int(avaliacoes[c.nome][0].y.sum()),
                                             "linhas_de_continuacao": int(avaliacoes[c.nome][0].continuacao.sum()),
                                             "positivos_de_continuacao": int(
                                                 (avaliacoes[c.nome][0].continuacao & (avaliacoes[c.nome][0].y == 1)).sum())}}
                      for c in (hi, li, br_treino, br_outro)},
        "medidas": medidas,
        "baselines": baselines,
        "variacao_entre_sementes": variacao,
        "leitura": leitura,
        "tempos": tempos,
    }
    return resultado, scores


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dados", required=True, help="pasta com HI-Small/ e LI-Small/, cada uma com Dataset/ e Rotulos/")
    args = ap.parse_args()
    pasta = Path(args.dados)
    if gerador.VERSAO != VERSAO_GERADOR:
        _log(f"PARADA: o registro usa o gerador {VERSAO_GERADOR}, e o instalado é o {gerador.VERSAO}. "
             "Para repetir o estudo, use o commit 7e50fde.")
        return 2
    inicio_execucao = datetime.now(timezone.utc)
    t0 = time.perf_counter()
    TRABALHO.mkdir(parents=True, exist_ok=True)
    try:
        hi = ler_ibm(pasta, "HI-Small", conferir_contagens=True)
        li = ler_ibm(pasta, "LI-Small", conferir_contagens=False)
        br = {nome: mundo_brasileiro(semente, nome) for nome, semente in MUNDOS_BR.items()}
        resultado, scores = executar(hi, li, br["br101"], br["br102"])
    except Parada as exc:
        _log(f"PARADA: {exc}")
        return 2
    np.savez_compressed(TRABALHO / "scores_avaliacao.npz",
                        **{k.replace("|", "__").replace("/", "_"): v for k, v in scores.items()})
    saida = {
        "estudo": "dois_cenarios",
        "registro": REGISTRO.relative_to(RAIZ).as_posix(),
        "registro_sha256": _sha256(REGISTRO),
        "commit": _commit(),
        "inicio_utc": inicio_execucao.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "ambiente": {"python": platform.python_version(), "sklearn": sklearn.__version__,
                     "numpy": np.__version__, "pandas": pd.__version__, "sistema": platform.platform()},
        "configuracao": {"familia": FAMILIA, "params": PARAMS, "sementes": list(SEMENTES_PROTOCOLO),
                         "fracao_negativos_treino": FRACAO_NEGATIVOS, "categorias": CATEGORIAS},
        **resultado,
    }
    saida["tempos"]["total_s"] = round(time.perf_counter() - t0, 1)
    RESULTADO.parent.mkdir(parents=True, exist_ok=True)
    RESULTADO.write_text(json.dumps(saida, ensure_ascii=False, indent=2, default=float) + "\n", encoding="utf-8")
    _log(f"resultado em {RESULTADO}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
