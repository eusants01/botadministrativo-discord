"""Testes da Fase D: árvore comunitária, coleção, jogo da memória e conteúdo.
MOCKS identificados: reaproveita FakeBot/FakeGuild/FakeMember de test_fase_b_backend.
Uso: ROYAL_TEST_DATABASE_URL=postgresql://... python -m pytest tests/test_fase_d_backend.py -q
"""
from __future__ import annotations

import hashlib
import os
import secrets
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from test_fase_b_backend import DB, ORIGIN, FakeBot, FakeChannel, FakeGuild, FakeMember, FakeRole  # noqa: E402

pytestmark = pytest.mark.skipif(not DB, reason='defina ROYAL_TEST_DATABASE_URL (banco isolado de teste)')


def sessao(c, member):
    import painel
    raw = secrets.token_urlsafe(16)
    c.portal.call(c.pool.execute, "INSERT INTO royal_site_sessions(user_id,token_hash,expires_at) VALUES($1,$2,NOW()+INTERVAL '1 day')",
                  member.id, hashlib.sha256(raw.encode()).hexdigest())
    c.cookies.set('royal_session', painel.signing().dumps({'id': str(member.id), 'secret': raw}))


@pytest.fixture()
def env():
    import asyncpg
    from fastapi.testclient import TestClient
    import painel
    from cogs import royal_comunidade

    a, b, chefe = FakeMember(10**17 + 21, 'Tatah'), FakeMember(10**17 + 22, 'Kananda'), FakeMember(10**17 + 23, 'Sants')
    for x in (a, b, chefe):
        x.guild_permissions = SimpleNamespace(manage_guild=False)
    chefe.roles = [FakeRole(painel.STAFF[0][1])]
    with TestClient(painel.app) as c:
        pool = c.portal.call(lambda: asyncpg.create_pool(DB, min_size=1, max_size=3))
        for t in ('royal_arvore_enfeites', 'royal_jogo_partidas', 'royal_conteudo', 'royal_site_sessions'):
            c.portal.call(pool.execute, f'DROP TABLE IF EXISTS {t} CASCADE')
        bot = FakeBot(pool, FakeGuild([a, b, chefe], FakeChannel(1), []))
        painel._bot = bot; painel._profile_schema_ready = False
        cog = royal_comunidade.RoyalComunidade(bot); c.portal.call(cog.cog_load)
        c.portal.call(painel.profile_db)
        c.pool, c.a, c.b, c.chefe = pool, a, b, chefe
        yield c
        painel._bot = None
        c.portal.call(pool.close)


def test_arvore_limites_consentimento_e_moderacao(env):
    sessao(env, env.a)
    r = env.post('/api/arvore', json={'slot': 3, 'tipo': 'borboleta', 'mensagem': 'Feliz Natal!', 'mostrar_autor': False}, headers=ORIGIN)
    assert r.status_code == 200, r.text
    arv = env.get('/api/arvore').json()
    e = arv['enfeites'][0]
    assert e['slot'] == 3 and e['autor'] is None and e['meu'] is True       # autor oculto sem consentimento
    assert env.post('/api/arvore', json={'slot': 4, 'tipo': 'sino'}, headers=ORIGIN).status_code == 429   # intervalo
    # galho ocupado por outra pessoa
    sessao(env, env.b)
    assert env.post('/api/arvore', json={'slot': 3, 'tipo': 'sino'}, headers=ORIGIN).status_code == 409
    assert env.post('/api/arvore', json={'slot': 99, 'tipo': 'sino'}, headers=ORIGIN).status_code == 422
    assert env.post('/api/arvore', json={'slot': 5, 'tipo': 'sino', 'mensagem': 'entra https://x.y'}, headers=ORIGIN).status_code == 422
    assert env.post('/api/arvore', json={'slot': 5, 'tipo': 'foguete'}, headers=ORIGIN).status_code == 422
    # outra pessoa não retira o enfeite alheio; a equipe retira
    assert env.delete(f"/api/arvore/{e['id']}", headers=ORIGIN).status_code == 403
    sessao(env, env.chefe)
    assert env.get('/api/arvore').json()['moderador'] is True
    assert env.delete(f"/api/arvore/{e['id']}", headers=ORIGIN).status_code == 200
    assert env.get('/api/arvore').json()['enfeites'] == []


