# Blender: Vila Royal

## Vila v2 em blocos, animada (a versão usada no site)

| Arquivo | O que é |
|---|---|
| `scripts/vila_royal_blocos.py` | Gera a vila v2 com a mesma planta e proporção da v1, em peças de bloco com chanfro, cores de plástico liso e sombreamento plano. O visual lembra jogos de construção por blocos, sem logotipos, personagens ou texturas de terceiros. |
| `scenes/vila_royal_blocos.blend` | A cena editável. |
| `renders/blocos_geral.webp`, `renders/blocos_mansao.webp` | Prévias renderizadas. |

**Animações:** 27 clipes de 10 s, a 24 qps, tocados em loop pelo Three.js:
- estrela da árvore girando;
- Lucky Block dourado flutuando;
- fumaça das 3 chaminés;
- trenó com rena dando a volta na praça;
- antena do estúdio;
- 12 luzes da praça piscando;
- bandeira do conselho;
- boneco de neve acenando.

**Números:** cerca de 28 mil triângulos. O GLB tem 2,6 MB no original e **466 KB** no site, com `EXT_meshopt_compression`, WebP e instâncias. O decodificador meshopt do Three.js (25 KB) também é carregado só quando o 3D é ativado.

Para otimizar o GLB:

```bash
npx @gltf-transform/cli@4 optimize vila_royal_blocos.glb vila_royal_blocos_opt.glb \
  --compress meshopt --texture-compress webp --texture-size 768 \
  --simplify false --instance true --join false --flatten false
```

## Vila v1 (histórico da Fase C)


| Arquivo | O que é |
|---|---|
| `scripts/vila_royal.py` | Gera a cena inteira: construções, árvore, pinheiros instanciados, postes, caminhos, câmeras de prévia e luz. Também salva o `.blend` e exporta o GLB. Testado no Blender 5.3. |
| `scenes/vila_royal.blend` | A cena editável. As texturas oficiais ficam na pasta `textures` ao lado da pasta de trabalho. |
| `renders/vila_geral.webp`, `renders/vila_mansao.webp` | Prévias renderizadas no EEVEE. |

## Como regenerar

1. Abra o Blender e defina a variável de ambiente `RCW3D_BASE` com a pasta de trabalho. Sem ela, o script usa `C:\Users\danin\Documents\RoyalChristmasWorld3D`.
2. Coloque `textures/crest-natal.png` e `textures/bruna-card.png` nessa pasta. São as artes oficiais do projeto.
3. Em Scripting, abra `vila_royal.py` e clique em Run. O script cria `scenes/vila_royal.blend` e `exports/vila_royal.glb`.
4. Otimize o GLB para o site. A otimização reduz o arquivo de 1,29 MB para cerca de 280 KB e mantém os 8 objetos selecionáveis:

```bash
npx @gltf-transform/cli@4 optimize vila_royal.glb vila_royal_opt.glb \
  --compress quantize --texture-compress webp --texture-size 768 \
  --simplify false --instance true --join false --flatten false
```

5. Copie o resultado para `assets/royal-world/models/vila_royal.glb` e troque o `?v=` em `assets/royal-world/js/world3d.js`.

## Convenções

- **Construções selecionáveis:** cada uma é o objeto `rw_<área>`, com as propriedades `rw_area`, `rw_nome` e `rw_desc`. Elas são exportadas como `extras` e chegam ao Three.js em `userData`.
- **Eixos e escala:** escala em metros; o exportador converte o eixo Z para cima em Y para cima.
- **Personagens:** a Bruna aparece pelo retrato oficial em 2D, num estandarte da fachada. O brasão é a textura oficial aplicada num medalhão, sem redesenho. Os personagens em 3D não foram modelados (veja o relatório da Fase C).
