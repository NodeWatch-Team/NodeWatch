# Como contribuir com o NodeWatch

Padrões do repositório: onde cada coisa entra, como nomear, como escrever um README ou um documento, como fazer
commits e o que conferir antes de cada um. Vale para a equipe, para quem chegar depois e para assistentes de IA.

**Atualizado em 09/12/2026.** Decisão que definiu esta estrutura:
[`0002-estrutura-do-repositorio.md`](docs/decisoes/0002-estrutura-do-repositorio.md).

## 1. Antes de começar

1. Leia o [`CONTEXTO.md`](docs/projeto/CONTEXTO.md), que é curto, e o
   [`ESTADO_DE_FUNCIONAMENTO.md`](docs/projeto/ESTADO_DE_FUNCIONAMENTO.md).
2. Passe a ideia pelo filtro de escopo ([`ESCOPO_E_DIRETRIZES.md`](docs/projeto/ESCOPO_E_DIRETRIZES.md), seção 4.1):
   - A é manutenção;
   - B é evolução sem mudar regra;
   - C muda uma regra e exige uma decisão antes do código;
   - D está fora do escopo.
3. Procure no [`ROADMAP.md`](docs/projeto/ROADMAP.md) se o item já existe. Se existir, ponha seu nome nele.
4. Crie uma branch a partir da branch de trabalho (seção 7).

