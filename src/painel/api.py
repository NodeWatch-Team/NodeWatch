"""API do painel do analista (Blueprint ``/api/painel``).

Fluxo: enviar ou escolher um dataset → validar → **Analisar** (ação explícita)
→ acompanhar as etapas → consultar os resultados gravados com filtros.
Abrir a página ou consultar qualquer rota GET não inicia processamento.

**Sessão da interface.** As rotas marcadas com [sessão] processam dados e
exigem o cabeçalho ``X-NodeWatch-Sessao`` com uma sessão ativa
(``src/painel/sessoes.py``; em produção, o gerenciador único do processo). A página abre a sessão, renova-a com pulsos e, sem pulso por
``ttl_s`` segundos, a sessão expira: a análise dela para no próximo ponto
seguro e fica parcial. Nada é retomado sozinho.

**Origem.** Todas as rotas passam por ``src/seguranca_local.py``: só a própria
página (mesma origem) pode chamá-las a partir de um navegador.

Rotas:
    GET  /api/painel/estado                         modelo, limites, legendas, análise em andamento
    POST /api/painel/sessao                         abre uma sessão da interface (uma por aba)
    POST /api/painel/sessao/pulso                   renova a sessão
    POST /api/painel/sessao/encerrar                encerra a sessão (a análise dela para no ponto seguro)
    GET  /api/painel/sessao                         situação da sessão e política de expiração
    GET  /api/painel/datasets                       enviados e disponíveis no servidor
    POST /api/painel/datasets                       [sessão] envia ``arquivo`` (sem limite de tamanho) e valida
    GET  /api/painel/datasets/<id>                  situação e resultado da validação
    POST /api/painel/datasets/<id>/validar          [sessão] valida (ou revalida) um dataset
    GET  /api/painel/analises                       análises recentes (manifestos)
    POST /api/painel/analises                       [sessão] inicia a análise de ``{"dataset_id": ...}``
    GET  /api/painel/analises/<id>                  manifesto: etapas, progresso, contagens, erros
    POST /api/painel/analises/<id>/cancelar         [sessão] pede o cancelamento (ponto seguro)
    POST /api/painel/analises/<id>/assumir          [sessão] esta aba passa a ser a responsável pela análise
    GET  /api/painel/analises/<id>/fluxo?de=&ate=   log da execução: transações já gravadas por ID de exibição
                                                    (até 200; responde também durante a análise)
    GET  /api/painel/analises/<id>/visao            indicadores e contas prioritárias do recorte
    GET  /api/painel/analises/<id>/transacoes       página da tabela (filtros, ordenação)
    GET  /api/painel/analises/<id>/transacoes/<n>   detalhes de uma transação (ID de exibição)
    GET  /api/painel/analises/<id>/grafo            grafo da conta em foco
    GET  /api/painel/operacao/desempenho            latência, RAM, CPU e medidas da análise
    GET  /api/painel/operacao/logs?tipo=sistema|ml  logs
    GET  /api/painel/operacao/metricas              métricas históricas do modelo (+ as do dataset, se houver rótulo,
                                                    com período, pontuadas e se a base foi a do treino)
    POST /api/painel/assistente                     resposta local e verificável

Nenhuma rota recebe caminho de arquivo: datasets e análises são identificados
por códigos gerados pelo servidor.
"""

from __future__ import annotations

import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, Optional

from flask import Blueprint, jsonify, request
from werkzeug.formparser import parse_form_data

_RAIZ = Path(__file__).resolve().parents[2]
CABECALHO_SESSAO = "X-NodeWatch-Sessao"
VALOR_MINIMO_PADRAO = 1
bp = Blueprint("painel", __name__, url_prefix="/api/painel")
_trava = threading.RLock()
_ctx: Dict[str, Any] = {}


def configurar(raiz: Path, modelo: Any = None, config_financeiro: Optional[Dict[str, Any]] = None,
               bloco: Optional[int] = None, max_analises: Optional[int] = None, sessoes: Any = None,
               modelos: Optional[Dict[str, Any]] = None) -> None:
    """Define a raiz dos dados e os modelos (os testes usam uma pasta temporária e modelos pequenos).

    ``modelo`` é o do cenário estrangeiro; ``modelos`` dá um modelo por cenário (decisão 0004). Sem nenhum dos
    dois, os modelos são lidos de ``artefatos_ml/`` na primeira análise que precisar de cada um.
    """
    from src.ml import cenarios as cn
    from src.painel import pipeline as pl
    from src.painel.datasets import RepositorioDatasets
    from src.painel.sistema import Latencias, MonitorRecursos, Registro

    raiz = Path(raiz)
    if sessoes is None:
        from src.painel import sessoes as ses
        # Na raiz do projeto, o gerenciador único do processo.
        sessoes = ses.padrao() if raiz == _RAIZ else ses.GerenciadorSessoes()
    with _trava:
        registro = Registro(raiz / "artefatos_ml" / "painel" / "logs")
        datasets = RepositorioDatasets(raiz, registro, config_financeiro)

        injetados = dict(modelos or {})
        if modelo is not None:
            injetados.setdefault(cn.PADRAO, modelo)

        def carregar(cenario: str) -> Any:
            if raiz == _RAIZ:  # um único objeto por processo e por cenário (src/ml/modelo_ativo.py)
                from src.ml import modelo_ativo
                return modelo_ativo.obter(raiz, cenario)
            from src.ml.modelos import ModeloUnificado
            return ModeloUnificado.carregar(cn.pasta_ativa(raiz, cenario))

        def obter_modelo() -> Any:
            """Catálogo dos modelos (um por cenário); só carrega um modelo quando uma análise o escolhe."""
            with _trava:
                if _ctx.get("catalogo") is None:
                    _ctx["catalogo"] = (cn.CatalogoModelos.de_modelos(injetados) if injetados
                                        else cn.CatalogoModelos.da_raiz(raiz, carregar))
                return _ctx["catalogo"]

        analises = pl.GerenciadorAnalises(raiz, datasets, obter_modelo, registro, bloco or pl.BLOCO,
                                          max_analises or pl.MAX_ANALISES, sessao_ativa=sessoes.ativa,
                                          janela_sessao_s=sessoes.ttl_s)
        _ctx.clear()
        _ctx.update(raiz=raiz, modelos_injetados=injetados, catalogo=None, registro=registro, datasets=datasets,
                    analises=analises, monitor=MonitorRecursos(), latencias=Latencias(), metricas_dataset={},
                    sessoes=sessoes)


def _c() -> Dict[str, Any]:
    with _trava:
        if not _ctx:
            cfg = None
            try:
                from src.ml.config import carregar_config
                cfg = carregar_config().get("financeiro")
            except Exception:  # sem configuração local: só os datasets enviados e os das pastas fixas
                cfg = None
            configurar(_RAIZ, config_financeiro=cfg)
        return _ctx


