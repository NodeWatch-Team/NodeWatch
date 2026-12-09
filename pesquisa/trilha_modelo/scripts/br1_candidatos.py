"""BR1: candidatos do modelo brasileiro no gerador 0.3.0 (etapa 1 da decisão 0004).

O plano está em ``pesquisa/trilha_modelo/BR1_REGISTRO.md``, commitado antes da execução. O script:

1. confere a versão do gerador (0.3.0);
2. gera os mundos 301, 302, 303 e 304 (56 dias, 80 tentativas) em ``artefatos_ml/trilha_modelo/br1/mundos/``,
   confere o SHA-256 do 301 e do 302 com o da BR0 e lê cada mundo pelo ``src/treino/mundos.py``;
3. calcula os atributos G2 com o preparador do ``src/treino/brasil.py`` (real como moeda base), ajustado no treino
   dos mundos de cada modelo;
4. treina a referência R com as 5 sementes e para se a média sair da faixa da BR0 (item 0 da seção 6);
5. treina os candidatos C1 a C4, mede todos nos mundos 301 e 302, faz o bootstrap pareado e aplica a seção 6.

Com ``--congelar``, depois do relatório, treina o candidato brasileiro pelo ``src/treino/`` (``treinar --cenario
brasil``) com a semente 42 e confere a AP dele no mundo 301 (seção 7).

Uso::

    python pesquisa/trilha_modelo/scripts/br1_candidatos.py
    python pesquisa/trilha_modelo/scripts/br1_candidatos.py --congelar

Grava ``pesquisa/trilha_modelo/resultados/br1_candidatos.json`` (e ``br1_congelamento.json``, com ``--congelar``),
versionados, e os mundos, os scores e o modelo congelado em ``artefatos_ml/trilha_modelo/br1/`` (ignorado pelo Git).
"""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import io
import json
import platform
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

import joblib
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

import dois_cenarios as dc  # noqa: E402  (põe a raiz e o gerador no caminho)
import sklearn  # noqa: E402

