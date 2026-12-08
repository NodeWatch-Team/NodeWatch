"""A documentação bate com o código: rotas, constantes, testes citados, modelo e contagem de testes.

Cada teste compara o que um documento afirma com o que o código usa de fato. Quando um falha, corrija no mesmo
commit o documento (ou o código, se o documento estiver certo):

* a tabela da API (seção 6 do documento principal) contra as rotas registradas no Flask;
* a tabela de limites (seção 11) contra as constantes de ``src/painel``;
* os testes citados no catálogo de regras (seção 9) contra as funções que existem em ``testes/``;
* a tabela de ``testes/README.md`` contra os arquivos de teste;
* a versão e o limiar do modelo citados contra ``modelos/``;
* o selo e o comando de testes do README contra a quantidade de testes da suíte.
"""

from __future__ import annotations

import importlib
import json
import re
from pathlib import Path

import pytest

from testes.documentacao.test_links import DOCUMENTOS, RAIZ

pytest.importorskip("flask")

PRINCIPAL = RAIZ / "docs" / "DOCUMENTO_PRINCIPAL.md"
README = RAIZ / "README.md"
CONTEXTO = RAIZ / "docs" / "projeto" / "CONTEXTO.md"
TESTES = RAIZ / "testes"
METODOS_IGNORADOS = {"HEAD", "OPTIONS"}


