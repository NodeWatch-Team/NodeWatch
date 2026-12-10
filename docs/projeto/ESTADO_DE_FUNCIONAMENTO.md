# Estado de funcionamento do NodeWatch

O que funciona hoje, como isso foi verificado e o que ainda não foi verificado. Este é o retrato a conferir antes
de documentar, apresentar ou mudar o sistema.

**Atualizado em 07/12/2026.** Diagnóstico feito na branch `Modelagem-RN`, a partir do commit `a5f010b`, no Windows 11
com Python 3.15.2. Repita a verificação (seção 5) a cada semestre, antes de cada entrega e quando o sistema mudar.

**Atualização de 08/12/2026:** R26, R27 e R28 corrigidos (seção 4), e a suíte rodou também em Ubuntu, num clone limpo
(linha CI da seção 2).
Depois veio o R33. A versão do sistema aparece no `/health`, no início do servidor, no manifesto de cada análise nova
e em Dados técnicos, no detalhe da transação. Isso foi conferido no ambiente de teste com uma análise nova e com
uma antiga, que mostra "—".
Também em 08/12/2026, a validade das métricas do modelo entrou na matriz como ressalva (seção 2, linha "Modelo"), com
o plano na [trilha de melhoria do modelo](TRILHA_DO_MODELO.md).
Ainda em 08/12/2026, a etapa M0 da trilha mediu a variação do modelo entre sementes (linha "Modelo"), e o gerador de
dados brasileiros passou pelo painel no ambiente de teste (linha "Pesquisa").
Em 09/12/2026, a decisão 0003 trouxe o protocolo de treino e avaliação, e o treino ganhou a opção
`separar_por_tentativa` (linha "Treino (CLI)"). O painel e o modelo distribuído não mudaram.
Ainda em 09/12/2026, o estudo dos dois cenários treinou modelos no IBM AML e nos dados do gerador brasileiro (linha
"Pesquisa"). O modelo de cada cenário não serve ao outro. Depois, o gerador passou para a versão 0.2.0. Os arquivos
dela passam na validação do painel (teste automatizado), mas ainda não foram analisados no painel. Por fim, a BR0
mediu a referência do modelo brasileiro (linha "Pesquisa"), na 0.2.0 e de novo na 0.3.0, que corrigiu as
transferências isoladas.
Também em 09/12/2026 veio o código da etapa 2 da decisão 0004: um modelo por cenário e a escolha do modelo pelo
arquivo (linha "Modelo", RN-M13). Foi conferido no ambiente de teste com um modelo brasileiro de demonstração,
treinado ali e fora do Git. O modelo distribuído não mudou, e com ele sozinho o painel dá os mesmos alertas de antes.
Depois, o treino passou a ler os mundos do gerador (`treinar --cenario brasil`; linha "Treino (CLI)"). Foi
conferido em mundos pequenos com sementes de teste. Na BR1, etapa 1 da decisão 0004, o mesmo comando treinou o
candidato brasileiro nos mundos de desenvolvimento 301, 303 e 304, fora do painel e de `modelos/`. Na confirmação
única (etapa 3), esse candidato teve AP sem continuação de 0,447 nos mundos 901 a 905, e o modelo do IBM, de 0,018,
sem nenhum alerta (linha "Pesquisa"). Na etapa 4, esse modelo foi distribuído em `modelos/brasil/` (linha
"Modelo"). No ambiente de teste, um arquivo do gerador usou o modelo brasileiro, e o arquivo IBM de 5 mil transações
continuou com o modelo do IBM e os mesmos 143 alertas.

| status | significado |
|---|---|
| **Funciona** | Executado de ponta a ponta nesta data, com o resultado esperado |
| **Funciona com ressalva** | Funciona, mas tem um defeito pequeno registrado no ROADMAP |
| **Quebrado** | Não faz o que deveria (nenhum item hoje) |
| **Não verificado** | Não foi possível executar nesta data; o motivo e o que cobre a lacuna estão na tabela |

## 1. Resumo

- **Tudo o que o analista usa funciona.** Envio, validação, análise, Visão geral, Investigação com grafo,
  Transações, Detalhes, Operação e Assistente no modo local foram executados no ambiente de teste e no servidor
  real.
- **Suíte automatizada verde**: 319 testes no início do diagnóstico, com cobertura de 87% das linhas de `src/` e
  `scripts/`. Os testes de documentação criados depois somam ao total (veja o selo do README).
