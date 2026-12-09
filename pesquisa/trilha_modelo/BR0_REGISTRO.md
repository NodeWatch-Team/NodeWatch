# BR0, referência do modelo brasileiro no gerador 0.2.0: registro

Registro do estudo que mede **quanto vale e quanto varia um modelo treinado em dados brasileiros** do gerador 0.2.0. Ele
faz para o cenário brasileiro o que a M0 fez para o IBM. Foi escrito e commitado **antes** de qualquer treino deste
estudo, como pede a RN-M12 ([decisão 0003](../../docs/decisoes/0003-protocolo-de-treino-e-avaliacao.md)). Mudança
depois do commit entra como emenda datada na seção 9, antes de rodar o que ela muda.

**Registrado em 09/12/2026.** É pesquisa de classe B: não muda regra, atributo nem o modelo distribuído. Faz parte da
etapa M7 da [trilha](../../docs/projeto/TRILHA_DO_MODELO.md) e é o pré-requisito do item R40 do
[ROADMAP](../../docs/projeto/ROADMAP.md) (um modelo por cenário).

## 1. Perguntas

1. **Referência brasileira.** No gerador 0.2.0, quanto vale e quanto varia o modelo brasileiro (BR-G2, o mesmo do
   [estudo dos dois cenários](DOIS_CENARIOS_REGISTRO.md))? A média e a amplitude das 5 sementes passam a ser a
   referência contra a qual um candidato brasileiro é comparado.
2. **Gerador fácil demais.** Sem as transferências isoladas, as tipologias estruturadas da 0.2.0 são reconhecidas quase
   sem erro? Se forem, sobra pouco espaço para um candidato mostrar ganho, e o gerador não serve para comparar
   candidatos.
3. **Transferência na 0.2.0.** O modelo treinado no IBM continua sem servir ao cenário brasileiro? O estudo dos dois
   cenários mostrou isso na 0.1.0, e a 0.2.0 mudou a duração das tentativas e acrescentou as transferências isoladas.
4. **Outro mundo.** Quanto o modelo brasileiro cai num mundo gerado com outra semente?

## 2. Dados

Os papéis seguem a RN-M12. Todos os conjuntos usados aqui são de desenvolvimento.

| conjunto | papel neste estudo | treino | avaliação |
|---|---|---|---|
| Gerador 0.2.0, mundo 201 | Treino e avaliação | Dias 1 a 35 (02/06 a 06/07/2025) | Dias 36 a 56 (07 a 27/07/2025) |
| Gerador 0.2.0, mundo 202 (outro mundo) | Só avaliação | — | Dias 36 a 56, com o histórico desde o dia 1 |
| HI-Small (IBM) | Só treino do IBM-G2 e câmbio | 01 a 06/09/2022 | — |

**Brasil.** Os mundos 201 e 202 são gerados pelo script com a versão 0.2.0 do [gerador](../gerador_brasil/README.md).
Os parâmetros são os padrões, menos dois: `dias = 56` e `tentativas = 80`. Com eles, o mundo 42 de conferência teve
cerca de 255 mil transações e 2.750 de lavagem, das quais 30% em transferências isoladas. Esses números são de outro
mundo e só dão a ordem de grandeza. O script grava as contagens e o SHA-256 de cada mundo. O rótulo é a verdade do
gerador, inclusive nas tentativas que o banco não descobriria; treinar só com o que seria conhecido fica para a M7.

**Mundos reservados para confirmação (RN-M12):** 901 a 905 da versão 0.2.0, com os mesmos parâmetros. Eles não são
gerados antes da consulta de confirmação. O mundo 42 da 0.2.0 já foi consultado (conferência do gerador) e não é
usado aqui.

**IBM.** O HI-Small serve só para treinar o IBM-G2 e estimar o câmbio, como no estudo dos dois cenários. O script
confere o SHA-256 dos dois arquivos e as contagens já publicadas na M0 (5.078.345 linhas; treino com 3.248.921
transações e 2.530 positivos; validação com 965.524 e 1.036), e para se algo não bater:

| arquivo | SHA-256 |
|---|---|
| `HI-Small/Dataset/HI-Small_Trans.csv` | `b19d39f515523373f991b689c07e11e7b0b95c17a2c27a87d91584ae16c5b040` |
| `HI-Small/Rotulos/HI-Small_Patterns.txt` | `2c546b5ce6009e73851f0139af053cf845f08bf92f3bc82fe1eb937dec2ef39b` |

Nenhum modelo é medido na validação do HI-Small, e tudo a partir de 09/09/2022 é descartado logo depois da leitura.

## 3. Representação dos atributos

A do estudo dos dois cenários, sem mudança: **G2**, com 34 colunas.
- 27 atributos numéricos, com `moeda_diferente` incluído.
- 7 categorias de formato (PIX e ACH viram `transferencia_varejo`, TED e Wire viram `transferencia_alto_valor`, e
  assim por diante).
- Sem as colunas de identidade da moeda.
- Valores convertidos para dólar com o câmbio estimado no treino do HI-Small.

O script reaproveita as funções de [scripts/dois_cenarios.py](scripts/dois_cenarios.py). Assim, a diferença para o
BR-G2 da 0.1.0 vem do gerador, e não do código.

