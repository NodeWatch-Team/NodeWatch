# Confirmação única do modelo brasileiro: relatório

Resultado da etapa 3 da [decisão 0004](../../docs/decisoes/0004-um-modelo-por-cenario.md). A leitura segue o
[registro da confirmação](CONFIRMACAO_BR_REGISTRO.md), commitado em `f60d7dd` antes de gerar os mundos 901 a 905. O
script foi commitado em `c6eaf91`, também antes de rodar. Os números vêm de
[`resultados/confirmacao_br.json`](resultados/confirmacao_br.json).

**Executado em 09/12/2026**, às 23:31 UTC, em 5 minutos, no commit `c6eaf91`. Foi uma execução só, sem falha nem
emenda. O ambiente foi o mesmo da BR1: Python 3.15.2, scikit-learn 1.9.1 e Windows 11.

## Resumo

- **A confirmação passa,** nas três condições do registro. Nos cinco mundos juntos, a AP sem continuação do C1
  congelado é de 0,447, e a do modelo do IBM, de 0,018:
  - a diferença é de +0,429, muito acima da margem de 0,056;
  - o intervalo de 95% da diferença vai de +0,388 a +0,483;
  - o C1 ganha em cada um dos cinco mundos, com 0,415 a 0,493 contra 0,017 a 0,023.
- **Número do modelo brasileiro:** AP sem continuação de **0,447**, com intervalo de 95% de 0,407 a 0,502. As 5
  sementes da mesma receita ficam de 0,420 a 0,447 (média de 0,439). É uma confirmação nos mundos 901 a 905 do
  gerador 0.3.0, consultados uma vez.
- **O número caiu em relação ao desenvolvimento:** 0,447 contra 0,489 no mundo 302 da BR1. De um mundo para outro,
  o C1 congelado vai de 0,415 a 0,493. A variação entre mundos (0,078) é maior que a variação entre sementes (0,027).
- **O ganho da BR1 se repete em mundos novos:** o C1 tem média de 0,439 nas 5 sementes, contra 0,372 da referência
  treinada num mundo só. A diferença é de +0,067, maior que a amplitude da referência (0,046), com intervalo de
  +0,059 a +0,074.
- **O modelo do IBM não dá nenhum alerta nos mundos brasileiros.** Em 481.320 transações, nenhum score chega ao
  limiar dele. A AP de 0,018 fica perto da taxa por formato (0,018) e do dobro da prevalência (0,010). É o que o
  painel faz hoje com um arquivo brasileiro.
- **As transferências isoladas continuam quase sem alerta:** recall de 0,004 no limiar do C1.
- Nada mudou em `modelos/`. A etapa 4 (distribuição) pode seguir.

## 1. Execução e conferências

As conferências de 0.1 a 0.6 rodaram antes de gerar os mundos 901 a 905.

| conferência | resultado |
|---|---|
| 0.1. Versão do gerador | 0.3.0 |
| 0.2. Registro e script | Commitados sem mudança local: o registro em `f60d7dd` e o script em `c6eaf91` |
| 0.3. Etapa não rodada | Não havia nem o resultado nem a pasta dos mundos 901 a 905 |
| 0.4. C1 congelado | `lavagem-brasil-20261209T220530Z`, SHA-256 `7555cf27…`. Os mundos 301, 303 e 304 gravados são os citados nos metadados dele |
| 0.5. Modelo do IBM | `lavagem-20261102T083253Z`, SHA-256 `f4f61451…`, aprovado na conferência do provisionamento |
| 0.6. C1 treinado de novo | AP sem continuação de 0,4889 no mundo 302, igual à do congelado, sem diferença |
| Conferência cruzada | O `avaliar --cenario brasil` no C1 congelado deu a mesma AP do script em cada mundo e nos cinco juntos, sem diferença |

**Registro de uso:** a linha desta consulta entrou na tabela de uso da
[trilha](../../docs/projeto/TRILHA_DO_MODELO.md) no commit do registro, antes do resultado (RN-M12).

