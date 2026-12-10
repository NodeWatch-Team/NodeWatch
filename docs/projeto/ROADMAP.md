# Roadmap do NodeWatch

Versão 1.0, de **07/12/2026**. Lista o que pode ser feito a partir do estado descrito em
[`PANORAMA.md`](PANORAMA.md), já classificado pelo filtro de escopo de
[`ESCOPO_E_DIRETRIZES.md`](ESCOPO_E_DIRETRIZES.md) (seção 4.1). A direção, as dependências entre os itens e os
horizontes estão no [`MAPA_DE_EVOLUCAO.md`](MAPA_DE_EVOLUCAO.md). O que já foi feito, versão a versão, está no
[`CHANGELOG.md`](../../CHANGELOG.md).

| Classe | Significado | O que precisa antes do código |
|---|---|---|
| **A** | Manutenção: deixa o sistema mais fiel às regras | Nada além do teste e dos documentos |
| **B** | Evolução dentro do escopo, sem mudar regra | Descrição no PR |
| **C** | Muda uma regra, o modelo ou o que sai da máquina | Decisão registrada em `docs/decisoes/` |
| **D** | Fora do escopo | Não entra; fica registrado com o motivo |

**Como usar.** Ao pegar um item, ponha seu nome na coluna "Responsável" e a data. Ao terminar, risque a linha e diga
o commit. Item novo entra no horizonte certo, com a classe e as regras afetadas.

---

## 1. Agora: manutenção e coerência (classe A, salvo indicação)

Corrigem as divergências V1 a V12 do panorama. Baixo risco, sem mudar o comportamento acordado.

**Situação em 08/12/2026:** R02 a R08 feitos na branch `Modelagem-RN`; R01, R09 e R10 continuam abertos. R26 a
R30 vieram do diagnóstico de 07/12/2026 ([`ESTADO_DE_FUNCIONAMENTO.md`](ESTADO_DE_FUNCIONAMENTO.md), seção 4): R26 e
R27 e R28 já foram feitos; R29 e R30 continuam abertos. R31, a padronização do repositório, foi feita em 07/12/2026. R32, o histórico de versões e o mapa de evolução, em
08/12/2026.

