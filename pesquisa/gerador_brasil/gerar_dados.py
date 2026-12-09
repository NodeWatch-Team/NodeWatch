"""Gerador de transações sintéticas com contexto brasileiro (PIX, TED, boleto, cartão e espécie).

Tudo é inventado: bancos, contas, pessoas, empresas, valores e datas. O gerador
serve para testar o caminho inteiro do NodeWatch com dados parecidos com os de
um banco brasileiro e para pesquisar o modelo em outro mundo simulado. Ele
**não** serve para afirmar desempenho em dados reais (RN-C01).

O que ele simula:

* clientes pessoa física (PF) e jurídica (PJ), cada um com banco, conta, renda
  ou faturamento declarado, atividade e data de abertura da conta;
* comportamento normal: salário, contas pagas por boleto, PIX entre pessoas,
  compras no cartão, PIX ao comércio, saques e depósitos em espécie, pagamento
  de fornecedores, impostos e pró-labore;
* casos legítimos que parecem suspeitos (venda de um bem, vaquinha, comércio que
  recebe em espécie), para que o modelo não aprenda que todo valor alto é lavagem;
* seis tipologias de lavagem, inspiradas nas situações da Carta Circular BCB
  nº 4.001/2020: fracionamento em espécie, conta de passagem, renda
  incompatível, empresa de fachada, camadas entre bancos e valores redondos.
  Cada tentativa dura de algumas horas a três semanas (versão 0.2.0);
* transferências isoladas: lavagem sem tipologia estruturada, uma transferência
  por tentativa, com o formato e o valor de uma transferência normal da própria
  conta de origem (versão 0.2.0; valor e formato copiados desde a 0.3.0);
* a visão de uma instituição: o arquivo opcional com só as transações em que um
  banco é origem ou destino, como esse banco veria.

Saídas, na pasta ``--saida``:

* ``transacoes.csv``: formato em português que o painel aceita, com ``rotulo``;
* ``contas.csv``: cadastro inventado de cada conta;
* ``padroes.csv``: cada transação de lavagem com a tentativa, a tipologia, se o
  banco descobriria o caso e quando;
* ``manifesto.json``: parâmetros, contagens e SHA-256 dos arquivos;
* com ``--banco-visao``: ``transacoes_banco_<código>.csv``;
* com ``--formatos-ibm``: ``transacoes_formatos_ibm.csv``, com os formatos
  trocados pelos equivalentes mais próximos do IBM AML, só para passar pelo
  modelo distribuído (aproximação: PIX não é ACH).

Uso::

    python pesquisa/gerador_brasil/gerar_dados.py --saida artefatos_ml/gerador_brasil/mundo_42 --semente 42
"""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

VERSAO = "0.3.0"
MOEDA = "Brazil Real"  # nome usado pelo IBM AML: o modelo distribuído conhece o câmbio dela
FORMATOS = ("PIX", "TED", "Boleto", "Cartão", "Espécie")
FORMATOS_IBM = {"PIX": "ACH", "TED": "Wire", "Boleto": "Cheque", "Cartão": "Credit Card", "Espécie": "Cash"}
TIPOLOGIAS = ("fracionamento_especie", "conta_de_passagem", "renda_incompativel", "empresa_de_fachada",
              "camadas_entre_bancos", "valores_redondos")
ISOLADA = "transferencia_isolada"  # lavagem sem tipologia estruturada (versão 0.2.0)
# Duração de uma tentativa, em dias corridos (mínimo, máximo). A conta de passagem e as camadas entre bancos já
# duram horas ou poucos dias. Na versão 0.1.0, estas quatro se espalhavam pelo período inteiro.
DURACAO_DIAS = {"fracionamento_especie": (7, 21), "renda_incompativel": (5, 15), "empresa_de_fachada": (7, 21),
                "valores_redondos": (3, 14)}
ATIVIDADES_PJ = ("comercio_varejo", "alimentacao", "servicos", "industria", "construcao", "transporte")
CAMPOS = ("id_transacao", "timestamp", "banco_origem", "conta_origem", "banco_destino", "conta_destino",
          "valor_pago", "moeda_pagamento", "valor_recebido", "moeda_recebimento", "formato", "rotulo")
AVISO = ("Dados inventados pelo gerador do NodeWatch: nenhum banco, conta, pessoa ou valor é real. "
         "Não servem para medir desempenho em dados reais.")


@dataclass
class Parametros:
    clientes: int = 4_000
    fracao_pj: float = 0.15
    bancos: int = 8
    inicio: str = "2025-06-02"  # uma segunda-feira
    dias: int = 28
    tentativas: int = 40
    valor_referencia_especie: float = 10_000.0  # parâmetro do fracionamento, não um valor da norma
    fracao_nao_descoberta: float = 0.25
    fracao_isolada: float = 0.3  # fração das transações de lavagem que são transferências isoladas
    semente: int = 42


# ---------------------------------------------------------------------------
# Horários (minuto do dia), por tipo de operação
# ---------------------------------------------------------------------------
def _pesos_horario(faixas: Sequence[tuple]) -> np.ndarray:
    p = np.zeros(1440)
    for ini, fim, peso in faixas:
        p[int(ini * 60):int(fim * 60)] += peso
    return p / p.sum()


