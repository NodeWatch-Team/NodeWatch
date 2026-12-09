# BR0, referência do modelo brasileiro no gerador 0.2.0: relatório

**Nota de 09/12/2026, depois deste relatório:** a referência abaixo (0,556) foi substituída pela da
[segunda rodada](BR0_03_RELATORIO.md), no gerador 0.3.0, que corrigiu as transferências isoladas: 0,419. O texto
abaixo é o original.

Resultado da BR0, que mede quanto vale e quanto varia um modelo treinado em dados brasileiros do gerador 0.2.0. A
leitura segue a regra do [registro](BR0_REGISTRO.md), commitado em `75e54fb` antes do treino. Os números vêm de
[`resultados/br0_referencia.json`](resultados/br0_referencia.json), menos os da seção 4, que é análise complementar.

**Executado em 09/12/2026**, às 17:23 UTC, em 6 minutos, no commit `75e54fb`. Ambiente: Python 3.15.2,
scikit-learn 1.9.1, numpy 2.5.4 e pandas 3.1.0, no Windows 11.

## Resumo

- **Referência do cenário brasileiro, pela regra do registro.** A AP sem continuação do BR-G2 no mundo 201 tem média
  de 0,556 (de 0,538 a 0,573 nas 5 sementes), amplitude de 0,035 e intervalo de 95% da média de 0,499 a 0,626. Um
  candidato brasileiro no gerador 0.2.0 só é melhor se ganhar dessa referência.
- **O gerador não está fácil demais.** Sem as transferências isoladas, a AP cai para 0,488, longe do limite de 0,90.
- **O modelo do IBM continua sem servir ao Brasil.** No mundo 201, ele tem AP sem continuação de 0,035, e o brasileiro,
  de 0,556. A conclusão do estudo dos dois cenários se repete na 0.2.0.
- **O modelo brasileiro quase não cai em outro mundo.** No mundo 202, a média vai para 0,532, uma queda de 4%. Na
  0.1.0, a queda tinha sido de 17%.
- **Um problema do gerador, achado na análise complementar.** As transferências isoladas deviam ser difíceis de achar,
  como os positivos sem padrão do IBM (recall de cerca de 0,03). Saíram fáceis: recall de 0,56 a 0,69. Quando saem de
  pessoa física, o valor alto e a TED as entregam. Por isso, a referência acima tende a ser otimista.
- **Consequência registrada:** o BR-G2 no gerador 0.2.0 passa a ser a referência do cenário brasileiro, e a decisão do
  R40 pode ser escrita. Nada troca o modelo distribuído.

## 1. Execução e conferências

| conferência | resultado |
|---|---|
| Versão do gerador | 0.2.0 |
| HI-Small | SHA-256 e contagens iguais aos da M0. Só o treino (01 a 06/09/2022) foi usado |
| Colunas | G2 com 34, com `moeda_diferente` |
| Câmbio do real | 0,1771 dólar por real, estimado no treino do HI-Small |
| Mundo 201 | 255.284 transações; dias 1 a 35 com 159.001 e 1.502 de lavagem; avaliação com 96.283 e 1.331 |
| Mundo 202 | 255.076 transações; dias 1 a 35 com 158.206 e 1.568; avaliação com 96.870 e 1.189 |

**Positivos da avaliação:**

| mundo | positivos | continuação | sem continuação | transferências isoladas |
|---|---|---|---|---|
| 201 | 1.331 | 256 (19%) | 1.075 | 334 (25%) |
| 202 | 1.189 | 121 (10%) | 1.068 | 313 (26%) |

A versão 0.2.0 fez o que devia na duração das tentativas. Na 0.1.0, de 73% a 88% dos positivos eram continuação, e
sobravam 229 e 91 positivos novos. Agora sobram mais de mil em cada mundo.

## 2. Resultados

AP sem continuação: média das 5 sementes, com o mínimo e o máximo entre parênteses.

