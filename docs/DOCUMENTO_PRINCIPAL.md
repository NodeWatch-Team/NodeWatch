# NodeWatch — Documento principal do sistema

Referência única do que o NodeWatch é, como está construído e quais regras cumpre: mapa, fluxos, estrutura de
pastas e regras de negócio. Os fatos saem do código e foram conferidos no diagnóstico de 07/12/2026
([`ESTADO_DE_FUNCIONAMENTO.md`](projeto/ESTADO_DE_FUNCIONAMENTO.md)).

**Versão 1.0, de 07/12/2026.**

| quero… | onde |
|---|---|
| aprender passo a passo, com tutorial | [manual `COMO_FUNCIONA_O_NODEWATCH.md`](guias/COMO_FUNCIONA_O_NODEWATCH.md): é didático; este documento é a referência |
| um resumo curto para dar contexto a alguém (ou a um chat) | [`projeto/CONTEXTO.md`](projeto/CONTEXTO.md) |
| saber o que funciona hoje | [`projeto/ESTADO_DE_FUNCIONAMENTO.md`](projeto/ESTADO_DE_FUNCIONAMENTO.md) |
| propor uma mudança | [`projeto/ESCOPO_E_DIRETRIZES.md`](projeto/ESCOPO_E_DIRETRIZES.md), seção 4 |
| ver o material das disciplinas | [`academico/`](academico/README.md), separado deste documento |

**Como manter.** Uma mudança no código atualiza a seção afetada no mesmo commit (o mapa de impacto está em
`ESCOPO_E_DIRETRIZES.md`, seção 5). Mudança numa regra da seção 9 exige antes uma decisão em
[`decisoes/`](decisoes/README.md) e entra como nota datada no topo daquela seção.

## Sumário

