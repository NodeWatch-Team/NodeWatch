# src: código do sistema

Código Python do NodeWatch: o servidor local, a lógica do painel do analista, o núcleo de Machine Learning e o
treino offline. A arquitetura e os fluxos estão no
[documento principal, seções 3 e 4](../docs/DOCUMENTO_PRINCIPAL.md#3-arquitetura).

## Conteúdo

| arquivo ou pasta | o que é |
|---|---|
| `servidor.py` | Servidor Flask: serve o painel (`/`, `/assets`), `/health` e a API; instala e confere o modelo ao iniciar |
| `seguranca_local.py` | Quem pode chamar as rotas `/api`: só host local e mesma origem, sem CORS curinga |
| `sentinel_ia.py` | Sentinel AI: provedores (Gemini e Anthropic), prompts, modos de linguagem e classificação de erros |
| `painel/` | Lógica do painel (tabela abaixo) |
| `ml/` | Núcleo de ML usado pelo painel e pelo treino (tabela abaixo) |
| `treino/` | Treino e avaliação offline, pela linha de comando (tabela abaixo) |

### `painel/`

| módulo | responsabilidade |
|---|---|
| `api.py` | As 24 rotas de `/api/painel` (Blueprint) |
| `sessoes.py` | Sessão da aba: pulso de 15 s, expira sem pulso por 150 s |
| `datasets.py` | Envio sem limite de tamanho, catálogo, validação em blocos, retenção dos 10 enviados |
| `pipeline.py` | Execução da análise em 5 etapas, uma por vez, com progresso, cancelamento e manifesto |
| `armazenamento.py` | SQLite por análise: recorte, páginas, contas prioritárias, grafo e sequências |
| `score.py` | Conversão do valor bruto para 0–1000, faixas e textos de metodologia |
| `assistente.py` | Assistente de dúvidas no modo local: glossário, ajuda e números gravados |
| `contexto_sentinel.py` | Contexto verificado e limitado que vai ao Sentinel AI |
| `sistema.py` | CPU, RAM, latências, vazão e logs sem dados sensíveis |
| `tipologias.py` | Vocabulário das tipologias, só para exibir análises gravadas por versões anteriores |
| `tempo.py`, `util.py` | Relógio, datas e escrita atômica de JSON |

### `ml/`

| módulo | responsabilidade |
|---|---|
| `formatos.py` | Os dois formatos aceitos e o reconhecimento pelo cabeçalho |
| `esquemas.py` | Contratos versionados dos dados e sua validação |
| `ingestao.py` | Leitura e validação do HI-Small para o treino |
| `preparacao.py` | Atributos em lote (treino), nas representações original e G2, motivos verificáveis e pipelines |
| `incremental.py` | Os mesmos atributos, nas duas representações, calculados por estado de conta durante a análise |
| `modelos.py` | Artefato do modelo: preparador e cabeça `lavagem` |
| `previsao.py` | Inferência com o artefato salvo; nada é reajustado |
| `cenarios.py` | Cenários (estrangeiro e brasileiro), pasta de cada modelo e escolha do modelo pelo arquivo (RN-M13) |
| `modelo_ativo.py` | Modelo de cada cenário carregado no processo do servidor |
| `provisionamento.py` | Instala o modelo de cada cenário de `modelos/` em `artefatos_ml/` e confere o SHA-256 |
| `resultados_oficiais.py` | Métricas oficiais lidas dos resultados gravados |
| `config.py` | Configuração do treino (`ml_config.local.toml`) |
| `serializacao.py` | Conversão de NumPy e pandas para JSON |

### `treino/`

| módulo | responsabilidade |
|---|---|
| `cli.py` | Linha de comando: `auditar`, `treinar`, `avaliar`, `prever`, `exemplos`, `tarefas`, `relatorio`, `documentar` |
| `auditoria.py` | Auditoria dos dados do HI-Small, refeita a cada execução |
| `experimentos.py` | Treino com escolha na validação e avaliação única no teste. Com `separar_por_tentativa`, escolhe pela AP sem continuação de tentativa e mede o teste também assim |
| `brasil.py` | Treino e avaliação do modelo do cenário brasileiro a partir dos mundos do gerador (`--cenario brasil`, decisão 0004) |
| `mundos.py` | Leitura de um mundo do gerador brasileiro, conferido com o manifesto dele |
| `avaliacao.py` | Métricas: precisão, recall, F1, average precision, recall@k |
| `protocolo.py` | Protocolo da decisão 0003: continuação de tentativa, blocos de tempo, bootstrap pareado, resumo entre sementes e critério de ganho |
| `relatorio.py` | Gera `docs/ml/RELATORIO_ML.md`, o dicionário de dados e os esquemas |

## Como usar

```powershell
.venv\Scripts\python.exe src/servidor.py                     # painel em http://127.0.0.1:5000/
.venv\Scripts\python.exe -m src.ml.provisionamento           # instala e confere o modelo
.venv\Scripts\python.exe -m src.treino.cli --help            # treino offline (precisa do HI-Small)
```

## Regras

- Nenhuma rota treina ou reajusta o modelo (RN-M01). O treino só existe em `treino/`.
- Mudar um atributo exige mudar `preparacao.py` e `incremental.py` juntos, além da referência dos testes (RN-M04).
- Limites e constantes ficam num lugar só (`score.py`, `GRAFO_*`, `MAX_*`), segundo a diretriz D7.
- Todo comportamento novo tem teste em `testes/`.

## Veja também

- [Documento principal](../docs/DOCUMENTO_PRINCIPAL.md): API (seção 6), dados (7), modelo e score (8) e regras (9).
- [`docs/ml/README.md`](../docs/ml/README.md): protocolo de treino e avaliação.
- [`testes/README.md`](../testes/README.md): que teste cobre cada parte.
