# Material acadêmico

Registros das disciplinas em que o NodeWatch foi construído, guardados como foram escritos. Esta pasta fica
**separada da documentação do sistema**: para saber o que o NodeWatch é e como funciona hoje, comece pelo
[README](../../README.md) da raiz e pelo [documento principal](../DOCUMENTO_PRINCIPAL.md).

Atualizado em 07/12/2026.

## Linha do tempo

| período | disciplina | grupo | o que foi feito | pasta |
|---|---|---|---|---|
| 1º semestre de 2026 (março a maio) | Teoria dos Grafos | Grupo 4 | E1, proposta (prazo 16/03); E2, design técnico, arquitetura e backlog (13/04); E3, MVP com as primeiras telas (10/05). O núcleo era um multigrafo direcionado e ponderado lido de CSV, com ciclos por DFS, componentes fortemente conexos (Kosaraju), centralidade de grau e fan-in/fan-out. | [`teoria_dos_grafos/`](teoria_dos_grafos/) |
| 2º semestre de 2026 | Linguagens Formais e Autômatos | Grupo 1 | RFC da proposta e diários das Sprints 1 a 4: contrato de dados e métricas; pipeline de ingestão, inferência e persistência; avaliação do modelo e benchmark; investigação visual e consolidação. A ideia inicial de incluir um autômato foi **descartada na reta final**; o componente entregue para a aprovação foi o modelo de Machine Learning (Random Forest) com o painel do analista. | [`linguagens_formais_e_automatos/`](linguagens_formais_e_automatos/) |
| próximo semestre | a definir | — | O projeto continua. | — |
| TCC | a definir | — | O NodeWatch é a base do Trabalho de Conclusão de Curso. | [`tcc/`](tcc/) |

Em 17/11/2026 a interface antiga e a linha de comando de grafos saíram do repositório; continuam no histórico do
Git, e o porquê está na [decisão 0001](../decisoes/0001-grafos-e-ml.md).

## Conteúdo

| pasta | o que tem |
|---|---|
| [`teoria_dos_grafos/`](teoria_dos_grafos/) | Entregas E1 a E3 (Grupo 4), com os diagramas da E1 e da E2. Até 07/12/2026 a pasta se chamava `entregas/`. |
| [`linguagens_formais_e_automatos/`](linguagens_formais_e_automatos/) | RFC (`RFC_Grupo1_Automatos_Fraude.md`, especificação-base revista em 15/11/2026) e os diários das Sprints 1 a 4 (Grupo 1). Até 07/12/2026 a pasta se chamava `lfa/`. |
| [`resumos/`](resumos/) | Resumos do projeto em Word (`.docx`), incluindo o da continuidade com ML. |
| [`tcc/`](tcc/) | Espaço do TCC, ainda sem entregas. |

## Regras desta pasta

- **Os registros não são reescritos.** Eles descrevem o projeto na data de cada entrega: caminhos, comandos e
  partes do sistema citados ali podem ter mudado ou saído depois (a interface antiga, a CLI de grafos, o módulo de
  telemetria de rede, a antiga estrutura de `docs/`). Correção ou complemento entra como nota datada no topo.
- **Pendência conhecida:** os diários das Sprints 1 a 4 ainda trazem `[PENDENTE: Inserir nome do Scrum Master]`.
  Completar esse campo é decisão dos autores.
- Material novo de uma disciplina entra na pasta dela; uma disciplina nova ganha uma pasta com o nome dela, em
  minúsculas e com `_`.
- O que mudou no sistema depois do RFC está em
  [`ESCOPO_E_DIRETRIZES.md`](../projeto/ESCOPO_E_DIRETRIZES.md), seção 2.3.
