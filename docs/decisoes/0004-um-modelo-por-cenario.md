# 0004 · Um modelo por cenário: estrangeiro e brasileiro

**Nota de 09/12/2026, etapa 4 completa:** a apresentação, o site e os PDFs também passaram a descrever os dois
modelos, com o número da confirmação e a ressalva do gerador.

**Nota de 09/12/2026, etapa 4 feita:** o C1 congelado foi distribuído em `modelos/brasil/`, sem novo treino, com
os três arquivos gerados por `--preparar-distribuicao --cenario brasil` e a avaliação da confirmação em
`resultados/` (RN-M11-v2). A versão é `lavagem-brasil-20261209T220530Z`. O arquivo regravado tem outro SHA-256, mas
dá os mesmos scores do congelado nos mundos 901 a 905 (diferença máxima de 3e-16). No ambiente de teste, um arquivo
do gerador usou o modelo brasileiro, e o arquivo IBM de 5 mil transações continuou com o modelo do IBM e os mesmos
143 alertas. O painel passou a mostrar também a AP sem continuação nas métricas históricas, quando o modelo a tem, e
o Assistente cita os dados de treino do modelo da análise. O porquê da RN-P03 e a ressalva da RN-C01 passaram a
citar o gerador. Pela seção "Ordem", a mudança abre a versão MAIOR, que a equipe fecha quando pedir. A apresentação e
o site ainda descrevem um modelo só.

**Nota de 09/12/2026, etapa 3 feita:** a [confirmação única](../../pesquisa/trilha_modelo/CONFIRMACAO_BR_RELATORIO.md) rodou como registrada. O C1 congelado passou
nas três condições:
- nos mundos 901 a 905 juntos, AP sem continuação de 0,447, contra 0,018 do modelo do IBM;
- intervalo de 95% da diferença de +0,388 a +0,483;
- o C1 ganhou nos cinco mundos.

O modelo do IBM não deu nenhum alerta nesses mundos. O número do modelo brasileiro é 0,447, com intervalo de 0,407 a
0,502 e faixa das 5 sementes de 0,420 a 0,447. A etapa 4 pode seguir. Nada mudou em `modelos/`.

**Nota de 09/12/2026, etapa 3 registrada:** o [registro da confirmação única](../../pesquisa/trilha_modelo/CONFIRMACAO_BR_REGISTRO.md) foi commitado antes de
gerar os mundos 901 a 905. O critério do item 4 ("ganhar do modelo do IBM pelo critério de ganho") ficou assim:
- a AP sem continuação do C1 congelado, nos cinco mundos juntos, passa da do modelo do IBM por mais de 0,056, a
  maior amplitude entre sementes medida no cenário brasileiro;
- o intervalo de 95% da diferença fica acima de zero;
- o C1 ganha em cada um dos cinco mundos.

A margem de 0,056 substitui a amplitude da referência porque os dois modelos medidos são artefatos congelados, cada
um de uma semente só.

**Nota de 09/12/2026, etapa 1 feita:** a [BR1](../../pesquisa/trilha_modelo/BR1_RELATORIO.md) rodou como registrada. O candidato brasileiro é o C1: a
Random Forest da referência, treinada nos mundos 301, 303 e 304 do gerador 0.3.0. A AP sem continuação dele foi de
0,485 no mundo 301, contra 0,415 da referência refeita, e de 0,480 no mundo 302. Ele passou nas quatro condições do
registro. Foi congelado pelo `src/treino/`, com a semente 42, como `lavagem-brasil-20261209T220530Z`, fora do painel
e de `modelos/`. A etapa 3 (confirmação nos mundos 901 a 905) precisa de registro próprio antes.

**Nota de 09/12/2026, etapa 1 registrada:** o registro da etapa 1 da seção "Ordem" é a
[BR1](../../pesquisa/trilha_modelo/BR1_REGISTRO.md), commitada antes de qualquer treino. Além das condições da etapa 1
(média acima de 0,474 e intervalo da diferença acima de zero), ela pede o critério de ganho da RN-M08-v2 contra a
referência refeita pelo `src/treino/` e que o candidato não perca no mundo 302. O modelo da confirmação é congelado
pelo `src/treino/`, com a semente 42.

