# img: figuras, capturas e marca

Imagens usadas pelos documentos, pelo README e pelo site.

## Conteúdo

| arquivo ou pasta | o que é | usado em |
|---|---|---|
| `arquitetura.svg` | Arquitetura do sistema | Manual; decisão 0001 |
| `fluxo_analise.svg` | Do envio do arquivo à investigação | Manual |
| `janela_tempo.svg` | Janela de 24 h de um atributo *point-in-time* | Manual |
| `divisao_temporal.svg` | Divisão temporal treino, validação e teste | Manual |
| `modelo_unificado.svg` | O artefato distribuído: um codificador e uma cabeça | Manual |
| `alerta_investigacao.svg` | Papel de um alerta numa investigação | Manual |
| `painel_visao.jpg` | Captura da Visão geral | README da raiz |
| `apresentacao_demo_analise.jpg`, `apresentacao_demo_resultados.jpg` | Capturas de reserva para a apresentação. Mostram a interface antiga (R27) | Apresentação |
| `capturas/atual_desktop_*.jpg` | Interface atual (17/11/2026), copiada sem mudança para o site | `scripts/site/preparar_imagens.py` |
| `capturas/depois_desktop_topo.jpg`, `depois_desktop_sequencia.jpg` | Recortadas para o site (`tela-dataset`, `tela-grafo`). Mostram a interface antiga (R27) | `scripts/site/preparar_imagens.py` |
| demais `capturas/antes_*` e `depois_*` | Antes e depois da revisão do painel de 11/11/2026 | Registro |
| `capturas/carbon/`, `capturas/redesign/`, `capturas/vivo/` | Evolução da interface em 15 e 16/11/2026 | Registro (`PAINEL_ANALISTA.md`) |
| `marca/nodewatch-logo-transparente.png` | Logo oficial; as versões da interface e do site são recortes dela | Interface, site, PDFs |

## Como usar

Depois de trocar uma captura usada pelo site, regenere as imagens dele:

```powershell
python scripts/site/preparar_imagens.py
```

## Regras

- Captura nova segue o padrão `<momento>_<largura>_<tela>.jpg`, por exemplo `atual_desktop_visao.jpg`.
- Captura feita sobre dias do treino ilustra a interface e não mede desempenho (RN-C05).
- As capturas de registro não são apagadas: mostram como a interface era.
- Figura que mostra um número segue o mapa de impacto de `ESCOPO_E_DIRETRIZES.md` (seção 5). Um exemplo é o "49"
  de `arquitetura.svg`.

## Veja também

- [`../apresentacao/SITE.md`](../apresentacao/SITE.md): como o site usa as imagens.
- [`../../testes/documentacao/test_imagens_do_site.py`](../../testes/documentacao/test_imagens_do_site.py):
  confere que as imagens do site vêm do script.