- **Três defeitos achados e corrigidos** no mesmo dia: o script de imagens do site regredia capturas, as docstrings
  citavam scripts removidos e o banner do servidor e o inicializador falavam em "fraude" (seção 4).
- **Não verificado**: Sentinel AI com chave real, Linux e macOS, leitor de tela, treino com o HI-Small real e
  `iniciar.bat` por duplo clique.

## 2. Funcionalidades

| área | funcionalidade | status | como foi verificado | evidência |
|---|---|---|---|---|
| Servidor | Sobe em `127.0.0.1:5000`, instala e confere o modelo | Funciona | `python src/servidor.py` | `[OK] Modelo de ML pronto: lavagem-20261102T083253Z (já instalado)` |
| Servidor | `/health` | Funciona | Chamada HTTP | 200, provedor `gemini`, `apiKeyConfigured: false`; em 08/12/2026, também `version: 1.0.1` |
| Segurança | Só host local e mesma origem | Funciona | Testes | `test_sessao_e_acesso.py` (17 testes) |
| Sessão | Abrir, pulso de 15 s, expirar em 150 s, encerrar | Funciona | API ponta a ponta + testes | Política lida em `/sessao`; `test_pulso_renova_e_a_sessao_expira_sem_ele` |
| Datasets | CSV com erros recusado com explicação | Funciona | API ponta a ponta | Status `invalido`, problemas com coluna, linha, valor e correção |
| Datasets | CSV em português com linhas recusadas | Funciona | API ponta a ponta | `transacoes_inventadas.csv`: 15 lidas, 12 válidas, 3 recusadas (de propósito, para o tutorial) |
| Datasets | ZIP no formato IBM | Funciona | API ponta a ponta | Válido; análise concluída com 2 pontuadas |
| Datasets | Datasets do servidor | Funciona | Servidor real | Os dois exemplos de `dados/exemplos/` aparecem na lista |
| Análise | Análise completa com rótulo | Funciona | Navegador, ambiente de teste | 5.000 pontuadas, 143 alertas, precisão 6,3% e recall 15,5% do arquivo, 3,7 s (1.352 tx/s; 2.095 tx/s só a pontuação) |
| Análise | Sem rótulo, métricas do arquivo indisponíveis | Funciona | API ponta a ponta | "Este dataset não tem rótulo de lavagem." |
| Análise | Assumir por outra aba e cancelar | Funciona | API ponta a ponta (200 mil linhas) | Status `cancelada`, parcial de 20.005 de 200.000 |
| Visão geral | Leitura do recorte, faixas, contas, formatos | Funciona | Navegador | 4.873 de 5.000 no recorte (valor mínimo 1 tira 127); faixas 4.432 / 298 / 143 |
| Investigação | Contas prioritárias | Funciona | Navegador em 1280, 768 e 375 px | ID da conta em uma linha nas 10 contas; corrigido em `0016f5f` (R26) |
| Investigação | Grafo da conta em foco | Funciona | Navegador | 2 saltos, "30 de 486 contas · 60 de 3.196 arestas", agrupar, valores, ordem no tempo |
| Transações | Tabela, ordenação, colunas, paginação | Funciona | Navegador | 4.873 registros, 98 páginas, 8 de 16 colunas |
| Transações | Detalhe da transação | Funciona com ressalva | Navegador | Previsão, origem e destino, motivos; ainda mostra "sugestão de recusa ou bloqueio" na faixa (R01) |
| Detalhes | Score e metodologia, Legenda | Funciona | Navegador | 5 blocos em cada aba |
| Operação | Desempenho, logs do sistema e de ML, métricas oficiais | Funciona | Navegador | RAM e CPU a cada 3 s; latências por operação |
| Assistente | Modo local | Funciona | Navegador | Mostra o que vai junto; responde com os números da análise. Pergunta com duas intenções recebe um parágrafo por parte; corrigido em `6f25aec` (R28) |
| Assistente | Verificar conexão sem chave | Funciona | API ponta a ponta | Estado `nao_configurado`, categoria `sem_chave`, ação "Defina GEMINI_API_KEY…" |
| Assistente | Sentinel AI com chave real (Gemini e Anthropic) | Não verificado | Sem chave nesta data | Erros e montagem do contexto cobertos por `test_sentinel_erros.py` e `test_assistente_sentinel.py` (R09) |
| Modelo | Provisionamento e SHA-256 | Funciona | `python -m src.ml.provisionamento --sem-download` | OK; download pela `URL_PADRAO` conferido em 07/12/2026 (R02) |
| Modelo | Um modelo por cenário e escolha pelo arquivo (RN-M13) | Funciona | Ambiente de teste, em 09/12/2026, primeiro com um modelo brasileiro de demonstração (fora do Git) e depois com o modelo distribuído + testes | Com o modelo distribuído (`lavagem-brasil-20261209T220530Z`), um arquivo do gerador 0.3.0 sem rótulo (67.747 transações) usou o modelo brasileiro, com 34 atributos, 681 alertas e o motivo "67.747 de 67.747 linhas têm formato de pagamento visto no treino do modelo do cenário brasileiro". As métricas históricas mostram a confirmação nos mundos 901 a 905, inclusive a AP sem continuação (44,7%). O arquivo IBM (5.000) continuou com o modelo do IBM e os mesmos 143 alertas das análises anteriores. Testes: `test_escolha_modelo.py`, `test_cenarios.py`, `test_provisionamento_cenarios.py`, `test_representacao_g2.py` |
| Modelo | Modelo brasileiro distribuído (etapa 4 da decisão 0004) | Funciona | `python -m src.ml.provisionamento --sem-download`, em 09/12/2026, e `test_manifesto_do_modelo_brasileiro_confere_com_o_arquivo_distribuido` | Duas linhas de OK no início, uma por cenário. O arquivo de `modelos/brasil/` dá os mesmos scores do modelo congelado nos mundos 901 a 905 (diferença máxima de 3e-16). Medido só em dados do gerador da equipe ([confirmação](../../pesquisa/trilha_modelo/CONFIRMACAO_BR_RELATORIO.md)) |
| Modelo | Validade das métricas publicadas | Funciona com ressalva | Leitura dos relatórios | Teste do HI-Small consultado três vezes, sem separação por tentativa e com uma semente só; nunca medido num conjunto não consultado. Plano: [trilha do modelo](TRILHA_DO_MODELO.md). Na M0 (08/12/2026), só pela semente, a AP de validação vai de 0,472 a 0,498, e o distribuído (0,499) é o topo da faixa ([relatório](../../pesquisa/trilha_modelo/M0_RELATORIO.md)) |
| Pesquisa | Gerador de dados brasileiros inventados, no painel | Funciona | Ambiente de teste, em 08/12/2026, com a versão 0.1.0 | 128.402 transações validadas e pontuadas. Com os formatos brasileiros, nenhum alerta e aviso de formatos fora do treino; com os formatos do IBM, 7.256 alertas e precisão de cerca de 2,2% ([gerador](../../pesquisa/gerador_brasil/README.md)) |
| Pesquisa | Estudo dos dois cenários: modelos treinados no IBM AML e no gerador brasileiro, cada um medido nos dois | Funciona | Execução registrada, em 09/12/2026 (35 minutos) | O modelo de cada cenário não serve ao outro: AP sem continuação de 0,018 do modelo do IBM no mundo brasileiro, contra 0,575 do modelo brasileiro. Não muda o painel nem o modelo distribuído ([relatório](../../pesquisa/trilha_modelo/DOIS_CENARIOS_RELATORIO.md)) |
| Pesquisa | BR0: referência do modelo brasileiro no gerador | Funciona | Duas execuções registradas, em 09/12/2026 (6 minutos cada) | Na 0.3.0, AP sem continuação de 0,419 (amplitude de 0,056), com transferências isoladas difíceis, como no IBM ([relatório](../../pesquisa/trilha_modelo/BR0_03_RELATORIO.md)). A primeira rodada, na 0.2.0, deu 0,556, otimista porque as isoladas eram fáceis demais |
| Pesquisa | Confirmação única do modelo brasileiro (etapa 3 da decisão 0004) | Funciona | Execução registrada, em 09/12/2026 (5 minutos), nos mundos 901 a 905 do gerador 0.3.0 | O C1 congelado na BR1 teve AP sem continuação de 0,447 (de 0,407 a 0,502), contra 0,018 do modelo do IBM, que não deu nenhum alerta. A conferência cruzada pelo `avaliar --cenario brasil` deu os mesmos números. Não muda o painel nem `modelos/` ([relatório](../../pesquisa/trilha_modelo/CONFIRMACAO_BR_RELATORIO.md)) |
| Treino (CLI) | Ajuda, `tarefas`, `prever` | Funciona | Linha de comando | `tarefas`: "lavagem: treinada"; `prever` no exemplo IBM: 2 previsões |
| Treino (CLI) | `auditar`, `treinar`, `avaliar` com o HI-Small | Não verificado | Precisa do HI-Small e do `ml_config.local.toml` | Cobertos por `test_treino_cli.py` com dados sintéticos |
| Treino (CLI) | `treinar` e `avaliar --cenario brasil`, a partir dos mundos do gerador (decisão 0004) | Funciona em dados sintéticos | Ensaio em pasta temporária, em 09/12/2026, e `test_treino_brasil.py`, com mundos pequenos de sementes de teste; na BR1, em 09/12/2026, com os mundos 301, 303 e 304 de 56 dias | Modelo G2 de 34 atributos em `artefatos_ml/brasil/`, achado pelo provisionamento e pelo painel, com as métricas lidas como "mundos de avaliação"; o modelo do IBM não muda. Na BR1, o modelo treinado por este comando repetiu a AP medida pelo script de pesquisa, sem diferença. Ele fica em `artefatos_ml/trilha_modelo/br1/`, fora do painel, até a confirmação |
| Treino (CLI) | `separar_por_tentativa = true` (decisão 0003) | Não verificado com o HI-Small | Rodar no HI-Small consultaria o teste de novo com `avaliar` | Coberto por `test_protocolo.py` com dados sintéticos e arquivo de padrões; a mesma separação foi usada na M0, só na validação |
| Scripts | `scripts/gerar_exemplos.py` | Funciona | Execução | Arquivos idênticos aos versionados |
| Scripts | `scripts/site/preparar_imagens.py` | Funciona (corrigido) | Execução + teste | Corrigido em `8e5741b`; `test_imagens_do_site.py` |
| Scripts | `scripts/docs/gerar_pdf.py` | Funciona | Execução | Manual com 33 páginas e apresentação com 19, com todas as figuras |
| Inicialização | `iniciar.sh` | Funciona com ressalva | `bash -n` (sintaxe) | Não executado em Linux nem macOS (R30) |
| Inicialização | `iniciar.bat` | Não verificado | Abre o navegador e prende o terminal | As etapas (.venv, pip, provisionamento, servidor, `/api/painel/estado`) são cobertas por `test_rotas_e_inicio.py`; falta o duplo clique (R30) |
| Site | 7 seções e 3 demonstrações | Funciona | Navegador | Sem erros no console |
| CI | GitHub Actions | Não verificado | Só roda depois do push | YAML válido; matriz Windows e Ubuntu com Python 3.14 e 3.15 (`03b09b6`) |
| CI | Suíte em Linux | Funciona | Clone limpo no Ubuntu (WSL), Python 3.14.4, em 08/12/2026 | 388 aprovados e 3 pulados (sem Node no WSL); um teste dependia do CRLF do Windows e foi corrigido em `561acd5` |
| Acessibilidade | Leitor de tela, `forced-colors`, movimento reduzido | Não verificado | Precisa de NVDA ou Narrador | R10 |

