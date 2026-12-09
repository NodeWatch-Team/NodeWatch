# Mapa de evolução do NodeWatch

Para onde o NodeWatch pode crescer sem sair do foco: as frentes de evolução, o que cada uma exige, a ordem que faz
sentido e como decidir entre elas. O [ROADMAP](ROADMAP.md) lista os itens um a um. Este mapa dá a direção e diz
quais itens andam juntos.

**Versão 1.0, de 08/12/2026.** Revise este mapa:
- a cada semestre;
- a cada versão fechada no [CHANGELOG](../../CHANGELOG.md);
- quando uma frente mudar de horizonte.

Mudança de direção entra como nota datada no topo, sem apagar o texto original.

> **Nota de 08/12/2026: trilha do modelo.** O trabalho no modelo (frentes F4, F6 e F7) passa a seguir a
> [trilha de melhoria do modelo](TRILHA_DO_MODELO.md), que reúne os problemas conhecidos no treino e na avaliação,
> ordena as etapas M0 a M7 e acrescentou os itens R34 a R38 ao ROADMAP. A interface ganhou o item R39 (perfil da
> conta e do par), na F2. Para o próximo semestre, a trilha sugere começar pelo R34 (retreino de referência), que
> não muda regra e é a base de qualquer comparação da F4. Onde o texto abaixo e a trilha divergirem sobre o modelo,
> vale a trilha.

**Onde este mapa se encaixa:**

| documento | responde | tempo |
|---|---|---|
| [`CHANGELOG.md`](../../CHANGELOG.md) | O que mudou de uma versão para a outra? | passado |
| [`ESTADO_DE_FUNCIONAMENTO.md`](ESTADO_DE_FUNCIONAMENTO.md) | O que funciona agora, e como foi verificado? | presente |
| [`ESCOPO_E_DIRETRIZES.md`](ESCOPO_E_DIRETRIZES.md) | O que pode entrar, e com que classe? | regra do jogo |
| [`ROADMAP.md`](ROADMAP.md) | Quais itens existem, de que classe e com que regras? | lista |
| **este mapa** | Para onde vamos, em que ordem, e como saber que saímos do foco? | direção |
| [`docs/decisoes/`](../decisoes/README.md) | Por que escolhemos assim? | registro |

---

## 1. O foco

> **Ajudar a pessoa analista de prevenção à lavagem de dinheiro a decidir o que investigar primeiro e a verificar
> o caso, com sinais conferíveis e sem nunca decidir por ela.**
> ([`ESCOPO_E_DIRETRIZES.md`](ESCOPO_E_DIRETRIZES.md), seção 1)

Antes de começar qualquer trabalho, responda às três perguntas do foco:

| # | pergunta | se a resposta for não |
|---|---|---|
| 1 | **Ajuda a pessoa analista** a decidir o que investigar primeiro ou a verificar um caso, ou mantém o sistema funcionando? | Não começa. Se a ideia tiver valor, vai para o ROADMAP, seção 5, com o motivo |
| 2 | **Dá para medir ou testar** com dados sintéticos, sem chave e sem rede? Mudança no modelo só entra com ganho medido num período não consultado (D2) | Vai primeiro para `pesquisa/`, com plano e critério de parada |
| 3 | **Cabe no horizonte?** Termina no semestre ou na etapa do TCC em que foi escolhida, e o sistema continua funcionando a cada versão | Divida em itens menores ou espere o horizonte certo (seção 5) |

Com as três respostas "sim", o filtro de escopo ([`ESCOPO_E_DIRETRIZES.md`](ESCOPO_E_DIRETRIZES.md), seção 4.1)
dá a classe: A, B, C ou D.

## 2. Onde estamos

A versão atual do sistema está no topo do [CHANGELOG](../../CHANGELOG.md). O que funciona, com a evidência de cada
item, está no [estado de funcionamento](ESTADO_DE_FUNCIONAMENTO.md).

