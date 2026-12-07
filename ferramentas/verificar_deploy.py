"""Verificação pós-deploy do portal (somente leitura: só faz GET, não entra com conta,
não envia nada e não mexe em cargos).

Uso: python ferramentas/verificar_deploy.py https://botadministrativo-discord-production.up.railway.app
Sai com código 1 se algum item obrigatório falhar.
"""
from __future__ import annotations

import gzip
import json
import re
import sys
import urllib.error
import urllib.request

BASE = (sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:8765').rstrip('/')
falhas = 0


def get(path, headers=None):
    req = urllib.request.Request(BASE + path, headers={'User-Agent': 'royal-verificar-deploy', 'Accept-Encoding': 'gzip', **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            body = r.read()
            if r.headers.get('Content-Encoding') == 'gzip':
                body = gzip.decompress(body)
            return r.status, r.headers, body
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read()


def item(nome, ok, detalhe='', obrigatorio=True):
    global falhas
    marca = 'OK ' if ok else ('ERRO' if obrigatorio else 'AVISO')
    if not ok and obrigatorio:
        falhas += 1
    print(f'[{marca}] {nome}' + (f' — {detalhe}' if detalhe else ''))


def main():
    s, h, body = get('/')
    html = body.decode('utf-8', 'replace')
    item('página inicial responde 200', s == 200, str(s))
    item('HTML comprimido (gzip)', h.get('Content-Encoding') == 'gzip', h.get('Content-Encoding') or 'sem compressão')
    item('HTML sem cache (no-store)', 'no-store' in (h.get('Cache-Control') or ''))
    for k in ('X-Content-Type-Options', 'Referrer-Policy', 'X-Frame-Options', 'Permissions-Policy'):
        item(f'cabeçalho {k}', bool(h.get(k)), h.get(k) or 'ausente')
    item('HSTS (só em HTTPS)', bool(h.get('Strict-Transport-Security')) or not BASE.startswith('https'), h.get('Strict-Transport-Security') or '', obrigatorio=False)
    v = re.search(r'\?v=([\d.]+)', html)
    item('versão dos arquivos no HTML', bool(v), v.group(1) if v else 'não encontrada')
    for area in ('quarto', 'arvore', 'jogos', 'colecao', 'notificacoes'):
        item(f'área #{area} presente', f'data-area="{area}"' in html)
    item('sem assistente/calendário/XP público reintroduzidos', not re.search(r'id="(assistente|advento|talentos)"', html))

    if v:
        s, h, _ = get(f'/assets/royal26/royal26.js?v={v.group(1)}')
        item('JS versionado com cache imutável', s == 200 and 'immutable' in (h.get('Cache-Control') or ''), h.get('Cache-Control') or str(s))
        item('JS comprimido', h.get('Content-Encoding') == 'gzip', h.get('Content-Encoding') or 'sem compressão')
    s, h, _ = get('/assets/royal-world/cosmeticos/banners/booster.webm', {'Range': 'bytes=0-1023'})
    item('vídeo do banner aceita Range (206)', s == 206, str(s))
    item('vídeo não é recomprimido', h.get('Content-Encoding') in (None, ''), h.get('Content-Encoding') or '')
    for path in ('/assets/royal-world/quarto/sprites.json', '/assets/royal-world/models/vila_royal_v3.glb', '/assets/royal-world/models/lucky_block.glb', '/assets/royal-world/heroi/vila-noite-1600.webp', '/assets/royal-world/heroi/intro-portal.mp4', '/assets/royal-world/icones3d/inicio.webp', '/assets/royal26/audio/radio/faixas.json', '/assets/royal-world/css/royal-noite.css',
                 '/assets/royal-world/cosmeticos/icones/cgex.webp', '/assets/royal-world/vendor/three/build/three.module.min.js'):
        s, _, _ = get(path)
        item(f'arquivo {path.split("/")[-1]}', s == 200, str(s))

    # rotas: sem login devem negar (401/403), nunca 500
    for path, esperado in (('/api/cosmeticos', (401, 403)), ('/api/quarto', (401, 403)), ('/api/colecao/me', (401, 403)),
                           ('/api/notificacoes', (401, 403)), ('/api/cartinhas/rascunhos', (401, 403)), ('/api/royal/lucky/me', (401, 403))):
        s, _, _ = get(path)
        item(f'{path} sem login nega acesso', s in esperado, str(s))
    for path in ('/api/royal/oauth-status', '/api/quarto/abertos', '/api/arvore', '/api/jogos/memoria/ranking', '/api/jogos/quiz/ranking', '/api/jogos/brasao/ranking', '/api/jogos/enfeites/ranking', '/api/jogos/treno/ranking', '/api/jogos/presentes/ranking', '/api/conteudo?tipo=video'):
        s, _, b = get(path)
        ok = s == 200
        try:
            json.loads(b)
        except Exception:
            ok = False
        item(f'{path} responde JSON', ok, str(s))
    s, _, b = get('/api/quarto/1')
    item('/api/quarto/<id> inexistente → 404', s == 404, str(s))
    print(f'\n{"Tudo certo." if not falhas else f"{falhas} item(ns) obrigatório(s) falharam."}')
    sys.exit(1 if falhas else 0)


if __name__ == '__main__':
    main()