def _json(dados: Any, status: int = 200):
    from src.ml.serializacao import para_json
    return jsonify(para_json(dados)), status


def _protegido(operacao: Optional[str] = None) -> Callable:
    """Converte erros previstos em JSON com mensagem e ação; mede a latência da operação."""

    def decorador(func: Callable) -> Callable:
        def envolvida(*args: Any, **kwargs: Any):
            from src.painel.armazenamento import ErroFiltro
            from src.painel.datasets import ErroDataset
            from src.painel.pipeline import ErroAnaliseOcupada, SemResultados, SessaoInativa
            inicio = time.perf_counter()
            try:
                resposta = func(*args, **kwargs)
                if operacao:
                    _c()["latencias"].registrar(operacao, 1000 * (time.perf_counter() - inicio))
                return resposta
            except SessaoInativa:
                return _json({"erro": "Sessão da interface ausente, expirada ou encerrada.", "sessao_inativa": True,
                              "acao": "Mantenha a página do NodeWatch aberta e repita a ação: a página abre e renova "
                                      "a sessão sozinha. Nada foi processado."}, 403)
            except ErroFiltro as exc:
                return _json({"erro": "Filtro inválido.", "campo": exc.campo, "mensagem": exc.mensagem,
                              "acao": "Corrija o campo indicado e aplique de novo."}, 400)
            except ErroDataset as exc:
                return _json({"erro": "Dataset não aceito.", "problemas": exc.problemas,
                              "acao": exc.problemas[0]["como_corrigir"] if exc.problemas else ""}, exc.status)
            except ErroAnaliseOcupada as exc:
                return _json({"erro": "Já existe uma análise em andamento.", "analise": str(exc),
                              "acao": "Espere a análise terminar ou cancele-a antes de iniciar outra."}, 409)
            except SemResultados:
                return _json({"erro": "Esta análise não tem resultados gravados.",
                              "acao": "Abra outra análise ou inicie uma nova."}, 409)
            except KeyError:
                return _json({"erro": "Não encontrado.", "acao": "Atualize a lista e selecione de novo."}, 404)
            except FileNotFoundError:
                return _json({"erro": "Modelo ou resultado não encontrado no servidor.",
                              "acao": "Confira se o modelo foi treinado (`python -m src.treino.cli treinar`)."}, 503)

        envolvida.__name__ = func.__name__
        return envolvida

    return decorador


def _sid() -> str:
    return request.headers.get(CABECALHO_SESSAO, "")


def _tem_tipologias(m: Dict[str, Any]) -> bool:
    """Tipologias só existem em análises gravadas por versões anteriores (com arquivo de padrões)."""
    return bool((m.get("tipologias") or {}).get("disponivel"))


def _sessao() -> str:
    """Sessão ativa do pedido; sem ela, nada é processado."""
    from src.painel.pipeline import SessaoInativa
    sid = _sid()
    if not _c()["sessoes"].ativa(sid):
        raise SessaoInativa(sid)
    return sid


def _filtros():
    from src.painel.armazenamento import filtros_de_parametros
    return filtros_de_parametros(request.args)


# ---------------------------------------------------------------------------
# Estado e legendas
# ---------------------------------------------------------------------------
def _situacao_modelo(c: Dict[str, Any], cenario: str) -> Dict[str, Any]:
    """Modelo de um cenário para a tela: versão e limiar, ou o motivo de não estar disponível."""
    from src.ml import cenarios as cn
    from src.ml import provisionamento
    from src.ml.resultados_oficiais import modelo_resumo

    resumo = modelo_resumo(c["raiz"], cenario)
    lav = (resumo.get("cabecas") or {}).get("lavagem") if resumo.get("disponivel") else None
    # Disponível = há modelo carregado ou instalado. Os metadados sozinhos (há uma cópia versionada em
    # modelos/) não bastam: numa instalação limpa eles existiam sem o .joblib, a tela liberava
    # o Analisar e a análise falhava.
    injetado = c["modelos_injetados"].get(cenario)
    tem_modelo = injetado is not None or (cn.pasta_ativa(c["raiz"], cenario) / cn.NOME_MODELO).is_file()
    base = {"cenario": cenario, "cenario_nome": cn.CENARIOS[cenario].nome}
    if injetado is not None and not lav:  # modelo injetado (testes) sem metadados gravados
        cab = injetado.cabeca("lavagem")
        lav = {"versao": (cab.metadados or {}).get("versao"), "familia": cab.familia,
               "limiar_alerta": cab.limiar_alerta}
    if lav and tem_modelo:
        return {**base, "disponivel": True, "versao": lav.get("versao"), "familia": lav.get("familia"),
                "limiar_alerta": lav.get("limiar_alerta"), "treinado_ate": lav.get("treinado_ate"),
                "aviso": lav.get("aviso")}
    erro = provisionamento.ultimo_erro(cenario)
    motivo = (f"{erro.causa} O que fazer: {erro.acao}" if erro else
              "O modelo de ML ainda não foi instalado nesta máquina. Feche o servidor e rode "
              "python -m src.ml.provisionamento (ou inicie por iniciar.bat ou iniciar.sh), depois inicie de novo.")
    return {**base, "disponivel": tem_modelo, "motivo": None if tem_modelo else motivo}


