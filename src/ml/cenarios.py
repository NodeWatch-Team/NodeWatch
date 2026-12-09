"""Cenários de uso e escolha do modelo pelo arquivo (decisão 0004; RN-M11-v2 e RN-M13).

O NodeWatch tem um modelo por cenário: o **estrangeiro** (IBM AML) e o **brasileiro** (gerador da própria equipe).
Cada modelo tem arquivo, manifesto e metadados próprios. O estrangeiro fica na raiz de ``modelos/`` e de
``artefatos_ml/``, como antes da decisão: instalações e endereços de download que já existiam continuam valendo. O
brasileiro fica na subpasta ``brasil/`` das duas.

Escolha (RN-M13)
    Cada análise usa o modelo cujo treino viu os formatos de pagamento de mais linhas do arquivo. Em empate,
    inclusive quando nenhuma linha tem formato conhecido, usa o do cenário estrangeiro. A moeda não decide, porque o
    IBM AML também tem real. Só entram na escolha os cenários que têm modelo neste servidor: com só o modelo do IBM,
    a escolha sempre dá esse modelo. A escolha não carrega nenhum modelo: os formatos vêm do preparador de um modelo
    já carregado ou dos metadados gravados junto do modelo. Se o modelo escolhido não carregar, a análise termina em
    erro; ela não troca de modelo sozinha.
"""

from __future__ import annotations

import json
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Mapping, Optional

ESTRANGEIRO = "estrangeiro"
BRASIL = "brasil"
PADRAO = ESTRANGEIRO  # o do empate e o de quando só há um modelo
PASTA_DISTRIBUIDA = "modelos"
PASTA_ATIVA = "artefatos_ml"
NOME_MODELO = "modelo_unificado.joblib"
NOME_METADADOS = "metadados_modelo.json"
NOME_MANIFESTO = "MANIFESTO_MODELO.json"


@dataclass(frozen=True)
class Cenario:
    id: str
    nome: str        # como aparece na tela, depois de "cenário"
    subpasta: str    # dentro de modelos/ e de artefatos_ml/ ("" é a própria pasta)
    dados: str       # de onde vêm os dados de treino (ressalva da RN-C01)


CENARIOS: Dict[str, Cenario] = {
    ESTRANGEIRO: Cenario(ESTRANGEIRO, "estrangeiro", "", "IBM AML HI-Small (sintético)"),
    BRASIL: Cenario(BRASIL, "brasileiro", "brasil", "dados gerados pela própria equipe (gerador brasileiro, sintético)"),
}


def cenario(cid: str) -> Cenario:
    if cid not in CENARIOS:
        raise ValueError(f"Cenário desconhecido: {cid}. Use um de {sorted(CENARIOS)}.")
    return CENARIOS[cid]


def pasta_distribuida(raiz: Path, cid: str) -> Path:
    sub = cenario(cid).subpasta
    return Path(raiz) / PASTA_DISTRIBUIDA / sub if sub else Path(raiz) / PASTA_DISTRIBUIDA


def pasta_ativa(raiz: Path, cid: str) -> Path:
    sub = cenario(cid).subpasta
    return Path(raiz) / PASTA_ATIVA / sub if sub else Path(raiz) / PASTA_ATIVA


def presentes(raiz: Path) -> List[str]:
    """Cenários com modelo neste servidor: manifesto em ``modelos/`` ou modelo instalado em ``artefatos_ml/``.

    O estrangeiro entra sempre: sem ele, o painel avisa que o modelo não está instalado, como antes da decisão 0004.
    """
    saida = [PADRAO]
    for cid in CENARIOS:
        if cid != PADRAO and ((pasta_distribuida(raiz, cid) / NOME_MANIFESTO).is_file()
                              or (pasta_ativa(raiz, cid) / NOME_MODELO).is_file()):
            saida.append(cid)
    return saida


def _ler_json(caminho: Path) -> Optional[Dict[str, Any]]:
    try:
        return json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def formatos_do_metadado(meta: Optional[Mapping[str, Any]]) -> Optional[List[str]]:
    """Formatos do arquivo vistos no treino, segundo ``metadados_modelo.json`` ou o manifesto de um modelo.

    Os metadados gravados depois da decisão 0004 trazem a lista (``preparador.formatos_vistos``). Os de antes (o
    modelo do IBM) não trazem; na representação original, as colunas ``formato_<nome>`` da cabeça ``lavagem`` são
    exatamente esses formatos.
    """
    if not meta:
        return None
    lista = (meta.get("preparador") or {}).get("formatos_vistos") or meta.get("formatos_vistos")
    if lista:
        return list(lista)
    colunas = ((meta.get("cabecas") or {}).get("lavagem") or {}).get("colunas_entrada") or []
    if (meta.get("preparador") or {}).get("representacao", "original") != "original":
        return None  # na G2 as colunas são categorias, não formatos do arquivo
    formatos = [c[len("formato_"):] for c in colunas if c.startswith("formato_")]
    return formatos or None


def formatos_gravados(raiz: Path, cid: str) -> List[str]:
    """Formatos vistos no treino do modelo do cenário, sem carregá-lo: o instalado vale mais que o distribuído."""
    for caminho in (pasta_ativa(raiz, cid) / NOME_METADADOS, pasta_distribuida(raiz, cid) / NOME_METADADOS,
                    pasta_distribuida(raiz, cid) / NOME_MANIFESTO):
        lista = formatos_do_metadado(_ler_json(caminho))
        if lista:
            return lista
    return []


