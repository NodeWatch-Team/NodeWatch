# pesquisa: estudos fora do modelo distribuído

Experimentos que respondem a uma pergunta sobre o modelo sem mudar o que o painel usa. Um estudo só vira código
de `src/` com ganho medido e decisão registrada (diretriz D2, regra RN-M11-v2).

## Conteúdo

| pasta | pergunta | conclusão |
|---|---|---|
| [`hi_large/`](hi_large/README.md) | O IBM AML HI-Large melhora o modelo de lavagem? | Compatível em formato e rótulo, mas sem melhora confirmada; o modelo não foi trocado |
| [`gerador_brasil/`](gerador_brasil/README.md) | Como testar o NodeWatch com dados parecidos com os de um banco brasileiro? | Gerador de dados inventados com PIX, TED, boleto, cartão e espécie, cadastro, seis tipologias e transferências isoladas; versão 0.3.0, de 09/12/2026, com tentativas de duração própria e transferências isoladas que copiam o movimento normal da conta. O modelo distribuído não se transfere para esses dados: nenhum alerta com os formatos brasileiros. Um modelo treinado nos dados do gerador vai bem nele e não serve ao IBM ([estudo dos dois cenários](trilha_modelo/DOIS_CENARIOS_RELATORIO.md)) |
| [`trilha_modelo/`](trilha_modelo/README.md) | Quanto vale e quanto varia o modelo quando medido com o protocolo da trilha do modelo? | Em andamento. M0 feita em 08/12/2026: só pela semente do treino, a AP de validação vai de 0,472 a 0,498, e a do modelo distribuído (0,499) é o topo da faixa. Sem a continuação de tentativas, de 0,212 a 0,228. Estudo dos dois cenários feito em 09/12/2026: o modelo de cada cenário (IBM AML e gerador brasileiro) não serve ao outro, e o modelo treinado com os dois juntos perde no IBM. BR0 feita em 09/12/2026: no gerador 0.3.0, o modelo brasileiro tem AP sem continuação de 0,419, e o do IBM, de 0,027 (na 0.2.0, que tinha transferências isoladas fáceis demais, 0,556) |
| `atributos_grafo/` | Atributos de grafo calculados só com o passado melhoram os 49 atuais? | Sem ganho; base da [decisão 0001](../docs/decisoes/0001-grafos-e-ml.md) |

`atributos_grafo/` tem o script `experimento_atributos_grafo.py` e os resultados em `resultados/*.json`. Ele exige
`--projeto`, `--trans`, `--padroes` e `--saida`, e roda sobre o HI-Small.

## Como usar

Cada estudo diz como se reproduz no próprio README ou relatório. Todos precisam dos dados do IBM AML, que não estão
no repositório, e alguns precisam de bibliotecas que não são dependência do sistema, como o XGBoost.

## Regras

- O conteúdo dos estudos é registro: plano, emendas, relatório e trilha de auditoria não se reescrevem. Eles citam
  os caminhos da época.
- Nada aqui altera `modelos/` nem `artefatos_ml/modelo_unificado.joblib`.
- Estudo novo ganha a própria pasta, com README (pergunta, plano registrado antes, como reproduzir) e resultados em
  JSON.

## Veja também

- [`docs/ml/README.md`](../docs/ml/README.md): protocolo de avaliação do modelo distribuído.
- [ROADMAP, seção 3](../docs/projeto/ROADMAP.md): estudos candidatos (R16, R20, R21).
