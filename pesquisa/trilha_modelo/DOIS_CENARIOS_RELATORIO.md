# Estudo dos dois cenários: relatório

Resultado do estudo que pergunta se um mesmo modelo pode servir ao cenário estrangeiro (IBM AML) e ao brasileiro
(gerador próprio). A leitura segue a regra do [registro](DOIS_CENARIOS_REGISTRO.md), commitado em `8f839b2` antes do
treino. Os números vêm de [`resultados/dois_cenarios.json`](resultados/dois_cenarios.json).

**Executado em 09/12/2026.** Esta é a segunda execução: começou às 16:18 UTC, levou 35 minutos e usou o commit
`7e50fde`. A primeira tinha um defeito de código, registrado na Emenda 1 do registro. Ambiente: Python 3.15.2,
scikit-learn 1.9.1, numpy 2.5.4 e pandas 3.1.0, no Windows 11.

## Resumo

- **O modelo de um cenário não serve ao outro, nos dois sentidos.**
  - O modelo do IBM, nos dados brasileiros, tem AP sem continuação de 0,018; o modelo brasileiro tem 0,575.
  - O modelo brasileiro, no HI-Small, tem 0,0015; o do IBM tem 0,228.
  - Na prática, o modelo do IBM sem moeda (IBM-G2) daria de 15 mil a 28 mil alertas em 21 dias, de 16% a 29% de
    todas as transações do mundo brasileiro, com precisão de 1% a 2%.
- **O modelo treinado com os dois cenários juntos não serve aos dois.** No IBM, ele cai para 0,052. No Brasil, porém,
  foi melhor que o modelo só brasileiro: 0,684 contra 0,575 no mundo 101, e 0,675 contra 0,477 no mundo 102.
- **Tirar a identidade da moeda não custa no IBM.** Sem as 15 colunas de moeda, a AP sem continuação ficou em 0,228; com
  elas, 0,222. A diferença fica dentro da variação entre sementes. A representação por categoria e sem moeda (G2)
  serve como forma comum dos atributos.
- **Mesmo dentro do IBM, outro mundo derruba o modelo.** No LI-Small, a AP sem continuação do modelo do IBM cai de 0,228
  para 0,046. Entre os dois mundos brasileiros, a queda é menor: de 0,575 para 0,477.
- **Pela regra registrada, o caminho é um modelo por cenário.** Nenhum resultado troca o modelo distribuído.

## 1. Execução e conferências

| conferência | resultado |
|---|---|
| SHA-256 do HI-Small e do LI-Small | Iguais aos do registro |
| HI-Small | 5.078.345 linhas; treino com 3.248.921 transações e 2.530 positivos; validação com 965.524 e 1.036, como na M0 |
| LI-Small | 6.924.049 linhas; de 01 a 06/09: 4.432.934 transações e 1.993 positivos; 07 e 08/09: 1.316.442 e 770 |
| Teste e cauda | Descartados logo depois da leitura, nos dois arquivos |
| Mundo 101 | 254.913 transações; treino com 158.508 e 1.196 de lavagem; avaliação com 96.405 e 834 |
| Mundo 102 | 254.299 transações; dias 1 a 35 com 158.438 e 1.371; avaliação com 95.861 e 749 |
| Colunas | G1 com 49 e G2 com 34, como na seção 3 do registro, com `moeda_diferente` no G2 |
| Câmbio do real | 0,1771 dólar por real, estimado no treino do HI-Small |
| Conferência 0 | Média da AP de validação inteira do IBM-G1 de 0,4902, dentro da faixa da M0 (0,4719 a 0,4983) |

**Continuação de tentativas nos conjuntos de avaliação:**

| conjunto | positivos | continuação | positivos que sobram |
|---|---|---|---|
| HI-Small | 1.036 | 420 (41%) | 616 |
| LI-Small | 770 | 158 (21%) | 612 |
| Mundo 101 | 834 | 605 (73%) | 229 |
| Mundo 102 | 749 | 658 (88%) | 91 |

Nos mundos brasileiros, as tentativas do gerador duram tanto que a maior parte da avaliação é continuação. Sobram
poucos positivos, e por isso os intervalos de 95% ali são largos (seção 2).

