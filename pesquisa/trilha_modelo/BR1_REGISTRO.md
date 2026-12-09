# BR1, candidatos do modelo brasileiro no gerador 0.3.0: registro

Registro da etapa 1 da [decisão 0004](../../docs/decisoes/0004-um-modelo-por-cenario.md). A etapa compara candidatos a
modelo brasileiro com a referência da [BR0](BR0_03_RELATORIO.md) e escolhe o modelo que vai para a confirmação
única. Foi escrito e commitado **antes** de qualquer treino desta etapa, como pede a RN-M12
([decisão 0003](../../docs/decisoes/0003-protocolo-de-treino-e-avaliacao.md)). Mudança depois do commit entra como
emenda datada na seção 10, antes de rodar o que ela muda.

**Registrado em 09/12/2026.** É pesquisa de classe B: não muda regra, atributo nem o modelo distribuído. É o item
R40 do [ROADMAP](../../docs/projeto/ROADMAP.md) e faz parte da etapa M7 da
[trilha](../../docs/projeto/TRILHA_DO_MODELO.md).

## 1. Perguntas

1. **Referência no código do treino.** O modelo a distribuir sai do `src/treino/` (`treinar --cenario brasil`), e
   não do script da BR0. A referência refeita por esse código dá o mesmo que a BR0?
2. **Candidatos.** Algum dos quatro candidatos da seção 4 ganha da referência pelo critério da seção 6?
3. **Modelo da confirmação.** Qual modelo vai para a confirmação única nos mundos 901 a 905 (etapa 3 da decisão
   0004)? É o candidato vencedor ou, se nenhum ganhar, a referência.

## 2. Dados

Todos os conjuntos desta etapa são de desenvolvimento (RN-M12).

| conjunto | papel nesta etapa | treino | avaliação |
|---|---|---|---|
| Gerador 0.3.0, mundo 301 | Treino de todos os modelos e avaliação principal | Dias 1 a 35 (02/06 a 06/07/2025) | Dias 36 a 56 (07 a 27/07/2025) |
| Gerador 0.3.0, mundo 302 (outro mundo) | Só avaliação | — | Dias 36 a 56, com o histórico desde o dia 1 |
| Gerador 0.3.0, mundos 303 e 304 | Só treino do candidato C1 | Dias 1 a 35 | — |

**Parâmetros dos mundos:** os padrões do [gerador](../gerador_brasil/README.md), menos dois: `dias = 56` e
`tentativas = 80`. São os mesmos da BR0.

**Mundos 301 e 302:** são os mesmos da BR0. O script confere o SHA-256 das transações, calculado como na BR0, com os
valores de [`resultados/br0_03_referencia.json`](resultados/br0_03_referencia.json):

| mundo | SHA-256 das transações (BR0) | treino: transações e lavagem | avaliação: transações e lavagem |
|---|---|---|---|
| 301 | `6b98647d3f999547b2027db5ee5d7a862b879ab782706d8c7a51dc24523e0747` | 158.123 e 1.543 | 96.064 e 1.388 |
| 302 | `a3de6f46f1bb8eb8fa6256d90b1ee27f9e4857776490c657a22714aece069292` | 159.720 e 1.801 | 96.696 e 1.155 |

**Mundos 303 e 304:** são novos. O script grava as contagens e o SHA-256 deles.

**Como os mundos são lidos:**
- O script grava cada mundo com o gerador, em `artefatos_ml/trilha_modelo/br1/mundos/`, fora do Git.
- O `src/treino/mundos.py` lê cada mundo e confere o SHA-256 de cada arquivo com o manifesto do gerador.

**Mundos reservados para confirmação (RN-M12):** 901 a 905 da 0.3.0. Eles não são gerados nesta etapa, e o
`src/treino/` recusa treinar com eles.

**Nenhum dado do IBM.** Com o real como moeda base, a etapa não lê o HI-Small nem outro conjunto do IBM AML.

## 3. Representação e preparo

