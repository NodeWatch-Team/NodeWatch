# Registro de decisões

Decisões de arquitetura e de modelagem, uma por arquivo, numeradas pela ordem em que foram tomadas. Cada uma traz
o contexto, as opções avaliadas, a evidência e o que foi decidido; atualizações posteriores entram como notas
datadas no topo, sem apagar o registro original.

| nº | decisão | data |
|---|---|---|
| [0001](0001-grafos-e-ml.md) | Grafos e Machine Learning: o modelo fica com a estrutura de 1 salto; o grafo do painel é para investigação | 15/11/2026 |
| [0002](0002-estrutura-do-repositorio.md) | Estrutura do repositório e da documentação: `docs/` por tipo de leitura, documento principal, pastas acadêmicas pelo nome da disciplina | 07/12/2026 |
| [0003](0003-protocolo-de-treino-e-avaliacao.md) | Protocolo de treino e avaliação do modelo, para qualquer conjunto: separação por tentativa, 5 sementes, critério de ganho, registro antes de treinar e papel de cada conjunto (RN-M08-v2, RN-M09-v2, RN-M12) | 09/12/2026 |
| [0004](0004-um-modelo-por-cenario.md) | **Proposta, aguarda a equipe.** Um modelo por cenário, estrangeiro (IBM AML) e brasileiro, escolhido pelos formatos de pagamento do arquivo; o modelo do IBM não muda (RN-M11-v2, RN-M13) | 09/12/2026 |

## Como registrar uma decisão

Uma decisão é obrigatória antes de mudar uma regra de negócio, o modelo distribuído ou o que sai da máquina (classe C
do filtro de escopo). Use o modelo de [`ESCOPO_E_DIRETRIZES.md`](../projeto/ESCOPO_E_DIRETRIZES.md), seção 4.2:
arquivo `NNNN-titulo-curto.md` com o próximo número, e uma linha nesta tabela.

## Regras

- Uma decisão registrada não se reescreve. Atualização entra como nota datada no topo.
- Uma decisão substituída continua aqui, com o status "substituída por NNNN".
- As decisões citam os caminhos da época; o [mapa de caminhos antigos](../README.md#caminhos-antigos) diz onde cada
  coisa está hoje.

## Veja também

- [Regras de negócio](../DOCUMENTO_PRINCIPAL.md#9-regras-de-negócio): o que cada decisão pode mudar.