## 3. Testes e cobertura

**Testes por área** (no início do diagnóstico, 319 no total):

| pasta | arquivos e quantidade |
|---|---|
| `testes/ml/` (72) | financeiro 8, formatos e resultados 8, HI-Large 15, incremental 10, inferência determinística 3, provisionamento 17, referência financeira 9, CLI de treino 2 |
| `testes/painel/` (247) | ambiente de teste 5, API 13, armazenamento 42, assistente e Sentinel 13, datasets 23, exibição 6, revisão da interface 8, log da análise 25, ordem, valor e score 15, pipeline 17, rotas e início 18, score 23, erros do Sentinel 22, sessão e acesso 17 |
| `testes/documentacao/` (criada em 07/12/2026) | links e caminhos citados nos `.md`, imagens do site, termos proibidos de comunicação (RN-C03) |

**Cobertura de linhas** (`src/` e `scripts/`, 87% de 5.032 linhas):

| faixa | módulos |
|---|---|
| 100% | `formatos`, `resultados_oficiais`, `score` |
| 94% a 99% | `preparacao` 99, `incremental` 96, `armazenamento` 96, `config` 96, `serializacao` 96, `pipeline` 95, `avaliacao` 95, `api` 94, `datasets` 94, `sessoes` 94, `seguranca_local` 94 |
| 83% a 93% | `tipologias` 93, `relatorio` 91, `contexto_sentinel` 90, `util` 88, `modelos` 87, `ingestao` 84, `sentinel_ia` 84, `experimentos` 84, `provisionamento` 83 |
| abaixo de 80% | `tempo` 80, `cli` 79, `sistema` 77, `assistente` 72, `servidor` 69, `previsao` 69, `ambiente_teste` 66, `auditoria` 53, `esquemas` 41 |
| 0% nos testes, verificados rodando | `modelo_ativo` (só roda no servidor real), `gerar_exemplos` |

