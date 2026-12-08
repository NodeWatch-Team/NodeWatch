# M0 · Retreino de referência no HI-Small: registro

Registro da etapa M0 da [trilha de melhoria do modelo](../../docs/projeto/TRILHA_DO_MODELO.md), escrito e commitado
**antes** de qualquer treino desta etapa (princípio T1). Mudança depois do commit entra como emenda datada, no fim
deste arquivo, antes de rodar o que ela muda.

**Registrado em 08/12/2026.** Item R34 do [ROADMAP](../../docs/projeto/ROADMAP.md). Classe B: não muda regra nem o
modelo distribuído.

## 1. Pergunta

Retreinado com o código atual (cálculo em lote corrigido em 09/11/2026), quanto vale e **quanto varia só pelo
acaso do treino** o modelo de lavagem com a mesma configuração do modelo distribuído, medindo só na validação?

## 2. Dados

Arquivos em `D:\RepositorioND\Datasets\HI-Small\`, fora do repositório:

| arquivo | bytes | SHA-256 |
|---|---|---|
| `Dataset/HI-Small_Trans.csv` | 475.664.283 | `b19d39f515523373f991b689c07e11e7b0b95c17a2c27a87d91584ae16c5b040` |
| `Contas/HI-Small_accounts.csv` | 34.053.187 | `786808526e33cfc441212dd6fccda7edfc24172149bed59c6ef59b186836b014` |
| `Rotulos/HI-Small_Patterns.txt` | 323.844 | `2c546b5ce6009e73851f0139af053cf845f08bf92f3bc82fe1eb937dec2ef39b` |

O SHA-256 das contas e dos padrões é igual ao do [`docs/ml/README.md`](../../docs/ml/README.md). O das transações
não é comparável, porque o registrado lá é o do `.zip` e aqui o CSV está descompactado. Por isso o script confere as
contagens antes de treinar e para se alguma não bater:

| conferência | esperado |
|---|---|
| Linhas do arquivo | 5.078.345 |
| Treino (01 a 06/09/2022): transações e positivos | 3.248.921 e 2.530 |
| Validação (07 e 08/09/2022): transações e positivos | 965.524 e 1.036 |

**Teste e cauda não entram.** Logo depois da leitura, o script descarta toda transação a partir de 09/09/2022, antes
de calcular qualquer coisa. Como os atributos só olham o passado (RN-M03), isso não muda nenhum atributo do treino
nem da validação.

## 3. O que roda

| item | valor |
|---|---|
| Configuração | Random Forest, `n_estimators=100`, `min_samples_leaf=50`, `max_samples=0.5`, `max_features="sqrt"`: a mesma do modelo distribuído |
| Amostragem | Todos os positivos do treino e 20% dos negativos, com peso 5 (igual ao treino distribuído) |
| Sementes | 42, 7, 1234, 2026 e 31415. Cada semente controla a amostra de negativos e a floresta |
| Atributos | Os 49 atuais, calculados uma vez para treino e validação com o preparador ajustado no treino |
| Referência | O modelo distribuído (`lavagem-20261102T083253Z`), aplicado à mesma validação com o próprio preparador e o código atual |

## 4. Métricas, todas na validação

- **Principal:** average precision (AP) na validação **sem a continuação** de tentativas de lavagem iniciadas no
  treino (princípio T3, como a Emenda 1 do HI-Large).
- AP na validação completa.
- No limiar de máximo F1 escolhido na própria validação, como no protocolo atual: limiar, precisão, recall, F1,
  alertas e falsos alertas por 10 mil transações. É otimista por construção, e serve para comparar com o modelo
  distribuído, que foi escolhido do mesmo jeito.
- No limiar do modelo distribuído (0,0910): as mesmas medidas.
- Por dia: precisão e recall nas 50, 100, 500 e 1.000 primeiras transações por score.
- Recall no limiar de máximo F1 por formato de pagamento, por tipologia, nos positivos sem padrão e por início da
  tentativa (no treino ou na validação).
- Intervalo de 95% da AP por bootstrap em blocos de 1 hora (48 blocos, 200 reamostras, as mesmas para todos os
  modelos). Blocos de dia não servem: a validação tem só 2 dias.

## 5. Como ler o resultado (definido antes)

- **Variação entre sementes** de cada métrica: mínimo, máximo e amplitude (máximo menos mínimo) nas 5 sementes.
- O modelo distribuído **é reproduzido** se a AP dele na validação ficar dentro do intervalo entre o mínimo e o
  máximo das 5 sementes. Se ficar fora, a diferença é registrada e atribuída à correção do lote (P1) ou ao acaso,
  com o bootstrap pareado como evidência.
- A partir da M1, uma diferença entre candidatos só conta como ganho se for maior que a amplitude entre sementes
  medida aqui.
- Nenhum resultado desta etapa troca o modelo distribuído (RN-M11).

## 6. O que esta etapa não faz

- Não calcula atributos nem métricas do teste (09 e 10/09/2022) nem da cauda.
- Não abre o LI-Small, o HI-Medium nem o LI-Medium.
- Não grava em `modelos/` nem em `artefatos_ml/modelo_unificado.joblib`. Os intermediários vão para
  `artefatos_ml/trilha_modelo/m0/`, que o Git ignora; o resultado pequeno vai para `resultados/m0_referencia.json`,
  nesta pasta.

## 7. Parada

Roda uma vez, com as 5 sementes. Se uma conferência da seção 2 falhar, o script para sem treinar, e a falha é
registrada aqui como emenda. Erro de código corrigido depois do commit deste registro é anotado na seção 8, com o
commit da correção, antes de rodar de novo.

## 8. Emendas e correções

Nenhuma até agora.
