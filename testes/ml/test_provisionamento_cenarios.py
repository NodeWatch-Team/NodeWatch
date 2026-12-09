"""Instalação de um modelo por cenário (decisão 0004, RN-M11-v2 e RN-M06 para cada modelo).

Cada teste monta uma "cópia do repositório" numa pasta temporária com dois modelos pequenos (não os do projeto): o
do cenário estrangeiro em ``modelos/`` e o do brasileiro em ``modelos/brasil/``, nada instalado em ``artefatos_ml/``.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from src.ml import cenarios as cn
from src.ml import modelo_ativo
from src.ml import provisionamento as pv

SEM_AVISO = dict(baixar_se_preciso=False, avisar=lambda _: None)


@pytest.fixture
def repo(tmp_path: Path, modelo_minimo, modelo_minimo_g2) -> Path:
    modelo_minimo.salvar(tmp_path / "artefatos_ml")
    modelo_minimo_g2.salvar(tmp_path / "artefatos_ml" / "brasil")
    pv.preparar_distribuicao(tmp_path, url="file:///nao/existe/estrangeiro.joblib")
    pv.preparar_distribuicao(tmp_path, url="file:///nao/existe/brasil.joblib", cenario="brasil")
    shutil.rmtree(tmp_path / "artefatos_ml")
    return tmp_path


def _manifesto(repo: Path, cid: str) -> dict:
    return json.loads((cn.pasta_distribuida(repo, cid) / pv.NOME_MANIFESTO).read_text(encoding="utf-8"))


def test_cada_cenario_tem_manifesto_e_arquivos_proprios(repo: Path):
    est, br = _manifesto(repo, "estrangeiro"), _manifesto(repo, "brasil")
    assert (est["cenario"], br["cenario"]) == ("estrangeiro", "brasil")
    assert est["sha256"] != br["sha256"]
    assert pv.sha256(repo / "modelos" / "brasil" / pv.NOME_MODELO) == br["sha256"]
    assert br["lavagem"]["representacao"] == "G2" and br["lavagem"]["colunas"] == 34
    assert br["formatos_vistos"] == ["Boleto", "Cartão", "Espécie", "PIX", "TED"]
    assert est["lavagem"]["representacao"] == "original" and est["formatos_vistos"] == ["ACH", "Cheque", "Wire"]
    assert "gerador" in br["dados_de_treino"]["nome"] and "HI-Small" in est["dados_de_treino"]["nome"]
    assert br["download"]["url"] == "file:///nao/existe/brasil.joblib"
    # os metadados gravados com o modelo trazem os formatos, para a escolha sem carregar o modelo (RN-M13)
    meta = json.loads((repo / "modelos" / "brasil" / pv.NOME_METADADOS).read_text(encoding="utf-8"))
    assert meta["preparador"] == {"representacao": "G2", "formatos_vistos": br["formatos_vistos"],
                                  "moedas": ["Euro", "US Dollar", "Yen"], "colunas": 34}
    assert cn.formatos_gravados(repo, "brasil") == br["formatos_vistos"]


def test_maquina_limpa_instala_os_dois_e_a_segunda_vez_nao_reinstala(repo: Path):
    r = pv.garantir_modelos(repo, **SEM_AVISO)
    assert list(r) == ["estrangeiro", "brasil"]
    assert r["estrangeiro"]["origem"] == r["brasil"]["origem"] == "copiado"
    assert (r["brasil"]["cenario"], r["brasil"]["versao"], r["brasil"]["representacao"]) == ("brasil", "teste-brasil-g2", "G2")
    assert (repo / "artefatos_ml" / "brasil" / pv.NOME_MODELO).is_file()
    assert (repo / "artefatos_ml" / pv.NOME_MODELO).is_file()
    r2 = pv.garantir_modelos(repo, **SEM_AVISO)
    assert r2["estrangeiro"]["origem"] == r2["brasil"]["origem"] == "ja_instalado"
    linhas = pv.linhas_de_todos(r2)
    assert any("cenário estrangeiro" in l for l in linhas) and any("cenário brasileiro" in l and "34 atributos" in l
                                                                    for l in linhas)


def test_falha_de_um_cenario_nao_mexe_no_outro(repo: Path):
    arq = repo / "modelos" / "brasil" / pv.NOME_MODELO
    dados = bytearray(arq.read_bytes())
    dados[len(dados) // 2] ^= 0xFF
    arq.write_bytes(bytes(dados))
    r = pv.garantir_modelos(repo, **SEM_AVISO)
    assert r["estrangeiro"]["origem"] == "copiado"
    erro = r["brasil"]
    assert isinstance(erro, pv.ErroModelo) and "modelos/brasil/" in erro.causa and "SHA-256" in erro.causa
    assert "git checkout -- modelos/brasil/" in erro.acao
    assert not (repo / "artefatos_ml" / "brasil" / pv.NOME_MODELO).exists()
    assert pv.ultimo_erro("brasil") is erro and pv.ultimo_erro() is None
    assert any(l.startswith("[ERRO] Modelo de ML (cenário brasileiro) indisponível") for l in pv.linhas_de_todos(r))


def test_download_do_brasileiro_usa_a_variavel_dele(repo: Path, tmp_path_factory, monkeypatch):
    espelho = tmp_path_factory.mktemp("espelho") / pv.NOME_MODELO
    shutil.move(repo / "modelos" / "brasil" / pv.NOME_MODELO, espelho)
    monkeypatch.setenv(pv.VARS_URL["brasil"], espelho.as_uri())
    monkeypatch.setenv(pv.VAR_URL, (repo / "nao_existe.joblib").as_uri())  # a do estrangeiro não serve ao Brasil
    r = pv.garantir_modelo(repo, avisar=lambda _: None, cenario="brasil")
    assert r["origem"] == "baixado" and (repo / "modelos" / "brasil" / pv.NOME_MODELO).is_file()


def test_modelo_brasileiro_proprio_da_maquina_e_mantido_mesmo_sem_manifesto(tmp_path: Path, modelo_minimo_g2):
    modelo_minimo_g2.metadados["marca"] = "treinado aqui"
    modelo_minimo_g2.salvar(tmp_path / "artefatos_ml" / "brasil")
    alvo = tmp_path / "artefatos_ml" / "brasil" / pv.NOME_MODELO
    sha = pv.sha256(alvo)
    r = pv.garantir_modelo(tmp_path, cenario="brasil", **SEM_AVISO)
    assert r["origem"] == "local_proprio" and pv.sha256(alvo) == sha
    assert cn.presentes(tmp_path) == ["estrangeiro", "brasil"]


def test_so_com_o_estrangeiro_nada_muda(tmp_path: Path, modelo_minimo):
    modelo_minimo.salvar(tmp_path / "artefatos_ml")
    pv.preparar_distribuicao(tmp_path, url="file:///x")
    shutil.rmtree(tmp_path / "artefatos_ml")
    r = pv.garantir_modelos(tmp_path, **SEM_AVISO)
    assert list(r) == ["estrangeiro"] and r["estrangeiro"]["origem"] == "copiado"
    assert not (tmp_path / "modelos" / "brasil").exists() and not (tmp_path / "artefatos_ml" / "brasil").exists()
    # o texto do terminal é o de antes da decisão 0004, sem o nome do cenário
    assert pv.linhas_de_todos(r)[0].startswith("[OK] Modelo de ML pronto: ")


def test_modelo_ativo_carrega_e_instala_cada_cenario(repo: Path):
    br = modelo_ativo.carregar(repo, "brasil")  # instala de modelos/brasil/ antes de carregar
    est = modelo_ativo.carregar(repo)
    assert br.cabeca("lavagem").metadados["versao"] == "teste-brasil-g2"
    assert est.cabeca("lavagem").metadados["versao"] == "teste-lavagem"
    assert br.codificadores["financeiro"].representacao == "G2"
    assert modelo_ativo.obter(repo, "brasil") is modelo_ativo.obter(repo, "brasil")