## 2. Ambiente

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-ml.txt
.venv\Scripts\python.exe -m pytest -q
```

A suíte não depende do HI-Small, de chave de API nem de rede. Para testar o painel sem mexer nos seus dados, use o
ambiente de teste, na porta 5001: `.venv\Scripts\python.exe scripts/ambiente_teste.py`.

## 3. Onde cada coisa entra

A árvore completa e comentada está no [documento principal, seção 10](docs/DOCUMENTO_PRINCIPAL.md#10-estrutura-de-pastas).
Em resumo:

| o que | onde |
|---|---|
| Código do servidor, do painel e do ML | `src/` ([mapa dos módulos](src/README.md)) |
| Interface do painel | `interface/` |
| Teste de qualquer comportamento novo | `testes/<área>/test_<assunto>.py` |
| Script de apoio, como geradores e preparadores | `scripts/` ou `scripts/<assunto>/` |
| Estudo que não muda o modelo distribuído | `pesquisa/<estudo>/` |
| Documento do sistema | `docs/` ([índice](docs/README.md)): referência no `DOCUMENTO_PRINCIPAL.md`, guias em `docs/guias/` |
| Decisão que muda uma regra | `docs/decisoes/NNNN-titulo.md` |
| O que mudou no sistema, para o histórico de versões | uma linha em "Não lançado" no [`CHANGELOG.md`](CHANGELOG.md) |
| Ideia de evolução | um item no [`ROADMAP.md`](docs/projeto/ROADMAP.md), encaixado numa frente do [mapa de evolução](docs/projeto/MAPA_DE_EVOLUCAO.md) |
| Figura ou captura | `docs/img/` (capturas em `docs/img/capturas/`) |
| Material de disciplina ou do TCC | `docs/academico/<disciplina>/` ou `docs/academico/tcc/` |
| Dados de exemplo inventados | `dados/exemplos/` (gerados por `scripts/gerar_exemplos.py`) |

Não entram no Git:
- `.env`;
- `artefatos_ml/` e `artefatos_teste/`;
- `ml_config.local.toml`;
- os dados do IBM AML;
- qualquer `*.sqlite`.

## 4. Nomes

| tipo | padrão | exemplo |
|---|---|---|
| Pasta | minúsculas, palavras separadas por `_` | `docs/academico/teoria_dos_grafos/` |
| Documento | `MAIÚSCULAS_COM_SUBLINHADO.md` | `ESTADO_DE_FUNCIONAMENTO.md` |
| Índice de pasta | `README.md` | `testes/README.md` |
| Decisão | `NNNN-titulo-com-hifens.md`, numerada em ordem | `0002-estrutura-do-repositorio.md` |
| Código Python | módulos e funções em `snake_case`, em português | `src/painel/contexto_sentinel.py` |
| Teste | `test_<assunto>.py`, e funções que dizem a regra | `test_faixas_sem_lacunas_nem_sobreposicao` |
| Captura de tela | `<momento>_<largura>_<tela>.jpg` | `atual_desktop_visao.jpg` |

Os documentos e o código usam português. Termos técnicos sem tradução corrente, como *point-in-time*, *average
precision* e *pipeline*, ficam em inglês e em itálico na primeira vez.

## 5. Modelos de texto

### README de pasta

Toda pasta com conteúdo próprio tem um `README.md` neste formato:

~~~markdown
# <Pasta>: <o que ela guarda>

<Uma ou duas frases: para que serve e quem usa.>

## Conteúdo

| arquivo ou pasta | o que é |
|---|---|
| `exemplo.py` | ... |

## Como usar

<Comandos, se houver. Omita a seção se não houver.>

## Regras

- O que entra e o que não entra.
- Cuidados: arquivos gerados, fim de linha, registros que não se reescrevem.

## Veja também

- [documento](caminho): por que ler.
~~~

### Documento

~~~markdown
# <Título>

<Para que serve e para quem: uma ou duas frases.>

**Atualizado em DD/MM/AAAA.** <Versão, se for um documento de referência.>

## 1. <Seção>
...
~~~

- Seções numeradas quando passarem de três.
- Tabela "quero… → leia" quando o documento for porta de entrada.
- Fluxogramas em Mermaid, que o GitHub desenha. Dentro de um diagrama de sequência, não use `;` no texto: ele
  encerra a instrução.
- Todo número público tem fonte versionada e a ressalva de dados sintéticos (regras RN-C01 e RN-C02).

### Escrever sem ambiguidade

Vale para o README, os documentos, o site e os textos do painel. Quem lê não pode ter de adivinhar de onde veio um
número nem em que estado algo está.

| regra | em vez de | escreva |
|---|---|---|
| Todo número diz o conjunto, o período, a contagem e a fonte | "precisão de 63%" | "precisão 0,627 no teste do HI-Small (09 e 10/09/2022): 389 de 620 alertas; `docs/ml/RELATORIO_ML.md`, seção 1.3" |
| Diga se os dados de avaliação já tinham sido consultados | "avaliado uma vez", quando não foi | "período consultado três vezes até 02/11/2026" |
| Nenhum adjetivo sem número | "alto desempenho", "muito melhor" | "AP 0,464, contra 0,001 ao acaso" |
| Diga o que não foi medido | não mencionar | "o efeito nunca foi medido" |
| Datas absolutas | "ontem", "recentemente", "na última versão" | "em 08/12/2026", "na versão 1.0.1" |
| Um termo para cada conceito | "teste congelado" querendo dizer "modelo congelado" | "teste com o modelo congelado pela validação" |
| Estado com as palavras do `ESTADO_DE_FUNCIONAMENTO.md` | "quase pronto", "deve funcionar" | "funciona", "funciona com ressalva", "não verificado" |
| Proposta escrita como proposta | "vamos usar o HI-Medium" | "proposta: usar o HI-Medium na confirmação (trilha do modelo, etapa M6)" |

## 6. Registros que não se reescrevem

| registro | o que pode mudar |
|---|---|
| `docs/academico/` (entregas, RFC, Sprints, resumos) | Nada. Só os READMEs da pasta são mantidos |
| `pesquisa/hi_large/` (plano, emendas, relatório, registro) | Nada no conteúdo. O README da pasta pode ganhar cabeçalho e índice |
| `docs/decisoes/NNNN-*.md` | Só nota datada no topo; o texto original fica |
| `docs/projeto/PANORAMA.md` | Só nota datada no topo e correção de caminhos |
| Regras de negócio (seção 9 do documento principal) | Regra mudada fica riscada, e a nova recebe `-v2`; regra revogada continua na tabela |

Esses registros citam caminhos da época em que foram escritos. O
[mapa de caminhos antigos](docs/README.md#caminhos-antigos) diz onde cada coisa está hoje, e o teste de links
(`testes/documentacao/test_links.py`) deixa esses registros de fora.

## 7. Branches e commits

- **Branch de trabalho atual:** `Modelagem-RN`. A `main` é publicada pelo GitHub Pages (o site está na raiz) e só
  recebe trabalho quando a equipe decide.
- **Branch nova:** `tipo/assunto`, a partir da branch de trabalho. Exemplo: `fix/id-da-conta-quebrado`.
- **Commit:** [Conventional Commits](https://www.conventionalcommits.org/), com o tipo em inglês e a descrição em
  português, no imperativo e sem ponto final:

  ```
  fix(painel): evita que o ID da conta quebre em três linhas (R26)
  ```

  - Tipos: `feat`, `fix`, `docs`, `refactor`, `test`, `perf`, `style`, `build`, `ci` e `chore`.
  - O escopo é opcional (`painel`, `ml`, `treino`, `docs`, `site`…).
  - Use `!` quando a mudança quebra algo que já existia.
  - No corpo, diga o porquê e cite o item do ROADMAP ou a regra.
- **Um assunto por commit.** Um defeito achado no meio do trabalho vai num `fix` próprio, com teste.
- **Versões:** o sistema tem número `MAIOR.MENOR.CORREÇÃO`, em `src/__init__.py`.
  - Toda mudança ganha uma linha em "Não lançado" no [`CHANGELOG.md`](CHANGELOG.md), no mesmo commit ou logo
    depois.
  - A versão é fechada quando o trabalho vai para a `main`, ao fim de uma entrega ou ao terminar uma mudança de
    classe C.
  - A classe mais alta decide o número: C sobe o MAIOR, B o MENOR e A a CORREÇÃO. Uma remoção que quebra o uso,
    num commit com `!`, conta como C.
  - O passo a passo e o modelo de uma versão estão no próprio CHANGELOG.

## 8. Cuidados com arquivos

- Não converta o fim de linha dos arquivos de `modelos/`, porque o SHA-256 muda. Confira com
  `git ls-files --eol modelos/`.
- Os scripts `.sh` ficam em LF, mesmo quando editados no Windows.
- Depois de trocar uma captura, rode `python scripts/site/preparar_imagens.py`, que regenera `site-assets/img/`.
- Depois de mudar o manual ou a apresentação, gere o PDF de novo com `python scripts/docs/gerar_pdf.py`; para a
  apresentação, passe `--fonte`.
- `docs/ml/RELATORIO_ML.md`, `docs/ml/DICIONARIO_DADOS.md` e `docs/ml/esquemas/` são gerados pelo treino: mude o
  gerador, não o arquivo.

## 9. Antes de cada commit

Use o checklist da seção 6 de [`ESCOPO_E_DIRETRIZES.md`](docs/projeto/ESCOPO_E_DIRETRIZES.md). Para a
documentação, confira também:

- [ ] O que mudou no sistema está no [`DOCUMENTO_PRINCIPAL.md`](docs/DOCUMENTO_PRINCIPAL.md) e, se mudou o que
      funciona, no `ESTADO_DE_FUNCIONAMENTO.md`.
- [ ] Arquivo ou pasta nova aparece no README da pasta.
- [ ] Números e estados seguem "Escrever sem ambiguidade" (seção 5).
- [ ] A mudança tem uma linha em "Não lançado" no [`CHANGELOG.md`](CHANGELOG.md).
- [ ] `python -m pytest -q testes/documentacao` passa: links e seções citadas, a documentação contra o código
      (rotas, limites, testes citados nas regras, versão do modelo), a versão do sistema no CHANGELOG, imagens do
      site e termos proibidos.
- [ ] Teste novo ou removido: o selo e o comando de testes do README mostram a contagem nova (a suíte inteira
      confere).

## 10. Skills da equipe (Claude Code)

O processo deste documento também existe como skills do Claude Code, no plugin `nodewatch`. Elas ficam no
repositório **privado** `NodeWatch-Team/nodewatch-skills`, e não aqui: este repositório é público, porque o GitHub
Pages publica o site a partir dele. Só quem tem acesso ao repositório privado consegue instalar o plugin.

| skill | para quê |
|---|---|
| `/nodewatch:avaliar-escopo` | Classificar a mudança em A, B, C ou D (seção 4.1 do `ESCOPO_E_DIRETRIZES.md`) antes de começar |
| `/nodewatch:validar-mudanca` | Percorrer o mapa de impacto, rodar a suíte e o conferidor automático e propor o commit |
| `/nodewatch:estudo-registrado` | Conduzir um estudo com registro antes, execução única, relatório e notas |
| `/nodewatch:distribuir-modelo` | Levar um modelo congelado e confirmado para `modelos/` (RN-M11-v2) |
| `/nodewatch:pdfs-e-site` | Gerar os PDFs, regenerar as imagens do site e conferir o site |
| `/nodewatch:fechar-versao` | Fechar a versão no CHANGELOG, só quando a equipe pedir |

**Instalar:**
1. O Git da sua máquina precisa clonar o repositório privado sem pedir senha: SSH com a chave no `ssh-agent`, ou
   HTTPS com a credencial salva (Git Credential Manager, ou `gh auth login` e `gh auth setup-git`).
2. Abra este repositório no Claude Code e confie na pasta. O [`.claude/settings.json`](.claude/settings.json)
   declara o marketplace `nodewatch-skills` e liga o plugin, e o Claude Code oferece a instalação. À mão:
   `claude plugin marketplace add NodeWatch-Team/nodewatch-skills` e
   `claude plugin install nodewatch@nodewatch-skills`.
3. Para receber versões novas: `claude plugin marketplace update nodewatch-skills`.

As skills orientam; as regras continuam neste repositório. Quando uma decisão mudar uma regra, mude o documento
daqui, e a skill passa a seguir o texto novo. Quem não instalar o plugin segue as seções 1 a 9 à mão.
