"""Confirmação única do modelo brasileiro (etapa 3 da decisão 0004).

O plano está em ``pesquisa/trilha_modelo/CONFIRMACAO_BR_REGISTRO.md``, commitado antes de gerar os mundos de
confirmação. O script:

1. faz as conferências do item 0 da seção 5 do registro, **antes** de gerar os mundos 901 a 905: gerador 0.3.0,
   registro commitado, etapa ainda não rodada, C1 congelado e modelo do IBM com a versão e o SHA-256 registrados;
2. treina, nos mundos de desenvolvimento da BR1, os modelos que só descrevem (C1 nas outras sementes e R nas 5) e
   confere que o C1 da semente 42 treinado de novo dá a mesma AP do congelado no mundo 302;
3. só então gera os mundos 901 a 905 e mede todos os modelos uma vez, nos dias 36 a 56;
4. aplica a seção 5 do registro e faz a conferência cruzada com ``python -m src.treino.cli avaliar --cenario brasil``.

Uso::

    python pesquisa/trilha_modelo/scripts/confirmacao_br.py

Roda uma vez: recusa rodar se o resultado ou a pasta dos mundos de confirmação já existirem. Grava
``pesquisa/trilha_modelo/resultados/confirmacao_br.json`` (versionado) e os mundos e os scores em
``artefatos_ml/trilha_modelo/confirmacao_br/`` (ignorado pelo Git).
"""

from __future__ import annotations

import dataclasses
import json
import subprocess
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Mapping, Sequence, Tuple

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

import br1_candidatos as br1  # noqa: E402  (põe a raiz e o gerador no caminho)
import dois_cenarios as dc  # noqa: E402

from br0_referencia import _ap, mascaras  # noqa: E402
from dois_cenarios import gerador  # noqa: E402
from src.ml import cenarios as cn  # noqa: E402
from src.ml import provisionamento as pv  # noqa: E402
from src.ml.modelos import ModeloUnificado  # noqa: E402
from src.ml.preparacao import PreparadorFinanceiro, atributos_financeiros  # noqa: E402
from src.treino import cli  # noqa: E402
from src.treino.mundos import Mundo, ler_mundo  # noqa: E402
from src.treino.protocolo import (  # noqa: E402
    REAMOSTRAS_BOOTSTRAP,
    SEMENTES_PROTOCOLO,
    bootstrap_pareado_ap,
    criterio_de_ganho,
    diferenca_das_medias,
    intervalo_95,
    resumo_entre_sementes,
)

RAIZ = dc.RAIZ
PASTA = RAIZ / "pesquisa" / "trilha_modelo"
REGISTRO = PASTA / "CONFIRMACAO_BR_REGISTRO.md"
RESULTADO = PASTA / "resultados" / "confirmacao_br.json"
TRABALHO = RAIZ / "artefatos_ml" / "trilha_modelo" / "confirmacao_br"

VERSAO_GERADOR = "0.3.0"
MUNDOS_CONFIRMACAO = {f"mundo{s}": s for s in (901, 902, 903, 904, 905)}
DESENVOLVIMENTO = ("mundo301", "mundo302", "mundo303", "mundo304")
DIAS_TREINO = 35
N_JOBS = 4
MARGEM = 0.056            # seção 5, item 1a: a maior amplitude entre sementes do cenário brasileiro (BR0)
TOLERANCIA = 0.001        # itens 0.6 e conferência cruzada

PASTA_CONGELADO = br1.TRABALHO / "congelado" / "brasil"
VERSAO_C1 = "lavagem-brasil-20261209T220530Z"
SHA256_C1 = "7555cf273a39f17abff83c20760246cb9ecff1e11ad8e26fec794a2241a28c0b"
VERSAO_IBM = "lavagem-20261102T083253Z"
SHA256_IBM = "f4f61451911217ee554eec7ad96a08d79554e9ccf10212cd5c40e35a67c1c5fc"
C1, IBM = "C1/42", "IBM"  # o C1 da semente 42 é o artefato congelado


class Parada(dc.Parada):
    """Conferência do item 0 que falhou: o script para antes de gerar os mundos de confirmação."""


