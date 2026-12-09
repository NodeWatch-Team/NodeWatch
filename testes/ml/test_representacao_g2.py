"""Representação G2 dos atributos (decisão 0004, item 3): lote, incremental e referência por força bruta (RN-M04).

Todos os dados são SINTÉTICOS (``conftest.gerar_transacoes``), com os formatos trocados por formatos dos dois
cenários e um formato fora da tabela de categorias.
"""

from __future__ import annotations

import hashlib
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.ml.incremental import EstadoFinanceiro, assinatura_preparador
from src.ml.preparacao import (
    CATEGORIAS_FORMATO,
    REPRESENTACAO_G2,
    REPRESENTACAO_ORIGINAL,
    PreparadorFinanceiro,
    atributos_financeiros,
)
from testes.ml.conftest import gerar_transacoes, nomes_contas, transacoes_normalizadas
from testes.ml.referencia_financeira import atributos_referencia, colunas_divergentes

RAIZ = Path(__file__).resolve().parents[2]
NOMES = nomes_contas(80)
FORMATOS_MISTOS = ("PIX", "TED", "Boleto", "Cartão", "Espécie", "ACH", "Wire", "Formato Novo")
COLUNAS_BASE = 27  # atributos point-in-time sem as colunas de formato e de moeda


def _transacoes(semente: int = 3, n: int = 4_000) -> pd.DataFrame:
    trans = gerar_transacoes(n, 80, semente=semente)
    rng = np.random.default_rng(semente)
    trans["formato"] = pd.Categorical(rng.choice(FORMATOS_MISTOS, n))
    return trans


@pytest.fixture(scope="module")
def dados():
    trans = _transacoes()
    treino = trans[trans["formato"] != "Formato Novo"]  # o formato novo só aparece depois do treino
    prep = PreparadorFinanceiro.ajustar(treino, representacao=REPRESENTACAO_G2)
    lote = atributos_financeiros(trans, np.arange(len(trans)), prep)
    prep.colunas = list(lote.columns)
    return trans, prep, lote


def _processar(estado: EstadoFinanceiro, txs) -> pd.DataFrame:
    for tx in txs:
        assert estado.receber(tx) is None
    partes = estado.fechar_ate(None)
    df = pd.concat([p.X.assign(_id=[int(t["id_transacao"]) for t in p.transacoes]) for p in partes])
    return df.set_index("_id").sort_index()


def test_g2_tem_34_colunas_com_as_categorias_e_sem_a_identidade_da_moeda(dados) -> None:
    _, prep, lote = dados
    categorias = sorted(set(CATEGORIAS_FORMATO.values()))
    assert prep.representacao == REPRESENTACAO_G2 and prep.formatos == categorias and len(categorias) == 7
    assert lote.shape[1] == COLUNAS_BASE + 7 == 34
    assert [c for c in lote.columns if c.startswith("formato_")] == [f"formato_{c}" for c in categorias]
    assert [c for c in lote.columns if c.startswith("moeda_")] == ["moeda_diferente"]
    # Os formatos do arquivo vistos no treino ficam guardados para o aviso (RN-D05) e a escolha (RN-M13).
    assert prep.formatos_vistos == sorted(set(FORMATOS_MISTOS) - {"Formato Novo"})
    assert prep.moedas == ["Euro", "US Dollar", "Yen"]


def test_formatos_da_mesma_categoria_dao_as_mesmas_colunas(dados) -> None:
    trans, _, lote = dados
    formato = trans["formato"].astype(str).to_numpy()
    cols = [c for c in lote.columns if c.startswith("formato_")]
    pix, ach = np.flatnonzero(formato == "PIX")[0], np.flatnonzero(formato == "ACH")[0]
    assert lote.loc[pix, cols].to_dict() == lote.loc[ach, cols].to_dict()
    assert lote.loc[pix, "formato_transferencia_varejo"] == 1
    novo = formato == "Formato Novo"  # sem categoria: nenhuma coluna de formato acesa
    assert novo.any() and (lote.loc[novo, cols].to_numpy() == 0).all()


def test_lote_g2_igual_a_forca_bruta(dados) -> None:
    trans, prep, lote = dados
    amostra = np.linspace(0, len(trans) - 1, 300).astype(int)
    ref = atributos_referencia(trans, amostra, prep.cambio, prep.formatos, prep.moedas,
                               categorias=CATEGORIAS_FORMATO, com_moedas=False)
    assert set(ref.columns) == set(lote.columns)  # a referência monta as colunas em outra ordem
    assert colunas_divergentes(lote.iloc[amostra].reset_index(drop=True), ref) == {}