**Nota de 09/12/2026, treino pelo gerador:** o item `src/treino/` do "Impacto" foi feito. O treino lê os mundos do
gerador (`treinar --cenario brasil`), confere o SHA-256 de cada um com o manifesto e recusa os mundos 901 a 905. A
avaliação (`avaliar --cenario brasil`) só aceita mundos que não entraram no treino. Os testes usam mundos pequenos
com sementes de teste; nenhum mundo de desenvolvimento foi treinado.

**Nota de 09/12/2026, etapa 2 feita:** o código da etapa 2 da seção "Ordem" entrou na branch `Modelagem-RN`, com
testes em dados sintéticos:
- a representação G2 nas duas implementações dos atributos (RN-M04);
- um manifesto por modelo no provisionamento, com o modelo brasileiro na subpasta `brasil` de `modelos/` e de
  `artefatos_ml/`;
- a escolha pelo arquivo no painel (RN-M13).

Com só o modelo do IBM em `modelos/`, o painel dá os mesmos scores de antes. Dois itens do "Impacto" ficaram de
outro jeito:
- a contagem dos formatos de cada cenário, antes da análise, ficou na API (`modelo_previsto`), e não em
  `src/painel/datasets.py`;
- `src/ml/previsao.py` não mudou: a CLI `prever` continua com o modelo do IBM.

Ainda falta o treino a partir dos arquivos do gerador (`src/treino/`), necessário antes da etapa 3.

**Nota de 09/12/2026, depois da decisão:** aprovada no mesmo dia, sem mudança no texto. O status passou de "proposta"
para "aceita". A RN-M11-v2 e a RN-M13 entraram no catálogo de regras (seção 9 do documento principal). A RN-M13 ainda
não está implementada: até a etapa 2 da seção "Ordem", o painel tem só o modelo do IBM, e toda análise usa esse
modelo.

Data: 09/12/2026. Status: aceita. Aprovada por: Guilherme Lombardi, em 09/12/2026, ao responder que a equipe aprovou
a decisão como proposta. Escrita como proposta, a pedido dele, no mesmo dia. Branch: `Modelagem-RN`. Item R40 do
[ROADMAP](../projeto/ROADMAP.md); etapas M6 e M7 da [trilha de melhoria do modelo](../projeto/TRILHA_DO_MODELO.md).

## Contexto

A [decisão 0003](0003-protocolo-de-treino-e-avaliacao.md) prevê dois cenários de uso: o estrangeiro (IBM AML) e o
brasileiro (gerador próprio e, um dia, dados de um banco). O painel tem um modelo só, o do IBM
(`lavagem-20261102T083253Z`, 49 atributos, treinado no HI-Small).

Um arquivo brasileiro já entra no painel: o gerador grava o formato em português (RN-D01), com PIX, TED, boleto,
cartão e espécie em real. O painel avisa que esses formatos não foram vistos no treino (RN-D05) e pontua o arquivo
com o modelo do IBM. No mundo 42 do gerador 0.1.0, foram 128.402 transações e nenhum alerta
([README do gerador](../../pesquisa/gerador_brasil/README.md)).

Três estudos, todos com registro commitado antes do treino, mediram o que acontece em cada caminho. Os números são a
AP sem continuação, a métrica principal da RN-M09-v2:

| estudo | o que mediu | resultado |
|---|---|---|
| [Dois cenários](../../pesquisa/trilha_modelo/DOIS_CENARIOS_RELATORIO.md), gerador 0.1.0 | Se um modelo serve ao outro cenário | Não serve, nos dois sentidos. O modelo do IBM, no mundo brasileiro, teve 0,018, contra 0,575 do modelo brasileiro. O modelo brasileiro, no HI-Small, teve 0,0015, contra 0,228 do modelo do IBM |
| Dois cenários | Se um modelo treinado com os dois cenários juntos serve aos dois | Não serve. No IBM, caiu para 0,052. No Brasil, foi melhor que o modelo só brasileiro (0,684 contra 0,575) |
| Dois cenários | Quanto custa trocar o formato por uma categoria comum e tirar a identidade da moeda (representação G2) | Nada comprovado: 0,228 sem as colunas de moeda, contra 0,222 com elas, no HI-Small |
| [BR0](../../pesquisa/trilha_modelo/BR0_03_RELATORIO.md), gerador 0.3.0 | Referência do modelo brasileiro | 0,419 no mundo 301 (de 0,389 a 0,445 nas 5 sementes; intervalo de 95% de 0,336 a 0,556) e 0,427 no mundo 302. O modelo do IBM, no mesmo mundo, teve 0,027 |

