"""Protocolo de treino e avaliação da decisão 0003 (RN-M08-v2, RN-M09-v2, RN-M12).

Funções puras, sem treino, usadas pela CLI de treino e pelos estudos de ``pesquisa/``:

* **continuação de tentativa** (T3): quais transações de um período pertencem a uma tentativa de lavagem que começou
  antes dele. A métrica principal exclui essas transações;
* **blocos de tempo e bootstrap pareado** da average precision: as mesmas reamostras para todos os modelos;
* **resumo entre sementes** e **critério de ganho**: uma diferença só conta como ganho se a média do candidato
  superar a da referência por mais que a amplitude da referência entre sementes, e o intervalo de 95% da diferença
  não incluir zero.
"""

from __future__ import annotations

from typing import Dict, List, Mapping, Sequence

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

# Sementes fixas do protocolo: as mesmas da referência M0 (pesquisa/trilha_modelo/M0_REGISTRO.md).
SEMENTES_PROTOCOLO = (42, 7, 1234, 2026, 31415)
REAMOSTRAS_BOOTSTRAP = 200
SEMENTE_BOOTSTRAP = 2026
MINUTOS_HORA = 60
MINUTOS_DIA = 1440
# Com transações em pelo menos 7 dias, os blocos do bootstrap são de 1 dia; com menos, de 1 hora (limite a declarar).
DIAS_PARA_BLOCO_DIARIO = 7


def inicio_das_tentativas(casados: pd.DataFrame) -> pd.Series:
    """Minuto em que começou a tentativa de cada transação de padrão.

    Args:
        casados: saída de :func:`src.ml.ingestao.casar_padroes`, com ``tentativa``, ``minuto`` e ``id_transacao``.
            Linhas sem ``id_transacao`` (que não casaram com nenhuma transação) são ignoradas.

    Returns:
        Série indexada por ``id_transacao``. Uma transação listada em mais de uma tentativa fica com o início mais
        antigo.
    """
    c = casados.dropna(subset=["id_transacao"])
    if c.empty:
        return pd.Series(dtype=np.int64)
    inicio = c.groupby("tentativa")["minuto"].transform("min").to_numpy(dtype=np.int64)
    serie = pd.Series(inicio, index=c["id_transacao"].to_numpy(dtype=np.int64))
    return serie.groupby(level=0).min()


def continuacao_de_tentativa(ids_transacao: np.ndarray, casados: pd.DataFrame,
                             inicio_periodo: int) -> np.ndarray:
    """``True`` para as transações de uma tentativa que começou antes de ``inicio_periodo`` (em minutos).

    Transações fora do arquivo de padrões (inclusive os positivos sem tipologia) nunca são continuação.
    """
    inicio = inicio_das_tentativas(casados).reindex(np.asarray(ids_transacao, dtype=np.int64)).to_numpy(dtype=float)
    return np.nan_to_num(inicio, nan=np.inf) < inicio_periodo


def minutos_por_bloco(minuto: np.ndarray) -> int:
    """1 dia se há transações em pelo menos 7 dias de calendário; senão, 1 hora."""
    m = np.asarray(minuto, dtype=np.int64)
    dias = len(np.unique(m // MINUTOS_DIA))
    return MINUTOS_DIA if dias >= DIAS_PARA_BLOCO_DIARIO else MINUTOS_HORA


def blocos_de_tempo(minuto: np.ndarray, tamanho: int) -> List[np.ndarray]:
    """Índices de cada bloco de ``tamanho`` minutos, a partir do primeiro minuto do período."""
    m = np.asarray(minuto, dtype=np.int64)
    if m.size == 0:
        return []
    bloco = (m - m.min()) // int(tamanho)
    return [np.flatnonzero(bloco == b) for b in np.unique(bloco)]


def bootstrap_pareado_ap(y: np.ndarray, scores: Mapping[str, np.ndarray], blocos: Sequence[np.ndarray],
                         reamostras: int = REAMOSTRAS_BOOTSTRAP,
                         semente: int = SEMENTE_BOOTSTRAP) -> Dict[str, np.ndarray]:
    """Average precision de cada modelo nas mesmas reamostras de blocos (pareado).

    Uma reamostra sem nenhum positivo fica com ``nan`` em todos os modelos.
    """
    y = np.asarray(y, dtype=int)
    rng = np.random.default_rng(semente)
    saida = {nome: np.full(reamostras, np.nan) for nome in scores}
    n = len(blocos)
    for b in range(reamostras):
        idx = np.concatenate([blocos[i] for i in rng.integers(0, n, n)]) if n else np.array([], dtype=int)
        if y[idx].sum() == 0:
            continue
        for nome, s in scores.items():
            saida[nome][b] = average_precision_score(y[idx], np.asarray(s)[idx])
    return saida


def intervalo_95(valores: np.ndarray) -> Dict[str, float]:
    v = np.asarray(valores, dtype=float)
    v = v[~np.isnan(v)]
    return {"p2_5": float(np.percentile(v, 2.5)), "mediana": float(np.median(v)),
            "p97_5": float(np.percentile(v, 97.5))}


def resumo_entre_sementes(valores: Sequence[float]) -> Dict[str, float]:
    """Média, mínimo, máximo, amplitude (máximo menos mínimo) e desvio padrão de uma métrica nas sementes."""
    a = np.asarray(valores, dtype=float)
    return {"media": float(a.mean()), "minimo": float(a.min()), "maximo": float(a.max()),
            "amplitude": float(a.max() - a.min()),
            "desvio_padrao": float(a.std(ddof=1)) if a.size > 1 else 0.0}


def diferenca_das_medias(bootstrap: Mapping[str, np.ndarray], candidato: Sequence[str],
                         referencia: Sequence[str]) -> np.ndarray:
    """Por reamostra: média dos modelos ``candidato`` menos a média dos modelos ``referencia``."""
    cand = np.mean([bootstrap[n] for n in candidato], axis=0)
    ref = np.mean([bootstrap[n] for n in referencia], axis=0)
    return cand - ref


def criterio_de_ganho(candidato: Sequence[float], referencia: Sequence[float],
                      diferenca_bootstrap: np.ndarray) -> Dict[str, object]:
    """Aplica o critério de ganho da decisão 0003 à métrica principal.

    Args:
        candidato: valor da métrica em cada semente do candidato.
        referencia: valor da métrica em cada semente da referência (as mesmas sementes).
        diferenca_bootstrap: diferença das médias em cada reamostra (:func:`diferenca_das_medias`).

    Returns:
        ``diferenca_media``, ``amplitude_referencia``, ``intervalo_95`` da diferença e ``ganho``: verdadeiro só se a
        diferença for maior que a amplitude e o intervalo ficar inteiro acima de zero.
    """
    dif = float(np.mean(candidato) - np.mean(referencia))
    amplitude = resumo_entre_sementes(referencia)["amplitude"]
    ic = intervalo_95(diferenca_bootstrap)
    return {"diferenca_media": dif, "amplitude_referencia": amplitude, "intervalo_95": ic,
            "ganho": bool(dif > amplitude and ic["p2_5"] > 0)}