from br0_referencia import _ap, mascaras  # noqa: E402  (os mesmos recortes da BR0)
from dois_cenarios import gerador  # noqa: E402
from src.ml.modelos import PARAMS_RF_REFERENCIA, ModeloUnificado, recriar_estimador  # noqa: E402
from src.ml.preparacao import (  # noqa: E402
    REPRESENTACAO_G2,
    PreparadorFinanceiro,
    amostrar_treino_financeiro,
    atributos_financeiros,
    montar_pipeline_financeiro,
)
from src.ml.provisionamento import NOME_MODELO  # noqa: E402
from src.treino import cli  # noqa: E402
from src.treino.avaliacao import limiar_max_f1  # noqa: E402
from src.treino.brasil import _dividir  # noqa: E402  (a mesma divisão do treino do modelo a distribuir)
from src.treino.mundos import Mundo, ler_mundo  # noqa: E402
from src.treino.protocolo import (  # noqa: E402
    REAMOSTRAS_BOOTSTRAP,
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
PASTA = RAIZ / "pesquisa" / "trilha_modelo"
REGISTRO = PASTA / "BR1_REGISTRO.md"
RESULTADO = PASTA / "resultados" / "br1_candidatos.json"
CONGELAMENTO = PASTA / "resultados" / "br1_congelamento.json"
BR0 = PASTA / "resultados" / "br0_03_referencia.json"
TRABALHO = RAIZ / "artefatos_ml" / "trilha_modelo" / "br1"

VERSAO_GERADOR = "0.3.0"
PARAMETROS_MUNDO: Dict[str, Any] = {"dias": 56, "tentativas": 80}
MUNDOS = {"mundo301": 301, "mundo302": 302, "mundo303": 303, "mundo304": 304}
AVALIACAO = ("mundo301", "mundo302")  # o primeiro é o principal; o segundo é o outro mundo
DIAS_TREINO = 35
MOEDA_BASE = "Brazil Real"
COLUNAS_G2 = 34
N_JOBS = 4
SEMENTE_CONGELAMENTO = 42
TOLERANCIA_CONGELAMENTO = 0.001


@dataclasses.dataclass(frozen=True)
class Receita:
    """Um modelo da seção 4 do registro: mundos de treino, família, parâmetros e fração de negativos."""

    nome: str
    descricao: str
    mundos_treino: Tuple[str, ...]
    familia: str
    params: Mapping[str, Any]
    fracao_negativos: float

    def resumo(self) -> Dict[str, Any]:
        return {"descricao": self.descricao, "mundos_treino": list(self.mundos_treino), "familia": self.familia,
                "params": dict(self.params), "fracao_negativos_treino": self.fracao_negativos}


_RF = dict(PARAMS_RF_REFERENCIA)
# Seção 4 do registro. A R vem primeiro: o item 0 é conferido antes de treinar os candidatos.
RECEITAS: Dict[str, Receita] = {
    "R": Receita("R", "referência refeita (BR-G2 da BR0)", ("mundo301",), "random_forest", _RF, 0.2),
    "C1": Receita("C1", "três mundos no treino", ("mundo301", "mundo303", "mundo304"), "random_forest", _RF, 0.2),
    "C2": Receita("C2", "folha menor", ("mundo301",), "random_forest", {**_RF, "min_samples_leaf": 10}, 0.2),
    "C3": Receita("C3", "boosting", ("mundo301",), "hist_gradient_boosting",
                  {"max_iter": 300, "learning_rate": 0.1, "max_leaf_nodes": 31, "l2_regularization": 1.0}, 0.2),
    "C4": Receita("C4", "todos os negativos", ("mundo301",), "random_forest", _RF, 1.0),
}


class Parada(dc.Parada):
    """Conferência do item 0 que falhou; ``parcial`` guarda o que foi medido até ali."""

    def __init__(self, mensagem: str, parcial: Optional[Dict[str, Any]] = None):
        super().__init__(mensagem)
        self.parcial = parcial or {}


# ---------------------------------------------------------------------------
# Mundos (seção 2 do registro)
# ---------------------------------------------------------------------------
def sha256_como_br0(transacoes: pd.DataFrame) -> str:
    """SHA-256 das transações calculado como na BR0 (CSV em memória, antes de gravar)."""
    return hashlib.sha256(transacoes.to_csv(index=False).encode("utf-8")).hexdigest()


def gerar_mundos(pasta: Path, mundos: Mapping[str, int],
                 parametros: Mapping[str, Any]) -> Dict[str, Tuple[Mundo, str]]:
    """Gera e grava cada mundo com o gerador e o lê pelo ``src/treino/mundos.py``."""
    saida: Dict[str, Tuple[Mundo, str]] = {}
    for nome, semente in mundos.items():
        destino = pasta / nome
        if destino.exists():
            shutil.rmtree(destino)
        p = gerador.Parametros(**{**parametros, "semente": semente})
        dados = gerador.gerar(p)
        sha = sha256_como_br0(dados["transacoes"])
        gerador.salvar(destino, p, dados)
        m = ler_mundo(destino)
        dc._log(f"{nome}: {len(m.trans):,} transações, {int(m.trans['rotulo'].sum()):,} de lavagem")
        saida[nome] = (m, sha)
    return saida


def conferir_br0(gerados: Mapping[str, Tuple[Mundo, str]], esperado: Mapping[str, str]) -> Dict[str, str]:
    """Item 0.2: os mundos 301 e 302 têm as transações da BR0."""
    for nome, sha in esperado.items():
        obtido = gerados[nome][1]
        if obtido != sha:
            raise Parada(f"{nome}: SHA-256 das transações {obtido}, diferente do da BR0 ({sha})")
    return dict(esperado)


# ---------------------------------------------------------------------------
# Atributos e treino (seções 3 e 4 do registro), com as funções do src/treino/brasil.py
# ---------------------------------------------------------------------------
@dataclasses.dataclass
class Atributos:
    """Atributos G2 de um preparador ajustado no treino de um conjunto de mundos."""

    prep: PreparadorFinanceiro
    treino: Dict[str, Tuple[pd.DataFrame, np.ndarray]]      # treino inteiro de cada mundo de treino
    validacao: Dict[str, Tuple[pd.DataFrame, np.ndarray]]   # do dia de corte em diante

    @property
    def colunas(self) -> List[str]:
        return list(next(iter(self.treino.values()))[0].columns)


def calcular_atributos(mundos: Mapping[str, Mundo], treino: Sequence[str], avaliacao: Sequence[str],
                       dias: int) -> Atributos:
    partes = {n: _dividir(mundos[n], dias) for n in dict.fromkeys([*treino, *avaliacao])}
    trans_treino = pd.concat([mundos[n].trans.iloc[partes[n][1]] for n in treino], ignore_index=True)
    prep = PreparadorFinanceiro.ajustar(trans_treino, moeda_base=MOEDA_BASE, representacao=REPRESENTACAO_G2)
    tr, va = {}, {}
    for n, (_, idx_tr, idx_va) in partes.items():
        y = mundos[n].trans["rotulo"].to_numpy().astype(int)
        if n in treino:
            tr[n] = (atributos_financeiros(mundos[n].trans, idx_tr, prep), y[idx_tr])
        va[n] = (atributos_financeiros(mundos[n].trans, idx_va, prep), y[idx_va])
    return Atributos(prep, tr, va)


def treinar(receita: Receita, at: Atributos, semente: int, n_jobs: int) -> Any:
    """A amostra e o ajuste do ``treinar_brasil``: por mundo, todos os positivos e a fração dos negativos, com peso."""
    Xs, ys, ws = [], [], []
    for n in receita.mundos_treino:
        X, y = at.treino[n]
        rel, w = amostrar_treino_financeiro(y, receita.fracao_negativos, semente)
        Xs.append(X.iloc[rel])
        ys.append(y[rel])
        ws.append(w)
    estimador = recriar_estimador(receita.familia, dict(receita.params), semente, n_jobs)
    pipe = montar_pipeline_financeiro(estimador, linear=False)
    pipe.fit(pd.concat(Xs, ignore_index=True), np.concatenate(ys), modelo__sample_weight=np.concatenate(ws))
    return pipe


def limiar_da_validacao(pipe: Any, receita: Receita, at: Atributos) -> float:
    """Máximo F1 na validação dos mundos de treino do modelo, juntos, como no ``treinar_brasil``."""
    s = np.concatenate([dc.pontuar(pipe, at.validacao[n][0]) for n in receita.mundos_treino])
    y = np.concatenate([at.validacao[n][1] for n in receita.mundos_treino])
    return float(limiar_max_f1(y, s)["limiar"])


def _tamanho(pipe: Any) -> int:
    buf = io.BytesIO()
    joblib.dump(pipe, buf)
    return buf.tell()


def _conjunto(m: Mundo, nome: str, dias: int) -> dc.Conjunto:
    corte, idx_tr, idx_av = _dividir(m, dias)
    return dc.Conjunto(nome, "brasil", m.trans, m.casados, idx_tr, idx_av, corte, {})


# ---------------------------------------------------------------------------
# Execução e leitura (seções 5 e 6 do registro)
# ---------------------------------------------------------------------------
def executar(mundos: Mapping[str, Mundo], referencia_br0: Mapping[str, Any],
             receitas: Mapping[str, Receita] = RECEITAS, sementes: Sequence[int] = SEMENTES_PROTOCOLO,
             reamostras: int = REAMOSTRAS_BOOTSTRAP, dias: int = DIAS_TREINO,
             n_jobs: int = N_JOBS) -> Tuple[Dict[str, Any], Dict[str, Dict[str, np.ndarray]]]:
    """Treina a R e os candidatos com cada semente, mede nos mundos 301 e 302 e aplica a seção 6 do registro.

    ``referencia_br0`` traz a faixa das sementes da BR0 (``faixa``), a linha da decisão 0004 (``linha_0004``) e a
    AP de cada semente da BR0 (``por_semente``).
    """
    principal, outro = AVALIACAO
    tempos: Dict[str, float] = {}
    avaliacao = {n: _conjunto(mundos[n], n, dias) for n in AVALIACAO}
    av = {n: dc.preparar_avaliacao(c) for n, c in avaliacao.items()}
    recortes = {n: mascaras(a) for n, a in av.items()}
    cache: Dict[Tuple[str, ...], Atributos] = {}
    medidas: Dict[str, Dict[str, Dict[str, Any]]] = {}
    custo: Dict[str, Dict[str, Any]] = {}
    scores: Dict[str, Dict[str, np.ndarray]] = {n: {} for n in AVALIACAO}
    t_atributos = t_treino = 0.0

    def valores(r: str, n: str, chave: str = "ap_sem_continuacao") -> List[float]:
        return [medidas[r][str(s)][n][chave] for s in sementes]

    for nome, r in receitas.items():
        if r.mundos_treino not in cache:
            t0 = time.perf_counter()
            cache[r.mundos_treino] = calcular_atributos(mundos, r.mundos_treino, AVALIACAO, dias)
            t_atributos += time.perf_counter() - t0
            dc._log(f"atributos de {', '.join(r.mundos_treino)}: {len(cache[r.mundos_treino].colunas)} colunas "
                    f"({time.perf_counter() - t0:.0f} s)")
        at = cache[r.mundos_treino]
        if len(at.colunas) != COLUNAS_G2 or "moeda_diferente" not in at.colunas:
            raise Parada(f"G2 com {len(at.colunas)} colunas (o registro pede {COLUNAS_G2}, com moeda_diferente)")
        medidas[nome], segundos, tamanho = {}, [], None
        t0 = time.perf_counter()
        for s in sementes:
            t1 = time.perf_counter()
            pipe = treinar(r, at, s, n_jobs)
            segundos.append(round(time.perf_counter() - t1, 1))
            limiar = limiar_da_validacao(pipe, r, at)
            por: Dict[str, Any] = {}
            for n in AVALIACAO:
                v = dc.pontuar(pipe, at.validacao[n][0])
                m = dc.medir(av[n], v, limiar)
                for recorte, manter in recortes[n].items():
                    m[f"ap_{recorte}"] = _ap(av[n].y, v, manter)
                por[n] = m
                scores[n][f"{nome}/{s}"] = v
            medidas[nome][str(s)] = por
            if s == SEMENTE_CONGELAMENTO:
                tamanho = _tamanho(pipe)
            dc._log(f"{nome}/{s}: AP sem continuação " + ", ".join(
                f"{n}={por[n]['ap_sem_continuacao']:.4f}" for n in AVALIACAO) + f" ({segundos[-1]:.0f} s)")
        t_treino += time.perf_counter() - t0
        custo[nome] = {"segundos_treino": segundos, "segundos_treino_media": float(np.mean(segundos)),
                       "bytes_modelo_semente_42": tamanho}
        if nome == "R":
            media = float(np.mean(valores("R", principal)))
            lo, hi = referencia_br0["faixa"]
            if not lo <= media <= hi:
                raise Parada(f"a R teve média {media:.4f} no {principal}, fora da faixa da BR0 ({lo:.4f} a {hi:.4f})",
                             {"medidas": medidas, "custo": custo})
            dc._log(f"item 0: a R tem média {media:.4f}, dentro da faixa da BR0 ({lo:.4f} a {hi:.4f})")
    tempos["atributos_s"] = round(t_atributos, 1)
    tempos["treino_e_medida_s"] = round(t_treino, 1)

    taxa, base = dc.taxa_da_categoria(avaliacao[principal])
    baselines = {n: {
        "ap_sem_continuacao_taxa_da_categoria": _ap(
            a.y, pd.Series(a.categoria).map(taxa).fillna(base).to_numpy(), recortes[n]["sem_continuacao"]),
        "prevalencia_sem_continuacao": float(a.y[recortes[n]["sem_continuacao"]].mean())}
        for n, a in av.items()}

    t0 = time.perf_counter()
    boot: Dict[str, Dict[str, np.ndarray]] = {}
    for n, a in av.items():
        manter = recortes[n]["sem_continuacao"]
        minuto = a.minuto[manter]
        blocos = blocos_de_tempo(minuto, minutos_por_bloco(minuto))
        boot[n] = bootstrap_pareado_ap(a.y[manter], {k: v[manter] for k, v in scores[n].items()}, blocos,
                                       reamostras=reamostras)
        dc._log(f"bootstrap {n}: {len(blocos)} blocos, {reamostras} reamostras")
    tempos["bootstrap_s"] = round(time.perf_counter() - t0, 1)

    def nomes(r: str) -> List[str]:
        return [f"{r}/{s}" for s in sementes]

    variacao: Dict[str, Dict[str, Any]] = {}
    for r in receitas:
        variacao[r] = {}
        for n in AVALIACAO:
            v: Dict[str, Any] = {f"ap_{c}": resumo_entre_sementes(valores(r, n, f"ap_{c}"))
                                 for c in ("sem_continuacao", "sem_continuacao_sem_isoladas", "so_isoladas")}
            v["ap_sem_continuacao_ic95_da_media"] = intervalo_95(np.mean([boot[n][k] for k in nomes(r)], axis=0))
            v["ap"] = resumo_entre_sementes(valores(r, n, "ap"))
            por_semente = [medidas[r][str(s)][n] for s in sementes]
            v["limiar"] = resumo_entre_sementes([m["limiar"] for m in por_semente])
            v["precisao_no_limiar"] = resumo_entre_sementes([m["no_limiar"]["precisao"] for m in por_semente])
            v["recall_no_limiar"] = resumo_entre_sementes([m["no_limiar"]["recall"] for m in por_semente])
            v["alertas_no_limiar"] = resumo_entre_sementes(
                [m["no_limiar"]["verdadeiros_positivos"] + m["no_limiar"]["falsos_positivos"] for m in por_semente])
            variacao[r][n] = v

    ref = variacao["R"][principal]["ap_sem_continuacao"]
    br0_sementes = referencia_br0.get("por_semente") or {}
    linha = float(referencia_br0["linha_0004"])
    ganho: Dict[str, Any] = {}
    for c in receitas:
        if c == "R":
            continue
        crit = criterio_de_ganho(valores(c, principal), valores("R", principal),
                                 diferenca_das_medias(boot[principal], nomes(c), nomes("R")))
        media = float(np.mean(valores(c, principal)))
        dif_outro = float(np.mean(valores(c, outro)) - np.mean(valores("R", outro)))
        condicoes = {
            "a_media_acima_da_linha_0004": bool(media > linha),
            "b_diferenca_maior_que_amplitude_da_R": bool(crit["diferenca_media"] > crit["amplitude_referencia"]),
            "c_intervalo_da_diferenca_acima_de_zero": bool(crit["intervalo_95"]["p2_5"] > 0),
            "d_nao_perde_no_outro_mundo": bool(dif_outro >= 0),
        }
        ganho[c] = {"media": media, "linha_0004": linha, **crit,
                    "diferenca_no_outro_mundo": dif_outro,
                    "intervalo_95_da_diferenca_no_outro_mundo": intervalo_95(
                        diferenca_das_medias(boot[outro], nomes(c), nomes("R"))),
                    "condicoes": condicoes, "ganha": all(condicoes.values())}
    vencedores = sorted((c for c, g in ganho.items() if g["ganha"]), key=lambda c: -ganho[c]["media"])
    leitura = {
        "0_conferencia": {"versao_gerador": gerador.VERSAO, "colunas_g2": len(cache[("mundo301",)].colunas),
                          "moeda_diferente_no_g2": "moeda_diferente" in cache[("mundo301",)].colunas,
                          "faixa_br0": list(referencia_br0["faixa"]), "media_R": ref["media"],
                          "R_dentro_da_faixa": True},
        "1_referencia_refeita": {
            "ap_sem_continuacao": ref,
            "ic95_da_media": variacao["R"][principal]["ap_sem_continuacao_ic95_da_media"],
            "br0_por_semente": {str(s): br0_sementes.get(str(s)) for s in sementes},
            "R_por_semente": {str(s): medidas["R"][str(s)][principal]["ap_sem_continuacao"] for s in sementes},
        },
        "2_ganho": ganho,
        "3_isoladas": {r: variacao[r][principal]["ap_so_isoladas"]["media"] for r in receitas},
        "4_consequencia": {"vencedores": vencedores,
                           "candidato_brasileiro": vencedores[0] if vencedores else "R"},
    }
    contagens = {}
    for n in AVALIACAO:
        a = av[n]
        pos = a.y == 1
        contagens[n] = {"linhas": int(len(a.y)), "positivos": int(pos.sum()),
                        "positivos_de_continuacao": int((a.continuacao & pos).sum()),
                        "positivos_isolados": int((a.grupos["tipologia"] == gerador.ISOLADA).sum())}
    resultado = {
        "colunas_g2": cache[("mundo301",)].colunas,
        "avaliacao": contagens,
        "medidas": medidas,
        "custo": custo,
        "baselines": baselines,
        "variacao_entre_sementes": variacao,
        "leitura": leitura,
        "tempos": tempos,
    }
    return resultado, scores


# ---------------------------------------------------------------------------
# Congelamento (seção 7 do registro)
# ---------------------------------------------------------------------------
def congelar(resultado: Mapping[str, Any], pasta_mundos: Path, destino: Path, dias: int = DIAS_TREINO,
             n_jobs: int = N_JOBS) -> Dict[str, Any]:
    """Treina o candidato brasileiro pelo ``src/treino/`` (semente 42) e confere a AP dele no mundo 301."""
    nome = resultado["leitura"]["4_consequencia"]["candidato_brasileiro"]
    r = RECEITAS[nome]
    if (r.familia, dict(r.params)) != ("random_forest", dict(PARAMS_RF_REFERENCIA)):
        raise Parada(f"{nome} precisa de uma opção que o src/treino/ ainda não tem (seção 7, item 2 do registro)")
    if destino.exists():
        shutil.rmtree(destino)
    destino.mkdir(parents=True)
    lista = ", ".join(f"'{(pasta_mundos / n).as_posix()}'" for n in r.mundos_treino)
    cfg = destino / "congelamento.toml"
    cfg.write_text(f"[geral]\npasta_artefatos = '{destino.as_posix()}'\nsemente = {SEMENTE_CONGELAMENTO}\n"
                   f"n_jobs = {n_jobs}\n[brasil]\nmundos_treino = [{lista}]\nmundos_avaliacao = []\n"
                   f"dias_treino = {dias}\nmoeda_base = '{MOEDA_BASE}'\n"
                   f"fracao_negativos_treino = {r.fracao_negativos}\ngrade = 'referencia'\n", encoding="utf-8")
    if cli.main(["--config", str(cfg), "treinar", "--cenario", "brasil"]) != 0:
        raise Parada("o treino do src/treino/ falhou")
    pasta = destino / "brasil"
    modelo = ModeloUnificado.carregar(pasta)
    cab, prep = modelo.cabeca("lavagem"), modelo.codificadores["financeiro"]
    principal = AVALIACAO[0]
    m = ler_mundo(pasta_mundos / principal)
    conj = _conjunto(m, principal, dias)
    a = dc.preparar_avaliacao(conj)
    s = dc.pontuar(cab.pipeline, atributos_financeiros(m.trans, conj.idx_avaliacao, prep)[prep.colunas])
    ap = _ap(a.y, s, ~a.continuacao)
    esperado = resultado["medidas"][nome][str(SEMENTE_CONGELAMENTO)][principal]["ap_sem_continuacao"]
    dif = abs(ap - esperado)
    return {"candidato": nome, "receita": r.resumo(), "semente": SEMENTE_CONGELAMENTO,
            "versao": cab.metadados["versao"], "pasta": pasta.relative_to(RAIZ).as_posix()
            if pasta.is_relative_to(RAIZ) else pasta.as_posix(),
            "sha256_modelo": dc._sha256(pasta / NOME_MODELO), "limiar": float(cab.limiar_alerta),
            "sha256_mundos": cab.metadados["sha256_mundos"],
            "ap_sem_continuacao_mundo301": ap, "ap_sem_continuacao_esperada": esperado, "diferenca": dif,
            "tolerancia": TOLERANCIA_CONGELAMENTO, "confere": bool(dif < TOLERANCIA_CONGELAMENTO)}


# ---------------------------------------------------------------------------
# Linha de comando
# ---------------------------------------------------------------------------
def _cabecalho(inicio: datetime) -> Dict[str, Any]:
    return {
        "estudo": "br1_candidatos (etapa 1 da decisão 0004)",
        "registro": REGISTRO.relative_to(RAIZ).as_posix(),
        "registro_sha256": dc._sha256(REGISTRO),
        "commit": dc._commit(),
        "inicio_utc": inicio.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "ambiente": {"python": platform.python_version(), "sklearn": sklearn.__version__,
                     "numpy": np.__version__, "pandas": pd.__version__, "sistema": platform.platform()},
    }


def _gravar(caminho: Path, dados: Mapping[str, Any]) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=2, default=float) + "\n", encoding="utf-8")