O efeito no uso também foi medido. Com o próprio limiar, o modelo do IBM sem moeda daria de 15.365 a 27.853 alertas
em 21 dias no mundo brasileiro 101, com precisão de 0,010 a 0,017. O modelo brasileiro, no mesmo mundo, deu de 661 a
803 alertas, com precisão de 0,545 a 0,610 (estudo dos dois cenários, gerador 0.1.0).

Pela regra registrada no estudo dos dois cenários, o caminho é um modelo por cenário. Pela regra registrada na BR0,
o modelo brasileiro do gerador 0.3.0 tem uma referência aceita, e a decisão pode ser escrita.

As regras de hoje falam de um modelo só:
- a RN-M11 trata de "o modelo distribuído";
- o painel usa sempre a cabeça `lavagem` do mesmo arquivo (`src/painel/pipeline.py`, `src/painel/api.py`,
  `src/painel/contexto_sentinel.py`, `src/ml/previsao.py`).

## Opções

| opção | o que muda | esforço | risco | evidência |
|---|---|---|---|---|
| 1. Manter só o modelo do IBM | Nada | Nenhum | O painel continua sem servir a dados brasileiros: nenhum alerta com os formatos brasileiros, ou uma avalanche de alertas errados se os formatos forem trocados pelos do IBM | Dois cenários, BR0, mundo 42 |
| 2. Um modelo único, treinado nos dois cenários | Um modelo novo para os dois | Médio | Perdeu no IBM (0,052 contra 0,228). Outra forma de juntar os cenários não foi medida | Dois cenários, item 3 |
| **3. Um modelo por cenário, escolhido pelo arquivo** | Segundo modelo distribuído; o painel escolhe o modelo pelos formatos de pagamento do arquivo; regra nova | Alto | Dois modelos para manter. O modelo brasileiro foi treinado em dados da própria equipe e pode ser lido como um modelo de banco brasileiro | Dois cenários e BR0 |
| 4. Um modelo por cenário, escolhido pela pessoa na tela | Igual à opção 3, com a escolha feita à mão | Alto | Uma escolha errada repete o problema da opção 1, sem aviso. É um passo a mais em toda análise | Os mesmos da opção 3 |

## Evidência

- **Medido,** com registro antes:
  - o modelo de cada cenário não serve ao outro;
  - o modelo único perde no IBM;
  - a representação G2 não perde no IBM;
  - a referência do modelo brasileiro no gerador 0.3.0;
  - o modelo brasileiro não cai em outro mundo do mesmo gerador (0,427 no mundo 302).

  Detalhes nos relatórios citados no contexto.
- **Não medido:**
  - **dados reais.** O modelo brasileiro só viu dados gerados pela equipe. Os 0,419 medem o quanto as regras do
    gerador são aprendíveis, e não o desempenho num banco (RN-C01; trilha, M7, item 5);
  - **confirmação única.** Nem o modelo brasileiro (mundos 901 a 905 do gerador 0.3.0) nem a representação G2 no IBM
    (HI-Medium, na M6) foram medidos num conjunto nunca consultado;
  - **configuração própria para o Brasil.** Todos os modelos brasileiros usaram a configuração escolhida no IBM;
  - **outras formas de juntar os cenários,** por exemplo com o mesmo peso por classe dentro de cada cenário;
  - **arquivos que misturam os dois cenários.** Nenhum conjunto estudado tem esse caso;
  - **custo no painel** de ter dois modelos: tempo de início e memória.

## Decisão

Opção 3, nesta ordem e com estes limites.

### O que passa a valer

1. **Um modelo por cenário.** O NodeWatch passa a ter um modelo para o cenário estrangeiro (IBM AML) e um para o
   brasileiro. Cada modelo:
   - é treinado só com dados do próprio cenário;
   - tem limiar, preparador (câmbio, categorias e quantis, RN-M10) e versão próprios;
   - tem arquivo, manifesto e metadados próprios em `modelos/`, para que trocar um não mexa no outro.
