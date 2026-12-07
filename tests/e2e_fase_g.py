"""Testes de interface da Fase G com a API SIMULADA (mocks do Playwright):
Configurações, eventos editoriais, Minha sorte (Lucky), Câmara 3D (demonstração),
Quiz natalino e Quebra-cabeça de brasões.
O backend real é coberto por tests/test_fase_g_backend.py.
Uso: python tests/e2e_fase_g.py http://127.0.0.1:8765   (CHROME_PATH opcional; BROWSER=chromium|firefox|webkit)"""
import asyncio, json, os, sys
from datetime import datetime, timedelta, timezone
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8765'
OUT = os.getenv('SHOTS', 'previews-teste')
BROWSER = os.getenv('BROWSER', 'chromium')
results = []


def check(name, ok, detail=''):
    results.append({'teste': name, 'ok': bool(ok), 'detalhe': detail})
    print(('PASS ' if ok else 'FAIL ') + name + (f' — {detail}' if detail else ''))


EU = '100000000000000021'
ME = {'authenticated': True, 'id': EU, 'nome': 'Tatah', 'usuario': 'tatah', 'avatar': '', 'roles': [], 'cargos': [], 'oficial': True, 'staff': True,
      'notifications': [], 'perfil': {'display_name': 'Tatah', 'color': 'gold', 'frame': 'gold', 'fx': 'sparks', 'is_public': True, 'socials': {}, 'followers': 0, 'visits': 0, 'reactions': {}}}
AGORA = datetime.now(timezone.utc)
iso = lambda d: d.isoformat().replace('+00:00', 'Z')
EVENTOS = [  # MOCK: eventos fictícios só para o teste de interface
    {'id': 1, 'title': 'Karaokê de Natal', 'description': 'Canções no canal de voz.', 'starts_at': iso(AGORA - timedelta(minutes=20)), 'ends_at': iso(AGORA + timedelta(hours=1)),
     'requisitos': 'Estar no canal de voz.', 'premiacao': '', 'image_id': 'abc', 'attendees': 3, 'attendee_list': []},
    {'id': 2, 'title': 'Amigo secreto', 'description': 'Sorteio entre quem confirmar.', 'starts_at': iso(AGORA + timedelta(days=3)), 'ends_at': None,
     'requisitos': '', 'premiacao': 'Presentes trocados entre participantes.', 'image_id': None, 'attendees': 0, 'attendee_list': []},
    {'id': 3, 'title': 'Noite de filmes', 'description': 'Já aconteceu.', 'starts_at': iso(AGORA - timedelta(days=4)), 'ends_at': iso(AGORA - timedelta(days=4) + timedelta(hours=2)),
     'requisitos': '', 'premiacao': '', 'image_id': None, 'attendees': 7, 'attendee_list': []},
]
PRESENTES = {'pendentes': [{'id': 'p1', 'rarity': 'Raro', 'reward': 'Cargo cosmético temporário', 'protocol': 'LB-0001', 'created_at': iso(AGORA), 'status': 'Pendente',
                            'claimable': True, 'ticket_url': None}],
             'entregues': [{'id': 'p2', 'rarity': 'Comum', 'reward': 'Moldura de inverno', 'protocol': 'LB-0002', 'created_at': iso(AGORA), 'status': 'Entregue', 'claimable': False, 'ticket_url': None}]}
QUIZ = [('Em que mês é comemorado o Natal?', ['Novembro', 'Dezembro', 'Janeiro', 'Outubro'], 1), ('Qual árvore é decorada?', ['Ipê', 'Palmeira', 'Pinheiro', 'Jabuticabeira'], 2)]
PNG = bytes.fromhex('89504e470d0a1a0a0000000d4948445200000001000000010806000000'
                    '1f15c4890000000d49444154789c6360f8cfc0f01f0005fe02fea7d1a0f20000000049454e44ae426082')


