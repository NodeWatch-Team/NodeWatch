# Projeto: contexto, estado e governança

Documentos para entender onde o NodeWatch está e para acrescentar coisas novas sem tirar o projeto do rumo. As
regras de negócio ficam na seção 9 do [documento principal](../DOCUMENTO_PRINCIPAL.md#9-regras-de-negócio).

**Atualizado em 08/12/2026.**

## Conteúdo

| documento | para que serve | quando ler |
|---|---|---|
| [`CONTEXTO.md`](CONTEXTO.md) | Resumo de uma ou duas páginas: o que é, situação, como está montado, regras principais e como trabalhar | Primeiro contato; início de uma conversa com um assistente de IA |
| [`ESTADO_DE_FUNCIONAMENTO.md`](ESTADO_DE_FUNCIONAMENTO.md) | O que funciona hoje, como foi verificado, o que não foi, defeitos e como repetir a verificação | Antes de documentar, apresentar ou mudar o sistema; a cada semestre |
| [`ESCOPO_E_DIRETRIZES.md`](ESCOPO_E_DIRETRIZES.md) | Missão, dentro e fora do escopo, diretrizes, como propor uma adição ou mudar uma regra, mapa de impacto e checklist | Antes de propor algo novo e antes de cada commit |
| [`ROADMAP.md`](ROADMAP.md) | O que pode ser feito, item por item, classificado (A a D) e em ordem sugerida | Ao planejar |
| [`MAPA_DE_EVOLUCAO.md`](MAPA_DE_EVOLUCAO.md) | Para onde o projeto pode crescer sem sair do foco: frentes, dependências, horizontes, como escolher e sinais de desvio | Ao escolher o que fazer no semestre ou no TCC; quando surgir uma ideia nova |
| [`TRILHA_DO_MODELO.md`](TRILHA_DO_MODELO.md) | O que está errado no treino e na avaliação do modelo (P1 a P10), os princípios para medir daqui em diante, o papel de cada conjunto do IBM AML e as etapas M0 a M7 | Antes de treinar, avaliar ou trocar o modelo; antes de citar um número do modelo |
| [`PANORAMA.md`](PANORAMA.md) | Retrato de 07/12/2026: componentes, números, cuidados por pasta, divergências encontradas | Para saber como o projeto estava no início da padronização |

## Qual fonte vale

1. **Regras de negócio** (seção 9 do [`DOCUMENTO_PRINCIPAL.md`](../DOCUMENTO_PRINCIPAL.md)) dizem o que o sistema
   deve fazer. Código que diverge delas é defeito, salvo decisão registrada.
2. **Código e testes** dizem o que o sistema faz hoje.
3. **Decisões** ([`docs/decisoes/`](../decisoes/README.md)) dizem por que uma escolha foi feita.
4. **RFC v1.0** (`docs/academico/linguagens_formais_e_automatos/RFC_Grupo1_Automatos_Fraude.md`) é a
   especificação-base de 15/11/2026, guardada como registro acadêmico. O que mudou depois dela está em
   `ESCOPO_E_DIRETRIZES.md`, seção 2.3.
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
    F --> G["Atualizar DOCUMENTO_PRINCIPAL<br/>e ESTADO, se mudaram"]
    G --> H["Linha em Não lançado<br/>do CHANGELOG"]
```

## Regras

- `CONTEXTO.md` e `ESTADO_DE_FUNCIONAMENTO.md` são atualizados sempre que o sistema muda; a data no topo diz quando.
- Toda mudança ganha uma linha no [`CHANGELOG.md`](../../CHANGELOG.md) da raiz, que guarda o histórico de versões.
- `MAPA_DE_EVOLUCAO.md` é revisto a cada semestre e a cada versão fechada; mudança de direção entra como nota
  datada no topo.
- `PANORAMA.md` é um retrato datado: não se reescreve. Só ganha nota datada no topo e correção de caminhos.
- Um item do ROADMAP feito fica riscado, com a data e o commit.

## Veja também

- [`../DOCUMENTO_PRINCIPAL.md`](../DOCUMENTO_PRINCIPAL.md): a referência do sistema.
- [`../../CHANGELOG.md`](../../CHANGELOG.md): o que mudou em cada versão.
- [`../README.md`](../README.md): índice de toda a documentação.