@dataclasses.dataclass
class Pontuador:
    """Um modelo pronto para pontuar: pipeline, preparador próprio, colunas de entrada e limiar próprio."""

    pipeline: Any
    prep: PreparadorFinanceiro
    colunas: List[str]
    limiar: float

    @classmethod
    def de_modelo(cls, modelo: ModeloUnificado) -> "Pontuador":
        cab = modelo.cabeca("lavagem")
        return cls(cab.pipeline, modelo.codificadores["financeiro"], list(cab.colunas_entrada),
                   float(cab.limiar_alerta))

    def pontuar(self, mundo: Mundo, idx: np.ndarray) -> np.ndarray:
        return dc.pontuar(self.pipeline, atributos_financeiros(mundo.trans, idx, self.prep)[self.colunas])


# ---------------------------------------------------------------------------
# Conferências do item 0 (antes de gerar os mundos de confirmação)
# ---------------------------------------------------------------------------
def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.strip()


def arquivo_commitado(caminho: Path) -> str:
    """Item 0.2 e seção 7: o registro e o script estão commitados, sem mudança local. Devolve o último commit deles."""
    rel = caminho.relative_to(RAIZ).as_posix()
    if _git("status", "--porcelain", "--", rel) or not _git("log", "-1", "--format=%H", "--", rel):
        raise Parada(f"{rel} não está commitado ou tem mudança local")
    return _git("log", "-1", "--format=%H", "--", rel)


def conferir_ainda_nao_rodou(resultado: Path, pasta_mundos: Path) -> None:
    """Item 0.3: confirmação única."""
    if resultado.exists():
        raise Parada(f"a confirmação já rodou: {resultado} existe")
    if pasta_mundos.exists():
        raise Parada(f"a pasta dos mundos de confirmação já existe: {pasta_mundos}")


def conferir_artefato(pasta: Path, versao: str, sha256: str) -> ModeloUnificado:
    arq = pasta / pv.NOME_MODELO
    if not arq.is_file():
        raise Parada(f"{arq} não existe")
    obtido = dc._sha256(arq)
    if obtido != sha256:
        raise Parada(f"{arq}: SHA-256 {obtido}, diferente do registrado ({sha256})")
    modelo = ModeloUnificado.carregar(pasta)
    if modelo.cabeca("lavagem").metadados.get("versao") != versao:
        raise Parada(f"{arq}: versão {modelo.cabeca('lavagem').metadados.get('versao')}, e não {versao}")
    return modelo


def conferir_congelado(pasta: Path, versao: str, sha256: str, mundos: Mapping[str, Mundo]) -> ModeloUnificado:
    """Item 0.4: o C1 congelado e os mundos do treino dele."""
    modelo = conferir_artefato(pasta, versao, sha256)
    esperado = list(modelo.cabeca("lavagem").metadados.get("sha256_mundos") or [])
    obtido = [mundos[n].sha256 for n in br1.RECEITAS["C1"].mundos_treino]
    if obtido != esperado:
        raise Parada("os mundos 301, 303 e 304 gravados não são os do treino do C1 congelado")
    return modelo


# ---------------------------------------------------------------------------
# Modelos descritivos (seção 3), treinados nos mundos de desenvolvimento
# ---------------------------------------------------------------------------
def preparar_modelos(dev: Mapping[str, Mundo], congelado: ModeloUnificado, sementes: Sequence[int] = SEMENTES_PROTOCOLO,
                     dias: int = DIAS_TREINO, n_jobs: int = N_JOBS) -> Tuple[Dict[str, Pontuador], Dict[str, Any]]:
    """O C1 congelado, o C1 nas outras sementes e a R nas 5; confere o item 0.6 antes de treinar os descritivos."""
    rc1, rr = br1.RECEITAS["C1"], br1.RECEITAS["R"]
    at_c1 = br1.calcular_atributos(dev, rc1.mundos_treino, ["mundo302"], dias)
    at_r = br1.calcular_atributos(dev, rr.mundos_treino, [], dias)
    modelos = {C1: Pontuador.de_modelo(congelado)}

    conj = br1._conjunto(dev["mundo302"], "mundo302", dias)
    av = dc.preparar_avaliacao(conj)
    retreinado = br1.treinar(rc1, at_c1, br1.SEMENTE_CONGELAMENTO, n_jobs)
    ap_retreinado = _ap(av.y, dc.pontuar(retreinado, at_c1.validacao["mundo302"][0]), ~av.continuacao)
    ap_congelado = _ap(av.y, modelos[C1].pontuar(dev["mundo302"], conj.idx_avaliacao), ~av.continuacao)
    conferencia = {"ap_sem_continuacao_mundo302_congelado": ap_congelado,
                   "ap_sem_continuacao_mundo302_retreinado": ap_retreinado,
                   "diferenca": abs(ap_congelado - ap_retreinado), "tolerancia": TOLERANCIA}
    if conferencia["diferenca"] >= TOLERANCIA:
        raise Parada(f"o C1 treinado de novo dá {ap_retreinado:.4f} no mundo 302, e o congelado {ap_congelado:.4f}")
    dc._log(f"item 0.6: C1 congelado e treinado de novo com a mesma AP no mundo 302 ({ap_congelado:.4f})")

    for nome, r, at in (("C1", rc1, at_c1), ("R", rr, at_r)):
        for s in sementes:
            if nome == "C1" and s == br1.SEMENTE_CONGELAMENTO:
                continue
            pipe = br1.treinar(r, at, s, n_jobs)
            modelos[f"{nome}/{s}"] = Pontuador(pipe, at.prep, at.colunas, br1.limiar_da_validacao(pipe, r, at))
        dc._log(f"{nome}: modelos das sementes {', '.join(map(str, sementes))} prontos")
    return modelos, conferencia