@bp.get("/estado")
@_protegido()
def estado():
    from src.ml import cenarios as cn
    from src.painel import armazenamento as arm
    from src.painel import datasets as ds
    from src.painel import pipeline as pl
    from src.painel import score as sc
    from src.painel import tipologias as tp

    c = _c()
    catalogo = c["analises"].catalogo()
    modelos = [_situacao_modelo(c, cid) for cid in catalogo.cenarios()]
    padrao = next((m for m in modelos if m["cenario"] == cn.PADRAO), modelos[0])
    lav = padrao if padrao.get("disponivel") else None
    return _json({
        "servico": "NodeWatch — painel do analista",
        # "modelo": o do cenário estrangeiro (o de sempre); "modelos": um por cenário, escolhido pelo arquivo
        "modelo": padrao,
        "modelos": modelos,
        "escolha_do_modelo": ("Cada análise usa o modelo cujo treino viu os formatos de pagamento de mais linhas do "
                              "arquivo; em empate, o do cenário estrangeiro (RN-M13)."),
        "analise_em_andamento": c["analises"].em_andamento(),
        "limites": {"extensoes": list(ds.EXTENSOES), "datasets_enviados_guardados": ds.MAX_ENVIADOS,
                    "analises_guardadas": c["analises"].max_analises, "pagina_max": arm.TAMANHO_PAGINA_MAX,
                    "contas_risco": arm.MAX_CONTAS_RISCO,
                    "grafo": {"profundidade_padrao": arm.GRAFO_PROFUNDIDADE_PADRAO,
                              "profundidade_max": arm.GRAFO_PROFUNDIDADE_MAX, "max_nos": arm.GRAFO_MAX_NOS,
                              "max_arestas": arm.GRAFO_MAX_ARESTAS}},
        "faixas": sc.FAIXAS, "aviso_faixas": sc.AVISO_FAIXAS, "score_alerta": sc.SCORE_ALERTA,
        "score": _legenda_score(c["raiz"], lav.get("limiar_alerta") if lav else None),
        "valor_minimo_padrao": VALOR_MINIMO_PADRAO,
        "sessao": {**c["sessoes"].politica(), "cabecalho": CABECALHO_SESSAO,
                   "leitura": (f"Enviar, validar e analisar exigem a sessão desta página. Ela é renovada a cada "
                               f"{int(c['sessoes'].pulso_s)} s; sem sinal da aba por {int(c['sessoes'].ttl_s)} s "
                               "(aba fechada, navegador encerrado ou conexão perdida), a sessão expira e a análise "
                               "para num ponto seguro, ficando parcial. Minimizar ou trocar de aba não encerra a "
                               "sessão. Nada é retomado sozinho.")},
        "acesso": {"origens": "somente a própria página (mesma origem)", "cors_curinga": False},
        "tipologias": [{"tipologia": t, "descricao": tp.DESCRICOES[t]} for t in (*tp.TIPOLOGIAS, tp.NAO_IDENTIFICADO)],
        "status_analise": pl.DESCRICAO_STATUS,
        "etapas": [{"id": i, "nome": n} for i, n, _ in pl.ETAPAS],
        "regra_contas": arm.REGRA_CONTAS,
        "assistente": _estado_assistente(),
    })


def _estado_assistente() -> Dict[str, Any]:
    """Nome na tela, tecnologia por dentro e o que (não) sai do computador."""
    from src import sentinel_ia
    sit = sentinel_ia.situacao()
    return {
        "nome": "Assistente de dúvidas", "tecnologia": "Sentinel AI",
        # padrão: modo local; nada sai do computador até o usuário autorizar o Sentinel AI na tela
        "modo": "local", "servico_externo": False,
        "leitura": "Responde com o glossário, a ajuda e os resultados gravados. Por padrão não usa serviço "
                   "externo e não envia dados do dataset para fora deste computador.",
        "sentinel": {
            "disponivel": sit["disponivel"], "provedor": sit["provedor"], "modelo": sit["modelo"],
            "variavel_da_chave": sit["variavel_da_chave"], "servico_externo": True,
            "envia": ["a pergunta e o histórico desta conversa", "os indicadores do recorte com os filtros atuais",
                      "as contas prioritárias e até 10 transações com alerta de maior score (contas, valores, "
                      "datas, scores e motivos)", "a transação aberta nos detalhes, se você pedir ajuda sobre ela",
                      "dados do modelo (versão, limiar, importâncias globais) e as métricas do teste oficial"],
            "nao_envia": "o arquivo do dataset, as demais transações, a chave e caminhos desta máquina",
            "como_ativar": None if sit["disponivel"] else sentinel_ia.como_ativar(sit),
            # estado REAL: só "conectado" depois de uma chamada que deu certo neste processo
            "conexao": sentinel_ia.estado_conexao(),
        },
    }


def _legenda_score(raiz: Path, limiar: Optional[float]) -> Dict[str, Any]:
    """Como ler o score: original 0–1 não calibrado → índice 0–1000, com o limiar e a evidência disponível."""
    from src.ml.resultados_oficiais import PASTAS_RESULTADOS, ler_primeiro
    from src.painel import score as sc
    saida: Dict[str, Any] = {
        "calibrado": False, "limiar_original": limiar, "score_alerta": sc.SCORE_ALERTA,
        "natureza": ("O modelo devolve um score original de 0 a 1 que não é probabilidade calibrada. O painel o "
                     "converte num índice de 0 a 1000, só para ordenar e separar em faixas: não é probabilidade de "
                     "lavagem nem de fraude."),
        "conversao": ("Linear por partes, ancorada no limiar de alerta do modelo: original 0 → 0; limiar → "
                      f"{sc.SCORE_ALERTA}; 1 → {sc.SCORE_MAX}. Por isso alerta e faixa alta são a mesma coisa."),
        "faixas_no_score_original": (sc.descricao_conversao(limiar)["faixas_no_score_original"]
                                     if limiar and 0 < limiar < 1 else None),
        "evidencia_de_nao_calibracao": None,
    }
    aval, fonte = ler_primeiro(raiz, "avaliacao_lavagem.json", PASTAS_RESULTADOS)
    caixas = (((aval or {}).get("teste") or {}).get("calibracao") or {}).get("caixas") or []
    exemplos = [{"de": cx["de"], "ate": cx["ate"], "transacoes": cx["n"], "score_medio": cx["prob_media"],
                 "fracao_rotulada_lavagem": cx["frequencia_observada"]} for cx in caixas if cx.get("n")]
    if exemplos:
        saida["evidencia_de_nao_calibracao"] = {
            "origem": fonte, "caixas": exemplos,
            "leitura": "Na avaliação histórica, o score original médio de cada trecho não coincide com a fração "
                       "de transações rotuladas como lavagem: o score ordena bem, mas não é uma probabilidade."}
    return saida


# ---------------------------------------------------------------------------
# Sessão da interface
# ---------------------------------------------------------------------------
@bp.post("/sessao")
@_protegido()
def sessao_abrir():
    c = _c()
    corpo = request.get_json(silent=True) or {}
    s_ = c["sessoes"].abrir(str(corpo.get("rotulo", "painel do analista")))
    c["registro"].sistema("sessao_aberta", "Sessão da interface aberta", janela_s=c["sessoes"].ttl_s)
    return _json({"sessao": c["sessoes"].resumo(s_.id), "politica": c["sessoes"].politica(),
                  "cabecalho": CABECALHO_SESSAO}, 201)


@bp.post("/sessao/pulso")
@_protegido()
def sessao_pulso():
    c = _c()
    sid = _sid()
    if not c["sessoes"].pulso(sid):
        return _json({"ativa": False, "sessao": c["sessoes"].resumo(sid),
                      "acao": "A sessão expirou ou foi encerrada; a página abre outra. Uma análise que dependia "
                              "dela parou num ponto seguro e não é retomada sozinha."}, 410)
    return _json({"ativa": True, "sessao": c["sessoes"].resumo(sid)})


