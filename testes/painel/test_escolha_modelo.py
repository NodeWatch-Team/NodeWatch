"""Escolha do modelo pelo arquivo no painel (decisão 0004, RN-M13), com dois modelos pequenos e sintéticos.

O do cenário estrangeiro é o ``modelo_minimo`` (49 colunas na forma original, formatos ACH, Cheque e Wire); o do
brasileiro é o ``modelo_minimo_g2`` (34 colunas G2, formatos do gerador). Nenhum dos dois é modelo do projeto.
"""

from __future__ import annotations

from pathlib import Path
from typing import List

import numpy as np
import pandas as pd
import pytest

from src.ml import cenarios as cn
from src.ml.provisionamento import ErroModelo
from src.painel import armazenamento as arm
from testes.ml.conftest import modelo_minimo_g2  # noqa: F401  (fixture de sessão reaproveitada)
from testes.painel.conftest import Ambiente, abrir_cliente, escrever, linha


def _arquivo(caminho: Path, formatos: List[str], semente: int = 0) -> Path:
    """Transações sintéticas em 6 horas, entre 12 contas, com os formatos dados em rodízio."""
    rng = np.random.default_rng(semente)
    linhas = []
    for i in range(60):
        minuto = int(rng.integers(0, 360))
        ts = f"2024/01/05 {minuto // 60:02d}:{minuto % 60:02d}"
        o, d = rng.integers(0, 12, 2)
        linhas.append(linha(ts, int(o % 3), f"C{o:02d}", int(d % 3), f"C{d:02d}",
                            float(np.round(rng.lognormal(7, 1.5), 2)), formato=formatos[i % len(formatos)]))
    return escrever(caminho, linhas)


def _scores(amb: Ambiente, m) -> pd.DataFrame:
    con = arm.conectar(amb.analises.caminho_db(m["id"]))
    try:
        return pd.read_sql_query("SELECT linha_arquivo, score_bruto FROM transacoes ORDER BY linha_arquivo", con)
    finally:
        con.close()


@pytest.fixture
def dois(modelo_minimo, modelo_minimo_g2):  # noqa: F811
    return cn.CatalogoModelos.de_modelos({"estrangeiro": modelo_minimo, "brasil": modelo_minimo_g2})


def test_arquivo_brasileiro_usa_o_modelo_brasileiro_com_34_colunas(tmp_path, dois, modelo_minimo_g2):  # noqa: F811
    amb = Ambiente(tmp_path, dois)
    fim = amb.analisar(_arquivo(tmp_path / "br.csv", ["PIX", "TED", "PIX", "Boleto", "Cartão", "Espécie", "ACH"]))
    assert fim["status"] == "concluida", fim["erros"]
    mod = fim["modelo"]
    assert (mod["cenario"], mod["versao"], mod["representacao"], mod["atributos"]) == (
        "brasil", "teste-brasil-g2", "G2", 34)
    assert mod["cenario_nome"] == "brasileiro" and "gerados pela própria equipe" in mod["dados_do_cenario"]
    assert mod["escolha"]["linhas_por_cenario"] == {"estrangeiro": 8, "brasil": 52}
    assert mod["limiar_alerta"] == 0.2 and fim["conversao_score"]["limiar_bruto"] == 0.2
    # o formato do outro cenário é pontuado pelo modelo escolhido e contado no aviso (RN-D05)
    assert any(a == "Formatos de pagamento que o modelo não viu no treino: ACH (8 transações)." for a in fim["avisos"])
    assert fim["contagens"]["pontuadas"] == 60
    log = [e for e in amb.registro.listar("ml") if e["evento"] == "modelo_escolhido"]
    assert len(log) == 1 and log[0]["contexto"]["cenario"] == "brasil"


def test_scores_do_brasileiro_sao_os_do_calculo_em_lote(tmp_path, dois, modelo_minimo_g2):  # noqa: F811
    """O estado incremental do painel, na G2, dá os mesmos scores que o cálculo em lote do mesmo arquivo."""
    arq = _arquivo(tmp_path / "br.csv", ["PIX", "TED", "Boleto", "Cartão", "Espécie"], semente=3)
    amb = Ambiente(tmp_path, dois)
    painel = _scores(amb, amb.analisar(arq))
    lote, _ = modelo_minimo_g2.prever("lavagem", arq)
    np.testing.assert_allclose(painel["score_bruto"].to_numpy(), lote["score_lavagem"].to_numpy(), rtol=0, atol=1e-12)


