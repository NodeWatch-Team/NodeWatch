"""BR0, referência do modelo brasileiro (pesquisa/trilha_modelo/scripts/br0_referencia.py), com dados pequenos.

O estudo de verdade precisa do HI-Small; aqui o caminho inteiro roda com transações sintéticas e mundos pequenos do
gerador, para pegar erro de código antes da execução registrada.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "pesquisa" / "trilha_modelo" / "scripts"))

import br0_referencia as br0  # noqa: E402
import dois_cenarios as dc  # noqa: E402
from testes.ml.test_dois_cenarios import _conjunto_ibm, _mundo  # noqa: E402


def test_recortes_separam_continuacao_e_isoladas():
    y = np.array([0, 1, 1, 0, 1, 1])
    continuacao = np.array([False, True, False, False, False, False])
    tipologia = pd.Series(["conta_de_passagem", "conta_de_passagem", br0.gerador.ISOLADA, "valores_redondos"])
    av = dc.Avaliacao("m", y, np.arange(6), np.array(["d"] * 6), continuacao, {"tipologia": tipologia},
                      np.array(["x"] * 6))
    r = br0.mascaras(av)
    np.testing.assert_array_equal(r["sem_continuacao"], [True, False, True, True, True, True])
    # Sem isoladas: o positivo isolado (linha 4) sai; os negativos ficam.
    np.testing.assert_array_equal(r["sem_continuacao_sem_isoladas"], [True, False, True, True, False, True])
    # Só isoladas: os outros positivos saem.
    np.testing.assert_array_equal(r["so_isoladas"], [True, False, False, True, True, False])


def test_br0_para_sem_ler_dados_com_outra_versao_do_gerador(monkeypatch, tmp_path):
    monkeypatch.setattr(br0.gerador, "VERSAO", "0.2.0")
    monkeypatch.setattr(sys, "argv", ["br0_referencia.py", "--dados", str(tmp_path / "nao_existe")])
    assert br0.main() == 2


def test_br0_roda_de_ponta_a_ponta_em_dados_pequenos():
    hi = _conjunto_ibm("hi", 11)
    m1, m2 = _mundo(201, "mundo201"), _mundo(202, "mundo202")
    r, scores = br0.executar(hi, m1, m2, sementes=(42, 7), reamostras=20)
    assert "moeda_diferente" in r["colunas_g2"]
    assert not any(c.startswith("moeda_") and c != "moeda_diferente" for c in r["colunas_g2"])
    for semente in ("42", "7"):
        br = r["medidas"]["BR-G2"][semente]["mundo201"]
        assert "no_limiar" in br and 0 <= br["ap_sem_continuacao_sem_isoladas"] <= 1
        assert "no_limiar" not in r["medidas"]["IBM-G2"][semente]["mundo201"]  # IBM-G2 só pela AP
    leitura = r["leitura"]
    assert isinstance(leitura["2_facil_demais"]["facil_demais"], bool)
    assert isinstance(leitura["2b_isoladas_dificeis"]["isoladas_faceis"], bool)
    assert isinstance(leitura["3_transferencia"]["ibm_nao_serve_ao_brasil"], bool)
    assert leitura["5_consequencia"] in {"referencia_brasileira_aceita", "nova_versao_do_gerador_antes_do_R40",
                                         "explicar_antes_do_R40"}
    assert len(scores) == 2 * 2 * 2