@bp.post("/sessao/encerrar")
@_protegido()
def sessao_encerrar():
    c = _c()
    ok = c["sessoes"].encerrar(_sid())
    if ok:
        c["registro"].sistema("sessao_encerrada", "Sessão da interface encerrada pela página")
    return _json({"encerrada": ok, "efeito": "a análise iniciada por esta sessão para no próximo ponto seguro e "
                                            "fica parcial; nada é retomado sozinho"})


@bp.get("/sessao")
@_protegido()
def sessao_ver():
    c = _c()
    return _json({"sessao": c["sessoes"].resumo(_sid()), "ativa": c["sessoes"].ativa(_sid()),
                  "politica": c["sessoes"].politica()})


# ---------------------------------------------------------------------------
# Datasets
# ---------------------------------------------------------------------------
def _com_modelo_previsto(c: Dict[str, Any], reg: Dict[str, Any]) -> Dict[str, Any]:
    """Acrescenta ao dataset validado o modelo que a análise vai usar (RN-M13), pelos formatos contados na validação.

    Só aparece com mais de um cenário no servidor: com o modelo do IBM sozinho, a resposta é a de antes. É uma
    previsão: a escolha que vale é a da análise, que conta as linhas de novo e fica no manifesto."""
    from src.ml import cenarios as cn
    v = reg.get("validacao")
    if not isinstance(v, dict) or not v.get("formatos_pagamento"):
        return reg
    catalogo = c["analises"].catalogo()
    if len(catalogo.cenarios()) < 2:
        return reg
    e = catalogo.escolher({x["valor"]: x["n"] for x in v["formatos_pagamento"]})
    return {**reg, "modelo_previsto": {**e.para_dict(), "cenario_nome": cn.CENARIOS[e.cenario].nome
                                       if e.cenario in cn.CENARIOS else e.cenario}}


@bp.get("/datasets")
@_protegido()
def datasets_listar():
    c = _c()
    return _json({"datasets": [_com_modelo_previsto(c, r) for r in c["datasets"].listar()]})


@bp.post("/datasets")
@_protegido()
def datasets_enviar():
    from src.painel.datasets import ErroDataset, problema
    sid = _sessao()
    sessoes = _c()["sessoes"]
    # Sem limite de tamanho no envio de datasets. O MAX_CONTENT_LENGTH do app protege os pedidos lidos inteiros
    # na memória (JSON); aqui o formulário é lido sem ele (max_content_length=None). O Werkzeug
    # grava a parte do arquivo num temporário em disco enquanto lê o corpo, e RepositorioDatasets.enviar copia esse
    # temporário em blocos de 1 MB: a memória usada não cresce com o tamanho do arquivo. Campos que não são arquivo
    # continuam limitados por max_form_memory_size e max_form_parts (padrões do Werkzeug).
    _, _, arquivos = parse_form_data(request.environ, max_content_length=None,
                                     max_form_memory_size=request.max_form_memory_size,
                                     max_form_parts=request.max_form_parts)
    try:
        arquivo = arquivos.get("arquivo")
        if arquivo is None or not arquivo.filename:
            raise ErroDataset([problema("nenhum arquivo foi enviado", "Escolha um arquivo .csv ou .zip.")], 400)
        reg = _c()["datasets"].enviar(arquivo.stream, arquivo.filename, ativa=lambda: sessoes.ativa(sid))
    finally:
        for f in arquivos.values():  # apaga o temporário do envio já copiado
            f.close()
    return _json(reg, 201)


@bp.get("/datasets/<did>")
@_protegido()
def datasets_ver(did: str):
    c = _c()
    return _json(_com_modelo_previsto(c, c["datasets"].obter(did)))


@bp.post("/datasets/<did>/validar")
@_protegido()
def datasets_validar(did: str):
    sid = _sessao()
    sessoes = _c()["sessoes"]
    return _json(_c()["datasets"].validar(did, ativa=lambda: sessoes.ativa(sid)), 202)


# ---------------------------------------------------------------------------
# Análises
# ---------------------------------------------------------------------------
@bp.get("/analises")
@_protegido()
def analises_listar():
    c = _c()
    return _json({"analises": c["analises"].listar(),
                  "retencao": {"max_analises": c["analises"].max_analises,
                               "leitura": f"Ficam guardadas as {c['analises'].max_analises} análises mais recentes; "
                                          "as mais antigas são apagadas quando uma nova começa."}})


@bp.post("/analises")
@_protegido()
def analises_iniciar():
    sid = _sessao()
    corpo = request.get_json(silent=True) or {}
    did = str(corpo.get("dataset_id") or "")
    if not did:
        return _json({"erro": "Informe o dataset.", "acao": "Selecione um dataset válido e clique em Analisar."}, 400)
    m = _c()["analises"].iniciar(did, sid)
    m["sessao"] = {**m.get("sessao", {}), **_c()["analises"].situacao_sessao(m["id"], sid)}
    return _json(m, 201)


@bp.get("/analises/<aid>")
@_protegido()
def analises_ver(aid: str):
    m = _c()["analises"].obter(aid)  # consulta: não inicia, não retoma e não renova sessão
    if m["status"] == "em_andamento":
        m["sessao"] = {**m.get("sessao", {}), **_c()["analises"].situacao_sessao(aid, _sid())}
    return _json(m)


@bp.post("/analises/<aid>/cancelar")
@_protegido()
def analises_cancelar(aid: str):
    return _json(_c()["analises"].cancelar(aid, _sessao()))


@bp.post("/analises/<aid>/assumir")
@_protegido()
def analises_assumir(aid: str):
    sid = _sessao()
    m = _c()["analises"].assumir(aid, sid)
    if m["status"] == "em_andamento":
        m["sessao"] = {**m.get("sessao", {}), **_c()["analises"].situacao_sessao(aid, sid)}
    return _json(m)


def _aberta(aid: str):
    c = _c()
    m = c["analises"].obter(aid)
    return m, c["analises"].conexao(aid)