def mocker(calls, logged=True):
    async def api(route):  # MOCK
        req = route.request; url = req.url.split('?')[0]; qs = req.url.split('?')[1] if '?' in req.url else ''
        body = json.loads(req.post_data) if req.headers.get('content-type', '').startswith('application/json') and req.post_data else None
        j = lambda d, s=200: route.fulfill(status=s, content_type='application/json', body=json.dumps(d))
        if url.endswith('/api/kingdom/me'): return await j(ME) if logged else await j({'detail': 'Entre com o Discord.'}, 401)
        if url.endswith('/api/royal/me'): return await j({'authenticated': False})
        if '/api/portal/eu' in url: return await j({'autenticado': logged, 'equipe': logged})
        if url.endswith('/api/kingdom/events'):
            return await j({'events': EVENTOS + calls['eventos'], 'agora': iso(AGORA), 'joined': [1] if logged else []})
        if '/api/kingdom/media/' in url: return await route.fulfill(status=200, content_type='image/png', body=PNG)
        if url.endswith('/api/kingdom/media') and req.method == 'POST': calls['upload'].append(req.headers.get('content-type')); return await j({'id': 'img9'})
        if url.endswith('/api/kingdom/admin/event'):
            calls['admin'].append(body); calls['eventos'].append({'id': 9, 'attendees': 0, 'attendee_list': [], 'ends_at': body.get('ends_at'), **{k: body.get(k) for k in ('title', 'description', 'starts_at', 'requisitos', 'premiacao', 'image_id')}})
            return await j({'ok': True, 'id': 9})
        if url.endswith('/api/royal/lucky/me'):
            if not logged: return await j({'detail': 'Entre com o Discord.'}, 401)
            f = dict(x.split('=') for x in qs.split('&') if '=' in x).get('filtro', 'pendentes')
            itens = PRESENTES.get(f, PRESENTES['pendentes'] + PRESENTES['entregues'] if f == 'todos' else [])
            if calls['claim']: itens = [dict(i, ticket_url='https://discord.com/channels/1/2') for i in itens]
            return await j({'items': itens, 'has_more': False})
        if '/api/royal/lucky/claim/' in url:
            calls['claim'].append(url.rsplit('/', 1)[1]); return await j({'ok': True, 'message': 'Pedido enviado à equipe.', 'ticket_url': 'https://discord.com/channels/1/2'})
        if url.endswith('/api/jogos/quiz/ranking'): return await j({'ranking': [{'nome': 'Tatah', 'acertos': 2, 'segundos': 14.2}], 'total': 2})
        if url.endswith('/api/jogos/quiz'):
            calls['quiz'] = []; q = QUIZ[0]; return await j({'id': 'q1', 'total': 2, 'pergunta': {'indice': 0, 'texto': q[0], 'opcoes': q[1]}})
        if '/api/jogos/quiz/q1/responder' in url:
            i = body['indice']; q = QUIZ[i]; certo = body['opcao'] == q[2]; calls['quiz'].append(certo); done = i == 1
            nxt = None if done else {'indice': 1, 'texto': QUIZ[1][0], 'opcoes': QUIZ[1][1]}
            return await j({'certo': certo, 'correta': q[2], 'acertos': sum(calls['quiz']), 'concluido': done, 'proxima': nxt, **({'tempo': 9.5} if done else {})})
        if url.endswith('/api/jogos/brasao/ranking'): return await j({'ranking': []})
        if url.endswith('/api/jogos/brasao'):
            calls['brasao'] = [0, 1, 2, 3, 4, 5, 6, 8, 7]; return await j({'id': 'b1', 'pecas': calls['brasao']})
        if '/api/jogos/brasao/b1/mover' in url:
            est = calls['brasao']; v = est.index(8); p = body['posicao']; est[v], est[p] = est[p], est[v]
            done = est == list(range(9)); return await j({'pecas': est, 'movimentos': 1, 'concluido': done, **({'tempo': 3.1} if done else {})})
        return await route.continue_()
    return api


async def ir(page, area):
    await page.evaluate(f"location.hash = '#{area}'")
    await page.wait_for_function(f"document.documentElement.dataset.area === '{area}' || document.body.dataset.area === '{area}' || !!document.querySelector('[data-area=\"{area}\"]:not([hidden])')", timeout=6000)
    await page.wait_for_timeout(250)


