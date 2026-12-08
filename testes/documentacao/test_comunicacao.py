"""RN-C03: telas, inicializadores, servidor, site e guias não dizem que o NodeWatch detecta fraude.

O sistema prioriza sinais de lavagem de dinheiro aprendidos em dados sintéticos (RN-P03). Até 07/12/2026 o
banner do servidor dizia "Assistente de Analise de Fraudes" e o inicializador do Windows, "FRAUD DETECTION".
Frases que negam ("não é prova de fraude") continuam permitidas: a lista abaixo só tem afirmações.
"""

import re
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[2]
PROIBIDAS = re.compile(r"fraud detection|antifraude|detec[cç][aã]o de fraude|an[aá]lise de fraude|detecta fraude",
                       re.IGNORECASE)
ARQUIVOS = [
    "src/servidor.py", "src/__init__.py", "src/sentinel_ia.py", "scripts/iniciar_nodewatch.ps1", "iniciar.bat",
    "iniciar.sh", "interface/painel.html", "index.html", "README.md", "docs/guias/INICIALIZADOR_WINDOWS.md",
    "docs/guias/COMO_FUNCIONA_O_NODEWATCH.md", "docs/guias/PAINEL_ANALISTA.md", "docs/guias/SENTINEL_AI.md",
    "docs/apresentacao/APRESENTACAO_NODEWATCH.md",
    *[p.relative_to(RAIZ).as_posix() for p in sorted((RAIZ / "interface" / "assets").glob("painel*.js"))],
    *[p.relative_to(RAIZ).as_posix() for p in sorted((RAIZ / "site-assets" / "js").glob("*.js"))],
]


@pytest.mark.parametrize("arquivo", ARQUIVOS)
def test_nao_afirma_deteccao_de_fraude(arquivo):
    texto = (RAIZ / arquivo).read_text(encoding="utf-8-sig")
    achados = [f"linha {texto.count(chr(10), 0, m.start()) + 1}: {m.group(0)}" for m in PROIBIDAS.finditer(texto)]
    assert not achados, "\n".join(achados)
