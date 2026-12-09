"""BR1, candidatos do modelo brasileiro (pesquisa/trilha_modelo/scripts/br1_candidatos.py), com mundos pequenos.

A etapa de verdade usa os mundos 301 a 304 do gerador 0.3.0, com 56 dias. Aqui o caminho inteiro roda com mundos
pequenos de sementes de teste, para pegar erro de código antes da execução registrada. O congelamento confere que o
modelo treinado pelo src/treino/ é o mesmo que o script mediu.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "pesquisa" / "trilha_modelo" / "scripts"))

import br1_candidatos as br1  # noqa: E402

PEQUENOS = {"mundo301": 11, "mundo302": 12, "mundo303": 13, "mundo304": 14}
PARAMETROS = {"clientes": 400, "dias": 14, "tentativas": 16}
DIAS = 9
REFERENCIA = {"faixa": (0.0, 1.0), "linha_0004": 0.474, "por_semente": {"42": 0.43}}


@pytest.fixture(scope="module")
def mundos(tmp_path_factory):
    pasta = tmp_path_factory.mktemp("br1") / "mundos"
    return pasta, br1.gerar_mundos(pasta, PEQUENOS, PARAMETROS)


@pytest.fixture(scope="module")
def execucao(mundos):
    _, gerados = mundos
    return br1.executar({n: m for n, (m, _) in gerados.items()}, REFERENCIA, sementes=(42, 7), reamostras=20,
                        dias=DIAS, n_jobs=1)


def test_receitas_mudam_uma_coisa_so_em_relacao_a_referencia():
    r = br1.RECEITAS["R"]
    assert list(br1.RECEITAS)[0] == "R" and dict(r.params) == dict(br1.PARAMS_RF_REFERENCIA)
    for nome, c in br1.RECEITAS.items():
        diferencas = [c.mundos_treino != r.mundos_treino, c.familia != r.familia, dict(c.params) != dict(r.params),
                      c.fracao_negativos != r.fracao_negativos]
        assert sum(diferencas) == (0 if nome == "R" else 1 if c.familia == r.familia else 2), nome
    assert 901 not in br1.MUNDOS.values() and set(br1.AVALIACAO) <= set(br1.MUNDOS)


def test_br1_para_com_outra_versao_do_gerador(monkeypatch):
    monkeypatch.setattr(br1.gerador, "VERSAO", "0.2.0")
    monkeypatch.setattr(sys, "argv", ["br1_candidatos.py"])
    assert br1.main() == 2


def test_mundo_diferente_do_da_br0_para_a_etapa(mundos):
    _, gerados = mundos
    with pytest.raises(br1.Parada, match="diferente do da BR0"):
        br1.conferir_br0(gerados, {"mundo301": "0" * 64})
    assert br1.conferir_br0(gerados, {"mundo301": gerados["mundo301"][1]})


def test_br1_roda_de_ponta_a_ponta_em_mundos_pequenos(execucao):
    r, scores = execucao
    assert len(r["colunas_g2"]) == 34 and "moeda_diferente" in r["colunas_g2"]
    assert set(r["medidas"]) == set(br1.RECEITAS) and len(scores["mundo301"]) == len(br1.RECEITAS) * 2
    m = r["medidas"]["C1"]["42"]["mundo302"]
    assert "no_limiar" in m and 0 <= m["ap_sem_continuacao"] <= 1 and "recall_por_grupo" in m
    leitura = r["leitura"]
    assert set(leitura["2_ganho"]) == {"C1", "C2", "C3", "C4"}
    for g in leitura["2_ganho"].values():
        assert len(g["condicoes"]) == 4 and g["ganha"] == all(g["condicoes"].values())
    c = leitura["4_consequencia"]
    assert c["candidato_brasileiro"] == (c["vencedores"][0] if c["vencedores"] else "R")
    assert r["custo"]["C4"]["bytes_modelo_semente_42"] > 0


def test_referencia_fora_da_faixa_da_br0_para_antes_dos_candidatos(mundos):
    _, gerados = mundos
    with pytest.raises(br1.Parada, match="fora da faixa da BR0") as exc:
        br1.executar({n: m for n, (m, _) in gerados.items()}, {**REFERENCIA, "faixa": (0.999, 1.0)},
                     sementes=(42,), reamostras=5, dias=DIAS, n_jobs=1)
    assert list(exc.value.parcial["medidas"]) == ["R"]


@pytest.mark.parametrize("candidato", ["R", "C1", "C4"])
def test_congelado_pelo_src_treino_e_o_modelo_medido(mundos, execucao, tmp_path, candidato):
    pasta, _ = mundos
    r, _ = execucao
    r = {**r, "leitura": {**r["leitura"], "4_consequencia": {"vencedores": [], "candidato_brasileiro": candidato}}}
    c = br1.congelar(r, pasta, tmp_path / "congelado", dias=DIAS, n_jobs=1)
    assert c["confere"], c
    assert c["candidato"] == candidato and len(c["sha256_mundos"]) == len(br1.RECEITAS[candidato].mundos_treino)
    assert c["versao"].startswith("lavagem-brasil-")


def test_candidato_sem_opcao_no_src_treino_nao_e_congelado(mundos, execucao, tmp_path):
    pasta, _ = mundos
    r, _ = execucao
    r = {**r, "leitura": {**r["leitura"], "4_consequencia": {"vencedores": ["C3"], "candidato_brasileiro": "C3"}}}
    with pytest.raises(br1.Parada, match="opção que o src/treino/ ainda não tem"):
        br1.congelar(r, pasta, tmp_path / "congelado", dias=DIAS, n_jobs=1)
