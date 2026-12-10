"""Treino e avaliação do modelo do cenário brasileiro a partir dos mundos do gerador (decisão 0004).

Os mundos são pequenos e gerados aqui, com sementes de teste (11, 12 e 13), numa pasta temporária: nada toca em
artefatos_ml/ nem em modelos/. Os mundos de confirmação (901 a 905) nunca são gerados; o teste que os recusa muda
só a semente escrita no manifesto de uma cópia.
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "pesquisa" / "gerador_brasil"))

import gerar_dados as g  # noqa: E402

from src.ml import cenarios as cn  # noqa: E402
from src.ml import provisionamento as pv  # noqa: E402
from src.ml.config import carregar_config  # noqa: E402
from src.ml.ingestao import ErroDados  # noqa: E402
from src.ml.modelos import ModeloUnificado, grade_financeira  # noqa: E402
from src.ml.resultados_oficiais import avaliacao_oficial  # noqa: E402
from src.treino import cli  # noqa: E402
from src.treino.mundos import ler_mundo  # noqa: E402

FORMATOS_BR = sorted(g.FORMATOS)


def _mundo(pasta: Path, semente: int) -> Path:
    p = g.Parametros(clientes=400, dias=14, tentativas=16, semente=semente)
    g.salvar(pasta, p, g.gerar(p))
    return pasta


def _config(projeto: Path, treino, avaliacao, extra: str = "") -> Path:
    lista = lambda xs: "[" + ", ".join(f"'{x}'" for x in xs) + "]"  # noqa: E731  (literal: aceita \ do Windows)
    arq = projeto / "cfg.toml"
    arq.write_text('[geral]\npasta_artefatos = "artefatos_ml"\npasta_docs = "docs"\nn_jobs = 1\n'
                   f"[brasil]\nmundos_treino = {lista(treino)}\nmundos_avaliacao = {lista(avaliacao)}\n"
                   f"dias_treino = 9\n{extra}", encoding="utf-8")
    return arq


@pytest.fixture(scope="module")
def mundos(tmp_path_factory) -> Path:
    pasta = tmp_path_factory.mktemp("mundos")
    for nome, semente in (("m11", 11), ("m12", 12), ("m13", 13)):
        _mundo(pasta / nome, semente)
    return pasta


@pytest.fixture(scope="module")
def projeto(mundos: Path, tmp_path_factory, modelo_minimo) -> Path:
    """Projeto com o modelo do IBM na raiz e o brasileiro treinado em m11 e avaliado em m12, pela CLI."""
    pasta = tmp_path_factory.mktemp("projeto")
    modelo_minimo.salvar(pasta / "artefatos_ml")
    cfg = _config(pasta, [mundos / "m11"], [mundos / "m12"])
    sha_ibm = pv.sha256(pasta / "artefatos_ml" / pv.NOME_MODELO)
    assert cli.main(["--config", str(cfg), "treinar", "--cenario", "brasil"]) == 0
    assert cli.main(["--config", str(cfg), "avaliar", "--cenario", "brasil"]) == 0
    assert pv.sha256(pasta / "artefatos_ml" / pv.NOME_MODELO) == sha_ibm  # o modelo do IBM não é tocado
    return pasta


def test_ler_mundo_confere_o_manifesto_e_converte_para_o_formato_interno(mundos: Path):
    m = ler_mundo(mundos / "m11")
    original = pd.read_csv(mundos / "m11" / "transacoes.csv")
    assert (m.versao_gerador, m.semente, m.dias, m.inicio) == (g.VERSAO, 11, 14, "2025-06-02")
    assert len(m.trans) == len(original) and (np.diff(m.trans["minuto"].to_numpy()) >= 0).all()
    assert (m.trans["id_transacao"].to_numpy() == np.arange(len(m.trans))).all()
    assert int(m.trans["rotulo"].sum()) == int(original["rotulo"].sum())
    assert sorted(m.trans["formato"].astype(str).unique()) == FORMATOS_BR
    # as transações de padrão apontam para linhas de lavagem do próprio mundo
    assert m.trans["rotulo"].to_numpy()[m.casados["id_transacao"].to_numpy()].all()
    assert m.resumo()["sha256_transacoes"] == m.sha256


def test_mundo_alterado_depois_de_gerado_e_recusado(mundos: Path, tmp_path: Path):
    copia = shutil.copytree(mundos / "m11", tmp_path / "m11")
    texto = (copia / "transacoes.csv").read_text(encoding="utf-8")
    (copia / "transacoes.csv").write_text(texto.replace(",PIX,", ",TED,", 1), encoding="utf-8")
    with pytest.raises(ErroDados, match="SHA-256 de transacoes.csv"):
        ler_mundo(copia)
    with pytest.raises(FileNotFoundError, match="manifesto.json"):
        ler_mundo(tmp_path / "nao_existe")


def test_treino_brasileiro_grava_o_modelo_g2_na_pasta_do_cenario(projeto: Path, mundos: Path):
    pasta = projeto / "artefatos_ml" / "brasil"
    modelo = ModeloUnificado.carregar(pasta)
    cab, prep = modelo.cabeca("lavagem"), modelo.codificadores["financeiro"]
    assert prep.representacao == "G2" and len(cab.colunas_entrada) == 34
    assert prep.cambio == {"Brazil Real": 1.0} and prep.formatos_vistos == FORMATOS_BR
    md = cab.metadados
    assert md["cenario"] == "brasil" and md["versao"].startswith("lavagem-brasil-")
    assert "gerados pela própria equipe" in md["fonte"] and f"gerador brasileiro {g.VERSAO}, mundo 11" in md["fonte"]
    assert md["separar_por_tentativa"] is True and "sem a continuação" in md["criterio_selecao"]
    assert md["limites"] == {"inicio": "2025-06-02", "treino_ate": "2025-06-11", "validacao_ate": "2025-06-16"}
    assert md["treinado_ate"] == "2025-06-11" and md["sha256"] == ler_mundo(mundos / "m11").sha256
    assert [x["semente"] for x in md["mundos"]] == [11] and md["dias_treino"] == 9
    assert "modelo de um banco" in md["aviso"]
    treino = json.loads((pasta / "resultados" / "treino_lavagem.json").read_text(encoding="utf-8"))
    nomes = [r["nome"] for r in treino["grade_validacao"]]
    assert nomes[:2] == ["prevalencia", "taxa_do_formato"] and len(nomes) == 3  # grade "referencia": uma RF
    assert all("average_precision_sem_continuacao" in r["validacao"] for r in treino["grade_validacao"])
    # o painel acha o modelo, os formatos e as métricas do cenário
    assert cn.presentes(projeto) == ["estrangeiro", "brasil"]
    assert cn.formatos_gravados(projeto, "brasil") == FORMATOS_BR
    r = pv.garantir_modelo(projeto, baixar_se_preciso=False, avisar=lambda _: None, cenario="brasil")
    assert r["origem"] == "local_proprio" and r["colunas"] == 34


def test_avaliacao_mede_outro_mundo_e_o_painel_le_o_resultado(projeto: Path):
    aval = json.loads((projeto / "artefatos_ml" / "brasil" / "resultados" / "avaliacao_lavagem.json")
                      .read_text(encoding="utf-8"))
    t = aval["teste"]
    assert aval["cenario"] == "brasil" and [x["semente"] for x in t["mundos"]] == [12]
    assert t["mundos"][0]["avaliacao_a_partir_de"] == "2025-06-11"
    assert t["modelo"]["n"] == aval["por_mundo"]["m12"]["n"] and t["modelo"]["positivos"] > 0
    assert t["modelo_sem_continuacao"]["n"] == t["modelo"]["n"] - t["separacao_por_tentativa"]["linhas_excluidas"]
    assert set(t["padroes"]["recall_por_formato"]) <= set(FORMATOS_BR)
    oficial = avaliacao_oficial(projeto, "brasil")
    assert oficial["lavagem"]["disponivel"] and oficial["lavagem"]["teste"]["mundos"][0]["semente"] == 12
    assert "reuso_do_teste" not in oficial  # a ressalva do teste reutilizado é do HI-Small
    from src.painel import api
    h = api._historicas({"raiz": projeto}, "brasil")
    assert h["cenario"] == "brasil" and h["conjuntos"][0]["nome"].startswith("Mundos de avaliação do gerador")
    assert h["conjuntos"][0]["periodo"] == f"mundo 12 do gerador {g.VERSAO}, a partir de 2025-06-11"
    # RN-M09-v2: a AP sem continuação aparece ao lado, com as mesmas transações menos as excluídas
    sem = h["conjuntos"][1]
    assert sem["id"] == "teste_sem_continuacao" and "métrica principal" in sem["nome"]
    assert sem["average_precision"] == t["modelo_sem_continuacao"]["average_precision"]
    assert sem["transacoes"] == t["modelo_sem_continuacao"]["n"] and sem["periodo"] == h["conjuntos"][0]["periodo"]


def test_mundo_de_confirmacao_nao_entra_no_treino(mundos: Path, tmp_path: Path, capsys):
    # não gera o mundo 901: muda só a semente escrita no manifesto de uma cópia do mundo 11
    copia = shutil.copytree(mundos / "m11", tmp_path / "parece_901")
    man = json.loads((copia / "manifesto.json").read_text(encoding="utf-8"))
    man["versao"], man["parametros"]["semente"] = "0.3.0", 901
    (copia / "manifesto.json").write_text(json.dumps(man), encoding="utf-8")
    cfg = _config(tmp_path, [copia], [])
    assert cli.main(["--config", str(cfg), "treinar", "--cenario", "brasil"]) == 2
    assert "é de confirmação (decisão 0004) e não entra no treino" in capsys.readouterr().err
    assert not (tmp_path / "artefatos_ml" / "brasil" / pv.NOME_MODELO).exists()


def test_avaliacao_recusa_mundo_usado_no_treino(projeto: Path, mundos: Path, capsys):
    cfg = _config(projeto, [mundos / "m11"], [mundos / "m11"])
    assert cli.main(["--config", str(cfg), "avaliar", "--cenario", "brasil"]) == 2
    assert "entrou no treino deste modelo" in capsys.readouterr().err
    _config(projeto, [mundos / "m11"], [mundos / "m12"])


def test_sem_mundos_configurados_explica_o_que_fazer(tmp_path: Path, capsys):
    cfg = _config(tmp_path, [], [])
    assert cli.main(["--config", str(cfg), "treinar", "--cenario", "brasil"]) == 2
    assert "Configure [brasil].mundos_treino" in capsys.readouterr().err
    cfg = _config(tmp_path, [tmp_path / "nao_existe"], [])
    assert cli.main(["--config", str(cfg), "treinar", "--cenario", "brasil"]) == 3
    assert "gerar_dados.py --saida" in capsys.readouterr().err


def test_dois_mundos_no_treino_e_a_conferencia_da_base_por_qualquer_um(mundos: Path, tmp_path: Path):
    cfg = _config(tmp_path, [mundos / "m11", mundos / "m13"], [mundos / "m12"])
    assert cli.main(["--config", str(cfg), "treinar", "--cenario", "brasil"]) == 0
    md = ModeloUnificado.carregar(tmp_path / "artefatos_ml" / "brasil").cabeca("lavagem").metadados
    assert [x["semente"] for x in md["mundos"]] == [11, 13] and "mundos 11, 13" in md["fonte"]
    assert md["sha256"] is None and md["sha256_mundos"] == [ler_mundo(mundos / n).sha256 for n in ("m11", "m13")]
    from src.painel import api
    m13 = md["sha256_mundos"][1]
    base = api._base_no_treino({"dataset": {"sha256": m13}, "modelo": {"sha256_treino_mundos": md["sha256_mundos"]}})
    assert base["base_no_treino"] == "confirmado"
    outra = api._base_no_treino({"dataset": {"sha256": "x"}, "modelo": {"sha256_treino_mundos": md["sha256_mundos"]}})
    assert outra["base_no_treino"] == "nao_confirmado"


def test_configuracao_e_grade_do_cenario_brasileiro(tmp_path: Path):
    cfg = carregar_config(_config(tmp_path, ["mundos/a"], ["mundos/b"]))
    assert cfg["brasil"]["mundos_treino"] == [str((tmp_path / "mundos" / "a").resolve())]
    assert cfg["brasil"]["grade"] == "referencia" and cfg["brasil"]["moeda_base"] == "Brazil Real"
    assert cfg["financeiro"]["grade"] == "completa"  # o padrão do IBM não muda
    ref = grade_financeira("referencia", 42, 1)
    assert [c.nome for c in ref] == ["random_forest[n_estimators=100,min_samples_leaf=50,max_samples=0.5]"]
    assert ref[0].nome in [c.nome for c in grade_financeira("completa", 42, 1)]
    with pytest.raises(ValueError, match="Grade desconhecida"):
        grade_financeira("outra", 42, 1)
