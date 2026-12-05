"""Testes de interface da Fase D com a API SIMULADA (mocks do Playwright).
O backend real é coberto por tests/test_fase_d_backend.py.
Uso: python tests/e2e_fase_d.py http://127.0.0.1:8765   (CHROME_PATH opcional)"""
import asyncio, json, os, re, sys
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8765'
OUT = os.getenv('SHOTS', 'previews-teste')
results = []

def check(name, ok, detail=''):
    results.append({'teste': name, 'ok': bool(ok), 'detalhe': detail})
    print(('PASS ' if ok else 'FAIL ') + name + (f' — {detail}' if detail else ''))

ME = {'authenticated': True, 'id': '100000000000000021', 'nome': 'Tatah', 'usuario': 'tatah', 'avatar': '', 'roles': [], 'cargos': [], 'oficial': True, 'staff': True,
      'notifications': [], 'perfil': {'display_name': 'Tatah', 'color': 'gold', 'frame': 'gold', 'fx': 'sparks', 'is_public': True, 'socials': {}, 'followers': 0, 'visits': 0, 'reactions': {}}}
TIPOS = {'bola': 'Bola', 'laco': 'Laço', 'sino': 'Sino', 'estrela': 'Estrela', 'borboleta': 'Borboleta', 'presente': 'Presente', 'coroa': 'Coroa Royal'}
DECK = ['estrela', 'sino', 'presente', 'arvore', 'coroa', 'coracao', 'floco', 'enfeite'] * 2

