# M0 · Retreino de referência no HI-Small: relatório

Resultado da etapa M0 da [trilha de melhoria do modelo](../../docs/projeto/TRILHA_DO_MODELO.md), lido pela regra
do [registro](M0_REGISTRO.md), que foi commitado em `c83390f` antes do treino. Os números vêm de
[`resultados/m0_referencia.json`](resultados/m0_referencia.json).

**Executado em 08/12/2026**, com início às 22:50 UTC e 6 minutos de duração. Ambiente: Python 3.15.2,
scikit-learn 1.9.1, numpy 2.5.4, pandas 3.1.0 e Windows 11. O registro não teve emenda: o SHA-256 dele no JSON
(`63c5ddc2…8fda89`) é o mesmo do commit.

## Resumo

- **Só o acaso do treino muda bastante o resultado.** Retreinada com o código de hoje e 5 sementes, a mesma
  configuração do modelo distribuído tem AP de validação entre 0,472 e 0,498 (média 0,487). A precisão no limiar
  escolhido vai de 0,567 a 0,649, e os alertas vão de 646 a 833 nos 2 dias.
- **Pela regra registrada, o modelo distribuído não é reproduzido.** A AP dele (0,4990) fica 0,0007 acima da maior
  AP das sementes. Ele usa a mesma semente que a melhor delas (42), e a diferença entre os dois cabe no acaso. O
  número publicado é o topo da faixa, e não o valor típico da configuração.
- **Sem a continuação de tentativas iniciadas no treino, a AP cai para menos da metade:** de 0,212 a 0,228 nas
  sementes e 0,232 no modelo distribuído. 420 dos 1.036 positivos da validação (41%) são continuação.
- **O que sobra é difícil.** Dos 616 positivos restantes, 379 (62%) não pertencem a nenhuma tipologia do arquivo de
  padrões, e o modelo acha de 2,6% a 3,7% deles. Fora do formato ACH, o recall é zero em todos os modelos.
- **Para as próximas etapas,** um candidato só conta como melhor se ganhar mais de 0,026 na AP de validação ou mais
  de 0,016 na AP sem continuação, que são as amplitudes entre sementes medidas aqui.

## 1. Conferências

| conferência | resultado |
|---|---|
| Linhas do arquivo | 5.078.345, como esperado |
| Treino (01 a 06/09/2022) | 3.248.921 transações e 2.530 positivos, como esperado |
| Validação (07 e 08/09/2022) | 965.524 transações e 1.036 positivos, como esperado |
| Teste e cauda | Descartados logo depois da leitura; nenhuma transação de 09/09/2022 em diante entrou em cálculo |
| SHA-256 das transações e dos padrões | Iguais aos do registro |
| Modelo distribuído | Versão `lavagem-20261102T083253Z`, mesmas colunas e mesmo câmbio do preparador dele |
| Atributos da validação | O preparador do modelo distribuído e o código atual dão os mesmos valores (maior diferença: 0,0) |
| AP do distribuído na validação | 0,4990, igual à registrada no treino de 02/11/2026 |
| Treino de cada semente | 651.808 linhas (todos os 2.530 positivos e 20% dos negativos), de 37 a 39 segundos |

## 2. Variação entre sementes

Todas as medidas são da validação. "Limiar" é o de máximo F1, escolhido na própria validação, como no protocolo
atual. Por isso precisão, recall e F1 saem otimistas. O intervalo de 95% é do bootstrap em blocos de 1 hora.

