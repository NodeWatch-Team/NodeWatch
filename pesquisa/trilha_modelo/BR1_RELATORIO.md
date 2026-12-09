# BR1, candidatos do modelo brasileiro no gerador 0.3.0: relatório

Resultado da etapa 1 da [decisão 0004](../../docs/decisoes/0004-um-modelo-por-cenario.md). A leitura segue o
[registro da BR1](BR1_REGISTRO.md), commitado em `68c9fb5` antes de qualquer treino. O script foi commitado em
`92068af`, também antes de rodar. Os números vêm de [`resultados/br1_candidatos.json`](resultados/br1_candidatos.json)
e de [`resultados/br1_congelamento.json`](resultados/br1_congelamento.json).

**Executado em 09/12/2026**, às 22:00 UTC, em 4 minutos, no commit `92068af`. O congelamento rodou logo depois, às
22:05 UTC. O ambiente foi o mesmo da BR0: Python 3.15.2, scikit-learn 1.9.1 e Windows 11.

## Resumo

- **O C1, com três mundos no treino, ganha da referência** e é o candidato brasileiro.
  - No mundo 301: AP sem continuação de 0,485 (de 0,461 a 0,496 nas 5 sementes), contra 0,415 da referência
    refeita. A diferença é de +0,070, maior que a amplitude da referência (0,051), com intervalo de 95% de +0,055 a
    +0,080.
  - No mundo 302, que não entrou no treino de nenhum modelo: 0,480 contra 0,418.
- **Os outros três candidatos não ganham.** Todos ficaram acima da referência em média, de +0,026 a +0,037. Nenhum
  passou de 0,474 nem da amplitude da referência.
- **A referência refeita pelo `src/treino/` confere com a BR0:** média de 0,415, contra 0,419, dentro da faixa das
  sementes da BR0.
- **As transferências isoladas continuam quase sem alerta** em todos os modelos: AP de 0,007 a 0,010.
- **O C1 foi congelado** pelo `src/treino/`, com a semente 42, como `lavagem-brasil-20261209T220530Z`. A AP dele no
  mundo 301 é a mesma que o script mediu, sem diferença. Ele vai para a confirmação única (etapa 3). O modelo
  distribuído não mudou.

## 1. Execução e conferências

| conferência | resultado |
|---|---|
| Versão do gerador | 0.3.0 |
| Mundos 301 e 302 | As mesmas transações da BR0 (SHA-256 da seção 2 do registro) |
| Colunas | G2 com 34, com `moeda_diferente` |
| Referência no código do treino | Média de 0,415, dentro da faixa da BR0 (de 0,389 a 0,445). Os candidatos foram treinados depois dessa conferência |

O SHA-256 da seção 2 é calculado como na BR0, sobre o CSV em memória, com fim de linha CRLF. O gerador grava o
arquivo com LF, e por isso o SHA-256 do arquivo é outro. Trocando LF por CRLF, o arquivo dá o SHA-256 da BR0. Os
metadados do modelo congelado citam o SHA-256 do arquivo.

| mundo | transações | treino: dias 1 a 35 (transações e lavagem) | dias 36 a 56 (transações e lavagem) | papel |
|---|---|---|---|---|
| 301 | 254.187 | 158.123 e 1.543 | 96.064 e 1.388 | Treino de todos os modelos e avaliação principal |
| 302 | 256.416 | 159.720 e 1.801 | 96.696 e 1.155 | Só avaliação |
| 303 | 256.017 | 158.650 e 1.839 | 97.367 e 1.364, só no limiar do C1 | Só treino do C1 |
| 304 | 255.791 | 159.443 e 1.680 | 96.348 e 1.181, só no limiar do C1 | Só treino do C1 |

**Positivos da avaliação,** iguais aos da BR0:

| mundo | positivos | continuação | sem continuação | transferências isoladas |
|---|---|---|---|---|
| 301 | 1.388 | 282 | 1.106 | 332 |
| 302 | 1.155 | 123 | 1.032 | 342 |

## 2. Resultados

**AP sem continuação**, a métrica principal: média das 5 sementes, com o mínimo e o máximo entre parênteses.

