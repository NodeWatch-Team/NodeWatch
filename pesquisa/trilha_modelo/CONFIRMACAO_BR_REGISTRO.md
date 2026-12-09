# Confirmação única do modelo brasileiro: registro

Registro da etapa 3 da [decisão 0004](../../docs/decisoes/0004-um-modelo-por-cenario.md). A etapa mede uma vez, nos
mundos de confirmação 901 a 905 do gerador 0.3.0, o candidato brasileiro congelado na [BR1](BR1_RELATORIO.md) (C1) e
o modelo do IBM distribuído. O resultado decide se o C1 pode ser distribuído, na etapa 4.

Foi escrito e commitado **antes** de gerar os mundos 901 a 905, como pede a RN-M12
([decisão 0003](../../docs/decisoes/0003-protocolo-de-treino-e-avaliacao.md)). Mudança depois do commit entra como
emenda datada na seção 8, antes de rodar o que ela muda.

**Registrado em 09/12/2026.** É pesquisa de classe B: não muda regra nem o modelo distribuído. Se a confirmação
passar, a distribuição é a etapa 4 da decisão 0004, com commit próprio. Faz parte do item R40 do
[ROADMAP](../../docs/projeto/ROADMAP.md).

## 1. Perguntas

1. **Decisão.** O C1 congelado ganha do modelo do IBM nos mundos de confirmação? É a condição mínima da decisão 0004
   (item 4) para distribuir o modelo brasileiro.
2. **Número publicado.** Quanto vale o C1 em mundos nunca consultados? Se ele for distribuído, é esse o número que o
   modelo brasileiro leva para o README, o painel e a apresentação (RN-M09-v2).
3. **Ganho da BR1 fora do desenvolvimento,** só descritivo: o treino em três mundos continua acima da referência
   treinada num mundo só?

## 2. Dados

| conjunto | papel nesta etapa | período medido |
|---|---|---|
| Gerador 0.3.0, mundos 901, 902, 903, 904 e 905 | Confirmação única | Dias 36 a 56 de cada mundo (07 a 27/07/2025), com o histórico desde o dia 1 |
| Gerador 0.3.0, mundos 301, 303 e 304, gravados na BR1 | Só treino dos modelos descritivos da seção 3 | Dias 1 a 35 |
| Gerador 0.3.0, mundo 302, gravado na BR1 e já consultado | Só a conferência do item 0.6 | Dias 36 a 56 |

**Parâmetros dos mundos 901 a 905:** os mesmos da BR0 e da BR1, isto é, os padrões do
[gerador](../gerador_brasil/README.md), menos `dias = 56` e `tentativas = 80`.

**Por que os dias 36 a 56:**
- é o período medido no desenvolvimento;
- é também o que o `avaliar --cenario brasil` mede, porque começa no dia de corte do treino do modelo;
- os 35 primeiros dias dão o histórico das contas;
- as tentativas iniciadas antes do dia 36 saem da métrica principal, como na BR1.

**Os mundos 901 a 905 nunca foram gerados:**
- nenhuma linha do registro de uso da trilha os cita;
- o `src/treino/` recusa treinar com eles;
- o script para se a pasta deles já existir.

Eles só são gerados depois das conferências do item 0 da seção 5, e o SHA-256 de cada um vai para o resultado.

**Registro de uso:** a linha desta consulta entra na tabela de uso da [trilha](../../docs/projeto/TRILHA_DO_MODELO.md)
no mesmo commit deste registro, antes de qualquer resultado (RN-M12, item 2).

**Nenhum dado do IBM AML é lido.** O modelo do IBM só pontua os mundos brasileiros.

## 3. Modelos

