# trilha_modelo: etapas de medição da trilha do modelo

Estudos das etapas da [trilha de melhoria do modelo](../../docs/projeto/TRILHA_DO_MODELO.md). Cada etapa tem um
registro escrito e commitado antes de rodar, um script e um resultado em JSON. Nada aqui troca o modelo distribuído.

## Conteúdo

| arquivo ou pasta | o que é |
|---|---|
| [`M0_REGISTRO.md`](M0_REGISTRO.md) | Registro da M0, retreino de referência no HI-Small: pergunta, dados com SHA-256, sementes, métricas e como ler, tudo definido antes de treinar |
| [scripts/m0_referencia.py](scripts/m0_referencia.py) | Script da M0: lê o HI-Small sem o teste e a cauda, treina 5 sementes e mede na validação |
| [`resultados/m0_referencia.json`](resultados/m0_referencia.json) | Resultado da M0, gerado pelo script em 08/12/2026 |
| [`M0_RELATORIO.md`](M0_RELATORIO.md) | Relatório da M0: variação entre sementes, modelo distribuído contra as sementes, separação por tentativa e o critério de ganho para as próximas etapas |

## Como usar

Os dados ficam fora do repositório. Com o HI-Small numa pasta com `Dataset/`, `Contas/` e `Rotulos/`:

```powershell
.venv\Scripts\python.exe pesquisa/trilha_modelo/scripts/m0_referencia.py --dados D:/RepositorioND/Datasets/HI-Small
```

Leva alguns minutos e precisa de cerca de 8 GB de memória livre. O modelo distribuído precisa estar instalado em
`artefatos_ml/` (`python -m src.ml.provisionamento`), porque a M0 o mede na mesma validação.

## Regras

- O registro de cada etapa é commitado antes de rodar. Mudança depois disso é emenda datada no próprio registro.
- Nenhum script desta pasta lê o teste (09 e 10/09/2022) ou a cauda do HI-Small, nem o HI-Medium e o LI-Medium,
  que a trilha reserva para uma consulta única de confirmação (etapa M6).
- Intermediários grandes vão para `artefatos_ml/trilha_modelo/`, que o Git ignora.

## Veja também

- [Trilha de melhoria do modelo](../../docs/projeto/TRILHA_DO_MODELO.md): diagnóstico, princípios e etapas.
- [`hi_large/`](../hi_large/README.md): estudo anterior com registro antes da consulta e purga por tentativa.
