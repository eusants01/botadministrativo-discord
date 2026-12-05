# Fase C: instalação, deploy e rollback

A Fase C depende das Fases A e B.

## O que muda

| Item | Mudança |
|---|---|
| Backend e banco de dados | Nada. São só arquivos estáticos novos, mais a `royal_site.html` e o `royal-world.js` atualizados. |
| `assets/royal-world/vendor/three/` | Three.js r171 (licença MIT, com `LICENSE` incluída). Cerca de 900 KB sem compressão, baixados só quando a pessoa ativa o 3D. |
| `assets/royal-world/models/` | Vila (GLB de 280 KB) e o pôster que aparece enquanto ela carrega. |
| `blender/` | Script, `.blend` e renders. Não são servidos pelo site. |

**Atenção ao `.gitignore`:** ele não pode excluir `*.glb` nem `*.blend`. O atual não exclui.

## Testar

```bash
python -c "import uvicorn, painel; uvicorn.run(painel.app, port=8765)"   # em um terminal
python tests/e2e_fase_c.py http://127.0.0.1:8765                          # em outro
```

Teste também à mão: abra Mundo → Vila 3D, no seu PC e num celular.

## Deploy e rollback

- **Deploy:** igual ao das fases anteriores.
- **Rollback:** use “Redeploy” no deploy anterior, ou `git revert`. Não há dados nem banco envolvidos.
- **Desligar só o 3D:** remova o botão `data-view="3d"` da `royal_site.html`. O mapa 2D continua funcionando sozinho.
