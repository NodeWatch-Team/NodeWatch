# dados: arquivos de transações

Pasta dos arquivos de transações de cada máquina, como o HI-Small. O painel lista sozinho o que estiver aqui. Só os
exemplos inventados são versionados.

## Conteúdo

| arquivo ou pasta | o que é |
|---|---|
| `exemplos/transacoes_inventadas.csv` | 15 transações inventadas no formato em português (`transacao_hismall_v1`), 3 delas inválidas de propósito, para o tutorial do manual |
| `exemplos/transacoes_inventadas_formato_ibm.csv` | 2 transações inventadas no formato original do IBM AML (`hismall_v1`) |
| outros arquivos | Seus dados locais: ficam fora do Git (`.gitignore`: `dados/*`, exceto `exemplos/` e este README) |

## Como usar

- No painel, os arquivos desta pasta e de `dados/exemplos/` aparecem na lista de datasets sem precisar de envio.
- Os exemplos são gerados de forma determinística: `python scripts/gerar_exemplos.py` recria os mesmos arquivos.

## Regras

- Os dados do IBM AML não entram no repositório, por tamanho e licença (RN-D11).
- Todo dado inventado é dito como inventado, e uma demonstração não mede desempenho (RN-C05).
- Formatos aceitos e regras de validação: [documento principal, seção 7](../docs/DOCUMENTO_PRINCIPAL.md#7-dados-e-persistência).

## Veja também

- [Manual, seção 9](../docs/guias/COMO_FUNCIONA_O_NODEWATCH.md): formato de entrada com exemplos.
- [`docs/ml/DICIONARIO_DADOS.md`](../docs/ml/DICIONARIO_DADOS.md): campos e tipos.