@bp.get("/analises/<aid>/fluxo")
@_protegido("fluxo de transações")
def analises_fluxo(aid: str):
    """Log da execução: as transações já gravadas, por ID de exibição (de..ate, inclusive).

    Diferente de /visao e /transacoes, responde também durante a análise: lê só pela chave primária o prefixo
    1..pontuadas, que já está gravado (as contagens do manifesto mudam depois do commit de cada bloco). Não usa
    ``conexao()``: não confere nem cria índices e não finaliza o banco.
    """
    from src.painel import armazenamento as arm
    try:
        de = int(request.args.get("de", "1"))
        ate = int(request.args.get("ate", str(arm.TAMANHO_PAGINA_MAX)))
    except ValueError:
        raise arm.ErroFiltro("fluxo", "de e ate precisam ser números inteiros.") from None
    if de < 1:
        raise arm.ErroFiltro("fluxo", "de precisa ser 1 ou mais.")
    if ate < de:
        raise arm.ErroFiltro("fluxo", "ate precisa ser igual ou maior que de.")
    if ate - de + 1 > arm.TAMANHO_PAGINA_MAX:
        raise arm.ErroFiltro("fluxo", f"no máximo {arm.TAMANHO_PAGINA_MAX} transações por consulta.")
    c = _c()
    m = c["analises"].obter(aid)
    gravadas = int(m.get("contagens", {}).get("pontuadas") or 0)
    saida: Dict[str, Any] = {
        "analise": {"id": aid, "status": m["status"]}, "gravadas": gravadas,
        "validas": m.get("contagens", {}).get("validas"),
        "tipologias_disponiveis": _tem_tipologias(m),
        "rotulo_disponivel": bool(m.get("rotulo", {}).get("disponivel")), "linhas": []}
    ate = min(ate, gravadas)
    if ate < de:
        return _json(saida)
    try:
        con = arm.conectar(c["analises"].caminho_db(aid))
    except FileNotFoundError:  # nada pontuado (cancelada antes da pontuação): lista vazia, não 503
        return _json({**saida, "gravadas": 0})
    try:
        saida["linhas"] = arm.intervalo(con, de, ate)
    finally:
        con.close()
    return _json(saida)


@bp.get("/analises/<aid>/visao")
@_protegido("visão geral do recorte")
def analises_visao(aid: str):
    from src.painel import armazenamento as arm
    f = _filtros()
    m, con = _aberta(aid)
    try:
        dados = arm.visao_geral(con, f, m["contagens"]["pontuadas"], _tem_tipologias(m), m["rotulo"]["disponivel"])
    finally:
        con.close()
    dados["analise"] = {"id": aid, "status": m["status"], "parcial": m["resultados"]["parciais"]}
    return _json(dados)


@bp.get("/analises/<aid>/transacoes")
@_protegido("página da tabela")
def analises_transacoes(aid: str):
    from src.painel import armazenamento as arm
    f = _filtros()
    try:
        numero = int(request.args.get("pagina", "1"))
        tamanho = int(request.args.get("tamanho", str(arm.TAMANHO_PAGINA_PADRAO)))
    except ValueError:
        raise arm.ErroFiltro("pagina", "Página e tamanho precisam ser números inteiros.") from None
    _, con = _aberta(aid)
    try:
        dados = arm.pagina(con, f, numero, tamanho, request.args.get("ordenar", "id_exibicao"),
                           request.args.get("direcao", "asc"))
    finally:
        con.close()
    return _json(dados)


@bp.get("/analises/<aid>/transacoes/<int:id_exibicao>")
@_protegido("detalhes da transação")
def analises_detalhe(aid: str, id_exibicao: int):
    from src.painel import armazenamento as arm
    from src.painel import score as sc
    m, con = _aberta(aid)
    try:
        d = arm.detalhe(con, id_exibicao)
    finally:
        con.close()
    return _json({"transacao": d, "modelo": m.get("modelo"), "versao_sistema": m.get("versao_sistema"),
                  "conversao_score": m.get("conversao_score"),
                  "faixas": sc.FAIXAS, "aviso_faixas": sc.AVISO_FAIXAS,
                  "rotulo_disponivel": m["rotulo"]["disponivel"], "tipologias_disponiveis": _tem_tipologias(m),
                  "dataset": {"nome": m["dataset"]["nome"], "colunas": m["dataset"]["colunas"]}})


@bp.get("/analises/<aid>/grafo")
@_protegido("grafo da conta")
def analises_grafo(aid: str):
    from src.painel import armazenamento as arm
    f = _filtros()
    pedido = (request.args.get("conta") or "").strip()
    origem_escolha = "conta selecionada" if pedido else None
    if not pedido and f.conta_origem:
        pedido, origem_escolha = f.conta_origem, "filtro Conta de origem"
    if not pedido and f.conta_destino:
        pedido, origem_escolha = f.conta_destino, "filtro Conta de destino"
    try:
        profundidade = int(request.args.get("profundidade", str(arm.GRAFO_PROFUNDIDADE_PADRAO)))
    except ValueError:
        raise arm.ErroFiltro("profundidade", "Saltos: informe um número inteiro.") from None
    m, con = _aberta(aid)
    try:
        if not pedido:
            return _json({"sem_foco": True, "motivo": "Nenhuma conta em foco. Selecione uma conta em Contas "
                          "prioritárias ou preencha o filtro Conta de origem ou Conta de destino."})
        candidatas = arm.resolver_conta(con, pedido)
        if not candidatas:
            return _json({"sem_foco": True, "pedido": pedido,
                          "motivo": f"A conta '{pedido}' não aparece nesta análise."})
        if len(candidatas) > 1:
            return _json({"ambiguo": True, "pedido": pedido, "candidatas": candidatas[:20],
                          "motivo": f"'{pedido}' corresponde a mais de uma conta (bancos diferentes). Escolha uma."})
        dados = arm.grafo(con, f, candidatas[0], profundidade, tem_tipologias=_tem_tipologias(m))
    finally:
        con.close()
    dados["escolha"] = origem_escolha
    return _json(dados)


# ---------------------------------------------------------------------------
# Painel operacional
# ---------------------------------------------------------------------------
def _vazao_pontuacao(m: Dict[str, Any]) -> Optional[float]:
    """Pontuadas ÷ (atributos + inferência + gravação), com os mesmos tempos que a tela mostra."""
    d = m.get("desempenho", {})
    tempo = sum(d.get(k) or 0 for k in ("tempo_atributos_s", "tempo_inferencia_s", "tempo_gravacao_s"))
    pontuadas = m.get("contagens", {}).get("pontuadas") or 0
    return (pontuadas / tempo) if tempo > 0 and pontuadas else d.get("vazao_transacoes_por_s")