def test_incremental_g2_igual_ao_lote_e_a_forca_bruta(dados) -> None:
    trans, prep, lote = dados
    inc = _processar(EstadoFinanceiro(prep), transacoes_normalizadas(trans, NOMES))
    assert list(inc.columns) == list(lote.columns)
    pd.testing.assert_frame_equal(inc, lote.set_axis(trans["id_transacao"].to_numpy()), check_names=False,
                                  check_index_type=False, rtol=1e-6, atol=1e-6)
    amostra = np.linspace(0, len(trans) - 1, 200).astype(int)
    ref = atributos_referencia(trans, amostra, prep.cambio, prep.formatos, prep.moedas,
                               categorias=CATEGORIAS_FORMATO, com_moedas=False)
    obtido = inc.loc[trans["id_transacao"].to_numpy()[amostra]].reset_index(drop=True)
    assert colunas_divergentes(obtido, ref) == {}


def test_incremental_g2_com_carga_inicial_igual_ao_lote(dados) -> None:
    trans, prep, lote = dados
    corte = int(trans["minuto"].iloc[2_500])
    hist, resto = trans[trans["minuto"] < corte], trans[trans["minuto"] >= corte]
    estado = EstadoFinanceiro(prep)
    estado.carregar_historico(hist.reset_index(drop=True), NOMES, "sintético")
    inc = _processar(estado, transacoes_normalizadas(resto, NOMES))
    esperado = lote.loc[resto.index].set_axis(resto["id_transacao"].to_numpy())
    pd.testing.assert_frame_equal(inc, esperado, check_names=False, check_index_type=False, rtol=1e-6, atol=1e-6)


def test_g2_e_a_mesma_do_estudo_dos_dois_cenarios(dados) -> None:
    """A G2 do painel é a da BR0: categorias do registro e colunas_g2 do estudo dão as mesmas colunas e valores."""
    sys.path.insert(0, str(RAIZ / "pesquisa" / "trilha_modelo" / "scripts"))
    import dois_cenarios as dc

    trans, prep, lote = dados
    assert CATEGORIAS_FORMATO == dc.CATEGORIAS
    estudo = trans[trans["formato"] != "Formato Novo"].reset_index(drop=True)
    prep_estudo = PreparadorFinanceiro(prep.cambio, {}, list(dc.LISTA_CATEGORIAS), prep.moedas, {}, float("nan"))
    g1 = atributos_financeiros(estudo.assign(formato=dc.categorizar(estudo["formato"])), np.arange(len(estudo)),
                               prep_estudo)
    g2_estudo = g1[dc.colunas_g2(list(g1.columns), prep.moedas)]
    g2 = atributos_financeiros(estudo, np.arange(len(estudo)), prep)
    pd.testing.assert_frame_equal(g2, g2_estudo)


def test_representacao_original_continua_igual(dados) -> None:
    """O preparador do modelo do IBM, salvo antes dos campos novos, é lido como original e dá as mesmas colunas."""
    trans, _, _ = dados
    prep = PreparadorFinanceiro.ajustar(trans)
    antigo = pickle.loads(pickle.dumps(prep))
    for campo in ("representacao", "categorias", "formatos_treino"):
        del antigo.__dict__[campo]  # como um preparador gravado antes da decisão 0004
    assert antigo.representacao == REPRESENTACAO_ORIGINAL and antigo.formatos_vistos == prep.formatos
    X = atributos_financeiros(trans, np.arange(len(trans)), antigo)
    assert X.shape[1] == COLUNAS_BASE + len(prep.formatos) + len(prep.moedas)
    assert [c for c in X.columns if c.startswith("formato_")] == [f"formato_{f}" for f in prep.formatos]
    ref = atributos_referencia(trans, range(0, len(trans), 40), prep.cambio, prep.formatos, prep.moedas)
    assert colunas_divergentes(X.iloc[::40].reset_index(drop=True), ref) == {}
    # O hash que liga o estado incremental ao preparador não mudou para a representação original.
    velho = hashlib.sha256(json.dumps({"cambio": prep.cambio, "formatos": prep.formatos, "moedas": prep.moedas,
                                       "colunas": prep.colunas}, sort_keys=True).encode()).hexdigest()[:16]
    assert assinatura_preparador(antigo) == assinatura_preparador(prep) == velho


def test_estado_de_uma_representacao_nao_serve_a_outra(dados, tmp_path: Path) -> None:
    trans, prep, _ = dados
    original = PreparadorFinanceiro.ajustar(trans)
    assert assinatura_preparador(original) != assinatura_preparador(prep)
    estado = EstadoFinanceiro(prep)
    estado.carregar_historico(trans.iloc[:500].reset_index(drop=True), NOMES)
    estado.salvar(tmp_path / "estado.pkl")
    with pytest.raises(ValueError, match="outro preparador"):
        EstadoFinanceiro.carregar(tmp_path / "estado.pkl", original)


def test_representacao_desconhecida_e_recusada(dados) -> None:
    trans, prep, _ = dados
    with pytest.raises(ValueError, match="Representação desconhecida"):
        PreparadorFinanceiro.ajustar(trans, representacao="G3")
    outro = pickle.loads(pickle.dumps(prep))
    outro.representacao = "G3"
    with pytest.raises(ValueError, match="Representação desconhecida"):
        atributos_financeiros(trans, np.arange(10), outro)