def _texto(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def _secao(texto: str, numero: int) -> str:
    """Texto da seção ``## N. Título`` até a próxima seção de mesmo nível."""
    m = re.search(rf"^## {numero}\. [^\n]*\n(.*?)(?=^## |\Z)", texto, re.M | re.S)
    assert m, f"seção {numero} não encontrada"
    return m.group(1)


def _sem_parametros(rota: str) -> str:
    return re.sub(r"<[^>]+>", "<>", rota)


def _rotas_do_servidor() -> set:
    from src.servidor import app
    return {(metodo, _sem_parametros(r.rule)) for r in app.url_map.iter_rules() if r.endpoint != "static"
            for metodo in r.methods - METODOS_IGNORADOS}


def _valor(obj, chave: str):
    """Primeiro valor de ``chave`` num JSON aninhado."""
    if isinstance(obj, dict):
        if chave in obj:
            return obj[chave]
        obj = list(obj.values())
    if isinstance(obj, list):
        for v in obj:
            achado = _valor(v, chave)
            if achado is not None:
                return achado
    return None


def test_tabela_da_api_e_a_lista_de_rotas_do_servidor():
    tabela = re.findall(r"^\| (GET|POST|PUT|PATCH|DELETE) \| `([^`]+)` \|", _secao(_texto(PRINCIPAL), 6), re.M)
    documento = {(m, _sem_parametros(r)) for m, r in tabela}
    servidor = _rotas_do_servidor()
    assert documento == servidor, (f"faltam no documento: {sorted(servidor - documento)}; "
                                   f"não existem no servidor: {sorted(documento - servidor)}")


def test_quantidade_de_rotas_citada_bate_com_o_servidor():
    n = sum(1 for _, rota in _rotas_do_servidor() if rota.startswith("/api/painel"))
    citacoes = {p.relative_to(RAIZ).as_posix(): int(x)
                for p in (PRINCIPAL, RAIZ / "src" / "README.md")
                for x in re.findall(r"(\d+) rotas de `/api/painel`", _texto(p))}
    assert citacoes, "nenhum documento cita a quantidade de rotas"
    assert all(x == n for x in citacoes.values()), f"o servidor tem {n} rotas em /api/painel; citado: {citacoes}"


def test_tabela_de_limites_bate_com_as_constantes_do_codigo():
    linhas = re.findall(r"^\| `([A-Z][A-Z0-9_]+)` \| ([\d.,]+) \| `(src/[\w/]+)\.py` \|",
                        _secao(_texto(PRINCIPAL), 11), re.M)
    assert len(linhas) >= 20, "a tabela de limites da seção 11 não foi encontrada"
    erradas = []
    for nome, valor, caminho in linhas:
        modulo = importlib.import_module(caminho.replace("/", "."))
        no_codigo = getattr(modulo, nome, None)
        no_documento = float(valor.replace(".", "").replace(",", "."))
        if no_codigo is None or float(no_codigo) != no_documento:
            erradas.append(f"{nome}: documento {valor}, código {no_codigo} ({caminho}.py)")
    assert not erradas, "\n".join(erradas)


def test_testes_citados_no_catalogo_de_regras_existem():
    arquivos = {f.name for f in TESTES.rglob("test_*.py")}
    funcoes = set()
    for f in TESTES.rglob("test_*.py"):
        funcoes |= set(re.findall(r"^def (test_\w+)", _texto(f), re.M))
    faltando = []
    regras = [l for l in _secao(_texto(PRINCIPAL), 9).splitlines() if l.startswith("| RN-")]
    assert len(regras) >= 70
    for linha in regras:
        regra = linha.split("|")[1].strip()
        for nome in re.findall(r"`(test_\w+(?:\.py)?)`", linha):
            if nome not in (arquivos if nome.endswith(".py") else funcoes):
                faltando.append(f"{regra}: {nome}")
    assert not faltando, "testes citados que não existem:\n" + "\n".join(faltando)


def test_readme_dos_testes_lista_cada_arquivo_de_teste():
    citados = set(re.findall(r"^\| `([\w/]+/test_\w+\.py)` \|", _texto(TESTES / "README.md"), re.M))
    existentes = {f.relative_to(TESTES).as_posix() for f in TESTES.rglob("test_*.py")}
    assert citados == existentes, (f"faltam no README: {sorted(existentes - citados)}; "
                                   f"não existem: {sorted(citados - existentes)}")


def test_versao_e_limiar_do_modelo_citados_sao_os_distribuidos():
    versao = _valor(json.loads(_texto(RAIZ / "modelos" / "MANIFESTO_MODELO.json")), "versao")
    limiar = _valor(json.loads(_texto(RAIZ / "modelos" / "metadados_modelo.json")), "limiar_alerta")
    assert versao and limiar
    limiar_txt = f"{limiar:.4f}"
    for doc in (README, PRINCIPAL, CONTEXTO, RAIZ / "modelos" / "README.md"):
        assert versao in _texto(doc), f"{doc.name} não cita a versão {versao}"
    for doc in (README, PRINCIPAL, CONTEXTO):
        texto = _texto(doc)
        assert limiar_txt in texto or limiar_txt.replace(".", ",") in texto, f"{doc.name} não cita o limiar {limiar_txt}"
    outras = {d.relative_to(RAIZ).as_posix(): sorted(set(re.findall(r"lavagem-\d{8}T\d{6}Z", _texto(d))) - {versao})
              for d in DOCUMENTOS}
    assert not {k: v for k, v in outras.items() if v}, f"versões antigas do modelo citadas: {outras}"


def _suite_inteira(request) -> bool:
    """Só dá para conferir a contagem quando todos os arquivos de teste foram coletados, sem filtro."""
    opcoes = request.config.option
    if opcoes.keyword or opcoes.markexpr or getattr(opcoes, "lf", False) or getattr(opcoes, "deselect", None):
        return False
    coletados = {Path(str(getattr(i, "path", None) or i.fspath)).resolve() for i in request.session.items}
    return coletados == {f.resolve() for f in TESTES.rglob("test_*.py")}


def test_contagem_de_testes_do_readme(request):
    if not _suite_inteira(request):
        pytest.skip("a contagem só é conferida quando a suíte inteira roda")
    n = len(request.session.items)
    texto = _texto(README)
    selo = re.search(r"badge/testes-(\d+)%20passando", texto)
    assert selo and int(selo.group(1)) == n, f"o selo do README diz {selo and selo.group(1)}; a suíte tem {n}"
    comando = re.findall(r"# (\d+) testes, dados sintéticos", texto)
    assert comando and all(int(x) == n for x in comando), f"o README diz {comando}; a suíte tem {n}"
