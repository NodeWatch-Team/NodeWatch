# Trilha de melhoria do modelo

Plano para refazer o treino e a avaliação do modelo de lavagem com um protocolo que produza números confiáveis, e
para aproximar o NodeWatch do que um banco vê de verdade. Junta numa lista só os problemas que hoje estão espalhados
em vários relatórios, diz o efeito de cada um e propõe etapas em ordem, cada uma com critério de pronto.

**Nota de 09/12/2026, noite: modelo brasileiro distribuído.** O C1 congelado foi para `modelos/brasil/` sem novo
treino (etapa 4 da [decisão 0004](../decisoes/0004-um-modelo-por-cenario.md)). Um arquivo com os formatos do gerador
passa a usar o modelo brasileiro, e um arquivo do IBM AML continua com o modelo do IBM e os mesmos scores. Os números
publicados do modelo brasileiro são os da confirmação (0,447), com a ressalva do gerador.

**Nota de 09/12/2026, noite: confirmação feita.** A confirmação única rodou como registrada
([relatório](../../pesquisa/trilha_modelo/CONFIRMACAO_BR_RELATORIO.md)). Nos mundos 901 a 905, a AP sem continuação do C1 congelado foi de 0,447, com intervalo de 95%
de 0,407 a 0,502 e faixa das 5 sementes de 0,420 a 0,447. A do modelo do IBM foi de 0,018, sem nenhum alerta. O C1
passou nas três condições, e a etapa 4 (distribuição) pode seguir. O número caiu 0,042 em relação ao mundo 302 da
BR1, e a variação entre mundos (0,078) ficou maior que a variação entre sementes (0,027). Os mundos 901 a 905 agora
estão consultados.

**Nota de 09/12/2026, noite: confirmação registrada.** O [registro da confirmação única](../../pesquisa/trilha_modelo/CONFIRMACAO_BR_REGISTRO.md) do modelo
brasileiro (etapa 3 da decisão 0004) foi commitado antes de gerar os mundos 901 a 905. O C1 congelado é medido uma
vez nesses mundos, junto com o modelo do IBM distribuído. A confirmação passa se o C1 ganhar do modelo do IBM por
mais de 0,056 na AP sem continuação, com o intervalo da diferença acima de zero, e se ganhar em cada um dos cinco
mundos. A linha da consulta já está no registro de uso (seção 3.2).

**Nota de 09/12/2026, noite: BR1 feita.** A BR1 rodou como registrada ([relatório](../../pesquisa/trilha_modelo/BR1_RELATORIO.md)). A referência refeita
pelo `src/treino/` deu 0,415, dentro da faixa da BR0. Dos quatro candidatos, só o treino em três mundos (C1) ganhou:
AP sem continuação de 0,485 no mundo 301 e de 0,480 no mundo 302, contra 0,415 e 0,418. Ele foi congelado com a
semente 42 (`lavagem-brasil-20261209T220530Z`) para a confirmação única nos mundos 901 a 905, que precisa de registro
próprio antes. O modelo distribuído não mudou.

**Nota de 09/12/2026, noite: BR1 registrada.** O [registro da BR1](../../pesquisa/trilha_modelo/BR1_REGISTRO.md),
etapa 1 da decisão 0004, foi commitado antes de qualquer treino. Ele refaz a referência brasileira pelo código do
`src/treino/` e compara com ela quatro candidatos, cada um com uma mudança só:
- três mundos no treino;
- folha menor na Random Forest;
- boosting;
- todos os negativos.

O vencedor, ou a referência se nenhum ganhar, é congelado com a semente 42 para a confirmação nos mundos 901 a 905.
Nenhum modelo foi treinado ainda.

**Nota de 09/12/2026, noite: treino pelo gerador.** O `src/treino/` treina e avalia o modelo brasileiro a partir
dos mundos do gerador (`treinar --cenario brasil` e `avaliar --cenario brasil`), com o protocolo da decisão 0003. O
treino recusa os mundos de confirmação 901 a 905. Foi testado só em mundos pequenos com sementes de teste. O próximo
passo da decisão 0004 é a etapa 1, os candidatos brasileiros, com registro antes.

**Nota de 09/12/2026, noite: etapa 2 da decisão 0004 feita.** O código tem a representação G2 nas duas
implementações dos atributos, um manifesto por modelo no provisionamento e a escolha do modelo pelo arquivo no painel
(RN-M13), com testes em dados sintéticos. Com só o modelo do IBM em `modelos/`, o painel dá os mesmos scores de
antes. Antes da confirmação (etapa 3), falta o treino a partir dos arquivos do gerador em `src/treino/`.

**Nota de 09/12/2026, fim do dia: decisão 0004 aceita.** A [decisão 0004](../decisoes/0004-um-modelo-por-cenario.md)
cria um modelo por cenário (R40), escolhido pelos formatos de pagamento do arquivo (RN-M11-v2 e a regra nova RN-M13).
O modelo brasileiro usa a representação G2 e só é distribuído depois de uma confirmação única nos mundos 901 a 905
do gerador 0.3.0. O modelo do IBM fica como está até a M6. A ordem é: candidatos brasileiros, código, confirmação e
distribuição. Por enquanto, nada mudou no painel nem no modelo.