| modelo | mundo 301 | amplitude no 301 | mundo 302 |
|---|---|---|---|
| R, referência refeita | 0,415 (0,391 a 0,442) | 0,051 | 0,418 (0,400 a 0,440) |
| **C1**, três mundos | **0,485** (0,461 a 0,496) | 0,035 | **0,480** (0,465 a 0,489) |
| C2, folha menor | 0,441 (0,404 a 0,466) | 0,062 | 0,442 (0,401 a 0,467) |
| C3, boosting | 0,452 (0,414 a 0,491) | 0,077 | 0,451 (0,427 a 0,493) |
| C4, todos os negativos | 0,446 (0,424 a 0,467) | 0,043 | 0,447 (0,432 a 0,460) |
| Taxa da categoria (baseline) | 0,020 | — | 0,017 |
| Prevalência | 0,012 | — | 0,011 |

**Intervalo de 95% da média,** por bootstrap pareado, no mundo 301: de 0,334 a 0,554 na R e de 0,406 a 0,615 no C1.

**Outros recortes,** no mundo 301, na média das sementes:

| modelo | AP inteira | sem continuação e sem isoladas | só isoladas |
|---|---|---|---|
| R | 0,481 | 0,568 | 0,0075 |
| C1 | 0,550 | 0,668 | 0,0073 |
| C2 | 0,506 | 0,603 | 0,0076 |
| C3 | 0,536 | 0,612 | 0,0098 |
| C4 | 0,512 | 0,611 | 0,0075 |

**No limiar de cada modelo,** no mundo 301, do menor ao maior valor entre as sementes:

| modelo | limiar | alertas em 21 dias | precisão | recall |
|---|---|---|---|---|
| R | 0,126 a 0,170 | 610 a 965 | 0,664 a 0,823 | 0,359 a 0,462 |
| C1 | 0,231 a 0,263 | 719 a 806 | 0,816 a 0,840 | 0,425 a 0,474 |
| C2 | 0,253 a 0,324 | 596 a 812 | 0,742 a 0,831 | 0,349 a 0,445 |
| C3 | 0,721 a 0,873 | 694 a 874 | 0,703 a 0,810 | 0,378 a 0,452 |
| C4 | 0,156 a 0,181 | 727 a 805 | 0,766 a 0,792 | 0,401 a 0,453 |

- No mundo 302, o C1 deu de 613 a 689 alertas, com precisão de 0,784 a 0,824 e recall de 0,417 a 0,471. A R deu de
  496 a 897 alertas, com precisão de 0,590 a 0,790 e recall de 0,339 a 0,458.
- **Primeiras do dia,** no mundo 301:
  - nas 50 primeiras, precisão de 0,62 na R e de 0,68 a 0,69 no C1;
  - nas 100 primeiras, de 0,39 a 0,40 na R e de 0,42 a 0,43 no C1.

**Recall no limiar por tipologia,** no mundo 301:

| tipologia | positivos | R | C1 |
|---|---|---|---|
| Camadas entre bancos | 16 | 0,69 a 1,00 | 0,88 a 0,94 |
| Fracionamento em espécie | 121 | 0,74 a 0,88 | 0,84 a 0,90 |
| Conta de passagem | 106 | 0,66 a 0,75 | 0,67 a 0,74 |
| Empresa de fachada | 638 | 0,44 a 0,54 | 0,51 a 0,56 |
| Renda incompatível | 95 | 0,33 a 0,49 | 0,45 a 0,61 |
| Valores redondos | 80 | 0,17 a 0,59 | 0,41 a 0,66 |
| Transferência isolada | 332 | 0,003 | 0 a 0,003 |

**Custo,** na semente 42:

| modelo | tempo de treino | tamanho do modelo salvo |
|---|---|---|
| R | 1,5 s | 3,3 MB |
| C1 | 5,9 s | 9,0 MB |
| C2 | 1,7 s | 6,9 MB |
| C3 | 2,0 s | 1,1 MB |
| C4 | 4,0 s | 5,6 MB |

## 3. Leitura pela regra do registro

