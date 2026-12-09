# trilha_modelo: etapas de medição da trilha do modelo

Estudos das etapas da [trilha de melhoria do modelo](../../docs/projeto/TRILHA_DO_MODELO.md). Cada etapa tem um
registro escrito e commitado antes de rodar, um script e um resultado em JSON. Nada aqui troca o modelo distribuído.

## Conteúdo

| arquivo ou pasta | o que é |
|---|---|
| [`M0_REGISTRO.md`](M0_REGISTRO.md) | Registro da M0, retreino de referência no HI-Small: pergunta, dados com SHA-256, sementes, métricas e como ler, tudo definido antes de treinar |
| [scripts/m0_referencia.py](scripts/m0_referencia.py) | Script da M0: lê o HI-Small sem o teste e a cauda, treina 5 sementes e mede na validação |
| [`resultados/m0_referencia.json`](resultados/m0_referencia.json) | Resultado da M0, gerado pelo script em 08/12/2026 |
| [`DOIS_CENARIOS_REGISTRO.md`](DOIS_CENARIOS_REGISTRO.md) | Registro do estudo dos dois cenários: um mesmo modelo serve ao IBM AML e ao cenário brasileiro? Dados, representação por categoria, 4 modelos com 5 sementes e como ler, definidos antes de treinar |
| [scripts/dois_cenarios.py](scripts/dois_cenarios.py) | Script do estudo dos dois cenários: HI-Small, LI-Small e dois mundos do gerador brasileiro |
| [`resultados/dois_cenarios.json`](resultados/dois_cenarios.json) | Resultado do estudo dos dois cenários, gerado pelo script em 09/12/2026 (segunda execução, depois da Emenda 1) |
| [`DOIS_CENARIOS_RELATORIO.md`](DOIS_CENARIOS_RELATORIO.md) | Relatório do estudo dos dois cenários: o modelo de cada cenário não serve ao outro, o modelo com os dois juntos perde no IBM, e tirar a moeda não custa no IBM |
| [`BR0_REGISTRO.md`](BR0_REGISTRO.md) | Registro da BR0, referência do modelo brasileiro no gerador 0.2.0: mundos, modelos, métricas e como ler, definidos antes de treinar |
| [scripts/br0_referencia.py](scripts/br0_referencia.py) | Script da BR0: gera os dois mundos, treina o BR-G2 e o IBM-G2 e mede nos dois. Hoje roda a segunda rodada (gerador 0.3.0, mundos 301 e 302); a primeira (0.2.0, mundos 201 e 202) está no commit `55f874c` |
| [`BR0_03_REGISTRO.md`](BR0_03_REGISTRO.md) | Registro da segunda rodada da BR0, no gerador 0.3.0: o que muda em relação ao registro da BR0, definido antes de treinar |
| [`resultados/br0_03_referencia.json`](resultados/br0_03_referencia.json) | Resultado da segunda rodada da BR0, gerado pelo script em 09/12/2026 |
| [`BR1_REGISTRO.md`](BR1_REGISTRO.md) | Registro da BR1, etapa 1 da decisão 0004: a referência refeita pelo código do treino, quatro candidatos brasileiros, o critério de ganho e como o modelo da confirmação é congelado, tudo definido antes de treinar |
| [scripts/br1_candidatos.py](scripts/br1_candidatos.py) | Script da BR1: gera os mundos 301 a 304, treina a referência e os quatro candidatos com as funções do `src/treino/`, mede nos mundos 301 e 302 e, com `--congelar`, treina o candidato brasileiro pelo `src/treino/` |
| [`resultados/br1_candidatos.json`](resultados/br1_candidatos.json) | Resultado da BR1, gerado pelo script em 09/12/2026 |
| [`resultados/br1_congelamento.json`](resultados/br1_congelamento.json) | Congelamento do candidato brasileiro (C1) pelo `src/treino/`, com a versão, o SHA-256 e a conferência da AP |
| [`CONFIRMACAO_BR_REGISTRO.md`](CONFIRMACAO_BR_REGISTRO.md) | Registro da confirmação única do modelo brasileiro (etapa 3 da decisão 0004): o C1 congelado e o modelo do IBM nos mundos 901 a 905 do gerador 0.3.0, com o critério de decisão definido antes de gerar os mundos |
| [scripts/confirmacao_br.py](scripts/confirmacao_br.py) | Script da confirmação única: confere os dois modelos e o registro, treina os modelos que só descrevem, gera os mundos 901 a 905 e mede tudo uma vez, com a conferência cruzada pelo `avaliar --cenario brasil` |
| [`resultados/confirmacao_br.json`](resultados/confirmacao_br.json) | Resultado da confirmação única, gerado pelo script em 09/12/2026 |
| [`CONFIRMACAO_BR_RELATORIO.md`](CONFIRMACAO_BR_RELATORIO.md) | Relatório da confirmação única: o C1 passou, com AP sem continuação de 0,447 contra 0,018 do modelo do IBM, que não dá nenhum alerta nos mundos brasileiros |
| [`BR1_RELATORIO.md`](BR1_RELATORIO.md) | Relatório da BR1: só o treino em três mundos (C1) ganhou da referência, com 0,485 contra 0,415, e foi congelado para a confirmação |
| [`BR0_03_RELATORIO.md`](BR0_03_RELATORIO.md) | Relatório da segunda rodada da BR0: a referência do cenário brasileiro passa a ser 0,419, e as transferências isoladas ficaram difíceis, como os positivos sem padrão do IBM |
| [`resultados/br0_referencia.json`](resultados/br0_referencia.json) | Resultado da BR0, gerado pelo script em 09/12/2026 |
| [`BR0_RELATORIO.md`](BR0_RELATORIO.md) | Relatório da BR0: referência do cenário brasileiro (AP sem continuação de 0,556), o modelo do IBM continua sem servir, e as transferências isoladas do gerador ficaram fáceis demais |
| [`M0_RELATORIO.md`](M0_RELATORIO.md) | Relatório da M0: variação entre sementes, modelo distribuído contra as sementes, separação por tentativa e o critério de ganho para as próximas etapas |

