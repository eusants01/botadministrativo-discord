"""Testes da Fase E: cosméticos exclusivos por cargo e Meu quarto Royal.
MOCKS identificados: reaproveita FakeBot/FakeGuild/FakeMember/FakeRole de test_fase_b_backend.
Uso: ROYAL_TEST_DATABASE_URL=postgresql://... python -m pytest tests/test_fase_e_backend.py -q
"""
from __future__ import annotations

import hashlib
import secrets
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from test_fase_b_backend import DB, ORIGIN, FakeBot, FakeChannel, FakeGuild, FakeMember, FakeRole  # noqa: E402

pytestmark = pytest.mark.skipif(not DB, reason='defina ROYAL_TEST_DATABASE_URL (banco isolado de teste)')
CGEX, BOOSTER = 1560374403051684012, 1553852246104477898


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
    from cogs import royal_cosmeticos

    corregedor, comum = FakeMember(10**17 + 31, 'Mateus'), FakeMember(10**17 + 32, 'Hanz')
    for x in (corregedor, comum):
        x.guild_permissions = SimpleNamespace(manage_guild=False)
    corregedor.roles = [FakeRole(CGEX)]
    with TestClient(painel.app) as c:
        pool = c.portal.call(lambda: asyncpg.create_pool(DB, min_size=1, max_size=3))
        for t in ('royal_cosmeticos', 'royal_quartos', 'royal_site_sessions'):
            c.portal.call(pool.execute, f'DROP TABLE IF EXISTS {t} CASCADE')
        bot = FakeBot(pool, FakeGuild([corregedor, comum], FakeChannel(1), []))
        painel._bot = bot; painel._profile_schema_ready = False
        c.portal.call(royal_cosmeticos.RoyalCosmeticos(bot).cog_load)
        from cogs import royal_comunidade, royal_quarto
        for t in ('royal_arvore_enfeites', 'royal_jogo_partidas'):
            c.portal.call(pool.execute, f'DROP TABLE IF EXISTS {t} CASCADE')
        com = royal_comunidade.RoyalComunidade(bot); c.portal.call(com.cog_load); c.portal.call(com.pool)
        c.portal.call(royal_quarto.RoyalQuarto(bot).cog_load)
        c.portal.call(painel.profile_db)
        import royal_features
        royal_features._READY = False  # outros testes recriam royal_site_profiles; refaz a migração
        c.portal.call(royal_features.initialize, pool)
        c.pool, c.corregedor, c.comum = pool, corregedor, comum
        yield c
        painel._bot = None
        c.portal.call(pool.close)


def test_exclusivo_so_com_o_cargo(env):
    sessao(env, env.comum)
    cat = env.get('/api/cosmeticos').json()['catalogo']
    disp = {t['id']: t['disponivel'] for t in cat['titulo']}
    assert disp['cgex'] is False and disp['estrela-inverno'] is True
    assert env.put('/api/cosmeticos', json={'titulo': 'cgex', 'moldura': None, 'banner': None}, headers=ORIGIN).status_code == 403
    assert env.put('/api/cosmeticos', json={'titulo': 'estrela-inverno', 'moldura': None, 'banner': None}, headers=ORIGIN).status_code == 200
    assert env.put('/api/cosmeticos', json={'titulo': 'inventado', 'moldura': None, 'banner': None}, headers=ORIGIN).status_code == 403
    assert env.put('/api/cosmeticos', json={'titulo': None, 'moldura': 'booster', 'banner': None}, headers=ORIGIN).status_code == 403
    assert env.put('/api/cosmeticos', json={'titulo': None}, headers={'Origin': 'https://mal.example'}).status_code == 403


def test_cargo_removido_some_do_perfil_publico(env):
    sessao(env, env.corregedor)
    r = env.put('/api/cosmeticos', json={'titulo': 'cgex', 'moldura': 'cgex', 'banner': 'cgex'}, headers=ORIGIN)
    assert r.status_code == 200
    assert env.get(f'/api/cosmeticos/de/{env.corregedor.id}').json() == {'titulo': 'cgex', 'moldura': 'cgex', 'banner': 'cgex'}
    env.corregedor.roles = []  # perdeu o cargo no Discord
    assert env.get(f'/api/cosmeticos/de/{env.corregedor.id}').json() == {'titulo': None, 'moldura': None, 'banner': None}
    assert env.get('/api/cosmeticos').json()['equipado'] == {'titulo': None, 'moldura': None, 'banner': None}


def test_perfil_privado_nao_mostra_cosmeticos_para_outros(env):
    sessao(env, env.corregedor)
    env.put('/api/cosmeticos', json={'titulo': 'cgex', 'moldura': None, 'banner': None}, headers=ORIGIN)
    env.portal.call(env.pool.execute, "INSERT INTO royal_site_profiles(user_id,display_name,is_public) VALUES($1,'M',FALSE) ON CONFLICT (user_id) DO UPDATE SET is_public=FALSE", env.corregedor.id)
    assert env.get(f'/api/cosmeticos/de/{env.corregedor.id}').json()['titulo'] == 'cgex'  # o próprio dono vê
    sessao(env, env.comum)
    assert env.get(f'/api/cosmeticos/de/{env.corregedor.id}').json()['titulo'] is None