**Mundos gerados.** O SHA-256 completo de cada um está no resultado. Ele é o do arquivo gravado (com LF), e o
resultado traz também o calculado como na BR0.

| mundo | transações | lavagem | dias 1 a 35 (transações e lavagem) | dias 36 a 56 (transações e lavagem) | SHA-256 do arquivo |
|---|---|---|---|---|---|
| 901 | 255.985 | 2.954 | 159.663 e 1.839 | 96.322 e 1.115 | `342c1f08…` |
| 902 | 256.239 | 2.943 | 160.032 e 1.936 | 96.207 e 1.007 | `3f7a93fc…` |
| 903 | 255.127 | 3.049 | 159.116 e 1.869 | 96.011 e 1.180 | `ff2bbfd1…` |
| 904 | 255.246 | 2.847 | 158.983 e 1.822 | 96.263 e 1.025 | `cdf27e52…` |
| 905 | 254.861 | 3.051 | 158.344 e 1.769 | 96.517 e 1.282 | `10622272…` |

**Positivos da avaliação,** nos dias 36 a 56:

| mundo | positivos | continuação | sem continuação | transferências isoladas |
|---|---|---|---|---|
| 901 | 1.115 | 212 | 903 | 343 |
| 902 | 1.007 | 157 | 850 | 347 |
| 903 | 1.180 | 380 | 800 | 345 |
| 904 | 1.025 | 139 | 886 | 299 |
| 905 | 1.282 | 129 | 1.153 | 376 |
| **juntos** | **5.609** | **1.017** | **4.592** | **1.710** |

O bootstrap usou 105 blocos, um por dia de cada mundo, e 200 reamostras.

## 2. Resultados

**AP sem continuação, a métrica que decide:** C1 congelado contra o modelo do IBM.

| mundo | C1 congelado | modelo do IBM | diferença |
|---|---|---|---|
| 901 | 0,432 | 0,018 | +0,414 |
| 902 | 0,415 | 0,017 | +0,398 |
| 903 | 0,428 | 0,017 | +0,410 |
| 904 | 0,456 | 0,017 | +0,439 |
| 905 | 0,493 | 0,023 | +0,470 |
| **juntos** | **0,447** | **0,018** | **+0,429** |

**Intervalos de 95%,** por bootstrap pareado, nos cinco mundos juntos:
- C1 congelado: de 0,407 a 0,502;
- diferença para o modelo do IBM: de +0,388 a +0,483.

**Faixa entre sementes,** só para descrever: média das 5 sementes, com o mínimo e o máximo entre parênteses.

| mundo | C1 | R |
|---|---|---|
| 901 | 0,426 (0,408 a 0,435) | 0,361 (0,344 a 0,387) |
| 902 | 0,408 (0,394 a 0,418) | 0,341 (0,327 a 0,363) |
| 903 | 0,425 (0,408 a 0,435) | 0,365 (0,353 a 0,389) |
| 904 | 0,442 (0,415 a 0,456) | 0,362 (0,337 a 0,389) |
| 905 | 0,484 (0,466 a 0,493) | 0,419 (0,395 a 0,452) |
| **juntos** | **0,439 (0,420 a 0,447)** | **0,372 (0,353 a 0,398)** |

Nos cinco mundos juntos, o C1 congelado (semente 42) ficou no topo da faixa. A semente foi fixada no registro da
BR1, antes de qualquer resultado.

**Outros recortes da AP,** nos cinco mundos juntos:

| recorte | C1 congelado | C1, média das sementes | R, média das sementes | modelo do IBM |
|---|---|---|---|---|
| Inteira | 0,504 | 0,495 | 0,424 | 0,023 |
| Sem continuação e sem isoladas | 0,683 | 0,670 | 0,562 | 0,013 |
| Só isoladas | 0,0076 | 0,0075 | 0,0077 | 0,0061 |