# ---------------------------------------------------------------------------
# Medida nos mundos de confirmação (seções 4 e 5)
# ---------------------------------------------------------------------------
def juntar(avs: Mapping[str, dc.Avaliacao]) -> dc.Avaliacao:
    """Os mundos juntos, com o dia qualificado pelo mundo (os mundos têm as mesmas datas)."""
    a0 = next(iter(avs.values()))
    return dc.Avaliacao(
        "mundos_juntos",
        np.concatenate([a.y for a in avs.values()]),
        np.concatenate([a.minuto for a in avs.values()]),
        np.concatenate([np.char.add(f"{n}|", a.dia.astype(str)) for n, a in avs.items()]),
        np.concatenate([a.continuacao for a in avs.values()]),
        {k: pd.concat([a.grupos[k] for a in avs.values()], ignore_index=True) for k in a0.grupos},
        np.concatenate([a.categoria for a in avs.values()]),
    )


def blocos_por_dia_e_mundo(dia_qualificado: np.ndarray) -> List[np.ndarray]:
    """Blocos de 1 dia em cada mundo (seção 4): um bloco nunca junta o mesmo dia de mundos diferentes."""
    _, codigo = np.unique(dia_qualificado, return_inverse=True)
    return [np.flatnonzero(codigo == c) for c in range(codigo.max() + 1)]


