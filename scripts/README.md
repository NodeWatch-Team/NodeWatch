# scripts: inicialização e scripts de apoio

Scripts que não fazem parte do servidor: o inicializador do Windows, o ambiente de teste e os geradores de exemplos,
de PDF e das imagens do site.

## Conteúdo

| arquivo | o que faz |
|---|---|
| `scripts/iniciar_nodewatch.ps1` | Inicializador do Windows, chamado por `iniciar.bat`: cria o `.venv`, instala as dependências, pede o token do Sentinel AI (opcional), confere o modelo e abre o painel |
| `scripts/ambiente_teste.py` | Sobe o painel numa pasta isolada (`artefatos_teste/`, porta 5001) com datasets sintéticos prontos |
| `scripts/ambiente_teste.ps1` | O mesmo, criando o `.venv` se faltar; `-Testes` roda a suíte |
| `scripts/gerar_exemplos.py` | Recria os arquivos inventados de `dados/exemplos/` (determinístico) |
| `scripts/docs/gerar_pdf.py` | Gera o PDF de um Markdown com bloco `<!--capa`, ao lado do `.md`. O padrão é o manual |
| `scripts/site/preparar_imagens.py` | Gera `site-assets/img/` a partir de `docs/img/capturas/` e da marca |

## Como usar

```powershell
.venv\Scripts\python.exe scripts/ambiente_teste.py                 # painel de teste em http://127.0.0.1:5001/
.venv\Scripts\python.exe scripts/ambiente_teste.py --limpar        # zera artefatos_teste/ e prepara de novo
.venv\Scripts\python.exe scripts/gerar_exemplos.py
.venv\Scripts\python.exe scripts/docs/gerar_pdf.py                 # manual
.venv\Scripts\python.exe scripts/docs/gerar_pdf.py --fonte docs/apresentacao/APRESENTACAO_NODEWATCH.md
.venv\Scripts\python.exe scripts/site/preparar_imagens.py
```

`gerar_pdf.py` precisa de `markdown` e `pymupdf`, e `preparar_imagens.py` precisa de `pillow`. Nenhum deles é
dependência do sistema: instale num ambiente à parte quando for usar.

## Regras

- Os `.ps1` ficam em ASCII ou em UTF-8 com BOM, porque o Windows PowerShell 5.1 lê um `.ps1` sem BOM como ANSI.
- Script novo vai para `scripts/` ou para `scripts/<assunto>/` e entra nesta tabela.
- Script de pesquisa não fica aqui: vai para `pesquisa/<estudo>/`.

## Veja também

- [`docs/guias/INICIALIZADOR_WINDOWS.md`](../docs/guias/INICIALIZADOR_WINDOWS.md): etapas do inicializador.
- [`docs/apresentacao/SITE.md`](../docs/apresentacao/SITE.md): como o site usa as imagens.