| item | o que diz a regra | resultado |
|---|---|---|
| 0. Conferência | Gerador 0.3.0, mundos 301 e 302 da BR0, G2 com 34 colunas, R dentro da faixa da BR0 | **Passou**. A R teve média de 0,415 |
| 1. Referência refeita | Média, amplitude e intervalo da R no mundo 301 | **0,415**, amplitude **0,051**, intervalo de 0,334 a 0,554 |
| 2. Ganho | As quatro condições, para cada candidato | **Só o C1 ganha** (tabela abaixo) |
| 3. Isoladas | Descritivo | Nenhum candidato as acha: AP de 0,0073 a 0,0098, contra 0,0075 da R |
| 4. Consequência | O vencedor é o candidato brasileiro | **C1** |

**As quatro condições,** com a AP sem continuação. A linha da decisão 0004 é 0,4743 (0,4185 mais 0,0558, os números
da BR0), e a amplitude da R é 0,051.

| candidato | média no 301 | a. acima de 0,474 | diferença para a R | b. maior que a amplitude da R | c. intervalo de 95% da diferença | d. diferença no 302 | ganha |
|---|---|---|---|---|---|---|---|
| C1 | 0,485 | sim | +0,070 | sim | +0,055 a +0,080 | +0,062 | **sim** |
| C2 | 0,441 | não | +0,026 | não | +0,009 a +0,070 | +0,023 | não |
| C3 | 0,452 | não | +0,037 | não | −0,014 a +0,104 | +0,032 | não |
| C4 | 0,446 | não | +0,030 | não | +0,025 a +0,036 | +0,028 | não |

## 4. Congelamento (seção 7 do registro)

| item | valor |
|---|---|
| Comando | `br1_candidatos.py --congelar`, que roda `python -m src.treino.cli treinar --cenario brasil` |
| Treino | Mundos 301, 303 e 304, dias 1 a 35 de cada; 20% dos negativos, com peso 5; grade `referencia`; semente 42 |
| Versão | `lavagem-brasil-20261209T220530Z` |
| SHA-256 do `modelo_unificado.joblib` | `7555cf273a39f17abff83c20760246cb9ecff1e11ad8e26fec794a2241a28c0b` |
| Limiar | 0,2444, o de máximo F1 na validação dos três mundos (dias 36 a 56) |
| Conferência | AP sem continuação de 0,4937 no mundo 301, igual à da semente 42 do C1 no script (diferença 0) |
| Pasta | `artefatos_ml/trilha_modelo/br1/congelado/brasil/`, fora do Git e fora do alcance do painel |

O modelo não foi para `modelos/`. Isso só acontece na etapa 4 da decisão 0004, se a confirmação passar.

Os arquivos fora do Git podem se perder. Rodar o script de novo e depois `--congelar` dá um modelo com as mesmas
previsões, porque o treino é determinístico, mas com outra versão e outro SHA-256. O registro da etapa 3 cita o
modelo que for medido.

## 5. O que o resultado diz

- **Mais dados ajudaram mais do que qualquer mudança de configuração.** Com três vezes mais tentativas no treino, a
  AP sem continuação subiu 0,070 no mundo 301 e 0,062 no mundo 302. A variação entre sementes também caiu: a
  amplitude foi de 0,051 para 0,035. O ganho no mundo 302, que nenhum modelo viu no treino, mostra que o C1 não
  aprendeu só o mundo 301.
- **As mudanças de configuração ganharam pouco.**
  - O C4 (todos os negativos) ganhou de forma consistente, com intervalo de +0,025 a +0,036, mas menos que a
    amplitude da R.
  - O C2 (folha menor) e o C3 (boosting) variaram mais entre sementes. No C3, o intervalo da diferença passa por zero.
- **O C1 melhora o recall de quase todas as tipologias estruturadas,** cada modelo no próprio limiar. Na média das
  sementes, os maiores ganhos são em renda incompatível (de 0,40 para 0,56) e em valores redondos (de 0,41 para
  0,55). Conta de passagem fica igual, em 0,71.