async def main():
    os.makedirs(OUT, exist_ok=True)
    calls = {'arvore': [], 'virar': [], 'conteudo': []}
    state = {'enfeites': [{'id': 1, 'slot': 0, 'tipo': 'estrela', 'mensagem': 'Feliz Natal!', 'autor': None, 'meu': False, 'quando': '2026-12-05T05:00:00Z'}], 'open': None, 'found': set(), 'moves': 0}

    async def api(route):  # MOCK
        req = route.request; url = req.url; body = json.loads(req.post_data) if req.post_data else None
        j = lambda d, s=200: route.fulfill(status=s, content_type='application/json', body=json.dumps(d))
        if url.endswith('/api/kingdom/me'): return await j(ME)
        if '/api/portal/eu' in url: return await j({'autenticado': True, 'equipe': True})
        if url.endswith('/api/arvore') and req.method == 'POST':
            calls['arvore'].append(body)
            state['enfeites'].append({'id': 2, 'slot': body['slot'], 'tipo': body['tipo'], 'mensagem': body['mensagem'], 'autor': 'Tatah' if body['mostrar_autor'] else None, 'meu': True, 'quando': '2026-12-05T06:00:00Z'})
            return await j({'ok': True, 'id': 2})
        if url.endswith('/api/arvore'):
            return await j({'slots': 48, 'tipos': TIPOS, 'limite': 3, 'meus': sum(e['meu'] for e in state['enfeites']), 'moderador': True, 'arvore_discord': 12, 'enfeites': state['enfeites']})
        if '/api/jogos/memoria/ranking' in url: return await j({'ranking': [{'nome': 'Kananda', 'movimentos': 9, 'segundos': 41.0}]})
        if url.endswith('/api/jogos/memoria'): return await j({'id': 'partida-teste', 'cartas': 16})
        if '/virar' in url:
            i = body['carta']; calls['virar'].append(i)
            if state['open'] is None: state['open'] = i; return await j({'carta': i, 'simbolo': DECK[i], 'par': None, 'movimentos': state['moves'], 'concluido': False})
            a = state['open']; state['open'] = None; state['moves'] += 1; par = DECK[a] == DECK[i]
            if par: state['found'] |= {a, i}
            return await j({'carta': i, 'simbolo': DECK[i], 'outra': a, 'simbolo_outra': DECK[a], 'par': par, 'movimentos': state['moves'], 'concluido': len(state['found']) == 16, 'tempo': 30.0})
        if '/api/colecao/me' in url:
            return await j({'lembrancas': [{'id': 'coroa', 'nome': 'Coroa de Inverno', 'como': 'x', 'obtida': True}, {'id': 'patinho', 'nome': 'Patinho Natalino', 'como': 'Conclua o jogo', 'obtida': False}],
                            'discord': [{'id': 'sino', 'nome': 'Sino Royal', 'raridade': 'Comum', 'obtida': True, 'na_arvore': True}]})
        if '/api/conteudo?tipo=video' in url:
            return await j({'categorias': ['Recaps', 'Bastidores', 'Eventos', 'Clipes'], 'itens': [
                {'id': 5, 'titulo': 'Recap da ceia', 'descricao': 'A noite toda', 'categoria': 'Recaps', 'url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ', 'created_at': ''},
                {'id': 6, 'titulo': 'Bastidores da árvore', 'descricao': '', 'categoria': 'Bastidores', 'url': 'https://youtu.be/abcdefghijk', 'created_at': ''}]})
        if '/api/conteudo?tipo=arte' in url: return await j({'categorias': ['Banners', 'Ilustrações', 'Eventos', 'Identidade'], 'itens': []})
        if url.endswith('/api/conteudo') and req.method == 'POST': calls['conteudo'].append(body); return await j({'ok': True, 'id': 9})
        return await route.continue_()

    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.getenv('CHROME_PATH') or None)
        ctx = await b.new_context(viewport={'width': 1440, 'height': 1000}); page = await ctx.new_page(); errs = []
        page.on('pageerror', lambda e: errs.append(str(e)))
        await page.route('**/api/**', api)
        await page.goto(BASE + '/#arvore'); await page.wait_for_selector('#loader', state='detached'); await page.wait_for_timeout(1200)
        check('árvore com 48 galhos', await page.locator('[data-slot]').count() == 48)
        check('estatística real (inclui árvore do Discord)', '1 de 48' in await page.inner_text('#tree-stats') and '12 enfeites na árvore do Discord' in await page.inner_text('#tree-stats'))
        await page.click('[data-slot="0"]'); await page.wait_for_timeout(150)
        d = await page.inner_text('#tree-detail')
        check('enfeite ocupado mostra mensagem e “Autor anônimo”', 'Feliz Natal!' in d and 'Autor anônimo' in d and 'moderação' in d, d.replace('\n', ' | '))
        await page.focus('[data-slot="0"]'); await page.keyboard.press('ArrowRight'); await page.keyboard.press('ArrowDown'); await page.keyboard.press('Enter'); await page.wait_for_timeout(150)
        check('setas e Enter escolhem galho pelo teclado', await page.inner_text('#tree-slot') == '8')
        await page.click('label.rw-tipo:has(input[value="borboleta"])'); await page.fill('#tree-form input[name="mensagem"]', 'Com carinho')
        await page.click('#tree-form label.toggle'); await page.click('#tree-form button[type=submit]'); await page.wait_for_timeout(400)
        check('pendurar envia galho, tipo, mensagem e consentimento', calls['arvore'] == [{'slot': 7, 'tipo': 'borboleta', 'mensagem': 'Com carinho', 'mostrar_autor': False}], str(calls['arvore']))
        check('lista mostra o novo enfeite', 'Borboleta' in await page.inner_text('#tree-list'))
        await page.screenshot(path=f'{OUT}/arvore.png')

        # jogo (partida registrada, deck do mock)
        await page.goto(BASE + '/#jogos'); await page.wait_for_function("document.getElementById('game-mode').textContent.includes('registrada')", timeout=8000)
        check('placar real carregado', 'Kananda' in await page.inner_text('#game-rank'))
        await page.click('#game-new'); await page.wait_for_timeout(300)
        check('modo partida registrada para quem entrou', 'registrada' in (await page.inner_text('#game-mode')).lower(), await page.inner_text('#game-mode') + ' / ' + await page.inner_text('#game-status'))
        await page.click('#game-board [data-i="0"]'); await page.click('#game-board [data-i="1"]'); await page.wait_for_timeout(1300)
        check('par errado volta a virar para baixo', await page.get_attribute('#game-board [data-i="0"]', 'aria-label') == 'Carta 1, virada para baixo')
        await page.click('#game-pause'); check('pausa desabilita o tabuleiro', await page.is_disabled('#game-board [data-i="2"]')); await page.click('#game-pause')
        for k in range(8):
            await page.click(f'#game-board [data-i="{k}"]'); await page.click(f'#game-board [data-i="{k + 8}"]'); await page.wait_for_timeout(120)
        st = await page.inner_text('#game-status')
        check('conclusão confirmada pelo servidor', 'todos os pares' in st and 'Patinho' in st, st)
        await page.screenshot(path=f'{OUT}/jogos.png')

        # coleção
        await page.goto(BASE + '/#colecao'); await page.wait_for_timeout(500)
        txt = await page.inner_text('#colecao')
        check('coleção mostra lembranças e itens do Discord', 'Coroa de Inverno' in txt and 'Sino Royal' in txt and await page.locator('.rw-col__item.is-on').count() == 2)

        # TV
        await page.goto(BASE + '/#royal-tv'); await page.wait_for_timeout(500)
        check('nenhum iframe antes do clique', await page.locator('#tv-player iframe').count() == 0)
        await page.click('#tv-filters [data-cat="Bastidores"]'); await page.wait_for_timeout(100)
        check('filtro por categoria', await page.locator('#tv-list [data-v]').count() == 1)
        await page.click('#tv-filters [data-cat="Todos"]'); await page.fill('#tv-search', 'ceia'); await page.wait_for_timeout(100)
        await page.click('#tv-list [data-v]'); await page.wait_for_timeout(200)
        src = await page.get_attribute('#tv-player iframe', 'src')
        check('vídeo carrega sob demanda via youtube-nocookie', src and src.startswith('https://www.youtube-nocookie.com/embed/dQw4w9WgXcQ'), src)
        check('formulário da equipe visível para staff', await page.is_visible('[data-staff-form="video"] summary'))

        # museu
        await page.goto(BASE + '/#galeria'); await page.wait_for_timeout(500)
        total = await page.locator('#gallery .gitem').count()
        await page.click('#gallery-filters [data-cat="Eventos"]'); await page.wait_for_timeout(100)
        check('museu filtra por categoria', await page.locator('#gallery .gitem').count() == 2 and total == 14, f'{total} → 2')
        await page.click('#gallery .gitem'); await page.wait_for_timeout(200)
        await page.click('#lb-img'); zoom = await page.get_attribute('#lb-img', 'class')
        check('lightbox abre e dá zoom', await page.is_visible('#lightbox') and 'is-zoom' in (zoom or ''))
        await page.keyboard.press('Escape')

        # mapa: árvore central leva à árvore comunitária
        await page.goto(BASE + '/#mundo'); await page.wait_for_timeout(400)
        await page.click('.rw-b[data-go="arvore"]'); await page.wait_for_timeout(150)
        check('árvore do mapa é um destino', await page.locator('#rw-place a[href="#arvore"]').count() == 1)
        check('sem erros de JavaScript', not errs, json.dumps(errs[:3], ensure_ascii=False))
        await ctx.close()

        # visitante: modo treino local e convite para entrar
        g = await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True); gp = await g.new_page()
        async def guest(route):
            u = route.request.url
            if u.endswith('/api/kingdom/me') or u.endswith('/api/royal/me'): return await route.fulfill(status=200, content_type='application/json', body='{"authenticated":false}')
            return await api(route)
        await gp.route('**/api/**', guest)
        await gp.goto(BASE + '/#jogos'); await gp.wait_for_selector('#loader', state='detached'); await gp.wait_for_timeout(600)
        await gp.click('#game-new'); await gp.wait_for_timeout(200)
        check('visitante joga em modo treino', 'treino' in (await gp.inner_text('#game-mode')).lower())
        seen = {}; found = set(); guard = 0
        while len(found) < 16 and guard < 60:
            guard += 1
            todo = [i for i in range(16) if i not in found]
            a = todo[0]
            await gp.click(f'#game-board [data-i="{a}"]'); la = await gp.get_attribute(f'#game-board [data-i="{a}"]', 'aria-label'); sa = la.split(': ')[1]
            pair = next((k for k, v in seen.items() if v == sa and k != a and k not in found), None)
            bidx = pair if pair is not None else next(i for i in todo if i != a and i not in seen)
            await gp.click(f'#game-board [data-i="{bidx}"]'); lb = await gp.get_attribute(f'#game-board [data-i="{bidx}"]', 'aria-label'); sb = lb.split(': ')[1]
            seen[a], seen[bidx] = sa, sb
            if sa == sb: found |= {a, bidx}
            else: await gp.wait_for_timeout(1000)
        st = await gp.inner_text('#game-status')
        check('modo treino completo no celular, sem contar no placar', 'todos os pares' in st and 'Entre com o Discord' in st, st)
        sw = await gp.evaluate('document.documentElement.scrollWidth')
        check('Royal Games no celular sem rolagem horizontal', sw <= 391, str(sw))
        await gp.screenshot(path=f'{OUT}/jogos-390.png', full_page=False)
        await gp.goto(BASE + '/#arvore'); await gp.wait_for_timeout(500); await gp.click('[data-slot="5"]'); await gp.wait_for_timeout(150)
        check('visitante vê convite para entrar ao escolher galho livre', await gp.is_visible('#tree-guest') and await gp.is_hidden('#tree-form'))
        await b.close()
    json.dump(results, open(f'{OUT}/resultados-fase-d.json', 'w'), ensure_ascii=False, indent=1)
    print(f"\n{sum(r['ok'] for r in results)}/{len(results)} aprovados")

asyncio.run(main())
