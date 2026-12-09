"""BR0: referência do modelo brasileiro no gerador brasileiro.

O plano está em ``pesquisa/trilha_modelo/BR0_REGISTRO.md``, com as mudanças de ``BR0_03_REGISTRO.md`` (segunda
rodada, no gerador 0.3.0), commitados antes da execução. A primeira rodada (gerador 0.2.0, mundos 201 e 202) só se
repete no commit 55f874c. O script:

1. confere a versão do gerador (0.3.0) e o SHA-256 e as contagens do HI-Small;
2. gera os mundos 301 e 302 (56 dias, 80 tentativas);
3. calcula os atributos G2 do estudo dos dois cenários, com o câmbio do treino do HI-Small;
4. treina o BR-G2 (mundo 201) e o IBM-G2 (HI-Small) com as 5 sementes do protocolo;
5. mede os dois nos mundos 201 e 202 e aplica a regra de leitura do registro.

Uso::

    python pesquisa/trilha_modelo/scripts/br0_referencia.py --dados D:/RepositorioND/Datasets

Grava ``pesquisa/trilha_modelo/resultados/br0_03_referencia.json`` (versionado) e os scores em
``artefatos_ml/trilha_modelo/br0_03/`` (ignorado pelo Git).
"""

from __future__ import annotations

import argparse
import json
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

sys.path.insert(0, str(Path(__file__).resolve().parent))

import dois_cenarios as dc  # noqa: E402  (põe a raiz e o gerador no caminho)
import sklearn  # noqa: E402

from dois_cenarios import gerador  # noqa: E402
from src.treino.avaliacao import limiar_max_f1  # noqa: E402
from src.treino.protocolo import (  # noqa: E402
    SEMENTES_PROTOCOLO,
    blocos_de_tempo,
    bootstrap_pareado_ap,
    criterio_de_ganho,
    diferenca_das_medias,
    intervalo_95,
    minutos_por_bloco,
    resumo_entre_sementes,
)

RAIZ = dc.RAIZ
REGISTRO = RAIZ / "pesquisa" / "trilha_modelo" / "BR0_03_REGISTRO.md"
RESULTADO = RAIZ / "pesquisa" / "trilha_modelo" / "resultados" / "br0_03_referencia.json"
TRABALHO = RAIZ / "artefatos_ml" / "trilha_modelo" / "br0_03"

VERSAO_GERADOR = "0.3.0"
MUNDOS = {"mundo301": 301, "mundo302": 302}  # o primeiro treina e avalia; o segundo é o outro mundo
LIMITE_FACIL_DEMAIS = 0.90
LIMITE_ISOLADAS = 0.10  # item 2b do registro da segunda rodada
COLUNAS_G2 = 34
MODELOS = ("BR-G2", "IBM-G2")


def _ap(y: np.ndarray, score: np.ndarray, manter: np.ndarray) -> float:
    return float(average_precision_score(y[manter], score[manter])) if y[manter].any() else float("nan")


def mascaras(av: dc.Avaliacao) -> Dict[str, np.ndarray]:
    """Linhas de cada recorte da AP: sem continuação, sem continuação e sem isoladas, e só isoladas."""
    isolada = np.zeros(len(av.y), dtype=bool)
    isolada[np.flatnonzero(av.y == 1)] = av.grupos["tipologia"].to_numpy() == gerador.ISOLADA
    sem_cont = ~av.continuacao
    positivo = av.y == 1
    return {"sem_continuacao": sem_cont,
            "sem_continuacao_sem_isoladas": sem_cont & ~isolada,
            "so_isoladas": sem_cont & (~positivo | isolada)}