| modelo | AP | intervalo de 95% | AP sem continuação | limiar | precisão | recall | F1 | alertas |
|---|---|---|---|---|---|---|---|---|
| Distribuído | 0,4990 | 0,456 a 0,532 | 0,2321 | 0,0910 | 0,638 | 0,436 | 0,518 | 708 |
| Semente 42 | 0,4983 | 0,455 a 0,531 | 0,2280 | 0,0902 | 0,642 | 0,433 | 0,518 | 699 |
| Semente 7 | 0,4806 | 0,436 a 0,512 | 0,2118 | 0,0856 | 0,567 | 0,456 | 0,505 | 833 |
| Semente 1234 | 0,4719 | 0,428 a 0,507 | 0,2117 | 0,0960 | 0,649 | 0,404 | 0,498 | 646 |
| Semente 2026 | 0,4914 | 0,448 a 0,526 | 0,2147 | 0,0777 | 0,596 | 0,458 | 0,518 | 795 |
| Semente 31415 | 0,4918 | 0,450 a 0,525 | 0,2237 | 0,0909 | 0,639 | 0,437 | 0,519 | 709 |

**Resumo das 5 sementes:**

| métrica | média | mínimo | máximo | amplitude | desvio padrão |
|---|---|---|---|---|---|
| AP | 0,4868 | 0,4719 | 0,4983 | 0,0264 | 0,0105 |
| AP sem continuação | 0,2180 | 0,2117 | 0,2280 | 0,0164 | 0,0075 |
| Limiar de máximo F1 | 0,0881 | 0,0777 | 0,0960 | 0,0183 | 0,0069 |
| F1 máximo | 0,512 | 0,498 | 0,519 | 0,021 | 0,009 |
| Precisão no limiar | 0,619 | 0,567 | 0,649 | 0,082 | 0,036 |
| Recall no limiar | 0,438 | 0,404 | 0,458 | 0,053 | 0,021 |
| Alertas no limiar (2 dias) | 736 | 646 | 833 | 187 | 76 |

**Leitura:**
- A amplitude da AP entre sementes (0,026) é parecida com a metade da largura do intervalo de 95% de cada modelo
  (cerca de 0,04). A semente pesa quase tanto quanto a incerteza de medir em 2 dias.
- A precisão no limiar varia mais que a AP. Cada semente escolhe um limiar diferente (de 0,078 a 0,096), e o máximo
  F1 é plano: limiares bem diferentes dão quase o mesmo F1, com trocas grandes entre precisão e alertas. Uma
  precisão publicada com três casas, como 0,627, carrega de ±0,04 só pela semente.

## 3. Modelo distribuído contra as sementes

**Pela regra do registro (seção 5): não reproduzido.** A AP do distribuído (0,4990) fica fora do intervalo das
sementes (0,4719 a 0,4983), 0,0007 acima do máximo. Na AP sem continuação, ele também fica acima: 0,2321 contra o
máximo de 0,2280.

**A que se deve a diferença.** O registro pede que ela seja atribuída à correção do lote (P1) ou ao acaso, com o
bootstrap pareado como evidência.

| comparação, com bootstrap pareado | diferença de AP | intervalo de 95% |
|---|---|---|
| Média das 5 sementes menos o distribuído (previsto no registro) | −0,0124 | −0,0171 a −0,0082 |
| Semente 42 menos o distribuído (complementar) | −0,0008 | −0,0027 a +0,0011 |
| Semente 42 menos o distribuído, sem continuação (complementar) | −0,0044 | −0,0076 a −0,0010 |

As duas linhas "complementar" não estavam no registro. Foram calculadas depois, com as mesmas funções e as mesmas
reamostras do script, sobre os scores que ele gravou em `artefatos_ml/trilha_modelo/m0/scores_validacao.npz`.

- **O acaso explica quase tudo.** O distribuído foi treinado com a semente 42, a mesma configuração, o mesmo
  scikit-learn (1.9.1) e o mesmo numpy (2.5.4). O que muda é o cálculo em lote dos atributos do treino (P1) e o
  Python (3.14.0 em 02/11, 3.15.2 agora). A semente 42 retreinada difere do distribuído em 0,0007 de AP, com
  intervalo que inclui zero. A semente 42 foi a melhor das 5, e o distribuído herda essa sorte.