@bp.get("/operacao/desempenho")
@_protegido()
def operacao_desempenho():
    c = _c()
    saida = c["monitor"].leitura()
    saida["latencias"] = c["latencias"].resumo()
    lista = c["analises"].listar(50)
    ativa = c["analises"].em_andamento()
    referencia = ativa or next((a["id"] for a in lista if a["status"] != "em_andamento"), None)
    if referencia:
        m = c["analises"].obter(referencia)
        etapa = next((e for e in m["etapas"] if e["status"] == "em_andamento"), None)
        saida["analise"] = {
            "id": m["id"], "dataset": m["dataset"]["nome"], "status": m["status"],
            "qual": "análise em andamento" if ativa else "última análise encerrada",
            "duracao_total_s": m.get("duracao_s"),
            "decorrido_etapa_s": (etapa.get("progresso") or {}).get("decorrido_s") if etapa else None,
            "etapa_atual": etapa["nome"] if etapa else None,
            "vazao_pontuacao_por_s": _vazao_pontuacao(m),
            "vazao_pontuacao_formula": "transações pontuadas ÷ (tempo de atributos + inferência + gravação): "
                                       "só a etapa de pontuação",
            "vazao_total_por_s": ((m["contagens"].get("pontuadas") or 0) / m["duracao_s"]
                                  if m.get("duracao_s") and m["contagens"].get("pontuadas") else None),
            "vazao_total_formula": "transações pontuadas ÷ duração total da análise (leitura, ordenação, "
                                   "pontuação, índices e manifesto)",
            "tempo_pontuacao_s": (sum(m.get("desempenho", {}).get(k) or 0 for k in
                                      ("tempo_atributos_s", "tempo_inferencia_s", "tempo_gravacao_s")) or None),
            "pico_memoria_bytes": m.get("desempenho", {}).get("pico_memoria_processo_na_pontuacao_bytes"),
            "pico_escopo": "processo do NodeWatch, durante a etapa de pontuação",
            "tempos": {k: m.get("desempenho", {}).get(k) for k in
                       ("tempo_atributos_s", "tempo_inferencia_s", "tempo_gravacao_s")},
            "transacoes_pontuadas": m["contagens"].get("pontuadas"),
        }
    else:
        saida["analise"] = None
    return _json(saida)


@bp.get("/operacao/logs")
@_protegido()
def operacao_logs():
    tipo = request.args.get("tipo", "sistema")
    if tipo not in ("sistema", "ml"):
        return _json({"erro": "tipo deve ser sistema ou ml"}, 400)
    try:
        limite = int(request.args.get("limite", "200"))
    except ValueError:
        limite = 200
    return _json({"tipo": tipo, "entradas": _c()["registro"].listar(tipo, limite),
                  "privacidade": "Os logs não guardam contas, linhas do dataset, chaves nem caminhos da máquina."})


def _base_no_treino(m: Dict[str, Any]) -> Dict[str, Any]:
    """A base analisada é o arquivo usado no treino? Só exibição, e só pelo SHA-256 do arquivo.

    "confirmado": o SHA-256 do arquivo armazenado é igual ao do arquivo de treino do modelo. Qualquer outro caso
    (hashes diferentes ou ausentes) é "nao_confirmado": o mesmo conjunto em outro empacotamento (CSV × ZIP) tem
    outro hash, e a sobreposição de datas não prova nada (o LI-Small cobre o mesmo mês sem ser o mesmo dado).
    """
    modelo = m.get("modelo") or {}
    do_dataset, do_treino = (m.get("dataset") or {}).get("sha256"), modelo.get("sha256_treino")
    # o modelo brasileiro pode vir de vários mundos do gerador: vale o SHA-256 de qualquer um deles
    do_treino_todos = {do_treino, *(modelo.get("sha256_treino_mundos") or [])} - {None}
    return {"base_no_treino": "confirmado" if do_dataset and do_dataset in do_treino_todos else "nao_confirmado",
            "treino": {"fonte": modelo.get("fonte"), "limites": modelo.get("limites_treino"),
                       "sha256": do_treino, "versao_modelo": modelo.get("versao")}}


def _metricas_do_dataset(aid: str) -> Dict[str, Any]:
    """Métricas no dataset da análise aberta, só quando ele tem rótulo (contagens exatas do SQLite)."""
    from src.painel import score as sc
    c = _c()
    m = c["analises"].obter(aid)
    base = {"analise": aid, "dataset": m["dataset"]["nome"], **_base_no_treino(m)}
    if not m["rotulo"]["disponivel"]:
        return {**base, "disponivel": False,
                "motivo": "O dataset desta análise não tem rótulo: não há precisão, recall, F1 nem Average "
                          "Precision para ele. As métricas históricas acima não são resultado deste dataset."}
    if not m.get("resultados", {}).get("disponiveis"):
        return {**base, "disponivel": False, "motivo": "A análise ainda não tem resultados gravados."}
    chave = (aid, m["status"], m["contagens"].get("pontuadas"))
    if chave in c["metricas_dataset"]:
        return c["metricas_dataset"][chave]
    con = c["analises"].conexao(aid)
    try:
        r = con.execute(f"SELECT COALESCE(SUM(rotulo = 1 AND score >= {sc.SCORE_ALERTA}), 0) vp, "
                        f"COALESCE(SUM(rotulo = 0 AND score >= {sc.SCORE_ALERTA}), 0) fp, "
                        f"COALESCE(SUM(rotulo = 1 AND score < {sc.SCORE_ALERTA}), 0) fn, COUNT(*) n "
                        "FROM transacoes WHERE rotulo IS NOT NULL").fetchone()
        vp, fp, fn, n = int(r["vp"]), int(r["fp"]), int(r["fn"]), int(r["n"])
        ap = None
        if 0 < vp + fn < n:
            import numpy as np
            from sklearn.metrics import average_precision_score
            dados = np.array(con.execute("SELECT rotulo, score_bruto FROM transacoes WHERE rotulo IS NOT NULL").fetchall())
            ap = float(average_precision_score(dados[:, 0], dados[:, 1]))
    finally:
        con.close()
    p = vp / (vp + fp) if vp + fp else None
    rec = vp / (vp + fn) if vp + fn else None
    saida = {**base, "disponivel": True, "transacoes_com_rotulo": n, "rotuladas_lavagem": vp + fn,
             "alertas": vp + fp, "verdadeiros_positivos": vp, "falsos_positivos": fp, "falsos_negativos": fn,
             "precisao": p, "recall": rec,
             "f1": (2 * p * rec / (p + rec)) if p is not None and rec is not None and p + rec > 0 else None,
             "average_precision": ap, "parcial": m["resultados"]["parciais"],
             "pontuadas": m["contagens"].get("pontuadas"), "periodo": m["contagens"].get("periodo"),
             "origem": "calculado com o rótulo do próprio dataset, sobre as transações pontuadas nesta análise",
             "leitura": "Vale só para este dataset. Não ajusta o modelo e não substitui a avaliação histórica."}
    c["metricas_dataset"] = {chave: saida}
    return saida


def _cenario_da_analise(c: Dict[str, Any], aid: str) -> str:
    """Cenário do modelo usado na análise (manifestos de antes da decisão 0004 usaram o estrangeiro)."""
    from src.ml import cenarios as cn
    try:
        cid = ((c["analises"].obter(aid).get("modelo") or {}).get("cenario")) if aid else None
    except KeyError:
        cid = None
    return cid if cid in cn.CENARIOS else cn.PADRAO


