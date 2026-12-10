# Contexto do NodeWatch

Resumo curto para entender o projeto ou para colar no início de uma conversa com um assistente de IA. Para os
detalhes, veja o [documento principal](../DOCUMENTO_PRINCIPAL.md).

**Atualizado em 09/12/2026.**

## O que é

O NodeWatch é um **painel local de priorização de investigações de lavagem de dinheiro**. A pessoa analista envia
um arquivo de transações (CSV ou ZIP). Um Random Forest com atributos calculados só com o passado pontua cada
transação de 0 a 1000. Há um modelo por cenário, escolhido pelos formatos de pagamento do arquivo: o do IBM AML, com
49 atributos, e o brasileiro, com 34. O painel então mostra:
- os alertas (score 701 ou mais), com motivos verificáveis;
- as contas que concentram alertas;
- o grafo da conta em foco.

O sistema **não bloqueia, não aprova e não confirma crime**: o score é ordem de prioridade, não probabilidade. Foi
treinado e avaliado em dados **sintéticos**: o IBM AML HI-Small e, no cenário brasileiro, dados gerados pela própria
equipe.

## Situação

- Protótipo acadêmico que funciona de ponta a ponta numa estação (`127.0.0.1:5000`). Os testes automatizados
  passam.
- O que foi verificado e o que falta: [`ESTADO_DE_FUNCIONAMENTO.md`](ESTADO_DE_FUNCIONAMENTO.md).
- Modelo `lavagem-20261102T083253Z`, com limiar 0,0910 (= score 701). No teste do HI-Small: precisão 0,627, recall
  0,407 e average precision 0,464. Esse período foi consultado três vezes, então os números não são uma avaliação
  inédita. No LI-Small, outro mundo simulado: precisão 0,275, recall 0,200 e average precision 0,175. O que está
  errado no treino e o plano para corrigir: [`TRILHA_DO_MODELO.md`](TRILHA_DO_MODELO.md). Na etapa M0 (08/12/2026),
  só a semente do treino mudou a AP de validação de 0,472 a 0,498.
- Dados brasileiros inventados (PIX, TED, boleto, cartão, espécie) saem do gerador em `pesquisa/gerador_brasil/`. O
  modelo do IBM não serve a eles: nos mundos de confirmação, AP de 0,018 e nenhum alerta.
- Modelo brasileiro `lavagem-brasil-20261209T220530Z`, com limiar 0,2444 (= score 701), distribuído em 09/12/2026
  ([decisão 0004](../decisoes/0004-um-modelo-por-cenario.md)). Treinado em três mundos do gerador e medido uma vez em
  cinco mundos nunca consultados: average precision sem a continuação de tentativas de 0,447, precisão 0,780 e
  recall 0,435 no limiar. Mostra o quanto as regras do gerador são aprendíveis, não o desempenho num banco.
- Trajetória:
  - Teoria dos Grafos (Grupo 4, 1º sem/2026);
  - Linguagens Formais e Autômatos (Grupo 1, 2º sem/2026): o autômato foi descartado e o ML foi a entrega;
  - continua no próximo semestre;
  - vira o TCC, com tema e data a definir.
- Equipe: Caio Winkler Marangoni, Guilherme Lombardi, Ryan dos Santos Veloso e Guilherme Libório Camargo.
  Orientação: Profa. Dra. Andrea Ono Sakai.

## Como está montado

| parte | onde |
|---|---|
| Servidor Flask, acesso só local | `src/servidor.py`, `src/seguranca_local.py` |
| API e lógica do painel (sessão, datasets, pipeline, SQLite, score, assistente) | `src/painel/` |
| Atributos, modelo, previsão, provisionamento | `src/ml/` |
| Treino offline pela linha de comando | `src/treino/` (`python -m src.treino.cli`) |
| Interface (React 18 vendorizado, sem build) | `interface/` |
| Modelo distribuído com SHA-256 | `modelos/` |
| Testes (pytest, sem HI-Small, sem chave, sem rede) | `testes/` |
| Documentação do sistema | `docs/` (índice em [`docs/README.md`](../README.md)) |
| Material das disciplinas, separado | `docs/academico/` |

## Regras que não podem ser quebradas

O catálogo completo é a seção 9 do documento principal. As principais:
- **Comunicação:**
  - não dizer "detecta fraude" nem "probabilidade de lavagem";
  - o modelo não usa DFS, Kosaraju nem centralidade (decisão 0001).
- **Modelo:**
  - nenhuma tela ou rota treina o modelo;
  - rótulo e tipologias nunca são atributos;
  - os atributos são *point-in-time*;
  - as versões em lote e incremental dos atributos dão o mesmo resultado;
  - treino e avaliação seguem o protocolo da decisão 0003: registro antes, separação por tentativa, 5 sementes e
    ganho só acima da variação entre sementes.
- **Score e alerta:**
  - alerta só quando score ≥ 701, ou seja, valor bruto ≥ limiar;
  - não existe score por conta.
- **Execução:**
  - só o clique em Analisar roda o modelo;
  - a sessão da aba controla o uso e não é login;
  - nada é retomado sozinho.
- **Segurança e assistente:**
  - acesso só local;
  - os logs não guardam dados sensíveis;
  - o Sentinel AI só é usado com chave e com autorização na aba.

## Como trabalhar no repositório

- Branch atual de trabalho: `Modelagem-RN`. Não abrir PR para a `main` sem a equipe decidir.
- Antes de propor algo: [`ESCOPO_E_DIRETRIZES.md`](ESCOPO_E_DIRETRIZES.md).
  - O filtro de escopo tem as classes A a D.
  - Mudar uma regra exige uma decisão registrada em `docs/decisoes/`.
- Antes de cada commit, rode `python -m pytest -q` e siga o checklist da seção 6 do mesmo documento.
- Cuidados com arquivos:
  - não converter o fim de linha de `modelos/`, porque o SHA-256 muda;
  - os `.sh` ficam em LF;
  - depois de trocar uma captura, rode `python scripts/site/preparar_imagens.py`.
- Cuidados com registros:
  - os registros de `docs/academico/` e de `pesquisa/` não se reescrevem;
  - as decisões só ganham nota datada no topo.
- Nunca commitar `.env`, `artefatos_ml/`, `artefatos_teste/`, `ml_config.local.toml`, os dados do IBM AML nem
  `*.sqlite`.
- Padrão de commit: Conventional Commits, com o tipo em inglês e a descrição em português.
- O que fazer depois: [`ROADMAP.md`](ROADMAP.md), item por item, e [`MAPA_DE_EVOLUCAO.md`](MAPA_DE_EVOLUCAO.md), a
  direção e a ordem. Para o modelo: [`TRILHA_DO_MODELO.md`](TRILHA_DO_MODELO.md).
- O que mudou em cada versão: [`CHANGELOG.md`](../../CHANGELOG.md). Toda mudança ganha uma linha em "Não lançado".