## Como usar

Os dados ficam fora do repositório. Com o HI-Small numa pasta com `Dataset/`, `Contas/` e `Rotulos/`:

```powershell
.venv\Scripts\python.exe pesquisa/trilha_modelo/scripts/m0_referencia.py --dados D:/RepositorioND/Datasets/HI-Small
```

Leva alguns minutos e precisa de cerca de 8 GB de memória livre. O modelo distribuído precisa estar instalado em
`artefatos_ml/` (`python -m src.ml.provisionamento`), porque a M0 o mede na mesma validação.

O estudo dos dois cenários lê o HI-Small e o LI-Small de uma pasta que tenha os dois, e gera os mundos brasileiros
sozinho:

```powershell
.venv\Scripts\python.exe pesquisa/trilha_modelo/scripts/dois_cenarios.py --dados D:/RepositorioND/Datasets
```

Esse estudo usou o gerador 0.1.0 e só se repete no commit `7e50fde`. A BR0 lê só o treino do HI-Small e roda com o
gerador 0.3.0 (a primeira rodada, com o 0.2.0, está no commit `55f874c`):

```powershell
.venv\Scripts\python.exe pesquisa/trilha_modelo/scripts/br0_referencia.py --dados D:/RepositorioND/Datasets
```

A BR1 gera os próprios mundos e não lê nenhum dado do IBM. Depois do relatório, `--congelar` treina o candidato
brasileiro pelo `src/treino/` e confere que ele é o modelo medido:

```powershell
.venv\Scripts\python.exe pesquisa/trilha_modelo/scripts/br1_candidatos.py
.venv\Scripts\python.exe pesquisa/trilha_modelo/scripts/br1_candidatos.py --congelar
```

A confirmação roda uma vez só: o script se recusa a rodar se o resultado ou a pasta dos mundos 901 a 905 já
existirem, e só gera esses mundos depois de conferir os dois modelos:

```powershell
.venv\Scripts\python.exe pesquisa/trilha_modelo/scripts/confirmacao_br.py
```

## Regras

- O registro de cada etapa é commitado antes de rodar. Mudança depois disso é emenda datada no próprio registro.
- Nenhum script desta pasta lê o teste (09 e 10/09/2022) ou a cauda do HI-Small e do LI-Small. Também não lê o
  HI-Medium e o LI-Medium, que a trilha reserva para uma consulta única de confirmação (etapa M6).
- Intermediários grandes vão para `artefatos_ml/trilha_modelo/`, que o Git ignora.

## Veja também

- [Trilha de melhoria do modelo](../../docs/projeto/TRILHA_DO_MODELO.md): diagnóstico, princípios e etapas.
- [`hi_large/`](../hi_large/README.md): estudo anterior com registro antes da consulta e purga por tentativa.