HORARIOS = {
    "pix": _pesos_horario([(0, 24, 0.2), (7, 23, 1.0), (11, 14, 0.6), (18, 21, 0.6)]),
    "ted": _pesos_horario([(6.5, 17, 1.0), (9, 12, 0.5)]),  # TED só em dia útil (ver _dias)
    "boleto": _pesos_horario([(8, 20, 1.0), (0, 24, 0.05)]),
    "cartao": _pesos_horario([(8, 22, 1.0), (12, 14, 0.5), (18, 21, 0.5)]),
    "agencia": _pesos_horario([(10, 16, 1.0)]),  # depósito e saque em espécie, só em dia útil
}
FORMATO_HORARIO = {"PIX": "pix", "TED": "ted", "Boleto": "boleto", "Cartão": "cartao", "Espécie": "agencia"}
SO_DIA_UTIL = {"TED", "Espécie"}


# ---------------------------------------------------------------------------
# Cadastro
# ---------------------------------------------------------------------------
class Mundo:
    """Cadastro de contas e o livro de transações em construção."""

    def __init__(self, p: Parametros):
        self.p = p
        self.rng = np.random.default_rng(p.semente)
        self.inicio = pd.Timestamp(p.inicio)
        semana = (self.inicio.day_of_week + np.arange(p.dias)) % 7
        self.dias_uteis = np.flatnonzero(semana < 5)
        self.codigos_bancos = np.arange(9001, 9001 + p.bancos)  # códigos inventados, fora da faixa usual
        fatia = np.linspace(2.0, 0.6, p.bancos)
        self.fatia_bancos = fatia / fatia.sum()
        self._livro: Dict[str, List[np.ndarray]] = {k: [] for k in ("minuto", "o", "d", "valor", "formato",
                                                                       "tentativa")}
        self._montar_cadastro()

    # -- contas ------------------------------------------------------------
    def _montar_cadastro(self) -> None:
        p, rng = self.p, self.rng
        n_pj = max(20, int(round(p.clientes * p.fracao_pj)))
        n_pf = p.clientes - n_pj
        tipo = np.array(["PF"] * n_pf + ["PJ"] * n_pj)
        banco = rng.choice(self.codigos_bancos, size=p.clientes, p=self.fatia_bancos)
        renda = np.where(tipo == "PF", np.maximum(1_500.0, rng.lognormal(np.log(3_200), 0.75, p.clientes)),
                         np.maximum(15_000.0, rng.lognormal(np.log(90_000), 1.0, p.clientes)))
        atividade = np.where(tipo == "PF", "", rng.choice(ATIVIDADES_PJ, size=p.clientes,
                                                          p=[0.28, 0.18, 0.24, 0.1, 0.1, 0.1]))
        abertura_dias = rng.integers(30, 365 * 12, p.clientes)
        regiao = rng.integers(0, 20, p.clientes)
        papel = np.array(["cliente"] * p.clientes, dtype=object)
        # Contas técnicas: o caixa de cada banco (espécie), concessionárias e o governo (impostos).
        extras_tipo, extras_banco, extras_papel, extras_ativ = [], [], [], []
        for b in self.codigos_bancos:
            extras_tipo.append("PJ"); extras_banco.append(b); extras_papel.append("caixa"); extras_ativ.append("banco")
        for i in range(6):
            extras_tipo.append("PJ"); extras_banco.append(rng.choice(self.codigos_bancos))
            extras_papel.append("concessionaria"); extras_ativ.append(["energia", "agua", "telefonia"][i % 3])
        extras_tipo.append("PJ"); extras_banco.append(self.codigos_bancos[0])
        extras_papel.append("governo"); extras_ativ.append("tributos")
        n_extra = len(extras_tipo)
        self.tipo = np.concatenate([tipo, extras_tipo])
        self.banco = np.concatenate([banco, extras_banco]).astype(int)
        self.renda = np.concatenate([renda, np.full(n_extra, np.nan)])
        self.atividade = np.concatenate([atividade, extras_ativ]).astype(object)
        self.papel = np.concatenate([papel, np.array(extras_papel, dtype=object)])
        self.abertura = np.concatenate([abertura_dias, np.full(n_extra, 365 * 30)])
        self.regiao = np.concatenate([regiao, np.full(n_extra, -1)])
        self.n = len(self.tipo)
        self.conta = np.empty(self.n, dtype=object)
        for b in np.unique(self.banco):
            m = np.flatnonzero(self.banco == b)
            self.conta[m] = [f"{x:08d}" for x in rng.choice(np.arange(10_000_000, 99_999_999), len(m), replace=False)]
        self.conta[self.papel == "caixa"] = "00000000"
        self.pf = np.flatnonzero((self.tipo == "PF") & (self.papel == "cliente"))
        self.pj = np.flatnonzero((self.tipo == "PJ") & (self.papel == "cliente"))
        self.caixa = {int(self.banco[i]): int(i) for i in np.flatnonzero(self.papel == "caixa")}
        self.concessionarias = np.flatnonzero(self.papel == "concessionaria")
        self.governo = int(np.flatnonzero(self.papel == "governo")[0])
        self.comercio = self.pj[np.isin(self.atividade[self.pj], ("comercio_varejo", "alimentacao", "servicos"))]
        self.fornecedores = self.pj[np.isin(self.atividade[self.pj], ("industria", "comercio_varejo", "construcao",
                                                                     "transporte"))]
        porte = self.renda[self.pj] / np.nanmean(self.renda[self.pj])
        self.empregador = np.full(self.n, -1)
        empregados = self.pf[rng.random(len(self.pf)) < 0.8]
        self.empregador[empregados] = rng.choice(self.pj, size=len(empregados), p=porte / porte.sum())
        self.socio = np.full(self.n, -1)
        self.socio[self.pj] = rng.choice(self.pf, size=len(self.pj))

    # -- livro -------------------------------------------------------------
    def registrar(self, minuto, o, d, valor, formato, tentativa=-1) -> None:
        minuto = np.atleast_1d(np.asarray(minuto, dtype=np.int64))
        k = len(minuto)
        for nome, v in (("minuto", minuto), ("o", o), ("d", d), ("valor", valor), ("formato", formato),
                        ("tentativa", tentativa)):
            arr = np.atleast_1d(np.asarray(v))
            self._livro[nome].append(np.broadcast_to(arr, (k,)).copy() if len(arr) in (1, k) else arr)

    def minutos(self, formato: str, k: int, dias: Optional[np.ndarray] = None) -> np.ndarray:
        """``k`` instantes (minutos desde o início) para operações de um formato."""
        if dias is None:
            base = self.dias_uteis if formato in SO_DIA_UTIL else np.arange(self.p.dias)
            dias = self.rng.choice(base, size=k)
        return np.asarray(dias, dtype=np.int64) * 1440 + self.rng.choice(1440, size=k,
                                                                          p=HORARIOS[FORMATO_HORARIO[formato]])

    def janela(self, tipologia: str) -> Tuple[int, int]:
        """Dias ``[início, fim)`` de uma tentativa: começa em qualquer dia e dura o que a tipologia permite.

        A tentativa que começa perto do fim do período é cortada nele, como num arquivo que termina antes dela.
        """
        menor, maior = DURACAO_DIAS[tipologia]
        duracao = int(self.rng.integers(menor, maior + 1))
        inicio = int(self.rng.integers(0, max(1, self.p.dias - menor)))
        return inicio, min(self.p.dias, inicio + duracao)

    def minutos_na_janela(self, formato: str, k: int, inicio: int, fim: int) -> np.ndarray:
        """``k`` instantes de um formato entre os dias ``inicio`` e ``fim`` (sem incluir ``fim``)."""
        base = self.dias_uteis if formato in SO_DIA_UTIL else np.arange(self.p.dias)
        dentro = base[(base >= inicio) & (base < fim)]
        if not len(dentro):
            dentro = np.array([self.proximo_dia_util(inicio)])
        return self.minutos(formato, k, self.rng.choice(dentro, size=k))

    def proximo_dia_util(self, dia: int) -> int:
        futuros = self.dias_uteis[self.dias_uteis >= dia]
        return int(futuros[0]) if len(futuros) else int(self.dias_uteis[-1])

    def minuto_util(self, formato: str, apos: int, ate_horas: float) -> int:
        """Um instante depois de ``apos`` (no máximo ``ate_horas``), respeitando o horário do formato."""
        for _ in range(50):
            m = apos + int(self.rng.integers(1, max(2, int(ate_horas * 60))))
            dia, hora = divmod(m, 1440)
            if dia >= self.p.dias:
                break
            if formato in SO_DIA_UTIL and dia not in self.dias_uteis:
                continue
            if HORARIOS[FORMATO_HORARIO[formato]][hora] > 0:
                return m
        dia = self.proximo_dia_util(min(self.p.dias - 1, apos // 1440 + 1))
        return int(self.minutos(formato, 1, np.array([dia]))[0])

    def outra_conta(self, grupo: np.ndarray, evitar: int, mesmo_banco: Optional[bool] = None) -> int:
        cand = grupo[grupo != evitar]
        if mesmo_banco is not None:
            filtro = (self.banco[cand] == self.banco[evitar]) == mesmo_banco
            if filtro.any():
                cand = cand[filtro]
        return int(self.rng.choice(cand))


def _valor(x) -> np.ndarray:
    return np.round(np.maximum(np.asarray(x, dtype=float), 1.0), 2)


# ---------------------------------------------------------------------------
# Comportamento normal
# ---------------------------------------------------------------------------
def gerar_normal(w: Mundo) -> None:
    p, rng = w.p, w.rng
    escala = p.dias / 30
    # Salário: no 5º dia útil de cada mês do período, por TED ou PIX do empregador.
    empregados = np.flatnonzero(w.empregador >= 0)
    datas = w.inicio + pd.to_timedelta(np.arange(p.dias), unit="D")
    for mes in pd.unique(datas.to_period("M")):
        uteis_mes = [d for d in w.dias_uteis if datas[d].to_period("M") == mes]
        if len(uteis_mes) >= 5 and datas[uteis_mes[0]].day <= 3 + 4:
            dia = uteis_mes[4]
            fmt = np.where(rng.random(len(empregados)) < 0.4, "TED", "PIX")
            minuto = np.where(fmt == "TED", w.minutos("TED", len(empregados), np.full(len(empregados), dia)),
                              w.minutos("PIX", len(empregados), np.full(len(empregados), dia)))
            w.registrar(minuto, w.empregador[empregados], empregados,
                        _valor(w.renda[empregados] * rng.uniform(0.85, 1.0, len(empregados))), fmt)
    # Contas de consumo por boleto.
    k = rng.poisson(4 * escala, len(w.pf))
    pagador = np.repeat(w.pf, k)
    w.registrar(w.minutos("Boleto", len(pagador), rng.choice(w.dias_uteis, len(pagador))), pagador,
                rng.choice(w.concessionarias, len(pagador)),
                _valor(w.renda[pagador] * rng.uniform(0.02, 0.08, len(pagador))), "Boleto")
    # PIX entre pessoas da mesma região.
    k = rng.poisson(8 * escala, len(w.pf))
    o = np.repeat(w.pf, k)
    d = _mesma_regiao(w, o, w.pf)
    w.registrar(w.minutos("PIX", len(o)), o, d, _valor(np.minimum(rng.lognormal(np.log(60), 1.0, len(o)),
                                                                   w.renda[o] * 0.5)), "PIX")
    # Compras no cartão e PIX ao comércio.
    for fmt, taxa, mediana in (("Cartão", 14, 70), ("PIX", 8, 40)):
        k = rng.poisson(taxa * escala, len(w.pf))
        o = np.repeat(w.pf, k)
        d = _mesma_regiao(w, o, w.comercio)
        w.registrar(w.minutos(fmt, len(o)), o, d, _valor(rng.lognormal(np.log(mediana), 0.9, len(o))), fmt)
    # Saques em espécie, no caixa do próprio banco.
    k = rng.poisson(0.6 * escala, len(w.pf))
    o = np.repeat(w.pf, k)
    caixa = np.array([w.caixa[int(b)] for b in w.banco[o]], dtype=np.int64)
    w.registrar(w.minutos("Espécie", len(o)), o, caixa, _valor(rng.integers(5, 60, len(o)) * 10), "Espécie")
    # Autônomos (sem empregador) recebem de clientes variados.
    autonomos = w.pf[w.empregador[w.pf] < 0]
    k = rng.poisson(10 * escala, len(autonomos))
    d = np.repeat(autonomos, k)
    o = rng.choice(np.concatenate([w.pf, w.pj]), len(d))
    w.registrar(w.minutos("PIX", len(d)), o, d, _valor(rng.lognormal(np.log(w.renda[d] / 10), 0.6)), "PIX")
    # Empresas: fornecedores, impostos e pró-labore.
    k = rng.poisson(np.minimum(w.renda[w.pj] / 15_000, 40) * escala)
    o = np.repeat(w.pj, k)
    d = np.array([w.outra_conta(w.fornecedores, int(x)) for x in o], dtype=np.int64)
    fmt = np.where(rng.random(len(o)) < 0.6, "Boleto", "TED")
    minuto = np.where(fmt == "TED", w.minutos("TED", len(o)), w.minutos("Boleto", len(o), rng.choice(w.dias_uteis,
                                                                                                    len(o))))
    w.registrar(minuto, o, d, _valor(w.renda[o] * rng.lognormal(np.log(0.04), 0.5, len(o))), fmt)
    dia_imposto = w.proximo_dia_util(min(p.dias - 1, 19))
    w.registrar(w.minutos("Boleto", len(w.pj), np.full(len(w.pj), dia_imposto)), w.pj, w.governo,
                _valor(w.renda[w.pj] * rng.uniform(0.06, 0.12, len(w.pj))), "Boleto")
    w.registrar(w.minutos("PIX", len(w.pj), rng.choice(w.dias_uteis, len(w.pj))), w.pj, w.socio[w.pj],
                _valor(w.renda[w.pj] * rng.uniform(0.04, 0.12, len(w.pj))), "PIX")


def _mesma_regiao(w: Mundo, origem: np.ndarray, grupo: np.ndarray) -> np.ndarray:
    """Para cada origem, um destino do grupo; 85% das vezes da mesma região."""
    rng = w.rng
    por_regiao = {r: grupo[w.regiao[grupo] == r] for r in np.unique(w.regiao[grupo])}
    saida = rng.choice(grupo, len(origem))
    local = rng.random(len(origem)) < 0.85
    for r, membros in por_regiao.items():
        m = local & (w.regiao[origem] == r)
        if m.any() and len(membros):
            saida[m] = rng.choice(membros, int(m.sum()))
    iguais = saida == origem
    saida[iguais] = rng.choice(grupo, int(iguais.sum()))
    return saida


def gerar_legitimos_suspeitos(w: Mundo) -> None:
    """Casos legítimos que lembram lavagem (ficam com rótulo 0)."""
    rng = w.rng
    # Venda de um bem: um valor alto entra e, dias depois, sai para uma empresa.
    for o in rng.choice(w.pf, max(1, len(w.pf) // 100), replace=False):
        comprador = w.outra_conta(w.pf, int(o))
        valor = float(_valor(w.renda[o] * rng.uniform(15, 50)))
        m = int(w.minutos("TED", 1)[0])
        w.registrar(m, comprador, o, valor, "TED")
        w.registrar(w.minuto_util("TED", m, 72), o, w.outra_conta(w.comercio, int(o)),
                    _valor(valor * rng.uniform(0.7, 1.0)), "TED")
    # Vaquinha: muitos PIX pequenos de pessoas diferentes, sem saída rápida.
    for d in rng.choice(w.pf, max(1, len(w.pf) // 100), replace=False):
        k = int(rng.integers(15, 60))
        dia = int(rng.integers(0, w.p.dias - 2))
        w.registrar(w.minutos("PIX", k, dia + rng.integers(0, 3, k)), rng.choice(w.pf, k), d,
                    _valor(rng.choice([10, 20, 25, 30, 50, 100], k)), "PIX")
    # Comércio que recebe em espécie e deposita várias vezes por semana.
    feirantes = w.comercio[rng.random(len(w.comercio)) < 0.3]
    k = rng.poisson(8 * w.p.dias / 30, len(feirantes))
    d = np.repeat(feirantes, k)
    caixa = np.array([w.caixa[int(b)] for b in w.banco[d]], dtype=np.int64)
    w.registrar(w.minutos("Espécie", len(d)), caixa, d,
                _valor(np.minimum(rng.lognormal(np.log(w.renda[d] * 0.03), 0.6), w.p.valor_referencia_especie * 3)),
                "Espécie")


# ---------------------------------------------------------------------------
# Tipologias de lavagem (rótulo 1)
# ---------------------------------------------------------------------------
def _fracionamento_especie(w: Mundo, t: int) -> None:
    rng, ref = w.rng, w.p.valor_referencia_especie
    titular = int(rng.choice(np.concatenate([w.pf, w.pj])))
    inicio, fim = w.janela("fracionamento_especie")
    k = int(rng.integers(6, 16))
    valores = _valor(np.round(rng.uniform(0.80, 0.98, k) * ref, -1))
    minutos = w.minutos_na_janela("Espécie", k, inicio, fim)
    w.registrar(minutos, w.caixa[int(w.banco[titular])], titular, valores, "Espécie", t)
    destino = w.outra_conta(np.concatenate([w.pf, w.pj]), titular, mesmo_banco=False)
    partes = int(rng.integers(1, 4))
    ultimo = int(minutos.max())
    for v in np.array_split(np.full(partes, valores.sum() * rng.uniform(0.9, 0.98) / partes), partes):
        ultimo = w.minuto_util("TED", ultimo, 48)
        w.registrar(ultimo, titular, destino, _valor(v), "TED", t)


def _conta_de_passagem(w: Mundo, t: int) -> None:
    rng = w.rng
    recentes = w.pf[w.abertura[w.pf] < 180]
    mula = int(rng.choice(recentes if len(recentes) else w.pf))
    k = int(rng.integers(10, 41))
    inicio = int(rng.integers(0, (w.p.dias - 3) * 1440))
    entradas = np.sort(inicio + rng.integers(0, int(rng.integers(60, 48 * 60)), k))
    origens = rng.choice(w.pf[w.pf != mula], k, replace=False)
    valores = _valor(rng.lognormal(np.log(800), 0.7, k))
    w.registrar(entradas, origens, mula, valores, "PIX", t)
    total = valores.sum() * rng.uniform(0.95, 0.99)
    beneficiarios = [w.outra_conta(w.pf, mula, mesmo_banco=False) for _ in range(int(rng.integers(1, 4)))]
    saidas = int(rng.integers(2, 6))
    ultimo = int(entradas.max())
    for i, v in enumerate(np.full(saidas, total / saidas)):
        ultimo = ultimo + int(rng.integers(2, 180))
        if i == saidas - 1 and rng.random() < 0.4 and (ultimo // 1440) in w.dias_uteis:
            w.registrar(w.minuto_util("Espécie", ultimo, 24), mula, w.caixa[int(w.banco[mula])],
                        _valor(np.floor(v / 50) * 50), "Espécie", t)
        else:
            w.registrar(ultimo, mula, beneficiarios[i % len(beneficiarios)], _valor(v), "PIX", t)


def _renda_incompativel(w: Mundo, t: int) -> None:
    rng = w.rng
    pessoa = int(rng.choice(w.pf[w.renda[w.pf] < np.nanpercentile(w.renda[w.pf], 40)]))
    pagadora = w.outra_conta(w.pj, w.empregador[pessoa] if w.empregador[pessoa] >= 0 else -1)
    total = w.renda[pessoa] * rng.uniform(10, 40)
    inicio, fim = w.janela("renda_incompativel")
    k = int(rng.integers(3, 9))
    entradas = np.sort(w.minutos_na_janela("TED", k, inicio, inicio + max(1, (fim - inicio) // 2)))
    w.registrar(entradas, pagadora, pessoa, _valor(rng.dirichlet(np.ones(k)) * total), "TED", t)
    j = int(rng.integers(5, 16))
    saidas = np.sort(rng.integers(int(entradas.min()) + 60, max(int(entradas.min()) + 61, fim * 1440), j))
    destinos = rng.choice(np.concatenate([w.pf, w.pj]), j)
    w.registrar(saidas, pessoa, destinos, _valor(rng.dirichlet(np.ones(j)) * total * 0.95),
                "PIX", t)


def _empresa_de_fachada(w: Mundo, t: int) -> None:
    rng = w.rng
    servicos = w.pj[(w.atividade[w.pj] == "servicos") & (w.renda[w.pj] < np.nanmedian(w.renda[w.pj]))]
    empresa = int(rng.choice(servicos if len(servicos) else w.pj))
    inicio, fim = w.janela("empresa_de_fachada")
    k = int(rng.integers(30, 121))
    valores = _valor(rng.choice([100, 150, 200, 250, 300, 500, 800, 1000, 1500, 2000], k))
    fmt = np.where(rng.random(k) < 0.5, "Cartão", "PIX")
    minutos = np.where(fmt == "Cartão", w.minutos_na_janela("Cartão", k, inicio, fim),
                       w.minutos_na_janela("PIX", k, inicio, fim))
    w.registrar(minutos, rng.choice(w.pf, k), empresa, valores, fmt, t)
    total = valores.sum() * rng.uniform(0.85, 0.95)
    destinos = [int(w.socio[empresa])] + [w.outra_conta(w.pf, empresa) for _ in range(int(rng.integers(0, 3)))]
    for v, d in zip(rng.dirichlet(np.ones(len(destinos))) * total, destinos):
        w.registrar(w.minuto_util("TED", int(np.max(minutos)) - int(rng.integers(0, 3 * 1440)), 72), empresa, d,
                    _valor(v), "TED", t)


def _camadas_entre_bancos(w: Mundo, t: int) -> None:
    rng = w.rng
    passos = int(rng.integers(3, 7))
    cadeia = [int(rng.choice(np.concatenate([w.pf, w.pj])))]
    for _ in range(passos):
        cadeia.append(w.outra_conta(np.concatenate([w.pf, w.pj]), cadeia[-1], mesmo_banco=False))
    valor = float(rng.uniform(50_000, 400_000))
    minuto = int(w.minutos("TED", 1)[0])
    for o, d in zip(cadeia[:-1], cadeia[1:]):
        fmt = "TED" if rng.random() < 0.6 else "PIX"
        w.registrar(minuto, o, d, _valor(valor), fmt, t)
        valor *= rng.uniform(0.97, 0.995)
        minuto = w.minuto_util(fmt, minuto, 6)


def _valores_redondos(w: Mundo, t: int) -> None:
    rng = w.rng
    titular = int(rng.choice(np.concatenate([w.pf, w.pj])))
    parceiros = [w.outra_conta(np.concatenate([w.pf, w.pj]), titular) for _ in range(int(rng.integers(3, 9)))]
    inicio, fim = w.janela("valores_redondos")
    k = int(rng.integers(6, 21))
    entra = rng.random(k) < 0.5
    contraparte = rng.choice(parceiros, k)
    o = np.where(entra, contraparte, titular)
    d = np.where(entra, titular, contraparte)
    fmt = np.where(rng.random(k) < 0.6, "PIX", "TED")
    minutos = np.where(fmt == "TED", w.minutos_na_janela("TED", k, inicio, fim),
                       w.minutos_na_janela("PIX", k, inicio, fim))
    w.registrar(minutos, o, d, _valor(rng.choice([1_000, 2_000, 3_000, 5_000, 10_000], k)), fmt, t)


def _transferencias_isoladas(w: Mundo, primeira: int, n: int) -> None:
    """``n`` transferências de lavagem sem tipologia estruturada, cada uma uma tentativa.

    Cada uma copia o formato e o valor (de 80% a 125% dele) de um PIX ou de uma TED normal da própria conta de
    origem, num dia qualquer e para um cliente qualquer. Metade sai de uma conta que já participou de uma tentativa
    estruturada; a outra metade, de qualquer cliente que faz PIX ou TED. Representa a lavagem que não segue uma
    tipologia conhecida: no HI-Small, 37% dos positivos da validação não estão no arquivo de padrões, e um modelo
    acha poucos deles.

    Na 0.2.0, o valor tinha mediana fixa de R$ 1.500 e o formato era TED em 30% dos casos. Para uma pessoa física,
    isso destoava do movimento normal, e um modelo achava a maioria delas (BR0, 09/12/2026).
    """
    if n <= 0:
        return
    rng = w.rng
    livro = {k: np.concatenate(w._livro[k]) for k in ("o", "d", "formato", "valor", "tentativa")}
    o = livro["o"].astype(np.int64)
    lavagem = livro["tentativa"] >= 0
    envolvidas = np.concatenate([o[lavagem], livro["d"][lavagem].astype(np.int64)])
    # Transferências normais que servem de molde: PIX ou TED de um cliente para outra conta, fora de qualquer
    # tentativa (a transferência para a própria conta sai do arquivo no fim).
    molde = np.flatnonzero(~lavagem & np.isin(livro["formato"], ("PIX", "TED")) & (w.papel[o] == "cliente")
                           & (o != livro["d"].astype(np.int64)))
    molde = molde[np.argsort(o[molde], kind="stable")]
    contas, inicio, quantos = np.unique(o[molde], return_index=True, return_counts=True)
    envolvidas = np.intersect1d(envolvidas, contas)
    origem = rng.choice(contas, n)
    da_tentativa = rng.random(n) < 0.5
    if len(envolvidas) and da_tentativa.any():
        origem[da_tentativa] = rng.choice(envolvidas, int(da_tentativa.sum()))
    k = np.searchsorted(contas, origem)
    escolhido = molde[inicio[k] + (rng.random(n) * quantos[k]).astype(np.int64)]
    formato = livro["formato"][escolhido].astype(str)
    valores = _valor(livro["valor"][escolhido].astype(float) * rng.uniform(0.8, 1.25, n))
    clientes = np.concatenate([w.pf, w.pj])
    destino = rng.choice(clientes, n)
    repetido = destino == origem
    destino[repetido] = rng.choice(clientes, int(repetido.sum()))
    minuto = np.where(formato == "TED", w.minutos("TED", n), w.minutos("PIX", n))
    w.registrar(minuto, origem, destino, valores, formato, primeira + np.arange(n))


GERADORES: Dict[str, Callable[[Mundo, int], None]] = {
    "fracionamento_especie": _fracionamento_especie,
    "conta_de_passagem": _conta_de_passagem,
    "renda_incompativel": _renda_incompativel,
    "empresa_de_fachada": _empresa_de_fachada,
    "camadas_entre_bancos": _camadas_entre_bancos,
    "valores_redondos": _valores_redondos,
}


# ---------------------------------------------------------------------------
# Montagem
# ---------------------------------------------------------------------------
def gerar(p: Parametros) -> Dict[str, pd.DataFrame]:
    """Gera um mundo. A mesma semente dá exatamente os mesmos dados."""
    if p.dias < 7 or p.clientes < 200:
        raise ValueError("Use pelo menos 7 dias e 200 clientes.")
    if not 0 <= p.fracao_isolada < 1:
        raise ValueError("fracao_isolada fica entre 0 e 1 (sem incluir o 1).")
    w = Mundo(p)
    gerar_normal(w)
    gerar_legitimos_suspeitos(w)
    tipologia_de = [TIPOLOGIAS[i % len(TIPOLOGIAS)] for i in range(p.tentativas)]
    for t, nome in enumerate(tipologia_de):
        GERADORES[nome](w, t)
    estruturadas = int((np.concatenate(w._livro["tentativa"]) >= 0).sum())
    isoladas = int(round(estruturadas * p.fracao_isolada / (1 - p.fracao_isolada)))
    _transferencias_isoladas(w, p.tentativas, isoladas)
    tipologia_de += [ISOLADA] * isoladas
    total_tentativas = len(tipologia_de)

    livro = {k: np.concatenate(v) for k, v in w._livro.items()}
    livro["minuto"] = np.clip(livro["minuto"], 0, p.dias * 1440 - 1)
    ordem = np.lexsort((np.arange(len(livro["minuto"])), livro["minuto"]))
    livro = {k: v[ordem] for k, v in livro.items()}
    o, d = livro["o"].astype(np.int64), livro["d"].astype(np.int64)
    valido = o != d
    livro = {k: v[valido] for k, v in livro.items()}
    o, d = o[valido], d[valido]
    n = len(o)
    instante = w.inicio + pd.to_timedelta(livro["minuto"], unit="min")
    trans = pd.DataFrame({
        "id_transacao": [f"BR{i:09d}" for i in range(1, n + 1)],
        "timestamp": instante.strftime("%Y/%m/%d %H:%M"),
        "banco_origem": w.banco[o], "conta_origem": w.conta[o],
        "banco_destino": w.banco[d], "conta_destino": w.conta[d],
        "valor_pago": livro["valor"].astype(float), "moeda_pagamento": MOEDA,
        "valor_recebido": livro["valor"].astype(float), "moeda_recebimento": MOEDA,
        "formato": livro["formato"].astype(str),
        "rotulo": (livro["tentativa"] >= 0).astype(int),
    })
    tent = livro["tentativa"].astype(int)
    lav = np.flatnonzero(tent >= 0)
    descoberta = w.rng.random(total_tentativas) >= p.fracao_nao_descoberta
    fim_tentativa = pd.Series(livro["minuto"][lav]).groupby(tent[lav]).max()
    atraso = w.rng.integers(20, 121, total_tentativas)
    conhecimento = {t: (w.inicio + pd.Timedelta(minutes=int(fim_tentativa[t])) + pd.Timedelta(days=int(atraso[t])))
                    .strftime("%Y-%m-%d") for t in fim_tentativa.index}
    padroes = pd.DataFrame({
        "tentativa": tent[lav], "tipologia": [tipologia_de[t] for t in tent[lav]],
        "id_transacao": trans["id_transacao"].to_numpy()[lav],
        "descoberta": descoberta[tent[lav]],
        "data_conhecimento": [conhecimento[t] if descoberta[t] else "" for t in tent[lav]],
    })
    contas = pd.DataFrame({
        "banco": w.banco, "conta": w.conta, "tipo": w.tipo, "papel": w.papel, "atividade": w.atividade,
        "renda_ou_faturamento_mensal": np.round(w.renda, 2),
        "abertura": (w.inicio - pd.to_timedelta(w.abertura, unit="D")).strftime("%Y-%m-%d"),
    })
    return {"transacoes": trans, "contas": contas, "padroes": padroes}


def visao_do_banco(trans: pd.DataFrame, codigo: int) -> pd.DataFrame:
    """Só as transações em que o banco é origem ou destino: o que ele veria."""
    return trans[(trans["banco_origem"] == codigo) | (trans["banco_destino"] == codigo)].reset_index(drop=True)


def _sha256(caminho: Path) -> str:
    return hashlib.sha256(caminho.read_bytes()).hexdigest()


def salvar(saida: Path, p: Parametros, dados: Dict[str, pd.DataFrame], banco_visao: Optional[int] = None,
           formatos_ibm: bool = False) -> Dict[str, object]:
    saida.mkdir(parents=True, exist_ok=True)
    arquivos = {nome: saida / f"{nome}.csv" for nome in dados}
    for nome, df in dados.items():
        df.to_csv(arquivos[nome], index=False, lineterminator="\n")
    trans = dados["transacoes"]
    if banco_visao is not None:
        arquivos[f"transacoes_banco_{banco_visao}"] = saida / f"transacoes_banco_{banco_visao}.csv"
        visao_do_banco(trans, banco_visao).to_csv(arquivos[f"transacoes_banco_{banco_visao}"], index=False,
                                                  lineterminator="\n")
    if formatos_ibm:
        arquivos["transacoes_formatos_ibm"] = saida / "transacoes_formatos_ibm.csv"
        trans.assign(formato=trans["formato"].map(FORMATOS_IBM)).to_csv(arquivos["transacoes_formatos_ibm"],
                                                                        index=False, lineterminator="\n")
    pad = dados["padroes"]
    instante = pd.Series(pd.to_datetime(trans["timestamp"], format="%Y/%m/%d %H:%M").to_numpy(),
                         index=trans["id_transacao"].to_numpy()).reindex(pad["id_transacao"].to_numpy()).to_numpy()
    duracao = (pd.DataFrame({"tentativa": pad["tentativa"].to_numpy(), "tipologia": pad["tipologia"].to_numpy(),
                             "instante": instante})
               .groupby(["tipologia", "tentativa"])["instante"].agg(lambda s: (s.max() - s.min()) / pd.Timedelta(days=1)))
    manifesto = {
        "gerador": "pesquisa/gerador_brasil/gerar_dados.py", "versao": VERSAO, "aviso": AVISO,
        "parametros": dataclasses.asdict(p),
        "contagens": {
            "transacoes": int(len(trans)), "lavagem": int(trans["rotulo"].sum()),
            "prevalencia": float(trans["rotulo"].mean()),
            "por_formato": {k: int(v) for k, v in trans["formato"].value_counts().items()},
            "contas": int(len(dados["contas"])),
            "tentativas_por_tipologia": {k: int(v) for k, v in
                                         pad.drop_duplicates("tentativa")["tipologia"].value_counts().items()},
            "tentativas_descobertas": int(pad.drop_duplicates("tentativa")["descoberta"].sum()),
            "transacoes_por_tipologia": {k: int(v) for k, v in pad["tipologia"].value_counts().items()},
            "duracao_das_tentativas_dias": {
                k: {"mediana": round(float(v.median()), 2), "maximo": round(float(v.max()), 2)}
                for k, v in duracao.groupby(level="tipologia")},
        },
        "periodo": {"inicio": str(trans["timestamp"].min()), "fim": str(trans["timestamp"].max()),
                    "fuso": "horário de Brasília, gravado sem fuso"},
        "arquivos": {nome: {"arquivo": a.name, "sha256": _sha256(a)} for nome, a in arquivos.items()},
    }
    (saida / "manifesto.json").write_text(json.dumps(manifesto, ensure_ascii=False, indent=2) + "\n",
                                          encoding="utf-8")
    return manifesto


def main(argv: Optional[List[str]] = None) -> int:
    pad = Parametros()
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--saida", required=True, help="pasta de saída (use artefatos_ml/, que o Git ignora)")
    for campo in dataclasses.fields(Parametros):
        ap.add_argument(f"--{campo.name.replace('_', '-')}", type=type(getattr(pad, campo.name)),
                        default=getattr(pad, campo.name))
    ap.add_argument("--banco-visao", type=int, help="código do banco para gravar também a visão dele")
    ap.add_argument("--formatos-ibm", action="store_true", help="grava também uma cópia com formatos do IBM AML")
    a = ap.parse_args(argv)
    p = Parametros(**{c.name: getattr(a, c.name) for c in dataclasses.fields(Parametros)})
    dados = gerar(p)
    m = salvar(Path(a.saida), p, dados, a.banco_visao, a.formatos_ibm)
    c = m["contagens"]
    print(f"{c['transacoes']:,} transações, {c['lavagem']:,} de lavagem ({c['prevalencia']:.3%}), "
          f"{c['contas']:,} contas; arquivos em {a.saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
