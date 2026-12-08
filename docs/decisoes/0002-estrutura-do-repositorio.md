# 0002 · Estrutura do repositório e da documentação

Data: 07/12/2026. Status: aceita. Aprovada por: Guilherme Lombardi, nas escolhas de 07/12/2026: documentação
por tipo de leitura, pastas acadêmicas pelo nome da disciplina, site na raiz e TCC a definir. Branch: `Modelagem-RN`.

## Contexto

O NodeWatch passou por duas disciplinas e vai continuar no próximo semestre e no TCC. No retrato de 07/12/2026
([`PANORAMA.md`](../projeto/PANORAMA.md)), o repositório tinha estes problemas:
- `docs/` misturava documentos do sistema (manual, painel, Sentinel AI), material de apresentação, imagens, um
  script (`gerar_pdf_como_funciona.py`) e o material das disciplinas.
- As pastas acadêmicas tinham nomes que não diziam a disciplina (`entregas/`, `lfa/`).
- Não havia um documento que mapeasse o sistema inteiro: arquitetura, fluxos, telas, API, dados, regras e pastas.
  As regras de negócio ficavam num arquivo à parte.
- Ninguém tinha registrado o que funcionava de fato, com evidência.
- Cada README tinha um formato, e várias pastas (`src/`, `testes/`, `scripts/`, `interface/`, `dados/`,
  `pesquisa/`) não tinham README.
- Não havia teste para links e caminhos citados na documentação. O diagnóstico achou docstrings e documentos
  apontando para arquivos removidos.

## Opções

| opção | o que muda | esforço | risco |
|---|---|---|---|
| **1. Organizar `docs/` por tipo de leitura** | `guias/`, `apresentacao/`, `img/`, `projeto/`, `decisoes/`, `ml/`, `academico/`, mais um documento principal na raiz de `docs/` | Médio | Links antigos (registros, site na `main`) |
| 2. Organizar `docs/` por público (usuário, desenvolvedor, banca) | Pastas por leitor | Médio | O mesmo documento serve a vários públicos |
| 3. Manter `docs/` e só criar um índice | Nenhum movimento | Baixo | A mistura continua |
| **A. Renomear as pastas acadêmicas pela disciplina** | `teoria_dos_grafos/`, `linguagens_formais_e_automatos/`, mais `tcc/` | Baixo | Os registros citam os nomes antigos |
| B. Manter `entregas/` e `lfa/` | Nada | Nenhum | Nomes que não dizem o conteúdo |
| **Site na raiz** | `index.html`, `site-assets/` e `.nojekyll` ficam onde estão | Nenhum | — |
| Site em `docs/` | O GitHub Pages passaria a publicar `docs/` | Baixo | Mudar a configuração do Pages; misturar site com documentação |

## Evidência

O diagnóstico de 07/12/2026 está em [`ESTADO_DE_FUNCIONAMENTO.md`](../projeto/ESTADO_DE_FUNCIONAMENTO.md).
- Encontrou três defeitos de coerência: o script de imagens do site regredia as capturas, as docstrings citavam
  scripts removidos e o banner falava em "fraude".
- Mostrou que a documentação não tinha como saber o que funcionava sem rodar o sistema.

## Decisão

Ficam as opções 1 e A, com o site na raiz.

- **`docs/DOCUMENTO_PRINCIPAL.md`** é a referência única do sistema. A seção 9 traz o catálogo de regras de
  negócio, com os mesmos IDs, e `docs/projeto/REGRAS_DE_NEGOCIO.md` deixa de existir.
- **`docs/projeto/`** ganha:
  - `CONTEXTO.md`, um resumo curto, também para assistentes de IA;
  - `ESTADO_DE_FUNCIONAMENTO.md`, o que funciona e como verificar.
- **`docs/`** passa a ter:
  - `guias/`: manual, painel, Sentinel AI e inicializador;
  - `apresentacao/`: apresentação e site;
  - `img/`: figuras, capturas e marca;
  - `README.md`: índice com o mapa de caminhos antigos.
- **`scripts/docs/gerar_pdf.py`** substitui `docs/gerar_pdf_como_funciona.py`.
- **`docs/academico/`**:
  - `teoria_dos_grafos/` (era `entregas/`);
  - `linguagens_formais_e_automatos/` (era `lfa/`);
  - `resumos/`;
  - `tcc/`, com o TCC a definir.
- **`docs/ml/`** não muda de lugar, porque o treino grava arquivos ali.
- **Padrões** ficam em [`CONTRIBUTING.md`](../../CONTRIBUTING.md):
  - nomes;
  - modelo de README e de documento;
  - registros que não se reescrevem;
  - commits e branches.

  Toda pasta com conteúdo próprio ganha um README nesse modelo. `CLAUDE.md` resume as regras para sessões do
  Claude Code.
- **`testes/documentacao/`** confere links e caminhos citados, as imagens do site e os termos proibidos de
  comunicação.
- As movimentações usam `git mv`, para manter o histórico (`git log --follow`).

## Regras afetadas

Nenhuma regra de negócio muda. O catálogo só mudou de lugar. A RN-C03 ganhou um teste
(`testes/documentacao/test_comunicacao.py`).

## Impacto

- **Registros acadêmicos, de pesquisa e decisões:** não mudam e continuam citando os caminhos da época. O
  [mapa de caminhos antigos](../README.md#caminhos-antigos) diz onde cada coisa está.
- **Site:** os links para documentos apontam para `blob/main/...`. Até este trabalho chegar à `main`, o link do
  manual no site aponta para um caminho que ainda não existe lá. Só a equipe decide levar a `Modelagem-RN` para a
  `main`.
- **Código:** caminhos atualizados em:
  - `scripts/site/preparar_imagens.py`;
  - `scripts/docs/gerar_pdf.py`;
  - `testes/painel/test_rotas_e_inicio.py`;
  - `index.html`.
- **PDFs:** gerados de novo. A apresentação passou de 18 para 19 páginas porque as duas capturas de reserva voltaram
  a ser incluídas.
- **CI:** passa a rodar em push de qualquer branch, para que a `Modelagem-RN` também seja testada.

## Reversão

- Os movimentos são renomeações do Git: `git revert` dos commits `c0c7b2f` (docs/) e `1148ed4` (pastas
  acadêmicas) devolve os caminhos antigos.
- O catálogo de regras pode voltar a um arquivo próprio copiando a seção 9 do documento principal, sem mudar os
  IDs.
