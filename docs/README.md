# Documentação do NodeWatch

Índice de tudo o que está em `docs/`. A documentação está separada em dois blocos:
- **sistema**: o que o NodeWatch é e como usar, manter e evoluir;
- **material acadêmico**: registros das disciplinas, guardados como foram entregues.

**Atualizado em 08/12/2026.**

## Por onde começar

| quero… | leia |
|---|---|
| entender o projeto em 5 minutos | [`projeto/CONTEXTO.md`](projeto/CONTEXTO.md) |
| a referência do sistema: arquitetura, fluxos, telas, API, dados, regras de negócio e pastas | [`DOCUMENTO_PRINCIPAL.md`](DOCUMENTO_PRINCIPAL.md) |
| saber o que funciona hoje e o que não foi verificado | [`projeto/ESTADO_DE_FUNCIONAMENTO.md`](projeto/ESTADO_DE_FUNCIONAMENTO.md) |
| saber o que mudou de uma versão para outra | [`../CHANGELOG.md`](../CHANGELOG.md) |
| saber para onde o projeto pode ir sem sair do foco | [`projeto/MAPA_DE_EVOLUCAO.md`](projeto/MAPA_DE_EVOLUCAO.md) |
| saber o que está errado no treino do modelo e como corrigir | [`projeto/TRILHA_DO_MODELO.md`](projeto/TRILHA_DO_MODELO.md) |
| aprender a usar, passo a passo | [`guias/COMO_FUNCIONA_O_NODEWATCH.md`](guias/COMO_FUNCIONA_O_NODEWATCH.md) |
| propor uma mudança | [`projeto/ESCOPO_E_DIRETRIZES.md`](projeto/ESCOPO_E_DIRETRIZES.md) e [`../CONTRIBUTING.md`](../CONTRIBUTING.md) |

## Documentação do sistema

| pasta ou arquivo | conteúdo |
|---|---|
| [`DOCUMENTO_PRINCIPAL.md`](DOCUMENTO_PRINCIPAL.md) | Referência única: identificação, escopo, arquitetura, fluxogramas, telas, API, dados, modelo e score, **regras de negócio**, estrutura de pastas, configuração, segurança e glossário |
| [`projeto/`](projeto/README.md) | Contexto, estado de funcionamento, escopo e diretrizes, roadmap, mapa de evolução, trilha de melhoria do modelo e o panorama de 07/12/2026 |
| [`decisoes/`](decisoes/README.md) | Registros de decisão numerados: por que cada escolha foi feita |
| [`guias/`](guias/README.md) | Manual completo (`.md` e `.pdf`), guia do painel, Sentinel AI e inicializador do Windows |
| [`ml/`](ml/README.md) | Modelo: protocolo, relatório, dicionário de dados, esquemas e resultados. Parte desses arquivos é gerada pelo treino |
| [`apresentacao/`](apresentacao/README.md) | Roteiro da apresentação (`.md` e `.pdf`) e documentação do site |
| [`img/`](img/README.md) | Figuras dos documentos, capturas do painel (`capturas/`) e marca (`marca/`) |

## Material acadêmico

Fica separado da documentação do sistema. Os registros não se reescrevem: eles citam os caminhos e o estado do
projeto na época em que foram escritos.

| pasta | conteúdo |
|---|---|
| [`academico/`](academico/README.md) | Linha do tempo das disciplinas e regras para guardar o material |
| [`academico/teoria_dos_grafos/`](academico/teoria_dos_grafos/) | Entregas E1 a E3 do Grupo 4 (1º sem/2026) |
| [`academico/linguagens_formais_e_automatos/`](academico/linguagens_formais_e_automatos/) | RFC e Sprints 1 a 4 do Grupo 1 (2º sem/2026) |
| [`academico/resumos/`](academico/resumos/) | Resumos do projeto em `.docx` |
| [`academico/tcc/`](academico/tcc/README.md) | Espaço do TCC (a definir) |

## Caminhos antigos

Em 07/12/2026, `docs/` foi reorganizada por tipo de leitura ([decisão 0002](decisoes/0002-estrutura-do-repositorio.md)). Links antigos, como os dos registros acadêmicos, de
commits anteriores ou de fora do repositório, levam aos lugares abaixo:

| caminho antigo | caminho novo |
|---|---|
| `docs/COMO_FUNCIONA_O_NODEWATCH.md` e `.pdf` | `docs/guias/` <!-- caminho antigo --> |
| `docs/ui/PAINEL_ANALISTA.md` | `docs/guias/PAINEL_ANALISTA.md` <!-- caminho antigo --> |
| `docs/SENTINEL_AI.md` | `docs/guias/SENTINEL_AI.md` <!-- caminho antigo --> |
| `docs/inicializador-windows.md` | `docs/guias/INICIALIZADOR_WINDOWS.md` <!-- caminho antigo --> |
| `docs/APRESENTACAO_NODEWATCH.md` e `.pdf` | `docs/apresentacao/` <!-- caminho antigo --> |
| `docs/site/README.md` | `docs/apresentacao/SITE.md` <!-- caminho antigo --> |
| `docs/ui/capturas/` | `docs/img/capturas/` <!-- caminho antigo --> |
| `docs/marca/` | `docs/img/marca/` <!-- caminho antigo --> |
| `docs/gerar_pdf_como_funciona.py` | `scripts/docs/gerar_pdf.py` <!-- caminho antigo --> |
| `docs/academico/entregas/` | `docs/academico/teoria_dos_grafos/` <!-- caminho antigo --> |
| `docs/academico/lfa/` | `docs/academico/linguagens_formais_e_automatos/` <!-- caminho antigo --> |
| `docs/projeto/REGRAS_DE_NEGOCIO.md` | `docs/DOCUMENTO_PRINCIPAL.md`, seção 9 (mesmos identificadores) <!-- caminho antigo --> |

`docs/ml/` não mudou de lugar: o treino grava arquivos ali (`src/ml/config.py`, `src/treino/relatorio.py`).
