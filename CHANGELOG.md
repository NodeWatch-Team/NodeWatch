# Histórico de versões do NodeWatch

O que mudou de uma versão do sistema para a seguinte. Consulte antes de atualizar uma instalação, de apresentar o
projeto ou de comparar resultados de versões diferentes. Atualize a cada mudança, como explica a seção
[Como atualizar](#como-atualizar).

**Versão atual do sistema: 1.0.1**, de 08/12/2026. A versão também está em `src/__init__.py` (`__version__`) e na
seção 1 do [documento principal](docs/DOCUMENTO_PRINCIPAL.md#1-identificação). O teste
`testes/documentacao/test_versao.py` confere que os três lugares batem.

As versões anteriores a 1.0.1 foram reconstruídas do histórico do Git em 08/12/2026. Antes disso o projeto não
numerava versões.

## Como ler

Cada versão tem um número `MAIOR.MENOR.CORREÇÃO`. O número sobe de acordo com a classe mais alta de mudança que a
versão traz. As classes são as do filtro de escopo de
[`ESCOPO_E_DIRETRIZES.md`](docs/projeto/ESCOPO_E_DIRETRIZES.md), seção 4.1.

| classe mais alta da versão | número que sobe | exemplos |
|---|---|---|
| **C**: muda uma regra, o modelo ou o que sai da máquina, ou remove algo que já existia (commit com `!`) | MAIOR: 1.4.2 → **2.0.0** | trocar o modelo ou o limiar; mudar a escala, as faixas ou os motivos; remover uma tela ou uma rota |
| **B**: acrescenta uma função sem mudar nenhuma regra | MENOR: 1.4.2 → 1.**5**.0 | exportar o recorte em CSV (R11); notas do analista (R12) |
| **A**: corrige defeito, texto, documentação, teste, CI ou dependência | CORREÇÃO: 1.4.2 → 1.4.**3** | corrigir a quebra do ID da conta (R26); reorganizar `docs/` |

Classe D não entra no sistema e por isso nunca aparece aqui.

Antes da 1.0.0 (versões 0.x) o número subia a cada etapa do projeto, porque as classes só foram definidas em
07/12/2026.

**Três versões diferentes, que não se confundem:**
- **versão do sistema** (este arquivo): `1.0.1`;
- **versão do modelo**, que vem do treino e está em `modelos/MANIFESTO_MODELO.json`: `lavagem-20261102T083253Z`.
  Trocar o modelo é classe C, então sempre abre uma versão MAIOR do sistema;
- **versão de um documento**, como "Versão 1.0, de 07/12/2026" no topo do documento principal: diz só quando aquele
  texto foi revisto por inteiro.

Cada versão traz uma ficha e as mudanças agrupadas:

| parte | o que diz |
|---|---|
| **Ficha** | classe mais alta, modelo em uso, testes, primeiro e último commit, e onde a versão está (`main` ou outra branch) |
| **Adicionado** | o que passou a existir |
| **Alterado** | o que existia e passou a funcionar de outro jeito |
| **Corrigido** | defeitos corrigidos, com o item do ROADMAP |
| **Removido** | o que deixou de existir |
| **Documentação e processo** | documentos, testes de documentação, CI e padrões do repositório |
| **Regras e decisões** | regras de negócio que mudaram (RN-xx) e decisões registradas. Sempre presente, mesmo que seja "nenhuma regra mudou" |
| **Ao atualizar** | o que quem já usa o sistema precisa fazer. Sempre presente, mesmo que seja "nada" |

Para ver os commits de uma versão: `git log --oneline <primeiro>^..<último>`, com os dois commits da ficha.

## Como atualizar

**Durante o trabalho, a cada commit que muda o sistema, a documentação ou o processo:**
1. Acrescente uma linha na seção [Não lançado](#não-lançado), na parte certa (Adicionado, Alterado…).
2. Escreva do ponto de vista de quem usa ou mantém o sistema: o que mudou e onde. Cite o item do ROADMAP (`R26`) e
   a regra (`RN-S03`) quando houver.
3. Uma mudança só em teste interno, sem efeito para quem usa ou mantém, não precisa de linha.

**Ao fechar uma versão.** Feche quando o trabalho for para a `main`, ao fim de cada entrega (semestre,
apresentação, TCC) ou ao terminar uma mudança de classe C, que sempre fecha uma versão própria.
1. Escolha o número pela classe mais alta do que está em "Não lançado" (tabela acima).
2. Troque o título "Não lançado" por `## X.Y.Z · dd/mm/aaaa · título curto` e preencha a ficha com o modelo abaixo.
3. Atualize o número em `src/__init__.py` (`__version__`), na linha "Versão atual do sistema" deste arquivo e na
   seção 1 do documento principal.
4. Abra uma seção "Não lançado" nova, vazia, acima da versão fechada.
5. Revise o "Onde estamos" do [mapa de evolução](docs/projeto/MAPA_DE_EVOLUCAO.md#2-onde-estamos).
6. Rode `python -m pytest -q testes/documentacao`.
7. Quando a versão chegar à `main`, marque o commit com uma tag anotada: `git tag -a vX.Y.Z -m "NodeWatch X.Y.Z"`.

**Versão fechada não se reescreve.** Um erro encontrado depois entra como nota datada no começo da versão, por
exemplo "Correção em 10/12/2026: o modelo citado estava errado; o certo é…". O texto original fica.

### Modelo de uma versão

~~~markdown
## X.Y.Z · dd/mm/aaaa · Título curto

Uma ou duas frases: o que esta versão muda para quem usa o painel ou mantém o sistema.

| | |
|---|---|
| **Classe mais alta** | A, B ou C |
| **Modelo** | `lavagem-…` (o mesmo da versão anterior, ou trocado: por quê e com qual decisão) |
| **Testes** | N passando no Windows e no Ubuntu (CI) |
| **Commits** | de `aaaaaaa` a `bbbbbbb` |
| **Onde está** | `main`, ou a branch e o que falta para chegar à `main` |

### Adicionado
- O que passou a existir (R11).

### Alterado
- O que mudou de comportamento.

### Corrigido
- Defeito corrigido (R26).

### Removido
- O que deixou de existir e o que usar no lugar.

### Documentação e processo
- Documentos novos ou reorganizados, CI, testes de documentação.

### Regras e decisões
- RN-xx: como era e como ficou (decisão NNNN). Ou: nenhuma regra mudou.

### Ao atualizar
- O que fazer numa instalação existente (reinstalar dependências, rodar o provisionamento…). Ou: nada.
~~~

Deixe de fora as partes sem conteúdo, menos "Regras e decisões" e "Ao atualizar".

---

## Não lançado

### Adicionado
- A versão do sistema aparece com ele rodando (R33). Ela fica:
  - no `/health` (campo `version`);
  - na primeira linha do início do servidor;
  - no manifesto de cada análise nova (`versao_sistema`);
  - no histórico de análises;
  - em Dados técnicos, no detalhe da transação.
- Análises gravadas antes desta mudança abrem normalmente e mostram "—" no lugar da versão.
- Gerador de dados inventados com contexto brasileiro, versão 0.1.0, em
  [`pesquisa/gerador_brasil/`](pesquisa/gerador_brasil/README.md) (R38, etapa M7 da trilha). Gera PIX, TED, boleto,
  cartão e espécie em real, cadastro de clientes, casos legítimos que parecem suspeitos e seis tipologias. Também
  gera a visão de um banco só. Não muda o painel nem o modelo.
- Protocolo de treino e avaliação no código (R35, decisão 0003): `src/treino/protocolo.py` e a opção
  `separar_por_tentativa` do treino. Ligada, ela escolhe a configuração pela AP de validação sem a continuação de
  tentativas e mede o teste também assim. Fica desligada por padrão, e o treino do modelo distribuído não muda.
- Um modelo por cenário no código (R40, etapa 2 da [decisão 0004](docs/decisoes/0004-um-modelo-por-cenario.md)):
  - representação G2 dos atributos (34 colunas, formato por categoria, sem a identidade da moeda) nas duas
    implementações, a do lote e a incremental, conferidas contra a mesma referência (RN-M04);
  - `src/ml/cenarios.py`: os cenários estrangeiro e brasileiro, a pasta de cada modelo e a escolha do modelo pelos
    formatos de pagamento do arquivo (RN-M13);
  - provisionamento com um manifesto por modelo: o brasileiro, quando houver, fica na subpasta `brasil` de
    `modelos/` e de `artefatos_ml/`, baixa por `NODEWATCH_MODELO_URL_BRASIL` e é distribuído com `--cenario brasil`. A falha de
    um modelo não mexe no outro;
  - no painel, cada análise usa o modelo do cenário do arquivo, e o cenário aparece no log, na Visão geral, em Dados
    técnicos e no manifesto (`modelo.cenario`, `modelo.escolha`). Com mais de um modelo, a validação já mostra o
    modelo previsto, e o rodapé do menu mostra quantos modelos há;
  - com só o modelo do IBM, que é o caso hoje, o painel dá os mesmos scores e a mesma mensagem de início de antes.
    Nenhum modelo brasileiro foi distribuído.
- Treino do modelo brasileiro a partir dos mundos do gerador (R40, decisão 0004): `treinar --cenario brasil` e
  `avaliar --cenario brasil`, com a seção `[brasil]` do `ml_config.local.toml`. Segue o protocolo da decisão 0003,
  com a separação por tentativa sempre ligada, a representação G2 e o real como moeda base. O modelo vai para
  `artefatos_ml/brasil/`, e o do IBM não muda. O treino confere o SHA-256 de cada mundo com o manifesto do gerador
  e recusa os mundos de confirmação (901 a 905 do gerador 0.3.0). A avaliação só aceita mundos que não entraram no
  treino, e o painel mostra essas métricas como "mundos de avaliação do gerador". A grade ganhou a opção
  `referencia`, só com a Random Forest do modelo distribuído, que é o padrão do cenário brasileiro.
- **Modelo do cenário brasileiro distribuído** (R40, etapa 4 da
  [decisão 0004](docs/decisoes/0004-um-modelo-por-cenario.md)), em `modelos/brasil/`:
  `lavagem-brasil-20261209T220530Z`, com 34 atributos e limiar 0,2444 (= score 701). É o candidato da BR1, sem
  novo treino, confirmado uma vez nos mundos 901 a 905 do gerador 0.3.0: AP sem continuação de 0,447 (intervalo de
  0,407 a 0,502), precisão 0,780 e recall 0,435 no limiar. Um arquivo com PIX, TED, boleto, cartão e espécie passa a
  usar esse modelo; com o modelo do IBM, ele não recebia nenhum alerta. Um arquivo do IBM AML continua com o modelo
  do IBM e os mesmos scores. O início do servidor mostra uma linha para cada modelo.

### Alterado
- Métricas históricas do painel (Operação): quando a avaliação do modelo traz a AP sem a continuação de tentativas,
  ela aparece num conjunto próprio, marcado como métrica principal (RN-M09-v2). Hoje isso vale para o modelo
  brasileiro; as do modelo do IBM não mudam.
- Assistente de dúvidas: o contexto e as instruções do Sentinel AI citam os dados de treino do modelo usado na
  análise, e não mais só o HI-Small (RN-C01).
- Gerador brasileiro 0.2.0 (R38). Cada tentativa de lavagem tem duração própria, de horas a três semanas: na 0.1.0,
  quatro tipologias se espalhavam pelo período inteiro, e de 73% a 88% dos positivos da validação eram continuação
  de tentativas. Agora são 16% no mundo de conferência. Também gera transferências de lavagem isoladas, sem
  tipologia (`--fracao-isolada`, 30% das transações de lavagem), e o manifesto traz a duração das tentativas. A mesma
  semente gera outro mundo; o estudo dos dois cenários só se repete com a 0.1.0 (commit `7e50fde`), e o script dele
  para com outra versão.
- Gerador brasileiro 0.3.0 (R38): a transferência isolada copia o formato e o valor de uma transferência normal da
  própria conta de origem. Na 0.2.0, as isoladas de pessoa física tinham valor alto demais e usavam TED, e um modelo
  achava a maioria delas (BR0). A primeira rodada da BR0 só se repete com a 0.2.0 (commit `55f874c`).

### Documentação e processo
- Trilha de melhoria do modelo ([`docs/projeto/TRILHA_DO_MODELO.md`](docs/projeto/TRILHA_DO_MODELO.md)), ainda como
  proposta: os dez problemas conhecidos no treino e na avaliação (P1 a P10), os princípios para medir daqui em
  diante, o papel de cada um dos seis conjuntos do IBM AML e as etapas M0 a M7.
- Os números do modelo deixam de dizer "avaliado uma vez" e "teste congelado" sem ressalva. O README, o documento
  principal, o CONTEXTO, o README de ML, o estado de funcionamento e o site dizem que o período de teste foi
  consultado três vezes e mostram também o resultado no LI-Small (precisão 0,275, recall 0,200, AP 0,175).
- `CONTRIBUTING.md` ganhou a regra "Escrever sem ambiguidade" (seção 5) e o item correspondente no checklist.
- ROADMAP: itens propostos R34 (retreino de referência, B), R35 a R38 (protocolo, visão de uma instituição, mais
  anomalias e segundo simulador, C) e R39 (perfil da conta e do par, B). O mapa de evolução ganhou nota datada que
  liga as frentes F4, F6 e F7 à trilha.
- Etapa M0 da trilha feita (R34), com registro commitado antes do treino, script, resultado e
  [relatório](pesquisa/trilha_modelo/M0_RELATORIO.md). Só pela semente do treino, a AP de validação vai de 0,472 a
  0,498. A trilha ganhou nota datada, e o README, o documento principal, o CONTEXTO, o README de ML e o estado de
  funcionamento passaram a citar essa faixa.
- Estudo dos dois cenários (R38), com registro commitado antes do treino, script, resultado e
  [relatório](pesquisa/trilha_modelo/DOIS_CENARIOS_RELATORIO.md). Pergunta se um mesmo modelo serve ao IBM AML e ao
  cenário brasileiro do gerador. O modelo de cada cenário não serve ao outro, e o modelo treinado com os dois juntos
  perdeu no IBM. Tirar a identidade da moeda e trocar o formato por categoria não custou nada no IBM. O ROADMAP
  ganhou o item proposto R40 (um modelo por cenário, C). O painel e o modelo distribuído não mudaram.
- BR0, referência do modelo brasileiro no gerador 0.2.0 (R40), com registro commitado antes do treino, script,
  resultado e [relatório](pesquisa/trilha_modelo/BR0_RELATORIO.md). AP sem continuação de 0,556, com amplitude de
  0,035 entre sementes; o modelo do IBM fica em 0,035 nos mesmos dados. As transferências isoladas do gerador ficaram
  fáceis demais, e a correção fica para uma versão 0.3.0.
- Segunda rodada da BR0, no gerador 0.3.0, com registro antes e
  [relatório](pesquisa/trilha_modelo/BR0_03_RELATORIO.md). A referência do cenário brasileiro passa a ser 0,419
  (amplitude de 0,056), e as transferências isoladas ficaram difíceis (recall de 0,003 a 0,006), como os positivos
  sem padrão do IBM. Pela regra registrada, a decisão do R40 pode ser escrita.
- BR1, candidatos do modelo brasileiro (R40, etapa 1 da decisão 0004), com registro e script commitados antes do
  treino, resultado e [relatório](pesquisa/trilha_modelo/BR1_RELATORIO.md). Dos quatro candidatos, só o treino em
  três mundos do gerador ganhou da referência, com AP sem continuação de 0,485 contra 0,415. Ele foi congelado pelo
  `src/treino/` para a confirmação nos mundos 901 a 905, fora do painel e de `modelos/`. O modelo distribuído não
  mudou.
- Confirmação única do modelo brasileiro (R40, etapa 3 da decisão 0004), com registro e script commitados antes de
  gerar os mundos 901 a 905, resultado e [relatório](pesquisa/trilha_modelo/CONFIRMACAO_BR_RELATORIO.md). O
  candidato congelado na BR1 passou, com AP sem continuação de 0,447 contra 0,018 do modelo do IBM, que não deu
  nenhum alerta nesses mundos. A distribuição é a etapa 4. O modelo distribuído não mudou.
- Com a distribuição do modelo brasileiro, o README, o documento principal, o CONTEXTO, o estado de funcionamento, o
  manual (1.3, passo 6, 8.3, 8.6 e a nova 13.8), o guia do painel, o README de ML, o de `modelos/` e o `CLAUDE.md`
  passaram a citar os dois modelos. A apresentação ganhou a nota de 09/12/2026, a pergunta 19 (dados brasileiros)
  e o lembrete 6. O site ganhou, no Bloco 2, o modelo brasileiro com os números da confirmação, e cita os dois
  modelos no resumo, no escopo, no pipeline, no score e nas limitações. Os dois PDFs foram gerados de novo. O
  `.gitattributes` protege o fim de linha dos arquivos de `modelos/brasil/`.
- Skills da equipe para o Claude Code, no plugin `nodewatch` do repositório privado `NodeWatch-Team/nodewatch-skills`
  ([`CONTRIBUTING.md`](CONTRIBUTING.md), seção 10). São seis: avaliar o escopo, validar antes do commit (com um
  conferidor de arquivos proibidos, fim de linha, registros, termos e selo de testes), estudo registrado,
  distribuir modelo, PDFs e site, e fechar versão. O `.claude/settings.json` declara o marketplace e liga o plugin;
  as skills não ficam neste repositório, que é público. O `.gitignore` passa a ignorar o
  `.claude/settings.local.json`.

### Regras e decisões
- [Decisão 0003](docs/decisoes/0003-protocolo-de-treino-e-avaliacao.md), de 09/12/2026: a RN-M08 e a RN-M09 foram
  substituídas pela RN-M08-v2 e pela RN-M09-v2, e foi criada a RN-M12. É o protocolo de treino e avaliação (etapa
  M1 da trilha), para o cenário estrangeiro e para o brasileiro. O modelo distribuído e o painel não mudaram.
- [Decisão 0004](docs/decisoes/0004-um-modelo-por-cenario.md), de 09/12/2026 (R40): um modelo por cenário,
  estrangeiro e brasileiro. A RN-M11 foi substituída pela RN-M11-v2, e foi criada a RN-M13, a escolha do modelo pelos
  formatos de pagamento do arquivo. A RN-M13 foi implementada no mesmo dia (veja "Adicionado"); o modelo
  distribuído não mudou.
- Com o modelo brasileiro distribuído (etapa 4 da decisão 0004), o porquê da RN-P03 e a ressalva da RN-C01 passaram
  a citar também o gerador da equipe, como a decisão previa. O texto das regras não mudou de sentido.
- Até a decisão 0003, tudo aqui era de classe B (versão 1.1.0). As decisões 0003 e 0004 são de classe C, que sobe o número MAIOR
  e, pela seção "Como atualizar", fecha uma versão própria. A equipe escolhe ao fechar: a 1.1.0 com as mudanças de
  classe B e depois a 2.0.0 com a decisão, ou tudo junto na 2.0.0.

### Ao atualizar
- Quem treina: o `ml_config.local.toml` aceita `separar_por_tentativa` (padrão `false`). Treino de candidato novo
  usa `true` e precisa de `padroes` configurado.
- Quem treina o modelo brasileiro: gere os mundos com `pesquisa/gerador_brasil/gerar_dados.py --saida <pasta>` e
  aponte `[brasil].mundos_treino` e `mundos_avaliacao` para as pastas. O `ml_config.exemplo.toml` mostra a seção.
- Quem usa: depois de atualizar o repositório, o próximo início do servidor (ou
  `python -m src.ml.provisionamento`) instala o modelo brasileiro em `artefatos_ml/brasil/`, conferido pelo SHA-256.
  Sem o arquivo, ele é baixado de `NODEWATCH_MODELO_URL_BRASIL` ou do endereço do manifesto. Um modelo brasileiro
  treinado na própria máquina em `artefatos_ml/brasil/` não é sobrescrito. As análises gravadas antes abrem
  normalmente, e as de arquivos do IBM AML dão os mesmos scores.
- Quem desenvolve com o Claude Code: ao abrir o repositório e confiar na pasta, o Claude Code oferece o plugin
  `nodewatch`. Para instalar, o Git precisa clonar `NodeWatch-Team/nodewatch-skills` sem pedir senha (seção 10 do
  `CONTRIBUTING.md`). Quem não tem acesso ao repositório privado continua trabalhando normalmente, sem as skills.

---

## 1.0.1 · 08/12/2026 · Padronização do repositório e correções

Não muda o modelo nem as regras. Corrige os defeitos achados no panorama e no diagnóstico de 07/12/2026, organiza a
documentação para o próximo semestre e o TCC, passa a rodar os testes no GitHub e cria este histórico.

| | |
|---|---|
| **Classe mais alta** | A |
| **Modelo** | `lavagem-20261102T083253Z`, o mesmo da 1.0.0 |
| **Testes** | 399 passando no Windows. No Ubuntu (WSL), a suíte passou com 3 testes pulados por falta do Node |
| **Commits** | de `3f46884` ao commit que criou este histórico |
| **Onde está** | branch `Modelagem-RN`; ainda não foi para a `main`, que está na 1.0.0 |

### Adicionado
- Integração contínua: o GitHub Actions roda a suíte a cada push, em qualquer branch, no Windows e no Ubuntu, com
  Python 3.14 e 3.15 (R08). O primeiro resultado aparece depois do push.
- Testes de documentação em `testes/documentacao/`:
  - links, seções citadas e caminhos de todos os `.md`;
  - a documentação contra o código: rotas, limites, testes citados nas regras, versão do modelo e contagem de
    testes;
  - imagens do site;
  - termos proibidos (RN-C03);
  - versão do sistema e este histórico.
- Versão do sistema em `src/__init__.py` e este `CHANGELOG.md`.

### Alterado
- `requirements.txt` prende as dependências do servidor à versão principal testada (R07).
- O Sentinel AI usa `claude-sonnet-5-5` como modelo padrão da Anthropic. `SENTINEL_MODEL` e `ANTHROPIC_API_KEY`
  passaram a constar do `.env.example` (R07). O novo padrão ainda não foi testado com chave real (R09).
- O site e a apresentação ganharam capturas da interface atual. A tela de envio de dataset saiu do site, e a versão
  estática usa a tela da análise, como a versão interativa (R27).

### Corrigido
- O modelo é baixado do repositório oficial do NodeWatch (R02, RN-M06).
- A ajuda do Assistente no modo local e o prompt do Sentinel AI usam os nomes atuais da tela. A Legenda fica em
  Detalhes (R06).
- O inicializador do Windows deixou de citar o chat antigo, removido na 1.0.0.
- O banner do servidor e o do inicializador deixaram de descrever o sistema como análise de fraudes (RN-C03).
- O script de imagens do site não troca mais capturas atuais por telas antigas.
- Em telas de 1280 px, o ID da conta não quebra mais em várias linhas na lista de contas prioritárias (R26).
- O Assistente no modo local responde a cada parte de uma pergunta com duas intenções. Uma pergunta sobre o recorte
  não é mais desviada para a transação aberta (R28, RN-A01).
- O teste de limite de envio deixou de depender do fim de linha do Windows.

### Documentação e processo
- `docs/` organizada por tipo de leitura, com pastas acadêmicas nomeadas pela disciplina e `docs/academico/tcc/`
  preparada (decisão 0002, R31). Onde cada arquivo estava antes: [`docs/README.md`](docs/README.md#caminhos-antigos).
- Documentos novos:
  - [`DOCUMENTO_PRINCIPAL.md`](docs/DOCUMENTO_PRINCIPAL.md), com arquitetura, fluxos, telas, API, dados, pastas e o
    catálogo das regras de negócio;
  - [`ESTADO_DE_FUNCIONAMENTO.md`](docs/projeto/ESTADO_DE_FUNCIONAMENTO.md);
  - [`CONTEXTO.md`](docs/projeto/CONTEXTO.md);
  - [`PANORAMA.md`](docs/projeto/PANORAMA.md);
  - [`ESCOPO_E_DIRETRIZES.md`](docs/projeto/ESCOPO_E_DIRETRIZES.md);
  - [`ROADMAP.md`](docs/projeto/ROADMAP.md);
  - [`MAPA_DE_EVOLUCAO.md`](docs/projeto/MAPA_DE_EVOLUCAO.md).
- Padrões e READMEs:
  - [`CONTRIBUTING.md`](CONTRIBUTING.md) e [`CLAUDE.md`](CLAUDE.md);
  - um README em cada pasta;
  - o README da raiz, mais detalhado.
- Equipe corrigida: quatro integrantes. O README e o site explicam os dois números do grupo, Grupo 4 em Grafos e
  Grupo 1 em LFA. Os PDFs do manual e da apresentação foram gerados de novo (R03, R04).
- O guia do painel e a documentação do site foram atualizados ao sistema atual (R05).

### Regras e decisões
- Nenhuma regra mudou. As regras foram catalogadas pela primeira vez, com identificadores estáveis (RN-P a RN-C),
  na seção 9 do documento principal.
- [Decisão 0002](docs/decisoes/0002-estrutura-do-repositorio.md): estrutura do repositório.

### Ao atualizar
- Instale as dependências de novo: `python -m pip install -r requirements.txt`.
- Links antigos para arquivos de `docs/`: consulte o mapa de caminhos em [`docs/README.md`](docs/README.md#caminhos-antigos).
- Análises e datasets já gravados continuam válidos. O modelo não mudou.

---

## 1.0.0 · 18/11/2026 · Painel do analista como entrega de LFA

O painel do analista passa a ser a única interface, com o modelo de lavagem no centro. Saem do sistema a interface
antiga, a linha de comando de grafos e a telemetria de rede. É a versão que está na `main`.

| | |
|---|---|
| **Classe mais alta** | C |
| **Modelo** | `lavagem-20261102T083253Z`, reempacotado só com a cabeça `lavagem` (de 38,8 MB para 3,0 MB). Os scores são idênticos |
| **Testes** | 319 passando (contagem feita em 08/12/2026 sobre a `main`) |
| **Commits** | de `db317f9` a `5453187` |
| **Onde está** | `main` |

### Adicionado
- Design system com o tema Carbon, navegação por vistas e menu lateral recolhível.
- Grafo da conta em foco com zoom, arrasto, disposições, grupos, inspetor e estado de carregamento.
- Acompanhamento único das etapas da análise, log da execução em painel na largura toda e métricas da execução em
  quatro blocos.
- Legenda geral dentro da vista Detalhes.
- Inferência determinística e log estável.
- Ambiente de teste local do painel (`scripts/ambiente_teste.py`).
- O provisionamento passa a atualizar sozinho a cópia de uma versão distribuída anterior do modelo.
- Site:
  - pipeline e vistas do painel interativos, em abas;
  - vídeo pitch;
  - artigo em 7 blocos;
  - camada visual nova, mais leve no celular.
- [Decisão 0001](docs/decisoes/0001-grafos-e-ml.md), com o experimento que mediu grafos contra ML.

### Alterado
- O envio de datasets deixou de ter limite de tamanho. Antes eram 256 MB enviados e 2 GB descompactados.
- O envio aceita só o arquivo de transações. Tipologias aparecem só nas análises antigas que as gravaram.
- Novos locais no código:
  - servidor em `src/servidor.py`;
  - API em `src/painel/api.py`;
  - sessões em `src/painel/`;
  - treino em `src/treino/`.
- Inicializadores unificados em `iniciar.bat` e `iniciar.sh`.
- Outros lugares novos:
  - a avaliação do modelo fica em `modelos/resultados/`;
  - os exemplos inventados, em `dados/exemplos/`;
  - os estudos, em `pesquisa/`.
- Manual, apresentação e README reescritos para o sistema atual. O RFC e as Sprints de LFA passaram a descrever ML
  com grafo temporal.

### Removido
Cada item abaixo quebra o uso anterior.
- A interface antiga (`/legado`) e o chat `/api/chat`.
- As rotas `/api/ml` e o processamento de eventos.
- A linha de comando de grafos e os algoritmos que só ela usava: DFS, Kosaraju, centralidade, fan-in e fan-out.
- O módulo didático de telemetria de rede e a fusão entre rede e transação.
- O arquivo de padrões e a etapa de tipologias da análise.
- Scripts de push e de execução redundantes e guias de execução duplicados.

### Regras e decisões
- Decisão 0001: o grafo entra como contexto temporal da conta em foco. A busca global de ciclos e de componentes
  fica fora do score e do painel (hoje RN-I05).
- O que mudou desde a especificação-base (RFC v1.0, de 15/11/2026) está na seção 2.3 de
  [`ESCOPO_E_DIRETRIZES.md`](docs/projeto/ESCOPO_E_DIRETRIZES.md#23-o-que-mudou-desde-a-especificação-base-rfc-v10-15112026).
- As regras só foram catalogadas na 1.0.1. Esta é a versão que elas descrevem.

### Ao atualizar
- Os endereços `/legado`, `/api/chat` e `/api/ml` deixaram de existir. Use o painel em `/`.
- Inicie pelo `iniciar.bat`, pelo `iniciar.sh` ou com `python src/servidor.py`.
- A cópia do modelo em `artefatos_ml/` é atualizada sozinha pelo provisionamento.

---

## 0.4.0 · 13/11/2026 · Painel do analista, modelo distribuído e site

| | |
|---|---|
| **Classe mais alta** | — (as classes ainda não existiam) |
| **Modelo** | `lavagem-20261102T083253Z`, distribuído pela primeira vez junto com as cabeças de rede (38,8 MB) |
| **Testes** | não registrado |
| **Commits** | de `b7ed356` a `958e8bd` |
| **Onde está** | `main` (histórico) |

### Adicionado
- O painel do analista, com backend e interface novos, servido em `/`. A interface antiga ficou em `/legado`.
- Análise de datasets com detecção do formato, IBM ou português.
- Acesso restrito à máquina local (`src/seguranca_local.py`).
- Inicializador rápido para Windows, que oferece configurar a `GEMINI_API_KEY` e prepara o modelo antes de abrir o
  painel.
- O site de apresentação estático e o script que prepara as imagens dele.
- O modelo distribuído em `modelos/`, com manifesto SHA-256, e a instalação e a conferência dele ao iniciar o
  servidor.
- Sentinel AI no Assistente de dúvidas, com erros classificados.
- Sequência de inicialização visual.
- Resumos acadêmicos do projeto.

### Corrigido
- O painel recusa na tela um arquivo acima do limite de envio da época.
- O inicializador não reaproveita um NodeWatch aberto a partir de outra pasta.
- A linha de comando explica como obter os dados quando eles faltam.

### Regras e decisões
- Nenhuma decisão registrada.

### Ao atualizar
- Não se aplica: versão reconstruída do histórico.

---

## 0.3.0 · 09/11/2026 · Módulo de Machine Learning

| | |
|---|---|
| **Classe mais alta** | — (as classes ainda não existiam) |
| **Modelo** | primeiro treino em 26/10/2026. O retreino de 02/11/2026 gerou o `lavagem-20261102T083253Z`, o modelo em uso até hoje |
| **Testes** | não registrado |
| **Commits** | de `8c229f8` a `a59529c` |
| **Onde está** | `main` (histórico) |

### Adicionado
- O pacote de ML:
  - configuração em TOML;
  - esquemas versionados;
  - leitura do HI-Small;
  - atributos *point-in-time*;
  - auditoria refeita a cada execução;
  - métricas por classe, evento e alerta;
  - modelo por tarefa;
  - inferência sem reajuste, com medida de deriva;
  - relatório gerado;
  - linha de comando.
- A seção Machine Learning na interface, com as rotas `/api/ml`. React e Babel passaram a ser servidos localmente,
  em versões fixas.
- Estado incremental por conta e processamento de eventos com fila limitada.
- Avaliação no HI-Large, como pesquisa ([`pesquisa/hi_large/`](pesquisa/hi_large/README.md)).
- Telemetria de rede e junção entre rede e transação. As duas saíram na 1.0.0.

### Corrigido
- Cancelamento numérico na variância do valor por conta, com piso de variância no `z_valor_origem`.
- O lote recomeça as somas acumuladas em cada conta, como o cálculo incremental.
- Previsões simultâneas não alteram mais o `n_jobs` do modelo compartilhado.

### Regras e decisões
- Nenhuma decisão registrada. O protocolo do treino (validação para o limiar, teste congelado) está em
  [`docs/ml/`](docs/ml/README.md).

### Ao atualizar
- Não se aplica: versão reconstruída do histórico.

---

## 0.2.0 · 22/10/2026 · Início de Linguagens Formais e Autômatos

| | |
|---|---|
| **Classe mais alta** | — (as classes ainda não existiam) |
| **Modelo** | sem modelo de ML |
| **Testes** | não registrado |
| **Commits** | de `8d6ef68` a `eac0106` |
| **Onde está** | `main` (histórico) |

### Adicionado
- A especificação-base de autômatos (RFC) e o diário da Sprint 1 de LFA, hoje em
  [`docs/academico/linguagens_formais_e_automatos/`](docs/academico/linguagens_formais_e_automatos/).
- O detector de fan-out e fan-in, e a busca de componentes fortemente conexos e de ciclos otimizada.
- O documento de melhorias e limitações.

### Alterado
- O repositório no GitHub passou a se chamar NodeWatch, como o projeto.
- Os scripts foram para `scripts/`. As entregas de Grafos e os documentos de LFA ganharam pastas próprias em `docs/`.
- Os datasets saíram do Git.

### Regras e decisões
- Nenhuma decisão registrada.

### Ao atualizar
- Não se aplica: versão reconstruída do histórico.

---

## 0.1.0 · 21/05/2026 · Teoria dos Grafos

Primeira versão, feita na disciplina de Teoria dos Grafos (Grupo 4). As entregas E1, E2 e E3 estão em
[`docs/academico/teoria_dos_grafos/`](docs/academico/teoria_dos_grafos/).

| | |
|---|---|
| **Classe mais alta** | — (as classes ainda não existiam) |
| **Modelo** | sem modelo de ML: o sistema analisava o grafo de transações |
| **Testes** | não registrado (havia testes unitários da busca de ciclos) |
| **Commits** | de `c843c30` a `357a0ab` |
| **Onde está** | `main` (histórico) |

### Adicionado
- Multigrafo direcionado e ponderado das transações, lido de CSV no formato PaySim.
- Busca em profundidade (DFS) de ciclos, componentes fortemente conexos (Kosaraju), centralidade e armazenamento
  em JSON.
- Linha de comando com telas de entrada e de resultado.
- Interface gráfica em React.
- Sentinel AI: assistente com IA externa.
- Nome e logo NodeWatch.

### Alterado
- A execução em Docker foi testada e trocada pela execução local com Python.

### Regras e decisões
- Nenhuma decisão registrada.

### Ao atualizar
- Não se aplica: primeira versão.
