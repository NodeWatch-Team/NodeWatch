"""Leitura dos mundos do gerador brasileiro para o treino do cenário brasileiro (decisão 0004).

Um **mundo** é a pasta gravada por ``pesquisa/gerador_brasil/gerar_dados.py --saida <pasta>``:

* ``transacoes.csv``: as transações, com o rótulo (``rotulo``);
* ``padroes.csv``: a tentativa e a tipologia de cada transação de lavagem (nunca é atributo; serve à separação por
  tentativa e ao recall por tipologia);
* ``manifesto.json``: versão do gerador, parâmetros (inclusive a semente) e o SHA-256 de cada arquivo.

Cada par (versão do gerador, semente) é um conjunto de dados (RN-M12). O treino só usa um mundo cujos arquivos
conferem com o manifesto. As transações viram o formato interno do treino (o de ``DadosHISmall.trans``), em ordem
de tempo, e cada mundo fica separado: as contas e as tentativas de um mundo não se misturam com as de outro.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, Union

import numpy as np
import pandas as pd

from src.ml.ingestao import ErroDados
from src.ml.preparacao import MINUTOS_DIA, minuto_de

GERADOR = "pesquisa/gerador_brasil/gerar_dados.py"
FORMATO_TEMPO = "%Y/%m/%d %H:%M"
COLUNAS_TRANSACOES = ("id_transacao", "timestamp", "banco_origem", "conta_origem", "banco_destino", "conta_destino",
                      "valor_pago", "moeda_pagamento", "valor_recebido", "moeda_recebimento", "formato", "rotulo")
COLUNAS_PADROES = ("tentativa", "tipologia", "id_transacao")
_EPOCA = pd.Timestamp("1970-01-01")


@dataclasses.dataclass
class Mundo:
    """Um mundo do gerador no formato interno do treino."""

    nome: str                 # nome da pasta
    pasta: Path
    versao_gerador: str
    semente: int
    inicio: str               # primeiro dia do mundo (parâmetro ``inicio`` do gerador)
    dias: int
    sha256: str               # de transacoes.csv, como no manifesto
    trans: pd.DataFrame       # formato interno; ``id_transacao`` é a posição da linha
    casados: pd.DataFrame     # tentativa, minuto, id_transacao (posição em ``trans``), tipo_padrao

    def corte(self, dias_treino: int) -> int:
        """Minuto em que acaba o treino: ``dias_treino`` dias depois do início do mundo."""
        if not 0 < int(dias_treino) < self.dias:
            raise ErroDados(f"{self.nome}: dias_treino = {dias_treino}, mas o mundo tem {self.dias} dias. "
                            "Use um número entre 1 e o número de dias menos 1.")
        return minuto_de(self.inicio) + int(dias_treino) * MINUTOS_DIA

    def resumo(self) -> Dict[str, Any]:
        """O que identifica o mundo nos metadados e nos resultados (RN-C01: de onde vem cada número)."""
        y = self.trans["rotulo"].to_numpy()
        return {"nome": self.nome, "versao_gerador": self.versao_gerador, "semente": self.semente,
                "inicio": self.inicio, "dias": self.dias, "sha256_transacoes": self.sha256,
                "transacoes": int(len(y)), "lavagem": int(y.sum())}


def _sha256(caminho: Path) -> str:
    h = hashlib.sha256()
    with open(caminho, "rb") as fh:
        for bloco in iter(lambda: fh.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def _conferir(pasta: Path, manifesto: Dict[str, Any], chave: str) -> Path:
    info = (manifesto.get("arquivos") or {}).get(chave) or {}
    arq = pasta / str(info.get("arquivo") or f"{chave}.csv")
    if not arq.is_file():
        raise FileNotFoundError(f"{arq} não encontrado (o mundo foi gravado pelo gerador?)")
    if info.get("sha256") != _sha256(arq):
        raise ErroDados(f"{pasta.name}: o SHA-256 de {arq.name} não confere com o manifesto. O arquivo foi mudado "
                        "depois de gerado; gere o mundo de novo.")
    return arq


def ler_mundo(pasta: Union[str, Path]) -> Mundo:
    """Lê um mundo do gerador, conferindo os arquivos com o manifesto.

    Raises:
        FileNotFoundError: pasta, manifesto ou arquivo ausente.
        ErroDados: manifesto de outro programa, SHA-256 que não confere ou coluna faltando.
    """
    pasta = Path(pasta)
    arq_manifesto = pasta / "manifesto.json"
    if not arq_manifesto.is_file():
        raise FileNotFoundError(f"{arq_manifesto} não encontrado: aponte para uma pasta gravada por {GERADOR}.")
    manifesto = json.loads(arq_manifesto.read_text(encoding="utf-8"))
    if manifesto.get("gerador") != GERADOR:
        raise ErroDados(f"{pasta.name}: o manifesto não é do gerador brasileiro ({GERADOR}).")
    arq_trans, arq_padroes = _conferir(pasta, manifesto, "transacoes"), _conferir(pasta, manifesto, "padroes")
    tr = pd.read_csv(arq_trans, dtype={"id_transacao": str, "moeda_pagamento": str, "moeda_recebimento": str,
                                       "formato": str}, keep_default_na=False)
    pad = pd.read_csv(arq_padroes, dtype={"id_transacao": str, "tipologia": str}, keep_default_na=False)
    for nome, df, colunas in (("transacoes.csv", tr, COLUNAS_TRANSACOES), ("padroes.csv", pad, COLUNAS_PADROES)):
        faltam = [c for c in colunas if c not in df.columns]
        if faltam:
            raise ErroDados(f"{pasta.name}: {nome} sem as colunas {faltam}.")

    ts = pd.to_datetime(tr["timestamp"], format=FORMATO_TEMPO)
    minuto = ((ts - _EPOCA) // pd.Timedelta(minutes=1)).to_numpy(dtype=np.int64)
    ordem = np.argsort(minuto, kind="stable")
    tr, minuto = tr.iloc[ordem].reset_index(drop=True), minuto[ordem]
    origem = tr["banco_origem"].astype(str) + "-" + tr["conta_origem"].astype(str)
    destino = tr["banco_destino"].astype(str) + "-" + tr["conta_destino"].astype(str)
    codigos, _ = pd.factorize(pd.concat([origem, destino], ignore_index=True))
    n = len(tr)
    trans = pd.DataFrame({
        "id_transacao": np.arange(n, dtype=np.int64),
        "minuto": minuto,
        "banco_origem": tr["banco_origem"].to_numpy(dtype=np.int32),
        "conta_origem": codigos[:n].astype(np.int32),
        "banco_destino": tr["banco_destino"].to_numpy(dtype=np.int32),
        "conta_destino": codigos[n:].astype(np.int32),
        "valor_recebido": tr["valor_recebido"].to_numpy(dtype=np.float64),
        "moeda_recebimento": pd.Categorical(tr["moeda_recebimento"]),
        "valor_pago": tr["valor_pago"].to_numpy(dtype=np.float64),
        "moeda_pagamento": pd.Categorical(tr["moeda_pagamento"]),
        "formato": pd.Categorical(tr["formato"]),
        "rotulo": tr["rotulo"].to_numpy(dtype=np.int8),
    })
    posicao = pd.Series(np.arange(n, dtype=np.int64), index=tr["id_transacao"].to_numpy())
    ids = posicao.reindex(pad["id_transacao"].to_numpy())
    if ids.isna().any():
        raise ErroDados(f"{pasta.name}: padroes.csv cita {int(ids.isna().sum())} transações que não estão em "
                        "transacoes.csv.")
    ids = ids.to_numpy(dtype=np.int64)
    casados = pd.DataFrame({"tentativa": pad["tentativa"].to_numpy(dtype=np.int64), "minuto": minuto[ids],
                            "id_transacao": ids, "tipo_padrao": pad["tipologia"].to_numpy()})
    p = manifesto.get("parametros") or {}
    return Mundo(nome=pasta.name, pasta=pasta, versao_gerador=str(manifesto.get("versao")),
                 semente=int(p.get("semente")), inicio=str(p.get("inicio")), dias=int(p.get("dias")),
                 sha256=manifesto["arquivos"]["transacoes"]["sha256"], trans=trans, casados=casados)
