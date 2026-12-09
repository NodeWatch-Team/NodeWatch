# gerador_brasil: dados sintéticos com contexto brasileiro

Gera transações inventadas parecidas com as de um banco brasileiro: PIX, TED, boleto, cartão e espécie, clientes
pessoa física e jurídica com cadastro, casos legítimos que parecem suspeitos, seis tipologias de lavagem e
transferências de lavagem isoladas, sem tipologia. É a
primeira parte da etapa M7 da [trilha de melhoria do modelo](../../docs/projeto/TRILHA_DO_MODELO.md) (item R38 do
ROADMAP).

**Versão 0.3.0, de 09/12/2026** ([o que mudou](#versões)). Tudo é inventado: bancos, contas, pessoas, empresas,
valores e datas.

## Para que serve, e para que não serve

| serve para | não serve para |
|---|---|
| Testar o caminho inteiro do NodeWatch com dados no formato e no volume de um banco brasileiro | Afirmar qualquer desempenho em dados reais (RN-C01) |
| Pesquisar o modelo em outro mundo simulado: treinar num mundo e testar em outro, gerado com outra semente | Substituir dados reais: as regras do gerador são escolhas nossas, e um modelo pode aprender essas regras em vez de lavagem |
| Medir o efeito da visão de uma instituição (etapa M3), com o arquivo que só tem as transações de um banco | Calibrar limiares para uso real |
| Mostrar o painel com dados que lembram o Brasil, avisando que são inventados (RN-C05) | Representar a distribuição real de clientes, valores ou crimes |

## Conteúdo

| arquivo | o que é |
|---|---|
| [gerar_dados.py](gerar_dados.py) | O gerador: linha de comando e funções `gerar`, `salvar` e `visao_do_banco` |

Os testes ficam em [`testes/ml/test_gerador_brasil.py`](../../testes/ml/test_gerador_brasil.py).

## Como usar

```powershell
.venv\Scripts\python.exe pesquisa/gerador_brasil/gerar_dados.py --saida artefatos_ml/gerador_brasil/mundo_42 --semente 42 --banco-visao 9001
```

Com os valores padrão (4.000 clientes, 28 dias, 40 tentativas), gera cerca de 129 mil transações em poucos segundos.
A mesma versão com a mesma semente gera exatamente os mesmos dados; outra versão gera outro mundo. Grave a saída em
`artefatos_ml/`, que o Git ignora.

| opção | padrão | o que muda |
|---|---|---|
| `--clientes` | 4000 | Número de clientes; 15% são pessoa jurídica (`--fracao-pj`) |
| `--bancos` | 8 | Bancos, com códigos inventados de 9001 em diante |
| `--inicio`, `--dias` | 2025-06-02, 28 | Período |
| `--tentativas` | 40 | Tentativas de lavagem estruturadas, divididas igualmente entre as seis tipologias |
| `--fracao-isolada` | 0,3 | Fração das transações de lavagem que são transferências isoladas, sem tipologia. Vêm além das tentativas estruturadas; 0 desliga |
| `--valor-referencia-especie` | 10000 | Valor abaixo do qual o fracionamento em espécie se mantém. É um parâmetro do gerador, não um valor tirado da norma |
| `--fracao-nao-descoberta` | 0,25 | Fração das tentativas que o banco nunca descobriria |
| `--semente` | 42 | Semente de tudo |
| `--banco-visao` | nenhum | Grava também `transacoes_banco_<código>.csv`, só com o que esse banco vê |
| `--formatos-ibm` | desligado | Grava também uma cópia com os formatos trocados pelos do IBM AML, só para passar pelo modelo distribuído |

**Arquivos de saída:**

| arquivo | conteúdo |
|---|---|
| `transacoes.csv` | Formato em português que o painel aceita (`id_transacao,timestamp,banco_origem,...,formato,rotulo`), moeda `Brazil Real` |
| `contas.csv` | Cadastro inventado: banco, conta, tipo (PF ou PJ), papel, atividade, renda ou faturamento mensal declarado, data de abertura |
| `padroes.csv` | Cada transação de lavagem: tentativa, tipologia, se o banco descobriria o caso e a data em que saberia |
| `manifesto.json` | Parâmetros, contagens (transações e tentativas por tipologia, duração das tentativas) e SHA-256 de cada arquivo |

## O que o gerador simula

**Comportamento normal**, por cliente:
- pessoa física: salário no 5º dia útil (TED ou PIX do empregador), 4 boletos por mês para concessionárias, PIX
  para pessoas da mesma região, compras no cartão e PIX ao comércio, saques em espécie no caixa do próprio banco;
- autônomos (20% das pessoas físicas): recebem PIX de clientes variados;
- pessoa jurídica: pagamento a fornecedores (boleto ou TED), impostos por boleto e pró-labore por PIX ao sócio.

**Casos legítimos que parecem suspeitos** (ficam com rótulo 0):
- venda de um bem: um valor alto entra por TED e, dias depois, sai para uma empresa;
- vaquinha: muitos PIX pequenos de pessoas diferentes, sem saída rápida;
- comércio que recebe em espécie e deposita várias vezes por semana.

**Horários:** PIX a qualquer hora, com mais movimento de dia; TED só em dia útil, das 6h30 às 17h; espécie só em dia
útil, das 10h às 16h; boleto e cartão em horário comercial estendido. Feriados não são simulados. Os horários são de
Brasília, gravados sem fuso; o painel os mostra sem conversão.

**Tipologias de lavagem** (rótulo 1), inspiradas nas situações da
[Carta Circular BCB nº 4.001/2020](https://normativos.bcb.gov.br/Lists/Normativos/Attachments/50911/C_Circ_4001_v4_P.pdf):

| tipologia | o que acontece | duração |
|---|---|---|
| `fracionamento_especie` | De 6 a 15 depósitos em espécie entre 80% e 98% do valor de referência, em dias úteis, seguidos de TED para uma conta de outro banco | De 7 a 21 dias |
| `conta_de_passagem` | Conta aberta há pouco recebe de 10 a 40 PIX de origens diferentes em até 2 dias e repassa quase tudo em poucas horas, às vezes com saque em espécie | Até 2 dias, mais o fim de semana se o saque cair nele |
| `renda_incompativel` | Pessoa de renda baixa recebe por TED de 10 a 40 vezes a renda declarada, na primeira metade da janela, e espalha o dinheiro por PIX até o fim dela | De 5 a 15 dias |
| `empresa_de_fachada` | Empresa de serviços pequena recebe de 30 a 120 vendas em valores redondos e repassa ao sócio e a outras pessoas | De 7 a 21 dias, mais o repasse |
| `camadas_entre_bancos` | O valor passa por 3 a 6 contas em poucas horas, cada passo para um banco diferente do anterior, perdendo um pouco a cada passo | Horas, ou o fim de semana se a TED esperar por ele |
| `valores_redondos` | Uma conta troca de 6 a 20 transferências de valores redondos (1 mil a 10 mil) com poucas contrapartes | De 3 a 14 dias |

Cada tentativa começa num dia qualquer do período. A que começa perto do fim é cortada nele, como num arquivo que
termina antes dela.

**Transferências isoladas** (`transferencia_isolada`, rótulo 1): uma transferência por tentativa, num dia qualquer e
para um cliente qualquer. Ela copia o formato e o valor (de 80% a 125% dele) de um PIX ou de uma TED normal da própria
conta de origem. Metade sai de uma conta que já participou de uma tentativa estruturada, e a outra metade, de qualquer
cliente que faz PIX ou TED. Representam a lavagem que não segue uma tipologia conhecida, como os 37% dos positivos da
validação do HI-Small que não estão no arquivo de padrões. Pelo valor e pelo formato, não se distinguem do movimento
normal da conta.

## O que o gerador não simula

- Saldo das contas: uma conta pode pagar mais do que recebeu.
- Feriados, sazonalidade (13º salário, fim de ano) e mudança de comportamento ao longo de meses.
- Clientes com várias contas, procurações e grupos econômicos.
- Operações com o exterior, câmbio, criptoativos, ouro e seguros.
- A investigação: o rótulo é a verdade do gerador. `padroes.csv` diz quais casos o banco descobriria e quando, para
  quem quiser treinar só com o que seria conhecido.

## Primeiro uso no painel (08/12/2026, versão 0.1.0)

Mundo da semente 42, com as opções padrão: 128.402 transações, 1.116 de lavagem (0,87%) e 4.015 contas, geradas em
cerca de 5 segundos. Os arquivos passaram pela validação do painel sem erro e foram analisados no ambiente de teste
(`scripts/ambiente_teste.py`).

| arquivo | resultado no painel |
|---|---|
| `transacoes.csv`, com os formatos brasileiros | 128.402 transações pontuadas e nenhum alerta. O painel avisa: "Formatos de pagamento que o modelo não viu no treino: Boleto, Cartão, Espécie, PIX, TED." |
| `transacoes_formatos_ibm.csv`, com os formatos trocados pelos do IBM | 7.256 alertas, todos em ACH (o PIX trocado). 162 das 1.116 transações de lavagem receberam alerta: precisão de cerca de 2,2% e recall de cerca de 14,5% |

**Leitura:** o modelo treinado no HI-Small não se transfere para este mundo. Com os formatos brasileiros, ele não
reconhece nenhum formato e não alerta nada. Com os formatos trocados, alerta muito e quase sempre errado. É o que os
problemas P4 e P10 da trilha preveem. Os números descrevem o modelo atual neste mundo inventado e não dizem nada
sobre dados reais (RN-C01).

A visão do banco 9001 tem 44.756 transações (35% do total) e 495 das 1.116 de lavagem (44%).

## Treino com os dados do gerador (09/12/2026, versão 0.1.0)

O [estudo dos dois cenários](../trilha_modelo/DOIS_CENARIOS_RELATORIO.md) treinou um modelo nos 35 primeiros dias do
mundo 101 e o mediu nos 21 seguintes, no mundo 102 e no IBM AML.
- **Resultado:** AP sem continuação de 0,575 no mundo 101 e de 0,477 no mundo 102. No HI-Small, de 0,0015. As regras
  do gerador são aprendíveis, mas o que o modelo aprende nelas não serve ao IBM, e o modelo do IBM também não serve
  aqui (RN-C01).
- **O que pede uma versão 0.2.0 antes de o gerador servir de base de treino:**
  - as tentativas atravessam demais a divisão entre treino e validação: de 73% a 88% dos positivos da validação são
    continuação de tentativas, e sobram poucos casos novos (229 e 91);
  - não há positivo sem tipologia (no HI-Small, são 37% dos positivos da validação);
  - a renda incompatível depende da renda do cadastro, que não é atributo do modelo, e teve o menor recall (de 0,25 a
    0,32).

A versão 0.2.0 trata os dois primeiros itens (seção [Versões](#versões)). O terceiro não é defeito do gerador: um
banco tem a renda declarada, e usá-la seria um atributo novo do modelo.

## Versões

| versão | data | o que mudou |
|---|---|---|
| 0.1.0 | 08/12/2026 | Primeira versão |
| 0.2.0 | 09/12/2026 | Cada tentativa tem duração própria (tabela das tipologias); na 0.1.0, o fracionamento, a renda incompatível, a empresa de fachada e os valores redondos se espalhavam pelo período inteiro. Transferências isoladas, sem tipologia (`--fracao-isolada`), com valor de mediana fixa de R$ 1.500 e TED em 30% dos casos. O manifesto passa a trazer as transações e a duração das tentativas por tipologia |
| 0.3.0 | 09/12/2026 | A transferência isolada copia o formato e o valor de uma transferência normal da própria conta de origem (defeito da 0.2.0, abaixo). O resto não mudou |

Uma versão nova gera outro mundo com a mesma semente. Cada par (versão, semente) é um conjunto diferente (RN-M12), e
um estudo que usou uma versão só se repete com ela: o estudo dos dois cenários usou a 0.1.0 (commit `7e50fde`), e a
primeira rodada da BR0, a 0.2.0 (commit `55f874c`).

**Conferência da 0.2.0** (09/12/2026, mundo 42, sem treinar nenhum modelo; consulta anotada no
[registro de uso](../../docs/projeto/TRILHA_DO_MODELO.md#32-registro-de-uso)):
- **Com os valores padrão:** 128.813 transações, 1.527 de lavagem (1,19%) e 4.015 contas, em cerca de 2 segundos. Na
  0.1.0 eram 1.116 de lavagem (0,87%): a diferença vem das transferências isoladas (458).
- **Com 56 dias, 80 tentativas e divisão no dia 35**, como no estudo dos dois cenários:
  - a validação (dias 36 a 56) tem 1.004 positivos;
  - 162 (16%) são continuação de tentativas começadas antes, e sobram 842. Na 0.1.0, nos mundos 101 e 102, eram de
    73% a 88%, e sobravam 229 e 91. No HI-Small são 41%, e no LI-Small, 21%;
  - 318 dos 1.004 (32%) são transferências isoladas;
  - a duração mediana das tentativas vai de 6 horas (camadas entre bancos) a 15 dias (empresa de fachada).

**Defeito da 0.2.0, corrigido na 0.3.0** (achado na [BR0](../trilha_modelo/BR0_RELATORIO.md#4-análise-complementar-as-transferências-isoladas-ficaram-fáceis),
09/12/2026): as transferências isoladas que saem de pessoa física são fáceis de achar. O PIX isolado delas tem
mediana de R$ 1.362, contra R$ 54 do PIX normal de pessoa física, e uma pessoa física quase nunca faz TED no movimento
normal. Um modelo treinado no mundo 201 alertou de 0,56 a 0,69 delas, enquanto no IBM os positivos sem padrão têm
recall de cerca de 0,03. Na 0.3.0, o valor e o formato da isolada vêm do movimento normal da própria conta de
origem. Na [segunda rodada da BR0](../trilha_modelo/BR0_03_RELATORIO.md), no mundo 301, o mesmo modelo alertou de
0,003 a 0,006 delas.

## Regras

- Os dados gerados são inventados e ditos como inventados (RN-C05). Não use nomes, códigos ou marcas de bancos
  reais.
- Os arquivos gerados não entram no repositório: grave em `artefatos_ml/`.
- Um modelo treinado com estes dados é pesquisa. Ele só vira modelo distribuído com decisão registrada e medição
  num conjunto não consultado (RN-M11-v2).
- A prevalência padrão (cerca de 1,2%) é mais alta que a do HI-Small (0,11%), para que haja casos suficientes num
  arquivo pequeno. Ajuste com `--tentativas`, `--fracao-isolada` e `--clientes`.
- Nos estudos da trilha, os mundos 901 a 905 de cada versão ficam reservados para confirmação e não são gerados
  antes da consulta (RN-M12).

## Veja também

- [Trilha de melhoria do modelo](../../docs/projeto/TRILHA_DO_MODELO.md), etapas M3, M4 e M7.
- [`trilha_modelo/`](../trilha_modelo/README.md): as medições da trilha.
