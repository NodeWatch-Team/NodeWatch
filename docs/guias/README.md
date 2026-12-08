# guias: como usar o NodeWatch

Guias para quem usa e mantém o sistema. São didáticos, com passo a passo e capturas. A referência curta e completa
fica no [documento principal](../DOCUMENTO_PRINCIPAL.md).

## Conteúdo

| arquivo | o que é | para quem |
|---|---|---|
| [`COMO_FUNCIONA_O_NODEWATCH.md`](COMO_FUNCIONA_O_NODEWATCH.md) e `.pdf` | Manual técnico e didático: o que o sistema faz, como uma análise é feita, como o ML é usado, tutorial com os dados inventados e limites | Quem chega ao projeto; banca e professores |
| [`PAINEL_ANALISTA.md`](PAINEL_ANALISTA.md) | Telas, design, estados, acessibilidade e a evolução da interface | Quem usa ou muda o painel |
| [`SENTINEL_AI.md`](SENTINEL_AI.md) | Assistente de dúvidas: modos, provedores, chave, contexto enviado e erros | Quem configura o assistente |
| [`INICIALIZADOR_WINDOWS.md`](INICIALIZADOR_WINDOWS.md) | O que o `iniciar.bat` faz em cada etapa e como resolver erros | Quem instala no Windows |

## Como usar

O PDF do manual é gerado a partir do `.md`:

```powershell
.venv\Scripts\python.exe scripts/docs/gerar_pdf.py
```

## Regras

- Mudou o `.md` do manual? Gere o PDF de novo no mesmo commit.
- O manual cita figuras de `../img/` e capturas de `../img/capturas/`.
- Os textos seguem as regras de comunicação RN-C01 a RN-C05: nada de "detecta fraude", números com fonte e dados
  sintéticos ditos como sintéticos. `testes/documentacao/test_comunicacao.py` confere os termos proibidos.

## Veja também

- [`../README.md`](../README.md): índice de toda a documentação.