| modelo | mundo 201 | mundo 202 |
|---|---|---|
| BR-G2 | **0,556** (0,538 a 0,573) | 0,532 (0,518 a 0,543) |
| BR-G2, sem as isoladas | 0,488 (0,461 a 0,508) | 0,465 (0,443 a 0,480) |
| BR-G2, só as isoladas | 0,372 (0,359 a 0,394) | 0,333 (0,318 a 0,345) |
| IBM-G2 | 0,035 (0,030 a 0,044) | 0,030 (0,024 a 0,034) |
| Taxa da categoria (baseline) | 0,030 | 0,023 |
| Prevalência | 0,011 | 0,011 |

- **Intervalo de 95% da média,** por bootstrap pareado:
  - BR-G2: de 0,499 a 0,626 no mundo 201, e de 0,483 a 0,599 no mundo 202;
  - BR-G2 sem as isoladas: de 0,407 a 0,585 no mundo 201;
  - IBM-G2: de 0,026 a 0,047 no mundo 201.
- **AP inteira do BR-G2,** com a continuação: 0,573 no mundo 201 e 0,550 no mundo 202.
- **No limiar do BR-G2,** o de máximo F1 na validação do mundo 201 (de 0,129 a 0,169 entre as sementes):

  | mundo | alertas em 21 dias | precisão | recall |
  |---|---|---|---|
  | 201 | 1.123 a 1.840 | 0,476 a 0,617 | 0,521 a 0,657 |
  | 202 | 1.119 a 1.778 | 0,459 a 0,568 | 0,534 a 0,686 |

- **Primeiras do dia,** no mundo 201: precisão de 0,59 a 0,62 nas 50 primeiras e de 0,45 a 0,46 nas 100 primeiras.
  Cerca de 63 transações de lavagem por dia limitam a precisão nas 100 primeiras a perto de 0,63.

**Recall do BR-G2 no limiar, por tipologia,** no mundo 201:

| tipologia | positivos | recall |
|---|---|---|
| Camadas entre bancos | 36 | 1,00 |
| Conta de passagem | 241 | 0,71 a 0,79 |
| Valores redondos | 88 | 0,72 a 0,80 |
| Transferência isolada | 334 | 0,56 a 0,69 |
| Renda incompatível | 57 | 0,49 a 0,67 |
| Empresa de fachada | 465 | 0,40 a 0,55 |
| Fracionamento em espécie | 110 | 0,19 a 0,56 |

## 3. Leitura pela regra do registro

| item | o que diz a regra | resultado |
|---|---|---|
| 0. Conferência | Gerador 0.2.0, HI-Small conferido, G2 com 34 colunas | **Passou** |
| 1. Referência | Média, amplitude e intervalo do BR-G2 no mundo 201 | **0,556**, amplitude **0,035**, intervalo de 0,499 a 0,626 |
| 2. Fácil demais | AP sem continuação e sem isoladas acima de 0,90 | **Não**: 0,488 |
| 3. Transferência | O BR-G2 ganha do IBM-G2 no mundo 201? | **Sim**: diferença de +0,521, intervalo de +0,464 a +0,590, amplitude do IBM-G2 de 0,014 |
| 4. Outro mundo | Descritivo | 0,532 no mundo 202: queda de 4% (na 0.1.0, 17%) |
| 5. Consequência | Item 2 negativo e item 3 positivo | **Referência brasileira aceita**; a decisão do R40 pode ser escrita |

Pela regra, um candidato brasileiro no gerador 0.2.0 é melhor só se a média dele passar de 0,591 (0,556 mais 0,035)
e se o intervalo de 95% da diferença ficar acima de zero.

## 4. Análise complementar: as transferências isoladas ficaram fáceis

Esta seção está fora do registro. Ela usa os scores gravados da BR0 e o mundo 201 gerado de novo (a mesma semente dá
os mesmos dados). Conta o alerta médio das 5 sementes no limiar de cada uma.

**O que se esperava.** As isoladas imitariam os positivos sem padrão do IBM, que um modelo quase não acha (recall de
0,03 a 0,04 no HI-Small, no estudo dos dois cenários). O README do gerador dizia isso.

