# interface: painel do analista

Página do painel, servida pelo Flask em `/`. É feita em React 18 vendorizado, sem JSX e sem etapa de build, e
funciona sem internet. Todos os dados vêm de `/api/painel`; nada é fixado nos arquivos.

## Conteúdo

| arquivo ou pasta | o que é |
|---|---|
| `painel.html` | Página única: carrega o React, o CSS e os scripts na ordem certa |
| `assets/painel-base.js` | Utilidades, formatação pt-BR, sessão da aba, acesso à API e peças pequenas |
| `assets/painel-app.js` | Estado da página, navegação pelas vistas e fluxo principal |
| `assets/painel-secoes.js` | As vistas: Análise, Visão geral, Investigação, Transações e Detalhes, além da gaveta Operação e do Assistente |
| `assets/painel-grafo.js` | Grafo da conta em foco, em SVG próprio: disposições, enquadramento e desenho |
| `assets/painel-log.js` | Log da execução: transações já pontuadas, métricas e acompanhamento |
| `assets/painel.css` | Estilos, incluindo `forced-colors` e `prefers-reduced-motion` |
| `assets/nodewatch-logo.png`, `nodewatch-simbolo.png` | Marca, recortada da logo oficial em `docs/img/marca/` |
| `assets/vendor/` | React 18.3.1 e React DOM, com a licença |

## Como usar

Suba o servidor (`python src/servidor.py`) e abra `http://127.0.0.1:5000/`. Para testar sem mexer nos seus dados,
use o ambiente de teste: `python scripts/ambiente_teste.py`, que abre na porta 5001.

## Regras

- Sem biblioteca nova, sem CDN e sem build (RN-O05). Uma dependência nova no frontend exige decisão.
- Nenhum número é simulado: medida ausente aparece como "—", com o motivo (RN-E08).
- O rótulo do dataset não aparece na tela enquanto `EXIBIR.rotulo = false` em `painel-base.js` (RN-S08).
- O Flask serve só `painel.html` e `assets/`; este README não fica exposto.
- Tela nova ou mudada: atualize as capturas em `docs/img/capturas/` e rode `python scripts/site/preparar_imagens.py`.

## Veja também

- [`docs/guias/PAINEL_ANALISTA.md`](../docs/guias/PAINEL_ANALISTA.md): guia completo das telas e do design.
- [Documento principal, seção 5](../docs/DOCUMENTO_PRINCIPAL.md#5-telas): o que cada vista mostra e de qual rota vem.
