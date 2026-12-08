# Panorama do NodeWatch

> **Nota (07/12/2026).** Depois deste retrato, `docs/` foi reorganizada (decisão 0002): manual, painel,
> Sentinel AI e inicializador foram para `docs/guias/`, a apresentação e o site para `docs/apresentacao/`, e
> capturas e marca para `docs/img/`. O catálogo de regras de negócio passou a ser a seção 9 de
> `docs/DOCUMENTO_PRINCIPAL.md`, com os mesmos identificadores. Os caminhos citados aqui já são os novos; os fatos
> não mudaram.

Foto do projeto em **07/12/2026**, tirada da `main` no commit `5453187` (18/11/2026; nenhum commit depois disso).
Serve para saber o que existe, em que situação está, o que deve ficar como está e o que precisa de revisão.

| Marca | Significado |
|---|---|
| **Verificado agora** | Executado em 07/12/2026 para este documento. |
| **Documentado** | Lido na documentação ou no código, sem executar de novo. |

Regras de negócio: [`DOCUMENTO_PRINCIPAL.md`, seção 9](../DOCUMENTO_PRINCIPAL.md#9-regras-de-negócio). Escopo e como propor mudanças:
[`ESCOPO_E_DIRETRIZES.md`](ESCOPO_E_DIRETRIZES.md). Trabalho futuro: [`ROADMAP.md`](ROADMAP.md).

---

## 1. Identidade

| | |
|---|---|
| **O que é** | Painel local de triagem para prevenção à lavagem de dinheiro (AML): pontua transações com um modelo de ML e ajuda o analista a decidir **o que investigar primeiro** |
| **O que não é** | Sistema de bloqueio, aprovação ou pagamento; detector de fraude em geral; sistema de produção |
| **Usuário** | Analista de prevenção à lavagem de dinheiro |
| **Natureza** | Protótipo acadêmico de Ciência da Computação, orientado pela Profa. Dra. Andrea Ono Sakai |
| **Disciplinas** | Teoria dos Grafos (entregas E1 a E3, como **Grupo 4**) e Linguagens Formais e Autômatos (RFC e sprints, como **Grupo 1**) |
| **Equipe** | Caio Winkler Marangoni, Guilherme Lombardi, Guilherme Liborio Camargo, Ryan dos Santos Veloso |
| **Repositório** | `github.com/NodeWatch-Team/NodeWatch` (licença MIT) |
| **Site** | `nodewatch-team.github.io/NodeWatch` (GitHub Pages, a partir da raiz da `main`) |
| **Dados de treino** | IBM AML HI-Small: sintético, CDLA-Sharing-1.0, **fora do repositório** |

## 2. Linha do tempo

| Quando | O que aconteceu |
|---|---|
| 16/03/2026 | E1 (Teoria dos Grafos): proposta com multigrafo direcionado, DFS de ciclos, centralidade e SCC sobre o PaySim |
| 13/04 e 10/05/2026 | E2 (arquitetura e backlog) e E3 (MVP com linha de comando, painel estático e Sentinel AI). Primeiro commit: 04/05/2026 |
| Out–Nov/2026 | Camada de ML com o IBM AML HI-Small; modelo `lavagem-20261102T083253Z` (02/11); painel do analista; avaliação do HI-Large em `pesquisa/` |
| 15/11/2026 | [Decisão 0001](../decisoes/0001-grafos-e-ml.md): o modelo usa só estrutura de 1 salto e o grafo do painel serve à investigação. RFC v1.0 congelado como especificação-base |
| 16–17/11/2026 | Simplificação: envio sem limite de tamanho, fim do arquivo de padrões, remoção da interface antiga, da linha de comando de grafos, do processamento de eventos e da telemetria de rede; modelo reempacotado (38,8 → 3,0 MB, scores idênticos); reorganização das pastas |
| 17–18/11/2026 | Site em 7 blocos, design Carbon e camada visual "viva" |
| 07/12/2026 | Este panorama |

## 3. O que existe hoje

| Componente | Onde | Situação |
|---|---|---|
| Painel do analista (Análise, Visão geral, Investigação, Transações, Detalhes, Operação) | `interface/painel.html`, `interface/assets/` (React 18 vendorizado, sem build) | Implementado; verificado em 17/11/2026 |
| Servidor Flask (painel em `/`, API em `/api/painel/*`, `/health`) | `src/servidor.py`, `src/painel/api.py` | Implementado; testes passando |
| Acesso só local | `src/seguranca_local.py` | Implementado; testes passando |
| Sessão da aba (pulso de 15 s, expira em 150 s) | `src/painel/sessoes.py` | Implementado; testes passando |
| Envio e validação de datasets | `src/painel/datasets.py`, `src/ml/formatos.py` | Implementado; testes passando |
| Pipeline da análise (5 etapas, cancelamento, parcial) | `src/painel/pipeline.py` | Implementado; testes passando |
| Atributos (49, *point-in-time*), em lote e incrementais | `src/ml/preparacao.py`, `src/ml/incremental.py` | Implementado; equivalência testada |
| Modelo distribuído (Random Forest) com SHA-256 | `modelos/`, `src/ml/provisionamento.py` | Implementado; testes passando |
| Score 0–1000, faixas, motivos | `src/painel/score.py`, `src/ml/previsao.py` | Implementado; testes passando |
| Resultados em SQLite, filtros, contas, grafo da conta em foco | `src/painel/armazenamento.py` | Implementado; testes passando |
| Operação (CPU, RAM, latência, logs JSONL) | `src/painel/sistema.py` | Implementado; testes passando |
| Assistente de dúvidas (modo local e Sentinel AI) | `src/painel/assistente.py`, `contexto_sentinel.py`, `src/sentinel_ia.py` | Modo local testado; **com chave real, não confirmado** desde 17/11/2026 |
| Treino e avaliação offline | `src/treino/` (`python -m src.treino.cli`) | Implementado; teste de ponta a ponta com dados sintéticos; treino real não refeito |
| Pesquisa (HI-Large, atributos de grafo) | `pesquisa/` | Só estudo; não entra no sistema |
| Ambiente de teste isolado (porta 5001) | `scripts/ambiente_teste.py` | Implementado; testado |
| Inicializadores | `iniciar.bat`, `iniciar.sh`, `scripts/iniciar_nodewatch.ps1` | Implementado; testados |
| Site de apresentação | `index.html`, `site-assets/` | Publicado pelo GitHub Pages |
| Documentação | `README.md`, `docs/` | Ver seção 7 (divergências) |

**Removido em 17/11/2026** (continua no histórico do Git até o commit `1a7a119`): interface antiga, linha de comando
e algoritmos de grafos (DFS, Kosaraju, centralidade, fan-in/fan-out), processamento de eventos, telemetria de rede e a
fusão rede-transação, rotas antigas de ML e de chat.

**Não existe:** fonte de dados ao vivo, autenticação, integração bancária, XGBoost no código, explicação por
transação do modelo, retomada de análise interrompida.

## 4. Números de referência

| Número | Valor | Origem |
|---|---|---|
| Testes | **319 aprovados** em 74 s (247 do painel, 72 do ML) | Verificado agora (`python -m pytest -q`) |
| Arquivos versionados | 259 | Verificado agora (`git ls-files`) |
| Versão do modelo | `lavagem-20261102T083253Z` | `modelos/MANIFESTO_MODELO.json` |
| Atributos | 49 (27 de comportamento, 7 de formato, 15 de moeda) | `modelos/metadados_modelo.json` |
| Limiar | 0,0910 (máximo F1 na validação), equivale ao score 701 | `modelos/metadados_modelo.json`, `src/painel/score.py` |
| Teste (09–10/09/2022) | AP 0,464; precisão 0,627; recall 0,407; 2,7 falsos alertas por 10 mil | `modelos/resultados/avaliacao_lavagem.json` |
| Recall por grupo | tipologias 0,55–0,72; positivos sem padrão 0,02 | idem |
| Modelo distribuído | 3,0 MB; servidor com o modelo carregado ≈ 210 MB | `modelos/README.md` |
| Análise de 200 mil transações | ≈ 46 s | `docs/guias/COMO_FUNCIONA_O_NODEWATCH.md`, 13.5 |
| Versões fixadas | Python 3.14.0, scikit-learn 1.9.1, NumPy 2.5.4, pandas 3.1.0, joblib 1.6.0 | `requirements-ml.txt` |

## 5. Mapa do repositório e cuidados de cada pasta

| Pasta | Papel | Cuidado ao mexer |
|---|---|---|
| `src/painel/` | API, pipeline, datasets, SQLite, score, sessões, assistente, operação | Regras RN-D, RN-S, RN-I, RN-E, RN-A |
| `src/ml/` | Atributos, modelo, inferência, instalação do modelo (usado pelo servidor) | Lote e incremental mudam juntos (RN-M04) |
| `src/treino/` | Treino e avaliação, só pela linha de comando | Nunca chamado pelo servidor (RN-M01) |
| `interface/` | Painel (React sem build, SVG próprio) | Sem CDN e sem dependência nova (RN-O05); ponto único `EXIBIR` em `painel-base.js` |
| `modelos/` | Modelo distribuído, manifesto, metadados e avaliação | **Não converter fim de linha** (`.gitattributes`); mudar só com `--preparar-distribuicao` e os três arquivos no mesmo commit |
| `dados/exemplos/` | Transações inventadas para o tutorial | O resto de `dados/` é ignorado pelo Git |
| `testes/` | Painel e ML, todos com dados sintéticos | Nenhum teste pode exigir o HI-Small nem chave de API |
| `scripts/` | Inicializador do Windows, ambiente de teste, exemplos, imagens do site | `.sh` sempre com LF; depois de trocar captura, `python scripts/site/preparar_imagens.py` |
| `pesquisa/` | Estudos que não entram no modelo distribuído | Não importar a partir de `src/` |
| `docs/academico/` | Entregas, RFC e sprints, como foram escritos | **Não editar** |
| `docs/decisoes/` | Registro de decisões numeradas | Atualização entra como nota datada no topo, sem apagar o original |
| `docs/` (demais) | Manual, painel, Sentinel AI, ML, apresentação, site | PDFs gerados por `scripts/docs/gerar_pdf.py` |
| `index.html`, `site-assets/` | Site (GitHub Pages) | Caminhos `./site-assets/…`, nomes em minúsculas, sem Flask nem CDN (`docs/apresentacao/SITE.md`) |
| `artefatos_ml/`, `artefatos_teste/` | Pastas de trabalho de cada máquina | Ignoradas pelo Git; nunca versionar |

## 6. O que manter

O núcleo abaixo está estável, testado e é o que define o projeto. Mudar qualquer item exige decisão registrada
(ver [`ESCOPO_E_DIRETRIZES.md`](ESCOPO_E_DIRETRIZES.md), seção 4).

1. **O papel do sistema:** prioriza para investigação; não bloqueia, não aprova e não afirma fraude.
2. **O contrato de dados:** dois formatos de transações, validação sem correção silenciosa, conta = `banco-conta`.
3. **O rigor do modelo:** atributos só do passado, rótulo e tipologias fora da entrada, lote = incremental, divisão
   temporal, escolha na validação, SHA-256 antes de carregar.
4. **A escala do score:** 0–1000 ancorada no limiar, alerta a partir de 701, faixas 0–300 / 301–700 / 701–1000.
5. **A investigação em grafo:** sob demanda, da conta em foco, com tetos fixos, moedas nunca somadas e ordem temporal.
6. **A execução controlada:** só o botão Analisar processa; sessão da aba; uma análise por vez; parcial consultável.
7. **O assistente responsável:** local por padrão; externo só com chave e autorização; fatos separados de hipóteses.
8. **Segurança local:** `127.0.0.1`, `Host` e `Origin` conferidos, logs sem dados sensíveis.
9. **A honestidade da comunicação:** números com fonte, dados sintéticos sempre ditos, lista de afirmações proibidas.
10. **A suíte de testes verde** antes de qualquer commit na `main`.

## 7. O que revisar (divergências encontradas em 07/12/2026)

> **Atualização (07/12/2026).** Na branch `Modelagem-RN`, V2 a V9 e V12 foram corrigidos (ROADMAP, R02 a R08). Continuam abertos V1 (decisão da equipe sobre o texto das faixas) e V10 (limites dos motivos); V11 é só registro. A tabela abaixo é a do levantamento, sem alteração.

Nada abaixo foi corrigido neste levantamento. As prioridades e os responsáveis estão no [`ROADMAP.md`](ROADMAP.md).

| # | Onde | O que está | O que fazer | Tipo |
|---|---|---|---|---|
| V1 | `src/painel/score.py` (`FAIXAS`) e a tela | Faixas com "sugestão de aprovação automática" e "sugestão de recusa ou bloqueio", enquanto a regra central diz que o sistema não aprova nem bloqueia (o próprio RFC deixou isso em "pontos para validação humana") | Decidir o texto (ex.: "prioridade baixa", "revisão manual", "investigar primeiro") e registrar como decisão | **Decisão da equipe** |
| V2 | `src/ml/provisionamento.py:72` e `modelos/MANIFESTO_MODELO.json` (`download.url`) | O download de reserva do modelo aponta para `1s4ntos/NodeWatch`; o remoto oficial é `NodeWatch-Team/NodeWatch` | Confirmar o endereço oficial e trocar nos dois lugares (sem mexer no fim de linha do JSON); rodar `testes/ml/test_provisionamento.py` | Correção |
| V3 | `README.md` ("Grupo 4") × site, RFC e sprints ("Grupo 1") | O número do grupo muda conforme a disciplina, mas o leitor não sabe disso | Dizer as duas disciplinas onde o grupo aparece | Texto |
| V4 | Capas de `docs/guias/COMO_FUNCIONA_O_NODEWATCH.md` e `docs/apresentacao/APRESENTACAO_NODEWATCH.md` | Listam cinco integrantes; a equipe atual tem quatro | Corrigir as capas e gerar os PDFs de novo | Texto |
| V5 | `docs/guias/PAINEL_ANALISTA.md` | "177 testes em `testes/painel/`… 385" (hoje: 247 e 319); "os mesmos do processamento de eventos" (removido); limitação "PDFs desatualizados" (os PDFs foram gerados de novo em 17/11/2026) | Atualizar os três trechos | Texto |
| V6 | `docs/apresentacao/SITE.md` | Fonte de "49 e 21 atributos" (o 21 era da telemetria removida); "Estrutura do artigo" com 5 partes, enquanto o `index.html` tem 7 blocos | Atualizar a tabela e a estrutura | Texto |
| V7 | `src/painel/assistente.py` (ajuda "Legenda") | "O botão Legenda, no topo…": a Legenda hoje é a segunda seção da vista Detalhes | Corrigir a resposta local e o teste correspondente, se houver | Correção |
| V8 | `src/sentinel_ia.py:22` | Modelo padrão da Anthropic fixado em `claude-sonnet-4-20250514` | Conferir se ainda está disponível; documentar `SENTINEL_MODEL` e `ANTHROPIC_API_KEY` no `.env.example` | Manutenção |
| V9 | `requirements.txt` | `flask`, `flask-cors`, `anthropic`, `google-genai` e `python-dotenv` só com limite inferior (o ML é fixado); `pytest` aparece nos dois arquivos com regras diferentes | Fixar ou limitar as versões principais | Manutenção |
| V10 | `src/ml/preparacao.py` (motivos) | Dois motivos usam limites p99 dominados por poucas contas (19.667 envios em 24 h e 14.230 destinos) e quase nunca aparecem | Revisar os limites (pendência já registrada no manual, 6.6) | Melhoria, exige decisão |
| V11 | RFC v1.0 (`docs/academico/linguagens_formais_e_automatos/`) | Escrito em 15/11/2026; cita limites de envio, arquivo de padrões, interface antiga e caminhos que mudaram em 16–17/11 | **Não editar** (registro acadêmico). A diferença está em [`ESCOPO_E_DIRETRIZES.md`](ESCOPO_E_DIRETRIZES.md), seção 2.3 | Registro |
| V12 | Repositório | Não há integração contínua: os testes só rodam na máquina de quem lembra de rodar | Criar um fluxo do GitHub Actions com `pytest` | Manutenção |

## 8. Limitações conhecidas (não são defeitos)

Já documentadas e aceitas no escopo atual; estão aqui para ninguém tratá-las como bug nem prometê-las como
resolvidas. Detalhes em `docs/guias/COMO_FUNCIONA_O_NODEWATCH.md`, 13.6.

- Modelo aprendido e medido só em dados **sintéticos**; desempenho em dados reais desconhecido.
- Positivos sem tipologia conhecida: recall de 0,02.
- Cada análise começa sem histórico: primeiras 72 h do arquivo com alertas subestimados (a tela avisa).
- Período de teste já consultado mais de uma vez: os números não são uma avaliação inédita.
- Sem explicação por transação do modelo: os motivos são regras fixas.
- Uma análise por vez; o dataset fica em memória durante a análise (pico de 2,2 GB com 2,08 milhões de linhas).
- Sem autenticação: só `127.0.0.1`.
- Só tema escuro; leitura por leitor de tela não confirmada por voz.