**A primeira execução e a segunda dão a mesma leitura.** Os números da primeira estão na Emenda 1. Corrigir o G2
mudou o IBM-G2 no HI-Small de 0,226 para 0,228, e o JUNTOS-G2, de 0,049 para 0,052. O IBM-G1 e o BR-G2 saíram iguais,
como a emenda previa.

## 2. AP sem continuação, em cada conjunto

Média das 5 sementes, com o mínimo e o máximo entre parênteses. A linha "prevalência" é a AP de um modelo que não sabe
nada.

| modelo | HI-Small | LI-Small | mundo 101 | mundo 102 |
|---|---|---|---|---|
| IBM-G1 | **0,222** (0,218 a 0,225) | 0,043 (0,041 a 0,045) | 0,019 (0,012 a 0,021) | 0,018 (0,007 a 0,025) |
| IBM-G2 | **0,228** (0,222 a 0,237) | 0,046 (0,041 a 0,049) | 0,018 (0,016 a 0,020) | 0,018 (0,015 a 0,019) |
| BR-G2 | 0,0015 (0,0011 a 0,0019) | 0,0006 (0,0005 a 0,0007) | **0,575** (0,545 a 0,585) | 0,477 (0,440 a 0,501) |
| JUNTOS-G2 | 0,052 (0,050 a 0,053) | 0,013 (0,013 a 0,014) | **0,684** (0,634 a 0,708) | 0,675 (0,630 a 0,710) |
| Prevalência | 0,0006 | 0,0005 | 0,0024 | 0,0010 |

**Intervalo de 95% da média,** por bootstrap pareado:
- IBM-G2 no HI-Small: 0,189 a 0,268;
- BR-G2: 0,404 a 0,659 no mundo 101, e 0,154 a 0,586 no mundo 102;
- JUNTOS-G2: 0,539 a 0,784 no mundo 101, e 0,595 a 0,769 no mundo 102;
- IBM-G2 no mundo 101: 0,009 a 0,043.

**AP inteira,** com a continuação:
- IBM-G1 no HI-Small: 0,490 (0,483 a 0,499); IBM-G2: 0,497 (0,489 a 0,508);
- no LI-Small: 0,191 e 0,197;
- BR-G2 no mundo 101: 0,526; JUNTOS-G2: 0,612 no mundo 101 e 0,169 no HI-Small.

## 3. Leitura pela regra do registro

| item | comparação | diferença das médias | intervalo de 95% | amplitude de B | resultado |
|---|---|---|---|---|---|
| 1. Custo da moeda | IBM-G1 ganha do IBM-G2 no HI-Small? | −0,006 | −0,012 a −0,0002 | 0,015 | **Não.** Tirar a moeda não custa |
| 2. IBM para Brasil | BR-G2 ganha do IBM-G2 no mundo 101? | +0,557 | +0,388 a +0,640 | 0,005 | **Sim.** O modelo do IBM não serve ao Brasil |
| 2. Brasil para IBM | IBM-G2 ganha do BR-G2 no HI-Small? | +0,227 | +0,187 a +0,265 | 0,001 | **Sim.** O modelo do Brasil não serve ao IBM |
| 3. Modelo único, no IBM | IBM-G2 ganha do JUNTOS-G2 no HI-Small? | +0,177 | +0,145 a +0,206 | 0,003 | **Sim** |
| 3. Modelo único, no Brasil | BR-G2 ganha do JUNTOS-G2 no mundo 101? | −0,109 | −0,174 a −0,070 | 0,074 | **Não** |

- **Item 1:** o G2 ficou um pouco acima do G1, mas a diferença (0,006) é menor que a amplitude do G1 (0,007), então
  também não é ganho do G2. A leitura é "sem perda comprovada".
- **Item 3:** o JUNTOS-G2 **não serve aos dois cenários**, porque perde no IBM.
- **Item 4, outro mundo (descritivo):**

  | modelo | mundo de treino | outro mundo do mesmo cenário | outro cenário |
  |---|---|---|---|
  | IBM-G2 | 0,228 (HI-Small) | 0,046 (LI-Small): cai 80% | 0,018 (mundo 101): cai 92% |
  | BR-G2 | 0,575 (mundo 101) | 0,477 (mundo 102): cai 17% | 0,0015 (HI-Small): cai mais de 99% |