**O que aconteceu.** Sem as isoladas, a AP cai de 0,556 para 0,488. Ou seja, elas são mais fáceis que a média dos
outros positivos.

| isoladas no mundo 201 | quantas | fração com alerta |
|---|---|---|
| PIX de pessoa física | 204 | 0,64 |
| TED de pessoa física | 94 | 0,86 |
| PIX de empresa | 22 | 0,00 |
| TED de empresa | 14 | 0,01 |

**Por quê.**
- **O valor.** O PIX isolado de pessoa física tem mediana de R$ 1.362. O PIX normal de pessoa física tem mediana de
  R$ 54, e só 4% dele passa de R$ 500; nas isoladas, são 87%. No quartil de valor mais baixo das isoladas (até
  R$ 773), só 5% recebem alerta; no mais alto, 98%.
- **A TED de pessoa física.** No movimento normal, pessoa física quase não faz TED: são 16 na avaliação do mundo 201,
  todas de venda de um bem. Nas isoladas, são 94.
- **Quando sai de empresa,** o valor e o formato são os do movimento normal de uma empresa, e a isolada quase nunca
  recebe alerta. Isso é o que se esperava de todas.

**Consequência.** A 0.2.0 não reproduz os positivos difíceis do IBM, e a referência de 0,556 tende a ser otimista. A
correção é do gerador: a transferência isolada deveria ter valor e formato tirados do movimento normal da própria
conta de origem. Isso fica para uma versão 0.3.0. Ela gera mundos novos, e a BR0 teria de ser refeita nela.

## 5. O que muda para as próximas etapas

1. **R40, um modelo por cenário.** A regra registrada libera a decisão: o modelo brasileiro existe, tem referência
   medida e ganha com folga do modelo do IBM no cenário brasileiro. A decisão é de classe C e precisa da aprovação da
   equipe.
2. **Gerador 0.3.0.** Transferências isoladas com valor e formato do movimento normal da conta. Depois dela, a BR0
   roda de novo, nos mundos 301 e 302, com registro próprio.
3. **Configuração própria do modelo brasileiro.** A BR0 usou a configuração escolhida no IBM. Uma configuração
   escolhida no mundo brasileiro seria um candidato, comparado com a referência.

## 6. Limites

- **O mundo brasileiro é nosso.** O gerador foi escrito pela equipe. Os 0,556 medem o quanto as regras do gerador são
  aprendíveis, e não o desempenho em dados reais (RN-C01).
- **Positivos fáceis demais** nas transferências isoladas de pessoa física (seção 4).
- **Uma configuração só,** a do modelo distribuído, escolhida no IBM.
- **Limiar escolhido na própria validação.** Precisão, recall e alertas no mundo 201 são otimistas por construção. No
  mundo 202, o limiar veio do 201.
- **Rótulo é a verdade do gerador.** O treino usou também as tentativas que um banco não descobriria.

## 7. Arquivos e como repetir

| arquivo | o que é |
|---|---|
| [`BR0_REGISTRO.md`](BR0_REGISTRO.md) | Registro feito antes do treino |
| [scripts/br0_referencia.py](scripts/br0_referencia.py) | Script da BR0 |
| [`resultados/br0_referencia.json`](resultados/br0_referencia.json) | Todos os números deste relatório, menos os da seção 4 |
| `artefatos_ml/trilha_modelo/br0/scores_avaliacao.npz` | Scores de avaliação dos 10 modelos, fora do Git |

```powershell
.venv\Scripts\python.exe pesquisa/trilha_modelo/scripts/br0_referencia.py --dados D:/RepositorioND/Datasets
```

O script só roda com o gerador 0.2.0. As sementes do treino, do gerador e do bootstrap são fixas, e no mesmo ambiente
ele dá os mesmos números.

**Nota de 09/12/2026, depois do relatório:** o gerador passou para a versão 0.3.0, e o script passou a rodar a BR0 na
0.3.0, nos mundos 301 e 302 ([registro](BR0_03_REGISTRO.md)). Para repetir esta rodada, use o commit `55f874c`.
