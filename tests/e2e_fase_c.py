"""Testes da Fase C (Vila 3D). Requer WebGL no Chromium (SwiftShader em modo headless).
Uso: python tests/e2e_fase_c.py http://127.0.0.1:8765   (CHROME_PATH opcional)"""
import asyncio, json, os, sys, time
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8765'
OUT = os.getenv('SHOTS', 'previews-teste')
results = []
GL = ['--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--enable-webgl']

def check(name, ok, detail=''):
    results.append({'teste': name, 'ok': bool(ok), 'detalhe': detail})
    print(('PASS ' if ok else 'FAIL ') + name + (f' — {detail}' if detail else ''))

async def open_mundo(b, **kw):
    ctx = await b.new_context(**kw); pg = await ctx.new_page(); reqs = []; errs = []
    pg.on('request', lambda r: reqs.append(r.url)); pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(BASE + '/#mundo'); await pg.wait_for_selector('#loader', state='detached'); await pg.wait_for_timeout(400)
    return ctx, pg, reqs, errs

async def ready(pg, t=30000):
    await pg.wait_for_function("document.getElementById('rw-3d').classList.contains('is-ready') || (document.getElementById('rw-3d').hidden && document.getElementById('rw-3d-note').textContent)", timeout=t)

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        exe = os.getenv('CHROME_PATH') or None
        b = await p.chromium.launch(executable_path=exe, args=GL)
        ctx, pg, reqs, errs = await open_mundo(b, viewport={'width': 1440, 'height': 950})
        check('GLB e Three.js não carregam antes de pedir o 3D', not any(('.glb' in u or 'three.' in u) for u in reqs))
        t0 = time.time(); await pg.click('[data-view="3d"]'); await ready(pg)
        dt = time.time() - t0
        info = await pg.evaluate('RoyalWorldDebug.info()')
        check('vila 3D carrega sob demanda', info is not None, f'{dt:.2f}s; {info}')
        check('9 destinos selecionáveis no 3D (8 construções + árvore central)', info and len(info['areas']) == 9, str(info and info['areas']))
        check('vila v2 animada (clipes do Blender tocando)', info and info.get('animacoes', 0) >= 20, f"{info and info.get('animacoes')} animações")
        check('orçamento de render (≤ 50 mil triângulos, ≤ 250 draw calls)', info and info['triangles'] <= 50000 and info['calls'] <= 250, f"{info and info['triangles']} tri, {info and info['calls']} calls")
        await pg.wait_for_timeout(800); await pg.screenshot(path=f'{OUT}/vila3d-desktop.png')
        pt = await pg.evaluate("RoyalWorldDebug.screenOf('galeria')")
        await pg.mouse.click(pt['x'], pt['y']); await pg.wait_for_timeout(300)
        check('toque/clique numa construção abre o painel certo', 'museu royal' in (await pg.inner_text('#rw-place')).lower())
        for cam in ('in', 'in', 'left', 'right', 'out', 'reset'):
            await pg.click(f'[data-cam="{cam}"]')
        check('controles de câmera (girar, zoom, recentralizar) funcionam sem erro', not errs, json.dumps(errs[:2]))
        await pg.click('.rw-b[data-go="lucky"]', force=True) if await pg.is_visible('.rw-b[data-go="lucky"]') else None
        await pg.click('.rw-dests a[href="#lucky"]'); await pg.wait_for_timeout(300)
        check('sair do Mundo libera a GPU (3D descartado)', await pg.evaluate('RoyalWorldDebug.info()') is None)
        await pg.go_back(); await ready(pg)
        check('voltar ao Mundo reabre o 3D escolhido', await pg.evaluate('RoyalWorldDebug.info()') is not None)
        # perda de contexto → volta ao 2D
        await pg.evaluate("document.querySelector('#rw-3d-host canvas').getContext('webgl2').getExtension('WEBGL_lose_context').loseContext()")
        await pg.wait_for_timeout(400)
        check('perda de contexto WebGL volta ao mapa 2D', await pg.is_hidden('#rw-3d') and await pg.is_visible('#rw-map'), await pg.inner_text('#rw-3d-note'))
        await ctx.close()

        # falha ao baixar o modelo
        ctx, pg, _, _ = await open_mundo(b, viewport={'width': 1280, 'height': 900})
        await pg.route('**/*.glb*', lambda r: r.abort())
        await pg.click('[data-view="3d"]'); await ready(pg)
        check('modelo indisponível: fallback 2D com aviso', await pg.is_visible('#rw-map') and 'mapa 2D' in await pg.inner_text('#rw-3d-note'))
        await ctx.close()

        # celular
        ctx, pg, _, _ = await open_mundo(b, viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
        await pg.click('[data-view="3d"]'); await ready(pg)
        sw = await pg.evaluate('document.documentElement.scrollWidth')
        check('3D no celular (versão leve) sem rolagem horizontal', await pg.evaluate('RoyalWorldDebug.info()') is not None and sw <= 391, str(sw))
        await pg.wait_for_timeout(500); await pg.screenshot(path=f'{OUT}/vila3d-390.png')
        await ctx.close(); await b.close()

        # movimento reduzido: vila parada
        b = await p.chromium.launch(executable_path=exe, args=GL)
        ctx, pg, _, _ = await open_mundo(b, viewport={'width': 1280, 'height': 900}, reduced_motion='reduce')
        await pg.click('[data-view="3d"]'); await ready(pg)
        check('movimento reduzido: vila 3D sem animações', (await pg.evaluate('RoyalWorldDebug.info()'))['animacoes'] == 0)
        await ctx.close(); await b.close()

        # navegador sem WebGL
        b2 = await p.chromium.launch(executable_path=exe, args=['--disable-webgl', '--disable-3d-apis'])
        ctx, pg, reqs, _ = await open_mundo(b2, viewport={'width': 1280, 'height': 900})
        dis = await pg.get_attribute('[data-view="3d"]', 'aria-disabled')
        check('sem WebGL: botão 3D desabilitado e mapa 2D completo', dis == 'true' and await pg.locator('.rw-b').count() == 9, await pg.inner_text('#rw-3d-note'))
        await b2.close()
    json.dump(results, open(f'{OUT}/resultados-fase-c.json', 'w'), ensure_ascii=False, indent=1)
    print(f"\n{sum(r['ok'] for r in results)}/{len(results)} aprovados")

asyncio.run(main())
