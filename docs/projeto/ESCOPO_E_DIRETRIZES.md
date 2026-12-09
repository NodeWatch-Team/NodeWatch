# Escopo e diretrizes do NodeWatch

Versão 1.0, de **07/12/2026**. Define o que o NodeWatch é, o que ele não é, os princípios que orientam as escolhas
e o caminho para propor uma adição sem tirar o projeto do rumo.

> **Atualização de 08/12/2026.** O sistema passou a ter número de versão (`src/__init__.py`), e toda mudança é
> registrada no [`CHANGELOG.md`](../../CHANGELOG.md). A classe mais alta de uma versão decide qual número sobe: C
> sobe o MAIOR, B o MENOR e A a CORREÇÃO. A direção das evoluções está no
> [`MAPA_DE_EVOLUCAO.md`](MAPA_DE_EVOLUCAO.md). Mudaram aqui:
> - a seção 4.3;
> - a seção 5, com uma linha nova e a última linha;
> - a seção 6;
> - a linha "Estado atual" logo abaixo.
>
> O `PANORAMA.md` é um retrato de 07/12/2026 e não se atualiza. O estado vivo passou a ser o
> `ESTADO_DE_FUNCIONAMENTO.md`.

Estado atual: [`ESTADO_DE_FUNCIONAMENTO.md`](ESTADO_DE_FUNCIONAMENTO.md) (retrato de 07/12/2026: [`PANORAMA.md`](PANORAMA.md)). Regras que o sistema cumpre: [`DOCUMENTO_PRINCIPAL.md`, seção 9](../DOCUMENTO_PRINCIPAL.md#9-regras-de-negócio).
Trabalho futuro já classificado: [`ROADMAP.md`](ROADMAP.md); direção e ordem: [`MAPA_DE_EVOLUCAO.md`](MAPA_DE_EVOLUCAO.md).
O que mudou em cada versão: [`CHANGELOG.md`](../../CHANGELOG.md).

---

## 1. Missão

> **Ajudar a pessoa analista de prevenção à lavagem de dinheiro a decidir o que investigar primeiro e a verificar
> o caso, com sinais conferíveis e sem nunca decidir por ela.**

| | |
|---|---|
| **Problema** | Lavagem de dinheiro é rara (0,11% das transações no teste) e estrutural: cada transação parece normal; o padrão está nas conexões e no ritmo |
| **Entrada** | Um arquivo de transações financeiras (CSV ou ZIP) |
| **Saída** | Uma fila priorizada: score 0–1000, alertas com motivos conferíveis, contas que concentram alertas e o grafo da conta em foco com a ordem no tempo |
| **Decisão apoiada** | Quais transações e contas investigar primeiro. Arquivar, escalar ou comunicar continua sendo decisão humana, fora do sistema |

## 2. Escopo

### 2.1 Dentro do escopo

| Área | O que faz parte |
|---|---|
| Dados | Ler, validar e recusar com explicação os dois formatos de transações (IBM AML e português); catálogo de datasets enviados e do servidor |
| Pontuação | Atributos *point-in-time*, inferência com o modelo distribuído, escala 0–1000, faixas, motivos conferíveis, persistência em SQLite |
| Investigação | Recorte único de filtros, visão geral, contas prioritárias, tabela, detalhes da transação, grafo da conta em foco com ordem temporal |
| Execução | Pipeline em etapas medidas, sessão da aba, cancelamento, resultado parcial, histórico de análises |
| Operação | Desempenho (CPU, RAM, latência, vazão), logs sem dados sensíveis, métricas oficiais do modelo |
| Assistente | Modo local; Sentinel AI opcional, com autorização, contexto verificado e respostas que separam fatos de hipóteses |
| ML offline | Auditoria, treino, avaliação e previsão em arquivo pela linha de comando, com o protocolo de RN-M08-v2 e RN-M12 |
| Pesquisa | Estudos em `pesquisa/` que medem hipóteses sem mexer no modelo distribuído |
| Divulgação | Site, manual, apresentação e documentação, com números de fonte versionada |

### 2.2 Fora do escopo

| Fora do escopo | Por quê | Regra |
|---|---|---|
| Bloquear, aprovar, recusar ou pagar transações; integração bancária; ação automática sobre clientes | O sistema prioriza; a decisão é humana | RN-P01 |
| Afirmar fraude, crime ou "lavagem confirmada" | O rótulo é a lavagem gerada por um simulador | RN-P03, RN-C03 |
| Detectar fraude em geral (cartão, identidade, golpes) | Outro problema, outros dados | RN-P03 |
| Treinar ou reajustar o modelo pela tela ou pela API | Inferência reproduzível | RN-M01 |
| Usar rótulo ou tipologias como entrada do modelo | É a própria resposta (vazamento) | RN-M02 |
| Busca global de ciclos ou componentes fortemente conexos; DFS, Kosaraju ou centralidade no score ou no painel | Implementado, medido e descartado: sem ganho (decisão 0001) | RN-I05 |
| Score por conta | Seria um número sem validação | RN-S06 |
| Explicação inventada para a decisão do modelo | O Random Forest não grava explicação por transação | RN-S05, RN-A04 |
| Telemetria de rede e fusão rede-transação | Outro problema, sem chave comum nem sobreposição temporal; removido em 17/11/2026 | — |
| Expor o servidor em rede, uso multiusuário, produção | Sem autenticação; a segurança vem de ser local | RN-P04, RN-O01 |

"Fora do escopo" não quer dizer "proibido para sempre": quer dizer que **só entra com uma decisão registrada** que
mude a regra correspondente (seção 4). Os itens já avaliados estão no [`ROADMAP.md`](ROADMAP.md), seção 5.

### 2.3 O que mudou desde a especificação-base (RFC v1.0, 15/11/2026)

O RFC em `docs/academico/linguagens_formais_e_automatos/RFC_Grupo1_Automatos_Fraude.md` é a especificação-base
congelada e um registro acadêmico: **não é editado**. As mudanças posteriores ficam registradas aqui.

| Data | Mudança | Item do RFC afetado | Commit |
|---|---|---|---|
| 16/11/2026 | Envio de datasets sem limite de tamanho (antes 256 MB enviados e 2 GB descompactados) | RF01 | `259efc4`, `b1de41d` |
| 16/11/2026 | O envio aceita só o arquivo de transações; não há mais arquivo de padrões nem etapa de tipologias. Tipologias ficam só em análises antigas | RF01, RF08 | `da29a59`, `d05f3a8`, `b2dd032` |
| 17/11/2026 | Removidos a interface antiga, o chat antigo e as rotas antigas de ML | 4 (Escopo), 8 | `501d7cc`, `8ceae49` |
| 17/11/2026 | Removidos a linha de comando de grafos e os algoritmos que só ela usava (DFS, Kosaraju, centralidade, fan-in/fan-out) | 2, 11 | `091ddc0` |
| 17/11/2026 | Removido o módulo de telemetria de rede; o modelo distribuído foi reempacotado só com a cabeça `lavagem` (scores idênticos) | 4 (Fora de escopo), 6 | `a150c45`, `d1db241` |
| 17/11/2026 | Servidor em `src/servidor.py`, API em `src/painel/api.py`, sessões em `src/painel/sessoes.py`, treino em `src/treino/` | 8 (Componentes), RF11, RNF01 | `ecd2755`, `b761fc8` |

## 3. Diretrizes

Use estas diretrizes para avaliar qualquer proposta. Uma proposta que fere uma delas precisa dizer por quê, numa
decisão registrada.

| # | Diretriz | Na prática |
|---|---|---|
| D1 | **Priorizar, não decidir.** | Nada no sistema age sobre a transação ou o cliente. Textos falam em "investigar", não em "bloquear" |
| D2 | **Medir antes de afirmar.** | Mudança no modelo só com ganho medido em período não consultado. Ideia sem ganho medido vai para `pesquisa/`, não para `src/` (foi o caso dos atributos de grafo) |
| D3 | **Só o passado.** | Todo atributo e toda regra de investigação usam só o que já tinha acontecido. A ordem no tempo do grafo segue a mesma ideia |
| D4 | **Nada inventado.** | Dados não são corrigidos; números não são simulados; ausência aparece como "—"; o assistente não inventa explicação |
| D5 | **Local e simples.** | Python, Flask, SQLite, React vendorizado sem build. Dependência nova precisa de motivo escrito; no frontend, de decisão |
| D6 | **Custo limitado.** | Interações do analista têm custo que não cresce com o dataset: tetos, blocos, consultas paginadas, grafo sob demanda |
| D7 | **Uma fonte para cada coisa.** | Uma constante por regra (`score.py`, `GRAFO_*`, `MAX_*`); um lugar principal para cada informação na tela; um documento principal para cada assunto |
| D8 | **Testado com dados sintéticos.** | Comportamento novo vem com teste; a suíte roda sem HI-Small, sem chave e sem rede |
| D9 | **Honestidade sobre os limites.** | Toda limitação conhecida é dita na tela ou na documentação, junto do resultado que ela afeta |
| D10 | **Acessível.** | Tudo funciona por teclado, com nome acessível, contraste conferido e sem movimento obrigatório (`prefers-reduced-motion`) |

## 4. Como propor uma adição

### 4.1 Filtro de escopo

Responda, nesta ordem. A primeira resposta que leva a uma classe decide.

| # | Pergunta | Se sim |
|---|---|---|
| 1 | Ajuda o analista a decidir o que investigar primeiro ou a verificar um caso, ou mantém o sistema funcionando? | Continue. Se não: **classe D** (fora do escopo) |
| 2 | Faz o sistema agir sobre a transação ou o cliente, afirmar fraude ou expor o servidor fora da máquina? | **Classe D**, salvo decisão que mude RN-P01, RN-P03 ou RN-O01 |
| 3 | Usa o rótulo, as tipologias ou informação do futuro como entrada do modelo? | **Classe D** (RN-M02, RN-M03) |
| 4 | Muda o modelo, os atributos, o limiar, a escala, as faixas ou os motivos? | **Classe C**, com o protocolo de RN-M08-v2, RN-M11-v2 e RN-M12 |
| 5 | Envia dados para fora da máquina, acrescenta dependência no frontend ou muda alguma regra de negócio? | **Classe C** |
| 6 | Acrescenta comportamento novo sem mudar nenhuma regra? | **Classe B** |
| 7 | Corrige defeito, texto, documentação ou dependência, sem mudar comportamento acordado? | **Classe A** |

| Classe | O que é | O que precisa |
|---|---|---|
| **A · Manutenção** | Correção que deixa o sistema mais fiel às regras | Commit com teste (quando há código) e documentos do mapa de impacto |
| **B · Evolução dentro do escopo** | Função nova que respeita todas as regras | Descrição curta no PR: qual diretriz atende, quais regras toca, como foi testada. Regra nova, se houver, entra na seção 9 do `DOCUMENTO_PRINCIPAL.md` |
| **C · Muda regra ou escopo** | Altera uma regra de negócio, o modelo ou o que sai da máquina | **Decisão registrada antes do código** (4.2), aprovada pela equipe; depois a regra é atualizada com nota datada |
| **D · Fora do escopo** | Contraria a missão ou uma regra central | Não entra. Se a ideia tiver valor, registre-a no `ROADMAP.md`, seção 5, com o motivo |

### 4.2 Registro de decisão (classe C)

Crie `docs/decisoes/NNNN-titulo-curto.md` com o próximo número e acrescente a linha no índice
[`docs/decisoes/README.md`](../decisoes/README.md). Atualizações posteriores entram como **nota datada no topo**, sem
apagar o texto original. Modelo:

```markdown
# NNNN · Título da decisão

Data: dd/mm/aaaa. Status: proposta | aceita | substituída por NNNN. Aprovada por: (nomes).

## Contexto
O problema, com números e arquivos.

## Opções
| Opção | O que muda | Esforço | Risco | Evidência |

## Evidência
O que foi medido, onde está o resultado (`pesquisa/…`), o que não foi medido.

## Decisão
O que foi escolhido e por quê.

## Regras afetadas
RN-xx: como fica. Regras novas: RN-xx.

## Impacto
Arquivos e documentos que mudam (mapa de impacto, seção 5).

## Reversão
Como voltar atrás.
```

### 4.3 Depois da decisão

1. Implemente com teste para cada regra nova ou alterada.
2. Atualize o catálogo de regras (seção 9 do `DOCUMENTO_PRINCIPAL.md`), como diz a seção 4.4.
3. Atualize os documentos da seção 5.
4. Atualize o `ESTADO_DE_FUNCIONAMENTO.md` quando o que funciona mudar (componente novo, removido ou número de
   referência).
5. Registre a mudança em "Não lançado" no [`CHANGELOG.md`](../../CHANGELOG.md). Uma mudança de classe C fecha uma
   versão MAIOR própria (seção "Como atualizar" do CHANGELOG).
6. Rode a suíte inteira e use o checklist da seção 6.

### 4.4 Mudar, acrescentar ou revogar uma regra

O catálogo de regras é a seção 9 do [`DOCUMENTO_PRINCIPAL.md`](../DOCUMENTO_PRINCIPAL.md#9-regras-de-negócio)
(até 07/12/2026 ficava em `REGRAS_DE_NEGOCIO.md`, nesta pasta). Cada regra tem um identificador estável:
`RN-` + categoria + número.

- **Mudar:** registre a decisão em `docs/decisoes/` (seção 4.2) e acrescente uma nota datada no topo da seção 9,
  dizendo qual regra mudou e por qual decisão. Não apague o texto original: marque a regra antiga como
  ~~substituída~~ e escreva a nova logo abaixo, com o mesmo identificador seguido de `-v2`.
- **Acrescentar:** use o próximo número livre da categoria. Um identificador nunca é reaproveitado. Diga onde a
  regra está no código e qual teste a garante; sem teste, escreva "sem teste".
- **Revogar:** risque a regra e diga a data e a decisão. Ela continua na tabela.

## 5. Mapa de impacto: se mudar isto, confira aquilo

| Se mudar… | Confira também |
|---|---|
| **Lista ou número de atributos** | `src/ml/preparacao.py` e `src/ml/incremental.py` juntos (e `VERSAO_ESTADO`); `testes/ml/referencia_financeira.py`; retreino e os três arquivos de `modelos/`; `src/sentinel_ia.py` e `src/painel/contexto_sentinel.py` (citam "49"); README; manual (6.3, 8); apresentação; site (`index.html`, `site-assets/js/artigo.js`); `docs/ml/`; `docs/img/arquitetura.svg`. Procure com `git grep -nE "49 (atributos|colunas)"` (os registros de `docs/academico/` e de `pesquisa/` não mudam) |
| **Modelo ou limiar** | `modelos/` (modelo, manifesto, metadados, `resultados/`) com `--preparar-distribuicao`; números do README, do manual (8.3, 13), do painel (`docs/guias/PAINEL_ANALISTA.md`), da apresentação e do site (inclusive a fórmula com 0,0910 em `index.html`); `docs/ml/RELATORIO_ML.md` |
| **Escala, faixas ou textos do score** | `src/painel/score.py`; `testes/painel/test_score.py` e `test_ordem_valor_score.py`; vista Detalhes (`painel-secoes.js`); simulador do site (`artigo.js`); `PROMPT_PAINEL`; README; manual 8.4; `PAINEL_ANALISTA.md` |
| **Motivos verificáveis** | `preparacao.py` (`motivos`), `previsao.py`; manual 6.6; RFC não muda (é registro); `DOCUMENTO_PRINCIPAL.md` seção 8 e RN-S05 |
| **Formato de entrada ou validação** | `src/ml/formatos.py`, `src/painel/datasets.py`, `src/ml/esquemas.py`; `python -m src.treino.cli documentar` (dicionário e esquemas); `python scripts/gerar_exemplos.py`; README ("Formato de entrada"); manual 9; `PAINEL_ANALISTA.md` (Datasets) |
| **Rotas da API** | `src/painel/api.py`; seção 6 do `DOCUMENTO_PRINCIPAL.md` (conferida por `test_coerencia.py`); `testes/painel/test_api_painel.py` e `test_rotas_e_inicio.py` |
| **Telas ou capturas** | `docs/img/capturas/`; depois `python scripts/site/preparar_imagens.py` (regenera `site-assets/img/`); `docs/img/` do README; `test_interface_revisao.py` e `test_exibicao.py` |
| **Assistente ou prompt** | `src/sentinel_ia.py`, `src/painel/assistente.py`, `contexto_sentinel.py`; `docs/guias/SENTINEL_AI.md`; seção do assistente em `PAINEL_ANALISTA.md`; `test_assistente_sentinel.py`, `test_sentinel_erros.py` |
| **Inicializadores** | `iniciar.bat`, `iniciar.sh` (LF), `scripts/iniciar_nodewatch.ps1`; `docs/guias/INICIALIZADOR_WINDOWS.md`; `test_rotas_e_inicio.py` |
| **Equipe, grupo ou endereços oficiais** | README, ficha do site (`index.html`), capas do manual e da apresentação e seus PDFs, `src/ml/provisionamento.py` e `modelos/MANIFESTO_MODELO.json` (endereço de download). `docs/academico/` não muda |
| **Manual ou apresentação (`.md`)** | Gerar o PDF de novo: `python scripts/docs/gerar_pdf.py` (com `--fonte` para a apresentação) |
| **Uma regra de negócio** | Decisão em `docs/decisoes/`; nota datada na seção 9 do `DOCUMENTO_PRINCIPAL.md`; `ESTADO_DE_FUNCIONAMENTO.md` se o que funciona mudou; nova versão MAIOR no `CHANGELOG.md` |
| **Qualquer coisa que muda o sistema, a documentação ou o processo** | Uma linha em "Não lançado" no `CHANGELOG.md`. Ao fechar uma versão: `src/__init__.py` (`__version__`), o topo do `CHANGELOG.md` e a seção 1 do `DOCUMENTO_PRINCIPAL.md` (conferidos por `test_versao.py`) |
| **Arquitetura, fluxos, telas, dados, configuração ou pastas** | A seção correspondente do `docs/DOCUMENTO_PRINCIPAL.md` (3 a 12) e, se o que funciona mudou, `docs/projeto/ESTADO_DE_FUNCIONAMENTO.md` |

## 6. Checklist antes do commit

- [ ] A mudança cabe no escopo (seção 2) e não contraria nenhuma regra; se contraria, a decisão já está registrada.
- [ ] `python -m pytest -q` passa inteiro.
- [ ] Comportamento novo tem teste; nenhum teste depende do HI-Small, de chave de API ou de rede.
- [ ] Os documentos do mapa de impacto (seção 5) foram atualizados.
- [ ] A mudança tem uma linha em "Não lançado" no `CHANGELOG.md`, com o item do ROADMAP e a regra, quando houver.
- [ ] Nenhum arquivo de `modelos/` teve o fim de linha convertido; scripts `.sh` continuam com LF.
- [ ] Captura trocada → `python scripts/site/preparar_imagens.py` rodou.
- [ ] Nada de `artefatos_ml/`, `artefatos_teste/`, `.env`, `ml_config.local.toml`, dados do IBM AML ou `*.sqlite` no commit.
- [ ] Os textos seguem RN-C (nenhuma afirmação proibida; números com fonte; dados sintéticos ditos).
- [ ] `docs/academico/` não foi alterado.
- [ ] Mensagem de commit no padrão do histórico: tipo em inglês (`feat`, `fix`, `docs`, `refactor`, `test`, `perf`,
      `style`, `build`, `chore`), escopo opcional, descrição em português e `!` quando a mudança quebra algo existente.