- **O efeito de P1 é pequeno, mas existe na métrica sem continuação.** Ali a semente 42 retreinada fica 0,004 abaixo
  do distribuído, com intervalo que não inclui zero. É um quarto da amplitude entre sementes (0,016), e por isso não
  muda nenhuma conclusão. Fica registrado que o retreino com o lote corrigido não melhora o modelo.
- **O distribuído está acima da média da configuração.** A diferença de 0,012 para a média das sementes é real
  (o intervalo não inclui zero), e vem da escolha da semente, e não de algo que a configuração garanta.

## 4. Separação por tentativa

A validação tem 1.036 positivos:

| grupo | positivos | parte | recall no limiar: sementes | recall: distribuído |
|---|---|---|---|---|
| Continuação de tentativa iniciada no treino | 420 | 41% | 0,664 a 0,740 | 0,712 |
| Tentativa iniciada na validação | 237 | 23% | 0,540 a 0,633 | 0,599 |
| Sem tipologia no arquivo de padrões | 379 | 37% | 0,026 a 0,037 | 0,029 |

- A continuação é a parte mais fácil: o recall nela é cerca de 0,1 maior que nas tentativas novas. É o efeito
  descrito em P3. Com ela na conta, a AP fica em mais que o dobro da AP sem ela.
- **A AP sem continuação (média 0,218) é a referência da trilha para as próximas etapas** (T3 e T8). No limiar de
  cada modelo, sem continuação, a precisão vai de 0,311 a 0,381, e o recall de 0,227 a 0,265.
- **Os positivos sem tipologia (P9) quase não geram alerta.** São 62% dos positivos que sobram sem a continuação.
  O recall de 0,026 a 0,037 confirma o 0,019 medido no teste em 02/11.

## 5. Métricas para quem investiga

**Primeiras transações do dia, por score.** Cada dia tem cerca de 480 mil transações; 497 positivos em 07/09 e 539
em 08/09.

| primeiras k do dia | precisão: sementes | precisão: distribuído |
|---|---|---|
| 50 | 0,96 a 1,00 | 0,98 e 1,00 |
| 100 | 0,92 a 0,96 | 0,96 e 0,96 |
| 500 | 0,48 a 0,53 | 0,49 e 0,51 |
| 1.000 | 0,29 a 0,32 | 0,29 e 0,31 |

As primeiras 100 transações do dia são quase todas lavagem em qualquer semente. A partir de 500, a precisão cai para
cerca de metade. Essas medidas incluem a continuação.

**Falsos alertas por 10 mil transações,** no limiar de cada modelo: de 2,35 a 3,74 nas sementes, e 2,65 no
distribuído.

**O limiar do distribuído (0,0910) aplicado às sementes:**

| modelo | precisão | recall | alertas |
|---|---|---|---|
| Semente 42 | 0,648 | 0,428 | 684 |
| Semente 7 | 0,596 | 0,431 | 750 |
| Semente 1234 | 0,600 | 0,417 | 720 |
| Semente 2026 | 0,703 | 0,391 | 576 |
| Semente 31415 | 0,638 | 0,434 | 705 |

O mesmo limiar dá de 576 a 750 alertas. O limiar é escolhido de novo para cada modelo, e não pode ser copiado de um
para outro (P8).

**Recall por formato de pagamento** (no limiar de cada modelo):

| formato | positivos | sementes | distribuído |
|---|---|---|---|
| ACH | 890 | 0,471 a 0,533 | 0,508 |
| Cheque | 59 | 0 | 0 |
| Credit Card | 50 | 0 | 0 |
| Cash | 25 | 0 | 0 |
| Bitcoin | 12 | 0 | 0 |

Os 146 positivos fora do ACH (14%) não recebem alerta em nenhum modelo. É o viés de formato de P10.

**Recall por tipologia** (no limiar de cada modelo; sementes com limiar mais baixo têm recall mais alto):

