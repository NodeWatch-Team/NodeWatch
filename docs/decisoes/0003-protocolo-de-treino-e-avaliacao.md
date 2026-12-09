# 0003 · Protocolo de treino e avaliação do modelo

**Nota de 09/12/2026, depois da decisão:**
- O item "Atributos que não dependem do nome do formato e da moeda", em "O que fica para depois", diz que a mudança
  altera a RN-M03. As regras certas são a RN-M04 (as duas implementações dos atributos mudam juntas) e a RN-M11
  (troca do modelo distribuído). A medição desse item já foi feita no
  [estudo dos dois cenários](../../pesquisa/trilha_modelo/DOIS_CENARIOS_RELATORIO.md).
- O gerador brasileiro passou para a versão 0.2.0. O mundo 42 da 0.1.0, citado no item 5 dos papéis, continua
  consultado; os mundos da 0.2.0 são conjuntos novos.

Data: 09/12/2026. Status: aceita. Aprovada por: Guilherme Lombardi, em 09/12/2026, ao pedir o início da etapa M1
depois de ver os resultados da M0. O protocolo vale para os dois cenários em que o NodeWatch pode ser usado: o
estrangeiro (IBM AML) e o brasileiro (gerador próprio e, um dia, dados de um banco). Branch: `Modelagem-RN`. Item
R35 do [ROADMAP](../projeto/ROADMAP.md); etapa M1 da [trilha de melhoria do modelo](../projeto/TRILHA_DO_MODELO.md).

## Contexto

Os números do modelo distribuído (`lavagem-20261102T083253Z`) foram medidos com um protocolo que tinha três falhas
(problemas P2, P3 e P5 da trilha):
- o período de teste do HI-Small foi consultado três vezes;
- a validação e o teste não excluem a continuação de tentativas de lavagem iniciadas em período anterior;
- o treino usou uma semente só.

A etapa M0 ([relatório](../../pesquisa/trilha_modelo/M0_RELATORIO.md), 08/12/2026) mediu o tamanho dessas falhas,
só na validação do HI-Small:
- **Sementes.** A mesma configuração, treinada com 5 sementes, dá AP de validação de 0,472 a 0,498. A precisão no
  limiar vai de 0,567 a 0,649, e os alertas, de 646 a 833 em 2 dias. O modelo distribuído (0,499) é o topo da faixa:
  ele usou a semente 42, que saiu a melhor das cinco.
- **Continuação.** 420 dos 1.036 positivos da validação (41%) são continuação de tentativas iniciadas no treino. Sem
  eles, a AP cai para 0,212 a 0,228, menos da metade.
- **Diferenças já lidas como resultado eram menores que a variação.** Na [decisão 0001](0001-grafos-e-ml.md), a
  diferença de AP entre os modelos com e sem atributos de grafo foi de +0,003. A M0 mostra que só a semente muda a
  AP em até 0,026.

As regras atuais não tratam disso. A RN-M08 diz como dividir, amostrar e escolher, mas não fala de tentativas, de
sementes, de quando uma diferença é ganho, nem de como registrar o uso de cada conjunto. A RN-M09 lista as métricas,
mas não as que a pessoa analista sente: as primeiras do dia, o recall por formato, os positivos sem tipologia.

O NodeWatch pode ser usado no cenário estrangeiro e no brasileiro. O gerador brasileiro (versão 0.1.0) já mostrou
que o modelo treinado no IBM não se transfere: com PIX, TED, boleto, cartão e espécie, ele não deu nenhum alerta.
Por isso o protocolo não pode depender de um conjunto específico.

## Opções

| opção | o que muda | esforço | risco | evidência |
|---|---|---|---|---|
| 1. Manter a RN-M08 e a RN-M09 | Nada | Nenhum | Diferenças do tamanho do acaso continuam sendo lidas como melhoria, e os números públicos continuam otimistas | M0: amplitude de 0,026 entre sementes |
| 2. Só acrescentar as 5 sementes | Variação medida; o resto fica igual | Pequeno | A continuação segue dobrando a AP, e nada impede consultar o mesmo período várias vezes | M0, seção 4 |
| **3. Protocolo completo, para qualquer conjunto** | RN-M08-v2, RN-M09-v2 e a regra nova RN-M12; opção `separar_por_tentativa` no treino | Médio | Cada comparação custa 5 treinos, e cada estudo precisa de registro | M0 inteira |
| 4. Opção 3 mais o mesmo regime de histórico (T5) | Também muda como o treino trata o passado das contas | Alto | Duas mudanças juntas, contra o princípio T8. O T5 é a etapa M2, com medição própria | Problema P6 |

