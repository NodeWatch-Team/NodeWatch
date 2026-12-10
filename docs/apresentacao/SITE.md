# Site de apresentação (artigo técnico)

O site da amostra tecnológica é um **artigo técnico** que aprofunda o vídeo pitch. Ele é publicado **somente pelo GitHub Pages**, a partir da raiz do repositório:

```
index.html          página única do artigo (raiz do repositório)
.nojekyll           impede o Jekyll do Pages de filtrar arquivos e pastas
site-assets/
├── css/site.css    estilos (tema escuro do NodeWatch)
├── css/vivo.css    camada visual e de movimento: ambiente, abertura, revelações, superfícies e efeitos por bloco
├── js/vivo.js      sistema de movimento: scroll, contadores, luz dos cartões, fluxos SVG
├── js/vivo-rede.js rede neural do fundo; roda num Web Worker (OffscreenCanvas) e, sem suporte, na própria página
├── js/site.js      menu, ampliação das capturas, link ativo, entrada suave (sem a camada viva)
├── js/artigo.js    demonstrações em React 18: conversão do score (bloco 3), pipeline em abas (bloco 4), painel em 4 abas (bloco 5)
├── vendor/         react-18.3.1 e react-dom-18.3.1 (UMD, cópia de interface/assets/vendor) + licença
└── img/            logo, ícones, og-image e capturas tela-*.jpg
```

## Regras para não quebrar no GitHub Pages

- Todos os caminhos no `index.html` começam com `./site-assets/…`. Nunca use `/…` (aponta para a raiz do domínio `github.io`, não do repositório) nem `../…`.
- Nomes de arquivos e pastas do site em **minúsculas**: o servidor do Pages diferencia maiúsculas de minúsculas.
- Nada depende do Flask, de `/api` ou de CDN: React vem de `site-assets/vendor/`, sem Babel (os componentes usam `React.createElement`).
- Se o React não carregar, cada demonstração (`#conversao-score`, `#pipeline-interativo`, `#painel-demo`) mostra a versão estática que está dentro dela.
- A camada viva (`vivo.css` + `vivo.js`) só decora: não altera textos nem números. Contadores e rótulos "decodificados" sempre terminam no texto original do HTML. Com "reduzir movimento" no sistema, tudo aparece parado e completo; sem `vivo.js`, a abertura em CSS termina visível do mesmo jeito.
- Para desligar a camada viva, remova as duas linhas de `vivo.*` e o trecho `nv-intro` do `<head>` do `index.html`.
- Desempenho: React e `artigo.js` carregam depois do `load` (ou quando o leitor se aproxima das demonstrações); o player do YouTube só carrega no clique da capa. Em toque, telas pequenas ou aparelhos modestos, `html.nv-leve` liga versões simplificadas dos efeitos mais caros (ver a seção 15 de `vivo.css`).
- Evite animar `left`/`top`, `box-shadow`, `filter` ou variáveis no `:root` em laços infinitos: prefira `transform` e `opacity` (de preferência numa camada própria).

## Publicar

1. No GitHub: **Settings → Pages → Build and deployment → Deploy from a branch**, branch `main`, pasta `/ (root)`.
2. O endereço fica `https://<usuario>.github.io/<repositorio>/`.

Para conferir antes do push, sirva a raiz do repositório:

```bash
python -m http.server 8000
```

e abra `http://127.0.0.1:8000/`.

## Estrutura do artigo

Sete blocos, na ordem do menu (`index.html`):

| Bloco | Menu | Conteúdo |
|---|---|---|
| 0 | Início | Título, a ideia em três frases (a máquina prioriza, a rede mostra, o analista decide) e o vídeo pitch |
| 1 | Problema & Arquitetura | Por que cada transação parece normal; tipologias em grafo; evolução da versão legada para a arquitetura atual (decisão 0001) |
| 2 | Criação do ML | Aprendizado supervisionado, base sintética IBM AML, 49 atributos causais, divisão temporal, por que as tipologias ficam fora da entrada e o segundo modelo, do cenário brasileiro |
| 3 | Métricas & Score | O que cada métrica significa para a fila e a conversão de `predict_proba` para 0–1000 (demonstração em React) |
| 4 | Produção & Eficiência | As cinco etapas do pipeline (demonstração em React), eficiência medida e observabilidade |
| 5 | Painel & Grafos | Demonstração do painel em 4 abas (React) e capturas |
| 6 | Escopo & Equipe | Escopo ético, limitações, ficha acadêmica e equipe |

## Fonte dos números

| Número | Fonte |
|---|---|
| 5.078.345 transações, 5.177 positivas, 8 tipologias, recall por tipologia | `docs/ml/RELATORIO_ML.md`, seção 1 |
| AP 0,464; precisão 0,627; recall 0,407 (teste) | `docs/ml/RELATORIO_ML.md`, seção 1.3 |
| Período de teste consultado três vezes até 02/11/2026 | `docs/ml/RELATORIO_ML.md`, seção 4 |
| LI-Small: precisão 0,275, recall 0,200, AP 0,175 (análise de 15/11/2026) | `docs/academico/linguagens_formais_e_automatos/Grupo1_Sprint3.md`, tabela de resultados |
| 49 atributos (27 de comportamento, 7 de formato, 15 de moeda) | `modelos/metadados_modelo.json`; `docs/guias/COMO_FUNCIONA_O_NODEWATCH.md`, seção 6.3 |
| Faixas 0–300 / 301–700 / 701–1000 e conversão ancorada no limiar 0,0910 | `src/painel/score.py` |
| Modelo brasileiro: 34 atributos, limiar 0,2444, AP sem continuação 0,447 (0,407 a 0,502), precisão 0,780, recall 0,435, AP do modelo do IBM 0,018, 481.320 transações | `pesquisa/trilha_modelo/CONFIRMACAO_BR_RELATORIO.md`; `modelos/brasil/metadados_modelo.json` |

## Imagens

`python scripts/site/preparar_imagens.py` (na raiz, precisa de Pillow) regenera `site-assets/img/` a partir de `docs/img/capturas/` e `docs/img/marca/nodewatch-logo-transparente.png`, sem alterar os originais. As capturas vêm do ambiente de teste (`scripts/ambiente_teste.py`), com transações sintéticas geradas por ele entre 01/09/2022 e 06/09/2022, dias que estão no treino do modelo; o artigo avisa que elas ilustram a interface e não medem desempenho.
