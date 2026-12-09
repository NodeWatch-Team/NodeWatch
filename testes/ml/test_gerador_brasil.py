"""Gerador de dados brasileiros (``pesquisa/gerador_brasil``) e funções da M0 da trilha do modelo.

Tudo com dados inventados e pequenos: nada aqui precisa do HI-Small (RN-O06).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "pesquisa" / "gerador_brasil"))
sys.path.insert(0, str(RAIZ / "pesquisa" / "trilha_modelo" / "scripts"))

import gerar_dados as g  # noqa: E402
import m0_referencia as m0  # noqa: E402

from src.painel.datasets import validar_arquivo  # noqa: E402

PEQUENO = g.Parametros(clientes=400, dias=14, tentativas=12, semente=7)


@pytest.fixture(scope="module")
def mundo():
    return g.gerar(PEQUENO)


def test_mesma_semente_gera_os_mesmos_dados(mundo):
    outra = g.gerar(PEQUENO)
    for nome in ("transacoes", "contas", "padroes"):
        pd.testing.assert_frame_equal(mundo[nome], outra[nome])
    diferente = g.gerar(g.Parametros(**{**PEQUENO.__dict__, "semente": 8}))
    assert not diferente["transacoes"].equals(mundo["transacoes"])


def test_arquivo_gerado_passa_na_validacao_do_painel(mundo, tmp_path):
    manifesto = g.salvar(tmp_path, PEQUENO, mundo, banco_visao=9001, formatos_ibm=True)
    for arquivo in ("transacoes.csv", "transacoes_formatos_ibm.csv", "transacoes_banco_9001.csv"):
        r = validar_arquivo(tmp_path / arquivo)
        assert r["formato"] == "transacao_hismall_v1"
        assert r["problemas"] == [] and r["linhas"]["recusadas"] == 0
    r = validar_arquivo(tmp_path / "transacoes.csv")
    assert r["rotulo"]["positivos"] == len(mundo["padroes"]) == manifesto["contagens"]["lavagem"]
    assert {f["valor"] for f in r["formatos_pagamento"]} <= set(g.FORMATOS)
    ibm = validar_arquivo(tmp_path / "transacoes_formatos_ibm.csv")
    assert {f["valor"] for f in ibm["formatos_pagamento"]} <= set(g.FORMATOS_IBM.values())


def test_rotulo_coincide_com_os_padroes_e_todas_as_tipologias_aparecem(mundo):
    t, pad = mundo["transacoes"], mundo["padroes"]
    assert set(t.loc[t["rotulo"] == 1, "id_transacao"]) == set(pad["id_transacao"])
    assert set(pad["tipologia"]) == set(g.TIPOLOGIAS) | {g.ISOLADA}
    descobertas = pad.drop_duplicates("tentativa")
    assert (descobertas.loc[~descobertas["descoberta"], "data_conhecimento"] == "").all()
    assert (descobertas.loc[descobertas["descoberta"], "data_conhecimento"] != "").all()


@pytest.fixture(scope="module")
def mundo_longo():
    return g.gerar(g.Parametros(clientes=600, dias=56, tentativas=60, semente=3))


def _duracao_em_dias(mundo) -> pd.DataFrame:
    t, pad = mundo["transacoes"], mundo["padroes"]
    instante = pd.to_datetime(t.set_index("id_transacao").loc[pad["id_transacao"], "timestamp"],
                              format="%Y/%m/%d %H:%M").to_numpy()
    return (pad.assign(instante=instante).groupby(["tipologia", "tentativa"])["instante"]
            .agg(lambda s: (s.max() - s.min()) / pd.Timedelta(days=1)).rename("dias").reset_index())


def test_cada_tentativa_dura_o_que_a_tipologia_permite(mundo_longo):
    # Versão 0.2.0: na 0.1.0, quatro tipologias se espalhavam pelos 56 dias e quase toda tentativa atravessava a
    # divisão entre treino e validação.
    d = _duracao_em_dias(mundo_longo)
    for tipologia, (_, maximo) in g.DURACAO_DIAS.items():
        # Até 3 dias de folga para a saída do dinheiro depois da última entrada (TED em dia útil, repasse).
        assert d.loc[d["tipologia"] == tipologia, "dias"].max() <= maximo + 3, tipologia
    # Horas, ou poucos dias quando a TED espera o fim de semana passar.
    assert d.loc[d["tipologia"] == "camadas_entre_bancos", "dias"].max() < 4
    assert d.loc[d["tipologia"] == "conta_de_passagem", "dias"].max() < 5
    assert d["dias"].median() < 10


def test_transferencias_isoladas_sao_uma_por_tentativa_na_fracao_pedida(mundo_longo):
    pad = mundo_longo["padroes"]
    iso = pad[pad["tipologia"] == g.ISOLADA]
    assert iso["tentativa"].is_unique and len(iso) > 0
    assert len(iso) / len(pad) == pytest.approx(g.Parametros().fracao_isolada, abs=0.02)
    # Sem transferências isoladas, só as seis tipologias estruturadas.
    sem = g.gerar(g.Parametros(**{**PEQUENO.__dict__, "fracao_isolada": 0.0}))["padroes"]
    assert set(sem["tipologia"]) == set(g.TIPOLOGIAS)
    with pytest.raises(ValueError, match="fracao_isolada"):
        g.gerar(g.Parametros(**{**PEQUENO.__dict__, "fracao_isolada": 1.0}))


def test_transferencia_isolada_copia_o_movimento_normal_da_conta(mundo_longo):
    # Versão 0.3.0: na 0.2.0, o PIX isolado de pessoa física tinha mediana de R$ 1.362, contra R$ 54 do PIX normal,
    # e um modelo achava a maioria das isoladas (BR0).
    t, pad, contas = mundo_longo["transacoes"], mundo_longo["padroes"], mundo_longo["contas"]
    tipo = dict(zip(contas["banco"].astype(str) + "-" + contas["conta"], contas["tipo"]))
    origem = t["banco_origem"].astype(str) + "-" + t["conta_origem"]
    iso = t["id_transacao"].isin(pad.loc[pad["tipologia"] == g.ISOLADA, "id_transacao"]).to_numpy()
    normal = (t["rotulo"] == 0).to_numpy()
    assert set(t.loc[iso, "formato"]) <= {"PIX", "TED"}
    # Cada isolada tem, na mesma conta, uma transferência normal do mesmo formato com valor parecido.
    moldes = t[normal].assign(origem=origem[normal]).groupby(["origem", "formato"])["valor_pago"].apply(np.array)
    for o, f, v in zip(origem[iso], t.loc[iso, "formato"], t.loc[iso, "valor_pago"]):
        assert ((moldes[(o, f)] >= v / 1.25 - 0.01) & (moldes[(o, f)] <= v / 0.8 + 0.01)).any()
    pf = origem.map(tipo).eq("PF").to_numpy() & (t["formato"] == "PIX").to_numpy()
    razao = t.loc[iso & pf, "valor_pago"].median() / t.loc[normal & pf, "valor_pago"].median()
    assert 0.5 < razao < 2


def test_manifesto_descreve_tipologias_e_duracao(mundo, tmp_path):
    c = g.salvar(tmp_path, PEQUENO, mundo)["contagens"]
    assert sum(c["transacoes_por_tipologia"].values()) == c["lavagem"]
    assert set(c["duracao_das_tentativas_dias"]) == set(g.TIPOLOGIAS) | {g.ISOLADA}
    assert c["duracao_das_tentativas_dias"][g.ISOLADA]["maximo"] == 0


def test_ted_e_especie_respeitam_dia_util_e_horario(mundo):
    t = mundo["transacoes"]
    instante = pd.to_datetime(t["timestamp"], format="%Y/%m/%d %H:%M")
    minuto_do_dia = instante.dt.hour * 60 + instante.dt.minute
    for formato, de, ate in (("TED", 6.5 * 60, 17 * 60), ("Espécie", 10 * 60, 16 * 60)):
        m = (t["formato"] == formato).to_numpy()
        assert m.any()
        assert (instante[m].dt.day_of_week < 5).all()
        assert ((minuto_do_dia[m] >= de) & (minuto_do_dia[m] < ate)).all()
    especie = t[t["formato"] == "Espécie"]
    assert ((especie["conta_origem"] == "00000000") | (especie["conta_destino"] == "00000000")).all()


def test_visao_do_banco_so_tem_transacoes_do_banco(mundo):
    t = mundo["transacoes"]
    v = g.visao_do_banco(t, 9001)
    assert len(v) < len(t)
    assert ((v["banco_origem"] == 9001) | (v["banco_destino"] == 9001)).all()


def test_dados_sao_ditos_inventados(mundo, tmp_path):
    manifesto = g.salvar(tmp_path, PEQUENO, mundo)
    assert "inventados" in manifesto["aviso"]
    assert json.loads((tmp_path / "manifesto.json").read_text(encoding="utf-8"))["aviso"] == g.AVISO
    assert (mundo["contas"]["banco"] >= 9001).all()


# ---------------------------------------------------------------------------
# M0: métricas e bootstrap
# ---------------------------------------------------------------------------
def _validacao_sintetica(n: int = 4_000, semente: int = 0):
    rng = np.random.default_rng(semente)
    y = (rng.random(n) < 0.05).astype(int)
    score = np.clip(0.3 * y + rng.random(n) * 0.7, 0, 1)
    minuto = np.sort(rng.integers(0, 2 * 1440, n))
    continuacao = (y == 1) & (rng.random(n) < 0.5)
    return y, score, minuto, continuacao


def test_m0_exclui_a_continuacao_e_agrupa_o_recall():
    y, score, minuto, continuacao = _validacao_sintetica()
    dia = np.where(minuto < 1440, "d1", "d2")
    pos = y == 1
    grupos = {"inicio": pd.Series(np.where(continuacao[pos], "treino", "validacao"))}
    r = m0.avaliar(y, score, dia, continuacao, grupos, limiar_distribuido=0.5)
    assert r["no_limiar_max_f1_sem_continuacao"]["positivos"] == int((pos & ~continuacao).sum())
    assert r["no_limiar_max_f1"]["positivos"] == int(pos.sum())
    assert set(r["recall_por_grupo"]["inicio"]) == {"treino", "validacao"}
    assert set(r["no_limiar_max_f1"]["por_dia_topk"]) == {"d1", "d2"}


def test_m0_bootstrap_e_pareado_por_blocos_de_hora():
    y, score, minuto, _ = _validacao_sintetica()
    blocos = m0.blocos_por_hora(minuto)
    assert sum(len(b) for b in blocos) == len(y) and len(blocos) <= 48
    boot = m0.bootstrap_ap(y, {"a": score, "b": score.copy()}, blocos)
    assert len(boot["a"]) == m0.N_BOOT
    np.testing.assert_array_equal(boot["a"], boot["b"])  # mesmas reamostras para todos os modelos
