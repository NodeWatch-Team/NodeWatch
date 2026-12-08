"""A versão do sistema e o histórico de versões (``CHANGELOG.md``) andam juntos.

Confere que:

* a versão mais recente do histórico é a de ``src.__version__``, a da linha "Versão atual do sistema" e a da
  seção 1 do documento principal;
* a seção "Não lançado" vem antes de todas as versões;
* as versões estão em ordem decrescente e as datas não voltam no tempo;
* a partir da 1.0.0, o número sobe conforme a classe mais alta da versão (C → MAIOR, B → MENOR, A → CORREÇÃO);
* cada versão tem a ficha e as partes que nunca faltam ("Regras e decisões" e "Ao atualizar").

Quando um destes testes falha ao fechar uma versão, siga a seção "Como atualizar" do ``CHANGELOG.md``.
"""

from __future__ import annotations

import re
from datetime import datetime

import src
from testes.documentacao.test_links import RAIZ

CHANGELOG = RAIZ / "CHANGELOG.md"
PRINCIPAL = RAIZ / "docs" / "DOCUMENTO_PRINCIPAL.md"
TITULO = re.compile(r"^## (\d+)\.(\d+)\.(\d+) · (\d{2}/\d{2}/\d{4}) · \S", re.M)
CLASSE = re.compile(r"^\| \*\*Classe mais alta\*\* \| (\S+)", re.M)
CAMPOS = ("**Classe mais alta**", "**Modelo**", "**Testes**", "**Commits**", "**Onde está**")
PARTES_FIXAS = ("### Regras e decisões", "### Ao atualizar")


def _texto() -> str:
    return CHANGELOG.read_text(encoding="utf-8")


def _versoes() -> list:
    texto = _texto()
    titulos = list(TITULO.finditer(texto))
    versoes = []
    for i, m in enumerate(titulos):
        fim = titulos[i + 1].start() if i + 1 < len(titulos) else len(texto)
        corpo = texto[m.end():fim]
        classe = CLASSE.search(corpo)
        versoes.append({
            "numero": tuple(int(x) for x in m.groups()[:3]),
            "data": datetime.strptime(m.group(4), "%d/%m/%Y"),
            "classe": classe.group(1) if classe else None,
            "corpo": corpo,
            "inicio": m.start(),
        })
    return versoes


def test_versao_do_sistema_e_a_mais_recente_do_historico():
    versoes = _versoes()
    assert versoes, "nenhuma versão no formato '## X.Y.Z · dd/mm/aaaa · título'"
    atual = ".".join(map(str, versoes[0]["numero"]))
    assert src.__version__ == atual, f"src.__version__ é {src.__version__}; a última versão do histórico é {atual}"
    topo = re.search(r"Versão atual do sistema: (\d+\.\d+\.\d+)", _texto())
    assert topo and topo.group(1) == atual, f"a linha 'Versão atual do sistema' diz {topo and topo.group(1)}"
    secao1 = re.search(r"^## 1\. [^\n]*\n(.*?)(?=^## )", PRINCIPAL.read_text(encoding="utf-8"), re.M | re.S)
    assert secao1 and f"`{atual}`" in secao1.group(1), f"a seção 1 do documento principal não cita `{atual}`"


def test_nao_lancado_vem_antes_das_versoes():
    texto = _texto()
    assert re.search(r"^## Não lançado$", texto, re.M), "falta a seção '## Não lançado'"
    assert texto.index("\n## Não lançado") < _versoes()[0]["inicio"]


def test_versoes_em_ordem_decrescente_e_datas_coerentes():
    versoes = _versoes()
    for nova, antiga in zip(versoes, versoes[1:]):
        assert nova["numero"] > antiga["numero"], f"{nova['numero']} deveria ser maior que {antiga['numero']}"
        assert nova["data"] >= antiga["data"], f"a data de {nova['numero']} é anterior à de {antiga['numero']}"


def test_numero_sobe_conforme_a_classe_mais_alta():
    versoes = _versoes()
    for nova, antiga in zip(versoes, versoes[1:]):
        if antiga["numero"] < (1, 0, 0):
            continue  # nas versões 0.x as classes ainda não existiam
        maior, menor, correcao = antiga["numero"]
        esperado = {"C": (maior + 1, 0, 0), "B": (maior, menor + 1, 0), "A": (maior, menor, correcao + 1)}
        assert nova["classe"] in esperado, f"{nova['numero']}: classe mais alta deve ser A, B ou C"
        assert nova["numero"] == esperado[nova["classe"]], (
            f"depois de {antiga['numero']}, uma versão de classe {nova['classe']} é "
            f"{esperado[nova['classe']]}, não {nova['numero']}")


def test_cada_versao_tem_a_ficha_e_as_partes_fixas():
    for v in _versoes():
        faltam = [c for c in CAMPOS + PARTES_FIXAS if c not in v["corpo"]]
        assert not faltam, f"versão {v['numero']} sem {faltam}"
        if v["numero"] >= (1, 0, 0):
            assert v["classe"] in ("A", "B", "C"), f"versão {v['numero']}: classe mais alta {v['classe']!r}"