**Baselines,** sem continuação: a prevalência é de 0,010, e a taxa por formato aprendida no treino do C1 dá AP de
0,018.

**No limiar de cada modelo,** nos cinco mundos juntos:

| modelo | limiar | alertas | precisão | recall | F1 | falsos alertas por 10 mil |
|---|---|---|---|---|---|---|
| C1 congelado | 0,2444 | 3.127 | 0,780 | 0,435 | 0,558 | 14,3 |
| C1 congelado, sem continuação | 0,2444 | 2.526 | 0,727 | 0,400 | 0,516 | 14,3 |
| Modelo do IBM | 0,0910 | 0 | (sem alerta) | 0 | 0 | 0 |

Os limiares dos modelos descritivos, escolhidos na validação de cada um, foram de 0,231 a 0,263 no C1 e de 0,126 a
0,170 na R.

**Nas primeiras transações do dia,** na média dos 105 dias (de cada mundo):

| primeiras | C1 congelado: precisão | C1 congelado: recall | modelo do IBM: precisão | modelo do IBM: recall |
|---|---|---|---|---|
| 50 | 0,548 | 0,499 | 0,031 | 0,030 |
| 100 | 0,324 | 0,580 | 0,028 | 0,054 |
| 500 | 0,079 | 0,717 | 0,027 | 0,256 |
| 1.000 | 0,046 | 0,844 | 0,024 | 0,456 |

**Recall no limiar do C1 congelado,** nos cinco mundos juntos. O modelo do IBM tem recall zero em todos os grupos.

| por tipologia | recall | por formato | recall |
|---|---|---|---|
| Camadas entre bancos | 0,988 | Espécie | 0,776 |
| Fracionamento em espécie | 0,810 | TED | 0,542 |
| Conta de passagem | 0,762 | Cartão | 0,469 |
| Valores redondos | 0,605 | PIX | 0,377 |
| Empresa de fachada | 0,569 | | |
| Renda incompatível | 0,461 | | |
| Transferência isolada | 0,004 | | |

Por início da tentativa, o recall é de 0,400 nas tentativas iniciadas no período medido e de 0,591 nas iniciadas
antes do dia 36.

## 3. Leitura pela regra do registro

**Item 1, decisão.** As três condições valem:

| condição | valor | passa |
|---|---|---|
| a. Diferença nos cinco mundos juntos maior que 0,056 | +0,429 | sim |
| b. Intervalo de 95% da diferença acima de zero | de +0,388 a +0,483 | sim |
| c. C1 maior que o modelo do IBM em cada mundo | nos cinco | sim |

**Item 2, número publicado.** O modelo brasileiro tem AP sem continuação de 0,447, com intervalo de 95% de 0,407 a
0,502 e faixa das 5 sementes de 0,420 a 0,447. A ressalva é "confirmação, mundos 901 a 905 do gerador 0.3.0,
consultados uma vez". O número fica 0,042 abaixo do medido no mundo 302 na BR1 (0,489).

**Item 3, ganho da BR1,** só para descrever. O critério de ganho da RN-M08-v2, com as 5 sementes, vale: o C1 passa a
R por +0,067, mais que a amplitude da R (0,046), com intervalo de +0,059 a +0,074. O ganho da BR1 se confirmou.

**Item 4, o que o painel faz hoje,** só para descrever. O modelo do IBM não dá nenhum alerta em nenhum dos cinco
mundos.

**Item 5, consequência.** A confirmação passa, e a etapa 4 pode seguir.

## 4. O que o resultado diz

- **O modelo brasileiro serve ao cenário para o qual foi feito, e o do IBM não serve a ele.** É o que o estudo dos
  dois cenários e a BR0 já mostravam, agora em mundos nunca consultados e com os artefatos que iriam para o painel.
