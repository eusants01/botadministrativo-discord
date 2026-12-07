"""Testes de interface da Fase E com a API SIMULADA (mocks do Playwright):
cosméticos exclusivos por cargo e Meu quarto Royal.
O backend real é coberto por tests/test_fase_e_backend.py.
Uso: python tests/e2e_fase_e.py http://127.0.0.1:8765   (CHROME_PATH opcional)"""
import asyncio, json, os, sys
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8765'
OUT = os.getenv('SHOTS', 'previews-teste')
results = []

def check(name, ok, detail=''):
    results.append({'teste': name, 'ok': bool(ok), 'detalhe': detail})
    print(('PASS ' if ok else 'FAIL ') + name + (f' — {detail}' if detail else ''))

EU, KANANDA, FECHADO = '100000000000000021', '100000000000000300', '100000000000000404'
ME = {'authenticated': True, 'id': EU, 'nome': 'Tatah', 'usuario': 'tatah', 'avatar': '', 'roles': [], 'cargos': [], 'oficial': True, 'staff': False,
      'notifications': [], 'perfil': {'display_name': 'Tatah', 'color': 'gold', 'frame': 'gold', 'fx': 'sparks', 'is_public': True, 'socials': {}, 'followers': 0, 'visits': 0, 'reactions': {}}}
EXCL = [('cgex', 'Sentinela da Corregedoria', 'Corregedoria Geral do Exército'), ('afex', 'Aliado de Honra', 'Afiliados do Exército Brasileiro'),
        ('judiciario', 'Guardião da Justiça', 'Poder Judiciário'), ('influenciador', 'Estrela em Ascensão', 'Influenciador'), ('booster', 'Impulso Royal', 'Booster')]
CAT_COS = {'titulo': [{'id': k, 'nome': t, 'exclusivo': True, 'cargo': c, 'disponivel': k == 'cgex'} for k, t, c in EXCL]
           + [{'id': 'estrela-inverno', 'nome': 'Estrela de Inverno', 'exclusivo': False, 'cargo': None, 'disponivel': True}],
           'moldura': [{'id': k, 'nome': 'Moldura ' + k, 'exclusivo': True, 'cargo': c, 'disponivel': k == 'cgex'} for k, _, c in EXCL],
           'banner': [{'id': k, 'nome': 'Banner ' + k, 'exclusivo': True, 'cargo': c, 'disponivel': k == 'cgex'} for k, _, c in EXCL]}
ITENS = [('cama', 'Cama de inverno', 2, 1, 1), ('sofa', 'Sofá Royal', 2, 1, 1), ('lareira', 'Lareira', 2, 1, 1), ('tapete', 'Tapete dourado', 2, 2, 2),
         ('poltrona', 'Poltrona de pinheiro', 1, 1, 2), ('mesa', 'Mesinha com vela', 1, 1, 2), ('estante', 'Estante de livros', 1, 1, 2), ('abajur', 'Abajur', 1, 1, 2),
         ('arvore', 'Árvore de Natal', 1, 1, 1), ('presentes', 'Pilha de presentes', 1, 1, 3), ('boneco', 'Boneco de neve', 1, 1, 1),
         ('taca-arvore', 'Taça da Árvore', 1, 1, 1), ('trofeu-memoria', 'Troféu da Memória', 1, 1, 1), ('trofeu-correio', 'Troféu do Correio', 1, 1, 1),
         ('estandarte-cgex', 'Estandarte · Corregedoria', 1, 1, 1)]
CAT_Q = [{'id': i, 'nome': n, 'w': w, 'h': h, 'limite': l, 'chao': i == 'tapete', 'disponivel': i != 'trofeu-memoria',
          **({'como': 'Conclua o jogo da memória natalina.'} if i == 'trofeu-memoria' else {})} for i, n, w, h, l in ITENS]