Os testes mais lentos são os de concorrência do log da análise (cerca de 10 s), a escrita atômica do pipeline (8 s)
e o estado incremental (7 s). A suíte inteira leva cerca de 2 minutos.

## 4. Defeitos e pendências

**Corrigidos em 07 e 08/12/2026** (branch `Modelagem-RN`):

| defeito | correção |
|---|---|
| `preparar_imagens.py` trocava as capturas atuais do site pelas antigas e gerava uma imagem que o site não usa | `8e5741b`: capturas atuais copiadas sem mudança; teste `test_imagens_do_site.py` |
| Docstrings citavam o script de eventos removido, o "processamento de eventos" e a pasta antiga dos scripts do HI-Large | `de7314b` |
| Banner do servidor ("Análise de Fraudes") e inicializador ("FRAUD DETECTION") contrariavam RN-C03 | `694db74`; teste `test_comunicacao.py` |
| ID da conta quebrava em 4 ou 5 linhas na lista de contas prioritárias em 1280 px (R26) | `0016f5f`; teste `test_interface_revisao.py` |
| Capturas do site e da apresentação mostravam a interface antiga (R27) | `9c08145`; teste de dimensões em `test_imagens_do_site.py` |
| Assistente local respondia a uma só intenção por pergunta (R28) | `6f25aec`; teste `test_assistente_responde_a_cada_parte_de_uma_pergunta_com_duas_intencoes` |