**Pronto:**
- tudo o que a pessoa analista usa foi executado de ponta a ponta e funciona;
- a suíte roda sem o HI-Small, sem chave e sem rede, no Windows e no Ubuntu;
- a documentação é conferida contra o código (`testes/documentacao/`).

**Em aberto:**
- R01, o texto das faixas, que depende de decisão da equipe;
- R09, R10 e R30, verificações que pedem uma pessoa;
- R29, que só os autores podem fazer.

**Limites conhecidos do modelo**, que as frentes de evolução atacam (detalhes no
[ROADMAP](ROADMAP.md#3-depois-exigem-decisão-registrada-classe-c), seção 3):

| limite | frente |
|---|---|
| O painel só conhece o passado que está no arquivo. No LI-Small, 41% das transações ficam com `historico_incompleto`, e o recall cai de 0,242 para 0,084 | F3 |
| O limiar é o do máximo F1, e o valor bruto não é calibrado | F4 |
| Scores de versões diferentes do modelo não são comparáveis | F4 |
| Os motivos verificáveis vêm de limites fixos, dominados por poucas contas, e o Random Forest não grava explicação por transação | F5 |
| A lavagem do treino é quase toda ACH (≈ 87%), e o recall dos positivos sem padrão é 0,02 | F6 |
| Os dados são sintéticos e chegam por arquivo | F7 |

## 3. Frentes de evolução

| frente | pergunta da pessoa analista que ela responde | itens | classe | horizonte |
|---|---|---|---|---|
| **F1 · Base confiável** | Posso confiar no que a tela mostra? | R01, R09, R10, R29, R30 | A (R01 é C) | agora |
| **F2 · Fluxo de investigação** | Consigo levar adiante e registrar o que investiguei? | R11, R12, R13, R14, R39 | B | próximo semestre |
| **F3 · Passado da conta** | A conta tem um passado que o arquivo não mostra? | R15 | C | próximo semestre ou TCC |
| **F4 · Qualidade do score** | A ordem da fila é a melhor possível, e dá para comparar versões? | R34, R35, R16, R17, R18, R22 | B (R34) e C | próximo semestre (R34, R35) e TCC |
| **F5 · Motivos e explicação** | Por que esta transação está no topo? | R19, R23 | C | TCC |
| **F6 · Pesquisa de sinais** | Existe um sinal que o modelo ainda não vê? | R20, R21, R36, R37, R38 | C, só depois de medido | contínuo, em `pesquisa/` |
| **F7 · Fora do laboratório** | Funciona com dados reais e com uma fonte ao vivo? | R24, R25 | C | depois do TCC |

### F1 · Base confiável

- **Objetivo:** cada versão é verificável e honesta antes de o sistema crescer.
- **Itens:**
  - R01: decidir o texto das faixas. É classe C porque o texto atual contradiz RN-P01 na tela;
  - R09: o Sentinel AI com chave real;
  - R10: leitor de tela, `forced-colors` e `prefers-reduced-motion`;
  - R30: `iniciar.bat` com duplo clique e `iniciar.sh` em Linux ou macOS;
  - R29: o nome do Scrum Master nos diários. Só os autores fazem.
- **Pronto quando:** o estado de funcionamento não tem nenhum "não verificado" no que a pessoa analista usa, e R01
  está decidido.
- **Risco de desvio:** polir sem fim, refatorando o que não tem defeito ou trocando a tecnologia "para ficar
  melhor". Manutenção só com item no ROADMAP.

### F2 · Fluxo de investigação

- **Objetivo:** fechar o ciclo da investigação dentro do painel, sem decidir pela pessoa analista.
- **Itens:**
  - R11: exportar o recorte em CSV;
  - R12: notas do analista;
  - R13: comparar duas análises;
  - R14: tema claro;
  - R39: perfil da conta e do par conta→conta.
- **Pré-requisito:** R01 decidido, porque o texto das faixas vai junto no CSV e nas comparações.
- **Pronto quando:** cada item tem teste e aparece nas seções 5 e 6 do
  [documento principal](../DOCUMENTO_PRINCIPAL.md).
- **Risco de desvio:** virar um sistema de gestão de casos, com casos atribuídos, status de decisão e vários
  usuários. Isso é classe D (RN-P01, RN-O01). As notas são da pessoa analista: nunca entram no modelo (RN-M01,
  RN-M02) e não vão ao Sentinel AI sem autorização (RN-A02).

### F3 · Passado da conta

- **Objetivo:** diminuir o `historico_incompleto`. É o maior ganho conhecido que não troca o modelo.
- **Itens:** R15, o histórico anterior ao arquivo.
- **Pré-requisitos:**
  - uma decisão sobre de onde vem o histórico;
  - um jeito de a pessoa analista escolher o histórico sem uma rota que aceite caminho (RN-D08).
  - O estado incremental com carga inicial e a opção `--historico` da linha de comando já existem.
- **Pronto quando:**
  - o recall com histórico e sem histórico foi medido;
  - RN-M05 foi atualizada por decisão;
  - a nova versão MAIOR está no CHANGELOG.
- **Risco de desvio:** virar ingestão contínua, que é a F7, antes da hora.

### F4 · Qualidade do score

- **Objetivo:** só trocar ou ajustar o modelo com evidência, sem perder a comparação entre versões.
- **Itens:**
  - R34: retreino de referência, com 5 sementes e medido só na validação ([trilha](TRILHA_DO_MODELO.md), M0);
  - R35: protocolo de treino e avaliação registrado (trilha, M1);
  - R22: scores comparáveis entre versões;
  - R16: candidatos medidos num período novo, incluindo o XGBoost;
  - R17: limiar por custo de erro ou capacidade de investigação;
  - R18: calibração do valor bruto, mantendo o corte em 701.
- **Ordem dentro da frente:**
  - R22 vem antes de qualquer troca de modelo;
  - R16 é a base de evidência;
  - R17 depende de custos fornecidos por alguém da área;
  - se R16 trocar o modelo, R17 e R18 se fazem sobre o modelo novo.
- **Pronto quando:**
  - a decisão está registrada;
  - o protocolo de RN-M08-v2, RN-M11-v2 e RN-M12 foi seguido;
  - os arquivos de `modelos/` foram distribuídos de novo;
  - a nova versão MAIOR está no CHANGELOG.
- **Riscos de desvio:**
  - consultar um período de teste, já consultado ou novo, para escolher candidato;
  - trocar o modelo por um ganho dentro do ruído;
  - trazer uma biblioteca que não venceu a comparação (D2, D5).

### F5 · Motivos e explicação

- **Objetivo:** motivos mais úteis e, se der, uma explicação por transação que não invente nada.
- **Itens:**
  - R19: rever os limites dos motivos;
  - R23: explicação por transação.
- **Pré-requisito para o R23:**
  - medir o custo por bloco;
  - deixar claro que é uma aproximação (RN-S05, RN-A04);
  - registrar uma decisão se trouxer biblioteca nova (RN-O05).
- **Risco de desvio:** apresentar a explicação como causa ou como prova, ou deixar o assistente completar o que o
  modelo não explica (D4).

### F6 · Pesquisa de sinais

- **Objetivo:** procurar sinais novos sem mexer no modelo distribuído.
- **Itens:**
  - R20: atributos de grafo ainda não medidos, como ciclo de 3 saltos com janela e grau distinto em janela, com
    várias sementes;
  - R21: viés de ACH e positivos sem padrão;
  - R36: visão de uma instituição (trilha, M3);
  - R37: mais anomalias, conta a conta (trilha, M4);
  - R38: segundo simulador ou gerador (trilha, M4 e M7).
- **Onde:** em `pesquisa/`. Um sinal só vai para `src/` com ganho medido, e passa pela F4.
- **Riscos de desvio:**
  - reabrir a busca global de ciclos, Kosaraju ou centralidade no score, que já foram medidos e descartados
    ([decisão 0001](../decisoes/0001-grafos-e-ml.md));
  - pesquisa sem fim. Cada estudo começa com plano e critério de parada, como
    `pesquisa/hi_large/PLANO_AVALIACAO.md`.

### F7 · Fora do laboratório

- **Objetivo:** usar dados reais e uma fonte de transações ao vivo.
- **Itens:**
  - R24: fonte ao vivo;
  - R25: avaliação em dados reais.
- **Pré-requisitos:**
  - acesso legal aos dados e anonimização (RN-C01, RN-D11);
  - redesenho da sessão e da execução (RN-P04, RN-E01, RN-E02).
- **Horizonte:** fora do alcance do semestre. Pode aparecer no TCC como trabalho futuro. A preparação (contrato de
  dados, gerador com contexto brasileiro, exigências legais) está na [trilha do modelo](TRILHA_DO_MODELO.md), etapa
  M7, e pode começar antes.
- **Risco de desvio:** expor o servidor em rede ou atender vários usuários, que é classe D (RN-O01).

## 4. Dependências

Uma seta cheia indica que um item precisa do outro antes. Uma seta tracejada indica que é melhor fazer depois.

```mermaid
flowchart LR
    R01["R01 · texto das faixas<br/>(F1, decisão)"]
    subgraph F2["F2 · Fluxo de investigação"]
        R11["R11 · exportar CSV"]
        R12["R12 · notas"]
        R13["R13 · comparar análises"]
        R14["R14 · tema claro"]
    end
    R15["R15 · histórico anterior<br/>ao arquivo (F3)"]
    subgraph F6["F6 · Pesquisa"]
        R20["R20 · atributos de grafo"]
        R21["R21 · viés de ACH"]
    end
    subgraph F4["F4 · Qualidade do score"]
        R22["R22 · scores comparáveis"]
        R16["R16 · período novo"]
        R17["R17 · limiar por custo"]
        R18["R18 · calibração"]
    end
    subgraph F5["F5 · Motivos e explicação"]
        R19["R19 · limites dos motivos"]
        R23["R23 · explicação"]
    end
    F7["F7 · R24, R25<br/>fora do laboratório"]

    R01 --> R11
    R01 --> R13
    R22 -->|"entre versões"| R13
    R22 --> R16
    R20 --> R16
    R21 --> R16
    R16 -.->|"se trocar o modelo"| R17
    R16 -.->|"se trocar o modelo"| R18
    R15 -.-> F7
    R16 -.-> F7
```

R12, R14, R15, R19 e R23 não dependem de nenhum outro item e podem começar quando a equipe quiser. O R23 precisa
da decisão sobre a biblioteca.

## 5. Horizontes

| horizonte | quando | o que entra | efeito no número da versão |
|---|---|---|---|
| **Agora** | até o começo do próximo semestre | F1: a decisão do R01 e as verificações R09, R10 e R30. Levar a `Modelagem-RN` para a `main` quando a equipe decidir | CORREÇÃO para as verificações; o R01, por ser C, fecha uma versão MAIOR própria |
| **Próximo semestre** | 1º semestre de 2027 | Um ou dois itens da F2 e **uma** frente C: F3 (R15) ou o começo da F4 (R22 e R16) | MENOR para cada item da F2; MAIOR ao fechar a frente C |
| **TCC** | a definir | Uma frente C em profundidade, com pergunta de pesquisa, medição e decisão. Candidatas: F3, F4 ou F5 (ver [`docs/academico/tcc/`](../academico/tcc/README.md)) | MAIOR |
| **Depois** | sem data | F7 | — |

A F6 corre em paralelo, sempre em `pesquisa/`, e só afeta o sistema quando um resultado passa pela F4.

## 6. Como escolher entre frentes

Regras de foco:
- **Uma frente de classe C por vez.** Outra frente C só começa quando a anterior fecha a versão dela, ou quando é
  abandonada com nota datada neste mapa.
- **Itens B podem ser intercalados**, um por vez, desde que cada um feche com teste e com a linha no CHANGELOG.
- **Nada começa sem item no ROADMAP.** Ideia nova primeiro ganha um ID, uma classe e as regras afetadas.

Para comparar frentes candidatas, dê de 1 a 3 pontos a cada critério:

| critério | pergunta |
|---|---|
| Valor para a pessoa analista | Muda a ordem da fila ou a verificação de um caso? |
| Evidência possível | Dá para medir com os dados disponíveis (HI-Small, HI-Medium, dados sintéticos)? |
| Custo | Cabe num semestre com a equipe atual? |
| Risco de regra | Quantas regras muda? Precisa de quantas decisões? |
| Dependências | O que tem de estar pronto antes (seção 4)? |
| Valor acadêmico | Rende uma pergunta de pesquisa para o TCC? |

**Recomendação em 08/12/2026**, a mesma da seção 4 do ROADMAP:
1. Primeiro o R01.
2. Para o próximo semestre, a escolha é entre:
   - a F3 (R15), maior ganho para a pessoa analista sem trocar o modelo;
   - o começo da F4 (R22 e R16), base de qualquer troca futura de modelo.
3. As duas rendem uma pergunta de pesquisa clara para o TCC.

## 7. Sinais de que estamos saindo do foco

| sinal | o que fazer |
|---|---|
| O sistema passa a agir sobre a transação ou o cliente: bloquear, aprovar, avisar o cliente | Parar: classe D (RN-P01) |
| Um texto afirma fraude ou crime, chama o score de probabilidade ou diz que o modelo usa busca de ciclos | Corrigir o texto (RN-C03) |
| Uma ideia de modelo vai para `src/` sem ter sido medida num período não consultado | Levar para `pesquisa/` (D2) |
| Entra uma dependência nova, um build de frontend ou um banco novo "porque é melhor" | Escrever a decisão antes (D5, RN-O05) |
| Uma tela repete uma informação que outra já mostra | Escolher um lugar principal (D7) |
| Um número na tela, no site ou na apresentação não tem fonte versionada | Achar a fonte ou tirar o número (D4, RN-C02) |
| O servidor precisa sair da máquina, ter login ou atender vários usuários | Classe D (RN-O01) |
| Aparece um score por conta | Classe D (RN-S06) |
| Tem trabalho em andamento sem item no ROADMAP | Criar o item, com classe e regras, antes de continuar |
| Duas frentes de classe C estão abertas ao mesmo tempo | Terminar ou abandonar uma, com nota datada |
| O "Não lançado" do CHANGELOG está vazio, mas há commits novos que mudam o sistema | Registrar antes de seguir |

As ideias já avaliadas e recusadas estão no [ROADMAP](ROADMAP.md#5-fora-do-escopo-classe-d-já-avaliado-não-reabrir-sem-decisão),
seção 5.

## 8. Como manter este mapa

| quando | o que fazer |
|---|---|
| Surge uma ideia nova | Passe-a pelas perguntas do foco (seção 1) e pelo filtro de escopo. Crie o item no ROADMAP, encaixe-o numa frente daqui ou crie uma frente nova com nota datada |
| Um item é concluído | Risque-o no ROADMAP e registre a linha no CHANGELOG. Aqui só muda algo se a frente mudar de situação |
| Uma versão é fechada | Revise a seção 2, "Onde estamos" |
| Começa um semestre | Revise os horizontes (seção 5) e a escolha da frente C (seção 6) |
| A direção muda: uma frente abandonada ou a ordem trocada | Escreva uma nota datada no topo. Se uma regra mudar, registre antes uma decisão em [`docs/decisoes/`](../decisoes/README.md) |
