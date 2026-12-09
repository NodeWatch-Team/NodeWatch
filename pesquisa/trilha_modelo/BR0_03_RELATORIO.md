# BR0 no gerador 0.3.0: relatório

Resultado da segunda rodada da BR0, a referência do modelo brasileiro, agora no gerador 0.3.0. A leitura segue o
[registro desta rodada](BR0_03_REGISTRO.md), commitado em `a989f57` antes do treino, e o
[registro da BR0](BR0_REGISTRO.md) no que ele não muda. Os números vêm de
[`resultados/br0_03_referencia.json`](resultados/br0_03_referencia.json).

**Executado em 09/12/2026**, às 17:55 UTC, em 6 minutos, no commit `a989f57`. O ambiente foi o mesmo da primeira
rodada.

## Resumo

- **A referência do cenário brasileiro passa a ser esta.** A AP sem continuação do BR-G2 no mundo 301 tem média de
  0,419 (de 0,389 a 0,445 nas 5 sementes), amplitude de 0,056 e intervalo de 95% da média de 0,336 a 0,556. Ela
  substitui a referência de 0,556 da primeira rodada, que era otimista.
- **A correção da 0.3.0 funcionou.** A AP só das transferências isoladas ficou em 0,0075, pouco acima do acaso (cerca
  de 0,0035, a fração de isoladas nessas linhas), e o recall
  delas no limiar foi de 0,003 a 0,006. Na 0.2.0, foram 0,372 e de 0,56 a 0,69. É o comportamento dos positivos sem
  padrão do IBM, com recall de cerca de 0,03.
- **O gerador não está fácil demais.** Sem as isoladas, a AP é de 0,572, abaixo do limite de 0,90.
- **O modelo do IBM continua sem servir ao Brasil:** 0,027 no mundo 301, contra 0,419 do modelo brasileiro.
- **Em outro mundo, o modelo brasileiro não cai:** 0,427 no mundo 302.
- **Consequência registrada:** o BR-G2 no gerador 0.3.0 é a referência do cenário brasileiro, e a decisão do R40 (um
  modelo por cenário) pode ser escrita. Nada troca o modelo distribuído.

## 1. Execução e conferências

| conferência | resultado |
|---|---|
| Versão do gerador | 0.3.0 |
| HI-Small | SHA-256 e contagens iguais aos da M0. Só o treino (01 a 06/09/2022) foi usado |
| Colunas | G2 com 34, com `moeda_diferente` |
| Mundo 301 | 254.187 transações; dias 1 a 35 com 158.123 e 1.543 de lavagem; avaliação com 96.064 e 1.388 |
| Mundo 302 | 256.416 transações; dias 1 a 35 com 159.720 e 1.801; avaliação com 96.696 e 1.155 |

**Positivos da avaliação:**

| mundo | positivos | continuação | sem continuação | transferências isoladas |
|---|---|---|---|---|
| 301 | 1.388 | 282 (20%) | 1.106 | 332 (24%) |
| 302 | 1.155 | 123 (11%) | 1.032 | 342 (30%) |

## 2. Resultados

AP sem continuação: média das 5 sementes, com o mínimo e o máximo entre parênteses.

| modelo | mundo 301 | mundo 302 |
|---|---|---|
| BR-G2 | **0,419** (0,389 a 0,445) | 0,427 (0,405 a 0,449) |
| BR-G2, sem as isoladas | 0,572 (0,530 a 0,611) | 0,613 (0,579 a 0,644) |
| BR-G2, só as isoladas | 0,0075 (0,0071 a 0,0078) | 0,0076 (0,0074 a 0,0078) |
| IBM-G2 | 0,027 (0,024 a 0,030) | 0,023 (0,021 a 0,025) |
| Taxa da categoria (baseline) | 0,020 | 0,017 |
| Prevalência | 0,012 | 0,011 |

- **Intervalo de 95% da média,** por bootstrap pareado:
  - BR-G2: de 0,336 a 0,556 no mundo 301, e de 0,336 a 0,539 no mundo 302;
  - BR-G2 sem as isoladas: de 0,501 a 0,725 no mundo 301;
  - IBM-G2: de 0,022 a 0,034 no mundo 301.
- **AP inteira do BR-G2,** com a continuação: 0,486 no mundo 301 e 0,463 no mundo 302.
- **No limiar do BR-G2,** o de máximo F1 na validação do mundo 301 (de 0,112 a 0,152 entre as sementes):

  | mundo | alertas em 21 dias | precisão | recall |
  |---|---|---|---|
  | 301 | 680 a 1.137 | 0,617 a 0,784 | 0,376 a 0,505 |
  | 302 | 547 a 1.066 | 0,534 a 0,737 | 0,349 a 0,493 |

- **Primeiras do dia,** no mundo 301: precisão de 0,62 a 0,64 nas 50 primeiras e de 0,39 a 0,40 nas 100 primeiras.

**Recall do BR-G2 no limiar, por tipologia,** no mundo 301:

| tipologia | positivos | recall |
|---|---|---|
| Camadas entre bancos | 16 | 0,69 a 0,94 |
| Conta de passagem | 106 | 0,66 a 0,78 |
| Fracionamento em espécie | 121 | 0,62 a 0,90 |
| Empresa de fachada | 638 | 0,44 a 0,59 |
| Renda incompatível | 95 | 0,36 a 0,65 |
| Valores redondos | 80 | 0,28 a 0,71 |
| Transferência isolada | 332 | 0,003 a 0,006 |

