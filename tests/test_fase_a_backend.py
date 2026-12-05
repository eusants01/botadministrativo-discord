"""Testes da Fase A no backend (PostgreSQL isolado + Discord simulado).

Mocks claramente identificados: FakeBot/FakeGuild/FakeMember substituem o
discord.py; nenhuma mensagem ou cargo real é tocado.
Uso:  ROYAL_TEST_DATABASE_URL=postgresql://... python -m pytest tests/test_fase_a_backend.py -q
"""
from __future__ import annotations

import asyncio
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
DB = os.getenv('ROYAL_TEST_DATABASE_URL')
pytestmark = pytest.mark.skipif(not DB, reason='defina ROYAL_TEST_DATABASE_URL (banco isolado de teste)')

GUILD_ID = 1553803921514963075


class FakeAvatar:  # MOCK
    def replace(self, **_):
        return SimpleNamespace(url='https://cdn.example/avatar.png')


class FakeMember:  # MOCK
    def __init__(self, uid, name):
        self.id, self.display_name, self.name, self.bot = uid, name, name.lower(), False
        self.display_avatar = FakeAvatar(); self.roles = []
        self.joined_at = datetime(2025, 1, 1, tzinfo=timezone.utc)


class FakeGuild:  # MOCK
    def __init__(self, members):
        self.id, self.name, self.owner_id = GUILD_ID, 'Royal (teste)', 0
        self._m = {m.id: m for m in members}

    def get_member(self, uid):
        return self._m.get(uid)

    async def fetch_member(self, uid):
        import discord
        if uid in self._m:
            return self._m[uid]
        raise discord.NotFound(SimpleNamespace(status=404, reason='nf'), 'Unknown Member')

    def get_role(self, _):
        return None


class FakeBot:  # MOCK
    def __init__(self, pool, guild):
        self.pool, self._g = pool, guild

    def is_ready(self):
        return True

    def get_guild(self, gid):
        return self._g if gid == GUILD_ID else None


@pytest.fixture()
def client():
    import asyncpg
    from fastapi.testclient import TestClient
    import painel

    pub, priv = FakeMember(10**17 + 1, 'Publico'), FakeMember(10**17 + 2, 'Privado')
    with TestClient(painel.app) as c:
        # O pool nasce no mesmo loop que atende as requisições do TestClient.
        pool = c.portal.call(lambda: asyncpg.create_pool(DB, min_size=1, max_size=2))
        c.portal.call(pool.execute, 'DROP TABLE IF EXISTS royal_site_profiles CASCADE')
        painel._bot = FakeBot(pool, FakeGuild([pub, priv]))
        painel._profile_schema_ready = False
        c.pool, c.ids = pool, (pub.id, priv.id)
        yield c
        painel._bot = None
        c.portal.call(pool.close)


def test_cgex_removido(client):
    assert client.get('/cgex').status_code == 404
    assert client.post('/api/cgex/chat', json={}).status_code in (404, 405)


def test_perfil_privado_nao_vaza_pela_rota_antiga(client):
    pub, priv = client.ids
    # cria o esquema completo pelas rotas e depois grava perfis diretamente
    assert client.get(f'/api/royal/membro/{pub}').status_code == 200
    client.portal.call(client.pool.execute, "INSERT INTO royal_site_profiles(user_id,display_name,bio,is_public) VALUES($1,'Pub','bio publica',TRUE),($2,'Priv','segredo',FALSE)", pub, priv)
    r_pub = client.get(f'/api/royal/membro/{pub}').json()
    r_priv = client.get(f'/api/royal/membro/{priv}').json()
    assert r_pub['perfil']['bio'] == 'bio publica'
    assert r_priv['perfil'] is None, 'perfil privado não pode expor bio/título'
    assert 'segredo' not in str(r_priv)


def test_rotas_publicas_preservadas(client):
    for path in ('/', '/api/royal', '/api/royal/oauth-status', '/assets/royal-world/js/royal-world.js', '/assets/royal-world/css/royal-world.css'):
        assert client.get(path).status_code == 200, path
    # redirecionamentos legados continuam
    r = client.get('/membros', follow_redirects=False)
    assert r.status_code == 302 and r.headers['location'] == '/#membros'


def test_home_sem_contagem_e_com_areas(client):
    html = client.get('/').text
    assert 'id="countdown"' not in html and 'Contagem regressiva' not in html
    assert 'Uma família.' in html and 'data-area="mundo"' in html
    for area in ('inicio', 'membros', 'lucky', 'cartoes', 'eventos', 'royal-tv', 'galeria', 'equipe', 'meu-perfil'):
        assert f'data-area="{area}"' in html
    # IDs usados pelo JS existente continuam presentes
    for el in ('card-canvas', 'card-form', 'members-grid', 'lucky-feed', 'events-list', 'me-form', 'profile-modal', 'bgm', 'radio-vol', 'mobile-menu', 'nav-burger'):
        assert f'id="{el}"' in html, el