- **Item 5, consequência:** como o item 3 deu negativo, o caminho registrado passa a ser **um modelo por cenário**.
  Nenhum resultado troca o modelo distribuído (RN-M11).

## 4. O que mais os números mostram

Esta seção é descritiva e fica fora da regra de leitura.

**No uso, com o limiar de cada modelo:**

| modelo | conjunto | alertas | precisão | recall |
|---|---|---|---|---|
| IBM-G2 | HI-Small (2 dias) | 693 a 828 | 0,581 a 0,678 | 0,437 a 0,464 |
| IBM-G2 | Mundo 101 (21 dias) | 15.365 a 27.853 | 0,010 a 0,017 | 0,235 a 0,355 |
| BR-G2 | Mundo 101 (21 dias) | 661 a 803 | 0,545 a 0,610 | 0,483 a 0,536 |
| BR-G2 | HI-Small (2 dias) | 2.452 a 8.145 | 0,009 a 0,018 | 0,042 a 0,076 |

Levado ao outro cenário, o limiar de cada modelo gera uma avalanche de alertas, quase todos errados.

**Primeiras transações do dia,** precisão média dos dias:
- IBM-G2 no HI-Small: de 0,955 a 0,980 nas 100 primeiras;
- IBM-G2 no LI-Small: de 0,535 a 0,580;
- IBM-G2 no mundo brasileiro: de 0,02 a 0,05;
- BR-G2 no mundo 101: de 0,43 a 0,45 nas 50 primeiras.

O mundo brasileiro tem cerca de 40 transações de lavagem por dia. Por isso a precisão nas 100 primeiras não passa de
0,40, mesmo com um modelo perfeito.

**Viés de formato levado junto.** No mundo 101, os modelos do IBM quase só alertam PIX, que fica na mesma categoria do
ACH. O recall do IBM-G2 no PIX vai de 0,41 a 0,61. Em TED, cartão e espécie, o recall é zero (o IBM-G1 chega a 0,008
na TED), e por isso o fracionamento em espécie nunca gera alerta. O BR-G2 alerta todos os formatos: o recall vai de 0,32 a 0,37 no cartão e de 0,33 a 0,78
na espécie.

**Recall do BR-G2 por tipologia, no mundo 101:**

| tipologia | recall |
|---|---|
| Camadas entre bancos | 1,00 (16 casos) |
| Conta de passagem | 0,70 a 0,73 |
| Fracionamento em espécie | 0,57 a 0,86 |
| Valores redondos | 0,48 a 0,56 |
| Empresa de fachada | 0,34 a 0,38 |
| Renda incompatível | 0,25 a 0,32 |

A renda incompatível depende do cadastro (renda declarada), que não é atributo do modelo.

**No Brasil, a continuação é mais difícil, e não mais fácil.**
- BR-G2 no mundo 101: recall de 0,39 a 0,46 na continuação, contra 0,73 a 0,75 nas tentativas novas.
- IBM-G2 no HI-Small: o contrário, com 0,71 a 0,74 contra 0,60 a 0,65.

O motivo não foi medido. Uma hipótese é que as tentativas longas do gerador (empresa de fachada, renda incompatível)
pareçam movimento normal depois de começar.

**Por que o JUNTOS-G2 cai no IBM.** O registro manda dar o mesmo peso total a cada cenário. O mundo 101 tem 20 vezes
menos transações que o HI-Small. Com isso, cada positivo brasileiro pesa cerca de 20 vezes mais que um do IBM, e os
positivos brasileiros ficam com cerca de 90% do peso da classe "lavagem". O modelo aprende principalmente o Brasil.
Esse é o efeito provável da escolha registrada, e não um teste de outras formas de juntar.

**Por que o JUNTOS-G2 sobe no Brasil:** não foi medido. Ele ganhou do BR-G2 nos dois mundos brasileiros, e a margem
foi maior no mundo 102 (0,675 contra 0,477). Uma hipótese é que os milhões de transações normais do IBM ensinem melhor o
que é movimento comum.

**Contra os baselines:**
- O modelo do IBM no mundo 101 (0,018) fica acima da taxa por categoria do próprio mundo 101 (0,0045). Ele não é puro
  acaso, mas está muito abaixo do modelo brasileiro.