2. **Escolha pelo arquivo** (RN-M13, nova). A análise usa o modelo do cenário a que pertencem os formatos de
   pagamento do arquivo:
   - os metadados de cada modelo listam os formatos vistos no treino. No IBM: ACH, Wire, Cheque, Credit Card, Cash,
     Bitcoin e Reinvestment. No Brasil: PIX, TED, Boleto, Cartão e Espécie. As duas listas não têm nome em comum;
   - a moeda não decide, porque o IBM AML também tem real;
   - a análise usa o modelo cujo treino viu os formatos de mais linhas do arquivo. Em empate, inclusive quando
     nenhuma linha tem formato conhecido, usa o modelo do cenário estrangeiro, como hoje;
   - as linhas com formato do outro cenário são pontuadas pelo modelo escolhido e contadas no aviso de formato não
     visto no treino (RN-D05);
   - o cenário, a versão e o limiar do modelo usado ficam no manifesto da análise e aparecem na tela;
   - se o modelo escolhido não passar na conferência de integridade (RN-M06), a análise termina em erro, com causa
     e ação (RN-E06). Ela não troca de modelo sozinha;
   - enquanto `modelos/` tiver só o modelo do IBM, a escolha sempre dá esse modelo, e o painel funciona como hoje.
3. **Representação dos atributos.** O modelo brasileiro usa a representação G2, a mesma da BR0, com 34 colunas: os
   atributos *point-in-time* de hoje, com o formato trocado por uma categoria comum (ACH e PIX são "transferência de
   varejo", Wire e TED são "transferência de alto valor"…), sem as colunas de identidade da moeda e com
   `moeda_diferente`. O modelo do IBM continua com as 49 colunas. As duas implementações dos atributos, a do lote e
   a incremental, passam a produzir as duas representações, conferidas contra a mesma referência (RN-M04).
4. **Distribuir o modelo brasileiro** segue a RN-M11-v2:
   - o candidato é congelado nos mundos de desenvolvimento do gerador 0.3.0, com registro antes (RN-M12). A semente
     do modelo a distribuir fica no registro: a 42, se ele não disser outra (RN-M08-v2, item 5);
   - o candidato é medido uma vez nos mundos de confirmação 901 a 905 do gerador 0.3.0, gerados só na hora da
     consulta, junto com o modelo do IBM;
   - o registro da confirmação fixa o critério antes da consulta. No mínimo, o candidato precisa ganhar do modelo do
     IBM nesses mundos pelo critério de ganho (RN-M08-v2, item 7);
   - os três arquivos do modelo brasileiro entram em `modelos/` no mesmo commit, gerados por
     `--preparar-distribuicao`.
5. **O que se diz do modelo brasileiro.** Todo número dele diz que veio de dados gerados pela própria equipe, com a
   versão do gerador e os mundos, além da ressalva de dados sintéticos (RN-C01). Nenhum texto o apresenta como
   modelo de banco brasileiro. Scores de modelos diferentes não se comparam (RN-S04). O score continua sendo ordem
   de prioridade, com alerta em 701 ou mais: o limiar de cada modelo vira 701 (RN-S01, RN-S02).

### Ordem

1. **Candidatos brasileiros,** em `pesquisa/`, contra a referência de 0,419. Um candidato só é melhor se a média
   dele passar de 0,474 e se o intervalo de 95% da diferença ficar acima de zero. Isso não depende desta decisão.
2. **Código, com testes em dados sintéticos** (RN-O06): a representação G2 nas duas implementações, vários modelos
   no provisionamento e a escolha pelo arquivo no painel. Com um modelo só em `modelos/`, o painel funciona como
   hoje.
3. **Confirmação única** do modelo brasileiro, nos mundos 901 a 905 do gerador 0.3.0, com registro antes.
4. **Distribuição,** se a confirmação passar pelo critério registrado. A troca abre uma versão MAIOR do sistema
   ([CHANGELOG](../../CHANGELOG.md)).

### O que esta decisão não faz

- **Não troca o modelo do IBM.** Levar o IBM à representação G2 é trocar o modelo distribuído do cenário
  estrangeiro. Isso fica para a M6, com a confirmação no HI-Medium e no LI-Medium e decisão própria.
- **Não cria escolha manual do modelo.** Se ela fizer falta, entra com decisão própria.
- **Não fecha a pergunta do modelo único.** Outra forma de juntar os cenários é pergunta nova, com registro antes.
- **Não trata de dados de um banco.** Um modelo treinado no gerador não é usado em dados reais sem nova validação
  nos dados do banco (trilha, M7, item 5). Como os dados de um banco entram (cenário novo ou novo treino do modelo
  brasileiro) é decisão da M7.

## Regras afetadas

Valem a partir da aprovação. O catálogo (seção 9 do [documento principal](../DOCUMENTO_PRINCIPAL.md#9-regras-de-negócio))
só muda depois dela.

- **RN-M11 → RN-M11-v2:** "Acrescentar ou trocar o modelo distribuído de um cenário exige: candidato congelado pela
  validação, medição numa base ou período do mesmo cenário ainda não consultado, decisão registrada e os três
  arquivos daquele modelo em `modelos/` (modelo, manifesto, metadados) no mesmo commit, gerados por
  `--preparar-distribuicao`. Mexer no modelo de um cenário não mexe no do outro."
- **RN-M13 (nova): escolha do modelo pelo arquivo.** "Cada análise usa o modelo cujo treino viu os formatos de
  pagamento de mais linhas do arquivo; em empate, o do cenário estrangeiro. O cenário, a versão e o limiar do modelo
  usado ficam no manifesto e aparecem na tela. A análise não troca de modelo sozinha."
- **Sem mudança no texto, com efeito novo:**
  - RN-M04: vale para as duas representações, de 49 e de 34 colunas;
  - RN-M06 e RN-M10: valem para cada modelo, com o próprio SHA-256 e o próprio preparador;
  - RN-D05: "formato não visto no treino" passa a querer dizer "no treino do modelo usado";
  - RN-S04: scores de modelos diferentes também não se comparam;
  - RN-S05: as 8 regras dos motivos ficam iguais; os limites (taxa por formato, p99) vêm do treino do modelo usado;
  - RN-P03 e RN-C01: quando o modelo brasileiro for distribuído, o porquê da RN-P03 e a ressalva da RN-C01 citam
    também o gerador da equipe.

## Impacto

- **Código:**
  - `src/ml/preparacao.py` e `src/ml/incremental.py`: a representação G2, com `testes/ml/referencia_financeira.py`
    (RN-M04);
  - `src/ml/provisionamento.py`: um manifesto por modelo e a conferência de cada um; `modelos/` e `artefatos_ml/`
    ganham um lugar por cenário, e a regra do modelo treinado na própria máquina vale para cada um;
  - `src/ml/previsao.py`, `src/painel/pipeline.py`, `src/painel/api.py` e `src/painel/contexto_sentinel.py`: o
    modelo do cenário no lugar da cabeça `lavagem` fixa; métricas oficiais por modelo;
  - `src/painel/datasets.py`: contagem dos formatos de cada cenário na validação;
  - `src/treino/`: treino a partir dos arquivos do gerador;
  - `interface/`: o modelo usado, na Visão geral e nos detalhes técnicos.
- **Testes:**
  - escolha do modelo com arquivo do IBM, do Brasil, misto e sem formato conhecido;
  - provisionamento com dois modelos sintéticos, inclusive um que falha na conferência;
  - G2 nas duas implementações contra a referência;
  - com um modelo só, o painel dá os mesmos scores de hoje.
- **Documentos,** pelo [mapa de impacto](../projeto/ESCOPO_E_DIRETRIZES.md#5-mapa-de-impacto-se-mudar-isto-confira-aquilo),
  linhas "Lista ou número de atributos" e "Modelo ou limiar":
  - seção 9 do documento principal (RN-M11-v2 e RN-M13);
  - README, manual, painel do analista, apresentação e site, onde dizem "49 atributos" ou citam um modelo só;
  - `modelos/README.md` e `docs/ml/`;
  - [trilha](../projeto/TRILHA_DO_MODELO.md), ROADMAP (R40), estado de funcionamento e CHANGELOG.
- **O que não muda:**
  - o modelo do IBM: arquivo, limiar, 49 atributos e números;
  - o score de 0 a 1000, as faixas e o alerta em 701 ou mais;
  - os formatos de entrada (RN-D01);
  - o que sai da máquina.
- **Versão:** classe C. A distribuição do modelo brasileiro abre uma versão MAIOR do sistema.

## Reversão

Uma nova decisão volta ao modelo único e revoga a RN-M13 e a RN-M11-v2. Antes da distribuição, basta não seguir com
as etapas: com só o modelo do IBM em `modelos/`, a escolha pelo arquivo sempre dá esse modelo. Depois da
distribuição, os arquivos do modelo brasileiro saem de `modelos/`, e o painel volta a funcionar como hoje.