def referencia_da_br0() -> Dict[str, Any]:
    br0 = json.loads(BR0.read_text(encoding="utf-8"))
    ref = br0["leitura"]["1_referencia"]["ap_sem_continuacao"]
    return {"faixa": (ref["minimo"], ref["maximo"]), "linha_0004": ref["media"] + ref["amplitude"],
            "media": ref["media"], "amplitude": ref["amplitude"],
            "por_semente": {s: v["mundo301"]["ap_sem_continuacao"] for s, v in br0["medidas"]["BR-G2"].items()},
            "sha256_transacoes": {n: br0["conjuntos"][n]["contagens"]["sha256_transacoes"] for n in AVALIACAO}}


def _main_executar() -> int:
    inicio, t0 = datetime.now(timezone.utc), time.perf_counter()
    referencia = referencia_da_br0()
    TRABALHO.mkdir(parents=True, exist_ok=True)
    try:
        gerados = gerar_mundos(TRABALHO / "mundos", MUNDOS, PARAMETROS_MUNDO)
        conferido = conferir_br0(gerados, referencia["sha256_transacoes"])
        dc._log("item 0: mundos 301 e 302 com as transações da BR0")
        mundos = {n: m for n, (m, _) in gerados.items()}
        resultado, scores = executar(mundos, referencia)
    except Parada as exc:
        dc._log(f"PARADA: {exc}")
        _gravar(TRABALHO / "parada.json", {**_cabecalho(inicio), "parada": str(exc), **exc.parcial})
        return 2
    for n, a in scores.items():
        np.savez_compressed(TRABALHO / f"scores_{n}.npz", **{k.replace("/", "_"): v for k, v in a.items()})
    resultado["leitura"]["0_conferencia"]["sha256_br0_conferido"] = conferido
    conjuntos = {}
    for n, (m, sha) in gerados.items():
        corte, idx_tr, idx_av = _dividir(m, DIAS_TREINO)
        y = m.trans["rotulo"].to_numpy()
        conjuntos[n] = {**m.resumo(), "sha256_transacoes_como_br0": sha,
                        "treino": [int(len(idx_tr)), int(y[idx_tr].sum())],
                        "avaliacao": [int(len(idx_av)), int(y[idx_av].sum())]}
    saida = {
        **_cabecalho(inicio),
        "configuracao": {"receitas": {k: r.resumo() for k, r in RECEITAS.items()},
                         "sementes": list(SEMENTES_PROTOCOLO), "parametros_mundo": PARAMETROS_MUNDO,
                         "versao_gerador": gerador.VERSAO, "dias_treino": DIAS_TREINO, "moeda_base": MOEDA_BASE,
                         "reamostras_bootstrap": REAMOSTRAS_BOOTSTRAP,
                         "referencia_br0": {k: v for k, v in referencia.items() if k != "sha256_transacoes"}},
        "conjuntos": conjuntos,
        **resultado,
    }
    saida["tempos"]["total_s"] = round(time.perf_counter() - t0, 1)
    _gravar(RESULTADO, saida)
    c = resultado["leitura"]["4_consequencia"]
    dc._log(f"vencedores: {c['vencedores'] or 'nenhum'}; candidato brasileiro: {c['candidato_brasileiro']}")
    dc._log(f"resultado em {RESULTADO}")
    return 0


