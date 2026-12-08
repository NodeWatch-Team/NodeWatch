# Governança do projeto

Documentos para manter o NodeWatch dentro do escopo e acrescentar coisas novas sem perder o rumo. Levantados em
07/12/2026 a partir do código da `main`, com a suíte de testes passando.

| Documento | Para que serve | Quando ler |
|---|---|---|
| [`PANORAMA.md`](PANORAMA.md) | Foto do estado atual: componentes, números, cuidados por pasta, o que manter e o que revisar | Antes de começar qualquer trabalho |
| [`REGRAS_DE_NEGOCIO.md`](REGRAS_DE_NEGOCIO.md) | O que o sistema precisa continuar cumprindo, com onde está no código e qual teste garante | Antes de mexer em dados, modelo, score, grafo, sessão ou assistente |
| [`ESCOPO_E_DIRETRIZES.md`](ESCOPO_E_DIRETRIZES.md) | Missão, dentro e fora do escopo, diretrizes, como propor uma adição, mapa de impacto e checklist | Antes de propor algo novo e antes de cada commit |
| [`ROADMAP.md`](ROADMAP.md) | O que pode ser feito, classificado e em ordem sugerida | Ao planejar |

## Qual fonte vale

1. **Regras de negócio** dizem o que o sistema deve fazer. Código que diverge delas é defeito, salvo decisão
   registrada.
2. **Código e testes** dizem o que o sistema faz hoje.
3. **Decisões** ([`docs/decisoes/`](../decisoes/)) dizem por que uma escolha foi feita.
4. **RFC v1.0** (`docs/academico/linguagens_formais_e_automatos/RFC_Grupo1_Automatos_Fraude.md`) é a
   especificação-base de 15/11/2026, guardada como registro acadêmico; o que mudou depois dela está em `ESCOPO_E_DIRETRIZES.md`, seção 2.3.
5. **Manuais** (README, `docs/guias/COMO_FUNCIONA_O_NODEWATCH.md`, `docs/guias/PAINEL_ANALISTA.md`,
   `docs/guias/SENTINEL_AI.md`, `docs/ml/README.md`) explicam o sistema para quem usa e mantém.

## Fluxo de uma mudança

```mermaid
flowchart LR
    A["Ideia"] --> B{"Filtro de escopo<br/>(ESCOPO 4.1)"}
    B -->|"A · manutenção"| E["Código + teste"]
    B -->|"B · evolução"| E
    B -->|"C · muda regra"| C["Decisão em<br/>docs/decisoes/"]
    C --> E
    B -->|"D · fora do escopo"| D["ROADMAP, seção 5<br/>(com o motivo)"]
    E --> F["Mapa de impacto<br/>e checklist"]
    F --> G["Atualizar REGRAS<br/>e PANORAMA, se mudaram"]
```
