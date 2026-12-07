"""Testes de interface das Fases H e I com a API SIMULADA (mocks do Playwright):
tema Noite Gelada, ícones 3D do cabeçalho, herói e destinos da vila, filme do Portal de Inverno,
Royal Radio com playlist, Caça aos enfeites, Trenó Royal e Montagem de presentes.
O backend real é coberto por tests/test_fase_hi_backend.py.
Uso: python tests/e2e_fase_hi.py http://127.0.0.1:8765   (CHROME_PATH opcional; BROWSER=chromium|firefox|webkit)"""
import asyncio, json, os, sys, time
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8765'
OUT = os.getenv('SHOTS', 'previews-teste')
BROWSER = os.getenv('BROWSER', 'chromium')
results = []


def check(name, ok, detail=''):
    results.append({'teste': name, 'ok': bool(ok), 'detalhe': detail})
    print(('PASS ' if ok else 'FAIL ') + name + (f' — {detail}' if detail else ''))


ME = {'authenticated': True, 'id': '100000000000000021', 'nome': 'Tatah', 'usuario': 'tatah', 'avatar': '', 'roles': [], 'cargos': [], 'oficial': True, 'staff': False,
      'notifications': [], 'perfil': {'display_name': 'Tatah', 'is_public': True, 'socials': {}, 'reactions': {}}}
ESCONDIDOS = {3: 'estrela', 9: 'boneco', 17: 'meia', 20: 'sino', 28: 'bengala', 33: 'presente'}  # MOCK
PEDIDOS = [{'caixa': 'azul', 'fita': 'dourada', 'enfeite': 'estrela'}, {'caixa': 'verde', 'fita': 'vermelha', 'enfeite': 'sino'}]  # MOCK


