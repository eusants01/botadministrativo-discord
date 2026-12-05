"""Testes de interface da Fase B (Correio e Notificações) com a API SIMULADA.

As respostas de /api/* são MOCKS do Playwright (page.route): servem para validar
o comportamento da interface. O backend real é coberto por tests/test_fase_b_backend.py.
Uso: python tests/e2e_fase_b.py http://127.0.0.1:8765   (CHROME_PATH opcional)
"""
import asyncio, json, os, sys
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8765'
OUT = os.getenv('SHOTS', 'previews-teste')
results = []

def check(name, ok, detail=''):
    results.append({'teste': name, 'ok': bool(ok), 'detalhe': detail})
    print(('PASS ' if ok else 'FAIL ') + name + (f' — {detail}' if detail else ''))

ME = {'authenticated': True, 'id': '100000000000000011', 'nome': 'Sants', 'usuario': 'sants', 'avatar': '', 'roles': [], 'cargos': [],
      'oficial': True, 'staff': False, 'notifications': [], 'perfil': {'display_name': 'Sants', 'color': 'gold', 'frame': 'gold', 'fx': 'sparks', 'is_public': True, 'socials': {}, 'followers': 0, 'visits': 0, 'reactions': {}}}
CAT = [{'id': k, 'nome': n, 'emoji': e, 'descricao': 'teste', 'ativa': a, 'disponivel': True}
       for k, n, e, a in [('sorteios', 'Sorteios', '🎁', False), ('eventos', 'Eventos', '🎉', True), ('anuncios', 'Anúncio', '📢', False), ('videos', 'Vídeos', '🎬', False), ('parcerias', 'Parcerias', '🤝', False)]]