1. [Identificação](#1-identificação)
2. [Escopo](#2-escopo)
3. [Arquitetura](#3-arquitetura)
4. [Fluxos](#4-fluxos)
5. [Telas](#5-telas)
6. [API](#6-api)
7. [Dados e persistência](#7-dados-e-persistência)
8. [Modelo e score](#8-modelo-e-score)
9. [Regras de negócio](#9-regras-de-negócio)
10. [Estrutura de pastas](#10-estrutura-de-pastas)
11. [Configuração](#11-configuração)
12. [Segurança e privacidade](#12-segurança-e-privacidade)
13. [Estado e próximos passos](#13-estado-e-próximos-passos)
14. [Glossário](#14-glossário)

---

## 1. Identificação

| | |
|---|---|
| **O que é** | Painel local de **priorização de investigações de lavagem de dinheiro**. Lê um arquivo de transações, pontua cada uma com um modelo de Machine Learning e entrega uma fila: score de 0 a 1000, alertas com motivos verificáveis, contas que concentram alertas e o grafo da conta em foco. |
| **O que não é** | Não bloqueia, não aprova, não paga e não confirma crime. Não detecta fraude em geral. O score é ordem de prioridade, não probabilidade. |
| **Para quem** | A pessoa analista de prevenção à lavagem de dinheiro, que decide o que investigar primeiro. |
| **Situação** | Protótipo acadêmico, local (uma estação, `127.0.0.1`), treinado e avaliado em dados **sintéticos**: o IBM AML HI-Small e, no cenário brasileiro, mundos do gerador da equipe. |
| **Modelos em uso** | Um por cenário ([decisão 0004](decisoes/0004-um-modelo-por-cenario.md)), os dois Random Forest (scikit-learn 1.9.1, 100 árvores). No cenário estrangeiro, `lavagem-20261102T083253Z`: 49 atributos, limiar de alerta 0,0910 (= score 701). No cenário brasileiro, desde 09/12/2026, `lavagem-brasil-20261209T220530Z`: 34 atributos, limiar de alerta 0,2444 (= score 701). Cada análise usa o modelo do cenário dos formatos de pagamento do arquivo (RN-M13). |
| **Versão do sistema** | `1.0.1`. O que mudou em cada versão, desde a de Teoria dos Grafos: [`CHANGELOG.md`](../CHANGELOG.md). A versão do modelo é outra coisa e só muda com um novo treino. |
| **Tecnologia** | Python 3.12 ou mais novo (testado no 3.14 e no 3.15, que o CI também roda), Flask, SQLite, React 18 vendorizado sem build, scikit-learn. |
| **Equipe** | Caio Winkler Marangoni, Guilherme Lombardi, Ryan dos Santos Veloso e Guilherme Libório Camargo. Orientação: Profa. Dra. Andrea Ono Sakai. |
| **Trajetória** | Teoria dos Grafos (Grupo 4, 1º sem/2026) → Linguagens Formais e Autômatos (Grupo 1, 2º sem/2026; o autômato foi descartado e o ML foi a entrega) → próximo semestre → TCC. Detalhes em [`academico/`](academico/README.md). |
| **Licença e dados** | Código MIT. Dados de treino: IBM Transactions for Anti Money Laundering (CDLA-Sharing-1.0), fora do repositório. |

## 2. Escopo

> **Missão:** ajudar a pessoa analista a decidir o que investigar primeiro e a verificar o caso, com sinais
> conferíveis e sem nunca decidir por ela.

| dentro do escopo | fora do escopo (só entra com decisão registrada) |
|---|---|
| Ler, validar e recusar com explicação os dois formatos de transações | Bloquear, aprovar, recusar ou pagar; integração bancária |
| Atributos só com o passado, inferência com o modelo distribuído, score 0–1000, faixas, motivos | Afirmar fraude, crime ou "lavagem confirmada" |
| Recorte de filtros, visão geral, contas prioritárias, tabela, detalhe, grafo da conta em foco | Treinar ou reajustar o modelo pela tela ou pela API |
| Pipeline em etapas, sessão da aba, cancelamento, resultado parcial, histórico | Rótulo ou tipologias como entrada do modelo |
| Desempenho, logs sem dados sensíveis, métricas oficiais | DFS, Kosaraju ou centralidade no score ou no painel (decisão 0001) |
| Assistente local; Sentinel AI opcional, com autorização | Score por conta; explicação inventada para o modelo |
| Treino, avaliação e previsão offline pela linha de comando | Servidor em rede, multiusuário, produção |
| Pesquisa em `pesquisa/` sem mexer no modelo distribuído | Telemetria de rede (removida em 17/11/2026) |

Escopo completo, diretrizes D1 a D10 e o filtro para propostas: [`ESCOPO_E_DIRETRIZES.md`](projeto/ESCOPO_E_DIRETRIZES.md).

## 3. Arquitetura

```mermaid
flowchart TB
    UI["Navegador · painel do analista<br/>interface/painel.html · React 18 sem build"]
    subgraph SRV["Servidor Flask local · src/servidor.py · 127.0.0.1:5000"]
        direction TB
        SEG["seguranca_local<br/>host local e mesma origem"] --> API["API /api/painel<br/>src/painel/api.py"]
        subgraph PAINEL["src/painel"]
            direction LR
            SES["sessoes<br/>pulso 15 s · TTL 150 s"]
            DS["datasets<br/>envio e validação"]
            PIP["pipeline<br/>5 etapas"]
            ARM["armazenamento<br/>recorte, contas, grafo"]
            ASS["assistente<br/>modo local"]
            OPS["sistema<br/>desempenho e logs"]
        end
        API --> PAINEL
    end
    subgraph ML["Núcleo de ML · src/ml"]
        direction LR
        PREP["preparacao + incremental<br/>49 atributos point-in-time<br/>(34 no modelo brasileiro)"] --> MOD["modelos + previsao<br/>Random Forest"]
        PROV["provisionamento<br/>confere SHA-256"]
    end
    subgraph DISCO["artefatos_ml/ · disco local, fora do Git"]
        direction LR
        ART[("modelo instalado")]
        DSD[("painel/datasets/&lt;id&gt;")]
        AN[("painel/analises/&lt;id&gt;<br/>resultados.sqlite + manifesto.json")]
        LOG[("painel/logs/*.jsonl")]
    end
    DIST[("modelos/<br/>modelo distribuído + manifesto")]
    TREINO["src/treino · CLI offline<br/>HI-Small → modelo"]
    SEN["src/sentinel_ia.py"]
    EXT["Gemini ou Anthropic<br/>opcional: chave + autorização"]

    UI <-->|JSON| SEG
    PIP --> PREP
    PIP --> AN
    ARM --> AN
    DS --> DSD
    OPS --> LOG
    ASS -. contexto verificado .-> SEN -.-> EXT
    TREINO -.-> DIST
    DIST --> PROV --> ART --> MOD
```

| componente | arquivos | responsabilidade |
|---|---|---|
| Servidor | `src/servidor.py`, `src/seguranca_local.py` | Sobe o Flask, serve o painel em `/`, `/assets` e `/health`, aplica o acesso só local, instala o modelo ao iniciar |
| API do painel | `src/painel/api.py` | As 24 rotas de `/api/painel` (seção 6) |
| Sessão | `src/painel/sessoes.py` | Sessão da aba: pulso a cada 15 s, expira sem pulso por 150 s |
| Datasets | `src/painel/datasets.py` | Envio sem limite de tamanho, catálogo (10 enviados + pastas do servidor), validação em blocos |
| Pipeline | `src/painel/pipeline.py` | Uma análise por vez, em 5 etapas, com progresso, cancelamento e manifesto |
| Armazenamento | `src/painel/armazenamento.py` | SQLite por análise: filtros, paginação, contas prioritárias, grafo e sequências |
| Score | `src/painel/score.py` | Conversão do valor bruto para 0–1000 e faixas |
| Assistente | `src/painel/assistente.py`, `contexto_sentinel.py`, `src/sentinel_ia.py` | Modo local; contexto verificado e chamada ao provedor externo |
| Operação | `src/painel/sistema.py` | CPU, RAM, latências, vazão e logs sem dados sensíveis |
| ML | `src/ml/` | Formatos, ingestão, atributos (lote e incremental), modelo, previsão e provisionamento |
| Treino | `src/treino/` | Auditoria, treino, avaliação, previsão, relatório (`python -m src.treino.cli`) |
| Interface | `interface/painel.html`, `interface/assets/` | Painel em React 18 vendorizado: app, base, seções, grafo, log e CSS |

## 4. Fluxos

### 4.1 Uma análise, do arquivo à investigação

```mermaid
flowchart TD
    A["Analista envia CSV ou ZIP<br/>(ou escolhe um dataset do servidor)"] --> B["Validar<br/>(ação explícita)"]
    B --> C{"Alguma linha válida?"}
    C -- não --> X["Dataset inválido<br/>problemas com coluna, linha de exemplo e como corrigir"]
    C -- sim --> D["Válido ou válido com recusas<br/>linhas inválidas ficam fora e são contadas"]
    D --> E["Analisar<br/>(ação explícita; uma análise por vez)"]
    E --> F["1. Leitura e validação do arquivo"]
    F --> G["2. Ordenação cronológica e IDs de exibição"]
    G --> H["3. Escolha do modelo pelos formatos do arquivo (RN-M13);<br/>atributos, inferência e gravação<br/>em blocos de 20 mil, só com o passado de cada conta"]
    H --> I["4. Índices e contagens gerais"]
    I --> J["5. Gravação do manifesto"]
    J --> K[("resultados.sqlite + manifesto.json")]
    K --> L["Visão geral · Investigação · Transações · Detalhes"]
    L --> M["Analista decide fora do sistema:<br/>arquivar, escalar ou comunicar"]
```

### 4.2 Estados de um dataset e de uma análise

```mermaid
stateDiagram-v2
    direction LR
    state "Dataset" as DS {
        [*] --> nao_validado: enviado ou achado no servidor
        nao_validado --> validando: Validar
        validando --> valido
        validando --> valido_com_recusas: há linhas recusadas
        validando --> invalido: nenhuma linha válida
        validando --> erro: falha de leitura
    }
```

```mermaid
stateDiagram-v2
    direction LR
    [*] --> em_andamento: Analisar (sessão ativa)
    em_andamento --> concluida: todas as válidas pontuadas
    em_andamento --> cancelada: pedido do analista
    em_andamento --> parcial: sessão expirou ou servidor reiniciou
    em_andamento --> erro: falha
    concluida --> [*]
    cancelada --> [*]
    parcial --> [*]
    erro --> [*]
```

Cancelada e parcial guardam o que já foi pontuado e dizem quanto (por exemplo, "20.005 de 200.000"). Nada é
retomado sozinho. Ficam guardadas as **20** análises mais recentes e os **10** datasets enviados mais recentes.

### 4.3 Sessão da aba

```mermaid
sequenceDiagram
    participant Aba as Aba do painel
    participant API as /api/painel
    Aba->>API: POST /sessao
    API-->>Aba: id da sessão (cabeçalho X-NodeWatch-Sessao)
    loop a cada 15 s
        Aba->>API: POST /sessao/pulso
    end
    Aba->>API: POST /analises (dataset)
    Note over API: a análise só avança enquanto a sessão que a iniciou está ativa
    alt aba fechada ou sem pulso por 150 s
        API-->>API: sessão expira e a análise para no próximo ponto seguro (parcial)
    else outra aba assume
        Aba->>API: POST /analises/<id>/assumir
    end
    Aba->>API: POST /sessao/encerrar (ao sair)
```

A sessão **controla o uso; não é autenticação** (RN-O03).

### 4.4 Assistente de dúvidas

```mermaid
flowchart LR
    P["Pergunta na tela<br/>(até 300 caracteres)"] --> Q{"Chave de API configurada<br/>e autorização marcada na aba?"}
    Q -- não --> L["Modo local<br/>glossário, ajuda e números gravados"]
    Q -- sim --> C["Contexto verificado<br/>manifesto, recorte, transação em foco, métricas oficiais"]
    C --> S["Sentinel AI<br/>Gemini (padrão) ou Anthropic"]
    S --> R["Resposta separando fatos, inferências e limites"]
    L --> R2["Resposta local"]
    P -. "pergunta conclusiva (houve fraude?)" .-> N["Resposta de limite: não conclui se houve fraude ou lavagem"]
```

No modo local, uma pergunta com mais de uma parte (separadas por "e", "?" ou ";") recebe uma resposta para cada
parte que tem base, na ordem da pergunta: "quantos alertas há e quais contas concentram mais?" traz a contagem e as
contas. Partes sem base são omitidas; se nenhuma tiver base, vale a resposta "não tenho base verificável".

### 4.5 Instalação e conferência do modelo

```mermaid
flowchart LR
    A["Servidor inicia ou<br/>python -m src.ml.provisionamento"] --> B{"artefatos_ml/ tem o modelo<br/>da versão do manifesto?"}
    B -- sim --> C["Confere SHA-256"]
    B -- não --> D["Copia de modelos/"]
    D --> C
    C -- confere --> E["Carrega e faz previsão de teste<br/>[OK] Modelo de ML pronto"]
    C -- não confere --> F["Baixa de URL_PADRAO (raw do GitHub)<br/>e confere de novo"]
    F -- falha --> G["Painel abre, mas novas análises ficam bloqueadas<br/>(motivo e ação na tela)"]
```

O fluxo vale para cada cenário presente ([decisão 0004](decisoes/0004-um-modelo-por-cenario.md)). O modelo do
cenário estrangeiro fica na raiz de `modelos/` e de `artefatos_ml/`. O do brasileiro fica em `brasil/` nas duas
pastas, com manifesto próprio e download por `NODEWATCH_MODELO_URL_BRASIL`. A falha de um não mexe no outro: só
ficam bloqueadas as análises que escolherem o modelo com erro. Desde 09/12/2026, `modelos/` tem os dois modelos, e a
mensagem de início traz uma linha para cada cenário.

### 4.6 Treino offline (fora do painel)

```mermaid
flowchart LR
    A["IBM AML HI-Small<br/>(fora do repositório)"] --> B["auditar"]
    B --> C["treinar<br/>treino 01–06/09/2022, negativos subamostrados"]
    C --> D["escolha do modelo e do limiar na validação<br/>07–08/09/2022"]
    D --> E["avaliar no teste, com o modelo congelado<br/>09–10/09/2022"]
    E --> F["--preparar-distribuicao<br/>modelos/ + manifesto com SHA-256"]
    F --> G["relatorio / documentar<br/>docs/ml/"]
```

Comandos: `python -m src.treino.cli {auditar,treinar,avaliar,prever,exemplos,tarefas,relatorio,documentar}`.
Protocolo e números: [`ml/README.md`](ml/README.md) e [`ml/RELATORIO_ML.md`](ml/RELATORIO_ML.md).

O modelo do cenário brasileiro ([decisão 0004](decisoes/0004-um-modelo-por-cenario.md)) segue o mesmo protocolo a partir dos mundos do gerador:
`treinar --cenario brasil` e `avaliar --cenario brasil`, com as pastas dos mundos em `[brasil]` do
`ml_config.local.toml`. Cada mundo é dividido no tempo (35 primeiros dias no treino, por padrão), a separação por
tentativa vale sempre, e o artefato vai para `artefatos_ml/brasil/`. A avaliação usa mundos que não entraram no
treino. Os mundos de confirmação (901 a 905 do gerador 0.3.0) nunca entram no treino.

### 4.7 Uma mudança no projeto

```mermaid
flowchart TD
    A["Ideia ou pedido"] --> B{"Filtro de escopo<br/>(ESCOPO_E_DIRETRIZES 4.1)"}
    B -- "A: manutenção" --> C["Código + teste + documentos do mapa de impacto"]
    B -- "B: evolução sem mudar regra" --> C
    B -- "C: muda uma regra" --> D["Decisão em docs/decisoes/"] --> C
    B -- "D: fora do escopo" --> E["Não entra; fica registrado no ROADMAP"]
    C --> F["pytest verde · DOCUMENTO_PRINCIPAL e ESTADO atualizados<br/>linha em Não lançado do CHANGELOG"]
```

## 5. Telas

O painel tem uma navegação lateral com cinco vistas, uma gaveta de operação e o assistente flutuante.

| vista | o que mostra | rotas principais |
|---|---|---|
| **Análise** | Envio e escolha de dataset, validação (formato reconhecido, período, linhas válidas e recusadas), botão Analisar, execução em 5 etapas com progresso, precisão e recall quando há rótulo, análises recentes | `/datasets`, `/datasets/<id>/validar`, `/analises`, `/analises/<id>`, `/analises/<id>/fluxo` |
| **Visão geral** | Leitura do recorte, totais, alertas, score mediano e máximo, faixas, contas prioritárias, formatos de pagamento | `/analises/<id>/visao` |
| **Investigação** | Contas prioritárias e grafo da conta em foco: saltos (até 3), disposições, agrupamento, valores, ordem no tempo, caminho até o foco | `/analises/<id>/grafo` |
| **Transações** | Tabela paginada (25 a 200 linhas) com ordenação, colunas opcionais e detalhe da transação (valor bruto, score, faixa, motivos, origem e destino) | `/analises/<id>/transacoes`, `/transacoes/<id_exibicao>` |
| **Detalhes** | Score e metodologia (como ler, faixas, conversão, limites, indicadores) e Legenda (cores, estados, tabela, sessão, símbolos do grafo) | `/estado` |
| Operação (gaveta) | RAM e CPU a cada 3 s, latências por operação, vazão, logs do sistema e de ML, métricas oficiais | `/operacao/desempenho`, `/operacao/logs`, `/operacao/metricas` |
| Assistente (flutuante) | Pergunta, sugestões, modo simples ou técnico, o que vai junto com a pergunta, autorização do Sentinel AI | `/assistente`, `/assistente/verificar` |

Os filtros (período, moeda, valor mínimo, bancos, conta, score, alerta) formam **um único recorte** para todas as
vistas. O valor mínimo padrão é 1. Guia completo das telas: [`guias/PAINEL_ANALISTA.md`](guias/PAINEL_ANALISTA.md).

## 6. API

Esta é a lista completa, conferida contra o servidor por `testes/documentacao/test_coerencia.py`. Todas as rotas
respondem JSON, menos `/` e `/assets`. As de `/api/painel` exigem host local e mesma origem
(RN-O01). Enviar, validar, analisar, cancelar, assumir e usar o Sentinel AI exigem a sessão ativa, no cabeçalho
`X-NodeWatch-Sessao` (RN-E02, RN-A02).

| método | rota | para que serve |
|---|---|---|
| GET | `/` | Painel do analista (`interface/painel.html`) |
| GET | `/assets/<arquivo>` | Arquivos estáticos do painel |
| GET | `/health` | Versão do NodeWatch (`version`) e situação do servidor e do Sentinel AI (provedor, modelo, se há chave) |
| GET | `/api/painel/estado` | Modelo do cenário estrangeiro (`modelo`), o modelo de cada cenário (`modelos`) e a regra de escolha (`escolha_do_modelo`), limiar, faixas, limites e situação do assistente |
| POST | `/api/painel/sessao` | Abre a sessão da aba |
| POST | `/api/painel/sessao/pulso` | Mantém a sessão viva (410 se expirou) |
| POST | `/api/painel/sessao/encerrar` | Encerra a sessão |
| GET | `/api/painel/sessao` | Situação da sessão e política (pulso, TTL) |
| GET | `/api/painel/datasets` | Catálogo de datasets |
| POST | `/api/painel/datasets` | Envia um arquivo (campo `arquivo`, sem limite de tamanho) |
| GET | `/api/painel/datasets/<id>` | Um dataset, com validação ou problemas; com mais de um modelo no servidor, também o modelo que a análise vai usar (`modelo_previsto`) |
| POST | `/api/painel/datasets/<id>/validar` | Valida em segundo plano (202) |
| GET | `/api/painel/analises` | Histórico e política de retenção |
| POST | `/api/painel/analises` | Inicia uma análise (`dataset_id`) |
| GET | `/api/painel/analises/<id>` | Manifesto: status, etapas, contagens |
| POST | `/api/painel/analises/<id>/cancelar` | Cancela; o que foi pontuado continua valendo |
| POST | `/api/painel/analises/<id>/assumir` | Passa a análise para a sessão desta aba |
| GET | `/api/painel/analises/<id>/fluxo` | Log da execução: transações já gravadas de `de` a `ate` (até 200), também durante a análise |
| GET | `/api/painel/analises/<id>/visao` | Indicadores do recorte |
| GET | `/api/painel/analises/<id>/transacoes` | Página da tabela (filtros, ordenação, tamanho) |
| GET | `/api/painel/analises/<id>/transacoes/<id_exibicao>` | Detalhe de uma transação, com a versão do modelo e a versão do sistema que fizeram a análise |
| GET | `/api/painel/analises/<id>/grafo` | Grafo da conta em foco, com limites e sequências |
| GET | `/api/painel/operacao/desempenho` | CPU, RAM, latências e vazão |
| GET | `/api/painel/operacao/logs` | Logs do sistema ou de ML (`tipo=sistema\|ml`) |
| GET | `/api/painel/operacao/metricas` | Métricas oficiais do modelo |
| POST | `/api/painel/assistente/verificar` | Testa a conexão com o provedor, sem dados da análise; devolve `conectado`, `falhou` (com a categoria) ou `nao_configurado` |
| POST | `/api/painel/assistente` | Pergunta ao assistente (local ou Sentinel AI) |

## 7. Dados e persistência

**Entrada.** CSV em UTF-8 separado por vírgula, ou ZIP com exatamente um CSV, sem limite de tamanho.

| formato | cabeçalho | rótulo opcional |
|---|---|---|
| `hismall_v1` (IBM AML) | `Timestamp,From Bank,Account,To Bank,Account,Amount Received,Receiving Currency,Amount Paid,Payment Currency,Payment Format` | `Is Laundering` |
| `transacao_hismall_v1` (português) | `id_transacao,timestamp,banco_origem,conta_origem,banco_destino,conta_destino,valor_pago,moeda_pagamento,valor_recebido,moeda_recebimento,formato` | `rotulo` |

Uma conta é o par `banco-conta`; datas têm resolução de minuto; até 20 colunas extras são guardadas e nunca entram
no modelo (regras RN-D01 a RN-D11).

**O que é gravado** (tudo em `artefatos_ml/`, fora do Git):

| caminho | conteúdo | retenção |
|---|---|---|
| `artefatos_ml/modelo_unificado.joblib`, `metadados_modelo.json` | Modelo instalado a partir de `modelos/` | Trocado quando a versão do manifesto muda |
| `artefatos_ml/painel/datasets/<id>/` | Arquivo enviado (`dados.csv` ou `dados.zip`) e registro | 10 enviados mais recentes |
| `artefatos_ml/painel/analises/<id>/resultados.sqlite` | Uma linha por transação: IDs, contas, valores, score bruto e 0–1000, alerta, motivos, colunas extras | 20 análises mais recentes |
| `artefatos_ml/painel/analises/<id>/manifesto.json` | Status, etapas, contagens, versão do sistema (`versao_sistema`; ausente nas análises anteriores a 08/12/2026), versão, limiar e cenário do modelo e a escolha dele (`modelo.cenario`, `modelo.escolha`; ausentes nas análises anteriores a 09/12/2026), avisos (escrita atômica) | Junto com a análise |
| `artefatos_ml/painel/logs/sistema.jsonl`, `ml.jsonl` | Eventos sem contas, linhas, chaves nem caminhos | Até 500 entradas na tela; arquivo gira em 2 MB |

**Datasets do servidor** (aparecem na lista sem envio): `dados/`, `dados/exemplos/` (exemplos inventados
versionados) e `artefatos_ml/exemplos/`, além do caminho configurado em `ml_config.local.toml`.

## 8. Modelo e score

| item | valor |
|---|---|
| Algoritmo | Random Forest, 100 árvores, negativos subamostrados no treino (scikit-learn 1.9.1) |
| Atributos | 49, calculados só com transações de minutos anteriores: contagens e somas em janelas de 6, 24 e 72 h, tempo desde o último recebimento, desvio do valor, par novo, contrapartes distintas, formato e moeda. Lista e cálculo: [manual, seção 6](guias/COMO_FUNCIONA_O_NODEWATCH.md) |
| Cenários | Um modelo por cenário ([decisão 0004](decisoes/0004-um-modelo-por-cenario.md)): estrangeiro (IBM AML) e brasileiro (gerador da equipe). Cada análise usa o modelo do cenário dos formatos de pagamento do arquivo (RN-M13). O modelo brasileiro usa a representação G2: 34 atributos, com o formato trocado por uma categoria comum (PIX e ACH são "transferência de varejo", por exemplo) e sem as colunas de identidade da moeda. Os dois modelos são distribuídos desde 09/12/2026; os números do brasileiro estão na tabela seguinte |
| Grafo no modelo | Só medidas de 1 salto (grau distinto e par novo). DFS, Kosaraju e centralidade foram medidos e descartados ([decisão 0001](decisoes/0001-grafos-e-ml.md)) |
| Limiar de alerta | 0,0910 no valor bruto, escolhido na validação; corresponde ao score **701** |
| Teste | HI-Small, 09 e 10/09/2022, 862.792 transações, 0,11% de lavagem, com o modelo congelado pela validação. O período foi consultado três vezes até 02/11/2026: os números descrevem esse período e não são uma avaliação inédita |
| Métricas no teste | Average precision 0,464; precisão 0,627 (389 de 620 alertas); recall 0,407; 2,7 falsos alertas por 10 mil transações |
| Métricas no LI-Small | Outro mundo simulado do IBM AML, analisado inteiro no painel em 15/11/2026: average precision 0,175; precisão 0,275 (713 de 2.592 alertas); recall 0,200 |
| Ressalva | Dados sintéticos: os números não se transferem automaticamente para dados reais |
| Validade e plano | Dez problemas conhecidos no treino e na avaliação (P1 a P10) e as etapas para corrigi-los: [trilha de melhoria do modelo](projeto/TRILHA_DO_MODELO.md). Desde 09/12/2026, todo treino e toda avaliação seguem o protocolo da [decisão 0003](decisoes/0003-protocolo-de-treino-e-avaliacao.md) (RN-M08-v2, RN-M09-v2, RN-M12). A etapa M0 (08/12/2026) mediu a variação entre 5 sementes, só na validação: AP de 0,472 a 0,498, e de 0,212 a 0,228 sem a continuação de tentativas ([relatório](../pesquisa/trilha_modelo/M0_RELATORIO.md)) |

**Modelo do cenário brasileiro** (etapas 1 a 4 da decisão 0004):

| item | valor |
|---|---|
| Versão | `lavagem-brasil-20261209T220530Z`, em `modelos/brasil/` |
| Atributos | 34, na representação G2: os mesmos atributos *point-in-time*, com o formato trocado por uma categoria comum e sem as colunas de identidade da moeda |
| Treino | Mundos 301, 303 e 304 do gerador brasileiro 0.3.0, dias 1 a 35, com a Random Forest do modelo do IBM e semente 42. Escolhido na [BR1](../pesquisa/trilha_modelo/BR1_RELATORIO.md) |
| Limiar de alerta | 0,2444 no valor bruto, escolhido na validação; corresponde ao score **701** |
| Confirmação | Medido uma vez, nos mundos 901 a 905 do gerador 0.3.0 (dias 36 a 56, 481.320 transações), com registro antes ([relatório](../pesquisa/trilha_modelo/CONFIRMACAO_BR_RELATORIO.md)) |
| Métricas na confirmação | Average precision sem a continuação de tentativas iniciadas antes do período (a métrica principal, RN-M09-v2): **0,447**, com intervalo de 95% de 0,407 a 0,502 e de 0,420 a 0,447 entre 5 sementes. AP inteira 0,504; precisão 0,780 e recall 0,435 no limiar. O modelo do IBM, nos mesmos mundos: 0,018, sem nenhum alerta |
| Limites | As transferências isoladas, sem tipologia, quase não recebem alerta (recall de 0,004). Os mundos de confirmação vêm do mesmo gerador do treino |
| Ressalva | Dados gerados pela própria equipe: os números mostram o quanto as regras do gerador são aprendíveis, não o desempenho num banco. Não é modelo de banco brasileiro |

**Score 0–1000** (`src/painel/score.py`). O valor bruto do modelo não é probabilidade calibrada; a escala é linear
por partes, ancorada no limiar:

| valor bruto | score | faixa | leitura |
|---|---|---|---|
| 0 até abaixo de ≈0,0391 | 0–300 | Baixa | `⌊bruto / 0,0910 × 701⌋` |
| ≈0,0391 até abaixo de 0,0910 | 301–700 | Intermediária | mesma fórmula, até 700 |
| 0,0910 a 1 | 701–1000 | Alta = **alerta** | `701 + ⌊(bruto − 0,0910) / (1 − 0,0910) × 299⌋` |

A tabela usa o limiar do modelo do IBM. O modelo brasileiro usa a mesma fórmula com o limiar dele, 0,2444. Scores
de modelos ou versões com limiares diferentes não são comparáveis (RN-S04); o modelo, a versão e o limiar ficam no
manifesto.

**Motivos verificáveis** (`src/ml/preparacao.py`, `motivos`). São fatos conferíveis sobre a transação, não
explicação do modelo:

1. formato com taxa de lavagem no treino ≥ 5× a média;
2. primeira transação entre origem e destino;
3. envios da origem em 24 h acima do p99 do treino;
4. destino com mais origens distintas que o p99 do treino;
5. origem com mais destinos distintos que o p99 do treino;
6. valor atípico para a origem (|z| > 3);
7. origem recebeu fundos há menos de 60 min;
8. moedas de pagamento e recebimento diferentes.

**Contas prioritárias.** Não há score por conta. Ordem: 1º quantidade de transações com alerta em que a conta
participa no recorte; 2º maior score entre elas; 3º ordem alfabética. Até 10 na Investigação e 5 na Visão geral.

**Grafo da conta em foco.** 2 saltos por padrão (até 3), fronteira de 300 contas por salto, no máximo 30 contas e 60
arestas desenhadas, com "x de y" quando há corte. A ordem no tempo marca só os repasses com horários compatíveis.

## 9. Regras de negócio

**Nota de 09/12/2026, etapa 4 da decisão 0004:** o modelo brasileiro foi distribuído em `modelos/brasil/`, depois da
[confirmação única](../pesquisa/trilha_modelo/CONFIRMACAO_BR_RELATORIO.md) (RN-M11-v2). A RN-M13 passou a ter efeito: um arquivo com os formatos do gerador usa o
modelo brasileiro, e um arquivo do IBM AML continua com o modelo do IBM e os mesmos scores. Como a decisão previa,
o porquê da RN-P03 e a ressalva da RN-C01 passaram a citar também o gerador da equipe.

**Nota de 09/12/2026, etapa 2 da decisão 0004:** a RN-M13 foi implementada (`src/ml/cenarios.py` e
`src/painel/pipeline.py`). A representação G2 entrou nas duas implementações dos atributos (RN-M04), e o
provisionamento passou a ter um manifesto por modelo (RN-M11-v2). Como `modelos/` ainda tem só o modelo do IBM, toda
análise continua usando esse modelo, com os mesmos scores de antes.

**Nota de 09/12/2026, depois:** a [decisão 0004](decisoes/0004-um-modelo-por-cenario.md) substituiu a RN-M11 pela
RN-M11-v2 e criou a RN-M13: um modelo por cenário, estrangeiro e brasileiro, escolhido pelos formatos de pagamento
do arquivo. A RN-M13 ainda não está implementada: o painel tem só o modelo do IBM, e toda análise usa esse modelo.
O modelo distribuído não mudou.

**Nota de 09/12/2026:** a [decisão 0003](decisoes/0003-protocolo-de-treino-e-avaliacao.md) substituiu a RN-M08 e a RN-M09 pela RN-M08-v2 e pela RN-M09-v2 e criou
a RN-M12. É o protocolo de treino e avaliação: separação por tentativa, 5 sementes, critério de ganho, registro antes
de treinar e papel de cada conjunto. Vale para o cenário estrangeiro e para o brasileiro. O modelo distribuído e o
painel não mudaram.

Uma regra de negócio é algo que o sistema **precisa continuar cumprindo**, seja qual for a mudança. Código que
contraria uma regra é defeito, a menos que uma decisão registrada em [`decisoes/`](decisoes/README.md) tenha mudado
a regra antes.

Catálogo levantado do código da `main` em 07/12/2026 (commit `5453187`, com a suíte de 319 testes passando). Até a
reorganização da documentação, no mesmo dia ([decisão 0002](decisoes/0002-estrutura-do-repositorio.md)), ficava num
arquivo próprio em `docs/projeto/`; os identificadores não mudaram.

**Como ler.** Cada regra tem um identificador estável (`RN-` + categoria + número), o porquê, onde ela está no
código e o teste que a garante. "Sem teste" quer dizer que a regra depende de revisão humana.

| Categoria | Prefixo | Assunto |
|---|---|---|
| Propósito | RN-P | O que o sistema faz e o que nunca faz |
| Dados | RN-D | Formatos, validação, identidade das contas, retenção de datasets |
| Modelo | RN-M | Treino, atributos, integridade e avaliação |
| Score | RN-S | Escala, alerta, faixas, motivos, métricas |
| Investigação | RN-I | Recorte, filtros, contas prioritárias, grafo |
| Execução | RN-E | Quando processa, sessão, estados, retenção de análises |
| Assistente | RN-A | Modo local, Sentinel AI, contexto enviado |
| Segurança e operação | RN-O | Acesso local, logs, dependências |
| Comunicação | RN-C | O que o projeto afirma em telas, documentos, site e apresentações |

**Como mudar, acrescentar ou revogar** (processo completo em
[`ESCOPO_E_DIRETRIZES.md`](projeto/ESCOPO_E_DIRETRIZES.md), seção 4.4):

- **Mudar:** registre a decisão em `docs/decisoes/` e acrescente uma nota datada no topo desta seção. A regra antiga
  fica ~~riscada~~ e a nova vem logo abaixo, com o mesmo identificador seguido de `-v2`.
- **Acrescentar:** use o próximo número livre da categoria. Um identificador nunca é reaproveitado.
- **Revogar:** risque a regra e diga a data e a decisão. Ela continua na tabela.

### RN-P · Propósito

| ID | Regra | Por quê | Onde · teste |
|---|---|---|---|
| RN-P01 | O NodeWatch **não bloqueia, não aprova e não paga** nenhuma transação. Não existe integração bancária nem ação automática sobre o cliente. | O sistema prioriza a investigação; a decisão e as consequências são humanas. | `src/painel/score.py` (`AVISO_FAIXAS`) · sem teste de código (é ausência de função) |
| RN-P02 | Um alerta é um **pedido de atenção**, nunca um veredito. A decisão final (arquivar, escalar, comunicar) é do analista, fora do sistema. | Cerca de 59% da lavagem do teste não gera alerta e 37% dos alertas são falsos. | Manual, 1.1 e 3.2 · sem teste |
| RN-P03 | O sistema fala em **sinais de lavagem de dinheiro**, aprendidos em dados sintéticos. Não detecta "fraude" em geral e não confirma crime. | O rótulo de treino é a lavagem gerada pelo simulador do IBM AML e, no modelo do cenário brasileiro, pelo gerador da equipe. | `src/ml/previsao.py` (`AVISO_LAVAGEM`), `src/painel/assistente.py` (`_CONCLUSAO`) · `test_assistente_responde_so_com_base_verificavel` |
| RN-P04 | O NodeWatch é um **protótipo local**: roda numa estação, sobre arquivos, sem fonte ao vivo e sem autenticação. | Escopo acadêmico; a segurança vem de ser local (RN-O01). | `src/servidor.py` · `test_servidor_e_local_por_padrao_e_sem_cors_curinga` |

### RN-D · Dados de entrada

| ID | Regra | Por quê | Onde · teste |
|---|---|---|---|
| RN-D01 | Só dois formatos de **transações financeiras** são aceitos: `hismall_v1` (cabeçalho original do IBM AML, rótulo `Is Laundering` opcional) e `transacao_hismall_v1` (os mesmos campos em português, rótulo `rotulo` opcional). O formato é reconhecido pelo cabeçalho, não pelo nome do arquivo. Qualquer outro formato é recusado com a lista das colunas que faltam. | O modelo só conhece esses campos. | `src/ml/formatos.py` · `test_validacao_do_formato_ibm`, `test_validacao_do_formato_em_portugues_com_coluna_extra`, `test_colunas_obrigatorias_ausentes` |
| RN-D02 | Arquivo: CSV em UTF-8 (com ou sem BOM), separado por vírgula, ponto decimal; ou `.zip` com **exatamente um** CSV. A aplicação não impõe limite de tamanho; o teto é o disco e a memória. | Decisão de 16/11/2026 (envio sem limite); arquivos grandes são lidos em blocos. | `src/painel/datasets.py` · `test_zip_com_um_csv`, `test_codificacao_diferente_de_utf8`, `test_separador_ponto_e_virgula`, `test_envio_sem_limite_de_tamanho_copia_em_blocos_e_preserva_o_arquivo` |
| RN-D03 | **Nada é corrigido nem preenchido.** Linha inválida fica fora da análise, é contada e o problema traz a coluna, uma linha de exemplo e como corrigir. Sem nenhuma linha válida, o dataset é inválido. | Um dado inventado contamina o score sem que o analista saiba. | `datasets.py` · `test_tipos_datas_e_valores_invalidos_indicam_coluna_linha_e_correcao`, `test_todas_as_linhas_invalidas_torna_o_dataset_invalido` |
| RN-D04 | Motivos de recusa de linha: data e hora em formato não aceito; banco não numérico; conta ou moeda em branco; valor ausente, negativo ou acima de 1e15; rótulo diferente de 0 e 1; identificador em branco ou repetido. | Contrato de dados da Sprint 1 (RFC v1.0, 4.3). | `datasets.py` · `test_identificador_repetido_e_recusado` e os testes de RN-D03 |
| RN-D05 | Avisos que **não** recusam a linha: moeda ou formato não vistos no treino, moeda sem taxa de câmbio, formato vazio ou desconhecido (aparece como "Não informado"). O aviso vai ao manifesto e ao log de ML. | A linha é válida; só a leitura do modelo fica menos confiável. | `datasets.py` (`NAO_INFORMADO`), `pipeline.py` · `test_analise_completa_registra_etapas_reais_e_manifesto` |
| RN-D06 | Uma conta é o par **`banco-conta`**: o mesmo número em bancos diferentes são contas diferentes. Banco é numérico (zeros à esquerda não contam). | É assim que o IBM AML identifica contas. | `datasets.py`, `incremental.py` · `test_conta_ambigua_pede_o_banco` |
| RN-D07 | Datas têm resolução de **minuto**. Sem fuso informado, valem como UTC. A ordem dentro do mesmo minuto não é confiável. | O IBM AML grava `AAAA/MM/DD HH:MM`. | `src/ml/formatos.py` · testes de formatos |
| RN-D08 | **Nenhuma rota aceita caminho de arquivo.** O nome enviado é só um rótulo sanitizado; no disco o arquivo é `dados.csv` ou `dados.zip`, numa pasta com identificador gerado pelo servidor. Datasets do servidor são descobertos em pastas fixas. | Evita leitura de arquivos arbitrários da máquina. | `datasets.py` (`PASTAS_SERVIDOR`) · `test_identificador_nao_aceita_caminho`, `test_nome_do_arquivo_e_sanitizado`, `test_datasets_do_servidor_sao_descobertos_em_pastas_fixas` |
| RN-D09 | Até **20 colunas extras** são guardadas e podem aparecer na tabela; nunca entram no modelo. | Contexto para o analista sem mudar o contrato. | `datasets.py` (`MAX_EXTRAS`) · `test_validacao_do_formato_em_portugues_com_coluna_extra` |
| RN-D10 | Ficam guardados os **10** datasets enviados mais recentes. | Limita o disco usado. | `datasets.py` (`MAX_ENVIADOS`) · `test_retencao_dos_enviados` |
| RN-D11 | Os dados do IBM AML **não entram no repositório**. Em `dados/` só os exemplos inventados são versionados, e todo dado inventado é dito como inventado. | Tamanho e licença (CDLA-Sharing-1.0). | `.gitignore` · sem teste |

### RN-M · Modelo e Machine Learning

| ID | Regra | Por quê | Onde · teste |
|---|---|---|---|
| RN-M01 | **Nenhuma tela nem rota treina ou reajusta o modelo.** O treino só existe na linha de comando (`python -m src.treino.cli treinar`). Atualizar o estado das contas durante a análise não é treino. | Inferência reproduzível; o modelo só muda por decisão. | `src/treino/`, `src/painel/pipeline.py` · `test_abrir_o_painel_nao_inicia_analise`, `test_treino_cli.py` |
| RN-M02 | O **rótulo** (`Is Laundering`, `rotulo`) e o **arquivo de padrões** (tipologias) **nunca são atributos** do modelo nem alteram o score. O rótulo só serve para medir precisão e recall do arquivo. | São a própria resposta: usá-los é vazamento. | `preparacao.py`, `datasets.py` · `test_padroes_sao_lidos_e_casados_mas_nao_viram_atributo`, `test_rotulo_do_dataset_fica_separado_da_previsao` |
| RN-M03 | Atributos são ***point-in-time***: a janela é `[t − w, t)`; transações do mesmo minuto não se enxergam; o minuto inteiro é pontuado antes de entrar no estado. Identificadores, horário, calendário e rótulos passados não são atributos. | Vazamento torna a avaliação otimista e o painel enganoso. | `preparacao.py`, `incremental.py` · `test_atributos_nao_mudam_com_transacoes_futuras`, `test_transacoes_do_mesmo_minuto_nao_se_enxergam`, `test_bordas_das_janelas_e_mesmo_minuto` |
| RN-M04 | As duas implementações dos atributos, **lote** (treino) e **incremental** (painel), dão o mesmo resultado, com erro abaixo de 1e-6 contra uma referência por força bruta. Mudar um atributo exige mudar as duas e a referência. Vale para as duas representações: a original (49 colunas, modelo do IBM) e a G2 (34 colunas, decisão 0004). | O painel precisa pontuar exatamente o que o modelo aprendeu. | `preparacao.py`, `incremental.py`, `testes/ml/referencia_financeira.py` · `test_incremental_do_zero_igual_ao_lote`, `test_incremental_confere_com_forca_bruta_inclusive_razao`, `test_incremental_g2_igual_ao_lote_e_a_forca_bruta` |
| RN-M05 | Cada análise começa com o **estado das contas vazio**. Transação com menos de 72 h de observação no próprio arquivo é marcada como `historico_incompleto`; arquivo que cobre menos de 72 h gera aviso. | O painel só conhece o passado que está no arquivo. | `pipeline.py`, `datasets.py` · testes do pipeline |
| RN-M06 | **Integridade do modelo:** o arquivo só é carregado depois de o SHA-256 conferir com o manifesto versionado. scikit-learn na versão exata; NumPy, pandas e joblib na mesma versão principal. Um modelo treinado na própria máquina nunca é sobrescrito; uma cópia de versão distribuída anterior é trocada sem ser carregada. | `joblib` executa código ao carregar. | `src/ml/provisionamento.py` · `test_provisionamento.py` (todos), `test_manifesto_do_repositorio_confere_com_o_modelo_distribuido` |
| RN-M07 | **Inferência determinística:** o mesmo arquivo com o mesmo modelo dá os mesmos scores. | Resultado auditável. | `src/ml/modelos.py` · `test_inferencia_deterministica.py` |
| RN-M08 | ~~**Protocolo de avaliação:** divisão temporal (treino antes de validação, antes de teste); negativos do treino subamostrados com peso, validação e teste com a distribuição original; modelo escolhido pela maior AP na validação; limiar pelo máximo F1 na validação; teste medido uma vez, com o artefato congelado; comparação com baselines (prevalência e taxa por formato).~~ **Substituída pela RN-M08-v2 em 09/12/2026** ([decisão 0003](decisoes/0003-protocolo-de-treino-e-avaliacao.md)). | Classe rara (0,11%) e risco de vazamento temporal. | `src/treino/experimentos.py`, `ml_config.exemplo.toml` · `test_treino_cli.py` |
| RN-M08-v2 | **Protocolo de treino e escolha, para qualquer conjunto** (IBM AML, gerador brasileiro ou dados de um banco): divisão temporal; negativos do treino subamostrados com peso, validação e teste com a distribuição original; **separação por tentativa** (a métrica principal exclui a continuação de tentativas iniciadas em período anterior, reportada à parte); **5 sementes fixas** (42, 7, 1234, 2026, 31415) em toda comparação; configuração escolhida pela maior média da AP de validação sem continuação; semente do modelo a distribuir fixada no registro antes do treino; limiar pelo máximo F1 na validação até a etapa M5; **ganho** só quando a diferença das médias supera a amplitude da referência entre sementes e o intervalo de 95% do bootstrap pareado fica acima de zero; uma mudança por vez; candidato a modelo distribuído medido também em outro mundo; baselines de prevalência e taxa por formato; teste ou confirmação medido uma vez, com o artefato congelado. | Na M0, só a semente mudou a AP de validação em até 0,026, e a continuação de tentativas dobrou a AP. Sem isso, diferenças do tamanho do acaso parecem melhoria. | `src/treino/protocolo.py`, `src/treino/experimentos.py` (`separar_por_tentativa`), `ml_config.exemplo.toml`, `src/treino/brasil.py` (cenário brasileiro) · `test_protocolo.py`, `test_treino_com_separacao_escolhe_pela_ap_sem_continuacao`, `test_treino_brasileiro_grava_o_modelo_g2_na_pasta_do_cenario`, `test_resumo_entre_sementes_e_criterio_de_ganho`, `test_treino_cli.py` |
| RN-M09 | ~~Métricas de qualidade: **precisão, recall, F1, Average Precision** e recall@k. **Acurácia não é usada.**~~ **Substituída pela RN-M09-v2 em 09/12/2026** ([decisão 0003](decisoes/0003-protocolo-de-treino-e-avaliacao.md)). | Prever sempre "não lavagem" daria 99,89% de acurácia. | `src/treino/avaliacao.py` · `test_treino_cli.py` |
| RN-M09-v2 | Métrica principal: **AP sem continuação de tentativa**. Sempre reportadas também: AP inteira; precisão, recall, F1, alertas e falsos alertas por 10 mil no limiar; precisão e recall nas k primeiras transações do dia (k = 50, 100, 500 e 1.000 até a M5); recall por formato, por tipologia, nos positivos sem tipologia e por início da tentativa. Cada métrica com média, mínimo e máximo nas 5 sementes, e a AP com intervalo de 95%. **Acurácia não é usada.** Número publicado diz conjunto, período, se é validação ou confirmação, quantas vezes o período foi consultado e a faixa entre sementes. | Prever sempre "não lavagem" daria 99,89% de acurácia. A pessoa analista sente as primeiras do dia e os casos que ficam sem alerta. | `src/treino/avaliacao.py`, `src/treino/experimentos.py` · `test_avaliacao_com_separacao_mede_o_teste_sem_continuacao`, `test_treino_cli.py` |
| RN-M10 | Câmbio, categorias e quantis são aprendidos **só no treino** e não são reajustados na inferência. | Ajustar na inferência seria treinar escondido. | `preparacao.py` · `test_cambio_recupera_taxas_conhecidas` |
| RN-M11 | ~~**Trocar o modelo distribuído** exige: candidato congelado pela validação, medição numa base ou período ainda não consultado, decisão registrada e os três arquivos de `modelos/` (modelo, manifesto, metadados) no mesmo commit, gerados por `--preparar-distribuicao`.~~ **Substituída pela RN-M11-v2 em 09/12/2026** ([decisão 0004](decisoes/0004-um-modelo-por-cenario.md)). | O teste do HI-Small já foi reutilizado; diferença pequena não é melhoria comprovada. | `modelos/README.md` · `test_manifesto_do_repositorio_confere_com_o_modelo_distribuido` |
| RN-M11-v2 | **Acrescentar ou trocar o modelo distribuído de um cenário** (estrangeiro ou brasileiro) exige: candidato congelado pela validação, medição numa base ou período **do mesmo cenário** ainda não consultado, decisão registrada e os três arquivos daquele modelo em `modelos/` (modelo, manifesto, metadados) no mesmo commit, gerados por `--preparar-distribuicao`. Mexer no modelo de um cenário não mexe no do outro. | O teste do HI-Small já foi reutilizado; diferença pequena não é melhoria comprovada; o modelo de um cenário não serve ao outro ([estudo dos dois cenários](../pesquisa/trilha_modelo/DOIS_CENARIOS_RELATORIO.md)). | `src/ml/provisionamento.py`, `modelos/README.md` · `test_manifesto_do_repositorio_confere_com_o_modelo_distribuido`, `test_falha_de_um_cenario_nao_mexe_no_outro` |
| RN-M12 | **Registro e uso dos conjuntos** (nova em 09/12/2026, [decisão 0003](decisoes/0003-protocolo-de-treino-e-avaliacao.md)): antes de treinar ou consultar um período com rótulo, commitar um registro (dados com SHA-256, períodos, candidatos, sementes, métricas, critério de decisão e de parada), com emendas datadas antes de rodar o que mudam; cada consulta com rótulo entra no registro de uso da [trilha](projeto/TRILHA_DO_MODELO.md#32-registro-de-uso) antes de ler o resultado; período de confirmação medido uma vez para decidir. Papéis: HI-Small e LI-Small para desenvolvimento; HI-Medium e LI-Medium para a confirmação única; HI-Large de 24/08/2022 em diante e LI-Large de reserva; no gerador brasileiro, cada par (versão, semente do mundo) é um conjunto, e os mundos de confirmação não são gerados antes da consulta. | Um período consultado várias vezes deixa de medir o desempenho esperado: escolhas feitas depois de ver o resultado o favorecem. | `pesquisa/trilha_modelo/` (modelo de registro), `src/treino/brasil.py` (o treino recusa os mundos de confirmação) · revisão humana; `test_mundo_de_confirmacao_nao_entra_no_treino` |
| RN-M13 | **Escolha do modelo pelo arquivo** (nova em 09/12/2026, [decisão 0004](decisoes/0004-um-modelo-por-cenario.md)): cada análise usa o modelo cujo treino viu os formatos de pagamento de mais linhas do arquivo; em empate, inclusive quando nenhuma linha tem formato conhecido, o do cenário estrangeiro. O cenário, a versão e o limiar do modelo usado ficam no manifesto e aparecem na tela. Se o modelo escolhido não passar na conferência de integridade (RN-M06), a análise termina em erro; ela não troca de modelo sozinha. Implementada em 09/12/2026, na etapa 2 da decisão 0004. Com mais de um modelo no servidor, a validação do dataset já mostra o modelo previsto. Com só o modelo do IBM em `modelos/`, toda análise usa esse modelo, com os mesmos scores de antes. | O modelo de cada cenário não serve ao outro: no mundo brasileiro 301, o modelo do IBM teve AP sem continuação de 0,027, contra 0,419 do modelo brasileiro ([BR0](../pesquisa/trilha_modelo/BR0_03_RELATORIO.md)). | `src/ml/cenarios.py`, `src/painel/pipeline.py` · `test_arquivo_brasileiro_usa_o_modelo_brasileiro_com_34_colunas`, `test_empate_e_formato_desconhecido_usam_o_estrangeiro`, `test_modelo_escolhido_com_erro_termina_a_analise_sem_trocar_de_modelo`, `test_com_um_modelo_so_os_scores_nao_mudam` |

### RN-S · Score, alertas e motivos

| ID | Regra | Por quê | Onde · teste |
|---|---|---|---|
| RN-S01 | O score do painel é um **inteiro de 0 a 1000**, linear por partes e **ancorado no limiar**: bruto 0 → 0; logo abaixo do limiar → 700; limiar → 701; bruto 1 → 1000. A escala é monótona. | O bruto não é calibrado; multiplicar por 1000 poria todo alerta na faixa baixa. | `src/painel/score.py` (`converter`) · `test_conversao_ancorada_no_limiar`, `test_conversao_nao_e_multiplicacao_por_mil` |
| RN-S02 | **Alerta ⇔ score ≥ 701 ⇔ valor bruto ≥ limiar do modelo.** Não existe outro critério de alerta. | O limiar é o único ponto de operação validado. | `score.py` (`SCORE_ALERTA`) · `test_faixas_nas_fronteiras`, `test_faixas_no_score_original_batem_com_a_conversao` |
| RN-S03 | Faixas: **baixa 0–300**, **intermediária 301–700**, **alta 701–1000**. A alta é exatamente o conjunto dos alertas. Sem lacunas nem sobreposição. | Leitura rápida da fila. | `score.py` (`FAIXAS`) · `test_faixas_sem_lacunas_nem_sobreposicao` |
| RN-S04 | O score **não é probabilidade** nem "chance de lavagem". Scores de versões com limiares diferentes não são comparáveis; por isso a versão e o limiar do modelo ficam gravados no manifesto de cada análise. | Na faixa bruta de 0,1 a 0,2, 65% eram lavagem. | `score.py` (`descricao_conversao`) · `test_descricao_da_conversao_e_aviso` |
| RN-S05 | **Motivos verificáveis** só aparecem em transações com alerta. São 8 regras fixas (formato com taxa de lavagem ≥ 5× a média; par novo; envios em 24 h acima do p99; destino com mais origens que o p99; origem com mais destinos que o p99; valor atípico com \|z\| > 3; recebeu fundos há menos de 60 min; moedas diferentes) e **não explicam a decisão do modelo**. | O Random Forest não grava explicação por transação. | `src/ml/previsao.py` (`pontuar_lavagem`), `preparacao.py` (`motivos`) · testes do pipeline e do assistente |
| RN-S06 | **Não existe score por conta.** As contas prioritárias são ordenadas por: 1º, transações com alerta em que a conta participa no recorte; 2º, maior score entre elas; 3º, ordem alfabética. Só entram contas com ao menos um alerta. Até 10 na Investigação e 5 na Visão geral. | Um "score de conta" seria um número sem validação. | `armazenamento.py` (`REGRA_CONTAS`, `MAX_CONTAS_RISCO`) · `test_top_10_e_regra_de_ordenacao` |
| RN-S07 | Precisão e recall **do arquivo** só aparecem quando ele tem rótulo, sempre com o denominador ("calculado sobre X de Y"). Ficam separados das **métricas oficiais** do teste, que trazem origem, data e conjunto. Sem rótulo, a tela diz que não estão disponíveis. | Misturar os dois faria o analista ler o arquivo como se fosse o teste. | `api.py` (`/operacao/metricas`) · `test_sem_rotulo_nao_ha_metricas_do_dataset`, `test_metricas_historicas_separadas_das_contagens_atuais` |
| RN-S08 | O **rótulo do dataset não aparece na tela** (`EXIBIR.rotulo = false`), mas continua lido, gravado e usado nas métricas. Mostrá-lo de novo é só trocar a chave. | Decisão de exibição: o painel apresenta a previsão, não a resposta do simulador. | `interface/assets/painel-base.js` (`EXIBIR`) · `test_exibicao.py` |

### RN-I · Investigação: recorte, tabela e grafo

| ID | Regra | Por quê | Onde · teste |
|---|---|---|---|
| RN-I01 | **Um único recorte** (período, moeda, alerta, valor mínimo, bancos, contas, score mínimo e máximo) vale ao mesmo tempo para indicadores, tabela, contas prioritárias e grafo. | Números de vistas diferentes precisam bater. | `armazenamento.py` · `test_filtros_atualizam_juntos_indicadores_tabela_contas_e_grafo` |
| RN-I02 | **Moedas nunca são somadas** na tela: filtros, totais e arestas são por moeda. (O modelo converte para USD internamente, com a taxa aprendida no treino; a tela não.) | Somar moedas diferentes produz um número sem sentido. | `armazenamento.py` · `test_grafo_direcao_valores_e_agrupamento_sem_misturar_moedas`, `test_valor_minimo_nao_converte_moedas_e_respeita_os_outros_filtros` |
| RN-I03 | O **valor mínimo** começa em 1, na moeda de cada transação, e a visão geral diz quantas transações ficam fora por isso. Não há filtro de valor máximo. | Esconde poeira (ex.: frações de Bitcoin) sem esconder alertas por engano. | `api.py` (`VALOR_MINIMO_PADRAO`) · `test_valor_minimo_padrao_e_impacto_registrado`, `test_valor_minimo_aceita_a_partir_de_1_e_nao_existe_valor_maximo` |
| RN-I04 | O **ID de exibição** (`TX-n`) segue a ordem cronológica do dataset inteiro, com empate pela ordem da linha, e não muda com filtro, ordenação ou página. O ID original e a linha do arquivo ficam nos detalhes. | Referência estável para conversar sobre um caso. | `pipeline.py`, `armazenamento.py` · `test_ids_de_exibicao_seguem_a_ordem_cronologica_com_desempate_pela_linha`, `test_ids_de_exibicao_nao_mudam_com_filtro_ordenacao_ou_pagina` |
| RN-I05 | O **grafo é montado sob demanda**, só para a conta em foco, por consulta ao SQLite da análise. Ele não entra no score e o score não depende dele. | Custo constante, independente do tamanho do dataset (decisão 0001). | `armazenamento.py` (`grafo`) · `test_grafo_profundidade_e_cadeias` |
| RN-I06 | **Tetos do grafo:** profundidade padrão 2 e máxima 3; fronteira de 300 contas por salto; no máximo 30 contas e 60 arestas desenhadas. O palco informa "exibindo X de Y transações relacionadas". | Legibilidade e tempo de resposta. | `armazenamento.py` (`GRAFO_*`) · `test_grafo_respeita_limites_e_informa_x_de_y` |
| RN-I07 | Uma aresta agrupa as transações com a **mesma origem, destino e moeda**. | Mantém RN-I02 no desenho. | `armazenamento.py` · `test_grafo_direcao_valores_e_agrupamento_sem_misturar_moedas` |
| RN-I08 | **Ordem no tempo:** uma relação indireta só é "sequência" quando há transação em minuto posterior à chegada do dinheiro na conta intermediária; mesmo minuto é "simultânea" e o resto, "sem ordem confirmada" (tracejado). Horário compatível **não prova** que é o mesmo dinheiro. | Sem isso, o desenho mostraria cadeias impossíveis no tempo. | `armazenamento.py` (`ORDEM_TEXTO`) · `test_so_e_sequencia_o_que_tem_horario_compativel`, `test_so_relacoes_diretas_ou_sem_ordem_nao_viram_cadeia` |
| RN-I09 | A **disposição do desenho nunca deduz tipologia.** Mudar a disposição só reposiciona as contas. | A forma de um recorte não é evidência de esquema. | `armazenamento.py`, `painel-grafo.js` · `test_disposicao_segue_a_tipologia_registrada_nunca_a_aparencia` |
| RN-I10 | **Tipologias** só existem em análises gravadas por versões anteriores, que receberam o arquivo de padrões; vieram do simulador, nunca do modelo. Análises novas não têm etapa nem dados de tipologia, e a tela não mostra zeros no lugar. | Decisão de 16/11/2026 (envio só com o arquivo de transações). | `src/painel/tipologias.py` · `test_analise_nao_tem_etapa_nem_dados_de_tipologias`, `test_analise_gravada_por_versao_anterior_com_tipologias_continua_legivel` |

### RN-E · Execução e sessão

| ID | Regra | Por quê | Onde · teste |
|---|---|---|---|
| RN-E01 | **Só o clique em Analisar, com um dataset válido, roda o modelo.** Abrir a página, consultar, filtrar, paginar, abrir o grafo, enviar e validar não pontuam nada. Iniciar o servidor só instala e confere o modelo. | Processamento sempre intencional. | `pipeline.py`, `api.py` · `test_abrir_a_pagina_e_consultar_nao_inicia_nada`, `test_analise_so_comeca_com_dataset_valido` |
| RN-E02 | Enviar, validar, analisar e cancelar exigem uma **sessão ativa** da aba. A aba manda um pulso a cada 15 s; sem pulso por 150 s, a sessão expira. Minimizar ou trocar de aba não encerra a sessão. | Não deixar análise órfã consumindo a máquina. | `src/painel/sessoes.py` (`TTL_S`, `PULSO_S`) · `test_sem_sessao_nada_e_processado`, `test_pulso_renova_e_a_sessao_expira_sem_ele`, `test_aba_em_segundo_plano_nao_e_tratada_como_fechamento` |
| RN-E03 | Sessão expirada ou encerrada: a análise para no próximo ponto seguro e fica **parcial**. **Nada é retomado sozinho**, nem ao reabrir a página nem ao reiniciar o servidor. | Retomar sem pedido seria processar sem intenção. | `pipeline.py` · `test_analise_para_em_ponto_seguro_quando_a_sessao_expira_e_nao_e_retomada`, `test_analise_interrompida_por_reinicio_vira_parcial` |
| RN-E04 | **Uma análise por vez.** Outra aba ativa pode cancelar ou assumir a análise em andamento. | Memória e CPU de uma estação. | `pipeline.py` · `test_uma_analise_por_vez`, `test_outra_aba_ativa_pode_assumir_ou_cancelar` |
| RN-E05 | **Cancelar** para no fim do bloco atual; o que já foi pontuado fica gravado e consultável. | Nenhum estado incoerente. | `pipeline.py` (`BLOCO`) · `test_cancelamento_em_ponto_seguro_mantem_o_parcial` |
| RN-E06 | Estados finais da análise: **concluída, cancelada, parcial, erro**. Erro sempre traz causa e ação sugerida e guarda o parcial. | O analista precisa saber o que vale. | `pipeline.py` (`STATUS_FINAIS`) · `test_erro_no_modelo_informa_causa_acao_e_guarda_o_parcial` |
| RN-E07 | Ficam as **20** análises mais recentes; o manifesto é gravado de forma atômica; reabrir uma análise do histórico não reprocessa. | Disco limitado e leitura segura. | `pipeline.py` (`MAX_ANALISES`) · `test_retencao_das_analises`, `test_escrita_atomica_do_manifesto_com_leitura_concorrente`, `test_reabrir_analise_do_historico_sem_reprocessar` |
| RN-E08 | **Nenhum número é simulado.** Medida ausente aparece como "—" (nunca 0), com o motivo na dica. A estimativa de tempo só aparece com base medida (pelo menos 3 s de etapa e algum progresso). | A tela mostra o que o servidor mediu. | `pipeline.py` (`ESTIMATIVA_MIN_S`), `painel-log.js` · `test_estimativa_so_aparece_com_base_medida`, `test_interface_nao_traz_dados_de_exemplo_gravados` |

### RN-A · Assistente de dúvidas (Sentinel AI)

| ID | Regra | Por quê | Onde · teste |
|---|---|---|---|
| RN-A01 | O assistente responde no **modo local** por padrão (glossário, ajuda e números gravados), sem nada sair do computador. | O painel inteiro funciona sem chave e sem internet. | `src/painel/assistente.py` · `test_sem_autorizacao_nada_sai_do_computador` |
| RN-A02 | O **Sentinel AI** (provedor externo) só é usado com **chave configurada + autorização marcada na aba + sessão ativa**. | Enviar dados a terceiros é decisão do usuário, a cada aba. | `api.py`, `src/sentinel_ia.py` · `test_sentinel_exige_sessao_ativa_para_enviar_dados`, `test_autorizado_sem_chave_responde_no_modo_local_e_explica` |
| RN-A03 | O **contexto enviado** é montado no servidor e limitado: manifesto, recorte, contas prioritárias, até 10 alertas de maior score, a transação aberta (se pedida), dados do modelo e métricas oficiais. **Nunca** vão o arquivo do dataset, as demais transações, a chave ou caminhos da máquina. | Mínimo necessário para responder. | `src/painel/contexto_sentinel.py` (`MAX_*`, `LIMITES`) · `test_sentinel_recebe_o_contexto_verificado_da_analise` |
| RN-A04 | A resposta separa **Fatos, Inferências, Hipóteses e Limitações**, usa só o contexto enviado e **nunca diz que houve fraude ou lavagem**: diz que há sinais para investigação. Importâncias globais descrevem o modelo, nunca "o que pesou nesta transação". | O assistente explica; não decide nem inventa. | `sentinel_ia.py` (`PROMPT_PAINEL`) · `test_modo_local_explica_a_transacao_em_foco_sem_inventar_atributos` |
| RN-A05 | Se o provedor falhar, o erro é **classificado**, a resposta cai no modo local com o aviso do motivo, e a pergunta é preservada com **Tentar de novo** quando a categoria permite. Falha não aparece como "pergunta fora da base". | O usuário sabe o que aconteceu e não perde a pergunta. | `sentinel_ia.py` (`classificar_erro`) · `test_sentinel_erros.py`, `test_falha_do_provedor_cai_no_modo_local_e_fica_no_log` |
| RN-A06 | A **chave de API** nunca aparece na tela, no frontend, nas respostas nem nos logs (é mascarada), e o `.env` não é versionado. | Segredo. | `sentinel_ia.py` (`mascarar`), `.gitignore` · `test_sentinel_erros.py` |
| RN-A07 | O nome na tela é **"Assistente de dúvidas"**; "Sentinel AI" é o nome interno da tecnologia. A pergunta é cortada em 300 caracteres. | Identidade consistente; pergunta curta. | `assistente.py` (`LIMITE_PERGUNTA`) · `test_nome_na_tela_continua_assistente_de_duvidas` |

### RN-O · Segurança e operação

| ID | Regra | Por quê | Onde · teste |
|---|---|---|---|
| RN-O01 | O servidor escuta em **`127.0.0.1`**. `Host` precisa ser local. Em `/api`, pedido com `Origin` diferente da do próprio servidor recebe 403, inclusive a pré-verificação CORS. Escrita entre sites é recusada. Nunca existe `Access-Control-Allow-Origin: *`. | Sem autenticação, a proteção é não aceitar ninguém de fora. | `src/seguranca_local.py` · `test_sessao_e_acesso.py` (testes de acesso local) |
| RN-O02 | `NODEWATCH_ORIGENS` vem **desligada**; `*` é ignorado; liberar `null` é exceção temporária, com o risco documentado. | Evita abrir a API por conveniência. | `seguranca_local.py` · `test_padrao_sem_origens_extras_recusa_null_e_externa` |
| RN-O03 | A sessão **controla o uso; não é autenticação**. Nenhum documento pode apresentá-la como login. | Evita falsa sensação de segurança. | `docs/guias/PAINEL_ANALISTA.md` · sem teste |
| RN-O04 | **Logs** (`sistema.jsonl`, `ml.jsonl`) não guardam contas, linhas do dataset, chaves, senhas nem caminhos. RAM e CPU não vão para o manifesto. | Os logs podem ser compartilhados para diagnóstico. | `src/painel/sistema.py` (`_PROIBIDOS`) · `test_logs_do_sistema_e_de_ml_separados_e_sem_dados_sensiveis` |
| RN-O05 | O painel funciona **sem internet**: React vendorizado, sem CDN, sem etapa de build. Biblioteca nova no frontend exige decisão. | Instalação simples e local. | `interface/assets/vendor/` · sem teste |
| RN-O06 | **Testes não dependem** do HI-Small, de chave de API nem de rede: usam dados sintéticos e pastas temporárias. | Qualquer pessoa roda a suíte ao clonar. | `testes/` · a própria suíte |

### RN-C · Comunicação

Valem para a tela, o README, os manuais, o site, os slides e o vídeo.

| ID | Regra | Por quê | Onde |
|---|---|---|---|
| RN-C01 | Todo resultado de desempenho vem com a ressalva de que foi medido em **dados sintéticos** (o IBM AML ou, no cenário brasileiro, o gerador da equipe) e não se transfere automaticamente para dados reais. | Honestidade científica. | README, manual 13, site bloco 6, painel (métricas históricas de cada modelo) |
| RN-C02 | Todo número público tem **fonte versionada** (arquivo de resultados ou código). Número sem fonte não entra. | Os números precisam ser conferíveis. | `docs/apresentacao/SITE.md` ("Fonte dos números") |
| RN-C03 | **Afirmações proibidas:** "detecta fraude"; "probabilidade de lavagem"; "o modelo usa DFS/Kosaraju" ou "foi treinado com grafos"; "o painel detecta ciclos ou grupos fortemente conectados"; "a disposição circular mostra que detectamos um ciclo"; "a ordem no tempo usa DFS"; "a telemetria de rede ajuda a detectar lavagem"; "49 + 21 atributos"; "sem alerta = seguro"; "a sessão é autenticação". | Cada uma é falsa no sistema atual. | [Decisão 0001](decisoes/0001-grafos-e-ml.md), seções 4.4 e 5 · `testes/documentacao/test_comunicacao.py` (termos de fraude na tela, no site e nos guias) |
| RN-C04 | **Formas seguras de dizer:** "prioriza para investigação", "sinal para investigação, não prova", "score é ordem de prioridade", "o modelo usa medidas de grafo de 1 salto calculadas só com o passado (grau distinto e par novo)", "no painel, a rede da conta investigada é explorada salto a salto". | Vocabulário comum da equipe. | Decisão 0001, seção 5 |
| RN-C05 | Dados de demonstração são **inventados e ditos como inventados**; capturas de tela feitas sobre dias do treino ilustram a interface, não medem desempenho. | Evita ler uma demonstração como resultado. | `dados/exemplos/`, `docs/apresentacao/SITE.md` |

## 10. Estrutura de pastas

```
NodeWatch/
├── README.md                  vitrine do projeto
├── CLAUDE.md                  regras e comandos para sessões do Claude Code
├── CONTRIBUTING.md            padrões: pastas, nomes, documentos, commits, branches, versões
├── CHANGELOG.md               histórico de versões do sistema e modelo de registro
├── LICENSE                    MIT
├── iniciar.bat, iniciar.sh    início com um comando (Windows; Linux e macOS, em LF)
├── requirements.txt           servidor, painel e Sentinel AI (versão principal presa)
├── requirements-ml.txt        ML com versões fixas (as do treino)
├── .env.example               modelo do .env (chaves e porta)
├── ml_config.exemplo.toml     modelo da configuração do treino
├── conftest.py                configuração do pytest na raiz
├── index.html, site-assets/, .nojekyll   site de apresentação (GitHub Pages publica a raiz da main)
├── .github/workflows/         CI: testes no Windows e no Ubuntu, Python 3.14 e 3.15
├── .claude/settings.json      oferece o plugin de skills da equipe (repositório privado nodewatch-skills)
├── src/                       código do sistema (servidor, painel, ML, treino)
├── interface/                 painel do analista (HTML, JS, CSS, React vendorizado)
├── modelos/                   modelo distribuído de cada cenário (o do IBM na raiz; o brasileiro em brasil/),
│                              manifesto com SHA-256, metadados e resultados oficiais
├── dados/exemplos/            transações inventadas para testar o painel
├── testes/                    pytest: painel, ml e documentação
├── scripts/                   inicializador do Windows, ambiente de teste, exemplos, PDF e imagens do site
├── pesquisa/                  estudos que não entram no modelo distribuído (HI-Large, atributos de grafo)
└── docs/
    ├── README.md              índice da documentação e mapa de caminhos antigos
    ├── DOCUMENTO_PRINCIPAL.md este documento
    ├── projeto/               contexto, estado de funcionamento, escopo, roadmap, mapa de evolução, trilha do modelo, panorama
    ├── decisoes/              registros de decisão numerados
    ├── guias/                 manual (e PDF), painel, Sentinel AI, inicializador
    ├── ml/                    documentação do modelo (parte gerada pelo treino)
    ├── apresentacao/          roteiro da apresentação (e PDF) e documentação do site
    ├── img/                   figuras, capturas/ e marca/
    └── academico/             material das disciplinas, separado (Grafos, LFA, resumos, TCC)
```

**Fora do Git** (no `.gitignore`): `.venv/`, `.env`, `artefatos_ml/` (modelo instalado, análises, datasets,
logs), `artefatos_teste/` (ambiente de teste), `ml_config.local.toml` e os dados do IBM AML.

**Onde cada coisa nova entra:**

| o que | onde |
|---|---|
| Regra de negócio, rota, tela, fluxo | código em `src/` ou `interface/` + teste em `testes/` + seção deste documento |
| Decisão que muda uma regra | `docs/decisoes/NNNN-titulo.md` antes do código |
| Guia de uso | `docs/guias/` |
| Estudo que não muda o modelo distribuído | `pesquisa/<estudo>/` com README |
| Script de apoio | `scripts/` (por assunto, como `scripts/site/` e `scripts/docs/`) |
| Figura ou captura | `docs/img/` (capturas em `docs/img/capturas/`) |
| Material de disciplina ou do TCC | `docs/academico/<disciplina>/` ou `docs/academico/tcc/` |

Convenções de nomes e de documentos: [`CONTRIBUTING.md`](../CONTRIBUTING.md).

## 11. Configuração

| variável (`.env`) | padrão | uso |
|---|---|---|
| `SENTINEL_PROVIDER` | `gemini` | `gemini` ou `anthropic` |
| `GEMINI_API_KEY` | (vazia) | ativa o Sentinel AI com o Gemini |
| `GEMINI_MODEL` | `gemini-2.5-flash` | modelo do Gemini |
| `GEMINI_API_VERSION` | (do SDK) | versão da API do Gemini, se for preciso fixar |
| `ANTHROPIC_API_KEY` | (vazia) | ativa o Sentinel AI com a Anthropic |
| `SENTINEL_MODEL` | `claude-sonnet-5-5` | modelo da Anthropic |
| `SENTINEL_HOST` / `SENTINEL_PORT` | `127.0.0.1` / `5000` | endereço do servidor |
| `NODEWATCH_ORIGENS` | (vazia) | origens extras liberadas na API, separadas por vírgula (`*` é ignorado) |

| arquivo | uso |
|---|---|
| `ml_config.exemplo.toml` → `ml_config.local.toml` | caminhos do HI-Small, datas de treino, validação e teste, semente, pastas; em `[brasil]`, os mundos do gerador do treino e da avaliação do modelo brasileiro |
| `modelos/MANIFESTO_MODELO.json` | versão, SHA-256 e endereço de download do modelo distribuído (fim de linha LF); o do cenário brasileiro fica na subpasta `brasil` de `modelos/`, com os mesmos três arquivos e `resultados/` |

**Limites fixos no código.** Cada um fica num lugar só (diretriz D7), e
`testes/documentacao/test_coerencia.py` confere esta tabela contra o código.

| constante | valor | onde | o que limita |
|---|---|---|---|
| `SCORE_ALERTA` | 701 | `src/painel/score.py` | score a partir do qual a transação é alerta |
| `CORTE_BAIXA` | 300 | `src/painel/score.py` | fim da faixa baixa |
| `CORTE_INTERMEDIARIA` | 700 | `src/painel/score.py` | fim da faixa intermediária |
| `MAX_ANALISES` | 20 | `src/painel/pipeline.py` | análises guardadas |
| `BLOCO` | 20.000 | `src/painel/pipeline.py` | transações por bloco da pontuação; o cancelamento para no fim do bloco |
| `MAX_ENVIADOS` | 10 | `src/painel/datasets.py` | datasets enviados guardados |
| `MAX_EXTRAS` | 20 | `src/painel/datasets.py` | colunas extras guardadas |
| `LINHAS_POR_BLOCO` | 200.000 | `src/painel/datasets.py` | linhas por bloco da validação |
| `TAMANHO_PAGINA_PADRAO` | 50 | `src/painel/armazenamento.py` | linhas por página da tabela |
| `TAMANHO_PAGINA_MAX` | 200 | `src/painel/armazenamento.py` | maior página |
| `MAX_CONTAS_RISCO` | 10 | `src/painel/armazenamento.py` | contas prioritárias |
| `GRAFO_PROFUNDIDADE_PADRAO` | 2 | `src/painel/armazenamento.py` | saltos do grafo ao abrir |
| `GRAFO_PROFUNDIDADE_MAX` | 3 | `src/painel/armazenamento.py` | saltos do grafo no máximo |
| `GRAFO_FRONTEIRA` | 300 | `src/painel/armazenamento.py` | contas exploradas por salto |
| `GRAFO_MAX_NOS` | 30 | `src/painel/armazenamento.py` | contas desenhadas |
| `GRAFO_MAX_ARESTAS` | 60 | `src/painel/armazenamento.py` | arestas desenhadas |
| `TTL_S` | 150 | `src/painel/sessoes.py` | segundos sem pulso até a sessão expirar |
| `PULSO_S` | 15 | `src/painel/sessoes.py` | segundos entre pulsos da aba |
| `VALOR_MINIMO_PADRAO` | 1 | `src/painel/api.py` | valor mínimo inicial do recorte |
| `LIMITE_PERGUNTA` | 300 | `src/painel/assistente.py` | caracteres da pergunta ao assistente |
| `MAX_ALERTAS` | 10 | `src/painel/contexto_sentinel.py` | alertas no contexto do Sentinel AI |
| `MAX_CONTAS` | 10 | `src/painel/contexto_sentinel.py` | contas no contexto do Sentinel AI |
| `MAX_ITENS` | 12 | `src/painel/contexto_sentinel.py` | itens por lista no contexto do Sentinel AI |

## 12. Segurança e privacidade

- **Só local.** O servidor escuta em `127.0.0.1`. Pedidos com `Host` externo são recusados (contra DNS rebinding);
  em `/api`, uma `Origin` diferente da própria página recebe 403, e escrita entre sites é barrada por
  `Sec-Fetch-Site`. Nunca há `Access-Control-Allow-Origin: *` (`src/seguranca_local.py`).
- **Sem caminho de arquivo nas rotas.** O nome enviado é só um rótulo; no disco o arquivo é `dados.csv` ou
  `dados.zip`, numa pasta com identificador gerado pelo servidor.
- **Chaves.** Ficam no `.env` (ignorado pelo Git), nunca aparecem na tela nem nos logs; o inicializador do Windows
  pede o token com digitação oculta.
- **O que sai da máquina.** Nada, no modo local. Com chave **e** autorização marcada na aba, vai ao provedor só o
  contexto verificado da análise aberta, com limites (até 10 alertas, 10 contas, 12 itens). A tela mostra o que vai
  junto com cada pergunta.
- **Logs** não guardam contas, linhas do dataset, chaves nem caminhos da máquina.
- **Sessão não é login.** Ela organiza o uso da análise; não autentica ninguém.

## 13. Estado e próximos passos

- **O que funciona hoje**, com a evidência de cada item: [`ESTADO_DE_FUNCIONAMENTO.md`](projeto/ESTADO_DE_FUNCIONAMENTO.md).
- **O que mudou em cada versão**: [`CHANGELOG.md`](../CHANGELOG.md).
- **Para onde o projeto pode ir sem sair do foco**, por frente e horizonte: [`MAPA_DE_EVOLUCAO.md`](projeto/MAPA_DE_EVOLUCAO.md).
- **O que vem depois**, item por item e por classe de mudança: [`ROADMAP.md`](projeto/ROADMAP.md).
- **O que está errado no treino e na avaliação do modelo, e em que ordem corrigir**:
  [`TRILHA_DO_MODELO.md`](projeto/TRILHA_DO_MODELO.md).
- **Por que as escolhas foram feitas**: [`decisoes/`](decisoes/README.md).
- **Retrato de 07/12/2026**, com as divergências encontradas: [`PANORAMA.md`](projeto/PANORAMA.md).

## 14. Glossário

| termo | significado |
|---|---|
| Alerta | Transação com score 701 ou mais (valor bruto ≥ limiar). Pedido de atenção, não veredito |
| AML | *Anti-money laundering*, prevenção à lavagem de dinheiro |
| Cenário | Origem dos dados de um modelo: estrangeiro (IBM AML) ou brasileiro (gerador da equipe). Cada cenário tem o próprio modelo, e a análise usa o do cenário dos formatos de pagamento do arquivo ([decisão 0004](decisoes/0004-um-modelo-por-cenario.md)) |
| Conta | Par `banco-conta` |
| Conta em foco | Conta escolhida na Investigação; centro do grafo |
| Contas prioritárias | Contas ordenadas pela quantidade de transações com alerta no recorte |
| Faixa | Baixa (0–300), intermediária (301–700) ou alta (701–1000) |
| Histórico incompleto | Transação de conta com menos de 72 h de passado no arquivo; tende a ter score menor |
| HI-Small | Dataset sintético do IBM AML usado no treino e no teste |
| LI-Small | Outro dataset sintético do IBM AML, com menos lavagem e contas diferentes; usado para medir o modelo fora do mundo de treino |
| ID de exibição | Número sequencial (TX-000001…) dado pela ordem cronológica; não é o ID original |
| Limiar | Valor bruto 0,0910, escolhido na validação, que vira o score 701 |
| Manifesto | `manifesto.json` da análise: status, etapas, contagens, versão do sistema, versão e limiar do modelo |
| Motivos verificáveis | Fatos conferíveis por regras fixas; não explicam a decisão do modelo |
| Point-in-time | Calculado só com o que aconteceu antes da transação |
| Recorte | Conjunto de transações que passa pelos filtros; vale para todas as vistas |
| Score | Índice de prioridade de 0 a 1000; não é probabilidade |
| Sentinel AI | Motor interno do Assistente de dúvidas que usa Gemini ou Anthropic |
| Sessão | Vínculo da aba com o servidor, mantido por pulso; não é login |
| Valor bruto | Saída do modelo entre 0 e 1, não calibrada |