| ID | Item | Origem | Regras | Classe | Responsável |
|---|---|---|---|---|---|
| R01 | Decidir o texto das faixas: tirar "aprovação automática" e "recusa ou bloqueio" ou justificar mantê-los | V1; RFC, "pontos para validação humana" | RN-P01, RN-S03 | **C** (texto visível de uma regra central) | |
| R02 | ~~Trocar o endereço de download do modelo para o repositório oficial~~ Feito em 07/12/2026: `b3a1eb7` | V2 | RN-M06 | A | branch `Modelagem-RN` |
| R03 | ~~Deixar claro "Grupo 4 (Teoria dos Grafos) e Grupo 1 (LFA)" no README e no site~~ Feito em 07/12/2026: `067ab83` | V3 | RN-C | A | branch `Modelagem-RN` |
| R04 | ~~Corrigir as capas do manual e da apresentação (quatro integrantes) e gerar os PDFs de novo~~ Feito em 07/12/2026: `067ab83` | V4 | RN-C | A | branch `Modelagem-RN` |
| R05 | ~~Atualizar `docs/guias/PAINEL_ANALISTA.md` (contagem de testes, menção a eventos, limitação dos PDFs) e `docs/apresentacao/SITE.md` (fonte "49 e 21", estrutura em 7 blocos)~~ Feito em 07/12/2026: `a760219` | V5, V6 | RN-C02 | A | branch `Modelagem-RN` |
| R06 | ~~Corrigir a ajuda local sobre a Legenda, que hoje fica em Detalhes~~ Feito em 07/12/2026: `e62970d` | V7 | RN-A04 | A | branch `Modelagem-RN` |
| R07 | ~~Fixar as versões principais de `requirements.txt`; documentar `SENTINEL_MODEL` e `ANTHROPIC_API_KEY` no `.env.example`; conferir o modelo padrão da Anthropic~~ Feito em 07/12/2026: `51e8b18`, `911bb83`; o modelo `claude-sonnet-5-5` não foi testado com chave real (ver R09) | V8, V9 | RN-A02, RN-O06 | A | branch `Modelagem-RN` |
| R08 | ~~Integração contínua: GitHub Actions rodando `python -m pytest -q` a cada push e PR~~ Feito em 07/12/2026: `22b7c2f`; o primeiro resultado aparece no GitHub depois do push. Desde o commit `ci: roda os testes em qualquer branch`, todo push dispara a suíte; desde `03b09b6`, em Windows e Ubuntu | V12 | RN-O06 | A | branch `Modelagem-RN` |
| R09 | Confirmar o Sentinel AI com chave real depois da revisão do prompt de 17/11/2026: Gemini e, se a equipe usar, Anthropic com o novo padrão `claude-sonnet-5-5`; registrar a data | Manual 14.4 | RN-A02 a RN-A05 | A | |
| R10 | Ouvir o painel com um leitor de tela (NVDA ou Narrador) e testar `forced-colors` e `prefers-reduced-motion` no navegador | `PAINEL_ANALISTA.md`, Limitações | D10 | A | |
| R26 | ~~Evitar que o ID da conta quebre em três linhas na lista de contas prioritárias em telas de 1280 px~~ Feito em 07/12/2026: `0016f5f`; o ID ocupa a linha inteira e o maior score desce para a linha de baixo | Diagnóstico de 07/12/2026 | D10 | A | branch `Modelagem-RN` |
| R27 | ~~Recapturar `tela-dataset` e `tela-grafo` do site e as capturas de reserva da apresentação (`apresentacao_demo_*.jpg`), que mostram a interface antiga e citam o limite de 256 MB; depois rodar `python scripts/site/preparar_imagens.py`~~ Feito em 08/12/2026: `9c08145`; a `tela-dataset` saiu do site (a versão estática usa `tela-analise`, como a versão React) | Diagnóstico de 07/12/2026 | RN-C02, RN-C05 | A | branch `Modelagem-RN` |
| R28 | ~~Fazer o Assistente no modo local responder às duas partes de uma pergunta com duas intenções (hoje responde a uma só)~~ Feito em 08/12/2026: `6f25aec`; um parágrafo por parte com base, e a pergunta sobre o recorte não é mais desviada para a transação aberta | Diagnóstico de 07/12/2026 | RN-A01 | A | branch `Modelagem-RN` |
| R29 | Preencher o nome do Scrum Master nos diários das Sprints de LFA. Só os autores podem fazer isso; a manutenção não altera os registros de `docs/academico/` | Diagnóstico de 07/12/2026 | — | A | autores |
| R30 | Rodar `iniciar.bat` com duplo clique e `iniciar.sh` em Linux ou macOS; registrar a data | Diagnóstico de 07/12/2026 | D8 | A | |
| R31 | ~~Padronizar o repositório: `docs/` por tipo de leitura, documento principal, estado de funcionamento, READMEs em todas as pastas, `CONTRIBUTING.md`, teste de links~~ Feito em 07/12/2026: [decisão 0002](../decisoes/0002-estrutura-do-repositorio.md), commits `917bc9a` a `9e53699` | Pedido da equipe para o próximo semestre e o TCC | RN-C02 | A | branch `Modelagem-RN` |
| R32 | ~~Numerar as versões do sistema (`src/__init__.py`), criar o histórico de versões com modelo de registro (`CHANGELOG.md`) e o mapa de evolução (`docs/projeto/MAPA_DE_EVOLUCAO.md`)~~ Feito em 08/12/2026, na versão 1.0.1; `test_versao.py` confere a versão | Pedido da equipe | D7 | A | branch `Modelagem-RN` |

## 2. Próximo: evoluções dentro do escopo (classe B)

Não mudam nenhuma regra. Cada uma precisa de teste e dos documentos do mapa de impacto.