# ------------------------------------------------------------------ Meu quarto Royal
BASE_Q = {'parede': 'vinho', 'piso': 'xadrez', 'luz': 'noite', 'visibilidade': 'membros'}


def test_quarto_valida_grade_sobreposicao_e_limites(env):
    sessao(env, env.comum)
    r = env.get('/api/quarto').json()
    assert r['salvo'] is False and r['quarto']['itens']  # quarto inicial sugerido, ainda não salvo
    ids = {i['id'] for i in r['catalogo']}
    assert 'estandarte-cgex' not in ids  # estandarte de cargo alheio nem aparece
    ok = dict(BASE_Q, itens=[{'id': 'tapete', 'x': 2, 'y': 2}, {'id': 'mesa', 'x': 2, 'y': 2}, {'id': 'cama', 'x': 0, 'y': 5}])
    assert env.put('/api/quarto', json=ok, headers=ORIGIN).status_code == 200  # mesa em cima do tapete pode
    ruins = [
        [{'id': 'cama', 'x': 5, 'y': 0}],                                        # sai da grade (2 de largura)
        [{'id': 'mesa', 'x': 1, 'y': 1}, {'id': 'poltrona', 'x': 1, 'y': 1}],    # sobreposição
        [{'id': 'arvore', 'x': 0, 'y': 0}, {'id': 'arvore', 'x': 3, 'y': 3}],    # limite 1
        [{'id': 'trono', 'x': 0, 'y': 0}],                                       # fora do catálogo
        [{'id': 'mesa', 'x': '1', 'y': 0}],                                      # tipo errado
        [{'id': 'mesa', 'x': 0, 'y': 0, 'z': 9}],                                # campo extra
        [{'id': 'presentes', 'x': i % 6, 'y': i // 6} for i in range(21)],       # mais de 20
    ]
    for itens in ruins:
        assert env.put('/api/quarto', json=dict(BASE_Q, itens=itens), headers=ORIGIN).status_code == 422, itens
    assert env.put('/api/quarto', json=dict(BASE_Q, parede='neon', itens=[]), headers=ORIGIN).status_code == 422
    assert env.put('/api/quarto', json=dict(BASE_Q, itens=[]), headers={'Origin': 'https://mal.example'}).status_code == 403
    q = env.get('/api/quarto').json()
    assert q['salvo'] and q['quarto']['parede'] == 'vinho' and len(q['quarto']['itens']) == 3


def test_quarto_trofeu_exige_lembranca_e_estandarte_exige_cargo(env):
    sessao(env, env.comum)
    trofeu = dict(BASE_Q, itens=[{'id': 'trofeu-memoria', 'x': 0, 'y': 0}])
    assert env.put('/api/quarto', json=trofeu, headers=ORIGIN).status_code == 403
    env.portal.call(env.pool.execute, "INSERT INTO royal_jogo_partidas(id,user_id,jogo,baralho,concluido_em) VALUES(gen_random_uuid(),$1,'memoria','[]'::jsonb,now())", env.comum.id)
    assert env.put('/api/quarto', json=trofeu, headers=ORIGIN).status_code == 200
    assert env.put('/api/quarto', json=dict(BASE_Q, itens=[{'id': 'estandarte-cgex', 'x': 0, 'y': 0}]), headers=ORIGIN).status_code == 403
    sessao(env, env.corregedor)
    assert env.put('/api/quarto', json=dict(BASE_Q, visibilidade='publico', itens=[{'id': 'estandarte-cgex', 'x': 0, 'y': 0}, {'id': 'sofa', 'x': 2, 'y': 5}]), headers=ORIGIN).status_code == 200
    env.corregedor.roles = []  # perdeu o cargo: o estandarte some da visita
    env.cookies.clear()
    v = env.get(f'/api/quarto/{env.corregedor.id}').json()
    assert [i['id'] for i in v['quarto']['itens']] == ['sofa'] and 'visibilidade' not in v['quarto']


def test_quarto_visibilidade(env):
    sessao(env, env.corregedor)
    for vis, anonimo, membro in (('eu', 404, 404), ('membros', 404, 200), ('publico', 200, 200)):
        sessao(env, env.corregedor)
        assert env.put('/api/quarto', json=dict(BASE_Q, visibilidade=vis, itens=[]), headers=ORIGIN).status_code == 200
        assert env.get(f'/api/quarto/{env.corregedor.id}').status_code == 200  # o dono sempre vê
        sessao(env, env.comum)
        assert env.get(f'/api/quarto/{env.corregedor.id}').status_code == membro, vis
        assert (str(env.corregedor.id) in env.get('/api/quarto/abertos').json()['ids']) is (membro == 200)
        env.cookies.clear()
        assert env.get(f'/api/quarto/{env.corregedor.id}').status_code == anonimo, vis
    assert env.get(f'/api/quarto/{env.comum.id}').status_code == 404  # quem nunca salvou não tem visita
