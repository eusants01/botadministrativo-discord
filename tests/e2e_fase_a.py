"""Testes Playwright da Fase A (portal servido localmente, sem bot: Discord indisponível).
Uso: python tests/e2e_fase_a.py http://127.0.0.1:8765   (CHROME_PATH opcional)"""
import asyncio, json, os, sys, time
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8765'
OUT = 'previews-teste'
results = []

def check(name, ok, detail=''):
    results.append({'teste': name, 'ok': bool(ok), 'detalhe': detail})
    print(('PASS ' if ok else 'FAIL ') + name + (f' — {detail}' if detail else ''))

async def new(browser, **kw):
    ctx = await browser.new_context(**kw)
    page = await ctx.new_page()
    errors = []
    page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: errors.append(str(e)))
    return ctx, page, errors

async def visible_areas(page):
    return await page.evaluate("""[...document.querySelectorAll('main > [data-area]')].filter(s=>getComputedStyle(s).display!=='none').map(s=>s.id||s.dataset.area)""")

async def main():
    import os; os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.getenv('CHROME_PATH') or None)

        # 1) Primeira visita desktop: loader sai sozinho e rápido
        ctx, page, errs = await new(b, viewport={'width': 1440, 'height': 900})
        t0 = time.time(); await page.goto(BASE + '/')
        await page.wait_for_selector('#loader', state='detached', timeout=6000)
        dt = time.time() - t0
        check('loader sai sozinho (1ª visita, desktop)', dt < 5.5, f'{dt:.2f}s até sair')
        check('body sem bloqueio de rolagem', not await page.evaluate("document.body.classList.contains('rw-locked')"))
        await page.wait_for_timeout(1500)
        await page.screenshot(path=f'{OUT}/desktop-1440-inicio.png')
        check('home sem contagem regressiva', await page.locator('#countdown').count() == 0)
        check('título novo da home', 'Uma família.' in await page.inner_text('.hero__title'))
        va = await page.evaluate("[...document.querySelectorAll('main > [data-area]')].filter(s=>getComputedStyle(s).display!=='none').map(s=>s.dataset.area)")
        check('somente área Início visível', set(va) == {'inicio', '*'}, str(va))
        hl = await page.inner_text('#rw-highlights-list')
        check('destaques sem dados inventados (offline)', 'conectado' in hl or 'ainda não publicou' in hl, hl.strip()[:90])
        check('estatística de contribuidores não inventada', (await page.inner_text('#stat-contrib')).strip() == '—')
        # 2) Mesma sessão: introdução não se repete
        await page.reload(); await page.wait_for_timeout(300)
        check('intro não repete na mesma sessão', await page.locator('#loader').count() == 0)
        # 3) Roteamento por áreas, aliases, voltar/avançar
        await page.click('[data-rw-group="temporada"]'); await page.click('#rw-drop-temporada a[href="#cartoes"]')
        await page.wait_for_timeout(300)
        check('Correio abre área própria', await visible_areas(page) == ['cartoes', ''] or 'cartoes' in await visible_areas(page) and 'inicio' not in await visible_areas(page), str(await visible_areas(page)))
        check('título da aba muda', (await page.title()).startswith('Correio'), await page.title())
        await page.screenshot(path=f'{OUT}/desktop-1440-correio.png')
        await page.go_back(); await page.wait_for_timeout(250)
        check('voltar retorna ao Início', 'inicio' in await visible_areas(page))
        await page.go_forward(); await page.wait_for_timeout(250)
        check('avançar volta ao Correio', 'cartoes' in await visible_areas(page))
        await page.goto(BASE + '/#advento'); await page.wait_for_timeout(400)
        check('alias #advento → Eventos', 'eventos' in await visible_areas(page) and page.url.endswith('#eventos'), page.url)
        await page.goto(BASE + '/#perfis'); await page.wait_for_timeout(400)
        check('âncora interna #perfis abre Família', 'membros' in await visible_areas(page))
        # 4) Dropdown por teclado
        await page.goto(BASE + '/#inicio'); await page.wait_for_timeout(300)
        await page.focus('[data-rw-group="familia"]'); await page.keyboard.press('Enter'); await page.wait_for_timeout(100)
        focused = await page.evaluate('document.activeElement.getAttribute("href")')
        check('Enter abre menu Família e foca 1º item', focused == '#membros', str(focused))
        await page.keyboard.press('ArrowDown'); f2 = await page.evaluate('document.activeElement.getAttribute("href")')
        check('Seta ↓ navega no menu', f2 == '#equipe', str(f2))
        await page.keyboard.press('Escape'); await page.wait_for_timeout(100)
        st = await page.evaluate('[document.activeElement.dataset.rwGroup, document.getElementById("rw-drop-familia").hidden]')
        check('Esc fecha e devolve foco', st == ['familia', True], str(st))
        # 5) Mundo Royal
        await page.goto(BASE + '/#mundo'); await page.wait_for_timeout(500)
        await page.screenshot(path=f'{OUT}/desktop-1440-mundo.png')
        await page.click('.rw-b[data-go="lucky"]'); await page.wait_for_timeout(150)
        txt = await page.inner_text('#rw-place')
        check('clique na construção mostra nome/descrição/botão', 'Lucky Blocks' in txt and await page.locator('#rw-place a[href="#lucky"]').count() == 1, txt[:60])
        await page.focus('.rw-b[data-go="galeria"]'); await page.keyboard.press('Enter'); await page.wait_for_timeout(100)
        check('Enter na construção foca o botão real', await page.evaluate('document.activeElement.getAttribute("href")') == '#galeria')
        await page.keyboard.press('Enter'); await page.wait_for_timeout(300)
        check('botão leva à área Galeria', 'galeria' in await visible_areas(page))
        check('lista acessível de destinos (9, com a árvore)', await page.locator('.rw-dests a').count() == 9)
        await page.goto(BASE + '/#mundo'); await page.wait_for_timeout(300)
        await page.click('.rw-b[data-go="lucky"]'); await page.wait_for_timeout(200)
        await page.screenshot(path=f'{OUT}/desktop-1440-mundo-selecionado.png')
        for a in ['membros', 'eventos', 'equipe', 'meu-perfil', 'lucky', 'galeria', 'royal-tv']:
            await page.goto(BASE + '/#' + a); await page.wait_for_timeout(350)
            await page.screenshot(path=f'{OUT}/desktop-1440-{a}.png')
        check('sem erros de console (desktop)', not [e for e in errs if '503' not in e and 'Failed to load resource' not in e], json.dumps(errs[:5], ensure_ascii=False))
        await ctx.close()

        # 6) Pular introdução
        ctx, page, _ = await new(b, viewport={'width': 1280, 'height': 800})
        await page.goto(BASE + '/', wait_until='commit')
        await page.wait_for_selector('.rw-loader__skip', timeout=3000)
        t0 = time.time(); await page.click('.rw-loader__skip')
        await page.wait_for_selector('#loader', state='detached', timeout=2000)
        check('botão Pular fecha na hora', time.time() - t0 < 1.0, f'{time.time()-t0:.2f}s')
        await ctx.close()
        # 7) JS principal falhando: tela de abertura ainda sai
        ctx, page, _ = await new(b, viewport={'width': 1280, 'height': 800})
        await page.route('**/royal-world.js*', lambda r: r.abort()); await page.route('**/royal26.js*', lambda r: r.abort())
        await page.goto(BASE + '/'); await page.wait_for_timeout(5600)
        vis = await page.evaluate("getComputedStyle(document.getElementById('loader')).display")
        scroll = await page.evaluate("getComputedStyle(document.body).overflow")
        check('JS falhou: loader some e rolagem livre', vis == 'none' and scroll != 'hidden', f'display={vis} overflow={scroll}')
        check('JS falhou: todas as áreas visíveis', len(await visible_areas(page)) >= 10)
        await ctx.close()
        # 8) Sem JavaScript
        ctx, page, _ = await new(b, viewport={'width': 1280, 'height': 800}, java_script_enabled=False)
        await page.goto(BASE + '/'); await page.wait_for_timeout(300)
        check('sem JS: loader não aparece', await page.evaluate("getComputedStyle(document.getElementById('loader')).display") == 'none')
        await ctx.close()
        # 9) Movimento reduzido
        ctx, page, _ = await new(b, viewport={'width': 1280, 'height': 800}, reduced_motion='reduce')
        t0 = time.time(); await page.goto(BASE + '/'); await page.wait_for_selector('#loader', state='detached', timeout=5000)
        check('movimento reduzido: transição simples', time.time() - t0 < 4.5, f'{time.time()-t0:.2f}s')
        await ctx.close()
        # 10) Rede lenta (3G simulado via CDP)
        ctx, page, _ = await new(b, viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
        cdp = await ctx.new_cdp_session(page)
        await cdp.send('Network.emulateNetworkConditions', {'offline': False, 'latency': 400, 'downloadThroughput': 50000, 'uploadThroughput': 20000})
        t0 = time.time(); await page.goto(BASE + '/', wait_until='commit')
        await page.wait_for_selector('#loader', state='attached', timeout=20000); t1 = time.time()
        await page.wait_for_selector('#loader', state='hidden', timeout=12000)  # oculto ou removido
        check('rede lenta (400 ms, 400 kbit/s): loader sai em ≤ 5 s após o HTML', time.time() - t1 <= 5.2, f'{time.time()-t1:.2f}s após o HTML; {time.time()-t0:.2f}s desde o pedido')
        await ctx.close()

        # 11) Celular e larguras
        for w, h in [(320, 640), (375, 812), (390, 844), (768, 1024), (1024, 768), (1440, 900), (1920, 1080)]:
            mobile = w < 768
            ctx, page, errs = await new(b, viewport={'width': w, 'height': h}, is_mobile=mobile, has_touch=mobile)
            await page.goto(BASE + '/'); await page.wait_for_selector('#loader', state='detached', timeout=6000)
            await page.wait_for_timeout(1200)
            over = []
            for a in ['inicio', 'mundo', 'membros', 'cartoes', 'meu-perfil', 'eventos']:
                await page.goto(BASE + '/#' + a); await page.wait_for_timeout(250)
                sw = await page.evaluate('document.documentElement.scrollWidth')
                if sw > w + 1: over.append(f'{a}:{sw}')
                if w in (320, 390, 768) and a in ('inicio', 'mundo', 'cartoes'):
                    await page.screenshot(path=f'{OUT}/w{w}-{a}.png')
            check(f'{w}px sem rolagem horizontal', not over, ', '.join(over))
            if mobile:
                await page.goto(BASE + '/#inicio'); await page.wait_for_timeout(200)
                check(f'{w}px barra inferior visível', await page.is_visible('.rw-bottom'))
                await page.click('#rw-more'); await page.wait_for_timeout(250)
                check(f'{w}px menu completo abre', await page.is_visible('#mobile-menu'))
                if w == 390: await page.screenshot(path=f'{OUT}/w390-menu.png')
                await page.keyboard.press('Escape'); await page.wait_for_timeout(150)
                back = await page.evaluate('document.activeElement.id')
                check(f'{w}px Esc fecha menu e devolve foco', back == 'rw-more', back)
            await ctx.close()
        await b.close()
    json.dump(results, open('previews-teste/resultados.json', 'w'), ensure_ascii=False, indent=1)
    print(f"\n{sum(r['ok'] for r in results)}/{len(results)} aprovados")

asyncio.run(main())
