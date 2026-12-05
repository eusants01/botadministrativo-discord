# Blender: Vila Royal (Fase C)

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