OPC = {'parede': {'creme': 'Creme de baunilha', 'vinho': 'Vinho Royal', 'pinheiro': 'Verde pinheiro', 'noite': 'Azul noite de Natal'},
       'piso': {'madeira': 'Tábuas de madeira', 'xadrez': 'Xadrez Royal', 'neve': 'Mármore de neve'},
       'luz': {'dia': 'Dia de inverno', 'aconchego': 'Lareira acesa', 'noite': 'Noite estrelada'},
       'visibilidade': {'eu': 'Só eu', 'membros': 'Integrantes da Família', 'publico': 'Público'}}
SUGESTAO = {'parede': 'creme', 'piso': 'madeira', 'luz': 'aconchego', 'visibilidade': 'membros',
            'itens': [{'id': 'tapete', 'x': 2, 'y': 2}, {'id': 'cama', 'x': 0, 'y': 4}, {'id': 'arvore', 'x': 4, 'y': 5}, {'id': 'abajur', 'x': 0, 'y': 3}]}
VISITA = {'parede': 'pinheiro', 'piso': 'xadrez', 'luz': 'noite', 'itens': [
    {'id': 'tapete', 'x': 2, 'y': 1}, {'id': 'sofa', 'x': 2, 'y': 5}, {'id': 'lareira', 'x': 0, 'y': 1}, {'id': 'arvore', 'x': 5, 'y': 5},
    {'id': 'estandarte-booster', 'x': 0, 'y': 5}, {'id': 'presentes', 'x': 4, 'y': 4}, {'id': 'trofeu-correio', 'x': 5, 'y': 0}]}


def mocker(calls, logged=True):
    async def api(route):  # MOCK
        req = route.request; url = req.url.split('?')[0]; body = json.loads(req.post_data) if req.post_data else None
        j = lambda d, s=200: route.fulfill(status=s, content_type='application/json', body=json.dumps(d))
        if url.endswith('/api/kingdom/me'): return await j(ME) if logged else await j({'detail': 'Entre com o Discord.'}, 401)
        if f'/membro/{KANANDA}' in url: return await j({'id': KANANDA, 'nome': 'Kananda', 'usuario': 'kananda', 'avatar': '', 'perfil': {'display_name': 'Kananda', 'is_public': True, 'socials': {}, 'reactions': {}, 'followers': 12, 'visits': 48, 'motto': 'Natal é estar junto.'}, 'ingresso_servidor': '2025-03-01T00:00:00Z'})
        if url.endswith('/api/cosmeticos'):
            if req.method == 'PUT': calls['cos'].append(body); return await j({'ok': True, 'equipado': body})
            return await j({'catalogo': CAT_COS, 'equipado': {'titulo': None, 'moldura': None, 'banner': None}})
        if f'/api/cosmeticos/de/{KANANDA}' in url: return await j({'titulo': 'booster', 'moldura': 'booster', 'banner': 'booster'})
        if '/api/cosmeticos/de/' in url: return await j(calls['cos'][-1] if calls['cos'] else {'titulo': None, 'moldura': None, 'banner': None})
        if url.endswith('/api/quarto/abertos'): return await j({'ids': [KANANDA]})
        if url.endswith(f'/api/quarto/{KANANDA}'): return await j({'quarto': VISITA, 'nome': 'Kananda', 'avatar': None, 'dono': False, 'grade': 6})
        if url.endswith(f'/api/quarto/{FECHADO}'): return await j({'detail': 'Esse quarto não está aberto para visitas.'}, 404)
        if url.endswith('/api/quarto'):
            if not logged: return await j({'detail': 'Entre com o Discord.'}, 401)
            if req.method == 'PUT': calls['quarto'].append(body); return await j({'ok': True, 'itens': len(body['itens'])})
            return await j({'quarto': SUGESTAO, 'salvo': False, 'catalogo': CAT_Q, 'opcoes': OPC, 'grade': 6, 'max': 20, 'nome': 'Tatah', 'uid': EU})
        return await route.continue_()
    return api


