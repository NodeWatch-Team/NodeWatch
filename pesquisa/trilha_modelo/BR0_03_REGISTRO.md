# BR0 no gerador 0.3.0: registro

Registro da segunda rodada da BR0, a referência do modelo brasileiro, agora no gerador 0.3.0. **Tudo segue o
[registro da BR0](BR0_REGISTRO.md)**, menos o que esta página diz. Foi escrito e commitado **antes** de qualquer
treino desta rodada, como pede a RN-M12 ([decisão 0003](../../docs/decisoes/0003-protocolo-de-treino-e-avaliacao.md)).
Mudança depois do commit entra como emenda datada na seção 6, antes de rodar o que ela muda.

**Registrado em 09/12/2026.** É pesquisa de classe B: não muda regra, atributo nem o modelo distribuído. Pré-requisito
do item R40 do [ROADMAP](../../docs/projeto/ROADMAP.md).

## 1. Por que repetir

A [primeira rodada](BR0_RELATORIO.md), no gerador 0.2.0, deu uma referência de 0,556. A análise complementar dela
mostrou que as transferências isoladas de pessoa física eram fáceis de achar: valor alto demais e TED, que pessoa
física quase não faz. Por isso, aquela referência tende a ser otimista. A versão 0.3.0 do gerador muda só isso: a
transferência isolada copia o formato e o valor de uma transferência normal da própria conta de origem. Com a mesma
semente, a 0.3.0 gera outro mundo, e a referência precisa ser medida de novo.

## 2. O que muda em relação ao registro da BR0

| item | primeira rodada (0.2.0) | esta rodada (0.3.0) |
|---|---|---|
| Gerador | 0.2.0 | 0.3.0 |
| Mundo de treino e avaliação | 201 | **301** |
| Outro mundo | 202 | **302** |
| Mundos reservados para confirmação | 901 a 905 da 0.2.0 | **901 a 905 da 0.3.0**, não gerados |
| Leitura | itens 0 a 5 | itens 0 a 4, **o item novo 2b** e a consequência da seção 3 |
| Resultado | `resultados/br0_referencia.json` | `resultados/br0_03_referencia.json` |

**O que não muda:**
- o HI-Small, só com o treino, com a conferência do SHA-256 e das contagens;
- os parâmetros dos mundos: os padrões, com `dias = 56` e `tentativas = 80` (`fracao_isolada = 0,3`);
- a representação G2 com 34 colunas e o câmbio do treino do HI-Small;
- os modelos BR-G2 e IBM-G2, a configuração e as 5 sementes;
- o limiar, as métricas, o bootstrap e o limite de 0,90 do item 2.

## 3. Leitura (definida antes)

Os itens 0 a 4 são os do registro da BR0, com o mundo 301 no lugar do 201 e o 302 no lugar do 202. O item 0 confere
que o gerador instalado é o 0.3.0.

**2b. Isoladas difíceis** (novo). Se a média da AP só das isoladas do BR-G2 no mundo 301 passar de **0,10**, a
correção da 0.3.0 não bastou.
- Na 0.2.0, essa AP foi de 0,372.
- Nas linhas sem continuação, as isoladas são cerca de 0,35% das transações. Uma AP de 0,10 é perto de 30 vezes isso.
- O limite deixa espaço para algum sinal da conta: metade das isoladas sai de contas que participaram de uma
  tentativa estruturada, e o histórico dessas contas pode ser diferente.

**Consequência** (substitui o item 5 do registro da BR0):
- Se o item 2 der negativo, o 2b der negativo e o 3 der positivo, o BR-G2 na 0.3.0 passa a ser a referência do
  cenário brasileiro, no lugar da referência da 0.2.0. A decisão do R40 pode ser escrita.
- Se o item 2 ou o 2b der positivo, o gerador precisa de uma versão 0.4.0 antes do R40.
- Se o item 3 der negativo, o R40 espera até a diferença ser explicada.
- Em todos os casos, nada troca o modelo distribuído (RN-M11).

**Comparação com a 0.2.0,** só descritiva: referência, AP das isoladas, recall das isoladas no limiar e queda em
outro mundo, lado a lado.

## 4. O que esta rodada não faz

O mesmo da seção 7 do registro da BR0. Além disso, o gerador não muda depois do commit deste registro.

## 5. Parada

A da seção 8 do registro da BR0.

## 6. Emendas e correções

Nenhuma até agora.