def test_arquivo_do_ibm_usa_o_modelo_estrangeiro(tmp_path, dois):
    amb = Ambiente(tmp_path, dois)
    fim = amb.analisar(_arquivo(tmp_path / "ibm.csv", ["Wire", "ACH", "Cheque", "PIX"]))
    assert fim["status"] == "concluida"
    assert (fim["modelo"]["cenario"], fim["modelo"]["versao"], fim["modelo"]["representacao"]) == (
        "estrangeiro", "teste-lavagem", "original")
    assert fim["modelo"]["atributos"] == 27 + 3 + 3  # formatos ACH, Cheque e Wire; moedas Euro, US Dollar e Yen
    assert fim["modelo"]["escolha"]["linhas_por_cenario"] == {"estrangeiro": 45, "brasil": 15}


def test_empate_e_formato_desconhecido_usam_o_estrangeiro(tmp_path, dois):
    amb = Ambiente(tmp_path, dois)
    fim = amb.analisar(_arquivo(tmp_path / "empate.csv", ["ACH", "PIX"]))
    assert fim["modelo"]["cenario"] == "estrangeiro" and fim["modelo"]["escolha"]["empate"] is True
    fim = amb.analisar(_arquivo(tmp_path / "novo.csv", ["Formato Novo"]))
    assert fim["modelo"]["cenario"] == "estrangeiro" and fim["modelo"]["escolha"]["linhas_por_cenario"] == {
        "estrangeiro": 0, "brasil": 0}


def test_modelo_escolhido_com_erro_termina_a_analise_sem_trocar_de_modelo(tmp_path, modelo_minimo):
    carregados = []

    def carregar(cid: str):
        carregados.append(cid)
        if cid == "brasil":
            raise ErroModelo("modelos/brasil/modelo_unificado.joblib não confere com o SHA-256 do manifesto.",
                             "Rode python -m src.ml.provisionamento (com internet) para baixar o modelo.")
        return modelo_minimo

    catalogo = cn.CatalogoModelos({"estrangeiro": ["ACH", "Cheque", "Wire"], "brasil": ["PIX", "TED"]}, carregar)
    amb = Ambiente(tmp_path, catalogo)
    fim = amb.analisar(_arquivo(tmp_path / "br.csv", ["PIX", "TED"]))
    assert fim["status"] == "erro" and fim["resultados"]["disponiveis"] is False
    erro = fim["erros"][-1]
    assert erro["etapa"] == "pontuacao" and "modelos/brasil/" in erro["causa"] and "SHA-256" in erro["causa"]
    assert erro["acao"].startswith("Rode python -m src.ml.provisionamento")
    assert fim["modelo"]["cenario"] == "brasil" and "versao" not in fim["modelo"]  # a escolha ficou registrada
    assert carregados == ["brasil"]  # o modelo do outro cenário nem foi carregado


def test_com_um_modelo_so_os_scores_nao_mudam(tmp_path, modelo_minimo):
    """Um modelo só, direto (como antes da decisão 0004) ou num catálogo: mesma escolha, mesmos scores."""
    arq = _arquivo(tmp_path / "x.csv", ["PIX", "Wire", "TED"], semente=7)
    direto = Ambiente(tmp_path / "a", modelo_minimo)
    catalogo = Ambiente(tmp_path / "b", cn.CatalogoModelos.de_modelos({"estrangeiro": modelo_minimo}))
    m1, m2 = direto.analisar(arq), catalogo.analisar(arq)
    assert m1["modelo"]["cenario"] == m2["modelo"]["cenario"] == "estrangeiro"
    pd.testing.assert_frame_equal(_scores(direto, m1), _scores(catalogo, m2))
    lote, _ = modelo_minimo.prever("lavagem", arq)  # o cálculo em lote do treino e da CLI
    np.testing.assert_allclose(_scores(direto, m1)["score_bruto"].to_numpy(), lote["score_lavagem"].to_numpy(),
                               rtol=0, atol=1e-12)