**Nota de 09/12/2026, fim do dia: gerador 0.3.0 e segunda rodada da BR0.** O gerador 0.3.0 corrigiu as transferências
isoladas, que passaram a copiar o valor e o formato do movimento normal da conta. Na segunda rodada da BR0
([relatório](../../pesquisa/trilha_modelo/BR0_03_RELATORIO.md)), um modelo quase não as acha (recall de 0,003 a
0,006), como os positivos sem padrão do IBM. A referência do cenário brasileiro passa a ser 0,419 (amplitude de
0,056), no lugar de 0,556. O modelo do IBM fica em 0,027. Pela regra registrada, a decisão do R40 pode ser escrita.

**Nota de 09/12/2026, fim do dia: BR0 feita.** A referência do cenário brasileiro foi medida no gerador 0.2.0
([relatório](../../pesquisa/trilha_modelo/BR0_RELATORIO.md)): AP sem continuação de 0,556, com amplitude de 0,035
entre sementes. O modelo do IBM continua sem servir ao Brasil (0,035), e o brasileiro cai só 4% em outro mundo. Pela
regra registrada, a decisão do R40 pode ser escrita. A análise complementar achou um defeito do gerador: as
transferências isoladas de pessoa física têm valor alto demais e são fáceis de achar, ao contrário dos positivos sem
padrão do IBM. A correção fica para uma versão 0.3.0, que pede refazer a BR0.

