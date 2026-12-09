"""Cenários e escolha do modelo pelo arquivo (decisão 0004, RN-M13), sem modelo de verdade.

Os formatos de cada cenário são os da decisão: no IBM, os 7 do HI-Small; no Brasil, os 5 do gerador.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.ml import cenarios as cn
from src.ml.preparacao import REPRESENTACAO_G2, PreparadorFinanceiro

RAIZ = Path(__file__).resolve().parents[2]
IBM = ["ACH", "Bitcoin", "Cash", "Cheque", "Credit Card", "Reinvestment", "Wire"]
BRASIL = ["Boleto", "Cartão", "Espécie", "PIX", "TED"]
DOIS = {cn.ESTRANGEIRO: IBM, cn.BRASIL: BRASIL}


def test_arquivo_do_ibm_usa_o_modelo_estrangeiro():
    e = cn.escolher({"ACH": 50, "Wire": 30, "Cheque": 20}, DOIS)
    assert (e.cenario, e.empate, e.linhas) == ("estrangeiro", False, 100)
    assert e.linhas_por_cenario == {"estrangeiro": 100, "brasil": 0}
    assert "100 de 100 linhas" in e.motivo and "(brasileiro: 0)" in e.motivo


def test_arquivo_brasileiro_usa_o_modelo_brasileiro():
    e = cn.escolher({"PIX": 700, "TED": 200, "Boleto": 50, "Cartão": 40, "Espécie": 10}, DOIS)
    assert (e.cenario, e.empate) == ("brasil", False)
    assert e.para_dict()["regra"] == "RN-M13" and e.para_dict()["linhas_por_cenario"]["brasil"] == 1000


def test_arquivo_misto_usa_o_cenario_da_maioria_das_linhas():
    # 3 formatos do IBM contra 1 do Brasil, mas o formato brasileiro tem mais linhas: conta linha, não formato.
    e = cn.escolher({"ACH": 10, "Wire": 10, "Cash": 10, "PIX": 31}, DOIS)
    assert e.cenario == "brasil" and e.linhas_por_cenario == {"estrangeiro": 30, "brasil": 31}


def test_empate_e_arquivo_sem_formato_conhecido_usam_o_estrangeiro():
    e = cn.escolher({"ACH": 40, "PIX": 40}, DOIS)
    assert (e.cenario, e.empate) == ("estrangeiro", True) and e.motivo.startswith("Empate")
    e = cn.escolher({"Formato Novo": 12, "": 3}, DOIS)
    assert (e.cenario, e.empate) == ("estrangeiro", True) and e.linhas_por_cenario == {"estrangeiro": 0, "brasil": 0}


def test_a_moeda_nao_entra_na_escolha():
    # Só a contagem de formatos é usada: o IBM AML também tem real, e moeda nenhuma é passada à regra.
    assert cn.escolher({"Wire": 5}, DOIS).cenario == "estrangeiro"


def test_com_um_modelo_so_a_escolha_sempre_da_esse_modelo():
    e = cn.escolher({"PIX": 1000}, {cn.ESTRANGEIRO: IBM})
    assert (e.cenario, e.linhas_por_cenario) == ("estrangeiro", {"estrangeiro": 0})
    assert e.motivo.startswith("Só há o modelo do cenário estrangeiro")
    with pytest.raises(ValueError, match="Nenhum modelo"):
        cn.escolher({"PIX": 1}, {})


def test_pastas_de_cada_cenario(tmp_path: Path):
    assert cn.pasta_distribuida(tmp_path, "estrangeiro") == tmp_path / "modelos"
    assert cn.pasta_ativa(tmp_path, "estrangeiro") == tmp_path / "artefatos_ml"
    assert cn.pasta_distribuida(tmp_path, "brasil") == tmp_path / "modelos" / "brasil"
    assert cn.pasta_ativa(tmp_path, "brasil") == tmp_path / "artefatos_ml" / "brasil"
    with pytest.raises(ValueError, match="Cenário desconhecido"):
        cn.pasta_ativa(tmp_path, "marte")


def test_cenarios_presentes(tmp_path: Path):
    assert cn.presentes(tmp_path) == ["estrangeiro"]  # sem nada: o estrangeiro, para o painel explicar o que falta
    (tmp_path / "artefatos_ml" / "brasil").mkdir(parents=True)
    (tmp_path / "artefatos_ml" / "brasil" / cn.NOME_MODELO).write_bytes(b"x")
    assert cn.presentes(tmp_path) == ["estrangeiro", "brasil"]
    (tmp_path / "artefatos_ml" / "brasil" / cn.NOME_MODELO).unlink()
    (tmp_path / "modelos" / "brasil").mkdir(parents=True)
    (tmp_path / "modelos" / "brasil" / cn.NOME_MANIFESTO).write_text("{}", encoding="utf-8")
    assert cn.presentes(tmp_path) == ["estrangeiro", "brasil"]


def test_formatos_do_modelo_do_ibm_saem_dos_metadados_versionados():
    """O modelo distribuído é de antes da decisão: os formatos vêm das colunas formato_ da cabeça lavagem."""
    assert cn.formatos_gravados(RAIZ, "estrangeiro") == IBM
    meta = json.loads((RAIZ / "modelos" / cn.NOME_METADADOS).read_text(encoding="utf-8"))
    assert "preparador" not in meta and cn.formatos_do_metadado(meta) == IBM  # moeda_diferente não é formato


def test_formatos_de_um_modelo_g2_vem_da_lista_gravada():
    g2 = {"preparador": {"representacao": "G2", "formatos_vistos": BRASIL},
          "cabecas": {"lavagem": {"colunas_entrada": ["formato_cartao", "formato_especie"]}}}
    assert cn.formatos_do_metadado(g2) == BRASIL
    del g2["preparador"]["formatos_vistos"]
    assert cn.formatos_do_metadado(g2) is None  # na G2, as colunas são categorias, não formatos do arquivo
    assert cn.formatos_do_metadado({"formatos_vistos": BRASIL}) == BRASIL  # o manifesto também traz a lista
    assert cn.formatos_do_metadado(None) is None


def test_formatos_gravados_preferem_o_modelo_instalado(tmp_path: Path):
    for pasta, lista in ((tmp_path / "modelos" / "brasil", ["PIX"]), (tmp_path / "artefatos_ml" / "brasil", BRASIL)):
        pasta.mkdir(parents=True)
        (pasta / cn.NOME_METADADOS).write_text(json.dumps({"preparador": {"formatos_vistos": lista}}),
                                               encoding="utf-8")
    assert cn.formatos_gravados(tmp_path, "brasil") == BRASIL
    assert cn.formatos_gravados(tmp_path, "estrangeiro") == []


class _Modelo:
    def __init__(self, prep):
        self.codificadores = {"financeiro": prep}


def _prep_g2() -> PreparadorFinanceiro:
    return PreparadorFinanceiro({"US Dollar": 1.0}, {}, ["cartao"], ["Brazil Real"], {}, float("nan"),
                                representacao=REPRESENTACAO_G2, categorias={"PIX": "transferencia_varejo"},
                                formatos_treino=BRASIL)


def test_catalogo_de_modelos_carregados_le_os_formatos_do_preparador():
    ibm = _Modelo(PreparadorFinanceiro({}, {}, IBM, [], {}, float("nan")))
    br = _Modelo(_prep_g2())
    cat = cn.CatalogoModelos.de_modelos({"estrangeiro": ibm, "brasil": br})
    assert cat.cenarios() == ["estrangeiro", "brasil"] and cat.formatos == DOIS
    assert cat.escolher({"PIX": 3}).cenario == "brasil" and cat.modelo("brasil") is br
    with pytest.raises(KeyError, match="Não há modelo"):
        cat.modelo("marte")


def test_catalogo_carrega_cada_modelo_uma_vez_e_nao_guarda_o_erro(tmp_path: Path):
    chamadas = []
    falhar = {"brasil": True}

    def carregar(cid: str):
        chamadas.append(cid)
        if falhar.get(cid):
            raise RuntimeError("modelo brasileiro corrompido")
        return f"modelo-{cid}"

    (tmp_path / "modelos" / "brasil").mkdir(parents=True)
    (tmp_path / "modelos" / "brasil" / cn.NOME_MANIFESTO).write_text(json.dumps({"formatos_vistos": BRASIL}),
                                                                      encoding="utf-8")
    cat = cn.CatalogoModelos.da_raiz(tmp_path, carregar)
    assert cat.formatos == {"estrangeiro": [], "brasil": BRASIL} and chamadas == []  # nada carregado ainda
    assert cat.modelo("estrangeiro") == cat.modelo("estrangeiro") == "modelo-estrangeiro"
    with pytest.raises(RuntimeError, match="corrompido"):
        cat.modelo("brasil")
    falhar["brasil"] = False  # o modelo foi reinstalado: a próxima análise tenta de novo
    assert cat.modelo("brasil") == "modelo-brasil"
    assert chamadas == ["estrangeiro", "brasil", "brasil"]