def medir(conf: Mapping[str, Mundo], modelos: Mapping[str, Pontuador], ap_br1_mundo302: float,
          sementes: Sequence[int] = SEMENTES_PROTOCOLO, reamostras: int = REAMOSTRAS_BOOTSTRAP,
          dias: int = DIAS_TREINO, margem: float = MARGEM) -> Tuple[Dict[str, Any], Dict[str, np.ndarray]]:
    """Mede todos os modelos nos mundos de confirmação e aplica a seção 5 do registro."""
    tempos: Dict[str, float] = {}
    t0 = time.perf_counter()
    conjuntos = {n: br1._conjunto(m, n, dias) for n, m in conf.items()}
    avs = {n: dc.preparar_avaliacao(c) for n, c in conjuntos.items()}
    juntos = juntar(avs)
    todos = {**avs, "mundos_juntos": juntos}
    recortes = {n: mascaras(a) for n, a in todos.items()}

    atributos: Dict[Tuple[int, str], pd.DataFrame] = {}
    scores: Dict[str, np.ndarray] = {}
    medidas: Dict[str, Dict[str, Any]] = {}
    for nome, p in modelos.items():
        partes = []
        for n, m in conf.items():
            chave = (id(p.prep), n)
            if chave not in atributos:
                atributos[chave] = atributos_financeiros(m.trans, conjuntos[n].idx_avaliacao, p.prep)
            partes.append(dc.pontuar(p.pipeline, atributos[chave][p.colunas]))
        s = np.concatenate(partes)
        scores[nome] = s
        por, inicio = {}, 0
        for n, a in todos.items():
            v = s if n == "mundos_juntos" else s[inicio:inicio + len(a.y)]
            if n != "mundos_juntos":
                inicio += len(a.y)
            med = dc.medir(a, v, p.limiar)
            for recorte, manter in recortes[n].items():
                med[f"ap_{recorte}"] = _ap(a.y, v, manter)
            por[n] = med
        medidas[nome] = por
        dc._log(f"{nome}: AP sem continuação nos mundos juntos {por['mundos_juntos']['ap_sem_continuacao']:.4f}")
    tempos["atributos_e_medida_s"] = round(time.perf_counter() - t0, 1)

    t0 = time.perf_counter()
    manter = recortes["mundos_juntos"]["sem_continuacao"]
    blocos = blocos_por_dia_e_mundo(juntos.dia[manter])
    boot = bootstrap_pareado_ap(juntos.y[manter], {k: v[manter] for k, v in scores.items()}, blocos,
                                reamostras=reamostras)
    tempos["bootstrap_s"] = round(time.perf_counter() - t0, 1)
    dc._log(f"bootstrap: {len(blocos)} blocos, {reamostras} reamostras")

    def ap(nome: str, conjunto: str = "mundos_juntos", chave: str = "ap_sem_continuacao") -> float:
        return medidas[nome][conjunto][chave]

    # Item 1: decisão.
    dif = ap(C1) - ap(IBM)
    ic = intervalo_95(boot[C1] - boot[IBM])
    por_mundo = {n: {"c1": ap(C1, n), "ibm": ap(IBM, n), "c1_maior": bool(ap(C1, n) > ap(IBM, n))} for n in conf}
    condicoes = {"a_diferenca_maior_que_a_margem": bool(dif > margem),
                 "b_intervalo_da_diferenca_acima_de_zero": bool(ic["p2_5"] > 0),
                 "c_c1_maior_em_cada_mundo": all(v["c1_maior"] for v in por_mundo.values())}
    # Itens 2 e 3: número publicado e ganho da BR1 (descritivos).
    nomes_c1 = [f"C1/{s}" for s in sementes]
    nomes_r = [f"R/{s}" for s in sementes]
    faixa = {r: {n: resumo_entre_sementes([ap(f"{r}/{s}", n) for s in sementes]) for n in todos}
             for r in ("C1", "R")}
    prep_c1 = modelos[C1].prep  # a taxa por formato do baseline é a aprendida no treino do C1
    formato =np.concatenate([conf[n].trans["formato"].astype(str).to_numpy()[conjuntos[n].idx_avaliacao]
                              for n in conf])
    s_fmt = pd.Series(formato).map(prep_c1.taxa_formato).fillna(prep_c1.taxa_base).to_numpy()
    baselines = {"ap_sem_continuacao_taxa_por_formato": _ap(juntos.y, s_fmt, manter),
                 "prevalencia_sem_continuacao": float(juntos.y[manter].mean())}
    ibm = medidas[IBM]
    leitura = {
        "1_decisao": {"ap_c1": ap(C1), "ap_ibm": ap(IBM), "diferenca": dif, "margem": margem,
                      "intervalo_95_da_diferenca": ic, "por_mundo": por_mundo, "condicoes": condicoes,
                      "confirmacao_passa": all(condicoes.values())},
        "2_numero_publicado": {
            "ap_sem_continuacao": ap(C1), "intervalo_95": intervalo_95(boot[C1]),
            "faixa_das_5_sementes": faixa["C1"]["mundos_juntos"],
            "ap_inteira": ap(C1, chave="ap"),
            "ap_br1_mundo302_semente42": ap_br1_mundo302, "diferenca_para_a_br1": ap(C1) - ap_br1_mundo302,
            "ressalva": "confirmação, mundos 901 a 905 do gerador 0.3.0, consultados uma vez"},
        "3_ganho_da_br1": criterio_de_ganho([ap(n) for n in nomes_c1], [ap(n) for n in nomes_r],
                                            diferenca_das_medias(boot, nomes_c1, nomes_r)),
        "4_painel_hoje": {n: {k: ibm[n]["no_limiar"][k] for k in
                              ("limiar", "verdadeiros_positivos", "falsos_positivos", "precisao", "recall",
                               "falsos_alertas_por_10k")}
                          for n in todos},
    }
    leitura["5_consequencia"] = ("etapa_4_pode_seguir" if leitura["1_decisao"]["confirmacao_passa"]
                                 else "c1_nao_e_distribuido")
    contagens = {}
    for n, a in todos.items():
        pos = a.y == 1
        contagens[n] = {"linhas": int(len(a.y)), "positivos": int(pos.sum()),
                        "positivos_de_continuacao": int((a.continuacao & pos).sum()),
                        "positivos_isolados": int((a.grupos["tipologia"] == gerador.ISOLADA).sum())}
    resultado = {"avaliacao": contagens, "medidas": medidas, "faixa_entre_sementes": faixa,
                 "baselines": baselines, "leitura": leitura, "tempos": tempos}
    return resultado, scores


