"""Links e caminhos citados na documentação apontam para arquivos que existem.

Confere todo ``.md`` do repositório (fora das pastas de trabalho e do ``.venv``):

* links relativos ``[texto](caminho)`` e imagens ``![texto](caminho)``;
* âncoras ``[texto](arquivo.md#secao)`` e ``[texto](#secao)``: a seção precisa existir, com o nome que o GitHub
  gera a partir do título (minúsculas, sem pontuação, espaços viram hífens);
* caminhos do repositório escritos em código, como `docs/guias/PAINEL_ANALISTA.md` ou `src/painel/score.py`.

Ficam de fora os **registros**, que são mantidos como foram escritos e citam caminhos da época: as entregas
das disciplinas em ``docs/academico/``, as decisões em ``docs/decisoes/`` (só ganham notas datadas no topo) e
os registros de pesquisa listados em ``REGISTROS_DE_PESQUISA``. Os ``README.md`` dessas pastas são conferidos.

Quem cita um caminho antigo de propósito (o mapa de caminhos antigos em ``docs/README.md``, por exemplo) marca
a linha com ``MARCADOR_HISTORICO``.
"""

import re
from functools import lru_cache
from pathlib import Path
from urllib.parse import unquote

import pytest

RAIZ = Path(__file__).resolve().parents[2]
PASTAS_IGNORADAS = {".git", ".venv", "venv", "artefatos_ml", "artefatos_teste", "node_modules", "__pycache__",
                    ".pytest_cache", ".claude"}
# Registros de pesquisa: documentam experimentos encerrados com os caminhos daquele momento.
REGISTROS_DE_PESQUISA = {
    "pesquisa/hi_large/EMENDA_1_PURGA_POR_TENTATIVA.md",
    "pesquisa/hi_large/EMENDA_2_LOTE_CORRIGIDO_E_TESTE_FINAL.md",
    "pesquisa/hi_large/EMENDA_3_SEGUNDO_TESTE_FINAL.md",
    "pesquisa/hi_large/PARTICOES.md",
    "pesquisa/hi_large/PLANO_AVALIACAO.md",
    "pesquisa/hi_large/REGISTRO_EXPERIMENTOS_E_TREINOS.md",
    "pesquisa/hi_large/RELATORIO_HI_LARGE.md",
}
# Caminho antigo citado de propósito (mapa de caminhos, decisões): linha com este marcador não é conferida.
MARCADOR_HISTORICO = "<!-- caminho antigo -->"
PREFIXOS = ("docs/", "src/", "scripts/", "testes/", "interface/", "modelos/", "dados/", "pesquisa/",
            "site-assets/", ".github/")
LINK = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
CODIGO = re.compile(r"`([^`\n]+)`")
CAMINHO = re.compile(r"[\w./-]+")


def _documentos() -> list:
    docs = []
    for p in sorted(RAIZ.rglob("*.md")):
        rel = p.relative_to(RAIZ)
        if set(rel.parts[:-1]) & PASTAS_IGNORADAS:
            continue
        r = rel.as_posix()
        if r in REGISTROS_DE_PESQUISA:
            continue
        if r.startswith(("docs/academico/", "docs/decisoes/")) and p.name != "README.md":
            continue
        docs.append(p)
    return docs


def _linhas_fora_de_blocos(texto: str, todas: bool = False):
    """Linhas fora de blocos de código. Um bloco aberto com ``` só fecha com ```, e um aberto com ~~~ só com ~~~,
    então um modelo de documento com ``` dentro de ~~~ (como no CONTRIBUTING.md) fica todo de fora."""
    cerca = None
    for n, linha in enumerate(texto.splitlines(), 1):
        inicio = linha.lstrip()[:3]
        if inicio in ("```", "~~~") and cerca in (None, inicio):
            cerca = inicio if cerca is None else None
            continue
        if cerca is None and (todas or MARCADOR_HISTORICO not in linha):
            yield n, linha


def ancora(titulo: str) -> str:
    """Âncora que o GitHub gera para um título: tira código, links e pontuação; espaços viram hífens."""
    t = re.sub(r"`([^`]*)`", r"\1", titulo)
    t = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"[^\w\- ]", "", t.strip().lower())
    return t.replace(" ", "-")


@lru_cache(maxsize=None)
def ancoras(doc: Path) -> frozenset:
    """Âncoras dos títulos de um .md (títulos repetidos ganham -1, -2..., como no GitHub)."""
    vistas: dict = {}
    saida = set()
    for _, linha in _linhas_fora_de_blocos(doc.read_text(encoding="utf-8"), todas=True):
        m = re.match(r"^#{1,6}\s+(.+?)\s*#*\s*$", linha)
        if not m:
            continue
        a = ancora(m.group(1))
        saida.add(a if a not in vistas else f"{a}-{vistas[a]}")
        vistas[a] = vistas.get(a, 0) + 1
    return frozenset(saida)


def _problemas(doc: Path) -> list:
    problemas = []
    for n, linha in _linhas_fora_de_blocos(doc.read_text(encoding="utf-8")):
        for alvo in LINK.findall(linha):
            if re.match(r"^[a-z][a-z0-9+.-]*:", alvo, re.I):
                continue  # http, https, mailto...
            caminho = unquote(alvo.split("#", 1)[0].split("?", 1)[0])
            if caminho and not (doc.parent / caminho).exists():
                problemas.append(f"linha {n}: link para {alvo}")
                continue
            destino = (doc.parent / caminho).resolve() if caminho else doc
            if "#" in alvo and destino.suffix == ".md":
                secao = unquote(alvo.split("#", 1)[1])
                if secao not in ancoras(destino):
                    problemas.append(f"linha {n}: seção inexistente em {alvo}")
        for trecho in CODIGO.findall(linha):
            trecho = re.sub(r"(::\S+|:\d+(-\d+)?)$", "", trecho.strip())
            if not trecho.startswith(PREFIXOS) or not CAMINHO.fullmatch(trecho) or "NNNN" in trecho:
                continue  # comandos, trechos com espaço e modelos como docs/decisoes/NNNN-titulo.md
            if not (RAIZ / trecho).exists():
                problemas.append(f"linha {n}: caminho `{trecho}`")
    return problemas


DOCUMENTOS = _documentos()


def test_ha_documentos_para_conferir():
    nomes = {d.relative_to(RAIZ).as_posix() for d in DOCUMENTOS}
    assert "README.md" in nomes and len(nomes) > 15


@pytest.mark.parametrize("doc", DOCUMENTOS, ids=lambda d: d.relative_to(RAIZ).as_posix())
def test_links_e_caminhos_existem(doc):
    problemas = _problemas(doc)
    assert not problemas, "\n".join(problemas)
