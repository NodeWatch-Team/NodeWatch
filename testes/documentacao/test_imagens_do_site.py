"""As capturas do site saem de `scripts/site/preparar_imagens.py`, sem órfãs e sem originais faltando.

Em 17/11/2026 três capturas foram postas direto em `site-assets/img/`, sem original no repositório; rodar o
script trocava a visão geral do site por uma tela antiga. O script é lido como texto (ele precisa de Pillow,
que não faz parte das dependências do servidor).
"""

import ast
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SCRIPT = RAIZ / "scripts" / "site" / "preparar_imagens.py"


def _atribuicoes() -> dict:
    arvore = ast.parse(SCRIPT.read_text(encoding="utf-8"))
    return {alvo.id: no.value for no in arvore.body if isinstance(no, ast.Assign)
            for alvo in no.targets if isinstance(alvo, ast.Name)}


def _pasta_das_capturas() -> Path:
    def partes(no) -> list:  # RAIZ / "docs" / "..." lido da esquerda para a direita
        if isinstance(no, ast.BinOp):
            return partes(no.left) + partes(no.right)
        return [no.value] if isinstance(no, ast.Constant) and isinstance(no.value, str) else []

    return RAIZ.joinpath(*partes(_atribuicoes()["CAPTURAS_ORIGINAIS"]))


def _saidas_e_originais() -> tuple[set, set]:
    valores = _atribuicoes()
    capturas = ast.literal_eval(valores["CAPTURAS"])
    prontas = ast.literal_eval(valores["CAPTURAS_PRONTAS"])
    saidas = {c[-1] for c in capturas} | {nome for _, nome in prontas}
    originais = {c[0] for c in capturas} | {orig for orig, _ in prontas}
    return saidas, originais


def _telas_usadas_pelo_site() -> set:
    fontes = [RAIZ / "index.html", *sorted((RAIZ / "site-assets" / "js").glob("*.js"))]
    usadas = set()
    for f in fontes:
        usadas |= set(re.findall(r"site-assets/img/(tela-[\w-]+\.jpg)", f.read_text(encoding="utf-8")))
    return usadas


def test_toda_tela_do_site_sai_do_script():
    saidas, _ = _saidas_e_originais()
    usadas = _telas_usadas_pelo_site()
    assert usadas, "o site deveria usar capturas tela-*.jpg"
    assert usadas <= saidas, f"telas usadas pelo site sem entrada no script: {sorted(usadas - saidas)}"


def test_o_script_nao_gera_tela_que_o_site_nao_usa():
    saidas, _ = _saidas_e_originais()
    assert saidas <= _telas_usadas_pelo_site()


def test_originais_e_saidas_existem():
    saidas, originais = _saidas_e_originais()
    pasta = _pasta_das_capturas()
    faltando = sorted(o for o in originais if not (pasta / o).is_file())
    assert not faltando, f"originais ausentes em {pasta.relative_to(RAIZ)}: {faltando}"
    assert all((RAIZ / "site-assets" / "img" / s).is_file() for s in saidas)


def test_nenhuma_tela_orfa_em_site_assets():
    presentes = {p.name for p in (RAIZ / "site-assets" / "img").glob("tela-*.jpg")}
    assert presentes <= _telas_usadas_pelo_site(), f"capturas sem uso no site: {sorted(presentes - _telas_usadas_pelo_site())}"


def _dimensoes_jpg(caminho: Path) -> tuple[int, int]:
    """Largura e altura lidas do marcador SOF do JPG (sem Pillow)."""
    dados = caminho.read_bytes()
    i = 2
    while i + 9 < len(dados):
        marcador, tamanho = dados[i + 1], int.from_bytes(dados[i + 2:i + 4], "big")
        if marcador in (0xC0, 0xC1, 0xC2):
            return int.from_bytes(dados[i + 7:i + 9], "big"), int.from_bytes(dados[i + 5:i + 7], "big")
        i += 2 + tamanho
    raise ValueError(f"sem marcador SOF: {caminho}")


def test_dimensoes_declaradas_no_html_sao_as_das_imagens():
    # a figura do grafo declarava 982x614, de uma captura antiga; medidas erradas reservam o espaço errado na página
    html = (RAIZ / "index.html").read_text(encoding="utf-8")
    figuras = re.findall(r'<img src="\./site-assets/img/(tela-[\w-]+\.jpg)" width="(\d+)" height="(\d+)"', html)
    assert len(figuras) == 4
    for nome, largura, altura in figuras:
        assert _dimensoes_jpg(RAIZ / "site-assets" / "img" / nome) == (int(largura), int(altura)), nome