def mocker(calls, logged=True):
    async def api(route):  # MOCK
        req = route.request; url = req.url.split('?')[0]
        body = json.loads(req.post_data) if req.headers.get('content-type', '').startswith('application/json') and req.post_data else None
        j = lambda d, s=200: route.fulfill(status=s, content_type='application/json', body=json.dumps(d))
        if url.endswith('/api/kingdom/me'): return await j(ME) if logged else await j({'detail': 'Entre com o Discord.'}, 401)
        if url.endswith('/api/royal/me'): return await j({'authenticated': False})
        if url.endswith('/ranking'): return await j({'ranking': [], 'total': 6})
        if url.endswith('/api/jogos/enfeites'): calls['cav'] = []; return await j({'id': 'e1', 'linhas': 5, 'colunas': 7, 'total': 6})
        if '/api/jogos/enfeites/e1/cavar' in url:
            c = body['celula']; calls['cav'].append(c); ach = [x for x in calls['cav'] if x in ESCONDIDOS]
            out = {'achou': c in ESCONDIDOS, 'achados': len(ach), 'cavadas': len(calls['cav']), 'concluido': len(ach) == 6}
            if c in ESCONDIDOS: out['tipo'] = ESCONDIDOS[c]
            else: out['distancia'] = min(abs(c // 7 - r // 7) + abs(c % 7 - r % 7) for r in ESCONDIDOS if r not in calls['cav'])
            if out['concluido']: out['tempo'] = 12.0
            return await j(out)
        if url.endswith('/api/jogos/treno'): return await j({'id': 't1', 'semente': 424242, 'ticks': 450, 'chegada': 24, 'vidas': 3, 'faixas': 3, 'tps': 10})
        if '/api/jogos/treno/t1/fim' in url: calls['treno'] = body; return await j({'pontos': 2, 'vidas': 3, 'fim': 450, 'tempo': 46.0})
        if url.endswith('/api/jogos/presentes'): return await j({'id': 'p1', 'total': 2, 'opcoes': {'caixa': ['azul', 'vermelha', 'verde', 'dourada'], 'fita': ['dourada', 'prateada', 'vermelha'], 'enfeite': ['estrela', 'sino', 'floco', 'bengala']}, 'indice': 0, 'pedido': PEDIDOS[0]})
        if '/api/jogos/presentes/p1/montar' in url:
            i = body['indice']; calls['pres'].append(body); certo = {k: body[k] for k in ('caixa', 'fita', 'enfeite')} == PEDIDOS[i]; done = i == 1
            return await j({'certo': certo, 'correto': PEDIDOS[i], 'acertos': sum(1 for k, b in enumerate(calls['pres']) if {x: b[x] for x in ('caixa', 'fita', 'enfeite')} == PEDIDOS[k]), 'concluido': done, 'indice': None if done else 1, 'pedido': None if done else PEDIDOS[1], **({'tempo': 8.0} if done else {})})
        return await route.continue_()
    return api


async def main():
    os.makedirs(OUT, exist_ok=True)
    calls = {'cav': [], 'pres': []}
    async with async_playwright() as p:
        kind = getattr(p, BROWSER)
        b = await kind.launch(executable_path=os.getenv('CHROME_PATH') or None) if BROWSER == 'chromium' else await kind.launch()
        errs = []

        # ---------------------------------------------- 1ª visita: filme do Portal de Inverno
        ctx = await b.new_context(viewport={'width': 1440, 'height': 900}); page = await ctx.new_page()
        page.on('pageerror', lambda e: errs.append(str(e)))
        await page.route('**/api/**', mocker(calls))
        t0 = time.time(); await page.goto(BASE + '/')
        filme = await page.evaluate("new Promise((r) => setTimeout(() => r(!!document.querySelector('.rw-loader__film')), 400))")
        await page.wait_for_selector('#loader', state='detached', timeout=8000); dt = time.time() - t0
        check('Portal de Inverno: filme do Blender entra no computador', filme)
        check('Portal de Inverno: sai em até 5,5 s mesmo com o filme', dt < 5.5, f'{dt:.2f}s')
        await page.wait_for_timeout(600)

        # ---------------------------------------------------- tema e cabeçalho
        bg = await page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--rw-night').trim()")
        check('Tema Noite Gelada aplicado', bg.lower() == '#060d1c', bg)
        ics = await page.evaluate("[...document.querySelectorAll('.rw-nav > .rw-nav__item > .rw-nav__link .rw-ic3d')].map(i => [i.getAttribute('src').split('/').pop(), i.complete && i.naturalWidth > 0])")
        check('Cabeçalho: 5 ícones 3D carregados', len(ics) == 5 and all(ok for _, ok in ics), json.dumps(ics))
        check('Cabeçalho: ícones certos por botão', [n for n, _ in ics] == ['inicio.webp', 'mundo.webp', 'familia.webp', 'temporada.webp', 'memorias.webp'])
        ativo = await page.evaluate("getComputedStyle(document.querySelector('[data-rw-link=\"inicio\"].rw-nav__link')).backgroundImage")
        check('Cabeçalho: botão ativo em pílula dourada', 'gradient' in ativo)
        await page.click('[data-rw-group="temporada"]'); await page.wait_for_timeout(300)
        drop = await page.evaluate("[...document.querySelectorAll('#rw-drop-temporada .rw-ic3d')].map(i => i.complete && i.naturalWidth > 0)")
        check('Menu Temporada: ícones 3D carregam ao abrir', len(drop) == 5 and all(drop), str(drop))
        await page.keyboard.press('Escape')
        check('Menu: Esc fecha com o foco no botão', await page.locator('#rw-drop-temporada').is_hidden())
        radio_bg = await page.evaluate("getComputedStyle(document.getElementById('sound-toggle')).backgroundImage")
        check('Botão de música usa o rádio 3D', 'radio.webp' in radio_bg)

        # ------------------------------------------------------------ herói
        lcp = await page.evaluate("document.querySelector('.hero__slide img').currentSrc")
        check('Herói: cena noturna da vila', 'vila-noite' in lcp, lcp.split('/')[-1])
        n_dest = await page.locator('.rw-dest').count()
        check('Destinos da vila: 10 cartões', n_dest == 10)
        antes = await page.evaluate("document.getElementById('rw-destinos').scrollLeft")
        await page.click('[data-dest="1"]'); await page.wait_for_timeout(700)
        depois = await page.evaluate("document.getElementById('rw-destinos').scrollLeft")
        check('Destinos: seta avança o carrossel', depois > antes, f'{antes}→{depois}')
        await page.screenshot(path=f'{OUT}/hi-home-{BROWSER}.png')
        await page.click('.rw-dest[href="#lucky"]'); await page.wait_for_timeout(500)
        check('Destinos: cartão leva à área', await page.evaluate("document.documentElement.dataset.area") == 'lucky')

        # ------------------------------------------------------------ rádio
        await page.hover('#radio'); await page.click('#radio-lista'); await page.wait_for_selector('#radio-ol li')
        n_faixas = await page.locator('#radio-ol li').count()
        check('Royal Radio: lista com 9 faixas e capas', n_faixas == 9)
        await page.click('#radio-next'); await page.wait_for_timeout(200)
        tit = await page.text_content('#radio-titulo'); src = await page.evaluate("document.getElementById('bgm').getAttribute('src')")
        check('Royal Radio: próxima troca faixa e capa', tit == 'Lareira da Royal' and src.endswith('lareira-da-royal.mp3'), f'{tit} {src}')
        await page.click('#radio-prev'); await page.wait_for_timeout(200)
        check('Royal Radio: anterior volta', await page.text_content('#radio-titulo') == 'Lofi de Natal')
        await page.click('#radio-shuffle'); await page.click('#radio-repeat')
        st = await page.evaluate("[document.getElementById('radio-shuffle').getAttribute('aria-pressed'), document.getElementById('radio-repeat').dataset.modo, document.getElementById('bgm').loop]")
        check('Royal Radio: aleatório e repetir uma', st == ['true', 'uma', True], str(st))
        check('Royal Radio: nenhum áudio baixado sem play', await page.evaluate("document.getElementById('bgm').paused && document.getElementById('bgm').readyState === 0"))
        await page.screenshot(path=f'{OUT}/hi-radio-{BROWSER}.png', clip={'x': 0, 'y': 260, 'width': 760, 'height': 640})
        await page.keyboard.press('Escape')

        # ------------------------------------------------------------ jogos
        await page.goto(BASE + '/#jogos'); await page.wait_for_timeout(900)
        check('Jogos: seis abas', await page.locator('[data-jogo]').count() == 6)
        await page.click('[data-jogo="enfeites"]'); await page.click('#enf-novo'); await page.wait_for_selector('#enf-board [data-c]')
        await page.click('#enf-board [data-c="0"]'); await page.wait_for_selector('#enf-board [data-c="0"].is-vazio')
        dist = await page.text_content('#enf-board [data-c="0"] b')
        check('Caça: casa vazia mostra a distância do servidor', dist == '3', dist)
        for c in ESCONDIDOS:
            await page.click(f'#enf-board [data-c="{c}"]'); await page.wait_for_selector(f'#enf-board [data-c="{c}"].is-achado')
        fim = await page.text_content('#enf-status')
        check('Caça: acha os seis e termina', 'Todos os enfeites' in fim and await page.locator('.rw-enf__c.is-achado img').count() == 6, fim)
        await page.screenshot(path=f'{OUT}/hi-caca-{BROWSER}.png')

        await page.click('[data-jogo="treno"]'); await page.click('#treno-novo'); await page.wait_for_timeout(1200)
        e1 = await page.evaluate("RoyalTreno.estado()")
        await page.keyboard.press('ArrowLeft'); await page.wait_for_timeout(250); await page.keyboard.press('ArrowRight'); await page.keyboard.press('ArrowRight')
        await page.wait_for_timeout(300); e2 = await page.evaluate("RoyalTreno.estado()")
        check('Trenó: a corrida anda e grava as trocas de faixa', e2['tick'] > e1['tick'] and e2['movs'] == 3 and e2['faixa'] == 2, json.dumps({k: e2[k] for k in ('tick', 'movs', 'faixa')}))
        await page.click('#treno-pausa'); t1 = (await page.evaluate("RoyalTreno.estado()"))['tick']; await page.wait_for_timeout(600)
        check('Trenó: pausa congela', (await page.evaluate("RoyalTreno.estado()"))['tick'] == t1)
        await page.screenshot(path=f'{OUT}/hi-treno-{BROWSER}.png')
        await page.click('[data-jogo="presentes"]')
        check('Trenó: trocar de aba mantém pausado', (await page.evaluate("RoyalTreno.estado()"))['tick'] == t1)

        await page.click('#pres-novo'); await page.wait_for_selector('.rw-pres__bilhete')
        bil = await page.text_content('#pres-pedido')
        check('Presentes: bilhete do pedido', 'azul' in bil and 'estrela' in bil, bil)
        await page.wait_for_timeout(3300)
        check('Presentes: bilhete some (memória)', 'Bilhete guardado' in await page.text_content('#pres-pedido'))
        for g, v in (('caixa', 'azul'), ('fita', 'dourada'), ('enfeite', 'estrela')):
            await page.click(f'#pres-form input[name="{g}"][value="{v}"] >> xpath=..')
        await page.wait_for_timeout(450)  # a cor entra com transição
        cor = await page.evaluate("getComputedStyle(document.querySelector('.rw-gift__box')).backgroundColor")
        check('Presentes: prévia pinta a caixa', cor == 'rgb(47, 111, 179)', cor)
        await page.click('#pres-embrulhar'); await page.wait_for_selector('#pres-status.ok')
        await page.wait_for_selector('.rw-pres__bilhete')
        for g, v in (('caixa', 'verde'), ('fita', 'dourada'), ('enfeite', 'sino')):
            await page.click(f'#pres-form input[name="{g}"][value="{v}"] >> xpath=..')
        await page.click('#pres-embrulhar'); await page.wait_for_function("document.querySelector('#pres-pedido').textContent.includes('Oficina fechada')")
        check('Presentes: confere no servidor e fecha a oficina', calls['pres'][-1]['fita'] == 'dourada' and '1 de 6' in await page.text_content('#pres-pedido'))
        await page.screenshot(path=f'{OUT}/hi-presentes-{BROWSER}.png')

        # --------------------------------------------------------- celular
        m = await b.new_context(viewport={'width': 390, 'height': 844}); mp = await m.new_page()
        mp.on('pageerror', lambda e: errs.append('celular: ' + str(e)))
        await mp.route('**/api/**', mocker(calls, logged=False))
        await mp.goto(BASE + '/'); await mp.wait_for_selector('#loader', state='detached', timeout=8000)
        check('Celular: sem filme (versão leve)', await mp.evaluate("!document.querySelector('.rw-loader__film')"))
        lcpm = await mp.evaluate("document.querySelector('.hero__slide img').currentSrc")
        check('Celular: herói em retrato', 'retrato' in lcpm, lcpm.split('/')[-1])
        bot = await mp.evaluate("[...document.querySelectorAll('.rw-bottom .rw-ic3d')].map(i => i.complete && i.naturalWidth > 0)")
        check('Celular: barra inferior com 5 ícones 3D', len(bot) == 5 and all(bot), str(bot))
        check('Celular: sem rolagem lateral', await mp.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"))
        await mp.screenshot(path=f'{OUT}/hi-home-celular-{BROWSER}.png')
        await mp.goto(BASE + '/#jogos'); await mp.wait_for_timeout(800)
        await mp.click('[data-jogo="treno"]'); await mp.click('#treno-novo'); await mp.wait_for_timeout(500)
        check('Trenó: sem login roda em treino', 'treino' in (await mp.text_content('#treno-modo')).lower())
        check('Sem erros de JavaScript', not errs, '; '.join(errs[:3]))
        await b.close()
    ok = sum(r['ok'] for r in results)
    print(f'\n{ok}/{len(results)} verificações passaram ({BROWSER})')
    with open(f'{OUT}/e2e-fase-hi-{BROWSER}.json', 'w') as fh:
        json.dump(results, fh, ensure_ascii=False, indent=1)
    sys.exit(0 if ok == len(results) else 1)

asyncio.run(main())
