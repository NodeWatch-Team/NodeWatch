"""M0 da trilha do modelo: retreino de referência no HI-Small, medido só na validação.

O plano está em ``pesquisa/trilha_modelo/M0_REGISTRO.md``, commitado antes da
execução. O script:

1. lê o HI-Small e descarta tudo a partir de 09/09/2022 (teste e cauda);
2. confere as contagens registradas e para se alguma não bater;
3. calcula os 49 atributos do treino e da validação uma vez;
4. treina a configuração do modelo distribuído com 5 sementes;
5. mede cada semente e o modelo distribuído na validação, com bootstrap pareado
   em blocos de 1 hora.

Uso::

    python pesquisa/trilha_modelo/scripts/m0_referencia.py --dados D:/RepositorioND/Datasets/HI-Small

Grava ``pesquisa/trilha_modelo/resultados/m0_referencia.json`` (versionado) e os
intermediários em ``artefatos_ml/trilha_modelo/m0/`` (ignorado pelo Git).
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
from typing import Any, Dict, List

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

RAIZ = Path(__file__).resolve().parents[3]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

import sklearn  # noqa: E402

from src.ml.config import PADRAO  # noqa: E402
from src.ml.ingestao import casar_padroes, ler_hismall, ler_padroes  # noqa: E402
from src.ml.modelos import ModeloUnificado, recriar_estimador  # noqa: E402
from src.ml.preparacao import (  # noqa: E402
    PreparadorFinanceiro,
    amostrar_treino_financeiro,
    atribuir_split_financeiro,
    atributos_financeiros,
    minuto_de,
    montar_pipeline_financeiro,
)
from src.treino.avaliacao import limiar_max_f1, metricas_binarias, recall_por_grupo  # noqa: E402

REGISTRO = RAIZ / "pesquisa" / "trilha_modelo" / "M0_REGISTRO.md"
RESULTADO = RAIZ / "pesquisa" / "trilha_modelo" / "resultados" / "m0_referencia.json"
TRABALHO = RAIZ / "artefatos_ml" / "trilha_modelo" / "m0"

SEMENTES = (42, 7, 1234, 2026, 31415)
FAMILIA = "random_forest"
PARAMS = {"n_estimators": 100, "min_samples_leaf": 50, "max_samples": 0.5}
VERSAO_DISTRIBUIDA = "lavagem-20261102T083253Z"
FIN = dict(PADRAO["financeiro"])
CORTE = "2022-09-09"  # nada a partir deste dia é usado (teste e cauda)
ESPERADO = {"linhas_arquivo": 5_078_345, "treino": (3_248_921, 2_530), "validacao": (965_524, 1_036)}
KS = (50, 100, 500, 1000)
N_BOOT = 200
SEMENTE_BOOT = 2026
N_JOBS = 4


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


def _proba(pipe: Any, X: pd.DataFrame, lote: int = 250_000) -> np.ndarray:
    col = list(pipe.classes_).index(1)
    return np.concatenate([pipe.predict_proba(X.iloc[i:i + lote])[:, col] for i in range(0, len(X), lote)])


def _sem_curva(m: Dict[str, Any]) -> Dict[str, Any]:
    return {k: v for k, v in m.items() if k != "curva_pr_resumida"}


def avaliar(y: np.ndarray, score: np.ndarray, dia: np.ndarray, continuacao: np.ndarray,
            grupos: Dict[str, pd.Series], limiar_distribuido: float) -> Dict[str, Any]:
    """Métricas da seção 4 do registro para um vetor de scores da validação."""
    lim = limiar_max_f1(y, score)
    manter = ~continuacao
    r: Dict[str, Any] = {
        "ap_sem_continuacao": float(average_precision_score(y[manter], score[manter])),
        "ap_validacao": float(average_precision_score(y, score)),
        "limiar_max_f1": lim,
        "no_limiar_max_f1": _sem_curva(metricas_binarias(y, score, lim["limiar"], dia, KS)),
        "no_limiar_max_f1_sem_continuacao": _sem_curva(metricas_binarias(y[manter], score[manter], lim["limiar"])),
        "no_limiar_distribuido": _sem_curva(metricas_binarias(y, score, limiar_distribuido)),
    }
    pos = y == 1
    alerta_pos = pd.Series(score[pos] >= lim["limiar"])
    r["recall_por_grupo"] = {nome: recall_por_grupo(g, alerta_pos) for nome, g in grupos.items()}
    return r


def blocos_por_hora(minuto: np.ndarray) -> List[np.ndarray]:
    hora = (minuto - minuto.min()) // 60
    return [np.flatnonzero(hora == h) for h in np.unique(hora)]


def bootstrap_ap(y: np.ndarray, scores: Dict[str, np.ndarray], blocos: List[np.ndarray]) -> Dict[str, np.ndarray]:
    """AP de cada modelo em N_BOOT reamostras de blocos, as mesmas para todos (pareado)."""
    rng = np.random.default_rng(SEMENTE_BOOT)
    saida = {nome: np.empty(N_BOOT) for nome in scores}
    for b in range(N_BOOT):
        idx = np.concatenate([blocos[i] for i in rng.integers(0, len(blocos), len(blocos))])
        for nome, s in scores.items():
            saida[nome][b] = average_precision_score(y[idx], s[idx])
    return saida


def _ic(v: np.ndarray) -> Dict[str, float]:
    return {"p2_5": float(np.percentile(v, 2.5)), "mediana": float(np.median(v)), "p97_5": float(np.percentile(v, 97.5))}


def _resumo(valores: List[float]) -> Dict[str, float]:
    a = np.asarray(valores, dtype=float)
    return {"media": float(a.mean()), "minimo": float(a.min()), "maximo": float(a.max()),
            "amplitude": float(a.max() - a.min()), "desvio_padrao": float(a.std(ddof=1))}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dados", required=True, help="pasta do HI-Small com Dataset/, Contas/ e Rotulos/")
    args = ap.parse_args()
    pasta = Path(args.dados)
    arq_trans = pasta / "Dataset" / "HI-Small_Trans.csv"
    arq_padroes = pasta / "Rotulos" / "HI-Small_Patterns.txt"
    TRABALHO.mkdir(parents=True, exist_ok=True)
    inicio_execucao = datetime.now(timezone.utc)
    t0 = time.perf_counter()
    tempos: Dict[str, float] = {}

    # 1. Leitura e corte: nada a partir de 09/09/2022 fica na memória de trabalho.
    _log("lendo o HI-Small")
    dados = ler_hismall(arq_trans)
    n_arquivo = len(dados.trans)
    corte = minuto_de(CORTE)
    t = dados.trans[dados.trans["minuto"].to_numpy() < corte].reset_index(drop=True)
    dados = dataclasses.replace(dados, trans=t)
    tempos["leitura_s"] = round(time.perf_counter() - t0, 1)

    # 2. Conferências do registro.
    y = t["rotulo"].to_numpy().astype(np.int8)
    split = atribuir_split_financeiro(t["minuto"].to_numpy(), FIN)
    idx_tr = np.flatnonzero(split == "treino")
    idx_va = np.flatnonzero(split == "validacao")
    contagens = {"linhas_arquivo": n_arquivo,
                 "treino": (int(len(idx_tr)), int(y[idx_tr].sum())),
                 "validacao": (int(len(idx_va)), int(y[idx_va].sum())),
                 "fora_do_periodo": int((split == "fora").sum())}
    for chave, esperado in ESPERADO.items():
        if tuple(np.atleast_1d(contagens[chave])) != tuple(np.atleast_1d(esperado)):
            _log(f"PARADA: {chave} = {contagens[chave]}, esperado {esperado}")
            return 2
    if set(np.unique(split)) - {"treino", "validacao", "fora"}:
        _log("PARADA: sobrou transação de teste ou cauda depois do corte")
        return 2
    _log(f"contagens conferem: {contagens}")

    # Padrões: tipologia e início de cada tentativa (só com transações antes do corte).
    padroes = ler_padroes(arq_padroes)
    padroes = padroes[padroes["minuto"].to_numpy() < corte]  # linhas de padrão do teste e da cauda ficam fora
    casados = casar_padroes(dados, padroes).dropna(subset=["id_transacao"])
    casados["id_transacao"] = casados["id_transacao"].astype(np.int64)
    casados["inicio_tentativa"] = casados.groupby("tentativa")["minuto"].transform("min")
    por_id = casados.drop_duplicates("id_transacao").set_index("id_transacao")
    ids_va = t["id_transacao"].to_numpy()[idx_va]
    inicio = por_id["inicio_tentativa"].reindex(ids_va).to_numpy()
    continuacao = np.nan_to_num(inicio, nan=np.inf) < minuto_de(FIN["treino_ate"])
    y_va = y[idx_va].astype(int)
    minuto_va = t["minuto"].to_numpy()[idx_va]
    dia_va = pd.to_datetime(minuto_va // 1440, unit="D").strftime("%Y-%m-%d").to_numpy()
    pos = y_va == 1
    tipo = por_id["tipo_padrao"].reindex(ids_va[pos]).fillna("sem_padrao").astype(str).reset_index(drop=True)
    origem = np.where(np.isnan(inicio[pos]), "sem_padrao",
                      np.where(continuacao[pos], "iniciada_no_treino", "iniciada_na_validacao"))
    grupos = {
        "formato": pd.Series(t["formato"].astype(str).to_numpy()[idx_va][pos]),
        "tipologia": tipo,
        "inicio_da_tentativa": pd.Series(origem),
    }
    info_continuacao = {"linhas_validacao_excluidas": int(continuacao.sum()),
                        "positivos_excluidos": int((continuacao & pos).sum()),
                        "positivos_restantes": int((~continuacao & pos).sum())}
    _log(f"continuação de tentativas do treino na validação: {info_continuacao}")

    # 3. Atributos do treino e da validação, uma vez.
    t1 = time.perf_counter()
    prep = PreparadorFinanceiro.ajustar(t.iloc[idx_tr])
    consulta = np.concatenate([idx_tr, idx_va])
    _log(f"calculando atributos de {len(consulta):,} transações")
    X = atributos_financeiros(t, consulta, prep)
    prep.colunas = list(X.columns)
    Xtr, Xva = X.iloc[:len(idx_tr)], X.iloc[len(idx_tr):]
    tempos["atributos_s"] = round(time.perf_counter() - t1, 1)
    _log(f"{X.shape[1]} atributos em {tempos['atributos_s']} s")

    # Modelo distribuído na mesma validação, com o próprio preparador.
    modelo = ModeloUnificado.carregar(RAIZ / "artefatos_ml")
    cab = modelo.cabeca("lavagem")
    if cab.metadados.get("versao") != VERSAO_DISTRIBUIDA:
        _log(f"PARADA: o modelo em artefatos_ml é {cab.metadados.get('versao')}, não {VERSAO_DISTRIBUIDA}")
        return 2
    prep_dist: PreparadorFinanceiro = modelo.codificadores["financeiro"]
    X_va_dist = atributos_financeiros(t, idx_va, prep_dist)[prep_dist.colunas]
    mesmas_colunas = list(X_va_dist.columns) == prep.colunas
    dif = (np.nanmax(np.abs(X_va_dist.to_numpy(np.float64) - Xva.to_numpy(np.float64)))
           if mesmas_colunas else None)
    mesmo_cambio = prep_dist.cambio == prep.cambio
    scores: Dict[str, np.ndarray] = {"distribuido": cab.probabilidades(X_va_dist)[:, 1]}
    limiar_dist = float(cab.limiar_alerta)

    # 4. Cinco sementes.
    treinos: Dict[str, Any] = {}
    for s in SEMENTES:
        t2 = time.perf_counter()
        rel, pesos = amostrar_treino_financeiro(y[idx_tr], FIN["fracao_negativos_treino"], s)
        pipe = montar_pipeline_financeiro(recriar_estimador(FAMILIA, PARAMS, s, N_JOBS), linear=False)
        pipe.fit(Xtr.iloc[rel], y[idx_tr][rel], modelo__sample_weight=pesos)
        scores[f"semente_{s}"] = _proba(pipe, Xva)
        treinos[f"semente_{s}"] = {"linhas_ajuste": int(len(rel)), "positivos": int(y[idx_tr][rel].sum()),
                                   "segundos": round(time.perf_counter() - t2, 1)}
        _log(f"semente {s}: AP val = {average_precision_score(y_va, scores[f'semente_{s}']):.4f} "
             f"({treinos[f'semente_{s}']['segundos']} s)")
        del pipe
    np.savez_compressed(TRABALHO / "scores_validacao.npz", y=y_va, minuto=minuto_va,
                        continuacao=continuacao, **scores)

    # 5. Métricas e bootstrap pareado.
    _log("medindo")
    modelos = {nome: avaliar(y_va, s, dia_va, continuacao, grupos, limiar_dist) for nome, s in scores.items()}
    t3 = time.perf_counter()
    blocos = blocos_por_hora(minuto_va)
    boot = bootstrap_ap(y_va, scores, blocos)
    tempos["bootstrap_s"] = round(time.perf_counter() - t3, 1)
    for nome in modelos:
        modelos[nome]["ap_validacao_ic95"] = _ic(boot[nome])
    nomes_sementes = [f"semente_{s}" for s in SEMENTES]
    media_sementes = np.mean([boot[n] for n in nomes_sementes], axis=0)
    diferenca = {"media_das_sementes_menos_distribuido": _ic(media_sementes - boot["distribuido"])}

    def coletar(f) -> Dict[str, float]:
        return _resumo([f(modelos[n]) for n in nomes_sementes])

    variacao = {
        "ap_sem_continuacao": coletar(lambda m: m["ap_sem_continuacao"]),
        "ap_validacao": coletar(lambda m: m["ap_validacao"]),
        "limiar_max_f1": coletar(lambda m: m["limiar_max_f1"]["limiar"]),
        "f1_max": coletar(lambda m: m["limiar_max_f1"]["f1"]),
        "precisao_no_limiar_max_f1": coletar(lambda m: m["no_limiar_max_f1"]["precisao"]),
        "recall_no_limiar_max_f1": coletar(lambda m: m["no_limiar_max_f1"]["recall"]),
        "alertas_no_limiar_max_f1": coletar(lambda m: m["no_limiar_max_f1"]["verdadeiros_positivos"]
                                            + m["no_limiar_max_f1"]["falsos_positivos"]),
        "precisao_no_limiar_distribuido": coletar(lambda m: m["no_limiar_distribuido"]["precisao"]),
        "recall_no_limiar_distribuido": coletar(lambda m: m["no_limiar_distribuido"]["recall"]),
        "alertas_no_limiar_distribuido": coletar(lambda m: m["no_limiar_distribuido"]["verdadeiros_positivos"]
                                                 + m["no_limiar_distribuido"]["falsos_positivos"]),
    }
    ap_dist = modelos["distribuido"]["ap_validacao"]
    reproduzido = variacao["ap_validacao"]["minimo"] <= ap_dist <= variacao["ap_validacao"]["maximo"]

    saida = {
        "etapa": "M0", "registro": str(REGISTRO.relative_to(RAIZ)).replace("\\", "/"),
        "registro_sha256": _sha256(REGISTRO), "commit": _commit(),
        "inicio_utc": inicio_execucao.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "ambiente": {"python": platform.python_version(), "sklearn": sklearn.__version__,
                     "numpy": np.__version__, "pandas": pd.__version__, "sistema": platform.platform()},
        "dados": {"transacoes_sha256": dados.sha256, "padroes_sha256": _sha256(arq_padroes),
                  "contagens": contagens, "continuacao": info_continuacao},
        "configuracao": {"familia": FAMILIA, "params": PARAMS, "sementes": list(SEMENTES),
                         "fracao_negativos_treino": FIN["fracao_negativos_treino"], "n_jobs": N_JOBS,
                         "bootstrap": {"blocos": len(blocos), "reamostras": N_BOOT, "semente": SEMENTE_BOOT}},
        "conferencia_distribuido": {"versao": cab.metadados.get("versao"),
                                    "ap_validacao_registrada_em_02_11": cab.metadados.get("ap_validacao"),
                                    "limiar": limiar_dist, "mesmas_colunas": mesmas_colunas,
                                    "mesmo_cambio": mesmo_cambio,
                                    "maior_diferenca_de_atributo_na_validacao": dif},
        "treinos": treinos,
        "modelos": modelos,
        "variacao_entre_sementes": variacao,
        "diferenca_pareada_ap": diferenca,
        "leitura": {"distribuido_dentro_do_intervalo_das_sementes": bool(reproduzido)},
        "tempos": {**tempos, "total_s": round(time.perf_counter() - t0, 1)},
    }
    RESULTADO.parent.mkdir(parents=True, exist_ok=True)
    RESULTADO.write_text(json.dumps(saida, ensure_ascii=False, indent=2, default=float) + "\n", encoding="utf-8")
    _log(f"resultado em {RESULTADO.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