## 4. Modelos

Os dois usam a configuração do modelo distribuído:
- Random Forest com `n_estimators=100`, `min_samples_leaf=50`, `max_samples=0.5` e `max_features="sqrt"`;
- todos os positivos do treino e 20% dos negativos, com peso 5;
- as 5 sementes do protocolo: 42, 7, 1234, 2026 e 31415.

| modelo | treino | para quê |
|---|---|---|
| **BR-G2** | Mundo 201, dias 1 a 35 | Referência do cenário brasileiro na 0.2.0 |
| **IBM-G2** | HI-Small, 01 a 06/09/2022 | Comparação da pergunta 3 |

**Limiar do BR-G2:** o de máximo F1 na validação do mundo 201. No mundo 202, ele leva esse limiar. O IBM-G2 é medido só
pela AP: o limiar dele viria da validação do HI-Small, que este estudo não consulta.

## 5. Métricas

**BR-G2**, para cada semente, nos mundos 201 e 202, como manda a RN-M09-v2:
- **Principal:** AP sem a continuação de tentativas iniciadas antes do dia 36.
- AP inteira.
- No limiar: precisão, recall, F1, alertas e falsos alertas por 10 mil, com e sem a continuação.
- Primeiras 50, 100, 500 e 1.000 transações do dia: precisão e recall, na média dos dias.
- Recall no limiar por formato, por tipologia e por início da tentativa.
- **Separando as isoladas:**
  - AP sem continuação e sem as transferências isoladas (os positivos isolados saem; os negativos ficam);
  - AP só das isoladas (os outros positivos saem).

**IBM-G2:** AP sem continuação e AP inteira, nos mundos 201 e 202.

**Baselines:** prevalência e taxa da categoria aprendida no treino do mundo 201.

**Variação:** média, mínimo, máximo e amplitude nas 5 sementes.

**Intervalos:** bootstrap pareado da AP sem continuação, e também da AP sem continuação e sem isoladas, com 200
reamostras, semente 2026 e blocos de 1 dia (21 dias de avaliação).

## 6. Como ler o resultado (definido antes)

"A ganha de B" é o critério de ganho da RN-M08-v2 aplicado à AP sem continuação, no mesmo conjunto de avaliação. As
duas condições precisam valer:
- a média de A menos a média de B é maior que a amplitude de B entre sementes;
- o intervalo de 95% do bootstrap pareado da diferença fica acima de zero.

0. **Conferência.** O gerador instalado é o 0.2.0, o HI-Small confere com a seção 2 e o G2 tem 34 colunas, com
   `moeda_diferente`. Se algo falhar, o script para sem treinar.
1. **Referência.** A média, a amplitude e o intervalo de 95% da AP sem continuação do BR-G2 no mundo 201 são a
   referência do cenário brasileiro no gerador 0.2.0. Um candidato brasileiro só é melhor se ganhar dela.
2. **Fácil demais.** Se a média da AP sem continuação e sem isoladas do BR-G2 no mundo 201 passar de **0,90**, o
   gerador 0.2.0 é considerado fácil demais. Na 0.1.0, o BR-G2 teve 0,575 com todos os positivos.
3. **Transferência.** Se o BR-G2 ganha do IBM-G2 no mundo 201, a conclusão do estudo dos dois cenários vale também na
   0.2.0: o modelo do IBM não serve ao cenário brasileiro. Se não ganha, a conclusão não se repetiu, e isso precisa
   de explicação antes do R40.
4. **Outro mundo**, só descritivo: a AP sem continuação do BR-G2 no mundo 202 contra a do mundo 201. Na 0.1.0, a
   queda foi de 17%.
5. **Consequência.**
   - Se o item 2 der negativo e o item 3 der positivo, o BR-G2 no gerador 0.2.0 passa a ser a referência do cenário
     brasileiro, e a decisão do R40 pode ser escrita.
   - Se o item 2 der positivo, as tipologias precisam ficar menos óbvias numa versão 0.3.0 do gerador antes do R40.
   - Se o item 3 der negativo, o R40 espera até a diferença entre as versões ser explicada.
   - Em todos os casos, nada troca o modelo distribuído (RN-M11).

## 7. O que este estudo não faz

- Não mede nenhum modelo na validação do HI-Small, não lê o teste (09 e 10/09/2022) nem a cauda, e não abre o
  LI-Small, o HI-Medium nem o LI-Medium.
- Não gera os mundos de confirmação (901 a 905 da 0.2.0).
- Não muda `src/` nem `modelos/`.
- Não escolhe outra configuração para o modelo brasileiro. Uma configuração própria seria um candidato, medido
  contra esta referência e com registro próprio.
- Não diz nada sobre dados reais. O gerador foi escrito pela equipe, e um modelo que vai bem nele pode ter aprendido
  as regras do gerador (RN-C01).

## 8. Parada

Roda uma vez. Se uma conferência do item 0 falhar, o script para sem treinar, e a falha é registrada como emenda.
Erro de código corrigido depois do commit deste registro é anotado na seção 9, com o commit da correção, antes de
rodar de novo.

## 9. Emendas e correções

Nenhuma até agora.
