# ROYAL CHRISTMAS WORLD 2026 · Design system (Fase A)

O Figma e o código usam as mesmas variáveis:

- **Figma:** arquivo [ROYAL CHRISTMAS WORLD 2026 · Design System (Fase A)](https://www.figma.com/design/zVBmhOS8ylbnaCyedZaWAE), página “Ícones e tokens”.
- **Código:** `assets/royal-world/css/royal-world.css`. Ele é carregado depois de `royal26.css` e redefine os tokens antigos (`--night`, `--gold`, …) para a nova paleta.

## Cores

| Token CSS | Variável Figma | Valor | Uso |
|---|---|---|---|
| `--rw-night` | `night/900` → `color/bg/page` | `#0C111C` | fundo da página |
| `--rw-night-2` | `night/800` → `color/bg/surface` | `#111A29` | painéis |
| `--rw-night-3` | `night/700` → `color/bg/raised` | `#182336` | superfícies elevadas |
| `--rw-red` | `red/600` → `color/brand/red` | `#831F35` | Vermelho Royal |
| `--rw-pine` | `pine/700` → `color/brand/pine` | `#214D3B` | Verde pinheiro |
| `--rw-gold` | `gold/500` → `color/action/primary`, `color/icon/accent` | `#DDB66C` | Ouro imperial, ações e detalhe dos ícones |
| `--rw-gold-2` | `gold/300` → `color/text/accent` | `#F0D79F` | texto em destaque |
| `--rw-snow` | `snow/50` → `color/text/primary`, `color/icon/line` | `#FFF3DF` | Neve cremosa, texto principal |
| `--rw-ice` | `ice/400` → `color/brand/ice` | `#8CA8C4` | Azul glacial |
| `--rw-text-2` | `mist/200` → `color/text/secondary` | `#C9CFD8` | texto secundário |
| `--rw-text-3` | `mist/400` → `color/text/tertiary` | `#9FB0C3` | legendas |

### Contraste medido (WCAG 2.x)

| Combinação | Razão |
|---|---|
| `#FFF3DF` sobre `#0C111C` | 17,2:1 |
| `#C9CFD8` sobre `#0C111C` | 12,0:1 |
| `#9FB0C3` sobre `#0C111C` | 8,5:1 |
| `#DDB66C` sobre `#0C111C` | 9,9:1 |
| `#1B1206` sobre `#DDB66C` (botão dourado) | 9,7:1 |

Todas as combinações ficam acima de 4,5:1, inclusive em texto pequeno.

## Espaçamento e raio

| Grupo | Valores |
|---|---|
| Espaçamento | `--rw-s1` a `--rw-s8`: 4 · 8 · 12 · 16 · 24 · 32 · 48 · 72 px. No Figma: `spacing/1`…`spacing/8`, escopo Gap e tamanho. |
| Raio | `--rw-r-sm` 10, `--rw-r` 18, `--rw-r-lg` 28. No Figma: `radius/sm\|md\|lg`. |

- **Foco:** `--rw-focus` desenha um anel dourado de 2 px separado do elemento por 2 px da cor do fundo.

## Tipografia

As fontes são as mesmas que já estavam no projeto, todas locais em WOFF2:

| Papel | Família | Uso |
|---|---|---|
| Títulos editoriais | Fraunces (`--f-display`) | títulos |
| Rótulos | Cinzel (`--f-label`) | caixa-alta com espaçamento |
| Detalhes manuscritos | Pinyon Script (`--f-script`) | uso limitado |
| Texto | Manrope (`--f-text`) | corpo do texto |

## Ícones (17)

- **Fonte única:** `ferramentas/royal_icons.py`.
- **Grade e traço:** grade de 24 px e traço de 1,6 px. Cada ícone tem um detalhe em `--ic-accent`.
- **Arquivos gerados:**
  - `assets/royal-world/icons/*.svg`: arquivos avulsos com as cores fixas.
  - `assets/royal-world/icons/sprite.svg`: o sprite, também embutido em `royal_site.html`.
  - `assets/royal-world/icons/png/*.png`: PNG transparente de 128 px, exportado por `ferramentas/exportar_icones_png.py`.
- **Ícones:** Início, Mundo Royal, Família, Lucky Blocks, Correio, Eventos, Árvore, Jogos, Royal TV, Galeria, Coleção, Equipe, Perfil, Notificações, Rádio, Configurações e Discord. O Discord usa a marca oficial apenas para levar ao servidor.
- **Uso no código:** `<svg class="rw-ic" aria-hidden="true"><use href="#rw-correio"/></svg>`
- **Estados:**
  - Ativo (`aria-current="page"`): fundo dourado, e o detalhe muda para `--rw-red`.
  - Hover: realce suave do fundo.
  - Foco: `--rw-focus`.
  - Desabilitado: usar `aria-disabled="true"` com opacidade de 0,45.
- **No Figma:** cada ícone é o componente `Ícone/<nome>`. O traço está ligado a `color/icon/line` e o detalhe a `color/icon/accent`.

## Navegação por áreas

Cada aba abre uma área própria (`data-area`) em vez de rolar uma página única.

- **Endereços:** o roteador está em `assets/royal-world/js/royal-world.js`. Ele mantém os links profundos (`#cartoes`, `#perfis`, `#mundo`…), os endereços antigos (`#advento` → Eventos, `#talentos` → Família, …) e os botões voltar e avançar.
- **Sem JavaScript:** todas as áreas continuam visíveis.

| Tela | Navegação |
|---|---|
| Desktop | Início, Mundo e três grupos com menus acessíveis: **Família** (Família, Equipe, Meu perfil), **Temporada** (Correio, Lucky Blocks, Eventos) e **Memórias** (Galeria, Royal TV). |
| Celular | Barra fixa com Início, Mundo, Família, Correio e Mais. O “Mais” abre o menu completo agrupado. |