def conferencia_cruzada(pasta_artefatos: Path, pastas_mundos: Sequence[Path], por_mundo: Mapping[str, float],
                        juntos: float, arquivo_cfg: Path) -> Dict[str, Any]:
    """``avaliar --cenario brasil`` no C1 congelado, nos mesmos mundos: a mesma consulta, pelo código do treino."""
    lista = ", ".join(f"'{p.as_posix()}'" for p in pastas_mundos)
    arquivo_cfg.parent.mkdir(parents=True, exist_ok=True)
    arquivo_cfg.write_text(f"[geral]\npasta_artefatos = '{pasta_artefatos.as_posix()}'\nn_jobs = {N_JOBS}\n"
                           f"[brasil]\nmundos_treino = []\nmundos_avaliacao = [{lista}]\n", encoding="utf-8")
    if cli.main(["--config", str(arquivo_cfg), "avaliar", "--cenario", "brasil"]) != 0:
        return {"confere": False, "erro": "avaliar --cenario brasil falhou"}
    aval = json.loads((pasta_artefatos / cn.CENARIOS[cn.BRASIL].subpasta / "resultados" / "avaliacao_lavagem.json")
                      .read_text(encoding="utf-8"))
    difs = {n: abs(aval["por_mundo"][n]["average_precision_sem_continuacao"] - v) for n, v in por_mundo.items()}
    dif_juntos = abs(aval["teste"]["modelo_sem_continuacao"]["average_precision"] - juntos)
    return {"versao": aval["versao"], "diferencas_por_mundo": difs, "diferenca_mundos_juntos": dif_juntos,
            "tolerancia": TOLERANCIA,
            "confere": bool(max(difs.values()) < TOLERANCIA and dif_juntos < TOLERANCIA)}


# ---------------------------------------------------------------------------
# Linha de comando
# ---------------------------------------------------------------------------
def _gravar(caminho: Path, dados: Mapping[str, Any]) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=2, default=float) + "\n", encoding="utf-8")


