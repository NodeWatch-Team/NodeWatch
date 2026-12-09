# Estudo dos dois cenários: registro

Registro do estudo que pergunta se **um mesmo modelo pode servir ao cenário estrangeiro (IBM AML) e ao brasileiro**
(gerador próprio). Foi escrito e commitado **antes** de qualquer treino deste estudo, como pede a RN-M12
([decisão 0003](../../docs/decisoes/0003-protocolo-de-treino-e-avaliacao.md)). Mudança depois do commit entra como
emenda datada na seção 9, antes de rodar o que ela muda.

**Registrado em 09/12/2026.** É pesquisa de classe B: não muda regra, atributo nem o modelo distribuído. Faz parte das
etapas M4 (frente 5, segundo simulador) e M7 da [trilha](../../docs/projeto/TRILHA_DO_MODELO.md), item R38 do
[ROADMAP](../../docs/projeto/ROADMAP.md).

## 1. Perguntas

1. **Custo da moeda.** No IBM, quanto se perde ao tirar a identidade da moeda dos atributos? Sem isso, o modelo fica
   com atributos que existem nos dois cenários.
2. **Transferência.** Um modelo treinado num cenário serve ao outro? Primeiro do IBM para o Brasil, depois do Brasil
   para o IBM.
3. **Modelo único.** Um modelo treinado com os dois cenários juntos fica tão bom quanto o modelo próprio de cada
   cenário, cada um no seu?
4. **Outro mundo do mesmo cenário.** Quanto cada modelo cai num mundo diferente do de treino, dentro do mesmo cenário
   (LI-Small para o IBM, outro mundo gerado para o Brasil)? Essa medida serve para comparar com a queda entre
   cenários.

## 2. Dados

Os papéis seguem a RN-M12. Todos os conjuntos usados aqui são de desenvolvimento.

| conjunto | papel neste estudo | treino | avaliação |
|---|---|---|---|
| HI-Small (IBM) | Treino e avaliação | 01 a 06/09/2022 | 07 e 08/09/2022 (validação) |
| LI-Small (IBM, outro mundo) | Só avaliação | — | 07 e 08/09/2022, com o histórico desde 01/09 |
| Gerador 0.1.0, mundo 101 (Brasil) | Treino e avaliação | Dias 1 a 35 (02/06 a 06/07/2025) | Dias 36 a 56 (07 a 27/07/2025) |
| Gerador 0.1.0, mundo 102 (Brasil, outro mundo) | Só avaliação | — | Dias 36 a 56, com o histórico desde o dia 1 |