def test_limite_de_tres_enfeites(env):
    sessao(env, env.a)
    env.get('/api/arvore')  # cria o esquema
    for k in range(3):
        env.portal.call(env.pool.execute, "INSERT INTO royal_arvore_enfeites(user_id,slot,tipo,created_at) VALUES($1,$2,'bola',now()-interval '1 hour')", env.a.id, 10 + k)
    assert env.post('/api/arvore', json={'slot': 20, 'tipo': 'bola'}, headers=ORIGIN).status_code == 409


def test_memoria_validada_no_servidor_e_colecao(env):
    sessao(env, env.a)
    pid = env.post('/api/jogos/memoria', json={}, headers=ORIGIN).json()['id']
    deck = env.portal.call(env.pool.fetchval, 'SELECT baralho FROM royal_jogo_partidas WHERE id=$1::uuid', pid)
    import json
    deck = json.loads(deck)
    # o cliente não vê o baralho: só o símbolo da carta virada
    r = env.post(f'/api/jogos/memoria/{pid}/virar', json={'carta': 0}, headers=ORIGIN).json()
    assert r['simbolo'] == deck[0] and 'baralho' not in r
    assert env.post(f'/api/jogos/memoria/{pid}/virar', json={'carta': 0}, headers=ORIGIN).status_code == 422  # mesma carta
    j = deck.index(deck[0], 1)
    assert env.post(f'/api/jogos/memoria/{pid}/virar', json={'carta': j}, headers=ORIGIN).json()['par'] is True
    pares = {}
    for idx, s in enumerate(deck):
        pares.setdefault(s, []).append(idx)
    last = None
    for s, (x, y) in pares.items():
        if 0 in (x, y):
            continue
        env.post(f'/api/jogos/memoria/{pid}/virar', json={'carta': x}, headers=ORIGIN)
        last = env.post(f'/api/jogos/memoria/{pid}/virar', json={'carta': y}, headers=ORIGIN).json()
    assert last['concluido'] and last['movimentos'] == 8
    assert env.post(f'/api/jogos/memoria/{pid}/virar', json={'carta': 1}, headers=ORIGIN).status_code == 409
    rk = env.get('/api/jogos/memoria/ranking').json()['ranking']
    assert rk[0] == {'nome': 'Tatah', 'movimentos': 8, 'segundos': rk[0]['segundos']}
    # outra pessoa não joga a partida alheia
    sessao(env, env.b)
    assert env.post(f'/api/jogos/memoria/{pid}/virar', json={'carta': 1}, headers=ORIGIN).status_code == 404
    sessao(env, env.a)
    col = {x['id']: x['obtida'] for x in env.get('/api/colecao/me').json()['lembrancas']}
    assert col['patinho'] is True and col['coroa'] is False


def test_conteudo_somente_equipe_e_links_permitidos(env):
    sessao(env, env.a)
    body = {'tipo': 'video', 'titulo': 'Recap da ceia', 'categoria': 'Recaps', 'url': 'https://www.youtube.com/watch?v=dQw4w9WgXcQ'}
    assert env.post('/api/conteudo', json=body, headers=ORIGIN).status_code == 403
    sessao(env, env.chefe)
    assert env.post('/api/conteudo', json=body, headers=ORIGIN).status_code == 200
    assert env.post('/api/conteudo', json={**body, 'url': 'https://evil.example/v.mp4'}, headers=ORIGIN).status_code == 422
    assert env.post('/api/conteudo', json={**body, 'url': 'javascript:alert(1)'}, headers=ORIGIN).status_code == 422
    assert env.post('/api/conteudo', json={'tipo': 'arte', 'titulo': 'Banner', 'categoria': 'Banners', 'url': '/assets/../.env'}, headers=ORIGIN).status_code == 422
    assert env.post('/api/conteudo', json={'tipo': 'arte', 'titulo': 'Banner', 'categoria': 'Banners', 'url': 'https://cdn.discordapp.com/attachments/1/2/banner.png'}, headers=ORIGIN).status_code == 200
    itens = env.get('/api/conteudo?tipo=video').json()['itens']
    assert len(itens) == 1 and itens[0]['titulo'] == 'Recap da ceia'
    assert env.delete(f"/api/conteudo/{itens[0]['id']}", headers=ORIGIN).status_code == 200
    assert env.get('/api/conteudo?tipo=video').json()['itens'] == []