def _historicas(c: Dict[str, Any], cenario: Optional[str] = None) -> Dict[str, Any]:
    """Métricas do teste oficial do modelo do cenário, usadas no painel operacional e pelo Sentinel AI."""
    from src.ml import cenarios as cn
    from src.ml.resultados_oficiais import avaliacao_oficial
    cenario = cenario or cn.PADRAO
    oficial = avaliacao_oficial(c["raiz"], cenario).get("lavagem", {})
    historicas: Dict[str, Any]
    if not oficial.get("disponivel"):
        historicas = {"disponivel": False,
                      "motivo": oficial.get("motivo", "Avaliação do modelo não encontrada neste servidor.")}
    else:
        fonte = oficial["fontes"][0]
        caminho = c["raiz"] / fonte
        data = (datetime.fromtimestamp(caminho.stat().st_mtime, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                if caminho.is_file() else None)
        from src.ml.resultados_oficiais import modelo_resumo
        lav = (modelo_resumo(c["raiz"], cenario).get("cabecas") or {}).get("lavagem") or {}
        limites = lav.get("limites") or {}
        conjuntos = []
        mundos = (oficial.get("teste") or {}).get("mundos")  # modelo brasileiro: outros mundos do gerador
        periodo_mundos = (("mundo " if len(mundos) == 1 else "mundos ")
                          + ", ".join(str(x.get("semente")) for x in mundos) + " do gerador "
                          + ", ".join(sorted({str(x.get("versao_gerador")) for x in mundos}))
                          + ", a partir de " + ", ".join(sorted({str(x.get("avaliacao_a_partir_de")) for x in mundos}))
                          if mundos else None)
        for cid, nome, ref, rotulo, periodo in (
            ("teste", "teste", "modelo", "Mundos de avaliação do gerador (não entraram no treino)", periodo_mundos)
            if mundos else
            ("teste", "teste", "modelo", "Teste (período posterior ao treino e à validação)",
             f"de {limites.get('validacao_ate', '?')} até antes de {limites.get('teste_ate', '?')}"),
            # RN-M09-v2: a métrica principal, sem as tentativas iniciadas antes do período (só se foi gravada)
            ("teste_sem_continuacao", "teste", "modelo_sem_continuacao",
             ("Mundos de avaliação do gerador" if mundos else "Teste")
             + ", sem a continuação de tentativas iniciadas antes do período (métrica principal)",
             periodo_mundos or f"de {limites.get('validacao_ate', '?')} até antes de {limites.get('teste_ate', '?')}"),
            ("cauda", "cauda", "modelo", "Cauda (transações após o fim do período regular)",
             f"a partir de {limites.get('inicio_cauda', '?')}"),
        ):
            mod = (oficial.get(nome) or {}).get(ref)
            if mod:
                conjuntos.append({"id": cid, "nome": rotulo, "periodo": periodo, "transacoes": mod.get("n"),
                                  "rotuladas_lavagem": mod.get("positivos"), "precisao": mod.get("precisao"),
                                  "recall": mod.get("recall"), "f1": mod.get("f1"),
                                  "average_precision": mod.get("average_precision"), "limiar": mod.get("limiar")})
        cen = cn.CENARIOS[cenario]
        ressalva = ("Medidas na avaliação do modelo, em dados sintéticos do IBM AML HI-Small. O período de teste já "
                    "foi consultado mais de uma vez; não é uma avaliação inédita. Outro dataset pode ter outro "
                    "desempenho." if cenario == cn.ESTRANGEIRO else
                    f"Medidas na avaliação do modelo, em {cen.dados}. Mostram o quanto as regras do gerador são "
                    "aprendíveis, não o desempenho num banco. Outro dataset pode ter outro desempenho.")
        historicas = {"disponivel": True, "versao_modelo": oficial.get("versao"), "origem": fonte,
                      "arquivo_gravado_em": data, "dados": cen.dados, "conjuntos": conjuntos,
                      "ressalva": ressalva}
    historicas.update(cenario=cenario, cenario_nome=cn.CENARIOS[cenario].nome)
    return historicas


@bp.get("/operacao/metricas")
@_protegido()
def operacao_metricas():
    from src.ml.resultados_oficiais import pastas_resultados
    c = _c()
    aid = request.args.get("analise") or ""
    cenario = _cenario_da_analise(c, aid)  # as históricas são as do modelo que a análise aberta usou
    historicas = _historicas(c, cenario)
    do_dataset = _metricas_do_dataset(aid) if aid else {
        "disponivel": False, "motivo": "Nenhuma análise aberta."}
    return _json({
        "historicas": historicas, "do_dataset": do_dataset,
        "legendas": {
            "precisao": "Entre as transações com alerta, a fração rotulada como lavagem.",
            "recall": "Entre as transações rotuladas como lavagem, a fração que recebeu alerta.",
            "f1": "Média harmônica entre precisão e recall.",
            "average_precision": "Resumo da curva precisão × recall em todos os limiares (qualidade da ordenação).",
        },
        "pastas_consultadas": list(pastas_resultados(cenario)),
    })


# ---------------------------------------------------------------------------
# Assistente de dúvidas (por dentro: Sentinel AI, com reserva local)
# ---------------------------------------------------------------------------
@bp.post("/assistente/verificar")
@_protegido()
def assistente_verificar():
    """Testa a conexão com o provedor agora (uma chamada mínima, sem dados da análise)."""
    from src import sentinel_ia
    sit = sentinel_ia.situacao()
    if not sit["disponivel"]:
        return _json({**sentinel_ia.estado_conexao(), "acao": sentinel_ia.como_ativar(sit)})
    _sessao()
    r = sentinel_ia.verificar_conexao()
    if r["estado"] != "conectado":
        _c()["registro"].sistema("assistente_sentinel_verificacao", "Teste de conexão do Sentinel AI falhou", "aviso",
                                 categoria=r.get("categoria"), detalhe=r.get("detalhe_tecnico"))
        print(f"[Sentinel AI] teste de conexão falhou ({r.get('categoria')}): {r.get('detalhe_tecnico')}", file=sys.stderr)
    r.pop("detalhe_tecnico", None)  # detalhe técnico fica nos logs, não na tela
    return _json(r)


@bp.post("/assistente")
@_protegido()
def assistente():
    """Um só assistente. Para o usuário: "Assistente de dúvidas". Por dentro:

    * **Sentinel AI** (src/sentinel_ia.py, o mesmo motor do chat original) quando o usuário autoriza na tela
      (``usar_sentinel``) e há chave do provedor: recebe a pergunta, o histórico da conversa, o modo de linguagem
      e o contexto verificado da análise (src/painel/contexto_sentinel.py);
    * **modo local** (src/painel/assistente.py) sem autorização, sem chave ou se o provedor falhar; a resposta
      diz o motivo. Nada sai do computador no modo local.
    """
    from src import sentinel_ia
    from src.painel import armazenamento as arm
    from src.painel import assistente as ast
    from src.painel import contexto_sentinel as ctxs
    corpo = request.get_json(silent=True) or {}
    pergunta = str(corpo.get("pergunta") or "")[:ast.LIMITE_PERGUNTA]
    aid = str(corpo.get("analise_id") or "")
    usar_sentinel = corpo.get("usar_sentinel") is True
    modo_linguagem = "tecnica" if corpo.get("modo_linguagem") == "tecnica" else "leiga"
    historico = corpo.get("historico") if isinstance(corpo.get("historico"), list) else []
    try:
        transacao_id = int(corpo["transacao_id"]) if corpo.get("transacao_id") not in (None, "") else None
    except (TypeError, ValueError):
        transacao_id = None
    c = _c()
    manifesto = None
    visao = None
    conexao = None
    params_filtros = {k: str(v) for k, v in (corpo.get("filtros") or {}).items()}
    filtros = arm.filtros_de_parametros(params_filtros)
    if aid:
        try:
            manifesto = c["analises"].obter(aid)
        except KeyError:
            manifesto = None
    if manifesto and manifesto.get("resultados", {}).get("disponiveis"):
        def conexao():
            return c["analises"].conexao(aid)

        def visao() -> Dict[str, Any]:
            con = conexao()
            try:
                return arm.visao_geral(con, filtros, manifesto["contagens"]["pontuadas"],
                                       _tem_tipologias(manifesto), manifesto["rotulo"]["disponivel"])
            finally:
                con.close()

    def transacao() -> Optional[Dict[str, Any]]:
        if transacao_id is None or conexao is None:
            return None
        con = conexao()
        try:
            return arm.detalhe(con, transacao_id)
        except KeyError:
            return None
        finally:
            con.close()

    def local(aviso: str = "") -> Dict[str, Any]:
        r = ast.responder(pergunta, manifesto, visao, transacao=transacao())
        r.update(modo="local", motor="modo local do Assistente de dúvidas (sem serviço externo)")
        if aviso:
            r["aviso"] = aviso
        return r

    sit = sentinel_ia.situacao()
    if not usar_sentinel:
        return _json(local())
    if not sit["disponivel"]:
        return _json(local("O Sentinel AI não está configurado neste servidor. " + sentinel_ia.como_ativar(sit)
                           + " Esta resposta veio do modo local."))
    if not pergunta.strip():
        return _json(local())
    _sessao()  # enviar dados a um serviço externo exige a sessão ativa da aba (como enviar ou analisar)
    cenario = _cenario_da_analise(c, aid)  # o modelo descrito é o que a análise aberta usou
    modelo = None
    try:
        modelo = c["analises"].catalogo().modelo(cenario)
    except Exception:  # sem modelo instalado: o contexto vai sem a seção do modelo (e diz isso nos limites)
        modelo = None
    hist = _historicas(c, cenario)
    avaliacao = None
    if hist.get("disponivel"):
        teste = next((x for x in hist["conjuntos"] if x["id"] == "teste"), None)
        avaliacao = {"versao_modelo": hist.get("versao_modelo"), "dados": hist.get("dados"), "teste": teste,
                     "ressalva": hist.get("ressalva")}
    try:
        contexto = ctxs.montar(manifesto, conexao, filtros, params_filtros, transacao_id, modelo, avaliacao,
                               cenario)
    except Exception as exc:  # falha ao ler a análise: é erro do NodeWatch, não do Gemini
        c["registro"].sistema("assistente_contexto_falhou", "Falha ao montar o contexto da análise", "erro",
                              erro=type(exc).__name__)
        return _json(local("Não foi possível montar o contexto da análise para o Sentinel AI; nada foi enviado. "
                           "Esta resposta veio do modo local."))
    try:
        texto = sentinel_ia.responder_painel(pergunta, historico, contexto, modo_linguagem)
        if not (texto or "").strip():
            raise sentinel_ia.RespostaInvalida("resposta vazia do provedor")
    except Exception as exc:  # chave, cota, rede, modelo, formato… classificado e sem expor a chave
        info = sentinel_ia.classificar_erro(exc)
        sentinel_ia.registrar_falha(info)
        c["registro"].sistema("assistente_sentinel_falhou", "O Sentinel AI não respondeu", "aviso",
                              categoria=info["categoria"], detalhe=info["detalhe_tecnico"])
        print(f"[Sentinel AI] falha ({info['categoria']}): {info['detalhe_tecnico']}", file=sys.stderr)
        return _json(_falha_sentinel(info, pergunta, local()))
    sentinel_ia.registrar_sucesso()
    enviado = ctxs.resumo_do_envio(contexto)
    c["registro"].sistema("assistente_sentinel", "Pergunta respondida pelo Sentinel AI", "info",
                          provedor=sit["provedor"], modelo=sit["modelo"], secoes=len(enviado),
                          com_transacao=transacao_id is not None)
    return _json({"tipo": "sentinel", "modo": "sentinel", "resposta": texto,
                  "motor": f"Sentinel AI ({sit['provedor']}, {sit['modelo']})",
                  "base": ["Sentinel AI com o contexto da tela: " + "; ".join(enviado)],
                  "contexto_enviado": enviado,
                  "conexao": sentinel_ia.estado_conexao(),
                  "aviso": "Resposta gerada por IA a partir dos dados da tela. Confira os números no painel; "
                           "o assistente não decide se houve lavagem."})


def _falha_sentinel(info: Dict[str, Any], pergunta: str, local: Dict[str, Any]) -> Dict[str, Any]:
    """Falha do Sentinel AI ≠ pergunta fora da base: diz o que falhou, guarda a pergunta e só usa a resposta
    local quando ela tem conteúdo (fatos, glossário, ajuda)."""
    from src import sentinel_ia
    serve = local.get("tipo") not in ("desconhecido", None)
    falha = {k: info[k] for k in ("categoria", "mensagem", "acao", "tentar_de_novo")}
    aviso = f"O Sentinel AI não respondeu: {info['mensagem']}. {info['acao']}"
    if serve:
        r = dict(local, aviso=aviso + " A resposta abaixo veio do modo local.")
    else:
        r = {"tipo": "sentinel_indisponivel", "modo": "local", "base": [],
             "motor": "modo local do Assistente de dúvidas (sem serviço externo)",
             "resposta": "Não consegui consultar o Sentinel AI agora, e o modo local não tem uma resposta "
                         "verificável para esta pergunta. Ela foi mantida: use \"Tentar de novo\" quando o "
                         "problema for resolvido.",
             "aviso": aviso}
    r.update(sentinel_falha=falha, pergunta_preservada=pergunta, conexao=sentinel_ia.estado_conexao())
    return r