**Pendentes** (no [ROADMAP](ROADMAP.md)):

| item | o quê |
|---|---|
| R01 | Texto das faixas no detalhe da transação ("sugestão de recusa ou bloqueio") |
| R09 | Sentinel AI com chave real |
| R10 | Acessibilidade com leitor de tela |
| R29 | Diários das Sprints de LFA com o nome do Scrum Master por preencher (só os autores decidem) |
| R30 | `iniciar.bat` por duplo clique e `iniciar.sh` em Linux ou macOS |

## 5. Como repetir a verificação

**1. Suíte e cobertura**

```powershell
.venv\Scripts\python.exe -m pytest -q --durations=15
.venv\Scripts\python.exe -m compileall -q src scripts pesquisa testes
```

Para a cobertura, instale o `coverage` fora do `.venv` (por exemplo, com `pip install --target <pasta> coverage`
e `PYTHONPATH=<pasta>`) e rode `python -m coverage run --source=src,scripts -m pytest -q` seguido de
`python -m coverage report`.

**2. Ambiente de teste** (porta 5001, pasta `artefatos_teste/`, não mexe em `artefatos_ml/`):

```powershell
.venv\Scripts\python.exe scripts/ambiente_teste.py --porta 5001
```

Roteiro no navegador:
1. Enviar um CSV com erro e ver os problemas.
2. Validar e analisar um dataset rotulado.
3. Percorrer Visão geral, Investigação (contas e grafo), Transações (filtro, ordenação, página, detalhe) e Detalhes.
4. Abrir a gaveta Operação.
5. Perguntar ao Assistente no modo local.
6. Iniciar uma análise grande, assumir por outra aba e cancelar.
7. Conferir o console do navegador.

**3. Servidor real e modelo**

```powershell
.venv\Scripts\python.exe -m src.ml.provisionamento --sem-download
.venv\Scripts\python.exe src/servidor.py
```

**4. Linha de comando e scripts**

```powershell
.venv\Scripts\python.exe -m src.treino.cli tarefas
.venv\Scripts\python.exe -m src.treino.cli prever --help
.venv\Scripts\python.exe scripts/gerar_exemplos.py
git status --short dados/exemplos
```

**5. O que fica para a equipe**
- Sentinel AI com chave real (R09).
- Leitor de tela (R10).
- `iniciar.bat` por duplo clique e `iniciar.sh` fora do Windows (R30).
- Treino com o HI-Small.

Registre o resultado atualizando este documento: troque a data, ajuste a matriz e mova os itens resolvidos para
"Corrigidos".
