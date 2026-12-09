"""Instalação e verificação do modelo de ML distribuído com o repositório.

Por que existe
    ``artefatos_ml/`` é a pasta de trabalho de cada instalação (análises,
    datasets enviados, caches) e fica fora do Git. O modelo treinado ficava só
    ali; quem clonava o repositório abria a interface, mas não conseguia
    analisar nada. Agora o modelo treinado é **distribuído** em ``modelos/``
    (versionado) com um manifesto (``MANIFESTO_MODELO.json``: SHA-256, tamanho,
    versões das bibliotecas, origem dos dados) e é **instalado** em
    ``artefatos_ml/`` na primeira execução.

O que ``garantir_modelo`` faz (sempre na mesma ordem)
    1. Confere se as bibliotecas de ML existem e se as versões são compatíveis
       com as do treino (scikit-learn igual; NumPy, pandas e joblib na mesma
       versão principal). Um modelo ``joblib`` de outra versão do scikit-learn
       pode falhar ao carregar ou prever diferente.
    2. Se ``artefatos_ml/modelo_unificado.joblib`` já existe:
       * com o SHA-256 do manifesto → é o modelo distribuído, já instalado;
       * com o SHA-256 de uma versão distribuída anterior (lista
         ``sha256_anteriores`` do manifesto) → é uma cópia desatualizada:
         é substituída pela versão atual (passo 3), **sem ser carregada**;
       * com outro SHA-256 → é um modelo treinado nesta máquina pela CLI: é
         mantido (nunca sobrescrito) e só validado.
    3. Se não existe: confere o SHA-256 de ``modelos/modelo_unificado.joblib``.
       Se o arquivo faltar ou não bater (corrompido, cópia incompleta, ponteiro
       do Git LFS), baixa do endereço do manifesto (ou de
       ``NODEWATCH_MODELO_URL``), confere o SHA-256 e só então o usa.
    4. Instala em ``artefatos_ml/`` por arquivo temporário + troca atômica, junto
       com ``metadados_modelo.json``: nunca fica um arquivo pela metade.
    5. Valida: carrega o modelo, confere a cabeça ``lavagem``, o preparador
       ``financeiro`` e as colunas, e faz uma previsão de teste (valores em
       [0, 1]). Se a validação falhar depois de uma instalação feita aqui, os
       arquivos instalados são removidos.

Um modelo por cenário (decisão 0004, RN-M11-v2)
    Cada cenário de :mod:`src.ml.cenarios` tem os próprios ``modelos/<subpasta>``
    e ``artefatos_ml/<subpasta>``. O estrangeiro (IBM AML) fica na raiz das duas
    pastas; o brasileiro, em ``brasil/``. ``garantir_modelo`` cuida de um cenário
    (o estrangeiro, se nenhum for pedido) e ``garantir_modelos`` de todos os que
    têm modelo neste servidor. As regras acima valem para cada um, com o próprio
    manifesto e o próprio SHA-256: um modelo treinado nesta máquina para um cenário
    é mantido, e a falha de um cenário não mexe no outro. Fora do estrangeiro, um
    modelo instalado sem manifesto em ``modelos/`` é tratado como modelo próprio.

Segurança
    Arquivos ``joblib`` executam código ao serem carregados. Por isso nada é
    carregado antes de o SHA-256 bater com o manifesto versionado, e o download
    só usa o endereço do manifesto (ou o da variável, definida por quem roda).

Uso
    python -m src.ml.provisionamento                 # instala/verifica (baixa se preciso)
    python -m src.ml.provisionamento --sem-download  # só usa o que está no disco
    python -m src.ml.provisionamento --preparar-distribuicao [--cenario brasil]
        # (mantenedores) copia o modelo do cenário de artefatos_ml/ para modelos/,
        # sem caminhos da máquina nos metadados, e regrava o manifesto dele
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import ntpath
import os
import re
import shutil
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Union

from src.ml import cenarios as cn
from src.ml.cenarios import NOME_MANIFESTO, NOME_METADADOS, NOME_MODELO, PASTA_ATIVA, PASTA_DISTRIBUIDA

RAIZ = Path(__file__).resolve().parents[2]
VAR_URL = "NODEWATCH_MODELO_URL"
URL_PADRAO = "https://raw.githubusercontent.com/NodeWatch-Team/NodeWatch/main/modelos/modelo_unificado.joblib"
# Endereço de download e variável que o substitui, por cenário.
VARS_URL = {cn.ESTRANGEIRO: VAR_URL, cn.BRASIL: "NODEWATCH_MODELO_URL_BRASIL"}
URLS_PADRAO = {
    cn.ESTRANGEIRO: URL_PADRAO,
    cn.BRASIL: "https://raw.githubusercontent.com/NodeWatch-Team/NodeWatch/main/modelos/brasil/modelo_unificado.joblib",
}
TEMPO_LIMITE_S = 60
# compatibilidade: scikit-learn tem de ser igual; as demais, mesma versão principal
EXATAS = ("scikit-learn",)
MESMA_PRINCIPAL = ("numpy", "pandas", "joblib")
_MODULO = {"scikit-learn": "sklearn", "numpy": "numpy", "pandas": "pandas", "joblib": "joblib"}

_ultimos_erros: Dict[str, "ErroModelo"] = {}


class ErroModelo(RuntimeError):
    """Falha ao preparar o modelo, com a causa e o que fazer (mostradas ao usuário)."""

    def __init__(self, causa: str, acao: str):
        super().__init__(causa)
        self.causa, self.acao = causa, acao

    def __str__(self) -> str:
        return self.causa


def ultimo_erro(cenario: str = cn.PADRAO) -> Optional[ErroModelo]:
    """Erro da última tentativa de preparo do cenário neste processo (None se deu certo ou não houve)."""
    return _ultimos_erros.get(cenario)


def _rel(pasta: Path, raiz: Path) -> str:
    """Caminho da pasta relativo à raiz, para as mensagens (``modelos`` ou ``modelos/brasil``)."""
    try:
        return Path(pasta).relative_to(raiz).as_posix()
    except ValueError:
        return Path(pasta).name


def sha256(caminho: Path) -> str:
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def ler_manifesto(raiz: Path, cenario: str = cn.PADRAO) -> Dict[str, Any]:
    pasta = cn.pasta_distribuida(raiz, cenario)
    rel = _rel(pasta, Path(raiz))
    caminho = pasta / NOME_MANIFESTO
    try:
        return json.loads(caminho.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ErroModelo(f"{rel}/{NOME_MANIFESTO} não encontrado: a cópia do repositório está incompleta.",
                         f"Baixe o repositório de novo (git clone) ou restaure a pasta {rel}/.") from None
    except ValueError as exc:
        raise ErroModelo(f"{rel}/{NOME_MANIFESTO} ilegível ({exc}).",
                         f"Restaure o arquivo do repositório: git checkout -- {rel}/") from None


def verificar_dependencias(manifesto: Dict[str, Any]) -> Dict[str, str]:
    """Versões instaladas; ErroModelo se faltar biblioteca ou a versão não for compatível."""
    esperado = manifesto.get("dependencias") or {}
    instaladas: Dict[str, str] = {}
    faltando: List[str] = []
    for nome, modulo in _MODULO.items():
        try:
            instaladas[nome] = importlib.import_module(modulo).__version__
        except ImportError:
            faltando.append(nome)
    if faltando:
        raise ErroModelo("Bibliotecas de ML ausentes: " + ", ".join(faltando) + ".",
                         "Instale as dependências no ambiente do projeto: "
                         "python -m pip install -r requirements.txt -r requirements-ml.txt")
    problemas = []
    for nome in EXATAS:
        if nome in esperado and instaladas[nome] != esperado[nome]:
            problemas.append(f"{nome} {instaladas[nome]} (o modelo foi salvo com {esperado[nome]})")
    for nome in MESMA_PRINCIPAL:
        if nome in esperado and instaladas[nome].split(".")[0] != str(esperado[nome]).split(".")[0]:
            problemas.append(f"{nome} {instaladas[nome]} (o modelo foi salvo com {esperado[nome]})")
    if problemas:
        raise ErroModelo("Versões incompatíveis com o modelo distribuído: " + "; ".join(problemas) + ".",
                         "Instale as versões fixadas: python -m pip install -r requirements-ml.txt "
                         "(de preferência num .venv novo, com Python 3.14).")
    return instaladas


def _parece_lfs(caminho: Path) -> bool:
    try:
        with open(caminho, "rb") as f:
            return f.read(48).startswith(b"version https://git-lfs")
    except OSError:
        return False


def baixar(url: str, destino: Path, sha_esperado: str, tamanho: Optional[int],
           avisar: Callable[[str], None] = print, rel_destino: str = PASTA_DISTRIBUIDA) -> None:
    """Baixa para um temporário, confere tamanho e SHA-256 e só então troca o destino."""
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    temp = destino.with_name(destino.name + ".baixando")
    avisar(f"Baixando o modelo de {url} ...")
    try:
        with urllib.request.urlopen(url, timeout=TEMPO_LIMITE_S) as resp, open(temp, "wb") as f:
            total = tamanho or int(resp.headers.get("Content-Length") or 0)
            lidos, proximo = 0, 0.1
            while True:
                bloco = resp.read(1 << 20)
                if not bloco:
                    break
                lidos += len(bloco)
                if tamanho and lidos > tamanho * 1.01:
                    raise ErroModelo(f"O arquivo baixado passou do tamanho esperado ({tamanho} bytes).",
                                     "Confira o endereço em NODEWATCH_MODELO_URL ou no manifesto.")
                f.write(bloco)
                if total and lidos / total >= proximo:
                    avisar(f"  {min(100, int(100 * lidos / total))}% ({lidos / 1e6:.1f} de {total / 1e6:.1f} MB)")
                    proximo += 0.1
        obtido = sha256(temp)
        if obtido != sha_esperado:
            raise ErroModelo(f"O arquivo baixado não confere (SHA-256 {obtido[:12]}…, esperado {sha_esperado[:12]}…).",
                             "Tente de novo; se repetir, o endereço não serve a versão deste repositório.")
        os.replace(temp, destino)
    except ErroModelo:
        raise
    except (urllib.error.URLError, OSError, TimeoutError, ValueError) as exc:
        motivo = getattr(exc, "reason", None) or exc
        raise ErroModelo(f"Falha ao baixar o modelo de {url}: {motivo}.",
                         "Confira a conexão com a internet e rode de novo: python -m src.ml.provisionamento. "
                         f"Sem internet: copie {NOME_MODELO} do repositório para a pasta {rel_destino}/.") from None
    finally:
        if temp.exists():
            temp.unlink()


def _copiar_atomico(origem: Path, destino: Path) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    temp = destino.with_name(destino.name + ".instalando")
    try:
        shutil.copyfile(origem, temp)
        os.replace(temp, destino)
    finally:
        if temp.exists():
            temp.unlink()


def validar(pasta: Path, manifesto: Optional[Dict[str, Any]] = None, rel_ativa: str = PASTA_ATIVA,
            rel_dist: str = PASTA_DISTRIBUIDA) -> Dict[str, Any]:
    """Carrega o modelo e faz uma previsão de teste; ErroModelo se algo não servir ao painel."""
    import numpy as np
    import pandas as pd

    from src.ml.modelos import CabecaClassificacao, ModeloUnificado
    from src.ml.preparacao import REPRESENTACOES
    try:
        modelo = ModeloUnificado.carregar(pasta)
    except Exception as exc:  # joblib/pickle podem levantar vários tipos
        raise ErroModelo(f"O modelo em {rel_ativa}/{NOME_MODELO} não pôde ser carregado ({type(exc).__name__}: {exc}).",
                         f"Se ele foi treinado nesta máquina, treine de novo (python -m src.treino.cli treinar --tarefa lavagem); "
                         f"para voltar ao modelo distribuído, renomeie ou apague {rel_ativa}/{NOME_MODELO} "
                         "e rode python -m src.ml.provisionamento.") from None
    cab = modelo.cabecas.get("lavagem")
    if not isinstance(cab, CabecaClassificacao) or "financeiro" not in modelo.codificadores:
        raise ErroModelo("O modelo não tem a cabeça 'lavagem' e o preparador 'financeiro' que o painel usa.",
                         f"Use o modelo distribuído: renomeie {rel_ativa}/{NOME_MODELO} e rode python -m src.ml.provisionamento.")
    prep = modelo.codificadores["financeiro"]
    if list(prep.colunas) != list(cab.colunas_entrada):
        raise ErroModelo("As colunas do preparador e do modelo de lavagem não coincidem.",
                         "Treine de novo pela CLI ou volte ao modelo distribuído.")
    if prep.representacao not in REPRESENTACOES:
        raise ErroModelo(f"O preparador do modelo usa uma representação de atributos desconhecida ({prep.representacao}).",
                         f"Atualize o NodeWatch ou volte ao modelo distribuído: renomeie {rel_ativa}/{NOME_MODELO} "
                         "e rode python -m src.ml.provisionamento.")
    esperado = (manifesto or {}).get("lavagem", {})
    if esperado.get("colunas") and esperado.get("versao") == cab.metadados.get("versao") \
            and len(cab.colunas_entrada) != esperado["colunas"]:
        raise ErroModelo("O modelo tem colunas diferentes das registradas no manifesto.",
                         f"Restaure a pasta {rel_dist}/.")
    X = pd.DataFrame(np.zeros((4, len(cab.colunas_entrada)), dtype=np.float32), columns=cab.colunas_entrada)
    try:
        p = cab.probabilidades(X)
    except Exception as exc:
        raise ErroModelo(f"A previsão de teste falhou ({type(exc).__name__}: {exc}).",
                         "Confira as versões com python -m pip install -r requirements-ml.txt.") from None
    if p.shape != (4, len(cab.classes)) or not np.all(np.isfinite(p)) or p.min() < 0 or p.max() > 1:
        raise ErroModelo("A previsão de teste devolveu valores fora de [0, 1].", "Restaure o modelo distribuído.")
    return {"versao": cab.metadados.get("versao"), "colunas": len(cab.colunas_entrada),
            "limiar_alerta": float(cab.limiar_alerta), "representacao": prep.representacao,
            "formatos_vistos": prep.formatos_vistos}


def garantir_modelo(raiz: Path = RAIZ, baixar_se_preciso: bool = True,
                    avisar: Callable[[str], None] = print, cenario: str = cn.PADRAO) -> Dict[str, Any]:
    """Deixa o modelo do cenário íntegro, compatível e validado em ``artefatos_ml/``. Ver o docstring do módulo."""
    raiz = Path(raiz)
    try:
        resultado = _garantir(raiz, baixar_se_preciso, avisar, cenario)
        _ultimos_erros.pop(cenario, None)
        return {"cenario": cenario, **resultado}
    except ErroModelo as exc:
        _ultimos_erros[cenario] = exc
        raise


def garantir_modelos(raiz: Path = RAIZ, baixar_se_preciso: bool = True,
                     avisar: Callable[[str], None] = print) -> Dict[str, Union[Dict[str, Any], ErroModelo]]:
    """:func:`garantir_modelo` para cada cenário com modelo neste servidor; a falha de um não para os outros."""
    saida: Dict[str, Union[Dict[str, Any], ErroModelo]] = {}
    for cid in cn.presentes(raiz):
        try:
            saida[cid] = garantir_modelo(raiz, baixar_se_preciso, avisar, cid)
        except ErroModelo as exc:
            saida[cid] = exc
    return saida


def _garantir(raiz: Path, baixar_se_preciso: bool, avisar: Callable[[str], None], cenario: str) -> Dict[str, Any]:
    ativa, dist = cn.pasta_ativa(raiz, cenario), cn.pasta_distribuida(raiz, cenario)
    rel_ativa, rel_dist = _rel(ativa, raiz), _rel(dist, raiz)
    alvo = ativa / NOME_MODELO
    if cenario != cn.PADRAO and not (dist / NOME_MANIFESTO).is_file() and alvo.is_file():
        manifesto: Dict[str, Any] = {}  # modelo do cenário treinado nesta máquina, sem versão distribuída
    else:
        manifesto = ler_manifesto(raiz, cenario)
    versoes = verificar_dependencias(manifesto)
    sha_dist = manifesto.get("sha256")

    atualizar = False
    if alvo.is_file():
        sha_ativo = sha256(alvo)
        # Cópia de uma versão distribuída anterior: é trocada sem ser carregada (o pickle antigo pode
        # depender de classes que não existem mais no código).
        atualizar = sha_ativo != sha_dist and sha_ativo in (manifesto.get("sha256_anteriores") or [])
        if not atualizar:
            origem = "ja_instalado" if sha_ativo == sha_dist else "local_proprio"
            if origem == "local_proprio":
                avisar(f"Modelo próprio desta máquina em {rel_ativa}/ (diferente do distribuído): mantido, só validado.")
            info = validar(ativa, manifesto, rel_ativa, rel_dist)
            return {"origem": origem, "sha256": sha_ativo, "dependencias": versoes, **info}
        avisar(f"Versão anterior do modelo distribuído em {rel_ativa}/: será substituída pela versão atual.")

    fonte = dist / NOME_MODELO
    origem = "atualizado" if atualizar else "copiado"
    if not fonte.is_file() or _parece_lfs(fonte) or sha256(fonte) != sha_dist:
        motivo = ("não existe" if not fonte.is_file() else "é um ponteiro do Git LFS" if _parece_lfs(fonte)
                  else "não confere com o SHA-256 do manifesto")
        if not baixar_se_preciso:
            raise ErroModelo(f"{rel_dist}/{NOME_MODELO} {motivo}.",
                             "Rode python -m src.ml.provisionamento (com internet) para baixar o modelo, "
                             f"ou restaure o arquivo: git checkout -- {rel_dist}/")
        avisar(f"{rel_dist}/{NOME_MODELO} {motivo}; baixando a versão do manifesto.")
        url = (os.environ.get(VARS_URL.get(cenario, VAR_URL)) or (manifesto.get("download") or {}).get("url")
               or URLS_PADRAO.get(cenario, URL_PADRAO))
        baixar(url, fonte, sha_dist, manifesto.get("bytes"), avisar, rel_dist)
        origem = "atualizado" if atualizar else "baixado"

    instalados = []
    try:
        _copiar_atomico(fonte, alvo)
        instalados.append(alvo)
        meta_fonte = dist / NOME_METADADOS
        if meta_fonte.is_file():
            _copiar_atomico(meta_fonte, ativa / NOME_METADADOS)
            instalados.append(ativa / NOME_METADADOS)
        info = validar(ativa, manifesto, rel_ativa, rel_dist)
    except BaseException:
        for arq in instalados:  # nada pela metade: sem modelo validado, nada fica instalado
            try:
                arq.unlink()
            except OSError:
                pass
        raise
    avisar(f"Modelo instalado em {rel_ativa}/ ({'baixado' if origem == 'baixado' else f'cópia de {rel_dist}/'}).")
    return {"origem": origem, "sha256": sha_dist, "dependencias": versoes, **info}


# ---------------------------------------------------------------------------
# Mantenedores: preparar a distribuição a partir de um modelo treinado
# ---------------------------------------------------------------------------
_ABSOLUTO = re.compile(r"^([A-Za-z]:[\\/]|/)")


def _sem_caminhos(o: Any) -> None:
    """Troca caminhos absolutos da máquina por só o nome do arquivo (metadados; não muda previsões)."""
    if isinstance(o, dict):
        for k, v in list(o.items()):
            if isinstance(v, str) and _ABSOLUTO.match(v):
                o[k] = ntpath.basename(v.replace("/", "\\"))
            else:
                _sem_caminhos(v)
    elif isinstance(o, list):
        for v in o:
            _sem_caminhos(v)


# Origem dos dados de treino e licença, por cenário (vão para o manifesto).
_DADOS_DE_TREINO = {
    cn.ESTRANGEIRO: {
        "dados_de_treino": {
            "nome": "IBM Transactions for Anti Money Laundering (AML) — HI-Small (sintético)",
            "arquivo": "HI-Small_Trans.zip",
            "fonte": "https://www.kaggle.com/datasets/ealtman2019/ibm-transactions-for-anti-money-laundering-aml",
            "licenca": "CDLA-Sharing-1.0 (https://cdla.dev/sharing-1-0/)",
        },
        "licenca_do_modelo": ("O modelo é um resultado (Results) do uso computacional dos dados; a CDLA-Sharing-1.0, "
                              "seção 3.5, não impõe obrigações ou restrições aos Results."),
    },
    cn.BRASIL: {
        "dados_de_treino": {
            "nome": "Mundos do gerador brasileiro da equipe NodeWatch (sintético)",
            "fonte": "pesquisa/gerador_brasil (versão e mundos nos metadados do modelo)",
            "licenca": "dados gerados pela própria equipe, sem dados de terceiros",
        },
        "licenca_do_modelo": "Os dados de treino foram gerados pela própria equipe; não há licença de terceiros.",
    },
}


def preparar_distribuicao(raiz: Path = RAIZ, url: Optional[str] = None, anteriores: Sequence[str] = (),
                          cenario: str = cn.PADRAO) -> Dict[str, Any]:
    """Copia o modelo do cenário de ``artefatos_ml/`` para ``modelos/`` (sem caminhos locais) e grava o manifesto.

    ``anteriores``: SHA-256 de versões distribuídas antes desta. Instalações com uma delas em
    ``artefatos_ml/`` são atualizadas por :func:`garantir_modelo` em vez de tratadas como modelo próprio.
    """
    import joblib

    from src.ml.modelos import ModeloUnificado, versoes
    raiz = Path(raiz)
    url = url or URLS_PADRAO.get(cenario, URL_PADRAO)
    ativa = cn.pasta_ativa(raiz, cenario)
    modelo = ModeloUnificado.carregar(ativa)
    _sem_caminhos(modelo.metadados)
    for cab in modelo.cabecas.values():
        for attr in ("metadados", "requisitos"):
            if isinstance(getattr(cab, attr, None), (dict, list)):
                _sem_caminhos(getattr(cab, attr))
    dist = cn.pasta_distribuida(raiz, cenario)
    dist.mkdir(parents=True, exist_ok=True)
    joblib.dump(modelo, dist / NOME_MODELO, compress=3)
    meta = json.loads((ativa / NOME_METADADOS).read_text(encoding="utf-8"))
    _sem_caminhos(meta)
    (dist / NOME_METADADOS).write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")
    lav = modelo.cabeca("lavagem")
    prep = modelo.codificadores["financeiro"]
    md = lav.metadados or {}
    salvas = modelo.metadados.get("versoes") or versoes()
    sha_novo = sha256(dist / NOME_MODELO)
    manifesto = {
        "formato_manifesto": 1,
        "cenario": cenario,
        "artefato": NOME_MODELO,
        "sha256": sha_novo,
        "sha256_anteriores": [s for s in dict.fromkeys(anteriores) if s and s != sha_novo],
        "bytes": (dist / NOME_MODELO).stat().st_size,
        "metadados": NOME_METADADOS,
        "sha256_metadados": sha256(dist / NOME_METADADOS),
        "salvo_em": modelo.metadados.get("salvo_em"),
        "preparado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "lavagem": {"versao": md.get("versao"), "familia": lav.familia, "params": lav.params,
                    "colunas": len(lav.colunas_entrada), "limiar_alerta": lav.limiar_alerta,
                    "representacao": prep.representacao,
                    "treinado_ate": md.get("treinado_ate"), "sha256_dados_treino": md.get("sha256")},
        "formatos_vistos": prep.formatos_vistos,
        "outras_cabecas": {n: getattr(c, "status", "") for n, c in modelo.cabecas.items() if n != "lavagem"},
        "dependencias": {k: salvas[k] for k in ("python", "scikit-learn", "numpy", "pandas", "joblib") if k in salvas},
        "politica_compatibilidade": "scikit-learn igual; numpy, pandas e joblib na mesma versão principal",
        **_DADOS_DE_TREINO.get(cenario, {}),
        "download": {"url": url},
    }
    (dist / NOME_MANIFESTO).write_text(json.dumps(manifesto, ensure_ascii=False, indent=2) + "\n",
                                       encoding="utf-8", newline="\n")
    return manifesto


def _rotulo(cid: str, com_cenario: bool) -> str:
    if not com_cenario:
        return ""
    return f" (cenário {cn.CENARIOS[cid].nome if cid in cn.CENARIOS else cid})"


def _linhas(resultado: Dict[str, Any], com_cenario: bool = False) -> List[str]:
    origem = {"ja_instalado": "já instalado", "copiado": "instalado agora a partir de modelos/",
              "atualizado": "versão anterior substituída pela atual",
              "baixado": "baixado e instalado agora", "local_proprio": "modelo próprio desta máquina"}[resultado["origem"]]
    rotulo = _rotulo(resultado.get("cenario", cn.PADRAO), com_cenario)
    return [f"[OK] Modelo de ML pronto{rotulo}: {resultado['versao']} ({origem}); "
            f"{resultado['colunas']} atributos; limiar de alerta {resultado['limiar_alerta']:.4f}.",
            "     Bibliotecas: " + ", ".join(f"{k} {v}" for k, v in resultado["dependencias"].items())]


def linhas_de_todos(resultados: Dict[str, Union[Dict[str, Any], ErroModelo]],
                    com_cenario: Optional[bool] = None) -> List[str]:
    """Texto de :func:`garantir_modelos` para o terminal: uma linha de OK ou de erro por cenário.

    Só com o modelo estrangeiro, o texto é o mesmo de antes da decisão 0004, sem o nome do cenário."""
    if com_cenario is None:
        com_cenario = list(resultados) != [cn.PADRAO]
    saida: List[str] = []
    for cid, r in resultados.items():
        if isinstance(r, ErroModelo):
            saida += [f"[ERRO] Modelo de ML{_rotulo(cid, com_cenario)} indisponível: {r.causa}",
                      f"       O que fazer: {r.acao}"]
        else:
            saida += _linhas(r, com_cenario)
    return saida


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m src.ml.provisionamento", description=__doc__.split("\n\n")[0],
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--sem-download", action="store_true", help="não baixar; só usar o que está no disco")
    p.add_argument("--preparar-distribuicao", action="store_true",
                   help="(mantenedores) copiar o modelo de artefatos_ml/ para modelos/ e regravar o manifesto")
    p.add_argument("--cenario", choices=sorted(cn.CENARIOS), default=cn.PADRAO,
                   help="cenário do modelo em --preparar-distribuicao (padrão: estrangeiro)")
    a = p.parse_args(argv)
    if a.preparar_distribuicao:
        existe = (cn.pasta_distribuida(RAIZ, a.cenario) / NOME_MANIFESTO).is_file()
        m = ler_manifesto(RAIZ, a.cenario) if existe else {}
        novo = preparar_distribuicao(RAIZ, (m.get("download") or {}).get("url"),
                                     [*(m.get("sha256_anteriores") or []), m.get("sha256")], a.cenario)
        print(f"Distribuição preparada (cenário {a.cenario}): {novo['lavagem']['versao']}, SHA-256 {novo['sha256']}, "
              f"{novo['bytes']} bytes.")
        return 0
    resultados = garantir_modelos(RAIZ, not a.sem_download)
    com_cenario = list(resultados) != [cn.PADRAO]
    for cid, r in resultados.items():
        destino = sys.stderr if isinstance(r, ErroModelo) else sys.stdout
        for linha in linhas_de_todos({cid: r}, com_cenario):
            print(linha, file=destino)
    return 1 if any(isinstance(r, ErroModelo) for r in resultados.values()) else 0


if __name__ == "__main__":
    if str(RAIZ) not in sys.path:
        sys.path.insert(0, str(RAIZ))
    sys.exit(main())