def _main_congelar() -> int:
    inicio = datetime.now(timezone.utc)
    if not RESULTADO.exists():
        dc._log(f"PARADA: rode a etapa antes de congelar ({RESULTADO} não existe).")
        return 2
    resultado = json.loads(RESULTADO.read_text(encoding="utf-8"))
    try:
        nome = resultado["leitura"]["4_consequencia"]["candidato_brasileiro"]
        for n in dict.fromkeys([*RECEITAS[nome].mundos_treino, AVALIACAO[0]]):
            sha = ler_mundo(TRABALHO / "mundos" / n).sha256
            if sha != resultado["conjuntos"][n]["sha256_transacoes"]:
                raise Parada(f"{n}: o mundo gravado não é o da execução registrada")
        saida = congelar(resultado, TRABALHO / "mundos", TRABALHO / "congelado")
    except Parada as exc:
        dc._log(f"PARADA: {exc}")
        return 2
    _gravar(CONGELAMENTO, {**_cabecalho(inicio), "resultado_da_etapa": RESULTADO.relative_to(RAIZ).as_posix(),
                           **saida})
    dc._log(f"congelado {saida['candidato']} ({saida['versao']}); AP no mundo 301 {saida['ap_sem_continuacao_mundo301']:.4f}"
            f" contra {saida['ap_sem_continuacao_esperada']:.4f}: {'confere' if saida['confere'] else 'NÃO confere'}")
    return 0 if saida["confere"] else 2


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--congelar", action="store_true",
                    help="treina o candidato brasileiro pelo src/treino/ e confere (seção 7 do registro)")
    args = ap.parse_args()
    if gerador.VERSAO != VERSAO_GERADOR:
        dc._log(f"PARADA: o registro usa o gerador {VERSAO_GERADOR}, e o instalado é o {gerador.VERSAO}.")
        return 2
    return _main_congelar() if args.congelar else _main_executar()


if __name__ == "__main__":
    sys.exit(main())