async def main():
    os.makedirs(OUT, exist_ok=True)
    calls = {'cos': [], 'quarto': []}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.getenv('CHROME_PATH') or None)
        ctx = await b.new_context(viewport={'width': 1440, 'height': 1000}); page = await ctx.new_page(); errs = []
        page.on('pageerror', lambda e: errs.append(str(e)))
        await page.route('**/api/**', mocker(calls))
        # MOCK: a página /membro/<id> real depende do banco (OG tags); aqui servimos o mesmo HTML do portal
        portal_html = await (await ctx.request.get(BASE + '/')).text()
        await page.route(lambda u: '/membro/' in u and '/api/' not in u, lambda r: r.fulfill(status=200, content_type='text/html', body=portal_html))
        S = lambda expr: page.evaluate(f'(() => {{ const S = window.RoyalQuarto.state; return {expr}; }})()')

        # ---------------------------------------------------------- cosméticos
        await page.goto(BASE + '/#meu-perfil'); await page.wait_for_selector('#loader', state='detached')
        await page.wait_for_selector('#rwc-editor:not([hidden]) input[name="rwc-titulo"]', timeout=8000)
        check('editor mostra os 5 títulos exclusivos', all([await page.locator(f'input[name="rwc-titulo"][value="{k}"]').count() == 1 for k, *_ in EXCL]))
        check('título de cargo que a pessoa não tem fica bloqueado', await page.is_disabled('input[name="rwc-titulo"][value="booster"]') and not await page.is_disabled('input[name="rwc-titulo"][value="cgex"]'))
        for t in ('titulo', 'moldura', 'banner'):
            await page.click(f'label.rwc-opt:has(input[name="rwc-{t}"][value="cgex"])')
        await page.wait_for_timeout(200)
        check('pré-visualização no cartão antes de salvar', await page.locator('#me-card .rwc-title--cgex').count() == 1
              and await page.locator('#me-card .pcard__av[data-rwframe="cgex"]').count() == 1 and await page.locator('#me-card .rwc-banner--cgex').count() == 1)
        await page.click('#rwc-save'); await page.wait_for_timeout(400)
        check('salvar envia título, moldura e banner', calls['cos'] == [{'titulo': 'cgex', 'moldura': 'cgex', 'banner': 'cgex'}], str(calls['cos']))
        await page.locator('#me-card').scroll_into_view_if_needed(); await page.wait_for_timeout(600)
        await page.locator('#me-card').screenshot(path=f'{OUT}/cosmeticos-meu-cartao.png')
        await page.click('#rwc-editor label.toggle'); await page.wait_for_timeout(100)
        check('chave “animar” desliga as animações neste aparelho', await page.evaluate("document.documentElement.classList.contains('rwc-static')"))
        check('sem animação: vídeo some e ícone vira estático', await page.evaluate("(() => { const v = document.querySelector('#me-card video[data-rwc-vid]'); const i = document.querySelector('#me-card .rwc-badge img'); return !!v && v.hidden && v.paused && i.src.endsWith('cgex-estatico.webp'); })()"))
        await page.click('#rwc-editor label.toggle')

        # ------------------------------------------- perfil de outra pessoa
        await page.goto(BASE + f'/membro/{KANANDA}'); await page.wait_for_selector('#profile-modal[open] .pcard[data-uid]', timeout=8000)
        await page.wait_for_selector('#profile-modal .rwc-title--booster', timeout=5000)
        check('perfil de outra pessoa mostra o conjunto do cargo dela', await page.locator('#profile-modal .pcard__av[data-rwframe="booster"]').count() == 1
              and await page.locator('#profile-modal .rwc-banner--booster').count() == 1)
        await page.wait_for_timeout(1800)
        vid = await page.evaluate("(() => { const v = document.querySelector('#profile-modal video[data-rwc-vid]'); return v ? {t: v.currentTime, p: v.paused, src: v.currentSrc} : null; })()")
        check('banner animado (vídeo da arte do cargo) toca quando aparece', bool(vid) and vid['t'] > 0 and not vid['p'] and vid['src'].endswith('booster.webm'), str(vid))
        icon = await page.get_attribute('#profile-modal .rwc-badge img', 'src')
        check('ícone animado do cargo no selo da moldura', icon.endswith('/icones/booster.webp'), icon)
        await page.wait_for_selector('#profile-modal .rwq-visit-btn', timeout=5000)
        await page.wait_for_timeout(500); await page.locator('#profile-modal .pcard').screenshot(path=f'{OUT}/cosmeticos-perfil-booster.png')
        await page.click('#profile-modal .rwq-visit-btn'); await page.wait_for_timeout(900)
        check('“Visitar quarto” abre o quarto da pessoa', 'quarto=' + KANANDA in page.url and await page.evaluate('window.RoyalWorld.current()') == 'quarto'
              and 'Kananda' in await page.inner_text('#rwq-owner'), page.url)
        check('visita é só leitura (sem painel de edição)', await page.is_hidden('#rwq-panel') and not await page.is_hidden('#rwq-back'))
        check('visita desenha todos os itens do quarto', await page.locator('#rwq-svg .rwq-item').count() == len(VISITA['itens']))
        await page.wait_for_timeout(400); await page.locator('#quarto .rwq__stage').screenshot(path=f'{OUT}/quarto-visita.png')
        await page.click('#rwq-back'); await page.wait_for_timeout(500)
        check('“Voltar ao meu quarto” abre o editor', not await page.is_hidden('#rwq-panel') and 'quarto=' not in page.url)

        # ---------------------------------------------------------- editor
        await page.goto(BASE + '/#quarto'); await page.wait_for_selector('#rwq-panel:not([hidden])', timeout=8000); await page.wait_for_timeout(300)
        check('sugestão inicial com 4 itens', await page.locator('#rwq-svg .rwq-item').count() == 4)
        check('troféu sem a lembrança fica bloqueado com a dica de como ganhar', await page.get_attribute('[data-pick="trofeu-memoria"]', 'aria-disabled') == 'true'
              and 'jogo da memória' in (await page.get_attribute('[data-pick="trofeu-memoria"]', 'title') or ''))
        check('estandarte do próprio cargo aparece no catálogo', await page.locator('[data-pick="estandarte-cgex"]').count() == 1)
        check('36 ladrilhos no chão', await page.locator('#rwq-svg .rwq-tile').count() == 36)
        await page.click('[data-pick="mesa"]'); await page.click('.rwq-tile[data-x="5"][data-y="0"]'); await page.wait_for_timeout(150)
        check('clicar no chão coloca o móvel', await S("S.q.itens.some(i => i.id === 'mesa' && i.x === 5 && i.y === 0)"))
        await page.click('[data-pick="poltrona"]'); await page.click('.rwq-tile[data-x="1"][data-y="4"]'); await page.wait_for_timeout(150)
        check('não deixa empilhar móveis (mensagem clara)', 'Já tem um item aí' in await page.inner_text('#rwq-status') and await S('S.q.itens.length') == 5, await page.inner_text('#rwq-status'))
        await page.keyboard.press('Escape'); await page.wait_for_timeout(100)
        check('Esc cancela a escolha', await S('S.pending') is None)
        await page.click('[data-pick="presentes"]')
        await page.keyboard.press('ArrowDown'); await page.keyboard.press('ArrowDown'); await page.keyboard.press('ArrowDown'); await page.keyboard.press('Enter'); await page.wait_for_timeout(150)
        check('setas + Enter colocam pelo teclado', await S("S.q.itens.some(i => i.id === 'presentes' && i.x === 1 && i.y === 1)"), str(await S('S.q.itens')))
        check('leitor de tela recebe o aviso', 'colocado' in await page.inner_text('#rwq-live'))
        await page.keyboard.press('Delete'); await page.wait_for_timeout(150)
        check('Delete remove o item selecionado', not await S("S.q.itens.some(i => i.id === 'presentes')"))
        mesa = page.locator('#rwq-svg .rwq-item[href*="/mesa.webp"]')
        await mesa.click(); await mesa.click(); await page.wait_for_timeout(100)
        await page.click('.rwq-tile[data-x="5"][data-y="2"]'); await page.wait_for_timeout(150)
        check('clicar duas vezes num móvel permite mover', await S("S.q.itens.some(i => i.id === 'mesa' && i.x === 5 && i.y === 2)"))
        await page.click('[data-pick="estandarte-cgex"]'); await page.click('.rwq-tile[data-x="1"][data-y="5"]')
        await page.select_option('#rwq-parede', 'noite'); await page.select_option('#rwq-luz', 'noite'); await page.select_option('#rwq-vis', 'publico')
        await page.click('#rwq-save'); await page.wait_for_timeout(400)
        sent = calls['quarto'][-1] if calls['quarto'] else {}
        check('salvar envia o quarto completo', sent.get('parede') == 'noite' and sent.get('visibilidade') == 'publico'
              and {'id': 'mesa', 'x': 5, 'y': 2} in sent.get('itens', []) and {'id': 'estandarte-cgex', 'x': 1, 'y': 5} in sent.get('itens', []), str(sent))
        check('confirmação de salvo', 'salvo' in (await page.inner_text('#rwq-status')).lower())
        await page.select_option('#rwq-parede', 'vinho'); await page.select_option('#rwq-luz', 'aconchego')
        await page.mouse.move(0, 0); await page.wait_for_timeout(400)
        await page.locator('#quarto .rwq__layout').screenshot(path=f'{OUT}/quarto-editor.png')
        await page.click('#rwq-reset'); await page.wait_for_timeout(150)
        check('desfazer volta ao que foi salvo', await S("S.q.parede") == 'noite')

        # visita a quarto fechado
        await page.goto(BASE + f'/?quarto={FECHADO}#quarto'); await page.wait_for_timeout(1200)
        check('quarto fechado mostra aviso honesto', 'não está aberto' in await page.inner_text('#rwq-owner') and await page.locator('#rwq-svg .rwq-item').count() == 0)

        # celular
        await page.set_viewport_size({'width': 390, 'height': 844})
        await page.goto(BASE + f'/?quarto={KANANDA}#quarto'); await page.wait_for_timeout(1500)
        box = await page.locator('#rwq-svg').bounding_box()
        check('quarto cabe na tela do celular', box and box['width'] <= 390 and box['width'] > 300, str(box))
        await page.locator('#quarto .rwq__stage').screenshot(path=f'{OUT}/quarto-celular.png')

        # sem login
        ctx2 = await b.new_context(viewport={'width': 1280, 'height': 900}); g = await ctx2.new_page()
        g.on('pageerror', lambda e: errs.append(str(e)))
        await g.route('**/api/**', mocker(calls, logged=False))
        await g.goto(BASE + '/#quarto'); await g.wait_for_selector('#loader', state='detached'); await g.wait_for_timeout(900)
        check('visitante vê quarto de exemplo e convite para entrar', await g.locator('#rwq-svg .rwq-item').count() == 8 and not await g.is_hidden('#rwq-guest') and await g.is_hidden('#rwq-panel'))
        await ctx2.close()

        check('sem erros de JavaScript', not errs, '; '.join(errs[:3]))
        await b.close()
    ok = sum(r['ok'] for r in results); print(f'\n{ok}/{len(results)} testes passaram')
    with open(f'{OUT}/resultado-fase-e.json', 'w', encoding='utf-8') as f: json.dump(results, f, ensure_ascii=False, indent=2)
    sys.exit(0 if ok == len(results) else 1)

asyncio.run(main())