| ID | Item | Por que ajuda o analista | Cuidados | Responsável |
|---|---|---|---|---|
| R11 | Exportar o recorte atual (tabela filtrada) em CSV | Levar a fila para o caso de investigação | Exportar só o que a tela já mostra; manter o rótulo oculto enquanto `EXIBIR.rotulo = false` (RN-S08); sem somar moedas (RN-I02) | |
| R12 | Notas do analista por transação ou conta, guardadas no SQLite da análise | Registrar o que já foi conferido | A nota é do analista, nunca entra no modelo (RN-M01, RN-M02); não vai ao Sentinel AI sem autorização (RN-A02) | |
| R13 | Comparar duas análises do histórico (mesma versão de modelo) | Ver o que mudou entre períodos | Só com o mesmo limiar (RN-S04); avisar quando as versões diferem | |
| R14 | Tema claro | Uso em sala e impressão | Precisa de variante da logo para fundo claro; sem biblioteca nova (RN-O05) | |
| R33 | ~~Mostrar a versão do sistema com ele rodando: `/health`, início do servidor, manifesto de cada análise, histórico e detalhe da transação~~ Feito em 08/12/2026; está em "Não lançado" no CHANGELOG e abre a 1.1.0 | Saber com que versão cada análise foi feita; base para comparar análises (R13) e scores entre versões (R22) | Análises antigas não têm o campo e mostram "—" | branch `Modelagem-RN` |
| R34 | ~~**Retreino de referência no HI-Small** ([trilha do modelo](TRILHA_DO_MODELO.md), etapa M0): lote corrigido, separação por tentativa na validação, 5 sementes, medido só na validação, junto com o modelo distribuído~~ Feito em 08/12/2026: AP de validação de 0,472 a 0,498 nas 5 sementes ([relatório](../../pesquisa/trilha_modelo/M0_RELATORIO.md)) | Saber quanto o modelo atual vale e quanto varia; sem isso, nenhuma comparação de modelo pode ser lida | Não consulta nenhum período de teste e não troca o modelo distribuído (RN-M11). A separação por tentativa ficou no script da M0; a opção em `src/treino/` passa para a M1 (R35) | branch `Modelagem-RN` |
| R39 | **Perfil da conta e do par conta→conta** na Investigação: primeira e última transação no arquivo, entradas e saídas por moeda, contrapartes distintas, linha do tempo e histórico do par selecionado | É o que a pessoa analista faz ao abrir um caso: olhar a conta e a relação com cada contraparte | Totais por moeda, nunca somados (RN-I02); só o que está no arquivo (RN-M05); sem score por conta (RN-S06) | |

R11 a R14 ainda **não foram pedidas** por ninguém: estão aqui como exemplos do que cabe no escopo. Só entram se a
equipe quiser. R33 foi pedido em 08/12/2026. R34 e R39 foram propostos em 08/12/2026, na análise do modelo e da
interface pedida pela equipe; também só entram se a equipe escolher.

## 3. Depois: exigem decisão registrada (classe C)

Vêm dos trabalhos futuros já documentados no manual (13.7), no RFC (seção 12), na Sprint 4 (5.3) e na decisão 0001
(4.7). Cada um precisa de uma decisão em `docs/decisoes/` antes do código, e os que mexem no modelo seguem RN-M08-v2 e
RN-M12 (protocolo da [decisão 0003](../decisoes/0003-protocolo-de-treino-e-avaliacao.md)) e RN-M11-v2
([decisão 0004](../decisoes/0004-um-modelo-por-cenario.md)).

