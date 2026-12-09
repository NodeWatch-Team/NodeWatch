"""Confirmação única do modelo brasileiro (pesquisa/trilha_modelo/scripts/confirmacao_br.py), com mundos pequenos.

A etapa de verdade mede o C1 congelado na BR1 e o modelo do IBM nos mundos 901 a 905 do gerador 0.3.0. Aqui o
caminho inteiro roda com mundos pequenos de sementes de teste, com um C1 congelado pelo src/treino/ nesses mundos e
o modelo do IBM distribuído em ``modelos/``, para pegar erro de código antes da execução registrada.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "pesquisa" / "trilha_modelo" / "scripts"))

import br1_candidatos as br1  # noqa: E402
import confirmacao_br as conf  # noqa: E402

from src.ml.modelos import ModeloUnificado  # noqa: E402

DESENVOLVIMENTO = {"mundo301": 11, "mundo302": 12, "mundo303": 13, "mundo304": 14}
CONFIRMACAO = {"mundo901": 21, "mundo902": 22, "mundo903": 23}
PARAMETROS = {"clientes": 400, "dias": 14, "tentativas": 16}
DIAS = 9
SEMENTES = (42, 7)


@pytest.fixture(scope="module")
def preparado(tmp_path_factory):
    base = tmp_path_factory.mktemp("confirmacao_br")
    dev = {n: m for n, (m, _) in br1.gerar_mundos(base / "dev", DESENVOLVIMENTO, PARAMETROS).items()}
    falso = {"leitura": {"4_consequencia": {"candidato_brasileiro": "C1"}},
             "medidas": {"C1": {"42": {"mundo301": {"ap_sem_continuacao": 0.5}}}}}
    c = br1.congelar(falso, base / "dev", base / "congelado", dias=DIAS, n_jobs=1)
    congelado = conf.conferir_congelado(base / "congelado" / "brasil", c["versao"], c["sha256_modelo"], dev)
    modelos, conferencia = conf.preparar_modelos(dev, congelado, sementes=SEMENTES, dias=DIAS, n_jobs=1)
    modelos[conf.IBM] = conf.Pontuador.de_modelo(ModeloUnificado.carregar(RAIZ / "modelos"))
    gerados = br1.gerar_mundos(base / "confirmacao", CONFIRMACAO, PARAMETROS)
    return base, c, modelos, conferencia, {n: m for n, (m, _) in gerados.items()}


@pytest.fixture(scope="module")
def medido(preparado):
    _, _, modelos, _, mundos = preparado
    return conf.medir(mundos, modelos, 0.5, sementes=SEMENTES, reamostras=20, dias=DIAS)


def test_constantes_seguem_o_registro():
    assert list(conf.MUNDOS_CONFIRMACAO.values()) == [901, 902, 903, 904, 905]
    assert not set(conf.MUNDOS_CONFIRMACAO.values()) & set(br1.MUNDOS.values())
    assert conf.MARGEM == 0.056 and conf.DIAS_TREINO == br1.DIAS_TREINO == 35
    assert conf.VERSAO_GERADOR == br1.VERSAO_GERADOR == "0.3.0"


def test_c1_treinado_de_novo_e_o_congelado(preparado):
    _, _, modelos, conferencia, _ = preparado
    assert conferencia["diferenca"] < conf.TOLERANCIA
    assert set(modelos) == {conf.C1, "C1/7", "R/42", "R/7", conf.IBM}


def test_congelado_com_outro_sha256_para_a_etapa(preparado):
    base, c, _, _, _ = preparado
    with pytest.raises(conf.Parada, match="SHA-256"):
        conf.conferir_artefato(base / "congelado" / "brasil", c["versao"], "0" * 64)
    with pytest.raises(conf.Parada, match="versão"):
        conf.conferir_artefato(base / "congelado" / "brasil", "lavagem-brasil-outra", c["sha256_modelo"])


def test_modelo_do_ibm_distribuido_confere():
    modelo = conf.conferir_artefato(RAIZ / "modelos", conf.VERSAO_IBM, conf.SHA256_IBM)
    assert len(modelo.codificadores["financeiro"].colunas) == 49


def test_blocos_nunca_juntam_o_mesmo_dia_de_mundos_diferentes():
    dia = np.array(["mundo901|2025-07-07", "mundo902|2025-07-07", "mundo901|2025-07-07", "mundo901|2025-07-08"])
    blocos = conf.blocos_por_dia_e_mundo(dia)
    assert sorted(map(list, blocos)) == [[0, 2], [1], [3]]


def test_confirmacao_roda_de_ponta_a_ponta_em_mundos_pequenos(medido):
    r, scores = medido
    assert set(r["medidas"]) == set(scores) and set(r["medidas"][conf.C1]) == {*CONFIRMACAO, "mundos_juntos"}
    juntos = r["avaliacao"]["mundos_juntos"]
    assert juntos["linhas"] == sum(r["avaliacao"][n]["linhas"] for n in CONFIRMACAO)
    d = r["leitura"]["1_decisao"]
    assert set(d["por_mundo"]) == set(CONFIRMACAO) and len(d["condicoes"]) == 3
    assert d["confirmacao_passa"] == all(d["condicoes"].values())
    assert d["diferenca"] == pytest.approx(d["ap_c1"] - d["ap_ibm"])
    assert r["leitura"]["5_consequencia"] in ("etapa_4_pode_seguir", "c1_nao_e_distribuido")
    assert set(r["leitura"]["3_ganho_da_br1"]) >= {"ganho", "intervalo_95", "amplitude_referencia"}
    assert set(r["faixa_entre_sementes"]) == {"C1", "R"}
    assert 0 <= r["baselines"]["ap_sem_continuacao_taxa_por_formato"] <= 1


def test_conferencia_cruzada_com_avaliar_cenario_brasil(preparado, medido):
    base, _, _, _, mundos = preparado
    r, _ = medido
    cruzada = conf.conferencia_cruzada(
        base / "congelado", [base / "confirmacao" / n for n in mundos],
        {n: r["medidas"][conf.C1][n]["ap_sem_continuacao"] for n in mundos},
        r["medidas"][conf.C1]["mundos_juntos"]["ap_sem_continuacao"], base / "avaliar.toml")
    assert cruzada["confere"], cruzada


def test_confirmacao_roda_uma_vez(tmp_path):
    (tmp_path / "confirmacao_br.json").write_text("{}", encoding="utf-8")
    with pytest.raises(conf.Parada, match="já rodou"):
        conf.conferir_ainda_nao_rodou(tmp_path / "confirmacao_br.json", tmp_path / "mundos")
    (tmp_path / "mundos").mkdir()
    with pytest.raises(conf.Parada, match="já existe"):
        conf.conferir_ainda_nao_rodou(tmp_path / "outro.json", tmp_path / "mundos")


def test_registro_fora_do_git_para_a_etapa():
    with pytest.raises(conf.Parada, match="não está commitado"):
        conf.arquivo_commitado(RAIZ / "pesquisa" / "trilha_modelo" / "REGISTRO_QUE_NAO_EXISTE.md")


def test_para_antes_de_gerar_os_mundos_com_outra_versao_do_gerador(monkeypatch, tmp_path):
    monkeypatch.setattr(conf.gerador, "VERSAO", "0.2.0")
    monkeypatch.setattr(conf, "TRABALHO", tmp_path / "trabalho")
    monkeypatch.setattr(conf, "RESULTADO", tmp_path / "confirmacao_br.json")
    assert conf.main() == 2
    assert not (tmp_path / "trabalho").exists() and not (tmp_path / "confirmacao_br.json").exists()