Os atributos e o preparo são os do `src/treino/brasil.py`, o mesmo código que treina o modelo a distribuir:
- **Representação G2, com 34 colunas** (decisão 0004, item 3), calculada pelo `src/ml/preparacao.py`.
- **Real como moeda base.** Os mundos têm só real. A BR0 convertia os valores para dólar com o câmbio do HI-Small,
  o que só muda a escala:
  - quase todos os atributos de valor (somas, razões e logaritmos) mantêm a ordem das transações quando a escala
    muda, e a Random Forest só depende dessa ordem;
  - a exceção é o `z_valor_origem`, calculado sobre o logaritmo do valor, que muda um pouco;
  - a ordem das linhas na leitura dos mundos também pode mudar a subamostra de negativos.

  Por isso, a R pode não repetir exatamente os números da BR0, e o item 0 da seção 6 aceita uma faixa.
- **Preparador ajustado só no treino** de cada modelo (RN-M10): dias 1 a 35 dos mundos de treino dele.
- **Amostra de treino:** todos os positivos e 20% dos negativos, com peso 5. A exceção é o C4.

## 4. Modelos

A referência e quatro candidatos. Cada candidato muda **uma coisa só** em relação à referência (princípio T8 da
trilha), para que se saiba o que ajudou.

| modelo | o que muda em relação à R | por quê |
|---|---|---|
| **R**, referência refeita | Nada. Random Forest com `n_estimators=100`, `min_samples_leaf=50`, `max_samples=0.5` e `max_features="sqrt"`, treinada no mundo 301 | É o BR-G2 da BR0, treinado pelo código do `src/treino/` |
| **C1**, três mundos | Treino nos mundos 301, 303 e 304, nos dias 1 a 35 de cada | Três vezes mais tentativas e contas no treino. O `src/treino/` já aceita vários mundos |
| **C2**, folha menor | `min_samples_leaf=10` | A folha de 50 é a do modelo do IBM, treinado com 2.530 positivos. O treino brasileiro tem 1.543 |
| **C3**, boosting | `HistGradientBoosting` da grade completa (`src/ml/modelos.py`): `max_iter=300`, `learning_rate=0.1`, `max_leaf_nodes=31` e `l2_regularization=1.0`, sem parada antecipada | Outra família, que a grade do treino do IBM já tinha. No IBM, a Random Forest ganhou dela |
| **C4**, todos os negativos | Todos os negativos do treino, com peso 1 | A subamostra de 20% foi feita para o HI-Small, com 3,2 milhões de linhas no treino. O treino brasileiro tem 158 mil |

**Sementes:** as 5 do protocolo, 42, 7, 1234, 2026 e 31415, para os 5 modelos. São 25 treinos.

**Limiar:** o de máximo F1 na validação dos mundos de treino do modelo (dias 36 a 56), como faz o `src/treino/`.
- Na R, no C2, no C3 e no C4, é a validação do mundo 301.
- No C1, é a validação dos mundos 301, 303 e 304 juntos.
- No mundo 302, cada modelo usa o próprio limiar.

A AP não depende do limiar.

## 5. Métricas

**Para cada modelo e semente, nos mundos 301 e 302** (RN-M09-v2):
- **Principal:** AP sem a continuação de tentativas iniciadas antes do dia 36.
- AP inteira.
- AP sem continuação e sem as transferências isoladas: os positivos isolados saem, e os negativos ficam.
- AP só das isoladas: os outros positivos saem.
- No limiar: precisão, recall e alertas em 21 dias, com e sem a continuação.
- Recall no limiar por tipologia.

**Baselines:** prevalência e taxa da categoria aprendida no treino do mundo 301.

**Custo,** só descritivo: tempo de treino e tamanho do modelo salvo, na semente 42. O painel carrega o modelo uma
vez por processo, e esse custo não foi medido na decisão 0004.

**Variação:** média, mínimo, máximo e amplitude nas 5 sementes.

**Intervalos:** bootstrap pareado da AP sem continuação, com todos os modelos na mesma reamostra:
- 200 reamostras;
- semente 2026;
- blocos de 1 dia (21 dias de avaliação).

## 6. Como ler o resultado (definido antes)

**0. Conferência.** O script confere, nesta ordem, e para sem treinar os candidatos se algo falhar:
1. o gerador instalado é o 0.3.0;
2. os mundos 301 e 302 têm o SHA-256 da seção 2;
3. a G2 tem 34 colunas;
4. a R é treinada antes dos candidatos, e a média da AP sem continuação dela no mundo 301 fica dentro da faixa das
   5 sementes da BR0, de 0,389 a 0,445. Fora dessa faixa, a diferença vem do código. Ela precisa ser explicada numa
   emenda antes de treinar os candidatos.