- **Hoje o painel não dá nenhum alerta num arquivo brasileiro.** O modelo do IBM ordena um pouco melhor que a taxa
  por formato, mas nenhum score chega ao limiar dele. Isso repete o que o painel mostrou com a versão 0.1.0 do
  gerador.
- **O número de desenvolvimento era otimista.** Os 0,489 do mundo 302 estavam perto do topo da variação entre
  mundos. O número publicado deve ser o da confirmação, 0,447, com a faixa.
- **Treinar em mais mundos ajuda também fora do desenvolvimento.** O ganho do C1 sobre a R nos mundos novos (+0,067)
  ficou perto do da BR1 (+0,070).
- **O C1 continua sem alcançar as transferências isoladas.** Elas são 1.710 dos 5.609 positivos, e o recall nelas é
  quase zero, como na BR1. Sem as isoladas, a AP do C1 congelado sobe para 0,683.

## 5. Limites

- **Mesmo gerador.** Os mundos de confirmação vêm do mesmo gerador dos mundos de desenvolvimento. A confirmação não
  diz nada sobre dados reais (RN-C01).
- **O rótulo é a verdade do gerador,** inclusive nas tentativas que um banco não descobriria.
- **O C1 congelado ficou no topo da faixa das sementes nestes mundos.** O número publicado é o do artefato, e por
  isso sai com a faixa (de 0,420 a 0,447).
- **A margem de 0,056 ficou no lugar da amplitude da referência,** porque os dois modelos são artefatos de uma
  semente só. Com uma diferença de +0,429, essa escolha não muda a decisão.
- **A comparação no limiar não diz muito,** porque o modelo do IBM não dá alerta. A decisão é pela AP.
- **O regime do painel não foi medido.** O painel começa cada análise sem histórico (P6 da trilha), e aqui os dias
  36 a 56 têm o histórico desde o dia 1.
- **Os mundos 901 a 905 agora estão consultados.** Uma nova confirmação precisa de outros mundos, com registro
  próprio.

## 6. O que muda para as próximas etapas

1. **Etapa 4 da decisão 0004, distribuição.** O C1 congelado vai, sem novo treino, para a subpasta `brasil` de
   `modelos/`:
   - com os três arquivos no mesmo commit, gerados por `--preparar-distribuicao --cenario brasil` (RN-M11-v2);
   - com os números da seção 3, item 2, no README, no painel e na apresentação, com a ressalva;
   - como mudança que pede versão MAIOR, registrada em "Não lançado" no CHANGELOG. A versão é fechada quando a
     equipe pedir.
2. **As transferências isoladas** continuam pedindo atributos por conta ou por relação (R37, R39), com registro
   próprio.
3. **O regime do painel** (P6) continua por medir, no cenário brasileiro e no do IBM.

## 7. Arquivos e como repetir

| arquivo | o que é |
|---|---|
| [`CONFIRMACAO_BR_REGISTRO.md`](CONFIRMACAO_BR_REGISTRO.md) | Registro desta etapa, feito antes de gerar os mundos |
| [scripts/confirmacao_br.py](scripts/confirmacao_br.py) | Script da etapa |
| [`resultados/confirmacao_br.json`](resultados/confirmacao_br.json) | Todos os números deste relatório |
| `artefatos_ml/trilha_modelo/confirmacao_br/` | Os mundos 901 a 905 e os scores de todos os modelos, fora do Git |
| `artefatos_ml/trilha_modelo/br1/congelado/brasil/` | O C1 congelado, agora com a avaliação nos mundos 901 a 905 gravada pelo `avaliar --cenario brasil`, fora do Git |

```powershell
.venv\Scripts\python.exe pesquisa/trilha_modelo/scripts/confirmacao_br.py
```

O script roda uma vez só: ele se recusa a rodar se o resultado ou a pasta dos mundos 901 a 905 já existirem. Para
repetir a conta, é preciso apagar os dois. O gerador e o treino são determinísticos, e por isso a repetição dá os
mesmos números. Ela não conta como uma nova confirmação.