**IBM.** Os arquivos ficam em `D:\RepositorioND\Datasets\`, fora do repositório. O script confere o SHA-256 antes de
ler e para se algum não bater:

| arquivo | SHA-256 |
|---|---|
| `HI-Small/Dataset/HI-Small_Trans.csv` | `b19d39f515523373f991b689c07e11e7b0b95c17a2c27a87d91584ae16c5b040` |
| `HI-Small/Rotulos/HI-Small_Patterns.txt` | `2c546b5ce6009e73851f0139af053cf845f08bf92f3bc82fe1eb937dec2ef39b` |
| `LI-Small/Dataset/LI-Small_Trans.csv` | `f7a9940339c78b5d1476071505b5867c0f5319640b9c4279d13f531bf965319d` |
| `LI-Small/Rotulos/LI-Small_Patterns.txt` | `734c15b7ff4be1a04a3529bd1524b92c1e8b62289d3ce4881423596ee47a208f` |

- **HI-Small:** o script confere as mesmas contagens da M0 (5.078.345 linhas; treino com 3.248.921 transações e 2.530
  positivos; validação com 965.524 e 1.036).
- **LI-Small:** nunca foi lido por período, e por isso não há contagem esperada. O script grava as contagens.
- **Teste e cauda não entram.** Nos dois arquivos, logo depois da leitura, o script descarta toda transação a partir
  de 09/09/2022. Também descarta as linhas de padrão desse período.

**Brasil.** Os mundos 101 e 102 são gerados pelo script com a versão 0.1.0 do
[gerador](../gerador_brasil/README.md). Os parâmetros são os padrões, menos dois: `dias = 56` e `tentativas = 80`.
Isso dá cerca de 256 mil transações e 2.200 de lavagem por mundo, com 21 dias de avaliação. A mesma semente gera os
mesmos dados; o script grava as contagens e o SHA-256 de cada mundo. O rótulo é a verdade do gerador, inclusive nas
tentativas que o banco não descobriria. Treinar só com o que seria conhecido fica para a M7.

**Mundos reservados para confirmação (RN-M12):** 901 a 905 da versão 0.1.0, com os mesmos parâmetros. Eles não são
gerados antes da consulta de confirmação. O mundo 42 já foi consultado em 08/12/2026, no painel, e não é usado aqui.

## 3. Representação dos atributos

Os 27 atributos numéricos atuais (contagens, somas, razões, tempos e pares) continuam iguais. Mudam só duas coisas,
em passos separados.

**Formato vira categoria.** O formato de pagamento passa a ser uma de 7 categorias, com a correspondência abaixo,
fixada antes do treino. É a mesma correspondência que o gerador já usa na opção `--formatos-ibm`.

| categoria | IBM | Brasil |
|---|---|---|
| `transferencia_varejo` | ACH | PIX |
| `transferencia_alto_valor` | Wire | TED |
| `documento_de_pagamento` | Cheque | Boleto |
| `cartao` | Credit Card | Cartão |
| `especie` | Cash | Espécie |
| `cripto` | Bitcoin | (não há) |
| `reinvestimento` | Reinvestment | (não há) |

No IBM, cada formato tem a própria categoria. Por isso a troca só muda o nome das colunas, e não a informação.

**Câmbio informado.** O câmbio é o estimado no treino do HI-Small, como no modelo distribuído, e vale para todos os
conjuntos. Ele inclui o real (`Brazil Real` é uma das 15 moedas do HI-Small). Os valores do mundo brasileiro são
convertidos para dólar com essa taxa. Se o câmbio do HI-Small não tiver taxa para o real, o script para.

| representação | colunas |
|---|---|
| **G1** | 27 numéricos + 7 categorias + 15 moedas (as do treino do HI-Small): 49 colunas. É o modelo atual com o formato renomeado |
| **G2** | G1 sem as 15 colunas de moeda: 34 colunas. Fica só com o que existe nos dois cenários |

## 4. Modelos

Todos usam a configuração do modelo distribuído:
- Random Forest com `n_estimators=100`, `min_samples_leaf=50`, `max_samples=0.5` e `max_features="sqrt"`;
- todos os positivos do treino e 20% dos negativos, com peso 5;
- as 5 sementes do protocolo: 42, 7, 1234, 2026 e 31415.

| modelo | treino | representação | o que compara |
|---|---|---|---|
| **IBM-G1** | HI-Small | G1 | Referência do cenário estrangeiro (equivale ao modelo atual) |
| **IBM-G2** | HI-Small | G2 | Contra o IBM-G1: só tira a moeda |
| **BR-G2** | Mundo 101 | G2 | Referência do cenário brasileiro |
| **JUNTOS-G2** | HI-Small e mundo 101 | G2 | Contra o IBM-G2 e o BR-G2: só junta os dados |

No JUNTOS-G2, cada cenário é amostrado como acima. Depois, os pesos do mundo 101 são multiplicados para que os dois
cenários tenham o mesmo peso total no treino. No mundo brasileiro, G1 e G2 dão o mesmo modelo, porque ele só tem uma
moeda; por isso não há BR-G1.

**Limiar de cada modelo:** o de máximo F1 na validação do próprio treino:
- IBM-G1 e IBM-G2: validação do HI-Small;
- BR-G2: validação do mundo 101;
- JUNTOS-G2: as duas validações juntas.

Num conjunto de outro cenário ou de outro mundo, o modelo leva o limiar dele, como aconteceria no uso real.

## 5. Métricas

Valem para cada modelo, semente e conjunto de avaliação, como manda a RN-M09-v2:
- **Principal:** AP sem a continuação de tentativas iniciadas no período de treino (HI-Small e LI-Small: antes de
  07/09/2022; mundos brasileiros: antes do dia 36).
- AP inteira.
- No limiar do modelo: precisão, recall, F1, alertas e falsos alertas por 10 mil, com e sem a continuação.
- Primeiras 50, 100, 500 e 1.000 transações do dia: precisão e recall, na média dos dias.
- Recall no limiar por formato, por tipologia, nos positivos sem tipologia e por início da tentativa.
- **Baselines:** prevalência e taxa da categoria aprendida no treino de cada cenário (HI-Small e mundo 101).
- **Variação:** média, mínimo, máximo e amplitude nas 5 sementes.
- **Intervalos:** bootstrap pareado da AP sem continuação, com 200 reamostras e semente 2026. Os blocos são de 1 hora
  no HI-Small e no LI-Small (2 dias) e de 1 dia nos mundos brasileiros (21 dias).

## 6. Como ler o resultado (definido antes)

Em todas as comparações, "A ganha de B" é o critério de ganho da RN-M08-v2 aplicado à AP sem continuação, no mesmo
conjunto de avaliação. As duas condições precisam valer:
- a média de A menos a média de B é maior que a amplitude de B entre sementes;
- o intervalo de 95% do bootstrap pareado da diferença fica acima de zero.

0. **Conferência.** A média da AP de validação inteira do IBM-G1 no HI-Small deve ficar dentro da faixa da M0
   (0,4719 a 0,4983). Se não ficar, a diferença é registrada, e o resto é lido com essa ressalva.
1. **Custo da moeda**, na validação do HI-Small:
   - se o IBM-G1 ganha do IBM-G2, tirar a moeda custa no IBM;
   - se não ganha, não há perda comprovada.
2. **Transferência:**
   - **IBM para Brasil:** na validação do mundo 101, se o BR-G2 ganha do IBM-G2, o modelo treinado no IBM não serve
     ao cenário brasileiro;
   - **Brasil para IBM:** na validação do HI-Small, se o IBM-G2 ganha do BR-G2, o modelo treinado no Brasil não serve
     ao cenário estrangeiro.
3. **Modelo único.** O JUNTOS-G2 serve aos dois cenários se as duas condições valerem:
   - o IBM-G2 não ganha dele na validação do HI-Small;
   - o BR-G2 não ganha dele na validação do mundo 101.
4. **Outro mundo**, só descritivo. Para cada modelo, compara-se a AP sem continuação no LI-Small e no mundo 102 com a
   do mundo de treino.
5. **Consequência.**
   - Se o item 3 der positivo, abre-se uma decisão sobre usar a representação por categoria no modelo distribuído,
     o que muda a RN-M03.
   - Se der negativo, o caminho registrado passa a ser um modelo por cenário.
   - Nos dois casos, nenhum resultado deste estudo troca o modelo distribuído (RN-M11).

## 7. O que este estudo não faz

- Não lê o teste (09 e 10/09/2022) nem a cauda do HI-Small e do LI-Small, e não abre o HI-Medium nem o LI-Medium.
- Não gera os mundos de confirmação (901 a 905).
- Não muda `src/` nem `modelos/`. A representação por categoria e o câmbio informado existem só no script.
- Não diz nada sobre dados reais. O gerador brasileiro foi escrito pela equipe, e um modelo que vai bem nele pode ter
  aprendido as regras do gerador (RN-C01).

## 8. Parada

Roda uma vez. Se uma conferência da seção 2 ou do câmbio falhar, o script para sem treinar, e a falha é registrada
como emenda. Erro de código corrigido depois do commit deste registro é anotado na seção 9, com o commit da
correção, antes de rodar de novo.

## 9. Emendas e correções

### Emenda 1 (09/12/2026): correção de código antes de rodar de novo

**O que aconteceu.** A primeira execução usou o commit `8f839b2`, começou às 15:42 UTC e rodou até o fim. O log
mostrou o G2 com 33 colunas, e não com as 34 da seção 3. A função `colunas_g2` tirava toda coluna que começa com
`moeda_`. Com isso, tirava também `moeda_diferente`, um dos 27 atributos numéricos, que a seção 3 manda manter.

**Efeito.**
- O IBM-G1 não é afetado, porque usa o G1.
- O BR-G2 também não: no mundo brasileiro, `moeda_diferente` é sempre 0, e o pipeline já descarta colunas constantes.
- Ficam afetados o IBM-G2 e o JUNTOS-G2, e por isso as leituras 1, 2 e 3.

**O que já foi visto.** Os números da primeira execução foram lidos antes da correção, e ficam registrados aqui:
- conferência: média da AP de validação do IBM-G1 de 0,4902, dentro da faixa da M0;
- custo da moeda: o IBM-G1 não ganhou do IBM-G2 (diferença de −0,004);
- transferência: o modelo de cada cenário ganhou do outro no próprio cenário. No mundo 101, BR-G2 0,575 contra
  IBM-G2 0,020; no HI-Small, IBM-G2 0,226 contra BR-G2 0,0015;
- modelo único: o IBM-G2 ganhou do JUNTOS-G2 no HI-Small (0,226 contra 0,049). No mundo 101, o JUNTOS-G2 ficou acima
  do BR-G2 (0,681 contra 0,575).

**Correção.** `colunas_g2` passa a tirar só as 15 colunas `moeda_<nome>` das moedas do treino do HI-Small. Um teste
confere que `moeda_diferente` fica no G2. A correção está no commit desta emenda.

**O que não muda.** Dados, modelos, sementes, métricas e regra de leitura continuam os deste registro. O estudo roda de
novo, inteiro, e o resultado válido é o da segunda execução. A primeira fica em
`artefatos_ml/trilha_modelo/dois_cenarios/execucao_1/`, fora do Git, com o JSON e o log.

### Correção 2 (09/12/2026, depois da segunda execução): regra citada no item 5 da seção 6

O item 5 diz que usar a representação por categoria no modelo distribuído "muda a RN-M03". A RN-M03 trata dos
atributos *point-in-time* e não da lista de atributos. As regras certas são a RN-M04 (as duas implementações dos
atributos mudam juntas) e a RN-M11 (troca do modelo distribuído). A correção é só de texto: o item 3 deu negativo, e
esse ramo do item 5 não se aplica. O resultado está no [relatório](DOIS_CENARIOS_RELATORIO.md).
