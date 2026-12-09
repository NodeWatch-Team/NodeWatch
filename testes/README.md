# testes: suíte automatizada (pytest)

Testes de tudo o que o NodeWatch promete: regras de negócio, API, pipeline, modelo e documentação. A suíte roda
sem o HI-Small, sem chave de API e sem rede: usa dados sintéticos e pastas temporárias (RN-O06).

## Conteúdo

| pasta | o que cobre |
|---|---|
| `ml/` | Formatos, atributos (lote, incremental e referência por força bruta), inferência, provisionamento, cenários e escolha do modelo, CLI de treino, a pesquisa do HI-Large, o gerador de dados brasileiros e as métricas da trilha do modelo |
| `painel/` | Score, datasets, pipeline, armazenamento e grafo, sessão e acesso local, API, assistente e Sentinel AI, interface e inicialização |
| `documentacao/` | Links, seções e caminhos citados nos `.md`; a documentação contra o código (rotas, limites, testes citados, modelo, contagem); versão do sistema e `CHANGELOG.md`; imagens do site; termos proibidos de comunicação |

**Que arquivo garante quais regras** (os IDs estão na
[seção 9 do documento principal](../docs/DOCUMENTO_PRINCIPAL.md#9-regras-de-negócio)):

| arquivo de teste | componente | regras |
|---|---|---|
| `ml/test_financeiro.py` | `src/ml/preparacao.py` | RN-M02, RN-M03, RN-M10 |
| `ml/test_incremental.py` | `src/ml/incremental.py` | RN-M03, RN-M04 |
| `ml/test_referencia_financeira.py` | referência por força bruta (`ml/referencia_financeira.py`) | RN-M04 |
| `ml/test_inferencia_deterministica.py` | `src/ml/modelos.py`, `previsao.py` | RN-M07 |
| `ml/test_provisionamento.py` | `src/ml/provisionamento.py` e `modelos/` | RN-M06, RN-M11-v2 |
| `ml/test_provisionamento_cenarios.py` | `src/ml/provisionamento.py` com os modelos de dois cenários | RN-M06, RN-M11-v2 |
| `ml/test_cenarios.py` | `src/ml/cenarios.py` (escolha do modelo e pastas de cada cenário) | RN-M13 |
| `ml/test_representacao_g2.py` | representação G2 em `preparacao.py` e `incremental.py` | RN-M04 |
| `ml/test_formatos_e_resultados.py` | `src/ml/formatos.py`, `resultados_oficiais.py` | RN-D01, RN-D07, RN-E08 |
| `ml/test_treino_cli.py` | `src/treino/` | RN-M01, RN-M08-v2, RN-M09-v2 |
| `ml/test_treino_brasil.py` | `src/treino/brasil.py` e `mundos.py` (treino pelos mundos do gerador) | RN-M08-v2, RN-M12, RN-M13 |
| `ml/test_br0.py` | `pesquisa/trilha_modelo/scripts/br0_referencia.py` | (pesquisa; não toca no modelo distribuído) |
| `ml/test_br1.py` | `pesquisa/trilha_modelo/scripts/br1_candidatos.py`, em mundos pequenos, com o congelamento pelo `src/treino/` | (pesquisa; não toca no modelo distribuído) |
| `ml/test_confirmacao_br.py` | `pesquisa/trilha_modelo/scripts/confirmacao_br.py`, em mundos pequenos, com o modelo do IBM distribuído e a conferência cruzada pelo `avaliar --cenario brasil` | (pesquisa; não toca no modelo distribuído) |
| `ml/test_dois_cenarios.py` | `pesquisa/trilha_modelo/scripts/dois_cenarios.py` | (pesquisa; não toca no modelo distribuído) |
| `ml/test_protocolo.py` | `src/treino/protocolo.py` e a opção `separar_por_tentativa` do treino | RN-M08-v2, RN-M09-v2 |
| `ml/test_hi_large_avaliacao.py` | `pesquisa/hi_large/scripts/` | (pesquisa; não toca no modelo distribuído) |
| `ml/test_gerador_brasil.py` | `pesquisa/gerador_brasil/gerar_dados.py` e as métricas da M0 (`pesquisa/trilha_modelo/scripts/`) | RN-C05; o arquivo gerado passa na validação do painel |
| `painel/test_score.py` | `src/painel/score.py` | RN-S01 a RN-S04 |
| `painel/test_ordem_valor_score.py` | ordenação, valor mínimo, ordem no tempo | RN-I02, RN-I03, RN-I08, RN-S02 |
| `painel/test_datasets.py` | `src/painel/datasets.py` | RN-D01 a RN-D04, RN-D08 a RN-D10 |
| `painel/test_pipeline.py` | `src/painel/pipeline.py` | RN-D05, RN-E01, RN-E03 a RN-E08, RN-I10, RN-M01 |
| `painel/test_escolha_modelo.py` | escolha do modelo no pipeline e na API | RN-M13, RN-D05 |
| `painel/test_armazenamento.py` | `src/painel/armazenamento.py` | RN-I01 a RN-I07, RN-I09, RN-M02, RN-S06 |
| `painel/test_sessao_e_acesso.py` | `src/painel/sessoes.py`, `src/seguranca_local.py` | RN-E02 a RN-E04, RN-O01, RN-P04 |
| `painel/test_api_painel.py` | `src/painel/api.py` | RN-D06, RN-E01, RN-E08, RN-O04, RN-P03, RN-S07 |
| `painel/test_assistente_sentinel.py` | `assistente.py`, `contexto_sentinel.py`, `src/sentinel_ia.py` | RN-A01 a RN-A05, RN-A07 |
| `painel/test_sentinel_erros.py` | `src/sentinel_ia.py` (erros e chave) | RN-A05, RN-A06 |
| `painel/test_exibicao.py` | `interface/assets/painel-base.js` (`EXIBIR`) | RN-S08 |
| `painel/test_log_analise.py` | log da execução (`/fluxo`, `painel-log.js`) | RN-E08, RN-S07 |
| `painel/test_interface_revisao.py` | layout da interface e formulário de envio | RN-D02, D10 |
| `painel/test_rotas_e_inicio.py` | rotas, inicializadores e documentos atuais | RN-O02 |
| `painel/test_ambiente_teste.py` | `scripts/ambiente_teste.py` | RN-O06 |
| `documentacao/test_links.py` | links, seções citadas e caminhos em todos os `.md`, exceto os registros | CONTRIBUTING, seção 6 |
| `documentacao/test_coerencia.py` | documento principal (API, limites, regras), `testes/README.md`, versão do modelo e contagem de testes do README | D7, RN-C02 |
| `documentacao/test_versao.py` | `src/__init__.py` (`__version__`), `CHANGELOG.md` e seção 1 do documento principal | D7 |
| `documentacao/test_imagens_do_site.py` | `scripts/site/preparar_imagens.py` e o site | RN-C05 |
| `documentacao/test_comunicacao.py` | servidor, inicializadores, interface, site e guias | RN-C03 |

`conftest.py` (na raiz, em `ml/` e em `painel/`) prepara os dados sintéticos e as pastas temporárias.

## Como usar

```powershell
.venv\Scripts\python.exe -m pytest -q                          # suíte inteira (cerca de 2 minutos)
.venv\Scripts\python.exe -m pytest -q testes/painel            # só o painel
.venv\Scripts\python.exe -m pytest -q testes/documentacao      # só a documentação (segundos)
.venv\Scripts\python.exe -m pytest -q -k sessao                # por nome
```

O CI (`.github/workflows/testes.yml`) roda a suíte no Windows e no Ubuntu, com Python 3.14 e 3.15.

## Regras

- Comportamento novo vem com teste, e o nome da função diz a regra que ele garante.
- Nenhum teste depende do HI-Small, de chave de API ou de rede.
- Mudou um atributo? Mude também `ml/referencia_financeira.py` (RN-M04).
- Uma regra nova cita o teste na coluna "Onde · teste" do catálogo de regras.

## Veja também

- [`ESTADO_DE_FUNCIONAMENTO.md`](../docs/projeto/ESTADO_DE_FUNCIONAMENTO.md): cobertura por módulo e o que só
  pode ser verificado à mão.