**Nota de 09/12/2026, mais tarde: gerador brasileiro 0.2.0.** Cada tentativa passou a ter duração própria, e o gerador
ganhou transferências de lavagem isoladas, sem tipologia. No mundo de conferência, a continuação de tentativas caiu
para 16% dos positivos da validação (na 0.1.0, de 73% a 88%), perto do LI-Small (21%)
([gerador](../../pesquisa/gerador_brasil/README.md#versões)). Nenhum modelo foi treinado na 0.2.0 ainda.

**Nota de 09/12/2026, à tarde: estudo dos dois cenários feito.** Fora das etapas M2 a M6, o estudo perguntou se
um mesmo modelo serve ao IBM AML e ao cenário brasileiro do gerador
([relatório](../../pesquisa/trilha_modelo/DOIS_CENARIOS_RELATORIO.md)). Pela regra registrada antes:
- o modelo de cada cenário não serve ao outro;
- o modelo treinado com os dois juntos perdeu no IBM (AP sem continuação de 0,052 contra 0,228);
- tirar a identidade da moeda e trocar o formato por uma categoria comum (ACH e PIX, Wire e TED…) não custou nada no
  IBM.

O caminho registrado passa a ser um modelo por cenário, com os mesmos atributos (R40, classe C, ainda sem decisão).
O estudo também reforça a P4: no LI-Small, o modelo do IBM cai de 0,228 para 0,046. E mostra que o gerador precisa de
uma versão 0.2.0 antes de servir de base de treino, porque de 73% a 88% dos positivos da validação são continuação
de tentativas. O modelo distribuído não mudou.

**Nota de 09/12/2026: M1 feita.** O protocolo virou regra pela
[decisão 0003](../decisoes/0003-protocolo-de-treino-e-avaliacao.md): RN-M08-v2, RN-M09-v2 e a regra nova RN-M12. Ele
vale para o cenário estrangeiro (IBM AML) e para o brasileiro (gerador e, um dia, dados de um banco). A métrica
principal passa a ser a AP sem continuação. Um candidato só é melhor se a média dele superar a da referência por mais
de 0,016 (a amplitude da M0) e se o intervalo de 95% do bootstrap pareado ficar acima de zero. Isso substitui o
critério "0,026 ou 0,016" da nota de 08/12/2026. A separação por tentativa está em `src/treino/` (opção
`separar_por_tentativa`, desligada por padrão), com teste automatizado. As etapas M2, M3 e M4 já podem começar,
cada uma com registro antes.

**Nota de 08/12/2026: M0 feita e M7 começada.** A M0 rodou no mesmo dia, como registrada
([relatório](../../pesquisa/trilha_modelo/M0_RELATORIO.md)). Só pela semente do treino, a AP de validação vai de
0,472 a 0,498, e sem a continuação de tentativas, de 0,212 a 0,228. O modelo distribuído (0,499) é o topo dessa
faixa. Daqui em diante, um candidato só conta como melhor se ganhar mais de 0,026 na AP de validação ou mais de 0,016
na AP sem continuação. A separação por tentativa ficou no script da M0, e não em `src/treino/`: isso passa para a M1.
A M7 começou com o [gerador brasileiro](../../pesquisa/gerador_brasil/README.md), versão 0.1.0. Os arquivos dele
passam pelo painel, e o modelo distribuído não se transfere para eles. A próxima etapa é a M1. O texto abaixo é o da
versão 1.0.

**Versão 1.0, de 08/12/2026. Situação: proposta.** Nenhuma etapa começou, e o modelo distribuído continua sendo
`lavagem-20261102T083253Z`. Uma etapa de classe C só começa depois de uma decisão registrada em
[`docs/decisoes/`](../decisoes/README.md) ([ESCOPO](ESCOPO_E_DIRETRIZES.md), seção 4.1). Revise esta trilha no fim
de cada etapa. Mudança de plano entra como nota datada no topo, sem apagar o texto original.

**Onde esta trilha se encaixa:**

| documento | papel |
|---|---|
| **esta trilha** | O que está errado no treino e na avaliação do modelo, e em que ordem corrigir |
| [`MAPA_DE_EVOLUCAO.md`](MAPA_DE_EVOLUCAO.md) | Direção geral. As frentes F4 (qualidade do score), F6 (pesquisa de sinais) e F7 (fora do laboratório) seguem esta trilha |
| [`ROADMAP.md`](ROADMAP.md) | Itens um a um. As etapas daqui correspondem aos itens R34 a R38 e usam os itens R15 a R25 |
| [`docs/ml/README.md`](../ml/README.md) e [`RELATORIO_ML.md`](../ml/RELATORIO_ML.md) | Como o modelo atual foi treinado e medido |
| [`RELATORIO_HI_LARGE.md`](../../pesquisa/hi_large/RELATORIO_HI_LARGE.md) | Estudo que já aplicou parte destes princípios: plano registrado antes, purga por tentativa, consulta única |

---

## 1. Diagnóstico: o que está errado no treino e na avaliação

**Em uma frase:** o modelo funciona e é reproduzível, mas os números que o descrevem são mais otimistas do que
deveriam, e não dizem quanto ele varia nem como se sai fora do mundo simulado em que foi treinado.

**O modelo distribuído, para referência:**
- treinado em 02/11/2026 no IBM AML HI-Small: 5.078.345 transações, 5.177 de lavagem, de 01 a 18/09/2022;
- divisão por dia: treino de 01 a 06/09 (3.248.921 transações, 2.530 de lavagem), validação de 07 a 08/09 (965.524;
  1.036) e teste de 09 a 10/09 (862.792; 956);
- de 11/09 em diante, o gerador produz de 58% a 73% de lavagem por dia. Esse trecho (a "cauda") fica fora das
  métricas;
- no teste: average precision (AP) 0,464, precisão 0,627 (389 de 620 alertas) e recall 0,407.

**Os dez problemas.** Todos já estavam registrados em algum documento; aqui ficam juntos.

| # | problema | evidência | efeito | fonte |
|---|---|---|---|---|
| P1 | Treinado com o cálculo em lote anterior à correção de 09/11/2026 | As somas em USD do lote tinham erro de até 5,0% em `soma_env_origem_usd_24h` e `razao_saida_entrada_24h` no teste do HI-Small, e de até 27% no HI-Large. Com o lote corrigido, o teste dá os mesmos 620 alertas e a mesma AP (0,4640) | No teste, nenhum efeito medido. Mas o modelo aprendeu com atributos um pouco diferentes dos que o painel calcula, e o retreino com o lote corrigido nunca foi feito | [RELATORIO_ML](../ml/RELATORIO_ML.md), seção 4; [RELATORIO_HI_LARGE](../../pesquisa/hi_large/RELATORIO_HI_LARGE.md), seção 3.4 |
| P2 | O período de teste foi consultado mais de uma vez | Consultado três vezes até 02/11/2026: avaliação de 26/10, comparação de 9 candidatos na auditoria e reavaliação de 02/11. Usado de novo, só para descrever, na pesquisa do HI-Large (09/11/2026). O protocolo foi desenhado depois de olhar os rótulos de todos os dias | Os números de teste não são uma estimativa inédita: escolhas feitas depois de ver o teste podem ter favorecido o modelo. A regra RN-M08 pede "teste medido uma vez" | [RELATORIO_ML](../ml/RELATORIO_ML.md), seção 4 |
| P3 | Tentativas de lavagem atravessam a divisão | 206 das 370 tentativas do arquivo de padrões têm transações em mais de um período. 64% das linhas de padrão do teste vêm de tentativas iniciadas no treino ou na validação | O modelo já viu o começo de muitas tentativas que depois mede no teste, e o recall nessas linhas sai otimista | [RELATORIO_ML](../ml/RELATORIO_ML.md), seção 3 |
| P4 | Janela curta e um só mundo simulado | Treino de 6 dias, validação de 2 e teste de 2, todos do mesmo mundo. No LI-Small (outro mundo, com menos lavagem), o mesmo modelo teve precisão 0,275, recall 0,200 e AP 0,175 | Não se sabe quanto do desempenho vem da lavagem e quanto vem de particularidades deste mundo simulado | [Sprint 3](../academico/linguagens_formais_e_automatos/Grupo1_Sprint3.md), seção de resultados |
| P5 | Uma semente só | Todo o treino usou `semente = 42` (`src/ml/config.py`) | Não se sabe quanto AP, precisão e recall mudam só pelo acaso do treino. Diferenças pequenas entre candidatos podem ser ruído | `src/ml/config.py` |
| P6 | O treino tem o passado das contas e o painel não | No treino, cada transação tem o histórico das contas desde 01/09/2022. O painel começa cada análise com o estado vazio (RN-M05). No LI-Small, 41% das transações tiveram menos de 72 h de histórico, com recall 0,084, contra 0,242 nas demais | O desempenho no painel fica abaixo do medido no teste, e o teste não mostra essa diferença | [Sprint 3](../academico/linguagens_formais_e_automatos/Grupo1_Sprint3.md); RN-M05 |
| P7 | Os atributos enxergam todas as instituições | Os atributos da conta de destino (por exemplo, `n_rec_destino_24h` e `orig_distintas_destino`) contam transações de todos os bancos do arquivo | Um banco real só vê as transações em que um cliente seu é origem ou destino. Com a visão de um banco, parte desses atributos mudaria. O efeito nunca foi medido | `src/ml/preparacao.py` |
| P8 | Limiar pelo máximo F1, score sem calibração | O limiar 0,0910 é o que maximiza o F1 na validação, sem custo de erro e sem capacidade de investigação | Ninguém escolheu o número de alertas por dia: ele depende da prevalência do arquivo. No LI-Small foram 2.592 alertas, com precisão 0,275 | RN-M08, RN-S04; ROADMAP R17 e R18 |
| P9 | Lavagem fora das tipologias quase não gera alerta | 1.968 dos 5.177 positivos não pertencem a nenhuma das 8 tipologias do arquivo de padrões. No teste, o recall nos 371 positivos sem padrão é 0,019 | O modelo aprendeu as tipologias do gerador e quase nada além delas | [RELATORIO_ML](../ml/RELATORIO_ML.md), seções 2 e 3 |
| P10 | Viés de formato de pagamento | ACH concentra cerca de 87% da lavagem; Wire e Reinvestment não têm nenhum caso. No LI-Small, os 2.592 alertas foram todos ACH, e os 954 positivos de outros formatos ficaram sem alerta | Parte do desempenho vem só do formato, que pode ser artefato do gerador | [RELATORIO_ML](../ml/RELATORIO_ML.md), seção 3; [Sprint 3](../academico/linguagens_formais_e_automatos/Grupo1_Sprint3.md) |

**O que este diagnóstico não quer dizer:**
- O modelo não está quebrado. A inferência é determinística (RN-M07), o arquivo confere com o SHA-256 (RN-M06), e o
  cálculo em lote coincide com o incremental (RN-M04).
- Os números de teste não são falsos: foram medidos de fato, mas num período reutilizado. A leitura correta é
  "desempenho no período de 09 e 10/09/2022 do HI-Small, já consultado três vezes", e não "desempenho esperado".

## 2. Princípios para todo treino e toda avaliação daqui em diante

| # | princípio | o que fazer | resolve |
|---|---|---|---|
| T1 | **Registrar antes de treinar** | Antes de treinar ou consultar, commitar um registro com dados e períodos, candidatos, métricas, critério de decisão e critério de parada. Mudança depois disso é emenda datada, registrada antes do experimento que ela muda, como nas emendas do HI-Large | P2 |
| T2 | **Cada consulta com rótulo gasta o período** | Um período de teste é medido uma vez para decidir. Depois disso, ele só serve para descrever. A tabela da seção 3.2 registra cada consulta | P2 |
| T3 | **Separar por tentativa** | Validação e teste excluem a continuação de tentativas iniciadas em período anterior, e essa é a métrica principal (como a Emenda 1 do HI-Large). As linhas excluídas são reportadas à parte | P3 |
| T4 | **Medir a variação** | Treinar cada configuração com 5 sementes, fixadas no registro, e reportar média, mínimo e máximo. Para cada métrica, intervalo de confiança por bootstrap em blocos de dia. Uma diferença menor que a variação entre sementes não é melhoria | P5 |
| T5 | **Mesmo regime de histórico** | Avaliar no mesmo regime em que o painel vai pontuar: ou o painel passa a receber histórico (R15), ou a avaliação também começa com o estado vazio. As transações com `historico_incompleto` são sempre reportadas à parte | P6 |
| T6 | **Métricas que o analista sente** | Além da AP: precisão e recall nas k primeiras transações do dia, com k igual ao que uma equipe consegue investigar; falsos alertas por 10 mil transações; recall por formato, por tipologia, nos positivos sem padrão e nas tentativas novas | P8, P9, P10 |
| T7 | **Medir fora do mundo de treino** | Todo candidato a modelo distribuído é medido em pelo menos um conjunto de outro mundo simulado, ainda não consultado (seção 3) | P4 |
| T8 | **Uma mudança por vez** | Cada etapa compara contra a referência da etapa M0, com as mesmas sementes. Mudar duas coisas juntas impede saber qual delas ajudou | todos |

## 3. Papel de cada conjunto de dados

### 3.1 Os seis conjuntos do IBM AML

O IBM AML ([Kaggle](https://www.kaggle.com/datasets/ealtman2019/ibm-transactions-for-anti-money-laundering-aml))
tem seis conjuntos, gerados pelo mesmo simulador, o AMLworld ([Altman et al., 2023](https://arxiv.org/abs/2306.16424)).
São seis mundos simulados: dois níveis de lavagem (HI, com mais; LI, com menos) em três tamanhos. Mundos diferentes
têm contas e históricos diferentes: o HI-Small e o HI-Large têm só 19 contas em comum
([RELATORIO_HI_LARGE](../../pesquisa/hi_large/RELATORIO_HI_LARGE.md)). Por isso dá para treinar num conjunto e
testar em outro, que é o teste mais forte de que o modelo não decorou um mundo só.

| conjunto | transações | situação em 08/12/2026 | papel nesta trilha |
|---|---|---|---|
| HI-Small | 5.078.345 (conferido) | Treino, validação e teste do modelo atual; teste consultado três vezes | **Desenvolvimento**: treino e validação. O teste dele passa a servir só para descrever |
| LI-Small | 6.924.049 (conferido no painel) | Consultado uma vez com rótulo (Sprint 3, análise de 15/11/2026) | **Desenvolvimento**: medir o regime sem histórico e o viés de formato. Não decide troca de modelo |
| HI-Medium | cerca de 31,9 milhões (Kaggle, não conferido) | Nunca usado | **Confirmação 1**: uma consulta única do candidato congelado (etapa M6, item R16) |
| LI-Medium | cerca de 31,3 milhões (Kaggle, não conferido) | Nunca usado | **Confirmação 2**: a mesma consulta, num mundo com menos lavagem. Mostra o efeito da prevalência sobre o limiar |
| HI-Large | 179.702.229 (conferido) | De 01 a 23/08/2022, usado na pesquisa do HI-Large; de 24/08/2022 em diante, nunca consultado | **Reserva**: não tocar até a M6. Só entra se a confirmação precisar ser repetida, com emenda registrada antes |
| LI-Large | cerca de 176,1 milhões (Kaggle, não conferido) | Nunca usado | **Reserva final**: não tocar nesta trilha |

**Regras de uso:**
- Antes de abrir um conjunto novo, conferir e registrar o SHA-256 dos arquivos, como foi feito no HI-Large.
- A auditoria de um conjunto novo pode contar transações e positivos por dia para achar a cauda do gerador. A regra
  de corte da cauda é escrita antes de olhar a contagem (por exemplo, "ficam de fora os dias com mais de 10 vezes a
  prevalência mediana").
- Um conjunto novo é avaliado no regime de histórico definido pelo princípio T5.

### 3.2 Registro de uso

Atualize esta tabela a cada consulta com rótulo, antes de ler o resultado.

| data | conjunto e período | o que foi medido | para quê | registro |
|---|---|---|---|---|
| 26/10/2026 | HI-Small, 09 e 10/09/2022 | Primeiro modelo | Descrever | [RELATORIO_ML](../ml/RELATORIO_ML.md) |
| 02/11/2026 | HI-Small, 09 e 10/09/2022 | 9 candidatos da auditoria | Comparar | [RELATORIO_ML](../ml/RELATORIO_ML.md), seção 4 |
| 02/11/2026 | HI-Small, 09 e 10/09/2022 | Modelo distribuído, reavaliado | Descrever | [RELATORIO_ML](../ml/RELATORIO_ML.md), seção 1.3 |
| 09/11/2026 | HI-Large, 01 a 23/08/2022 | Pesquisa S+L, rodadas 1 a 3 | Pesquisa, com plano e emendas registrados | [RELATORIO_HI_LARGE](../../pesquisa/hi_large/RELATORIO_HI_LARGE.md) |
| 09/11/2026 | HI-Small, 09 e 10/09/2022 | Modelos da pesquisa S+L | Descrever | [RELATORIO_HI_LARGE](../../pesquisa/hi_large/RELATORIO_HI_LARGE.md), seções 5.4 e 6.4 |
| 15/11/2026 | LI-Small, inteiro | Modelo distribuído, no painel | Descrever | [Sprint 3](../academico/linguagens_formais_e_automatos/Grupo1_Sprint3.md) |
| 08/12/2026 | HI-Small, 07 e 08/09/2022 (validação) | M0: 5 sementes e o modelo distribuído | Medir a referência e a variação | [M0_RELATORIO](../../pesquisa/trilha_modelo/M0_RELATORIO.md) |
| 08/12/2026 | Gerador 0.1.0, mundo 42 | Modelo distribuído, no painel | Descrever | [gerador](../../pesquisa/gerador_brasil/README.md) |
| 09/12/2026 | HI-Small, 07 e 08/09/2022 (validação) | Estudo dos dois cenários: 4 modelos com 5 sementes | Pesquisa, com registro antes | [DOIS_CENARIOS_REGISTRO](../../pesquisa/trilha_modelo/DOIS_CENARIOS_REGISTRO.md) |
| 09/12/2026 | LI-Small, 07 e 08/09/2022 | Estudo dos dois cenários | Pesquisa, com registro antes | [DOIS_CENARIOS_REGISTRO](../../pesquisa/trilha_modelo/DOIS_CENARIOS_REGISTRO.md) |
| 09/12/2026 | Gerador 0.1.0, mundos 101 e 102 (56 dias, 80 tentativas) | Estudo dos dois cenários | Pesquisa, com registro antes | [DOIS_CENARIOS_REGISTRO](../../pesquisa/trilha_modelo/DOIS_CENARIOS_REGISTRO.md) |
| 09/12/2026 | Gerador 0.2.0, mundo 42 (padrão; e com 56 dias e 80 tentativas) | Nenhum modelo: contagens, duração das tentativas e continuação com divisão no dia 35 | Conferir a versão 0.2.0 | [gerador](../../pesquisa/gerador_brasil/README.md) |
| 09/12/2026 | Gerador 0.2.0, mundos 201 e 202 (56 dias, 80 tentativas) | BR0: BR-G2 e IBM-G2, 5 sementes | Referência do cenário brasileiro, com registro antes | [BR0_REGISTRO](../../pesquisa/trilha_modelo/BR0_REGISTRO.md) |
| 09/12/2026 | Gerador 0.3.0, mundos 301 e 302 (56 dias, 80 tentativas) | BR0, segunda rodada: BR-G2 e IBM-G2, 5 sementes | Referência do cenário brasileiro, com registro antes | [BR0_03_REGISTRO](../../pesquisa/trilha_modelo/BR0_03_REGISTRO.md) |
| 09/12/2026 | Gerador 0.3.0, mundos 301 e 302, dias 36 a 56 (os mundos 303 e 304 só no treino) | BR1: referência refeita e 4 candidatos, 5 sementes | Escolher o candidato brasileiro, com registro antes | [BR1_REGISTRO](../../pesquisa/trilha_modelo/BR1_REGISTRO.md) |
| 09/12/2026 | Gerador 0.3.0, mundos 901 a 905, dias 36 a 56 | Confirmação única: C1 congelado e modelo do IBM distribuído; para descrever, C1 e R com 5 sementes | Decidir a distribuição do modelo brasileiro (etapa 3 da decisão 0004), com registro antes | [CONFIRMACAO_BR_REGISTRO](../../pesquisa/trilha_modelo/CONFIRMACAO_BR_REGISTRO.md) |

## 4. Etapas

Cada etapa compara contra a referência M0 (T8) e termina com o resultado registrado, seja ele bom ou ruim.

| etapa | o que entrega | classe | itens do ROADMAP | depende de |
|---|---|---|---|---|
| M0 | Referência honesta no HI-Small | B | R34 | nada |
| M1 | Protocolo de treino e avaliação registrado como decisão | C | R35 | M0 |
| M2 | Mesmo regime de histórico no treino e no painel | B (medição) e C (R15) | R15 | M1 |
| M3 | Visão de uma instituição | B (pesquisa) e C (no modelo) | R36 | M1 |
| M4 | Mais anomalias, conta a conta | B (pesquisa) e C (no modelo) | R37, R38, R19, R20, R21 | M1 |
| M5 | Limiar por capacidade e score calibrado | C | R17, R18, R22 | M2 |
| M6 | Confirmação única e troca do modelo | C | R16 | M1 a M5 |
| M7 | Preparação para dados reais | B (gerador) e C (dados reais) | R25, R38 | nada para começar; M6 para avaliar |

### M0. Referência honesta no HI-Small (R34)

- **Objetivo:** saber quanto o modelo atual vale e quanto varia, sem gastar nenhum conjunto novo.
- **O que fazer:**
  1. Escrever o registro (T1) numa pasta nova dentro de [`pesquisa/`](../../pesquisa/README.md).
  2. Retreinar a mesma configuração com o código atual, que já calcula o lote corrigido (P1).
  3. Aplicar a separação por tentativa na validação (T3). A opção entra em `src/treino/`, desligada por padrão, para
     o modelo atual continuar reproduzível.
  4. Treinar com 5 sementes (T4).
  5. Medir **só na validação** (07 e 08/09/2022), com as métricas de T6.
  6. Medir também o modelo distribuído na mesma validação, com as mesmas métricas.
- **Pronto quando:** a média, o mínimo e o máximo de cada métrica nas 5 sementes estiverem registrados, junto com a
  diferença para o modelo distribuído e a explicação dela.
- **Não faz:** não consulta nenhum período de teste e não troca o modelo distribuído.

### M1. Protocolo registrado (R35)

- **Objetivo:** transformar os princípios da seção 2 em regra do projeto.
- **O que fazer:** uma decisão em `docs/decisoes/` que atualize a RN-M08 (separação por tentativa, sementes,
  registro de uso dos conjuntos) e a RN-M09 (métricas de T6), com os números da M0 como justificativa.
- **Pronto quando:** a decisão estiver registrada, as regras estiverem atualizadas na seção 9 do
  [documento principal](../DOCUMENTO_PRINCIPAL.md) e o treino tiver teste automatizado para a separação por
  tentativa.

### M2. Mesmo regime de histórico (R15)

- **Objetivo:** fechar a diferença entre como o modelo é medido e como o painel pontua (P6).
- **O que fazer:**
  1. Medir primeiro, sem mudar regra: avaliar a validação começando com o estado das contas vazio, como o painel faz,
     e comparar com a avaliação com histórico.
  2. Com essa medida, decidir entre duas saídas: o painel passa a receber histórico anterior ao arquivo (R15, muda a
     RN-M05), ou o modelo é treinado também com janelas que começam vazias.
- **Pronto quando:** as duas medidas estiverem registradas e a saída escolhida estiver numa decisão.

### M3. Visão de uma instituição (R36)

- **Objetivo:** medir quanto o modelo depende de ver as transações de todos os bancos (P7), e aproximar o treino do
  que um banco real vê.
- **O que fazer:**
  1. Escolher pelo menos 3 bancos do HI-Small com volume suficiente (colunas `From Bank` e `To Bank`).
  2. Para cada banco, refazer os atributos só com as transações em que ele é origem ou destino. Uma conta de outro
     banco aparece só com o que esse banco vê dela.
  3. Treinar e validar nesse regime, com 5 sementes, e comparar com a M0.
  4. Avaliar o arquivo de contas do IBM: ele liga cada conta a uma entidade e permite extrair o tipo da entidade
     (`tipo_entidade`, em `src/ml/ingestao.py`). Hoje esse dado só é usado na auditoria. É o mais perto de um
     cadastro de cliente que o IBM oferece.
- **Pronto quando:** a AP e o recall na visão de uma instituição estiverem registrados para cada banco escolhido,
  junto com a lista dos atributos que perdem sentido nessa visão.
- **Classe:** a medição é pesquisa (B). Mudar atributos do modelo é C (RN-M03, RN-M04 e RN-M11-v2).

### M4. Mais anomalias, conta a conta (R37 e R38)

- **Objetivo:** cobrir a lavagem fora das 8 tipologias (P9) e o modo como a pessoa analista trabalha: olhar a conta
  e o par conta→conta, mais do que a rede inteira.
- **Frentes**, cada uma medida separadamente (T8):
  1. **A conta contra ela mesma:** desvio do próprio histórico em valor e em frequência, contrapartes novas, conta
     parada que volta a movimentar, entrada seguida de saída rápida, valores redondos, várias transações logo abaixo
     de um mesmo valor. Horário e calendário continuam fora dos atributos (RN-M03).
  2. **O par conta→conta:** valor típico e frequência do par, mudança no par. A primeira transação do par já é
     atributo (`par_novo`).
  3. **Detector sem rótulo** (por exemplo, Isolation Forest) para transações e contas que fogem do próprio perfil,
     medido nos positivos sem padrão (recall atual 0,019).
  4. **Cenários de referência do Banco Central como motivos verificáveis,** quando o dado existe no arquivo. A
     [Carta Circular BCB nº 4.001/2020](https://normativos.bcb.gov.br/Lists/Normativos/Attachments/50911/C_Circ_4001_v4_P.pdf)
     lista operações e situações que podem indicar lavagem, como muitas transferências de várias origens em pouco
     tempo seguidas de saque, e valores arredondados. Motivo novo muda a RN-S05 e segue o item R19.
  5. **Segundo simulador (R38):** treinar num gerador e testar no outro. Se o desempenho cair muito, o modelo
     aprendeu o gerador, e não a lavagem. Candidatos:
     - [SAML-D](https://eprints.bournemouth.ac.uk/40982/) (Oztas et al., 2023): 28 tipologias, 11 normais e 17
       suspeitas, cerca de 9,5 milhões de transações;
     - [AMLGentex](https://arxiv.org/abs/2506.13989): gera dados em que cada banco vê só a sua parte, com rótulos
       incompletos. Serve também para a M3;
     - [IBM AMLSim](https://github.com/IBM/AMLSim): simulador de código aberto em que se escolhem as tipologias.
- **Pronto quando:** cada sinal novo tiver ganho medido na validação maior que a variação entre sementes, ou tiver
  registro de que não ajudou.
- **Classe:** a pesquisa é B. Atributo novo no modelo é C (RN-M03, RN-M04, RN-M11-v2); motivo novo é C (RN-S05).

### M5. Limiar por capacidade e score calibrado (R17, R18, R22)

- **Objetivo:** que o número de alertas por dia seja uma escolha, e não um efeito do F1 (P8).
- **O que fazer:**
  1. Escolher o limiar pela capacidade de investigação (alertas por dia que uma equipe consegue ver) ou pelo custo de
     erro. Os valores vêm de alguém da área e ficam na decisão.
  2. Calibrar o valor bruto na validação (isotônica ou Platt), mantendo o alerta em 701 (RN-S01, RN-S02).
  3. Definir como comparar scores entre versões do modelo (R22).
- **Pronto quando:** a decisão estiver registrada com a capacidade usada, e a precisão e o recall no limiar novo
  estiverem medidos na validação.

### M6. Confirmação única e troca do modelo (R16)

- **Objetivo:** ter, pela primeira vez, um número de desempenho medido num conjunto nunca consultado, e trocar o
  modelo só se houver ganho.
- **O que fazer:**
  1. Congelar pela validação um candidato: o melhor das etapas M0 a M5, ou o modelo atual, se nada vencer.
  2. Registrar o critério de troca antes da consulta (T1).
  3. Consultar o HI-Medium e o LI-Medium uma vez cada, com o candidato e o modelo atual na mesma consulta.
  4. Se o candidato vencer pelo critério, trocar o modelo distribuído (RN-M11-v2). A troca de modelo é classe C e abre
     uma versão MAIOR do sistema no [CHANGELOG](../../CHANGELOG.md).
- **Pronto quando:** a decisão estiver registrada com o resultado, ganhe ou perca o candidato, e o registro de uso
  (seção 3.2) estiver atualizado. Os números do modelo que ficar passam a ser os números públicos no README.

### M7. Preparação para dados reais (R25 e R38)

- **Objetivo:** saber o que precisa existir para, havendo parceria com um banco, avaliar o modelo nos dados dele.
- **O que fazer:**
  1. **Contrato de dados:** colunas mínimas, tipos, fuso horário, moeda, identificação de conta pseudonimizada e
     data em que cada rótulo ficou conhecido. O formato em português que o painel já aceita é o ponto de partida.
  2. **Gerador com contexto brasileiro,** em `pesquisa/`: PIX, TED, boleto, espécie e cartão, com valores em real.
     Serve para testar o caminho inteiro (formato, volume, interface). **Não serve** para afirmar desempenho em dados
     reais (RN-C01).
  3. **Rótulos reais:** num banco, o rótulo é "comunicado ao COAF" ou "confirmado pela investigação", e fica
     conhecido semanas ou meses depois da transação. Treino e avaliação respeitam a data em que o rótulo ficou
     conhecido.
  4. **Proteção dos dados:** a LGPD (Lei nº 13.709/2018) e o sigilo bancário (Lei Complementar nº 105/2001) se
     aplicam. Os dados não saem do banco: o NodeWatch vai até os dados, o que combina com ele rodar só na máquina
     local (RN-P04). Nenhum dado real entra no repositório (RN-D11).
  5. **Revalidar no banco:** um modelo treinado só com dados gerados não é usado em dados reais sem nova validação
     nos dados do banco, e provavelmente sem novo treino.
- **Pronto quando, antes da parceria:** o contrato de dados estiver escrito, o gerador brasileiro passar pelo painel
  de ponta a ponta e a lista de exigências legais tiver sido revisada por alguém da área.

## 5. Ordem e dependências

```mermaid
flowchart LR
    M0["M0 · referência<br/>no HI-Small"] --> M1["M1 · protocolo<br/>registrado"]
    M1 --> M2["M2 · mesmo regime<br/>de histórico"]
    M1 --> M3["M3 · visão de uma<br/>instituição"]
    M1 --> M4["M4 · mais anomalias,<br/>conta a conta"]
    M2 --> M5["M5 · limiar por<br/>capacidade"]
    M3 --> M6["M6 · confirmação única<br/>HI-Medium e LI-Medium"]
    M4 --> M6
    M5 --> M6
    M6 -.->|"avaliar nos dados<br/>de um banco"| M7["M7 · preparação para<br/>dados reais"]
```

**Sugestão de horizonte**, que a equipe confirma ao escolher o trabalho do semestre:
- **Próximo semestre:** M0, M1 e M2. Só elas já resolvem P1, P2, P3, P5 e P6.
- **TCC:** M3, M4 e M5, e a M6 no fim, como resultado principal.
- **Com parceria:** M7. O contrato de dados e o gerador brasileiro podem começar antes.

## 6. O que não fazer

- Consultar o HI-Medium, o LI-Medium, o HI-Large de 24/08/2022 em diante ou o LI-Large antes da M6, nem "só para
  ver".
- Escolher limiar, atributo ou hiperparâmetro olhando um período de teste.
- Trocar o modelo distribuído por um ganho menor que a variação entre sementes.
- Usar o rótulo ou o arquivo de padrões como atributo (RN-M02), ou horário, calendário e identificadores (RN-M03).
- Afirmar que o modelo funciona em dados reais com base em dados gerados, incluindo os do gerador brasileiro
  (RN-C01).
- Trazer dados reais para o repositório ou para uma máquina fora do banco (RN-D11).
- Pular a M0: sem a variação entre sementes, nenhuma comparação das etapas seguintes tem como ser lida.
