# Blender: modelos do Royal Christmas World

Tudo foi gerado por script no Blender 5.3. Para refazer um modelo, abra o Blender, rode o script em **Scripting → Abrir → Executar** (ou `blender -b -P scripts/<arquivo>.py`) e exporte o GLB.

Estilo: peças em bloco com chanfro, sombreamento plano e texturas próprias, no espírito de jogos de construção por blocos. Não há logotipos, personagens ou texturas de terceiros.

## Base comum

| Arquivo | O que é |
|---|---|
| `scripts/blocos_lib.py` | Biblioteca de peças usada por todos os modelos (classe `Peca`). |
| `../ferramentas/texturas_blocos.py` | Gera as 11 texturas de 256 px que repetem sem emenda (ruído espectral periódico): tijolo, tijolo creme, madeira clara e escura, telhas vinho, verde e azul, ardósia, pedra, calçada e neve. Salva em `textures/blocos/` da pasta de trabalho do Blender. |

**Como a `Peca` funciona**
- Formas: `box`, `wedge`, `prism`, `cyl`, `ball`, `roof` e `text`.
- Detalhes prontos: `janela`, `porta`, `varal` de luzes, `pingentes` de gelo, `chamine`, `lanterna`, `cerca`, `presente` e `objeto`.
- Chanfro só em peças com 14 cm ou mais na menor medida. Peças finas ficam retas, para não gastar triângulos.
- UV em projeção de caixa medida em metros, então as texturas não esticam.
- Os textos usam a primeira fonte disponível da lista `FONTES` (Georgia Bold, Arial Black, Arial Bold, DejaVu Serif Bold).

## Vila v3 (a usada no site)

| Arquivo | O que é |
|---|---|
| `scripts/vila_royal_v3.py` | A vila inteira, com a mesma planta das versões anteriores. Todos os objetos clicáveis mantêm o nome `rw_<área>` usado pelo Three.js. |
| `scenes/vila_royal_v3.blend` | Cena editável. |
| `renders/v3_*.webp` | Prévias: geral, mansão, praça, câmara, casas, conselho, correio, estúdio e museu. |
| `referencias/conceito-vila-forgegui.webp` | Arte conceitual gerada no ForgeGUI. Serviu só de referência de clima e cor. |

**O que ganhou detalhe:** fachadas texturizadas, molduras e peitoris nas janelas, varais de luzes, pingentes de gelo, telhados com beiral, lanternas, cercas, presentes e montes de neve.

**Animações** (Three.js toca em loop):
- estrela da árvore;
- Lucky Block flutuando;
- fumaça das chaminés;
- trenó;
- parabólica do estúdio;
- 16 luzes da praça;
- bandeira do conselho;
- braço do boneco de neve;
- chama das lanternas tremulando.

**Números:**
- cerca de 50 mil triângulos e 172 chamadas de desenho;
- **907 KB** no site (`assets/royal-world/models/vila_royal_v3.glb`).

O teste de interface da Fase C aceita até 60 mil triângulos e 250 chamadas. Antes eram 50 mil, e o limite subiu por causa do detalhe novo.

## Lucky Block e Câmara dos Tesouros

| Arquivo | O que é |
|---|---|
| `scripts/lucky_block.py` | Diorama da câmara (`lb_camara`) com o bloco (`lb_bloco`): corpo, tampa, clarão translúcido, 28 confetes, faíscas e chamas. |
| `scenes/lucky_block.blend` | Cena editável. |
| `renders/lucky_{parado,abrindo,frente}.webp` | Prévias. |
| `referencias/conceito-lucky-forgegui.webp` | Arte conceitual do ForgeGUI (só referência). |

**Animações:** a linha do tempo tem dois trechos, que o site separa com `AnimationUtils.subclip`:
- quadros 0–119: **parado**, em loop;
- quadros 120–239: **abrir**, tocado uma vez.

A abertura no site é só **demonstração visual**. Não sorteia nada, não abre bloco nenhum e não mexe nas Lucky Blocks reais.