| modelo | papel | de onde vem |
|---|---|---|
| **C1 congelado** | Decide | O artefato da BR1, sem novo treino: `lavagem-brasil-20261209T220530Z`, semente 42, SHA-256 `7555cf273a39f17abff83c20760246cb9ecff1e11ad8e26fec794a2241a28c0b`, em `artefatos_ml/trilha_modelo/br1/congelado/brasil/` |
| **Modelo do IBM** | Comparação que decide | O modelo distribuído, `lavagem-20261102T083253Z`, com 49 atributos e limiar 0,0910. É instalado de `modelos/` e conferido pelo provisionamento (RN-M06), com SHA-256 `f4f61451911217ee554eec7ad96a08d79554e9ccf10212cd5c40e35a67c1c5fc`. É o modelo que o painel usa hoje para um arquivo brasileiro |
| C1 nas sementes 7, 1234, 2026 e 31415 | Descritivo: faixa entre sementes | Treinados pelo script da BR1, com a mesma receita, antes de gerar os mundos 901 a 905 |
| R nas 5 sementes | Descritivo: pergunta 3 | Idem |

- A faixa entre sementes do C1 junta o artefato congelado, na semente 42, com os outros quatro.
- Cada modelo usa o próprio preparador e o próprio limiar:
  - C1 congelado: 0,2444;
  - modelo do IBM: 0,0910, que vira o score 701;
  - modelos descritivos: o máximo F1 na validação deles, como na BR1.
- O modelo do IBM trata PIX, TED, boleto, cartão e espécie como formatos fora do treino, como faz o painel
  (RN-D05). Os valores em real são convertidos para dólar com o câmbio do treino dele.

## 4. Métricas

**População principal:** os cinco mundos juntos, nos dias 36 a 56. Cada mundo também é medido sozinho, só para
descrever.

**Para cada modelo** (RN-M09-v2), nos cinco mundos juntos e em cada mundo:
- **Principal:** AP sem a continuação de tentativas iniciadas antes do dia 36.
- AP inteira.
- AP sem continuação e sem as transferências isoladas, e AP só das isoladas, como na BR1.
- No limiar: precisão, recall, F1, alertas e falsos alertas por 10 mil transações.
- Precisão e recall nas 50, 100, 500 e 1.000 primeiras transações do dia, na média dos dias.
- Recall no limiar por formato, por tipologia (as transferências isoladas são os positivos sem tipologia) e por
  início da tentativa.

**Baselines:** prevalência e taxa por formato aprendida no treino do C1.

**Faixa entre sementes:** média, mínimo e máximo do C1 e da R nas 5 sementes.

**Intervalos:** bootstrap pareado, com todos os modelos na mesma reamostra:
- 200 reamostras, com semente 2026;
- blocos de 1 dia **em cada mundo**: 105 blocos, de 5 mundos com 21 dias. Os cinco mundos têm as mesmas datas, e
  por isso um bloco não pode juntar o mesmo dia de mundos diferentes.

**Conferência cruzada:** o script roda `python -m src.treino.cli avaliar --cenario brasil` na pasta do C1 congelado,
com os mundos 901 a 905. É a mesma consulta, com o mesmo modelo, e grava as métricas que o painel mostra se o modelo
for distribuído. A AP de cada mundo precisa ser a do script, com diferença menor que 0,001.

## 5. Como ler o resultado (definido antes)

**0. Conferências, antes de gerar os mundos 901 a 905.** O script para sem gerar os mundos se algo falhar:
1. o gerador instalado é o 0.3.0;
2. este registro está commitado, sem mudança local;
3. o resultado desta etapa ainda não existe, e a pasta dos mundos 901 a 905 também não;
4. o C1 congelado tem a versão e o SHA-256 da seção 3, e os mundos 301, 303 e 304 têm o SHA-256 citado nos
   metadados dele;
5. o modelo do IBM passa na conferência do provisionamento e tem a versão e o SHA-256 da seção 3;
6. o C1 treinado de novo pelo script na semente 42 dá, no mundo 302, a mesma AP sem continuação do C1 congelado, com
   diferença menor que 0,001. Isso confere que os modelos descritivos saem da mesma receita.

**1. Decisão.** A confirmação passa se valerem as três condições, todas com a AP sem continuação do C1 congelado e
do modelo do IBM:
- **a.** Nos cinco mundos juntos, a AP do C1 menos a do modelo do IBM passa de **0,056**.
- **b.** O intervalo de 95% do bootstrap pareado dessa diferença fica acima de zero.
- **c.** Em cada um dos cinco mundos, a AP do C1 é maior que a do modelo do IBM.