| ID | Item | Regras afetadas | Pré-requisito | Valor esperado |
|---|---|---|---|---|
| R15 | **Histórico anterior ao arquivo** no painel (o estado incremental já tem carga inicial e a linha de comando já aceita `--historico`) | RN-M05 | Definir de onde vem o histórico e como o analista o escolhe sem rota que aceite caminho (RN-D08) | Alto: reduz o `historico_incompleto` (no LI-Small, 41% das transações; recall 0,084 contra 0,242) |
| R16 | Medir candidatos congelados pela validação num **período novo** (ex.: HI-Medium), incluindo o XGBoost | RN-M08-v2, RN-M11-v2, RN-M12 | Dados do período novo; XGBoost como dependência só se vencer | Alto: única forma de trocar o modelo com evidência |
| R17 | Escolher o limiar por **custo de erro ou capacidade de investigação** em vez do máximo F1 | RN-S02 (o 701 continua sendo o limiar; o bruto muda) | Custos ou capacidade fornecidos por alguém da área | Médio |
| R18 | **Calibrar** o valor bruto (isotônica ou Platt na validação), mantendo o corte em 701 | RN-S01, RN-S04 | Medir se a leitura das faixas melhora | Médio |
| R19 | **Rever os limites dos motivos** dominados por poucas contas (19.667 e 14.230) | RN-S05 | Proposta de limites e medição de quantos alertas ganham motivo | Médio |
| R20 | Atributos de grafo ainda não medidos (ciclo de 3 saltos com janela, grau distinto em janela), com várias sementes | RN-M03, RN-M04 | Experimento em `pesquisa/atributos_grafo/`; só vai para `src/` com ganho (D2) | Incerto: o último experimento não teve ganho |
| R21 | Reduzir o **viés de ACH** (≈ 87% da lavagem do treino) e investigar os positivos sem padrão (recall 0,02) | RN-M08-v2 | Pesquisa em `pesquisa/` | Alto, mas incerto |
| R22 | Manter scores **comparáveis entre versões** do modelo | RN-S04 | Definir a regra de comparação | Médio |
| R23 | **Explicação por transação** (contribuição de atributos) | RN-S05, RN-A04, RN-O05 se trouxer biblioteca | Medir custo por bloco; deixar claro que é aproximação | Médio |
| R24 | **Fonte ao vivo** de transações (fila ou streaming) em vez de arquivo | RN-P04, RN-E01, RN-E02 | Redesenho da sessão e da execução | Baixo para o objetivo acadêmico |
| R25 | **Avaliação em dados reais** | RN-C01, RN-D11 | Acesso legal a dados, anonimização; preparação na [trilha do modelo](TRILHA_DO_MODELO.md), etapa M7 | Alto, fora do alcance atual |
| R35 | ~~**Protocolo de treino e avaliação registrado** (trilha, M1): separação por tentativa, sementes, registro de uso de cada conjunto, métricas por capacidade de investigação~~ Feito em 09/12/2026: [decisão 0003](../decisoes/0003-protocolo-de-treino-e-avaliacao.md), com a opção `separar_por_tentativa` no treino | RN-M08, RN-M09 (agora RN-M08-v2, RN-M09-v2 e RN-M12) | R34 feito, para justificar com números | Alto: toda medição seguinte passa a ser comparável |
| R36 | **Visão de uma instituição** (trilha, M3): atributos calculados só com as transações em que o banco é origem ou destino, como um banco real vê | RN-M03, RN-M04, RN-M11-v2 se for para o modelo | Medição em `pesquisa/` com pelo menos 3 bancos do HI-Small | Alto: diz quanto o modelo depende de ver todos os bancos, o que nenhum banco vê |
| R37 | **Mais anomalias, conta a conta** (trilha, M4): desvio da conta contra o próprio histórico, perfil do par, detector sem rótulo para os positivos sem padrão, cenários da Carta Circular BCB nº 4.001/2020 como motivos | RN-M03, RN-M04, RN-S05, RN-M11-v2 | Medição em `pesquisa/`; cada sinal entra só com ganho maior que a variação entre sementes (R34) | Alto, mas incerto: hoje o recall nos positivos sem padrão é 0,019 |
| R38 | **Segundo simulador ou gerador** (trilha, M4 e M7): treinar num gerador e testar em outro (SAML-D, AMLGentex) e, depois, um gerador com contexto brasileiro (PIX, TED, boleto, espécie). Começado em 08/12/2026: [gerador brasileiro 0.1.0](../../pesquisa/gerador_brasil/README.md). Em 09/12/2026, o [estudo dos dois cenários](../../pesquisa/trilha_modelo/DOIS_CENARIOS_RELATORIO.md) mostrou que o modelo de cada cenário não serve ao outro e que o gerador precisa de uma versão 0.2.0 (tentativas que atravessam a divisão). A 0.2.0 saiu no mesmo dia; a [BR0](../../pesquisa/trilha_modelo/BR0_RELATORIO.md) mostrou que as transferências isoladas dela são fáceis demais, e a 0.3.0, no mesmo dia, corrigiu isso | RN-M08-v2 e RN-M12 se entrar na avaliação oficial; RN-C01 | Pesquisa em `pesquisa/`; licença de cada conjunto conferida | Médio: mostra se o modelo aprendeu lavagem ou o gerador |
| R40 | **Um modelo por cenário** (estudo dos dois cenários, 09/12/2026): um modelo para o IBM AML e outro treinado em dados brasileiros, com os mesmos atributos (formato trocado por categoria, sem a identidade da moeda), e o painel escolhendo o modelo pelo arquivo | RN-M04 e, pela [decisão 0004](../decisoes/0004-um-modelo-por-cenario.md), aceita em 09/12/2026, RN-M11-v2 e a regra nova RN-M13 (escolha do modelo pelo arquivo) | Decisão 0004 aceita em 09/12/2026; código da etapa 2 feito em 09/12/2026 (representação G2, um manifesto por modelo e escolha pelo arquivo, com testes) e treino a partir dos mundos do gerador em `src/treino/` (`--cenario brasil`); um modelo brasileiro medido com registro antes, feito na [BR0](../../pesquisa/trilha_modelo/BR0_03_RELATORIO.md) em 09/12/2026 (referência de 0,419 no gerador 0.3.0); candidatos brasileiros medidos na [BR1](../../pesquisa/trilha_modelo/BR1_RELATORIO.md) em 09/12/2026 (o treino em três mundos ganhou, com 0,485 contra 0,415, e foi congelado para a confirmação); confirmação única nos mundos 901 a 905 do gerador 0.3.0, [feita](../../pesquisa/trilha_modelo/CONFIRMACAO_BR_RELATORIO.md) em 09/12/2026: o C1 passou, com AP sem continuação de 0,447 contra 0,018 do modelo do IBM; distribuído em `modelos/brasil/` em 09/12/2026 (etapa 4). Falta fechar a versão MAIOR (2.0.0) quando a equipe pedir. Pela decisão, o modelo do IBM fica com os 49 atributos até a M6 | Alto para o cenário brasileiro: antes, o painel não dava nenhum alerta num arquivo brasileiro |