async def main():
    os.makedirs(OUT, exist_ok=True)
    calls = {'eventos': [], 'admin': [], 'upload': [], 'claim': [], 'quiz': [], 'brasao': []}
    async with async_playwright() as p:
        kind = getattr(p, BROWSER)
        b = await kind.launch(executable_path=os.getenv('CHROME_PATH') or None) if BROWSER == 'chromium' else await kind.launch()
        ctx = await b.new_context(viewport={'width': 1440, 'height': 1000}); page = await ctx.new_page(); errs = []
        page.on('pageerror', lambda e: errs.append(str(e)))
        await page.route('**/api/**', mocker(calls))
        await page.goto(BASE + '/#configuracoes'); await page.wait_for_selector('#loader', state='detached', timeout=15000)

        # ------------------------------------------------------- Configurações
        await page.wait_for_selector('#cfg-form', state='visible')
        check('Configurações: área abre pelo link e aparece no menu Família', await page.locator('#rw-drop-familia a[href="#configuracoes"]').count() == 1)
        await page.locator('#cfg-form label.toggle:has(input[name="neve"])').click()
        check('Configurações: desligar a neve esconde o canvas', await page.evaluate("document.documentElement.classList.contains('rw-sem-neve') && getComputedStyle(document.getElementById('snow')).display === 'none'"))
        await page.select_option('#cfg-form select[name="qualidade"]', 'cinematografico')
        check('Configurações: qualidade cinematográfica pede 3D em alta', await page.evaluate("RoyalPrefs.qualidade3d()") == 'alta')
        await page.locator('#cfg-form label.toggle:has(input[name="animacoes"])').click()
        check('Configurações: animações desligadas aplicam rw-reduce', await page.evaluate("document.documentElement.classList.contains('rw-reduce')"))
        await page.select_option('#cfg-form select[name="intro"]', 'nunca')
        await page.locator('#cfg-form input[name="volume"]').fill('60')
        check('Configurações: volume espelha no Royal Radio', await page.evaluate("document.getElementById('radio-vol').value") == '60')
        check('Configurações: aviso de salvo', 'salv' in (await page.text_content('#cfg-status') or '').lower(), await page.text_content('#cfg-status'))
        await page.screenshot(path=f'{OUT}/g-configuracoes-{BROWSER}.png', full_page=False)
        await page.reload(); await page.wait_for_selector('#cfg-form', state='visible', timeout=15000)
        estado = await page.evaluate("({ intro: document.documentElement.classList.contains('rw-intro-seen'), neve: document.documentElement.classList.contains('rw-sem-neve'), loader: !!document.querySelector('#loader:not([hidden])') && getComputedStyle(document.querySelector('#loader')).display !== 'none', q: document.querySelector('#cfg-form select[name=qualidade]').value, vol: document.getElementById('radio-vol').value })")
        check('Configurações: preferências persistem após recarregar', estado['neve'] and estado['q'] == 'cinematografico' and estado['vol'] == '60', json.dumps(estado))
        check('Configurações: introdução "nunca" pula o Portal de Inverno', estado['intro'] and not estado['loader'], json.dumps(estado))
        await page.click('#cfg-reset')
        reset = await page.evaluate("({ neve: document.documentElement.classList.contains('rw-sem-neve'), reduce: document.documentElement.classList.contains('rw-reduce'), q: RoyalPrefs.get('qualidade'), vol: document.getElementById('radio-vol').value })")
        check('Configurações: restaurar padrões', not reset['neve'] and not reset['reduce'] and reset['q'] == 'auto' and reset['vol'] == '35', json.dumps(reset))

        # ---------------------------------------------------- eventos editoriais
        await ir(page, 'eventos'); await page.wait_for_selector('#events-list .event:not(.event--empty)')
        primeiro = await page.locator('#events-list .event').first.get_attribute('class')
        check('Eventos: em andamento aparece primeiro com chip ao vivo', 'event--agora' in primeiro and await page.locator('#events-list .chip--live').count() == 1)
        check('Eventos: banner, requisitos e premiação', await page.locator('#events-list .event__banner').count() == 1
              and 'Estar no canal de voz' in await page.text_content('#events-list') and 'Presentes trocados' in await page.text_content('#events-list'))
        check('Eventos: RSVP mantém "Presença confirmada"/"Vou participar"', await page.locator('#events-list [data-rsvp="1"]').inner_text() == 'Presença confirmada'
              and await page.locator('#events-list [data-rsvp="2"]').inner_text() == 'Vou participar')
        check('Eventos: encerrado sem botão de presença', await page.locator('#events-list [data-rsvp="3"]').count() == 0)
        await page.locator('#eventos .wrap').first.screenshot(path=f'{OUT}/g-eventos-lista-{BROWSER}.png')
        await page.click('[data-ev-filtro="encerrados"]')
        txt = await page.text_content('#events-list')
        check('Eventos: filtro Encerrados', 'Noite de filmes' in txt and 'Karaokê' not in txt)
        await page.click('[data-ev-filtro="proximos"]')
        check('Eventos: filtro Próximos', 'Amigo secreto' in await page.text_content('#events-list'))
        await page.click('[data-ev-filtro="todos"]')
        form = page.locator('[data-staff-form="evento"]')
        check('Eventos: formulário da equipe visível para a equipe', await form.is_visible())
        await form.locator('summary').click()
        f = page.locator('#ev-form')
        await f.locator('[name=title]').fill('Concurso de decoração'); await f.locator('[name=description]').fill('Mostre seu quarto.')
        await f.locator('[name=starts_at]').fill('2026-12-20T20:00'); await f.locator('[name=ends_at]').fill('2026-12-20T22:00')
        await f.locator('[name=requisitos]').fill('Ter o Meu quarto aberto.'); await f.locator('[name=premiacao]').fill('Destaque no mural.')
        await f.locator('[name=banner]').set_input_files({'name': 'banner.png', 'mimeType': 'image/png', 'buffer': PNG})
        await f.locator('button[type=submit], button').first.click()
        await page.wait_for_function("document.querySelector('#events-list').textContent.includes('Concurso de decoração')", timeout=6000)
        a = calls['admin'][-1] if calls['admin'] else {}
        check('Eventos: publicar envia banner e horário de Brasília', calls['upload'] == ['image/png'] and a.get('image_id') == 'img9'
              and a.get('starts_at') == '2026-12-20T20:00:00-03:00' and a.get('ends_at') == '2026-12-20T22:00:00-03:00' and a.get('premiacao') == 'Destaque no mural.', json.dumps(a))
        await page.screenshot(path=f'{OUT}/g-eventos-{BROWSER}.png', full_page=False)

        # --------------------------------------------------------- Lucky: sorte
        await ir(page, 'lucky'); await page.wait_for_selector('#lp-list .rw-presente', timeout=6000)
        check('Minha sorte: lista pendentes do servidor', 'LB-0001' in await page.text_content('#lp-list'))
        await page.click('[data-lp-pedir="p1"]')
        await page.wait_for_selector('#lp-list a[href^="https://discord.com/"]', timeout=6000)
        check('Minha sorte: pedir entrega mostra o ticket', calls['claim'] == ['p1'] and 'Pedido enviado' in await page.text_content('#lp-status'))
        await page.click('[data-lp-filtro="entregues"]'); await page.wait_for_function("document.querySelector('#lp-list').textContent.includes('LB-0002')")
        check('Minha sorte: filtro Entregues', 'LB-0001' not in await page.text_content('#lp-list'))
        rotulo = await page.inner_text('#lucky3d-abrir')
        check('Câmara 3D: botão identifica demonstração', 'demonstração' in rotulo.lower(), rotulo)
        gl = await page.evaluate("(() => { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); })()")
        if gl:
            await page.click('#lucky3d-on')
            await page.wait_for_function("window.RoyalLucky3D && window.RoyalLucky3D.info()", timeout=30000)
            info = await page.evaluate("RoyalLucky3D.info()")
            await page.click('#lucky3d-abrir'); await page.wait_for_timeout(600)
            check('Câmara 3D: carrega e roda a demonstração', info and info.get('clipes', 0) > 0 and 'ilustrativa' in (await page.text_content('#lucky3d-status')).lower(), json.dumps(info))
            await page.screenshot(path=f'{OUT}/g-lucky3d-{BROWSER}.png', full_page=False)
            await ir(page, 'jogos')
            check('Câmara 3D: sair da área libera a GPU', await page.evaluate("RoyalLucky3D.info()") is None)
        else:
            check('Câmara 3D: sem WebGL mostra a imagem e avisa', 'imagem' in (await page.text_content('#lucky3d-status')).lower())
            await ir(page, 'jogos')

        # ------------------------------------------------------------ jogos
        abas = await page.locator('[data-jogo]').count()
        check('Jogos: abas de memória, quiz e brasão (a Fase I somou mais três)', abas >= 3 and all([await page.locator(f'[data-jogo="{k}"]').count() == 1 for k in ('memoria', 'quiz', 'brasao')]))
        await page.click('[data-jogo="quiz"]')
        check('Jogos: aba quiz mostra só o painel do quiz', await page.locator('#jogo-quiz').is_visible() and not await page.locator('#jogo-memoria').is_visible())
        await page.click('#quiz-novo'); await page.wait_for_selector('#quiz-ops .rw-quiz__op')
        await page.locator('#quiz-ops [data-op="1"]').click()
        await page.wait_for_function("document.querySelector('#quiz-q').textContent.includes('árvore')", timeout=6000)
        await page.locator('#quiz-ops [data-op="0"]').click()
        await page.wait_for_function("document.querySelector('#quiz-acertos').textContent === '1' && /\\d/.test(document.querySelector('#quiz-status').textContent)", timeout=6000)
        check('Quiz: confere no servidor e soma acertos', calls['quiz'] == [True, False], await page.text_content('#quiz-status'))
        check('Quiz: placar', 'Tatah' in await page.text_content('#quiz-rank'))
        await page.screenshot(path=f'{OUT}/g-quiz-{BROWSER}.png', full_page=False)
        await page.click('[data-jogo="brasao"]'); await page.click('#puzzle-novo')
        await page.wait_for_selector('#puzzle-board .rw-puzzle__p')
        check('Brasão: partida registrada quando logado', 'registrada' in (await page.text_content('#puzzle-mode')).lower())
        await page.click('#puzzle-board [data-pos="8"]')
        await page.wait_for_function("/montado/i.test(document.querySelector('#puzzle-status').textContent)", timeout=6000)
        fim = await page.text_content('#puzzle-status')
        check('Brasão: concluir pelo servidor', '1 jogada' in fim and calls['brasao'] == list(range(9)), fim)
        await page.screenshot(path=f'{OUT}/g-brasao-{BROWSER}.png', full_page=False)

        # ------------------------------------------------- visitante (sem login)
        ctx2 = await b.new_context(viewport={'width': 390, 'height': 844}); pg = await ctx2.new_page()
        pg.on('pageerror', lambda e: errs.append('visitante: ' + str(e)))
        await pg.route('**/api/**', mocker(calls, logged=False))
        await pg.goto(BASE + '/#jogos'); await pg.wait_for_selector('#loader', state='detached', timeout=15000)
        await pg.click('[data-jogo="brasao"]'); await pg.click('#puzzle-novo'); await pg.wait_for_selector('#puzzle-board .rw-puzzle__p')
        check('Brasão: visitante joga em modo treino', 'treino' in (await pg.text_content('#puzzle-mode')).lower())
        await pg.click('[data-jogo="quiz"]'); await pg.click('#quiz-novo')
        check('Quiz: visitante é convidado a entrar', 'entre com o discord' in (await pg.text_content('#quiz-status')).lower())
        await ir(pg, 'lucky')
        check('Minha sorte: visitante vê convite, não a lista', await pg.locator('#lp-guest').is_visible() and not await pg.locator('#lp-app').is_visible())
        check('Eventos: formulário da equipe oculto para visitante', await pg.locator('[data-staff-form="evento"]').is_hidden())
        await ir(pg, 'configuracoes')
        check('Configurações: cabe no celular (sem rolagem lateral)', await pg.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"))
        await pg.screenshot(path=f'{OUT}/g-configuracoes-celular-{BROWSER}.png', full_page=False)

        check('Sem erros de JavaScript', not errs, '; '.join(errs[:3]))
        await b.close()
    ok = sum(r['ok'] for r in results)
    print(f'\n{ok}/{len(results)} verificações passaram ({BROWSER})')
    with open(f'{OUT}/e2e-fase-g-{BROWSER}.json', 'w') as fh:
        json.dump(results, fh, ensure_ascii=False, indent=1)
    sys.exit(0 if ok == len(results) else 1)

asyncio.run(main())