- **As transferências isoladas continuam fora do alcance** de um modelo por transação: nenhum dos cinco modelos as
  acha. Os itens R37 e R39 do ROADMAP tratam disso.
- **O custo cresce, mas pouco:** o C1 treina em 6 s e o modelo salvo tem 9 MB, contra 3,3 MB da referência. O painel
  carrega o modelo uma vez por processo.

## 6. Limites

- **O mundo brasileiro é nosso.** Os números medem o quanto as regras do gerador 0.3.0 são aprendíveis, e não o
  desempenho em dados reais (RN-C01). Mais mundos do mesmo gerador ensinam melhor as regras desse gerador. A
  confirmação nos mundos 901 a 905 usa o mesmo gerador, e por isso também não responde a essa pergunta.
- **Limiar escolhido na validação, que inclui os dias 36 a 56 do mundo 301.** Precisão, recall e alertas no mundo
  301 são otimistas por construção, em todos os modelos. A AP não depende do limiar.
- **A referência refeita não repete a BR0 semente a semente.** As diferenças vão de −0,019 a +0,022, e a média caiu
  0,003. Há duas causas possíveis, que esta etapa não separa:
  - a leitura pelo `src/treino/mundos.py` ordena as linhas pelo tempo, o que muda a subamostra de negativos;
  - o `z_valor_origem` muda um pouco com o real como moeda base.

  A média ficou dentro da faixa, como o item 0 pedia.
- **O mundo 301 está no treino de todos os modelos,** inclusive no do C1. A conferência fora do treino é o mundo
  302.
- **Quatro candidatos.** Com mais candidatos, fica mais fácil um ganhar por acaso. As quatro condições e o tamanho do
  ganho do C1 deixam pouca margem para isso. Quem decide a troca é a confirmação única da etapa 3.
- **O rótulo é a verdade do gerador,** inclusive nas tentativas que um banco não descobriria.
- **O registro de uso atrasou.** A linha da BR1 na tabela de uso da trilha entrou junto com este relatório, depois
  da leitura do resultado. A RN-M12 pede que ela entre antes. A consulta foi uma só, como registrada. A confirmação
  já põe a linha dela no commit do registro.

## 7. O que muda para as próximas etapas

1. **Etapa 3 da decisão 0004, confirmação única.** O C1 congelado é medido uma vez nos mundos 901 a 905 do gerador
   0.3.0, junto com o modelo do IBM. Antes, um registro próprio precisa ser commitado com:
   - a versão e o SHA-256 do modelo congelado;
   - os parâmetros dos mundos;
   - o critério: no mínimo, ganhar do modelo do IBM pelo critério de ganho (decisão 0004, item 4);
   - como ler o resultado.

   Os mundos 901 a 905 só são gerados depois desse commit.
2. **Combinar o C1 com o C4 ou com o C3** seria outro candidato, com registro próprio (seção 6 do registro). Isso
   não é necessário antes da etapa 3.
3. **As transferências isoladas** pedem atributos por conta ou por relação (R37, R39), não outra configuração.

## 8. Arquivos e como repetir

| arquivo | o que é |
|---|---|
| [`BR1_REGISTRO.md`](BR1_REGISTRO.md) | Registro desta etapa, feito antes do treino |
| [scripts/br1_candidatos.py](scripts/br1_candidatos.py) | Script da etapa e do congelamento |
| [`resultados/br1_candidatos.json`](resultados/br1_candidatos.json) | Todos os números das seções 1 a 3 |
| [`resultados/br1_congelamento.json`](resultados/br1_congelamento.json) | Os números da seção 4 |
| `artefatos_ml/trilha_modelo/br1/` | Mundos gravados, scores de avaliação dos 25 modelos e o modelo congelado, fora do Git |

```powershell
.venv\Scripts\python.exe pesquisa/trilha_modelo/scripts/br1_candidatos.py
.venv\Scripts\python.exe pesquisa/trilha_modelo/scripts/br1_candidatos.py --congelar
```

O script só roda com o gerador 0.3.0 e não lê nenhum dado do IBM. O treino é determinístico: o modelo congelado
repetiu a AP da semente 42 sem diferença.
