# apresentacao: apresentação e site

Material para apresentar o projeto: o roteiro de estudo e apresentação e a documentação do site publicado pelo
GitHub Pages.

## Conteúdo

| arquivo | o que é |
|---|---|
| [`APRESENTACAO_NODEWATCH.md`](APRESENTACAO_NODEWATCH.md) e `.pdf` | Resumo de estudo, perguntas prováveis, roteiro de cinco minutos e lembretes para o ensaio |
| [`SITE.md`](SITE.md) | Como o site (artigo técnico, `index.html` na raiz) é organizado e publicado, e de onde vêm os números dele |

## Como usar

```powershell
.venv\Scripts\python.exe scripts/docs/gerar_pdf.py --fonte docs/apresentacao/APRESENTACAO_NODEWATCH.md
python -m http.server 8000      # na raiz: o site em http://127.0.0.1:8000/
```

## Regras

- O site fica na raiz (`index.html`, `site-assets/`, `.nojekyll`) porque o GitHub Pages publica a raiz da `main`.
- Os links do site para documentos apontam para `blob/main/...`: eles só valem depois que o trabalho chega à `main`.
- Número público tem fonte versionada (RN-C02); demonstração é dita como demonstração (RN-C05).
- As capturas de reserva da apresentação (`../img/apresentacao_demo_*.jpg`) seguem o roteiro da demonstração.
  Quando a interface mudar, capture de novo e gere o PDF outra vez.

## Veja também

- [`../guias/COMO_FUNCIONA_O_NODEWATCH.md`](../guias/COMO_FUNCIONA_O_NODEWATCH.md): o manual completo.
- [`../../scripts/README.md`](../../scripts/README.md): geradores de PDF e de imagens do site.