**Números:** cerca de 14,8 mil triângulos, 52 chamadas de desenho e **264 KB** (`assets/royal-world/models/lucky_block.glb`).

## Itens do “Meu quarto Royal”

| Arquivo | O que é |
|---|---|
| `scripts/quarto_itens_v2.py` | Os 19 itens refeitos com mais detalhe, na mesma câmera isométrica 2:1 da versão anterior. Assim, as posições e as âncoras do quarto continuam valendo. |
| `scenes/quarto_itens_v2.blend` | Cena editável, com uma coleção por item. |
| `renders/quarto_itens_v2.webp` | Folha de contato. |
| `scripts/quarto_itens.py` | A versão da Fase E, guardada como referência. |

Os estandartes dos 5 cargos levam o emblema real de cada cargo (de `ferramentas/arte-cargos/`). Os sprites ficam em `assets/royal-world/quarto/`, com `sprites.json` (âncoras `ax`/`ay`). Ao todo, pesam 46 KB.

## Otimização dos GLB

```bash
npx -y @gltf-transform/cli@4 optimize entrada.glb saida.glb \
  --compress meshopt --texture-compress webp --texture-size 512 \
  --simplify false --instance true --join true --join-meshes false \
  --join-named false --flatten false --palette true
```

Os nomes `rw_*` e `lb_*` precisam sobreviver à otimização, por isso `--join-named false` e `--flatten false`.

## Versões antigas

`vila_royal.py` (v1) e `vila_royal_blocos.py` (v2) continuam aqui, com as cenas e os renders delas, só como histórico. O site usa a v3.

## Fase H: ícones 3D, noite na vila, intro e capas

### Ícones 3D do cabeçalho

| Arquivo | O que é |
|---|---|
| `scripts/icones_3d.py` | Cria 26 mini-objetos, um por botão ou peça de jogo, na paleta Noite Gelada + dourado. Renderiza cada um em 256 px com fundo transparente. |
| `scenes/icones_3d.blend` | Cena editável, com todos os ícones lado a lado. |
| `renders/icones_3d.webp`, `renders/icones_jogos.webp` | Folhas de contato, com prévias em 24 e 36 px. |

**Peças feitas direto em BMesh:** não há `bpy.ops` de malha e o Blender não é reiniciado. Assim o script roda pelo complemento MCP sem derrubar a conexão.

**Iluminação:** o EEVEE usa três luzes de área (quente, recorte frio e preenchimento), com a vista AgX Punchy.

**No site:** os ícones ficam em `assets/royal-world/icones3d/*.webp`, com 128 px e cerca de 5 KB cada.

### Noite na vila (herói), intro e capas

| Arquivo | O que é |
|---|---|
| `scripts/heroi_noite.py` | Parte da `vila_royal_v3.blend` e monta a cena noturna, com as funções listadas abaixo. |
| `scenes/heroi_noite.blend` | Cena noturna, com a animação da intro. |
| `renders/heroi_desktop.webp`, `renders/heroi_mobile.webp`, `renders/intro_quadros.webp`, `renders/capas_radio.webp`, `renders/destinos_vila.webp` | Prévias. |

**O que a cena tem:**
- céu em degradê com estrelas;
- lua;
- 22 montanhas;
- 140 pinheiros em volta, como cópias ligadas;
- luar azul e luzes quentes;
- duas folhas de porta articuladas na mansão, com a luz do salão atrás.

**Funções do script:**

| Função | O que faz |
|---|---|
| `preparar()` | Monta a cena. |
| `render_herois()` | Renderiza o herói no computador (2400×1350) e no celular (1080×1700). |
| `animar_intro()` | Anima os quadros 1 a 66: a câmera contorna a árvore, as janelas acendem e as portas abrem. |
| `render_intro(ini, fim)` | Renderiza a intro em blocos, a 960×540. |
| `render_capas()` | Renderiza as 8 capas do Royal Radio. |
| `render_destinos()` | Renderiza os 10 cartões “Destinos da vila”. |

**Vídeo da intro:** o ffmpeg monta os quadros em `assets/royal-world/heroi/intro-portal.mp4` (480 KB) e `.webm` (530 KB).