## 4. Ordem sugerida

1. **R01** primeiro: é a única divergência que contradiz a regra central do projeto, e o texto aparece na tela.
2. **R02 a R08** num bloco de manutenção (podem ir em commits separados, um por item).
3. **R09, R10 e R30**: verificações que só pedem tempo de uma pessoa.
4. Depois, a equipe escolhe entre **R15** (maior ganho para o analista sem trocar o modelo) e **R16** (base para
   qualquer troca de modelo).
5. Para o modelo, a ordem está na [trilha de melhoria do modelo](TRILHA_DO_MODELO.md): **R34** primeiro, porque
   mede a variação que todas as comparações seguintes precisam; depois **R35**, e só então R15, R16, R36 e R37.

## 5. Fora do escopo (classe D): já avaliado, não reabrir sem decisão

| Ideia | Por que não | Onde foi decidido |
|---|---|---|
| Bloquear, aprovar ou recusar transações; integrar com banco | O sistema prioriza; a decisão é humana (RN-P01) | README, RFC 4, site bloco 6 |
| Retreinar pela interface | Inferência reproduzível (RN-M01) | RFC 4 |
| Usar rótulo ou tipologias como atributo | Vazamento (RN-M02) | RFC 4.3, manual 8.7 |
| DFS, Kosaraju ou centralidade no score ou no painel; busca global de ciclos | Implementado, medido e descartado: AP +0,003, precisão −2,5 p.p.; nenhuma lavagem nova nas 60 contas medidas | [Decisão 0001](../decisoes/0001-grafos-e-ml.md) |
| Telemetria de rede e fusão rede-transação | Outro problema, sem chave comum nem sobreposição temporal | Decisão 0001; removido em 17/11/2026 |
| Score por conta | Número sem validação (RN-S06) | `armazenamento.py` (`REGRA_CONTAS`) |
| Servidor em rede, multiusuário, produção | Sem autenticação; segurança por ser local (RN-O01) | `PAINEL_ANALISTA.md`, Acesso local |
| Detectar fraude em geral | Outro problema e outros dados (RN-P03) | Manual 1.2 |
