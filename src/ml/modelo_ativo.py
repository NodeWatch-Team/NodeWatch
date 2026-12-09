"""Modelos carregados no processo do servidor, um por cenário (decisão 0004).

Na raiz do projeto, o painel (``src.painel.api``) usa um único objeto por
processo e por cenário: cada artefato (o do IBM tem ~39 MB) é lido uma vez
(:func:`obter`). Outras raízes (testes, ambiente de teste) carregam sem cache
(:func:`carregar`), para que cada configuração veja o estado atual da pasta.

Instalação limpa: se ``artefatos_ml/`` (ou ``artefatos_ml/<subpasta do
cenário>``) ainda não tem o modelo e ``modelos/`` traz o manifesto distribuído
dele, o modelo é instalado (com conferência de SHA-256, em
:mod:`src.ml.provisionamento`) antes de ser carregado.
"""

from __future__ import annotations

import threading
from pathlib import Path
from typing import Any, Dict, Tuple

from src.ml import cenarios as cn

_trava = threading.Lock()
_carregados: Dict[Tuple[Path, str], Any] = {}


def carregar(raiz: Path, cenario: str = cn.PADRAO) -> Any:
    """``ModeloUnificado`` do cenário em ``raiz/artefatos_ml``, instalando-o de ``modelos/`` se faltar. Sem cache."""
    from src.ml import provisionamento
    from src.ml.modelos import ModeloUnificado

    raiz = Path(raiz)
    pasta = cn.pasta_ativa(raiz, cenario)
    distribuido = cn.pasta_distribuida(raiz, cenario) / cn.NOME_MANIFESTO
    if not (pasta / cn.NOME_MODELO).is_file() and distribuido.is_file():
        provisionamento.garantir_modelo(raiz, cenario=cenario)
    return ModeloUnificado.carregar(pasta)


def obter(raiz: Path, cenario: str = cn.PADRAO) -> Any:
    """Como :func:`carregar`, mas uma única vez por processo para cada raiz e cenário."""
    chave = (Path(raiz).resolve(), cenario)
    with _trava:
        if chave not in _carregados:
            _carregados[chave] = carregar(chave[0], cenario)
        return _carregados[chave]