- O modelo brasileiro no HI-Small (0,0015) fica abaixo da taxa por categoria do HI-Small (0,0034).

## 5. O que muda para as próximas etapas

1. **Um modelo por cenário.** Para dados brasileiros, o modelo precisa ser treinado em dados brasileiros. O painel hoje
   tem só o modelo do IBM. No mundo 42, ele não alertou nada com os formatos brasileiros e alertou demais, quase sempre
   errado, com os formatos trocados pelos do IBM ([gerador](../gerador_brasil/README.md)). Ter um segundo modelo
   distribuído e escolher o modelo pelo arquivo muda o painel e cria uma regra nova; cada modelo segue a RN-M11. Isso é
   classe C e precisa de decisão própria.
2. **G2 como forma comum dos atributos.** A representação por categoria e sem moeda não perdeu nada no IBM. Ela deixa
   os dois modelos com o mesmo código e o mesmo formato de entrada. Levá-la ao modelo distribuído muda os atributos nas
   duas implementações (RN-M04) e troca o modelo (RN-M11), e por isso pede decisão e a confirmação da M6. O registro
   cita a RN-M03 nesse ponto; a Correção 2 do registro explica o engano.
3. **O gerador precisa de ajustes antes de servir de base de treino:**
   - as tentativas atravessam demais a divisão, com 73% e 88% de continuação;
   - sobram poucos positivos sem continuação (229 e 91);
   - não há positivo sem tipologia (no HI-Small, são 37% dos positivos da validação).

   São itens para uma versão 0.2.0 do gerador.
4. **Outra forma de juntar os cenários,** por exemplo com o mesmo peso por classe dentro de cada cenário, é uma
   pergunta nova. Ela precisa de registro próprio antes de rodar.
5. **Dados reais.** Nada aqui diz como um modelo se sairia em dados de um banco (RN-C01).

## 6. Limites

- **O mundo brasileiro é nosso.** O gerador foi escrito pela equipe. Os 0,575 do BR-G2 medem o quanto as regras do
  gerador são aprendíveis, e não o desempenho em dados reais.
- **Poucos positivos no Brasil.** Sem a continuação, sobram 229 e 91 positivos, e o intervalo do BR-G2 no mundo 102 vai
  de 0,15 a 0,59.
- **Dois dias no IBM.** Os blocos de 1 hora podem deixar o intervalo estreito demais (M0, seção 7).
- **Uma configuração só.** Todos os modelos usam a configuração do modelo distribuído, escolhida no IBM. Um modelo
  ajustado para o Brasil pode ir melhor.
- **A correspondência das categorias é uma escolha.** ACH e PIX são transferências de varejo, mas não são a mesma coisa.
  Outras correspondências não foram testadas.
- **Câmbio sintético.** A taxa do real (0,1771 dólar) vem do câmbio do IBM AML, que é sintético.
- **Primeira execução vista.** Os números da primeira execução foram lidos antes da correção (Emenda 1). A correção não
  mudou o desenho, e a leitura saiu a mesma.

## 7. Arquivos e como repetir

| arquivo | o que é |
|---|---|
| [`DOIS_CENARIOS_REGISTRO.md`](DOIS_CENARIOS_REGISTRO.md) | Registro feito antes do treino, com a Emenda 1 |
| [scripts/dois_cenarios.py](scripts/dois_cenarios.py) | Script do estudo |
| [`resultados/dois_cenarios.json`](resultados/dois_cenarios.json) | Todos os números deste relatório |
| `artefatos_ml/trilha_modelo/dois_cenarios/` | Scores de avaliação dos 20 modelos e a primeira execução, fora do Git |

```powershell
.venv\Scripts\python.exe pesquisa/trilha_modelo/scripts/dois_cenarios.py --dados D:/RepositorioND/Datasets
```

As sementes do treino, do gerador e do bootstrap são fixas. No mesmo ambiente, o script dá os mesmos números.

**Nota de 09/12/2026, depois do relatório:** o gerador passou para a versão 0.2.0, que gera mundos diferentes com a
mesma semente. Para repetir este estudo, use o commit `7e50fde`. Com outra versão do gerador, o script para sem
treinar.