async def main():
    os.makedirs(OUT, exist_ok=True)
    calls = {'enviar': [], 'notif': [], 'rasc': []}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.getenv('CHROME_PATH') or None)
        ctx = await b.new_context(viewport={'width': 1440, 'height': 1000})
        page = await ctx.new_page(); errs = []
        page.on('pageerror', lambda e: errs.append(str(e)))

        async def api(route):  # MOCK
            req = route.request; url = req.url; body = json.loads(req.post_data) if req.post_data else None
            j = lambda d, s=200: route.fulfill(status=s, content_type='application/json', body=json.dumps(d))
            if url.endswith('/api/kingdom/me'): return await j(ME)
            if '/api/royal/membro/100000000000000012' in url: return await j({'id': '100000000000000012', 'nome': 'Bruna', 'usuario': 'bruna', 'avatar': '', 'perfil': None})
            if '/api/cartinhas/config' in url: return await j({'canal': True, 'canal_nome': 'cartinhas', 'receber_dm': True, 'bloqueado': False, 'restantes_hora': 9, 'banners': [{'id': 'temporada', 'nome': 'Natal 2026 · Família Royal'}], 'limites': {}})
            if '/api/cartinhas/membros' in url: return await j({'membros': [{'id': '100000000000000012', 'nome': 'Bruna', 'usuario': 'bruna', 'avatar': '', 'dm': True}]})
            if '/api/cartinhas/enviar' in url:
                calls['enviar'].append(body)
                if len(calls['enviar']) == 1:
                    return await j({'ok': False, 'chave': body['chave'], 'destinos': {'canal': {'status': 'ok', 'link': 'https://discord.com/channels/1/2/3'}, 'dm': {'status': 'falhou', 'erro': 'A pessoa fechou as mensagens diretas. A cartinha privada não foi publicada no canal.'}}})
                return await j({'ok': True, 'chave': body['chave'], 'destinos': {'canal': {'status': 'ok', 'ja_entregue': True}, 'dm': {'status': 'ok'}}})
            if '/api/cartinhas/rascunhos' in url:
                if req.method == 'POST': calls['rasc'].append(body); return await j({'ok': True, 'id': 7})
                if req.method == 'DELETE': return await j({'ok': True})
                return await j({'rascunhos': [{'id': 7, 'mensagem': 'Rascunho de teste', 'para_nome': 'Bruna', 'para_id': '100000000000000012', 'modelo': 'estrela', 'formato': 'retrato', 'assinatura': 'Sants', 'anonima': False, 'quando': '2026-12-05T05:00:00Z'}]})
            if '/api/cartinhas/recebidas' in url: return await j({'cartinhas': [{'id': 1, 'de': 'Alguém especial', 'anonima': True, 'modo': 'dm', 'link': None, 'quando': '2026-12-05T04:00:00Z'}]})
            if '/api/cartinhas/minhas' in url: return await j({'cartinhas': []})
            if '/api/notificacoes' in url:
                if req.method == 'POST':
                    calls['notif'].append(body)
                    k, v = next(iter(body['desejado'].items()))
                    for c in CAT:
                        if c['id'] == k: c['ativa'] = v
                    return await j({'ok': True, 'confirmado': True, 'ativadas': ['Sorteios'] if v else [], 'desativadas': [] if v else ['Sorteios'], 'falharam': [], 'indisponiveis': [], 'categorias': [{'id': c['id'], 'ativa': c['ativa']} for c in CAT]})
                return await j({'categorias': CAT, 'gerenciavel': True})
            return await route.continue_()
        await page.route('**/api/**', api)

        await page.goto(BASE + '/?para=100000000000000012#cartoes')
        await page.wait_for_selector('#loader', state='detached'); await page.wait_for_timeout(1200)
        check('12 modelos oficiais + clássicos (18 no total)', await page.locator('.thumb').count() == 18)
        names = await page.eval_on_selector_all('.thumb', 'e=>e.slice(0,12).map(x=>x.getAttribute("aria-label").split(":")[0])')
        want = ['Carta da Bruna', 'Vila Nevada', 'Noite Imperial', 'Aurora de Natal', 'Cartinha da Amizade', 'Memórias da Família', 'Correio dos Sonhos', 'Lareira Royal', 'Natal das Borboletas', 'Estrela Dourada', 'Presente Especial', 'Cartão Clássico']
        check('nomes dos 12 modelos pedidos', names == want, str(names))
        check('“Retribuir carinho” (?para=) preenche o destinatário e limpa a URL', await page.input_value('#member-search') == 'Bruna' and 'para=' not in page.url, page.url)
        await page.click('label:has(input[value="retrato"])'); await page.wait_for_timeout(200)
        size = await page.evaluate('[document.getElementById("card-canvas").width, document.getElementById("card-canvas").height]')
        check('formato retrato gera 1080×1350', size == [1080, 1350], str(size))
        await page.click('.thumb[data-k="estrela"]')
        await page.click('label:has(input[value="ambos"])')
        await page.select_option('#card-banner', 'temporada')
        await page.click('#send-card'); await page.wait_for_timeout(300)
        check('revisão aparece antes do envio', await page.is_visible('#card-review') and len(calls['enviar']) == 0)
        rv = await page.inner_text('#rv-list')
        check('revisão mostra modelo, destino e banner', 'Estrela Dourada' in rv and 'Canal de cartinhas e mensagem direta' in rv and 'Natal 2026' in rv, rv.replace('\n', ' | ')[:160])
        await page.screenshot(path=f'{OUT}/correio-revisao.png')
        await page.click('#rv-confirm'); await page.wait_for_timeout(500)
        st = await page.inner_text('#card-status')
        check('falha parcial mostra estado por destino', '✅ Canal' in st and '⚠️ DM' in st and await page.locator('#card-retry').count() == 1, st.replace('\n', ' | '))
        first = calls['enviar'][0]
        check('payload com chave, modelo, banner e modo ambos', len(first['chave']) >= 16 and first['modelo'] == 'estrela' and first['banner'] == 'temporada' and first['modo'] == 'ambos')
        await page.screenshot(path=f'{OUT}/correio-falha-parcial.png')
        await page.click('#card-retry'); await page.wait_for_timeout(500)
        check('“tentar de novo” reenvia com a MESMA chave', calls['enviar'][1]['chave'] == first['chave'])
        check('sucesso informa que o canal já tinha sido entregue', 'já tinha sido entregue' in await page.inner_text('#card-status'))
        await page.fill('#card-message', 'Outra cartinha'); await page.wait_for_timeout(100)
        await page.click('#send-card'); await page.click('#rv-confirm'); await page.wait_for_timeout(400)
        check('conteúdo novo ganha chave nova', calls['enviar'][2]['chave'] != first['chave'])
        await page.click('#card-draft'); await page.wait_for_timeout(300)
        check('rascunho salvo no servidor', calls['rasc'] and calls['rasc'][0]['mensagem'] == 'Outra cartinha')
        await page.click('[data-mailbox="recebidas"]'); await page.wait_for_timeout(150)
        check('caixa postal mostra anônima sem remetente', 'Alguém especial' in await page.inner_text('#my-inbox'))
        await page.click('[data-mailbox="rascunhos"]'); await page.click('[data-draft-open="7"]'); await page.wait_for_timeout(300)
        check('abrir rascunho restaura texto, modelo e formato', await page.input_value('#card-message') == 'Rascunho de teste'
              and await page.get_attribute('.thumb[data-k="estrela"]', 'aria-checked') == 'true'
              and await page.evaluate('document.getElementById("card-canvas").height') == 1350)
        await page.screenshot(path=f'{OUT}/correio-estudio.png', full_page=False)

        # Notificações
        await page.goto(BASE + '/#notificacoes'); await page.wait_for_timeout(900)
        check('central lista 5 categorias', await page.locator('[data-notif]').count() == 5)
        await page.click('[data-notif="sorteios"]'); await page.wait_for_timeout(400)
        check('alternar envia só a chave da categoria', calls['notif'][-1] == {'modo': 'definir', 'desejado': {'sorteios': True}}, str(calls['notif'][-1]))
        check('switch confirma o estado devolvido', await page.get_attribute('[data-notif="sorteios"]', 'aria-checked') == 'true')
        check('mensagem de confirmação', 'Ativadas: Sorteios' in await page.inner_text('#notif-status'))
        await page.screenshot(path=f'{OUT}/notificacoes.png')
        check('sem erros de JavaScript', not errs, json.dumps(errs[:3], ensure_ascii=False))

        # celular
        m = await b.new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True)
        mp = await m.new_page(); await mp.route('**/api/**', api)
        await mp.goto(BASE + '/#cartoes'); await mp.wait_for_selector('#loader', state='detached'); await mp.wait_for_timeout(800)
        sw = await mp.evaluate('document.documentElement.scrollWidth')
        check('Correio no celular sem rolagem horizontal', sw <= 391, str(sw))
        await mp.screenshot(path=f'{OUT}/correio-390.png', full_page=True)
        await b.close()
    json.dump(results, open(f'{OUT}/resultados-fase-b.json', 'w'), ensure_ascii=False, indent=1)
    print(f"\n{sum(r['ok'] for r in results)}/{len(results)} aprovados")

asyncio.run(main())
