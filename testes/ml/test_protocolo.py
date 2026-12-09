"""Protocolo de treino e avaliação da decisão 0003 (RN-M08-v2, RN-M09-v2).

Cobre as funções de ``src/treino/protocolo.py`` (continuação de tentativa, bootstrap pareado, resumo entre sementes e
critério de ganho) e o treino pela CLI com ``separar_por_tentativa = true``, com dados sintéticos no formato do
HI-Small e um arquivo de padrões em que algumas tentativas atravessam a divisão entre treino, validação e teste.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.ml.config import carregar_config
from src.ml.ingestao import ErroDados
from src.ml.modelos import ModeloUnificado
from src.treino import cli, experimentos
from src.treino.protocolo import (
    SEMENTES_PROTOCOLO,
    blocos_de_tempo,
    bootstrap_pareado_ap,
    continuacao_de_tentativa,
    criterio_de_ganho,
    diferenca_das_medias,
    inicio_das_tentativas,
    minutos_por_bloco,
    resumo_entre_sementes,
)
from testes.ml.conftest import gerar_transacoes, nomes_contas

INICIO_SETEMBRO_2022 = 1661990400 // 60  # 01/09/2022 00:00, em minutos desde a época
DIA = 1440


# ---------------------------------------------------------------------------
# Funções puras
# ---------------------------------------------------------------------------
def _casados() -> pd.DataFrame:
    return pd.DataFrame({
        "tentativa": [0, 0, 0, 1, 1, 2, 2],
        "minuto": [100, 900, 1500, 1200, 1300, 50, 2000],
        "id_transacao": [1, 2, 3, 4, 5, 3, np.nan],  # a 3 está em duas tentativas; a última linha não casou
    })


def test_continuacao_marca_so_tentativas_iniciadas_antes_do_periodo():
    inicio = inicio_das_tentativas(_casados())
    assert inicio.to_dict() == {1: 100, 2: 100, 3: 50, 4: 1200, 5: 1200}
    ids = np.array([1, 2, 3, 4, 5, 99])  # 99 não está no arquivo de padrões
    cont = continuacao_de_tentativa(ids, _casados(), inicio_periodo=1000)
    assert cont.tolist() == [True, True, True, False, False, False]
    assert not continuacao_de_tentativa(ids, _casados(), inicio_periodo=50).any()


def test_continuacao_sem_padroes_casados_nao_exclui_nada():
    vazio = pd.DataFrame({"tentativa": [0], "minuto": [10], "id_transacao": [np.nan]})
    assert not continuacao_de_tentativa(np.arange(5), vazio, 1_000).any()


def test_blocos_de_hora_em_periodo_curto_e_de_dia_em_periodo_longo():
    dois_dias = np.arange(0, 2 * DIA, 7)
    assert minutos_por_bloco(dois_dias) == 60
    assert minutos_por_bloco(np.arange(0, 7 * DIA, 7)) == DIA  # 7 dias de calendário
    assert minutos_por_bloco(np.arange(0, 6 * DIA, 7)) == 60
    blocos = blocos_de_tempo(dois_dias, 60)
    assert len(blocos) == 48
    assert sorted(np.concatenate(blocos).tolist()) == list(range(len(dois_dias)))


def test_bootstrap_e_pareado_e_reproduzivel():
    rng = np.random.default_rng(0)
    y = (rng.random(4_000) < 0.05).astype(int)
    a = y + rng.normal(0, 0.8, len(y))
    b = y + rng.normal(0, 1.5, len(y))
    blocos = blocos_de_tempo(np.arange(len(y)) * 5, 60)
    r1 = bootstrap_pareado_ap(y, {"a": a, "copia_de_a": a.copy(), "b": b}, blocos, reamostras=30)
    r2 = bootstrap_pareado_ap(y, {"a": a, "b": b}, blocos, reamostras=30)
    assert np.array_equal(r1["a"], r1["copia_de_a"])  # mesmas reamostras para todos os modelos
    assert np.array_equal(r1["a"], r2["a"]) and np.array_equal(r1["b"], r2["b"])  # semente fixa
    assert (r1["a"] > r1["b"]).mean() > 0.9


def test_resumo_entre_sementes_e_criterio_de_ganho():
    assert SEMENTES_PROTOCOLO == (42, 7, 1234, 2026, 31415)
    ref = [0.4983, 0.4806, 0.4719, 0.4914, 0.4918]  # AP de validação da M0
    r = resumo_entre_sementes(ref)
    assert r["amplitude"] == pytest.approx(0.0264) and r["minimo"] == 0.4719 and r["maximo"] == 0.4983
    acima = [v + 0.03 for v in ref]
    assert criterio_de_ganho(acima, ref, np.full(200, 0.03))["ganho"]
    # Maior que a amplitude, mas o intervalo da diferença inclui zero: não é ganho.
    assert not criterio_de_ganho(acima, ref, np.linspace(-0.01, 0.07, 200))["ganho"]
    # Intervalo acima de zero, mas a diferença é menor que a amplitude entre sementes: não é ganho.
    pouco = [v + 0.01 for v in ref]
    assert not criterio_de_ganho(pouco, ref, np.full(200, 0.01))["ganho"]
    boot = {"c1": np.array([0.5, 0.6]), "c2": np.array([0.7, 0.8]), "r1": np.array([0.4, 0.4])}
    assert diferenca_das_medias(boot, ["c1", "c2"], ["r1"]).tolist() == pytest.approx([0.2, 0.3])


# ---------------------------------------------------------------------------
# Treino pela CLI com separação por tentativa
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def projeto(tmp_path_factory) -> Path:
    pasta = tmp_path_factory.mktemp("protocolo")
    t = gerar_transacoes(n=20_000, n_contas=300, semente=3)
    rng = np.random.default_rng(3)
    t["minuto"] = np.sort(rng.integers(0, 12 * DIA, size=len(t))) + INICIO_SETEMBRO_2022  # 01 a 12/09/2022
    nomes = nomes_contas(300)
    o = [str(nomes[c]).split("-", 1) for c in t["conta_origem"]]
    d = [str(nomes[c]).split("-", 1) for c in t["conta_destino"]]
    df = pd.DataFrame({
        "Timestamp": pd.to_datetime(t["minuto"], unit="m").dt.strftime("%Y/%m/%d %H:%M"),
        "From Bank": [b for b, _ in o], "Account": [c for _, c in o],
        "To Bank": [b for b, _ in d], "Account.1": [c for _, c in d],
        "Amount Received": t["valor_recebido"].round(2), "Receiving Currency": t["moeda_recebimento"],
        "Amount Paid": t["valor_pago"].round(2), "Payment Currency": t["moeda_pagamento"],
        "Payment Format": t["formato"], "Is Laundering": t["rotulo"],
    })
    with open(pasta / "HI-Small_Trans.csv", "w", encoding="utf-8", newline="") as fh:
        fh.write(df.to_csv(index=False, lineterminator="\n").replace("Account.1", "Account", 1))
    # Tentativas de 1,7 dia: a de 5,1 a 6,8 dias atravessa o início da validação (07/09) e a de 6,8 a 8,5 dias, o
    # do teste (09/09). Um em cada quatro positivos fica fora do arquivo de padrões (positivo sem tipologia).
    pos = df[df["Is Laundering"] == 1].copy()
    pos["tentativa"] = (t.loc[pos.index, "minuto"] - INICIO_SETEMBRO_2022) // int(1.7 * DIA)
    pos = pos[np.arange(len(pos)) % 4 != 0]
    linhas = []
    for tent, grupo in pos.groupby("tentativa"):
        linhas.append(f"BEGIN LAUNDERING ATTEMPT - STACK:  tentativa {tent}")
        for r in grupo.itertuples(index=False):
            linhas.append(f"{r.Timestamp},{r[1]},{r[2]},{r[3]},{r[4]},{r[5]:.2f},{r[6]},{r[7]:.2f},{r[8]},{r[9]},1")
        linhas += ["END LAUNDERING ATTEMPT - STACK", ""]
    (pasta / "HI-Small_Patterns.txt").write_text("\n".join(linhas), encoding="utf-8")
    base = ('[geral]\npasta_artefatos = "{pasta}"\npasta_docs = "docs"\nn_jobs = 1\n'
            '[financeiro]\ntransacoes = "HI-Small_Trans.csv"\ngrade = "rapida"\n')
    (pasta / "cfg.toml").write_text(base.format(pasta="artefatos") + 'padroes = "HI-Small_Patterns.txt"\n'
                                    "separar_por_tentativa = true\n", encoding="utf-8")
    (pasta / "cfg_sem_padroes.toml").write_text(base.format(pasta="artefatos_sem_padroes")
                                                + "separar_por_tentativa = true\n", encoding="utf-8")
    return pasta


def test_treino_com_separacao_escolhe_pela_ap_sem_continuacao(projeto: Path):
    assert cli.main(["--config", str(projeto / "cfg.toml"), "treinar"]) == 0
    cab = ModeloUnificado.carregar(projeto / "artefatos").cabeca("lavagem")
    meta = cab.metadados
    assert meta["separar_por_tentativa"] is True
    assert "sem a continuação" in meta["criterio_selecao"]
    info = meta["continuacao_validacao"]
    assert info["positivos_excluidos"] > 0 and info["positivos_restantes"] > 0
    rel = json.loads((projeto / "artefatos" / "resultados" / "treino_lavagem.json").read_text(encoding="utf-8"))
    assert rel["separacao_por_tentativa"] == info
    grade = rel["grade_validacao"]
    assert all("average_precision_sem_continuacao" in g["validacao"] for g in grade)
    candidatos = [g for g in grade if g["familia"] != "baseline"]
    melhor = max(candidatos, key=lambda g: g["validacao"]["average_precision_sem_continuacao"])
    assert rel["escolhido"]["nome"] == melhor["nome"]
    assert meta["ap_validacao_sem_continuacao"] == melhor["validacao"]["average_precision_sem_continuacao"]


def test_avaliacao_com_separacao_mede_o_teste_sem_continuacao(projeto: Path):
    if not (projeto / "artefatos" / "modelo_unificado.joblib").is_file():
        assert cli.main(["--config", str(projeto / "cfg.toml"), "treinar"]) == 0
    assert cli.main(["--config", str(projeto / "cfg.toml"), "avaliar"]) == 0
    aval = json.loads((projeto / "artefatos" / "resultados" / "avaliacao_lavagem.json").read_text(encoding="utf-8"))
    teste = aval["teste"]
    sep = teste["separacao_por_tentativa"]
    assert sep["positivos_excluidos"] > 0
    assert teste["modelo_sem_continuacao"]["n"] == teste["modelo"]["n"] - sep["linhas_excluidas"]
    assert teste["modelo_sem_continuacao"]["positivos"] == sep["positivos_restantes"]


def test_separacao_exige_o_arquivo_de_padroes(projeto: Path):
    cfg = carregar_config(projeto / "cfg_sem_padroes.toml")
    with pytest.raises(ErroDados, match="exige o arquivo de padrões"):
        experimentos.treinar_lavagem(cfg)