## Evidência

- **Medido:** variação entre 5 sementes, efeito da continuação, efeito do lote corrigido (menos de 0,001 de AP com
  a mesma semente), recall por formato, por tipologia e nos positivos sem tipologia. Tudo na validação do HI-Small.
  Detalhes no [relatório da M0](../../pesquisa/trilha_modelo/M0_RELATORIO.md).
- **Não medido:**
  - se 5 sementes bastam (a amplitude de 5 subestima a de muitas);
  - a variação que viria de escolher a configuração de novo;
  - a variação entre sementes no cenário brasileiro;
  - o efeito da separação por tentativa num período de teste (só a validação foi usada).

## Decisão

Opção 3. O protocolo abaixo vale para todo treino e toda avaliação do modelo a partir de 09/12/2026, em qualquer
conjunto: IBM AML, gerador brasileiro ou dados de um banco.

### Treino e escolha (RN-M08-v2)

1. **Divisão temporal**, como antes: treino antes da validação, e validação antes do teste ou da confirmação.
   Os negativos do treino são subamostrados com peso; a validação e o teste ficam com a distribuição original.
2. **Separação por tentativa.** A validação e o teste excluem da métrica principal as transações de tentativas de
   lavagem iniciadas em período anterior. Essas transações são reportadas à parte. Uma transação que não está no
   arquivo de tentativas, inclusive um positivo sem tipologia, nunca é excluída. Num conjunto sem arquivo de
   tentativas, o relatório diz "sem separação por tentativa", e a comparação vale só dentro daquele conjunto.
3. **Cinco sementes fixas: 42, 7, 1234, 2026 e 31415.** Cada semente controla a amostra de negativos e o modelo.
   Toda comparação entre configurações usa as cinco e reporta média, mínimo e máximo.
4. **Escolha da configuração:** maior média, nas 5 sementes, da AP de validação sem continuação.
5. **Escolha da semente do modelo a distribuir:** fica no registro, antes do treino (a 42, se o registro não disser
   outra). Nunca se escolhe a melhor semente depois de ver o resultado.
6. **Limiar:** máximo F1 na validação inteira, como antes, até a etapa M5 escolher o limiar pela capacidade de
   investigação (R17 e R18).
7. **Critério de ganho.** Um candidato só é melhor que a referência se as duas condições valerem na métrica
   principal:
   - a diferença das médias (candidato menos referência) é maior que a amplitude da referência entre as sementes;
   - o intervalo de 95% da diferença, por bootstrap pareado, fica inteiro acima de zero.

   A referência atual é a da M0: amplitude de 0,016 na AP sem continuação (e de 0,026 na AP de validação
   inteira). Cada conjunto ou cenário novo mede a própria referência, com as 5 sementes, antes de comparar
   candidatos nele.
8. **Uma mudança por vez** (T8). Cada candidato muda uma coisa em relação à referência.
9. **Intervalos:** bootstrap pareado em blocos de tempo, com as mesmas reamostras para todos os modelos. São 200
   reamostras, com semente 2026. Os blocos são de 1 dia quando o período tem transações em pelo menos 7 dias, e de
   1 hora quando tem menos; nesse caso, o relatório diz que o intervalo pode estar estreito demais.
10. **Baselines,** como antes: prevalência e taxa por formato.
11. **Fora do mundo de treino** (T7). Todo candidato a modelo distribuído também é medido em pelo menos um conjunto
    de outro mundo, ainda não consultado. Se o candidato não reconhece o vocabulário do outro cenário (formatos,
    moedas), isso é reportado como resultado, com o motivo, e não omitido.
12. **Teste e confirmação** são medidos uma vez, com o artefato congelado, como antes (ver RN-M12).

### Métricas (RN-M09-v2)

- **Principal:** AP sem continuação.
- **Sempre reportadas também:**
  - AP da validação ou do teste inteiros;
  - no limiar: precisão, recall, F1, alertas e falsos alertas por 10 mil transações;
  - precisão e recall nas k primeiras transações do dia, por score. Até a M5 fixar a capacidade, k é 50, 100, 500
    e 1.000;
  - recall por formato de pagamento, por tipologia, nos positivos sem tipologia e por início da tentativa.
- **Como reportar:** cada métrica com média, mínimo e máximo nas 5 sementes. A AP também vem com o intervalo de
  95%.
- **Acurácia não é usada,** como antes.
- **Número publicado** (README, site, apresentação, documentos) diz o conjunto, o período, se é validação ou
  confirmação, quantas vezes aquele período já foi consultado e a faixa entre sementes. Os números publicados antes
  desta decisão mantêm a ressalva "Como ler estes números" do README até a confirmação da M6.