As condições a e b são o critério de ganho da RN-M08-v2 aplicado a dois artefatos congelados. Cada um deles é uma
semente só, e o modelo do IBM nunca foi medido com 5 sementes nos mundos brasileiros. Por isso, a margem é a maior
amplitude entre sementes medida no cenário brasileiro do gerador 0.3.0: 0,056, a da referência da BR0. Ela fica no
lugar da amplitude da referência.

**2. Número publicado.** A AP sem continuação do C1 congelado nos cinco mundos juntos é o número do modelo brasileiro.
Ele sai com:
- o intervalo de 95%;
- a faixa das 5 sementes;
- a ressalva "confirmação, mundos 901 a 905 do gerador 0.3.0, consultados uma vez".

Descritivo: a diferença para a AP do C1 da semente 42 no mundo 302 na BR1, que foi de 0,489. O C1 congelado dá as
mesmas previsões desse modelo.

**3. Ganho da BR1,** só descritivo. É o critério de ganho da RN-M08-v2 aplicado ao C1 contra a R, com as 5 sementes
de cada, nos cinco mundos juntos. O resultado não muda a decisão do item 1, porque a R não é candidata. Se o C1 não
ganhar da R aqui, o relatório diz que o ganho da BR1 não se confirmou.

**4. O que o painel faz hoje,** só descritivo: alertas, precisão e recall do modelo do IBM no limiar dele, nos cinco
mundos.

**5. Consequência.**
- **Se a confirmação passa,** a etapa 4 pode seguir:
  - o C1 congelado, sem novo treino, vai para a subpasta `brasil` de `modelos/`, com os três arquivos no mesmo
    commit, gerados por `--preparar-distribuicao --cenario brasil` (RN-M11-v2);
  - o sistema ganha uma versão MAIOR;
  - os números publicados do modelo brasileiro são os do item 2.
- **Se não passa,** o C1 não é distribuído, e `modelos/` continua só com o modelo do IBM. Os mundos 901 a 905 passam
  a ser consultados e só servem para descrever. Uma nova confirmação precisa de outros mundos, com registro próprio.
- Em qualquer caso, nada muda em `modelos/` nesta etapa.

## 6. O que esta etapa não faz

- Não treina nenhum modelo nos mundos 901 a 905, e nenhum modelo é escolhido depois de vê-los.
- Não muda o C1 congelado nem o modelo do IBM.
- Não distribui o modelo brasileiro. Isso é a etapa 4.
- Não lê nenhum conjunto do IBM AML.
- Não mede o regime do painel, que começa cada análise sem histórico (P6 da trilha).
- Não diz nada sobre dados reais (RN-C01). Os mundos de confirmação são do mesmo gerador dos mundos de
  desenvolvimento.

## 7. Parada

- A etapa roda uma vez. O script se recusa a rodar se o resultado já existir.
- O script desta etapa é commitado antes de rodar, como na BR1.
- Se uma conferência do item 0 falhar, o script para antes de gerar os mundos 901 a 905, e a falha é registrada
  como emenda.
- Se o script falhar depois de gerar os mundos e antes de gravar o resultado:
  - a falha é registrada em emenda, com o que foi visto até ali;
  - uma nova execução só acontece depois dessa emenda;
  - o relatório diz que houve duas execuções.
- Erro de código corrigido depois do commit deste registro é anotado na seção 8, com o commit da correção, antes de
  rodar.

**Arquivos previstos:**
- o script `confirmacao_br.py`, na pasta de scripts desta pesquisa;
- o resultado `resultados/confirmacao_br.json`;
- os mundos 901 a 905, os scores e os modelos descritivos, em `artefatos_ml/trilha_modelo/confirmacao_br/`, fora do
  Git;
- o relatório `CONFIRMACAO_BR_RELATORIO.md`.

## 8. Emendas e correções

Nenhuma até agora.
