# NodeWatch

**Priorização de investigações de lavagem de dinheiro com Machine Learning e grafos.**

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB) ![scikit--learn](https://img.shields.io/badge/scikit--learn-1.9.1-F7931E) ![Flask](https://img.shields.io/badge/Flask-3-000000) ![Testes](https://img.shields.io/badge/testes-513%20passando-2EA44F) ![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-blue)

O NodeWatch lê um arquivo de transações financeiras e pontua cada transação com um modelo de Machine Learning.
Há um modelo por cenário, escolhido pelos formatos de pagamento do arquivo: um treinado no IBM AML HI-Small e outro,
para o cenário brasileiro (PIX, TED, boleto), treinado em dados gerados pela própria equipe. Os dois conjuntos são
sintéticos. O analista recebe uma fila de prioridades:
- score de 0 a 1000;
- alertas com motivos verificáveis;
- contas que concentram alertas;
- o grafo de quem enviou e recebeu o dinheiro.

**Ele não bloqueia nem aprova nada**: o score indica o que investigar primeiro, e a decisão é sempre do analista.

Projeto acadêmico de Ciência da Computação, orientado pela Profa. Dra. Andrea Ono Sakai. A mesma equipe é o Grupo 4
em Teoria dos Grafos e o Grupo 1 em Linguagens Formais e Autômatos.
Site de apresentação: [nodewatch-team.github.io/NodeWatch](https://nodewatch-team.github.io/NodeWatch/).

![Painel do analista: visão geral de uma análise](docs/img/painel_visao.jpg)

## Sumário

1. [O problema e a proposta](#o-problema-e-a-proposta)
2. [Funcionalidades](#funcionalidades)
3. [Como funciona](#como-funciona)
4. [Início rápido](#início-rápido)
5. [Formato de entrada](#formato-de-entrada)
6. [Resultados do modelo](#resultados-do-modelo)
7. [Arquitetura e pastas](#arquitetura-e-pastas)
8. [Documentação](#documentação)
9. [Estado atual e próximos passos](#estado-atual-e-próximos-passos)
10. [Desenvolvimento](#desenvolvimento)
11. [Trajetória acadêmica](#trajetória-acadêmica)
12. [Limitações](#limitações)
13. [Equipe e orientação](#equipe-e-orientação)
14. [Licença e dados](#licença-e-dados)

---

## O problema e a proposta

Na prevenção à lavagem de dinheiro, há muito mais transações do que pessoas para investigá-las, e os casos reais são
raros: no HI-Small, 0,11% das transações do período de teste são lavagem. O analista precisa saber **por onde
começar**.

O NodeWatch não tenta decidir. Ele:
- **ordena** as transações por prioridade, com um score em que 701 é exatamente o limiar de alerta;
- **mostra por quê**, com fatos conferíveis, como par de contas novo, valor atípico ou dinheiro repassado em menos
  de uma hora;
- **reúne as contas** que concentram alertas e desenha a rede da conta em foco, salto a salto, marcando só os
  repasses com horários compatíveis;
- **deixa a decisão com o analista**: arquivar, escalar ou comunicar acontece fora do sistema.

---

## Funcionalidades

| vista | o que oferece |
|---|---|
| **Análise** | Envio de CSV ou ZIP sem limite de tamanho, ou escolha de um dataset da máquina. A validação explica cada linha recusada (coluna, exemplo e correção). A análise roda em 5 etapas com progresso real, pode ser cancelada e guarda o parcial; há histórico das análises |
| **Visão geral** | Leitura do recorte, totais, alertas, distribuição por faixa, contas prioritárias e formatos de pagamento |
| **Investigação** | Contas prioritárias e o grafo da conta em foco: até 3 saltos, quatro disposições, agrupamento, valores por moeda e caminho até o foco |
| **Transações** | Tabela paginada no servidor, com ordenação e colunas opcionais. O detalhe de cada transação mostra score, faixa, motivos, origem e destino |
| **Detalhes** | Como ler o score, as faixas, a conversão, os limites e a legenda de cores, estados e símbolos |
| Operação (gaveta) | CPU, RAM, latências, vazão, logs do sistema e de ML e métricas oficiais do modelo |
| Assistente de dúvidas | Respostas locais sobre a análise aberta. Com chave e autorização, usa o Sentinel AI (Gemini ou Anthropic) com o contexto verificado |

Os filtros (período, moeda, valor mínimo, bancos, conta, score, alerta) formam **um único recorte**, que vale para
todas as vistas.

---

## Como funciona

```mermaid
flowchart LR
    A["CSV ou ZIP de transações<br/>(formato IBM AML ou em português)"] --> B["Validação em blocos<br/>linhas inválidas ficam fora e são contadas"]
    B --> C["Ordem cronológica"]
    C --> D["Atributos por transação<br/>só com o passado de cada conta<br/>(49 no modelo do IBM, 34 no brasileiro)"]
    D --> E["Random Forest do cenário do arquivo<br/>modelos/ (IBM) ou modelos/brasil/"]
    E --> F["Score 0–1000<br/>alerta a partir de 701 + motivos"]
    F --> G[("resultados.sqlite<br/>+ manifesto.json")]
    G --> H["Painel do analista<br/>visão geral · contas · grafo · tabela"]
```

1. **Validação.** Datas, bancos, contas, valores e moedas são conferidos linha a linha. Nada é corrigido nem
   inventado: cada problema vem com a coluna, uma linha de exemplo e como corrigir.
2. **Atributos.** O sistema mantém o estado de cada conta e calcula os atributos de cada transação, usando só
   transações de minutos anteriores. São 49 no modelo do IBM e 34 no brasileiro, que agrupa os formatos de
   pagamento em categorias comuns e não usa a identidade da moeda:
   - contagens e somas em janelas de 6, 24 e 72 h;
   - tempo desde o último recebimento;
   - desvio do valor;
   - se o par de contas é novo;
   - quantas contrapartes distintas cada conta tem;
   - formato de pagamento e moeda.
3. **Modelo.** Cada análise usa o modelo do cenário cujo treino viu os formatos de pagamento de mais linhas do
   arquivo (RN-M13): o do IBM AML ou o brasileiro. Os dois são Random Forest (scikit-learn, 100 árvores) e devolvem
   um valor de 0 a 1. Ele não é uma
   probabilidade calibrada: o painel o converte numa escala de prioridade de 0 a 1000, em que **701 corresponde
   exatamente ao limiar de alerta** escolhido na validação de cada modelo.
4. **Investigação.** Os resultados ficam num SQLite por análise. O painel filtra e pagina no servidor, ordena
   as contas pela quantidade de alertas e desenha a rede da conta em foco, salto a salto, mostrando quais
   repasses têm horários compatíveis.

O **Assistente de dúvidas** (tecnologia Sentinel AI) explica a análise aberta. Ele responde localmente, sem serviço
externo. Com a sua autorização e uma chave de API, usa o Gemini ou a Anthropic com o contexto verificado.

Os fluxos completos estão no [documento principal](docs/DOCUMENTO_PRINCIPAL.md#4-fluxos): análise, estados, sessão,
assistente, provisionamento e treino.

---

## Início rápido

Precisa de **Python 3.12 ou mais novo** (testado no 3.14 e no 3.15) e de internet no primeiro uso, para instalar as
bibliotecas. Não precisa de GPU, do dataset nem de chave de API.

| sistema | comando |
|---|---|
| Windows | clique duas vezes em **`iniciar.bat`** |
| Linux e macOS | `./iniciar.sh` |

O inicializador:
1. cria o `.venv`;
2. instala as dependências;
3. instala e confere o modelo;
4. sobe o servidor.

Depois:

| endereço | o que é |
|---|---|
| `http://127.0.0.1:5000/` | **Painel do analista**, a interface do NodeWatch |
| `http://127.0.0.1:5000/health` | versão do NodeWatch e situação do servidor e do Sentinel AI |

**Primeiro uso, passo a passo:**

1. Abra `http://127.0.0.1:5000/`. A vista **Análise** aparece primeiro.
2. Em *Escolher dataset*, selecione `transacoes_inventadas.csv`, um exemplo inventado que vem com o repositório.
3. Leia a validação: 15 linhas lidas, 12 válidas e 3 recusadas de propósito, cada uma com o motivo.
4. Clique em **Analisar** e acompanhe as cinco etapas.
5. Percorra **Visão geral**, **Investigação** e **Transações**. Clique numa transação para ver score, faixa e
   motivos.
6. Dúvidas sobre a tela vão para o **Assistente**, no canto inferior direito.

Com tão poucas transações, o exemplo serve para conhecer as telas. Para ver alertas e o grafo com volume, use o
ambiente de teste (seção [Desenvolvimento](#desenvolvimento)). O tutorial completo está na
[seção 4 do manual](docs/guias/COMO_FUNCIONA_O_NODEWATCH.md).

<details>
<summary><b>Instalação manual (terminal)</b></summary>

```bash
git clone https://github.com/NodeWatch-Team/NodeWatch.git
cd NodeWatch
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt -r requirements-ml.txt     # Windows: .venv\Scripts\python
.venv/bin/python src/servidor.py
```

Ao iniciar, o servidor instala os modelos de `modelos/` em `artefatos_ml/` (pasta de trabalho, fora do Git) e
confere o SHA-256 de cada um. Saída esperada, além das linhas das bibliotecas:

```
[OK] Modelo de ML pronto (cenário estrangeiro): lavagem-20261102T083253Z (instalado agora a partir de modelos/); 49 atributos; limiar de alerta 0.0910.
[OK] Modelo de ML pronto (cenário brasileiro): lavagem-brasil-20261209T220530Z (instalado agora a partir de modelos/); 34 atributos; limiar de alerta 0.2444.
```

</details>

<details>
<summary><b>Chave do Sentinel AI (opcional)</b></summary>

Copie `.env.example` para `.env` e preencha:
- `GEMINI_API_KEY`, para o Gemini;
- ou `SENTINEL_PROVIDER=anthropic` e `ANTHROPIC_API_KEY`, para a Anthropic.

Sem chave, o painel funciona inteiro e o assistente responde no modo local. O `.env` está no `.gitignore`, e a
chave nunca aparece na tela nem nos logs. No Windows, o `iniciar.bat` pergunta o token uma vez. Detalhes em
[`docs/guias/SENTINEL_AI.md`](docs/guias/SENTINEL_AI.md).

| variável | padrão | para que serve |
|---|---|---|
| `GEMINI_API_KEY` | (vazia) | ativa o Sentinel AI com o Gemini |
| `SENTINEL_PROVIDER` | `gemini` | `gemini` ou `anthropic` |
| `GEMINI_MODEL` | `gemini-2.5-flash` | modelo usado com o Gemini |
| `ANTHROPIC_API_KEY` | (vazia) | ativa o Sentinel AI com a Anthropic (com `SENTINEL_PROVIDER=anthropic`) |
| `SENTINEL_MODEL` | `claude-sonnet-5-5` | modelo usado com a Anthropic |
| `SENTINEL_HOST` / `SENTINEL_PORT` | `127.0.0.1` / `5000` | endereço do servidor |

</details>

---

## Formato de entrada

CSV em UTF-8, separado por vírgula (ou um `.zip` com um único CSV), sem limite de tamanho. Dois cabeçalhos são
aceitos ([`src/ml/formatos.py`](src/ml/formatos.py)):

| formato | cabeçalho | rótulo opcional |
|---|---|---|
| IBM AML | `Timestamp,From Bank,Account,To Bank,Account,Amount Received,Receiving Currency,Amount Paid,Payment Currency,Payment Format` | `Is Laundering` |
| Português | `id_transacao,timestamp,banco_origem,conta_origem,banco_destino,conta_destino,valor_pago,moeda_pagamento,valor_recebido,moeda_recebimento,formato` | `rotulo` |

Com o rótulo, o painel mostra também precisão e recall daquele arquivo. Uma conta é o par `banco-conta`, e até 20
colunas extras são guardadas sem entrar no modelo. Regras completas no
[documento principal, seção 7](docs/DOCUMENTO_PRINCIPAL.md#7-dados-e-persistência).

---

## Resultados do modelo

O modelo do cenário estrangeiro (`lavagem-20261102T083253Z`) foi medido em dois conjuntos sintéticos do IBM AML. Os dois são
mundos simulados diferentes, com contas diferentes:

| métrica | teste do HI-Small | LI-Small inteiro |
|---|---|---|
| Período e tamanho | 09 e 10/09/2022; 862.792 transações; 956 de lavagem (0,11%) | 6.924.049 transações; 3.565 de lavagem (0,05%) |
| Como foi medido | Linha de comando, com o histórico das contas desde 01/09/2022 | No painel, em 15/11/2026, começando com o estado das contas vazio |
| Average precision (PR-AUC) | **0,464** (ao acaso: 0,001) | **0,175** (ao acaso: 0,0005) |
| Precisão no limiar (score 701) | 0,627: 389 de 620 alertas eram lavagem | 0,275: 713 de 2.592 alertas eram lavagem |
| Recall no limiar | 0,407; de 0,55 a 0,72 nas 8 tipologias do simulador; 0,02 nos positivos sem tipologia | 0,200; 0,084 nos 41% de transações com menos de 72 h de histórico |
| Falsos alertas | 2,7 por 10 mil transações (231) | 2,7 por 10 mil transações (1.879) |
| Fonte | [`docs/ml/RELATORIO_ML.md`](docs/ml/RELATORIO_ML.md), seção 1.3 | [Sprint 3](docs/academico/linguagens_formais_e_automatos/Grupo1_Sprint3.md), tabela de resultados |

**Como ler estes números:**
- **Não são uma avaliação inédita.** O período de teste do HI-Small foi consultado três vezes até 02/11/2026
  (avaliação de 26/10, comparação de 9 candidatos e reavaliação), e o protocolo foi desenhado depois de olhar os
  rótulos de todos os dias. Eles descrevem esse período, e não o desempenho esperado em dados novos.
- **São otimistas em parte.** 64% das linhas de padrão do teste vêm de tentativas de lavagem que começaram no treino
  ou na validação, e o treino usou uma semente só, sem medir a variação.
- **Variam com a semente do treino.** Retreinada com 5 sementes e medida só na validação (etapa M0 da trilha, em
  08/12/2026), a mesma configuração dá AP de 0,472 a 0,498 e precisão no limiar de 0,567 a 0,649. O modelo
  distribuído fica no topo dessa faixa. Sem a continuação de tentativas iniciadas no treino, a AP cai para cerca
  de 0,22.
- **O LI-Small fica mais perto do uso no painel,** que começa cada análise sem o passado das contas. Também é um
  mundo simulado só.
- **Dados sintéticos** não se transferem automaticamente para dados reais.

### Modelo do cenário brasileiro

O modelo brasileiro (`lavagem-brasil-20261209T220530Z`, 34 atributos, limiar 0,2444) foi treinado em três mundos
do gerador brasileiro da equipe (versão 0.3.0) e medido **uma vez**, com registro antes, em cinco mundos que nunca
tinham sido consultados (901 a 905, 481.320 transações):

| métrica | modelo brasileiro | modelo do IBM nos mesmos mundos |
|---|---|---|
| Average precision sem a continuação de tentativas (métrica principal) | **0,447** (intervalo de 95%: 0,407 a 0,502; 5 sementes: 0,420 a 0,447) | 0,018 |
| Average precision inteira | 0,504 | 0,023 |
| Precisão no limiar (score 701) | 0,780: 2.438 de 3.127 alertas eram lavagem | nenhum alerta |
| Recall no limiar | 0,435; 0,004 nas transferências isoladas, sem tipologia | 0 |
| Fonte | [relatório da confirmação](pesquisa/trilha_modelo/CONFIRMACAO_BR_RELATORIO.md) | |

**Como ler estes números:** os mundos de confirmação vêm do mesmo gerador do treino. Os números mostram o quanto as
regras do gerador são aprendíveis, não o desempenho num banco. O modelo não é de um banco brasileiro.

Os dez problemas conhecidos no treino e na avaliação, e o plano para corrigi-los, estão na
[trilha de melhoria do modelo](docs/projeto/TRILHA_DO_MODELO.md).

---

## Arquitetura e pastas

Um servidor Flask local (`127.0.0.1`) serve o painel e a API, roda a análise com o modelo distribuído e grava os
resultados num SQLite por análise. O treino é feito à parte, pela linha de comando. Diagrama de componentes e árvore
completa: [documento principal, seções 3 e 10](docs/DOCUMENTO_PRINCIPAL.md#3-arquitetura).

```
NodeWatch/
├── iniciar.bat, iniciar.sh  início com um comando (Windows / Linux e macOS)
├── src/                     servidor, painel (API, pipeline, SQLite, score, sessão, assistente), ml/ e treino/
├── interface/               painel do analista (React 18 sem build)
├── modelos/                 modelos distribuídos (o do IBM na raiz, o brasileiro em brasil/), manifestos, metadados e avaliação
├── dados/exemplos/          transações inventadas para testar o painel
├── testes/                  pytest: painel, ml e documentação
├── scripts/                 inicializador do Windows, ambiente de teste, exemplos, PDF e imagens do site
├── pesquisa/                estudos que não entram no modelo distribuído (HI-Large, atributos de grafo)
├── docs/                    documentação do sistema e, separado, o material acadêmico
├── index.html, site-assets/ site de apresentação (GitHub Pages)
├── CHANGELOG.md             histórico de versões: o que mudou em cada uma
├── CONTRIBUTING.md          padrões do repositório
└── CLAUDE.md                instruções para sessões do Claude Code
```

Cada pasta tem um `README.md` com o conteúdo, como usar e as regras.

---

## Documentação

| quero… | leia |
|---|---|
| entender o projeto em 5 minutos | [`docs/projeto/CONTEXTO.md`](docs/projeto/CONTEXTO.md) |
| a referência do sistema: arquitetura, fluxos, telas, API, dados, regras de negócio, pastas | [`docs/DOCUMENTO_PRINCIPAL.md`](docs/DOCUMENTO_PRINCIPAL.md) |
| saber o que funciona hoje | [`docs/projeto/ESTADO_DE_FUNCIONAMENTO.md`](docs/projeto/ESTADO_DE_FUNCIONAMENTO.md) |
| saber o que mudou de uma versão para outra | [`CHANGELOG.md`](CHANGELOG.md) |
| aprender o sistema passo a passo | [`docs/guias/COMO_FUNCIONA_O_NODEWATCH.md`](docs/guias/COMO_FUNCIONA_O_NODEWATCH.md) (também em PDF) |
| usar e conhecer o painel | [`docs/guias/PAINEL_ANALISTA.md`](docs/guias/PAINEL_ANALISTA.md) |
| treinar, avaliar ou entender o modelo | [`docs/ml/README.md`](docs/ml/README.md) e [`docs/ml/RELATORIO_ML.md`](docs/ml/RELATORIO_ML.md) |
| saber como o modelo chega à máquina | [`modelos/README.md`](modelos/README.md) |
| entender por que o modelo usa só grafo de 1 salto | [`docs/decisoes/0001-grafos-e-ml.md`](docs/decisoes/0001-grafos-e-ml.md) |
| propor uma mudança ou contribuir | [`docs/projeto/ESCOPO_E_DIRETRIZES.md`](docs/projeto/ESCOPO_E_DIRETRIZES.md) e [`CONTRIBUTING.md`](CONTRIBUTING.md) |
| saber para onde o projeto pode ir sem sair do foco | [`docs/projeto/MAPA_DE_EVOLUCAO.md`](docs/projeto/MAPA_DE_EVOLUCAO.md) |
| saber o que está errado no treino do modelo e como corrigir | [`docs/projeto/TRILHA_DO_MODELO.md`](docs/projeto/TRILHA_DO_MODELO.md) |
| apresentar o projeto | [`docs/apresentacao/APRESENTACAO_NODEWATCH.md`](docs/apresentacao/APRESENTACAO_NODEWATCH.md) |
| ver tudo o que existe em `docs/` | [`docs/README.md`](docs/README.md) |

---

## Estado atual e próximos passos

Em 07/12/2026, tudo o que o analista usa foi executado de ponta a ponta e funciona: envio, validação, análise,
visão geral, investigação com grafo, transações, detalhes, operação e assistente no modo local. A suíte automatizada
passa inteira.

Ainda **não foram verificados**:
- o Sentinel AI com chave real;
- Linux e macOS;
- o leitor de tela;
- o treino com o HI-Small completo;
- o `iniciar.bat` por duplo clique.

Matriz completa e evidências: [`ESTADO_DE_FUNCIONAMENTO.md`](docs/projeto/ESTADO_DE_FUNCIONAMENTO.md).

O [ROADMAP](docs/projeto/ROADMAP.md) classifica o trabalho futuro em quatro classes:
- **agora, classe A (manutenção; o R01 é C):** o texto das faixas (R01) e as verificações pendentes (R09, R10, R30);
- **próximo, classe B (evolução sem mudar regra):** exportar o recorte (R11), notas do analista (R12), comparar análises
  (R13), o perfil da conta e do par (R39) e o retreino de referência do modelo (R34), entre outros;
- **depois, classe C (com decisão registrada):** histórico anterior ao arquivo (R15), medição num conjunto novo (R16), visão
  de uma instituição (R36) e mais anomalias (R37), entre outros;
- **fora do escopo, classe D:** bloquear transações, retreinar pela interface, score por conta e outros já avaliados.

A [trilha de melhoria do modelo](docs/projeto/TRILHA_DO_MODELO.md) ordena os itens que mexem no treino e na
avaliação do modelo, do retreino de referência (M0) à preparação para dados reais (M7).

O [mapa de evolução](docs/projeto/MAPA_DE_EVOLUCAO.md) agrupa esses itens em frentes, com dependências, horizontes
(agora, próximo semestre, TCC) e os sinais de que o trabalho está saindo do foco. O que mudou em cada versão, e
qual é a atual, está no [CHANGELOG](CHANGELOG.md).

---

## Desenvolvimento

```bash
python -m pytest -q                       # 513 testes, dados sintéticos, nenhum precisa do HI-Small nem de chave
python -m pytest -q testes/documentacao   # links, documentação contra o código, imagens do site, termos proibidos
python scripts/ambiente_teste.py          # painel de teste em http://127.0.0.1:5001/, numa pasta isolada (artefatos_teste/)
python -m src.treino.cli --help           # auditar, treinar, avaliar, prever, relatorio (precisa do HI-Small)
```

- **Ambiente de teste:** traz datasets sintéticos prontos (5 mil e 200 mil transações, com e sem rótulo) e não toca
  em `artefatos_ml/`.
- **CI:** o GitHub Actions ([`.github/workflows/testes.yml`](.github/workflows/testes.yml)) roda a suíte no
  Windows e no Ubuntu, com Python 3.14 e 3.15, a cada push e pull request.
- **Treino:** baixe o IBM AML no
  [Kaggle](https://www.kaggle.com/datasets/ealtman2019/ibm-transactions-for-anti-money-laundering-aml) (licença
  CDLA-Sharing-1.0), copie `ml_config.exemplo.toml` para `ml_config.local.toml` e aponte os caminhos.
- **Como contribuir:**
  - leia o [`CONTRIBUTING.md`](CONTRIBUTING.md);
  - passe a ideia pelo filtro de escopo de
    [`ESCOPO_E_DIRETRIZES.md`](docs/projeto/ESCOPO_E_DIRETRIZES.md);
  - escreva teste para todo comportamento novo;
  - use Conventional Commits, com o tipo em inglês e a descrição em português.

<details>
<summary><b>Erros comuns</b></summary>

| mensagem | causa | o que fazer |
|---|---|---|
| `Bibliotecas de ML ausentes` | só o `requirements.txt` foi instalado | `python -m pip install -r requirements.txt -r requirements-ml.txt` |
| `Versões incompatíveis com o modelo distribuído` | outra versão do scikit-learn no ambiente | instale as versões fixadas num `.venv` novo |
| `… não confere com o SHA-256 do manifesto` | cópia incompleta do repositório | `git checkout -- modelos/` ou `python -m src.ml.provisionamento` com internet |
| `foi salvo por uma versão anterior do NodeWatch` | modelo antigo em `artefatos_ml/` | inicie o servidor (ele troca o modelo) ou rode `python -m src.ml.provisionamento` |
| análise sem nenhum alerta | o arquivo começa sem histórico: nas primeiras ~72 h as contas ainda "não têm passado" | use arquivos com vários dias, ou `python -m src.treino.cli prever --historico …` |
| `A porta 5000 está ocupada` | outro servidor na mesma porta | feche-o com Ctrl+C na janela dele |

</details>

---

## Trajetória acadêmica

| período | disciplina | o que foi feito |
|---|---|---|
| 1º semestre de 2026 | Teoria dos Grafos (Grupo 4) | Proposta, design técnico e MVP: multigrafo de transações com ciclos (DFS), componentes fortemente conexos (Kosaraju) e centralidade |
| 2º semestre de 2026 | Linguagens Formais e Autômatos (Grupo 1) | RFC e Sprints 1 a 4. O autômato previsto foi descartado na reta final, e a entrega foi o modelo de ML com o painel do analista |
| próximo semestre | a definir | O projeto continua |
| TCC | a definir | O NodeWatch é a base do Trabalho de Conclusão de Curso |

Os grafos da primeira fase foram medidos como atributos do modelo e não trouxeram ganho. Hoje o modelo usa só
medidas de 1 salto, e o grafo serve à investigação ([decisão 0001](docs/decisoes/0001-grafos-e-ml.md)). O material
de cada disciplina fica separado, em [`docs/academico/`](docs/academico/README.md).

---

## Limitações

- Protótipo acadêmico, treinado e avaliado em dados **sintéticos**; não é um sistema de produção.
- Os números do modelo vêm de um período de teste já consultado três vezes e de um único mundo simulado de treino.
  Ainda não houve medição num conjunto nunca consultado ([trilha do modelo](docs/projeto/TRILHA_DO_MODELO.md)).
- Os atributos usam as transações de todos os bancos do arquivo. Um banco real só vê as transações dos próprios
  clientes; o efeito disso não foi medido.
- O score é uma ordem de prioridade, não probabilidade calibrada nem prova de lavagem.
- O painel só conhece o histórico que está no próprio arquivo; no começo do período os alertas ficam subestimados
  (a tela avisa).
- Uma análise por vez, com o dataset validado em memória durante a análise.
- Não há explicação por transação do modelo: os motivos mostrados são fatos verificáveis por regras fixas.
- Roda numa estação, em `127.0.0.1`, sem autenticação: a sessão da aba organiza o uso e não é login.

---

## Equipe e orientação

- Caio Winkler Marangoni — 39968545
- Guilherme Lombardi — 38054264
- Ryan dos Santos Veloso — 37732005
- Guilherme Libório Camargo — 48490181

Orientação: Profa. Dra. Andrea Ono Sakai.

---

## Licença e dados

- **Código:** licença [MIT](LICENSE).
- **Dados de treino:** IBM Transactions for Anti Money Laundering (AML), HI-Small, sob a licença CDLA-Sharing-1.0.
  Os dados não estão no repositório.
- **Citação pedida pelos autores do dataset:** Altman et al., *Realistic Synthetic Financial Transactions for
  Anti-Money Laundering Models*, arXiv:2306.16424 (NeurIPS 2023).
- **Modelo distribuído:** é um resultado do uso dos dados. Detalhes em [`modelos/README.md`](modelos/README.md).