def formatos_do_modelo(modelo: Any) -> List[str]:
    """Formatos vistos no treino, lidos do preparador de um modelo carregado."""
    prep = getattr(modelo, "codificadores", {}).get("financeiro") if modelo is not None else None
    return list(prep.formatos_vistos) if prep is not None else []


# ---------------------------------------------------------------------------
# Escolha
# ---------------------------------------------------------------------------
def _n(valor: int) -> str:
    return f"{int(valor):,}".replace(",", ".")


@dataclass
class Escolha:
    cenario: str
    linhas: int                          # linhas do arquivo consideradas
    linhas_por_cenario: Dict[str, int]   # linhas com formato visto no treino de cada modelo
    empate: bool
    motivo: str

    def para_dict(self) -> Dict[str, Any]:
        return {"cenario": self.cenario, "linhas": self.linhas, "linhas_por_cenario": dict(self.linhas_por_cenario),
                "empate": self.empate, "regra": "RN-M13", "motivo": self.motivo}


def escolher(contagem: Mapping[str, int], formatos_por_cenario: Mapping[str, Iterable[str]]) -> Escolha:
    """RN-M13: o cenário cujo treino viu os formatos de mais linhas; empate vai para o estrangeiro.

    ``contagem`` é o número de linhas do arquivo por formato, como escrito no arquivo.
    ``formatos_por_cenario`` tem só os cenários com modelo neste servidor.
    """
    if not formatos_por_cenario:
        raise ValueError("Nenhum modelo disponível para escolher.")
    total = int(sum(contagem.values()))
    por: Dict[str, int] = {}
    for cid, formatos in formatos_por_cenario.items():
        vistos = set(formatos)
        por[cid] = int(sum(n for f, n in contagem.items() if f in vistos))
    ordem = [c for c in CENARIOS if c in por] + [c for c in por if c not in CENARIOS]
    maximo = max(por.values())
    no_topo = [c for c in ordem if por[c] == maximo]
    empate = len(no_topo) > 1
    escolhido = PADRAO if empate and PADRAO in no_topo else no_topo[0]
    nome = CENARIOS[escolhido].nome if escolhido in CENARIOS else escolhido
    if len(por) == 1:
        motivo = (f"Só há o modelo do cenário {nome} neste servidor: a análise usa esse modelo. "
                  f"{_n(por[escolhido])} de {_n(total)} linhas têm formato de pagamento visto no treino dele.")
    elif empate:
        motivo = (f"Empate: {_n(maximo)} de {_n(total)} linhas têm formato visto no treino de cada modelo. "
                  f"Em empate vale o modelo do cenário {nome}.")
    else:
        outros = "; ".join(f"{CENARIOS[c].nome if c in CENARIOS else c}: {_n(por[c])}" for c in ordem if c != escolhido)
        motivo = (f"{_n(por[escolhido])} de {_n(total)} linhas têm formato de pagamento visto no treino do modelo do "
                  f"cenário {nome} ({outros}).")
    return Escolha(escolhido, total, {c: por[c] for c in ordem}, empate, motivo)


# ---------------------------------------------------------------------------
# Catálogo: os modelos que o painel pode usar
# ---------------------------------------------------------------------------
@dataclass
class CatalogoModelos:
    """Os modelos do painel, um por cenário, carregados só quando uma análise os escolhe.

    ``formatos``: cenário → formatos vistos no treino (define quem entra na escolha). ``carregar``: cenário →
    modelo; pode levantar :class:`src.ml.provisionamento.ErroModelo` ou ``FileNotFoundError``. O erro não fica
    guardado: depois de o modelo ser instalado, a próxima análise tenta de novo.
    """

    formatos: Dict[str, List[str]]
    carregar: Callable[[str], Any]
    _carregados: Dict[str, Any] = field(default_factory=dict, repr=False)
    _trava: Any = field(default_factory=threading.Lock, repr=False)

    @classmethod
    def de_modelos(cls, modelos: Mapping[str, Any]) -> "CatalogoModelos":
        """Modelos já carregados (testes, ou o painel com um modelo injetado)."""
        dados = dict(modelos)
        catalogo = cls({cid: formatos_do_modelo(m) for cid, m in dados.items()}, dados.__getitem__)
        catalogo._carregados.update(dados)
        return catalogo

    @classmethod
    def da_raiz(cls, raiz: Path, carregar: Callable[[str], Any]) -> "CatalogoModelos":
        """Os cenários presentes em ``raiz`` (ver :func:`presentes`), com os formatos lidos dos metadados."""
        return cls({cid: formatos_gravados(raiz, cid) for cid in presentes(raiz)}, carregar)

    def cenarios(self) -> List[str]:
        return list(self.formatos)

    def escolher(self, contagem: Mapping[str, int]) -> Escolha:
        return escolher(contagem, self.formatos)

    def modelo(self, cid: str) -> Any:
        if cid not in self.formatos:
            raise KeyError(f"Não há modelo do cenário {cid} neste servidor.")
        with self._trava:
            if cid in self._carregados:
                return self._carregados[cid]
        modelo = self.carregar(cid)  # fora da trava: carregar um modelo grande não bloqueia outro cenário
        with self._trava:
            return self._carregados.setdefault(cid, modelo)

    def carregado(self, cid: str) -> Optional[Any]:
        with self._trava:
            return self._carregados.get(cid)