def test_api_lista_os_modelos_e_mostra_as_metricas_do_modelo_usado(tmp_path, modelo_minimo, modelo_minimo_g2):  # noqa: F811
    cli = abrir_cliente(tmp_path, None, modelos={"estrangeiro": modelo_minimo, "brasil": modelo_minimo_g2})
    estado = cli.get("/api/painel/estado").get_json()
    assert [(m["cenario"], m["disponivel"], m["versao"]) for m in estado["modelos"]] == [
        ("estrangeiro", True, "teste-lavagem"), ("brasil", True, "teste-brasil-g2")]
    assert estado["modelo"]["cenario"] == "estrangeiro" and "RN-M13" in estado["escolha_do_modelo"]
    arq = _arquivo(tmp_path / "br.csv", ["PIX", "TED"])
    with open(arq, "rb") as fh:
        ds = cli.post("/api/painel/datasets", data={"arquivo": (fh, "br.csv")},
                      content_type="multipart/form-data").get_json()
    import time
    for _ in range(200):
        reg = cli.get(f"/api/painel/datasets/{ds['id']}").get_json()
        if reg["status"] not in ("enviado", "validando"):
            break
        time.sleep(0.05)
    # antes de analisar, a validação já diz qual modelo a análise vai usar
    assert reg["modelo_previsto"]["cenario"] == "brasil" and reg["modelo_previsto"]["cenario_nome"] == "brasileiro"
    assert [d.get("modelo_previsto", {}).get("cenario") for d in cli.get("/api/painel/datasets").get_json()["datasets"]
            if d["id"] == ds["id"]] == ["brasil"]
    m = cli.post("/api/painel/analises", json={"dataset_id": ds["id"]}).get_json()
    for _ in range(400):
        m = cli.get(f"/api/painel/analises/{m['id']}").get_json()
        if m["status"] != "em_andamento":
            break
        time.sleep(0.05)
    assert m["status"] == "concluida" and m["modelo"]["cenario"] == "brasil"
    met = cli.get(f"/api/painel/operacao/metricas?analise={m['id']}").get_json()
    assert met["historicas"]["cenario"] == "brasil" and met["historicas"]["disponivel"] is False
    assert met["pastas_consultadas"] == ["artefatos_ml/brasil/resultados", "modelos/brasil/resultados"]
    sem = cli.get("/api/painel/operacao/metricas").get_json()
    assert sem["historicas"]["cenario"] == "estrangeiro"


def test_com_um_modelo_so_a_validacao_nao_mostra_o_modelo_previsto(tmp_path, modelo_minimo):
    cli = abrir_cliente(tmp_path, modelo_minimo)
    arq = _arquivo(tmp_path / "ibm.csv", ["ACH", "Wire"])
    with open(arq, "rb") as fh:
        ds = cli.post("/api/painel/datasets", data={"arquivo": (fh, "ibm.csv")},
                      content_type="multipart/form-data").get_json()
    import time
    for _ in range(200):
        reg = cli.get(f"/api/painel/datasets/{ds['id']}").get_json()
        if reg["status"] not in ("enviado", "validando"):
            break
        time.sleep(0.05)
    assert reg["status"] == "valido" and "modelo_previsto" not in reg


def test_aviso_de_moeda_sem_taxa_diz_a_moeda_base_do_modelo(tmp_path, modelo_minimo, modelo_minimo_g2):  # noqa: F811
    """O modelo brasileiro converte para reais: o aviso de moeda sem taxa não fala em USD para ele."""
    import copy
    br = copy.deepcopy(modelo_minimo_g2)
    prep = br.codificadores["financeiro"]
    prep.cambio, prep.info_cambio = {"Brazil Real": 1.0}, {**(prep.info_cambio or {}), "moeda_base": "Brazil Real"}
    amb = Ambiente(tmp_path, cn.CatalogoModelos.de_modelos({"estrangeiro": modelo_minimo, "brasil": br}))
    fim = amb.analisar(_arquivo(tmp_path / "br.csv", ["PIX", "TED"]))  # valores em US Dollar
    assert fim["status"] == "concluida" and fim["modelo"]["cenario"] == "brasil"
    avisos = [e["mensagem"] for e in amb.registro.listar("ml") if e["evento"] == "sem_taxa_de_cambio"]
    assert avisos == ["Transações em moeda sem taxa de câmbio aprendida (valor em reais ausente)"]