def executar(hi: dc.Conjunto, br_treino: dc.Conjunto, br_outro: dc.Conjunto,
             sementes: Sequence[int] = SEMENTES_PROTOCOLO,
             reamostras: int = 200) -> Tuple[Dict[str, Any], Dict[str, np.ndarray]]:
    """Treina o BR-G2 e o IBM-G2 com cada semente, mede nos dois mundos e aplica a seção 6 do registro."""
    tempos: Dict[str, float] = {}
    t0 = time.perf_counter()
    prep = dc.preparador_comum(hi)
    X_hi_tr = dc.atributos(hi, hi.idx_treino, prep)
    g2 = dc.colunas_g2(list(X_hi_tr.columns), prep.moedas)
    X_hi_tr = X_hi_tr[g2]
    X_br_tr = dc.atributos(br_treino, br_treino.idx_treino, prep)[g2]
    avaliacoes = {c.nome: (dc.preparar_avaliacao(c), dc.atributos(c, c.idx_avaliacao, prep)[g2])
                  for c in (br_treino, br_outro)}
    recortes = {nome: mascaras(av) for nome, (av, _) in avaliacoes.items()}
    tempos["atributos_s"] = round(time.perf_counter() - t0, 1)
    dc._log(f"atributos: G2 com {len(g2)} colunas ({tempos['atributos_s']} s)")

    y_hi = hi.trans["rotulo"].to_numpy()[hi.idx_treino].astype(int)
    y_br = br_treino.trans["rotulo"].to_numpy()[br_treino.idx_treino].astype(int)
    av_br = avaliacoes[br_treino.nome][0]
    receitas = {"BR-G2": [(X_br_tr, y_br)], "IBM-G2": [(X_hi_tr, y_hi)]}
    scores: Dict[str, np.ndarray] = {}
    medidas: Dict[str, Dict[str, Dict[str, Any]]] = {m: {} for m in MODELOS}
    t0 = time.perf_counter()
    for modelo, partes in receitas.items():
        for semente in sementes:
            t1 = time.perf_counter()
            pipe = dc.treinar(partes, semente)
            s = {nome: dc.pontuar(pipe, X) for nome, (_, X) in avaliacoes.items()}
            por_conjunto = {}
            if modelo == "BR-G2":
                limiar = limiar_max_f1(av_br.y, s[br_treino.nome])["limiar"]
                for nome, v in s.items():
                    por_conjunto[nome] = dc.medir(avaliacoes[nome][0], v, limiar)
            for nome, v in s.items():
                av = avaliacoes[nome][0]
                m = por_conjunto.setdefault(nome, {})
                m.setdefault("ap", float(average_precision_score(av.y, v)))
                for recorte, manter in recortes[nome].items():
                    m[f"ap_{recorte}"] = _ap(av.y, v, manter)
                scores[f"{nome}|{modelo}/{semente}"] = v
            medidas[modelo][str(semente)] = por_conjunto
            dc._log(f"{modelo}/{semente}: AP sem continuação " + ", ".join(
                f"{n}={por_conjunto[n]['ap_sem_continuacao']:.4f}" for n in avaliacoes)
                + f" ({time.perf_counter() - t1:.0f} s)")
    tempos["treino_e_medida_s"] = round(time.perf_counter() - t0, 1)

    taxa, base = dc.taxa_da_categoria(br_treino)
    baselines = {nome: {
        "ap_sem_continuacao_taxa_da_categoria": _ap(
            av.y, pd.Series(av.categoria).map(taxa).fillna(base).to_numpy(), recortes[nome]["sem_continuacao"]),
        "prevalencia_sem_continuacao": float(av.y[recortes[nome]["sem_continuacao"]].mean())}
        for nome, (av, _) in avaliacoes.items()}

    t0 = time.perf_counter()
    boot: Dict[str, Dict[str, Dict[str, np.ndarray]]] = {}
    for nome, (av, _) in avaliacoes.items():
        boot[nome] = {}
        for recorte in ("sem_continuacao", "sem_continuacao_sem_isoladas"):
            manter = recortes[nome][recorte]
            minuto = av.minuto[manter]
            blocos = blocos_de_tempo(minuto, minutos_por_bloco(minuto))
            boot[nome][recorte] = bootstrap_pareado_ap(
                av.y[manter],
                {k.split("|", 1)[1]: v[manter] for k, v in scores.items() if k.startswith(nome + "|")},
                blocos, reamostras=reamostras)
        dc._log(f"bootstrap {nome}: {len(blocos)} blocos")
    tempos["bootstrap_s"] = round(time.perf_counter() - t0, 1)

    def nomes(modelo: str) -> List[str]:
        return [f"{modelo}/{s}" for s in sementes]

    def valores(modelo: str, conjunto: str, chave: str) -> List[float]:
        return [medidas[modelo][str(s)][conjunto][chave] for s in sementes]

    variacao: Dict[str, Dict[str, Any]] = {}
    for modelo in MODELOS:
        variacao[modelo] = {}
        for nome in avaliacoes:
            v: Dict[str, Any] = {}
            for recorte in ("sem_continuacao", "sem_continuacao_sem_isoladas", "so_isoladas"):
                v[f"ap_{recorte}"] = resumo_entre_sementes(valores(modelo, nome, f"ap_{recorte}"))
            for recorte in ("sem_continuacao", "sem_continuacao_sem_isoladas"):
                media_boot = np.mean([boot[nome][recorte][n] for n in nomes(modelo)], axis=0)
                v[f"ap_{recorte}_ic95_da_media"] = intervalo_95(media_boot)
            v["ap"] = resumo_entre_sementes(valores(modelo, nome, "ap"))
            if modelo == "BR-G2":
                por_semente = [medidas[modelo][str(s)][nome] for s in sementes]
                v["precisao_no_limiar"] = resumo_entre_sementes([m["no_limiar"]["precisao"] for m in por_semente])
                v["recall_no_limiar"] = resumo_entre_sementes([m["no_limiar"]["recall"] for m in por_semente])
                v["alertas_no_limiar"] = resumo_entre_sementes(
                    [m["no_limiar"]["verdadeiros_positivos"] + m["no_limiar"]["falsos_positivos"]
                     for m in por_semente])
            variacao[modelo][nome] = v

    br, outro = br_treino.nome, br_outro.nome
    ref = variacao["BR-G2"][br]
    sem_iso = ref["ap_sem_continuacao_sem_isoladas"]["media"]
    transferencia = criterio_de_ganho(
        valores("BR-G2", br, "ap_sem_continuacao"), valores("IBM-G2", br, "ap_sem_continuacao"),
        diferenca_das_medias(boot[br]["sem_continuacao"], nomes("BR-G2"), nomes("IBM-G2")))
    queda = 1 - variacao["BR-G2"][outro]["ap_sem_continuacao"]["media"] / ref["ap_sem_continuacao"]["media"]
    leitura = {
        "0_conferencia": {"versao_gerador": gerador.VERSAO, "colunas_g2": len(g2),
                          "moeda_diferente_no_g2": "moeda_diferente" in g2},
        "1_referencia": {"ap_sem_continuacao": ref["ap_sem_continuacao"],
                         "ic95_da_media": ref["ap_sem_continuacao_ic95_da_media"]},
        "2_facil_demais": {"media_ap_sem_continuacao_sem_isoladas": sem_iso, "limite": LIMITE_FACIL_DEMAIS,
                           "facil_demais": bool(sem_iso > LIMITE_FACIL_DEMAIS)},
        "2b_isoladas_dificeis": {"media_ap_so_isoladas": ref["ap_so_isoladas"]["media"], "limite": LIMITE_ISOLADAS,
                                 "isoladas_faceis": bool(ref["ap_so_isoladas"]["media"] > LIMITE_ISOLADAS)},
        "3_transferencia": {"br_g2_ganha_de_ibm_g2": transferencia,
                            "ibm_nao_serve_ao_brasil": transferencia["ganho"]},
        "4_outro_mundo": {"media_mundo_treino": ref["ap_sem_continuacao"]["media"],
                          "media_outro_mundo": variacao["BR-G2"][outro]["ap_sem_continuacao"]["media"],
                          "queda_relativa": float(queda)},
    }
    facil = leitura["2_facil_demais"]["facil_demais"] or leitura["2b_isoladas_dificeis"]["isoladas_faceis"]
    serve = leitura["3_transferencia"]["ibm_nao_serve_ao_brasil"]
    leitura["5_consequencia"] = ("nova_versao_do_gerador_antes_do_R40" if facil else
                                 "referencia_brasileira_aceita" if serve else "explicar_antes_do_R40")
    resultado = {
        "colunas_g2": g2,
        "cambio": {"real_para_dolar": prep.cambio[gerador.MOEDA]},
        "conjuntos": {c.nome: {"contagens": c.contagens,
                               "avaliacao": {"linhas": int(len(avaliacoes[c.nome][0].y)),
                                             "positivos": int(avaliacoes[c.nome][0].y.sum()),
                                             "positivos_de_continuacao": int(
                                                 (avaliacoes[c.nome][0].continuacao
                                                  & (avaliacoes[c.nome][0].y == 1)).sum()),
                                             "positivos_isolados": int(
                                                 (avaliacoes[c.nome][0].grupos["tipologia"]
                                                  == gerador.ISOLADA).sum())}}
                      for c in (br_treino, br_outro)},
        "hi_small": hi.contagens,
        "medidas": medidas,
        "baselines": baselines,
        "variacao_entre_sementes": variacao,
        "leitura": leitura,
        "tempos": tempos,
    }
    return resultado, scores


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dados", required=True, help="pasta com HI-Small/, com Dataset/ e Rotulos/")
    args = ap.parse_args()
    if gerador.VERSAO != VERSAO_GERADOR:
        dc._log(f"PARADA: o registro usa o gerador {VERSAO_GERADOR}, e o instalado é o {gerador.VERSAO}.")
        return 2
    inicio_execucao = datetime.now(timezone.utc)
    t0 = time.perf_counter()
    TRABALHO.mkdir(parents=True, exist_ok=True)
    try:
        hi = dc.ler_ibm(Path(args.dados), "HI-Small", conferir_contagens=True)
        treino, outro = (dc.mundo_brasileiro(semente, nome) for nome, semente in MUNDOS.items())
        resultado, scores = executar(hi, treino, outro)
        if resultado["leitura"]["0_conferencia"]["colunas_g2"] != COLUNAS_G2:
            raise dc.Parada(f"G2 com {resultado['leitura']['0_conferencia']['colunas_g2']} colunas")
    except dc.Parada as exc:
        dc._log(f"PARADA: {exc}")
        return 2
    np.savez_compressed(TRABALHO / "scores_avaliacao.npz",
                        **{k.replace("|", "__").replace("/", "_"): v for k, v in scores.items()})
    saida = {
        "estudo": "br0_referencia, segunda rodada (gerador 0.3.0)",
        "registro": REGISTRO.relative_to(RAIZ).as_posix(),
        "registro_sha256": dc._sha256(REGISTRO),
        "commit": dc._commit(),
        "inicio_utc": inicio_execucao.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "ambiente": {"python": platform.python_version(), "sklearn": sklearn.__version__,
                     "numpy": np.__version__, "pandas": pd.__version__, "sistema": platform.platform()},
        "configuracao": {"familia": dc.FAMILIA, "params": dc.PARAMS, "sementes": list(SEMENTES_PROTOCOLO),
                         "fracao_negativos_treino": dc.FRACAO_NEGATIVOS, "parametros_mundo": dc.PARAMETROS_MUNDO,
                         "versao_gerador": gerador.VERSAO},
        **resultado,
    }
    saida["tempos"]["total_s"] = round(time.perf_counter() - t0, 1)
    RESULTADO.parent.mkdir(parents=True, exist_ok=True)
    RESULTADO.write_text(json.dumps(saida, ensure_ascii=False, indent=2, default=float) + "\n", encoding="utf-8")
    dc._log(f"resultado em {RESULTADO}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