def main() -> int:
    inicio, t0 = datetime.now(timezone.utc), time.perf_counter()
    pasta_mundos = TRABALHO / "mundos"
    try:
        if gerador.VERSAO != VERSAO_GERADOR:
            raise Parada(f"o registro usa o gerador {VERSAO_GERADOR}, e o instalado é o {gerador.VERSAO}")
        conferir_ainda_nao_rodou(RESULTADO, pasta_mundos)
        commit_registro = arquivo_commitado(REGISTRO)
        commit_script = arquivo_commitado(Path(__file__).resolve())
        br1_resultado = json.loads(br1.RESULTADO.read_text(encoding="utf-8"))
        dev = {n: ler_mundo(br1.TRABALHO / "mundos" / n) for n in DESENVOLVIMENTO}
        if dev["mundo302"].sha256 != br1_resultado["conjuntos"]["mundo302"]["sha256_transacoes"]:
            raise Parada("o mundo 302 gravado não é o da BR1")
        congelado = conferir_congelado(PASTA_CONGELADO, VERSAO_C1, SHA256_C1, dev)
        pv.garantir_modelo(RAIZ, baixar_se_preciso=False, avisar=dc._log, cenario=cn.ESTRANGEIRO)
        ibm = conferir_artefato(cn.pasta_ativa(RAIZ, cn.ESTRANGEIRO), VERSAO_IBM, SHA256_IBM)
        dc._log("itens 0.1 a 0.5: gerador, registro, etapa não rodada, C1 congelado e modelo do IBM conferidos")
        modelos, conferencia_06 = preparar_modelos(dev, congelado)
        modelos[IBM] = Pontuador.de_modelo(ibm)
    except (Parada, pv.ErroModelo, FileNotFoundError) as exc:
        dc._log(f"PARADA antes de gerar os mundos de confirmação: {exc}")
        return 2

    dc._log("gerando os mundos 901 a 905 (confirmação única)")
    try:
        gerados = br1.gerar_mundos(pasta_mundos, MUNDOS_CONFIRMACAO, br1.PARAMETROS_MUNDO)
        conf = {n: m for n, (m, _) in gerados.items()}
        ap_302 = br1_resultado["medidas"]["C1"][str(br1.SEMENTE_CONGELAMENTO)]["mundo302"]["ap_sem_continuacao"]
        resultado, scores = medir(conf, modelos, ap_302)
        cruzada = conferencia_cruzada(
            PASTA_CONGELADO.parent, [pasta_mundos / n for n in conf],
            {n: resultado["medidas"][C1][n]["ap_sem_continuacao"] for n in conf},
            resultado["medidas"][C1]["mundos_juntos"]["ap_sem_continuacao"], TRABALHO / "avaliar.toml")
    except Exception as exc:  # seção 7 do registro: falha depois de gerar os mundos vira emenda
        dc._log(f"FALHA depois de gerar os mundos de confirmação: {exc}")
        _gravar(TRABALHO / "falha.json", {"inicio_utc": inicio.strftime("%Y-%m-%dT%H:%M:%SZ"),
                                          "erro": repr(exc), "traceback": traceback.format_exc()})
        return 3
    np.savez_compressed(TRABALHO / "scores_mundos_juntos.npz", **{k.replace("/", "_"): v for k, v in scores.items()})
    conjuntos = {}
    for n, (m, sha) in gerados.items():
        corte, idx_tr, idx_av = br1._dividir(m, DIAS_TREINO)
        y = m.trans["rotulo"].to_numpy()
        conjuntos[n] = {**m.resumo(), "sha256_transacoes_como_br0": sha,
                        "dias_1_a_35": [int(len(idx_tr)), int(y[idx_tr].sum())],
                        "dias_36_a_56": [int(len(idx_av)), int(y[idx_av].sum())]}
    md_c1 = congelado.cabeca("lavagem").metadados
    saida = {
        "estudo": "confirmação única do modelo brasileiro (etapa 3 da decisão 0004)",
        "registro": REGISTRO.relative_to(RAIZ).as_posix(),
        "registro_sha256": dc._sha256(REGISTRO),
        "registro_commit": commit_registro,
        "script_commit": commit_script,
        "commit": dc._commit(),
        "inicio_utc": inicio.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "ambiente": {"python": sys.version.split()[0], "sklearn": br1.sklearn.__version__,
                     "numpy": np.__version__, "pandas": pd.__version__},
        "configuracao": {"mundos_confirmacao": MUNDOS_CONFIRMACAO, "parametros_mundo": br1.PARAMETROS_MUNDO,
                         "versao_gerador": gerador.VERSAO, "dias_treino": DIAS_TREINO,
                         "sementes": list(SEMENTES_PROTOCOLO), "reamostras_bootstrap": REAMOSTRAS_BOOTSTRAP,
                         "margem": MARGEM},
        "modelos": {
            C1: {"versao": VERSAO_C1, "sha256": SHA256_C1, "limiar": modelos[C1].limiar,
                 "mundos_treino": list(br1.RECEITAS["C1"].mundos_treino),
                 "sha256_mundos_treino": md_c1.get("sha256_mundos")},
            IBM: {"versao": VERSAO_IBM, "sha256": SHA256_IBM, "limiar": modelos[IBM].limiar,
                  "colunas": len(modelos[IBM].colunas)},
            "descritivos": {k: {"limiar": p.limiar, "colunas": len(p.colunas)} for k, p in modelos.items()
                            if k not in (C1, IBM)},
        },
        "conferencias": {"0_6_c1_retreinado_no_mundo302": conferencia_06, "cruzada_avaliar_cenario_brasil": cruzada},
        "conjuntos": conjuntos,
        **resultado,
    }
    saida["tempos"]["total_s"] = round(time.perf_counter() - t0, 1)
    _gravar(RESULTADO, saida)
    d = resultado["leitura"]["1_decisao"]
    dc._log(f"decisão: C1 {d['ap_c1']:.4f} contra IBM {d['ap_ibm']:.4f}; "
            f"{'a confirmação passa' if d['confirmacao_passa'] else 'a confirmação NÃO passa'}; "
            f"conferência cruzada {'confere' if cruzada['confere'] else 'NÃO confere'}")
    dc._log(f"resultado em {RESULTADO}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