| tipologia | positivos | sementes | distribuído |
|---|---|---|---|
| STACK | 150 | 0,567 a 0,640 | 0,640 |
| SCATTER-GATHER | 134 | 0,754 a 0,813 | 0,813 |
| GATHER-SCATTER | 96 | 0,583 a 0,688 | 0,635 |
| CYCLE | 66 | 0,545 a 0,636 | 0,591 |
| FAN-OUT | 64 | 0,578 a 0,719 | 0,672 |
| FAN-IN | 60 | 0,633 a 0,800 | 0,700 |
| BIPARTITE | 49 | 0,612 a 0,776 | 0,633 |
| RANDOM | 38 | 0,553 a 0,632 | 0,526 |
| Sem tipologia | 379 | 0,026 a 0,037 | 0,029 |

Com 38 a 150 positivos por tipologia, diferenças de até 0,15 entre sementes são comuns. Não dá para dizer que uma
tipologia é mais fácil que outra quando as faixas se sobrepõem.

## 6. O que muda para as próximas etapas

1. **Critério de ganho.** Pela seção 5 do registro, a partir da M1 um candidato só conta como melhor se a diferença
   para a referência for maior que a amplitude entre sementes: **0,026 na AP de validação e 0,016 na AP sem
   continuação.** Para comparar média com média, o candidato também usa as mesmas 5 sementes, e a diferença vem com o
   bootstrap pareado.
2. **Referência da trilha (T8):** AP sem continuação de 0,218 (0,212 a 0,228) e AP de validação de 0,487 (0,472 a
   0,498), na média das 5 sementes da configuração atual.
3. **Números públicos.** A precisão e o recall do README são de uma semente só (a melhor das 5) e de um período
   consultado várias vezes (P2). Até a M6, eles devem vir com a faixa entre sementes ao lado.
4. **M1 é a próxima etapa.** A decisão do protocolo usa estes números como justificativa. A separação por tentativa
   está só no script desta etapa; o passo 3 da M0 na trilha previa levá-la para `src/treino/`, desligada por padrão.
   Isso fica para a M1, que é quando a separação vira regra.
5. **Onde há mais a ganhar:** nos positivos sem tipologia (37% dos positivos da validação, recall de 3%) e nos formatos fora do
   ACH (14%, recall zero). São as frentes da M4.

## 7. Limites

- **Dois dias de validação e 1.036 positivos.** O intervalo de cada AP tem cerca de 0,08 de largura.
- **Blocos de 1 hora.** As tentativas duram dias, e blocos de 1 hora podem subestimar a dependência entre
  transações. O intervalo real deve ser mais largo que o medido.
- **Cinco sementes.** A amplitude de 5 sementes subestima a de muitas. O critério de ganho é, portanto, um mínimo.
- **Um mundo simulado.** Tudo aqui é do HI-Small e não diz nada sobre outro mundo nem sobre dados reais (P4).
- **A configuração não foi escolhida de novo.** Ela foi escolhida em 02/11/2026, depois de consultar o teste (P2).
  A M0 mede só a variação do treino, e não a variação que viria de escolher a configuração outra vez.
- **Limiar escolhido na própria validação.** Precisão, recall e F1 no limiar são otimistas por construção, como o
  registro previa.

## 8. Arquivos e como repetir

| arquivo | o que é |
|---|---|
| [`M0_REGISTRO.md`](M0_REGISTRO.md) | Registro feito antes do treino |
| [scripts/m0_referencia.py](scripts/m0_referencia.py) | Script da etapa |
| [`resultados/m0_referencia.json`](resultados/m0_referencia.json) | Todos os números deste relatório, menos as linhas "complementar" da seção 3 |
| `artefatos_ml/trilha_modelo/m0/scores_validacao.npz` | Scores de validação dos 6 modelos, fora do Git (14 MB) |

```powershell
.venv\Scripts\python.exe pesquisa/trilha_modelo/scripts/m0_referencia.py --dados D:/RepositorioND/Datasets/HI-Small
```

Com o mesmo ambiente, o script deve dar os mesmos números: as sementes do treino e do bootstrap são fixas.