### Registro e uso dos conjuntos (RN-M12, nova)

1. **Registro antes.** Antes de treinar ou de consultar um período com rótulo, commita-se um registro com:
   - dados e SHA-256;
   - períodos;
   - candidatos e sementes;
   - métricas;
   - critério de decisão;
   - critério de parada.

   Mudança depois do commit é emenda datada no próprio registro, feita antes de rodar o que ela muda. O modelo é o
   [registro da M0](../../pesquisa/trilha_modelo/M0_REGISTRO.md).
2. **Registro de uso.** Cada consulta com rótulo entra na tabela de uso da trilha (seção 3.2) antes de o resultado
   ser lido.
3. **Confirmação única.** Um período de confirmação é medido uma vez para decidir. Depois disso, ele só serve para
   descrever.
4. **Papel de cada conjunto:**

   | cenário | desenvolvimento (treino e validação) | confirmação única | reserva |
   |---|---|---|---|
   | Estrangeiro (IBM AML) | HI-Small e LI-Small | HI-Medium e LI-Medium (etapa M6) | HI-Large de 24/08/2022 em diante e LI-Large |
   | Brasileiro (gerador) | Mundos de desenvolvimento, listados no registro | Mundos de confirmação, listados no registro e não gerados antes da consulta | Outros mundos |
   | Dados de um banco | A definir na parceria (M7) | A definir na parceria | A definir na parceria |

5. **Mundos do gerador.** No gerador brasileiro, cada par (versão do gerador, semente do mundo) é um conjunto. Uma
   versão nova do gerador cria mundos novos. O mundo 42 da versão 0.1.0 já foi consultado com rótulo em 08/12/2026,
   no painel.

### O que fica para depois

- **Mesmo regime de histórico** (T5): é a etapa M2 (R15), com medição antes da regra.
- **Limiar por capacidade e score calibrado:** é a etapa M5.
- **Rótulo com data:** quando um conjunto diz em que data cada rótulo ficou conhecido (como o `padroes.csv` do
  gerador), o treino deveria usar só os rótulos conhecidos até o fim do treino. Isso entra com a preparação para
  dados reais (M7, item 3).
- **Atributos que não dependem do nome do formato e da moeda,** para um mesmo modelo servir aos dois cenários. Isso
  muda a RN-M03 e precisa de decisão própria, depois de medida.

## Regras afetadas

- **RN-M08 → RN-M08-v2:** treino e escolha, como na seção "Treino e escolha" acima.
- **RN-M09 → RN-M09-v2:** métricas, como na seção "Métricas" acima.
- **RN-M12 (nova):** registro e uso dos conjuntos, como na seção "Registro e uso dos conjuntos" acima.
- **RN-M11 não muda.** Ela já exige candidato congelado, medição numa base ainda não consultada e decisão
  registrada. A RN-M12 diz como registrar essa medição.

## Impacto

- **Código:**
  - `src/treino/protocolo.py` (novo): continuação de tentativa, blocos de tempo, bootstrap pareado, resumo entre
    sementes e critério de ganho;
  - `src/treino/experimentos.py`: opção `separar_por_tentativa`. Ligada, ela escolhe a configuração pela AP sem
    continuação e mede o teste também sem continuação;
  - `src/ml/config.py` e `ml_config.exemplo.toml`: a opção, desligada por padrão.
- **Testes:**
  - `testes/ml/test_protocolo.py` (novo);
  - `testes/ml/test_treino_cli.py` confere que, com a opção desligada, o treino continua igual ao do modelo
    distribuído.
- **Documentos:**
  - seção 9 do [documento principal](../DOCUMENTO_PRINCIPAL.md#9-regras-de-negócio);
  - [README de ML](../ml/README.md);
  - [trilha](../projeto/TRILHA_DO_MODELO.md);
  - ROADMAP (R35);
  - estado de funcionamento;
  - README de `src/` e de `testes/`;
  - CHANGELOG.
- **O que não muda:**
  - o modelo distribuído, o limiar, o painel e o que sai da máquina;
  - com `separar_por_tentativa = false`, o treino produz os mesmos metadados de antes.
- **Versão:** é uma mudança de classe C. Quando a versão for fechada, sobe o número MAIOR (seção "Como ler" do
  [CHANGELOG](../../CHANGELOG.md)).

## Reversão

Uma nova decisão volta à RN-M08 e à RN-M09 originais e revoga a RN-M12. No código não há o que desfazer: com
`separar_por_tentativa = false`, o treino é o de antes. `protocolo.py` pode ficar como biblioteca dos estudos de
`pesquisa/`.