**1. Referência refeita.** Média, amplitude e intervalo de 95% da R no mundo 301, e a comparação com a BR0, semente
a semente. É descritivo.

**2. Ganho.** Um candidato ganha da R se valerem as quatro condições, todas com a AP sem continuação:
- **a.** No mundo 301, a média dele passa de **0,474**, a linha da decisão 0004 (0,419 mais a amplitude de 0,056 da
  BR0).
- **b.** No mundo 301, a média dele menos a média da R passa da amplitude da R entre sementes (RN-M08-v2, item 7).
- **c.** No mundo 301, o intervalo de 95% do bootstrap pareado da diferença fica acima de zero.
- **d.** No mundo 302, a média dele não fica abaixo da média da R.

As condições a e b quase coincidem. A primeira usa os números da BR0, e a segunda usa os desta etapa, medidos no
mesmo código. A condição d evita escolher um candidato que só ganha no mundo em que foi treinado e teve o limiar
escolhido.

**3. Isoladas,** só descritivo: a AP só das isoladas de cada candidato, contra a da R. Nenhum candidato foi pensado
para elas. Os itens R37 e R39 do ROADMAP tratam disso.

**4. Consequência.**
- Se um candidato ganha, ele é o candidato brasileiro.
- Se mais de um ganha, fica o de maior média no mundo 301. A combinação de dois vencedores não é testada aqui: ela
  seria um candidato de outra etapa, com registro próprio.
- Se nenhum ganha, o candidato brasileiro é a R.
- Em todos os casos, nada troca o modelo distribuído (RN-M11-v2), e o modelo do IBM não muda.

## 7. Congelamento do candidato brasileiro

O candidato é congelado depois do relatório, assim:
1. É treinado pelo `src/treino/` (`python -m src.treino.cli treinar --cenario brasil`), com a semente 42 (decisão
   0004, item 4), os mundos de treino e a configuração dele.
2. Se a configuração precisar de uma opção que o `src/treino/` ainda não tem, ela entra antes, com teste, num commit
   próprio. É o caso do C2 e do C3. O C1 e o C4 já são opções da seção `[brasil]` do `ml_config.local.toml`.
3. O script confere que a AP sem continuação do modelo congelado no mundo 301 é a da semente 42 desta etapa, com
   diferença menor que 0,001.
4. O artefato fica em `artefatos_ml/trilha_modelo/br1/congelado/brasil/`, fora do Git e fora do alcance do painel.
   A versão e o SHA-256 dele vão para o relatório, e o registro da etapa 3 os cita.
5. Ele não vai para `modelos/` nesta etapa. Isso só acontece na etapa 4 da decisão 0004, se a confirmação passar.

## 8. O que esta etapa não faz

- Não gera nem lê os mundos 901 a 905 da 0.3.0.
- Não lê nenhum conjunto do IBM AML.
- Não muda `modelos/` nem o modelo do IBM.
- Não testa atributos novos. Um atributo novo muda as duas implementações dos atributos (RN-M04) e entra pelos itens
  R37 ou R39, com registro próprio.
- Não combina candidatos.
- Não mede o regime do painel, que começa cada análise sem histórico (P6 da trilha). A avaliação tem o histórico
  desde o dia 1, como na BR0.
- Não diz nada sobre dados reais. O gerador foi escrito pela equipe, e um modelo que vai bem nele pode ter aprendido
  as regras do gerador (RN-C01).

## 9. Parada

A etapa roda uma vez, com os quatro candidatos desta página.
- Um candidato novo, ou mudado depois do commit deste registro, é outra etapa, com registro próprio.
- Se uma conferência do item 0 falhar, o script para, e a falha é registrada como emenda.
- Erro de código corrigido depois do commit deste registro é anotado na seção 10, com o commit da correção, antes de
  rodar de novo.

**Arquivos previstos:**
- o script `br1_candidatos.py`, na pasta de scripts desta pesquisa;
- o resultado `resultados/br1_candidatos.json`;
- os scores de avaliação, em `artefatos_ml/trilha_modelo/br1/`, fora do Git;
- o relatório `BR1_RELATORIO.md`.

## 10. Emendas e correções

Nenhuma até agora.
