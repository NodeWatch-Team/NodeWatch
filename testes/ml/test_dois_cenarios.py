"""Estudo dos dois cenários (pesquisa/trilha_modelo/scripts/dois_cenarios.py), com dados pequenos.

O estudo de verdade precisa do HI-Small e do LI-Small; aqui o caminho inteiro roda com transações sintéticas no
formato interno e mundos pequenos do gerador brasileiro, para pegar erro de código antes da execução registrada.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "pesquisa" / "trilha_modelo" / "scripts"))

import dois_cenarios as dc  # noqa: E402
import gerar_dados as gerador  # noqa: E402  (o script põe pesquisa/gerador_brasil no caminho)
from testes.ml.conftest import gerar_transacoes  # noqa: E402

DIA = 1440
FORMATOS_IBM = ("ACH", "Bitcoin", "Cash", "Cheque", "Credit Card", "Reinvestment", "Wire")


def test_cada_formato_dos_dois_cenarios_tem_uma_categoria_propria():
    assert len(dc.LISTA_CATEGORIAS) == 7
    for formatos in (FORMATOS_IBM, gerador.FORMATOS):
        cats = [dc.CATEGORIAS[f] for f in formatos]
        assert len(set(cats)) == len(cats)  # dentro de um cenário, a troca não junta formatos
    # A correspondência é a mesma do --formatos-ibm do gerador.
    assert all(dc.CATEGORIAS[br] == dc.CATEGORIAS[ibm] for br, ibm in gerador.FORMATOS_IBM.items())
    with pytest.raises(dc.Parada, match="sem categoria"):
        dc.categorizar(pd.Series(["ACH", "Pix por aproximação"]))


def test_g2_tira_so_a_identidade_da_moeda():
    g1 = ["log_valor_usd", "moeda_diferente", "formato_cartao", "moeda_Euro", "moeda_US Dollar"]
    assert dc.colunas_g2(g1, ["Euro", "US Dollar"]) == ["log_valor_usd", "moeda_diferente", "formato_cartao"]


def _conjunto_ibm(nome: str, semente: int) -> dc.Conjunto:
    t = gerar_transacoes(n=6_000, n_contas=150, semente=semente)
    t["moeda_pagamento"] = t["moeda_pagamento"].cat.rename_categories({"Yen": "Brazil Real"})
    t["moeda_recebimento"] = t["moeda_recebimento"].cat.rename_categories({"Yen": "Brazil Real"})
    minuto = t["minuto"].to_numpy()
    inicio = int(minuto.min())
    corte = inicio + 4 * DIA
    pos = np.flatnonzero(t["rotulo"].to_numpy() == 1)
    pos = pos[np.arange(len(pos)) % 4 != 0]  # um em cada quatro positivos fica sem tipologia
    casados = pd.DataFrame({"tentativa": (minuto[pos] - inicio) // int(1.5 * DIA), "minuto": minuto[pos],
                            "id_transacao": t["id_transacao"].to_numpy()[pos], "tipo_padrao": "STACK"})
    return dc.Conjunto(nome, "ibm", t, casados, np.flatnonzero(minuto < corte), np.flatnonzero(minuto >= corte),
                       corte, {"linhas": len(t)})


def _mundo(semente: int, nome: str) -> dc.Conjunto:
    return dc.mundo_brasileiro(semente, nome, {"clientes": 300, "dias": 21, "tentativas": 24}, dias_treino=14)


def test_mundo_brasileiro_vira_formato_interno_com_tentativas():
    m = _mundo(5, "br")
    t = m.trans
    assert {"minuto", "conta_origem", "conta_destino", "valor_pago", "moeda_pagamento", "formato", "rotulo"} <= set(t)
    assert set(t["moeda_pagamento"].astype(str)) == {gerador.MOEDA}
    # Cada transação de lavagem está no arquivo de tentativas, com o minuto certo.
    assert set(m.casados["id_transacao"]) == set(np.flatnonzero(t["rotulo"].to_numpy() == 1))
    assert (t["minuto"].to_numpy()[m.casados["id_transacao"].to_numpy()] == m.casados["minuto"].to_numpy()).all()
    assert (t["minuto"].to_numpy()[m.idx_treino] < m.inicio_avaliacao).all()
    assert (t["minuto"].to_numpy()[m.idx_avaliacao] >= m.inicio_avaliacao).all()
    assert len(m.idx_treino) + len(m.idx_avaliacao) == len(t)
    assert m.contagens["sha256_transacoes"] == _mundo(5, "br").contagens["sha256_transacoes"]


def test_juntos_da_o_mesmo_peso_total_a_cada_cenario():
    rng = np.random.default_rng(0)
    a = (pd.DataFrame({"x": rng.random(5_000)}), (rng.random(5_000) < 0.01).astype(int))
    b = (pd.DataFrame({"x": rng.random(800)}), (rng.random(800) < 0.05).astype(int))
    X, y, w = dc.amostras_com_peso([a, b], semente=3)
    n_a = len(dc._amostra(a[1], 3)[0])
    assert w[:n_a].sum() == pytest.approx(w[n_a:].sum())
    assert len(X) == len(y) == len(w)


def test_estudo_para_sem_ler_dados_com_outra_versao_do_gerador(monkeypatch, tmp_path):
    monkeypatch.setattr(dc.gerador, "VERSAO", "9.9.9")
    monkeypatch.setattr(sys, "argv", ["dois_cenarios.py", "--dados", str(tmp_path / "nao_existe")])
    assert dc.main() == 2


def test_estudo_roda_de_ponta_a_ponta_em_dados_pequenos():
    hi, li = _conjunto_ibm("hi", 11), _conjunto_ibm("li", 12)
    br1, br2 = _mundo(101, "br101"), _mundo(102, "br102")
    r, scores = dc.executar(hi, li, br1, br2, sementes=(42, 7), reamostras=20, faixa_m0=(0.0, 1.0))
    g1, g2 = r["colunas"]["G1"], r["colunas"]["G2"]
    moedas = sorted(set(hi.trans["moeda_pagamento"].astype(str).to_numpy()[hi.idx_treino]))
    assert set(g1) - set(g2) == {f"moeda_{m}" for m in moedas}
    assert "moeda_diferente" in g2  # atributo numérico, existe nos dois cenários (Emenda 1 do registro)
    assert sum(c.startswith("formato_") for c in g1) == 7
    assert r["cambio"]["real_para_dolar"] > 0
    assert set(r["medidas"]) == set(dc.MODELOS)
    for modelo in dc.MODELOS:
        for conjunto in ("hi", "li", "br101", "br102"):
            m = r["medidas"][modelo]["42"][conjunto]
            assert 0 <= m["ap_sem_continuacao"] <= 1 and "topk_media_dos_dias" in m["no_limiar"]
    leitura = r["leitura"]
    assert leitura["0_conferencia"]["dentro_da_faixa_m0"] is True
    assert isinstance(leitura["3_modelo_unico"]["juntos_serve_aos_dois"], bool)
    assert isinstance(leitura["2_transferencia"]["ibm_nao_serve_ao_brasil"], bool)
    assert len(scores) == 4 * 2 * 4