Como as isoladas quase nunca recebem alerta e todas começam na avaliação, o recall das tentativas iniciadas na
avaliação (0,33 a 0,47) fica abaixo do das iniciadas no treino (0,54 a 0,65).

## 3. Leitura pela regra do registro

| item | o que diz a regra | resultado |
|---|---|---|
| 0. Conferência | Gerador 0.3.0, HI-Small conferido, G2 com 34 colunas | **Passou** |
| 1. Referência | Média, amplitude e intervalo do BR-G2 no mundo 301 | **0,419**, amplitude **0,056**, intervalo de 0,336 a 0,556 |
| 2. Fácil demais | AP sem continuação e sem isoladas acima de 0,90 | **Não**: 0,572 |
| 2b. Isoladas difíceis | AP só das isoladas acima de 0,10 quer dizer que a correção não bastou | **Bastou**: 0,0075 |
| 3. Transferência | O BR-G2 ganha do IBM-G2 no mundo 301? | **Sim**: diferença de +0,392, intervalo de +0,309 a +0,529, amplitude do IBM-G2 de 0,006 |
| 4. Outro mundo | Descritivo | 0,427 no mundo 302: sem queda (+2%) |
| Consequência | Itens 2 e 2b negativos e item 3 positivo | **Referência brasileira aceita**, no lugar da referência da 0.2.0; a decisão do R40 pode ser escrita |

Pela regra, um candidato brasileiro no gerador 0.3.0 é melhor só se a média dele passar de 0,474 (0,419 mais 0,056)
e se o intervalo de 95% da diferença ficar acima de zero.

## 4. Comparação com a primeira rodada (0.2.0)

Descritiva. Os mundos são outros, e só as transferências isoladas mudaram no gerador.

| medida, BR-G2 no mundo de treino | 0.2.0 (mundo 201) | 0.3.0 (mundo 301) |
|---|---|---|
| AP sem continuação | 0,556 | 0,419 |
| Sem as isoladas | 0,488 | 0,572 |
| Só as isoladas | 0,372 | 0,0075 |
| Recall das isoladas no limiar | 0,56 a 0,69 | 0,003 a 0,006 |
| Amplitude entre sementes | 0,035 | 0,056 |
| Outro mundo | 0,532 (−4%) | 0,427 (+2%) |
| IBM-G2 | 0,035 | 0,027 |

- **A referência caiu porque as isoladas ficaram difíceis.** Elas são 30% dos positivos sem continuação no mundo 301
  (332 de 1.106), e agora o modelo quase não as acha.
- **Sem as isoladas, a AP subiu** de 0,488 para 0,572. O motivo não foi medido. Uma hipótese é que, na 0.2.0, as
  isoladas de valor alto ensinavam o modelo a dar peso ao valor alto de pessoa física, o que atrapalhava nas outras
  tipologias. A diferença entre os mundos 201 e 301 também pode explicar parte.
- **A variação entre sementes cresceu** de 0,035 para 0,056, e o intervalo ficou mais largo. Um candidato precisa de
  um ganho maior para contar como melhora.

## 5. O que muda para as próximas etapas

1. **R40, um modelo por cenário.** A regra registrada libera a decisão. Na 0.3.0, o modelo brasileiro tem uma
   referência medida, que não está fácil demais e tem positivos difíceis como os do IBM. Ele ganha com folga do
   modelo do IBM no cenário brasileiro. A decisão é de classe C e precisa da aprovação da equipe.
2. **Candidatos brasileiros** (outra configuração, atributos novos) são medidos contra 0,419, com registro próprio,
   nos mundos de desenvolvimento da 0.3.0. A confirmação usa os mundos 901 a 905 da 0.3.0, que não foram gerados.
3. **As transferências isoladas** são um limite do que um modelo por transação consegue achar, aqui e no IBM.
   Atributos por conta ou por relação (R37, R39) são o caminho para elas.

## 6. Limites

- **O mundo brasileiro é nosso.** Os 0,419 medem o quanto as regras do gerador 0.3.0 são aprendíveis, e não o
  desempenho em dados reais (RN-C01).
- **Uma configuração só,** a do modelo distribuído, escolhida no IBM.
- **Limiar escolhido na própria validação.** Precisão, recall e alertas no mundo 301 são otimistas por construção.
- **Rótulo é a verdade do gerador,** inclusive nas tentativas que um banco não descobriria.
- **Duas rodadas.** A primeira rodada foi vista antes desta, e a 0.3.0 foi feita por causa dela. A correção mudou só as
  isoladas, e o critério 2b foi fixado antes de rodar.

## 7. Arquivos e como repetir

| arquivo | o que é |
|---|---|
| [`BR0_03_REGISTRO.md`](BR0_03_REGISTRO.md) | Registro desta rodada, feito antes do treino |
| [`BR0_REGISTRO.md`](BR0_REGISTRO.md) | Registro da BR0, que vale no que esta rodada não muda |
| [scripts/br0_referencia.py](scripts/br0_referencia.py) | Script da BR0, que hoje roda esta rodada |
| [`resultados/br0_03_referencia.json`](resultados/br0_03_referencia.json) | Todos os números deste relatório |
| `artefatos_ml/trilha_modelo/br0_03/scores_avaliacao.npz` | Scores de avaliação dos 10 modelos, fora do Git |

```powershell
.venv\Scripts\python.exe pesquisa/trilha_modelo/scripts/br0_referencia.py --dados D:/RepositorioND/Datasets
```

O script só roda com o gerador 0.3.0. No mesmo ambiente, ele dá os mesmos números.
