# NodeWatch: instruções para o Claude Code

Painel local de **priorização de investigações de lavagem de dinheiro**: um Random Forest com atributos
*point-in-time* dá a cada transação um score de 0 a 1000, e alerta quando o score é 701 ou mais. Há um modelo por
cenário, escolhido pelos formatos de pagamento do arquivo: o do IBM AML (49 atributos) e o brasileiro (34). Também
mostra motivos verificáveis, contas prioritárias e o grafo da conta em foco. É um protótipo acadêmico, treinado em
dados sintéticos (IBM AML HI-Small e, no cenário brasileiro, mundos do gerador da equipe). O sistema **não bloqueia,
não aprova e não confirma crime**.

## Leia primeiro

- [`docs/projeto/CONTEXTO.md`](docs/projeto/CONTEXTO.md): resumo do projeto e das regras.
- [`docs/DOCUMENTO_PRINCIPAL.md`](docs/DOCUMENTO_PRINCIPAL.md): arquitetura, fluxos, API, dados e as regras de
  negócio (seção 9).
- [`docs/projeto/ESTADO_DE_FUNCIONAMENTO.md`](docs/projeto/ESTADO_DE_FUNCIONAMENTO.md): o que funciona e o que não
  foi verificado.
- [`CONTRIBUTING.md`](CONTRIBUTING.md): nomes, modelos de README e de documento, commits, versões.
- [`CHANGELOG.md`](CHANGELOG.md): o que mudou em cada versão; [`docs/projeto/MAPA_DE_EVOLUCAO.md`](docs/projeto/MAPA_DE_EVOLUCAO.md):
  para onde o projeto pode crescer sem sair do foco.

## Comandos

```powershell
.venv\Scripts\python.exe -m pytest -q                        # suíte inteira (~2 min), sem HI-Small, chave ou rede
.venv\Scripts\python.exe -m pytest -q testes/documentacao    # links, docs contra o código, imagens do site, termos
.venv\Scripts\python.exe src/servidor.py                     # painel em http://127.0.0.1:5000/
.venv\Scripts\python.exe scripts/ambiente_teste.py           # painel isolado em :5001 (artefatos_teste/)
.venv\Scripts\python.exe -m src.ml.provisionamento --sem-download
.venv\Scripts\python.exe -m src.treino.cli --help            # treino offline (precisa do HI-Small)
```

## Mapa

| pasta | o que tem |
|---|---|
| `src/` | `servidor.py`, `seguranca_local.py`, `sentinel_ia.py`, `painel/` (API e lógica), `ml/` (atributos, modelo), `treino/` (CLI) |
| `interface/` | Painel em React 18 vendorizado, sem build |
| `modelos/` | Modelo distribuído e manifesto com SHA-256 |
| `testes/` | `ml/`, `painel/`, `documentacao/` |
| `scripts/` | Inicializador do Windows, ambiente de teste, exemplos, PDF (`scripts/docs/`) e imagens do site (`scripts/site/`) |
| `pesquisa/` | Estudos que não mudam o modelo distribuído |
| `docs/` | Documentação do sistema; `docs/academico/` fica separado (Grafos, LFA, TCC) |
| raiz | `index.html` e `site-assets/` são o site do GitHub Pages; `CHANGELOG.md` é o histórico de versões; `.claude/settings.json` oferece o plugin privado de skills da equipe |

## Regras do repositório

- Não converta fim de linha dos arquivos de `modelos/`, senão o SHA-256 muda.
- Mantenha fim de linha LF nos scripts `.sh`, mesmo quando editados no Windows.
- Depois de trocar uma captura, rode `python scripts/site/preparar_imagens.py` para regenerar `site-assets/img/`.
- Registre atualizações de decisões como nota datada no topo, sem apagar o texto original.
- Mantenha os registros de `docs/academico/` como foram escritos. O mesmo vale para os registros de
  `pesquisa/hi_large/`.
- Nunca commite:
  - `.env`;
  - `artefatos_ml/` e `artefatos_teste/`;
  - `ml_config.local.toml`;
  - os dados do IBM AML;
  - `*.sqlite`.
- Commits em Conventional Commits, com o tipo em inglês e a descrição em português.
- Branch de trabalho: `Modelagem-RN`. Não abra PR para a `main` nem faça push sem pedido explícito.

## Antes de mudar algo

Com o plugin `nodewatch` instalado (seção 10 do `CONTRIBUTING.md`), use `/nodewatch:avaliar-escopo` no começo de
cada mudança e `/nodewatch:validar-mudanca` antes de cada commit. Sem ele, siga os passos abaixo.

1. Passe a mudança pelo filtro de escopo de `docs/projeto/ESCOPO_E_DIRETRIZES.md` (seção 4.1):
   - A é manutenção;
   - B é evolução;
   - C muda uma regra e exige uma decisão em `docs/decisoes/` antes;
   - D está fora do escopo.
2. Escreva teste para comportamento novo.
3. Atualize os documentos do mapa de impacto (seção 5 do mesmo arquivo), o `DOCUMENTO_PRINCIPAL.md` e, se o que
   funciona mudou, o `ESTADO_DE_FUNCIONAMENTO.md`. Registre a mudança em "Não lançado" no `CHANGELOG.md`; a
   versão só é fechada quando a equipe pedir (seção "Como atualizar" do CHANGELOG).
4. Nos textos:
   - nunca diga "detecta fraude", "probabilidade de lavagem" nem que o modelo usa DFS ou Kosaraju (RN-C03);
   - o score é ordem de prioridade.
5. Rode `python -m pytest -q` antes do commit.
