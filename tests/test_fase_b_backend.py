"""Testes da Fase B: Correio (canal/DM/ambos, idempotência, anonimato, V2)
e central de notificações pelo site.

MOCKS identificados: FakeBot, FakeGuild, FakeMember, FakeChannel e FakeRole
substituem o discord.py. Nenhuma mensagem real é enviada e nenhum cargo real muda.
Uso: ROYAL_TEST_DATABASE_URL=postgresql://... python -m pytest tests/test_fase_b_backend.py -q
"""
from __future__ import annotations

import asyncio
import base64
import hashlib
import io
import os
import secrets
import sys
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import discord
import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
DB = os.getenv('ROYAL_TEST_DATABASE_URL')
pytestmark = pytest.mark.skipif(not DB, reason='defina ROYAL_TEST_DATABASE_URL (banco isolado de teste)')
os.environ.setdefault('DISCORD_CLIENT_ID', 'teste')
os.environ.setdefault('DISCORD_CLIENT_SECRET', 'teste')
os.environ['DISCORD_REDIRECT_URI'] = 'https://royal.test/auth/callback'
os.environ['ROYAL_SITE_SECRET'] = 'x' * 40
ORIGIN = {'Origin': 'https://royal.test'}
GUILD_ID = 1553803921514963075


def forbidden():
    return discord.Forbidden(SimpleNamespace(status=403, reason='Forbidden'), 'Cannot send messages to this user')


class Sent:  # MOCK: mensagem enviada
    _n = 9000

    def __init__(self, channel, kwargs):
        Sent._n += 1
        self.id, self.channel, self.kwargs = Sent._n, channel, kwargs
        self.jump_url = f'https://discord.com/channels/{GUILD_ID}/{channel.id}/{self.id}'


class FakeChannel(discord.TextChannel):  # MOCK
    def __init__(self, cid):  # noqa: D401 - não chama o construtor real
        self.id, self.name, self.sent, self.fail = cid, 'cartinhas', [], None

    def permissions_for(self, _):
        return SimpleNamespace(view_channel=True, send_messages=True, attach_files=True, embed_links=True)

    async def send(self, **kw):
        if self.fail:
            raise self.fail
        msg = Sent(self, kw); self.sent.append(msg); return msg


class FakeRole:  # MOCK
    def __init__(self, rid, pos=1):
        self.id, self.position, self.managed = rid, pos, False

    def is_default(self):
        return False

    def __ge__(self, other):
        return self.position >= other.position


class FakeMember:  # MOCK
    def __init__(self, uid, name, guild=None):
        self.id, self.display_name, self.name, self.global_name, self.bot = uid, name, name.lower(), None, False
        self.mention = f'<@{uid}>'
        self.display_avatar = SimpleNamespace(replace=lambda **_: SimpleNamespace(url='https://cdn.example/a.png'))
        self.roles, self.dms, self.dm_fail, self.role_fail = [], [], None, set()
        self.joined_at = datetime(2025, 1, 1, tzinfo=timezone.utc)
        self.dm_channel = SimpleNamespace(id=777)

    async def send(self, **kw):
        if self.dm_fail:
            raise self.dm_fail
        msg = Sent(self.dm_channel, kw); self.dms.append(msg); return msg

    async def add_roles(self, role, **_):
        if role.id in self.role_fail:
            raise forbidden()
        if role not in self.roles:
            self.roles.append(role)

    async def remove_roles(self, role, **_):
        if role.id in self.role_fail:
            raise forbidden()
        self.roles = [r for r in self.roles if r.id != role.id]


class FakeGuild:  # MOCK
    def __init__(self, members, channel, roles):
        self.id, self.name, self.owner_id = GUILD_ID, 'Royal (teste)', 0
        self._m = {m.id: m for m in members}
        self.members = members
        self.channel, self._roles = channel, {r.id: r for r in roles}
        self.text_channels = [channel]
        self.me = SimpleNamespace(guild_permissions=SimpleNamespace(manage_roles=True), top_role=FakeRole(1, pos=99))

    def get_member(self, uid):
        return self._m.get(uid)

    async def fetch_member(self, uid):
        if uid in self._m:
            return self._m[uid]
        raise discord.NotFound(SimpleNamespace(status=404, reason='nf'), 'Unknown Member')

    def get_channel(self, cid):
        return self.channel if cid == self.channel.id else None

    def get_role(self, rid):
        return self._roles.get(rid)


class FakeBot:  # MOCK
    def __init__(self, pool, guild):
        self.pool, self._g = pool, guild

    def is_ready(self):
        return True

    def get_guild(self, gid):
        return self._g if gid == GUILD_ID else None

    def add_view(self, *_):
        pass


def carta_png(size=(1200, 675), cor=(131, 31, 53)):
    buf = io.BytesIO(); Image.new('RGB', size, cor).save(buf, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode()


@pytest.fixture()
def env():
    import asyncpg
    from fastapi.testclient import TestClient
    import painel
    from cogs import cartinhas, pings

    sender, dest, outro = FakeMember(10**17 + 11, 'Sants'), FakeMember(10**17 + 12, 'Bruna'), FakeMember(10**17 + 13, 'Kananda')
    canal = FakeChannel(cartinhas.DEFAULT_CHANNEL_ID)
    roles = [FakeRole(i['id']) for i in pings.NOTIFICACOES.values()]
    with TestClient(painel.app) as c:
        pool = c.portal.call(lambda: asyncpg.create_pool(DB, min_size=1, max_size=3))
        for t in ('royal_cartinhas', 'royal_cartinhas_rascunhos', 'royal_site_sessions', 'royal_cartinhas_prefs', 'royal_cartinhas_block', 'royal_cartinhas_cfg'):
            c.portal.call(pool.execute, f'DROP TABLE IF EXISTS {t} CASCADE')
        bot = FakeBot(pool, FakeGuild([sender, dest, outro], canal, roles))
        painel._bot = bot; painel._profile_schema_ready = False
        cog = cartinhas.Cartinhas(bot); c.portal.call(cog.cog_load)
        pc = pings.NotificacoesRoyal(bot); c.portal.call(pc.cog_load)
        c.portal.call(painel.profile_db)
        raw = secrets.token_urlsafe(16)
        c.portal.call(pool.execute, "INSERT INTO royal_site_sessions(user_id,token_hash,expires_at) VALUES($1,$2,NOW()+INTERVAL '1 day')",
                      sender.id, hashlib.sha256(raw.encode()).hexdigest())
        c.cookies.set('royal_session', painel.signing().dumps({'id': str(sender.id), 'secret': raw}))
        c.pool, c.sender, c.dest, c.outro, c.canal, c.pc = pool, sender, dest, outro, canal, pc
        yield c
        painel._bot = None
        c.portal.call(pool.close)


def enviar(c, **kw):
    body = {'modo': 'canal', 'mensagem': 'Feliz Natal, Família!', 'imagem': carta_png(), 'chave': 'k' * 24, 'modelo': 'bruna'}
    body.update(kw)
    return c.post('/api/cartinhas/enviar', json=body, headers=ORIGIN)


def textos(view):
    out = []
    def walk(item):
        if isinstance(item, discord.ui.TextDisplay):
            out.append(item.content)
        for ch in getattr(item, 'children', []) or []:
            walk(ch)
    for it in view.children:
        walk(it)
    return '\n'.join(out)


def test_canal_v2_sem_content_e_mencao_controlada(env):
    r = enviar(env, para=str(env.dest.id))
    assert r.status_code == 200 and r.json()['ok'], r.text
    kw = env.canal.sent[0].kwargs
    assert isinstance(kw['view'], discord.ui.LayoutView) and 'content' not in kw and 'embed' not in kw
    t = textos(kw['view'])
    assert '💌・CORREIO NATALINO ROYAL' in t and f'<@{env.sender.id}>' in t and f'<@{env.dest.id}>' in t
    assert 'Canal de cartinhas' in t and 'Honra, União e Lealdade' in t
    am = kw['allowed_mentions']
    assert am.everyone is False and am.roles is False and [u.id for u in am.users] == [env.dest.id]


def test_ambos_dm_fechada_nao_vaza_e_retentativa_nao_repete_canal(env):
    env.dest.dm_fail = forbidden()
    r = enviar(env, modo='ambos', para=str(env.dest.id)).json()
    assert r['destinos']['canal']['status'] == 'ok' and r['destinos']['dm']['status'] == 'falhou'
    assert len(env.canal.sent) == 1 and not r['ok']
    # a pessoa abre a DM; o mesmo envio (mesma chave) só tenta o que falhou
    env.dest.dm_fail = None
    r2 = enviar(env, modo='ambos', para=str(env.dest.id)).json()
    assert r2['ok'] and r2['destinos']['canal'].get('ja_entregue') and r2['destinos']['dm']['status'] == 'ok'
    assert len(env.canal.sent) == 1 and len(env.dest.dms) == 1


def test_dm_fechada_nunca_publica_no_canal(env):
    env.dest.dm_fail = forbidden()
    r = enviar(env, modo='dm', para=str(env.dest.id)).json()
    assert r['destinos']['dm']['status'] == 'falhou' and env.canal.sent == []


def test_anonima_esconde_remetente_na_mensagem_api_e_botao(env):
    r = enviar(env, modo='dm', para=str(env.dest.id), anonima=True)
    assert r.status_code == 200
    view = env.dest.dms[0].kwargs['view']
    t = textos(view)
    assert 'Alguém especial' in t and str(env.sender.id) not in t
    urls = [ch.url for row in view.walk_children() if isinstance(row, discord.ui.Button) for ch in [row]]
    assert urls and all('para=' not in u for u in urls)
    # caixa postal do destinatário: sem remetente
    import painel
    raw = secrets.token_urlsafe(16)
    env.portal.call(env.pool.execute, "INSERT INTO royal_site_sessions(user_id,token_hash,expires_at) VALUES($1,$2,NOW()+INTERVAL '1 day')",
                    env.dest.id, hashlib.sha256(raw.encode()).hexdigest())
    env.cookies.set('royal_session', painel.signing().dumps({'id': str(env.dest.id), 'secret': raw}))
    caixa = env.get('/api/cartinhas/recebidas').json()['cartinhas']
    assert caixa[0]['de'] == 'Alguém especial' and 'sender' not in str(caixa) and str(env.sender.id) not in str(caixa)


def test_validacoes(env):
    assert enviar(env, imagem=carta_png((800, 800))).status_code == 422          # dimensão fora do editor
    assert enviar(env, assinatura='Bruna').status_code == 422                   # se passar por outro integrante
    assert enviar(env, banner='../../.env').status_code == 422                  # banner fora da lista
    assert enviar(env, chave='curta').status_code == 422
    assert env.post('/api/cartinhas/enviar', json={'modo': 'canal'}, headers={'Origin': 'https://mal.example'}).status_code == 403
    assert enviar(env).status_code == 200
    assert enviar(env, imagem=carta_png(cor=(10, 20, 30))).status_code == 409   # chave reaproveitada em outra carta


def test_envios_concorrentes_mesma_chave_entregam_uma_vez(env):
    async def duas():
        import httpx
        import painel
        transport = httpx.ASGITransport(app=painel.app)
        async with httpx.AsyncClient(transport=transport, base_url='https://royal.test', cookies=dict(env.cookies)) as ac:
            body = {'modo': 'canal', 'mensagem': 'Oi', 'imagem': carta_png(), 'chave': 'c' * 24}
            return await asyncio.gather(*[ac.post('/api/cartinhas/enviar', json=body, headers=ORIGIN) for _ in range(2)])
    rs = env.portal.call(duas)
    assert all(r.status_code == 200 for r in rs) and len(env.canal.sent) == 1


def test_rascunhos_limite_e_isolamento(env):
    ids = [env.post('/api/cartinhas/rascunhos', json={'mensagem': f'rascunho {i}'}, headers=ORIGIN).json()['id'] for i in range(5)]
    assert env.post('/api/cartinhas/rascunhos', json={'mensagem': 'sexto'}, headers=ORIGIN).status_code == 409
    assert len(env.get('/api/cartinhas/rascunhos').json()['rascunhos']) == 5
    # outro usuário não apaga rascunho alheio
    import painel
    raw = secrets.token_urlsafe(16)
    env.portal.call(env.pool.execute, "INSERT INTO royal_site_sessions(user_id,token_hash,expires_at) VALUES($1,$2,NOW()+INTERVAL '1 day')",
                    env.outro.id, hashlib.sha256(raw.encode()).hexdigest())
    env.cookies.set('royal_session', painel.signing().dumps({'id': str(env.outro.id), 'secret': raw}))
    assert env.delete(f'/api/cartinhas/rascunhos/{ids[0]}', headers=ORIGIN).status_code == 404


def test_notificacoes_somente_cinco_cargos_e_falha_parcial(env):
    from cogs import pings
    resp = env.get('/api/notificacoes'); d = resp.json()
    assert resp.status_code == 200, resp.text
    assert [c['id'] for c in d['categorias']] == list(pings.NOTIFICACOES)
    assert env.post('/api/notificacoes', json={'modo': 'definir', 'desejado': {'1555798698410377246': True}}, headers=ORIGIN).status_code == 422
    assert env.post('/api/notificacoes', json={'modo': 'definir', 'desejado': {'avisos': True}}, headers=ORIGIN).status_code == 422
    r = env.post('/api/notificacoes', json={'modo': 'definir', 'desejado': {'sorteios': True}}, headers=ORIGIN).json()
    assert r['ok'] and r['ativadas'] == ['Sorteios']
    outro_cargo = FakeRole(42); env.sender.roles.append(outro_cargo)
    env.pc.last_used.clear()
    env.sender.role_fail = {pings.NOTIFICACOES['eventos']['id']}
    r = env.post('/api/notificacoes', json={'modo': 'todas'}, headers=ORIGIN).json()
    assert not r['ok'] and r['falharam'] == ['Eventos'] and set(r['ativadas']) == {'Anúncio', 'Vídeos', 'Parcerias'}
    assert outro_cargo in env.sender.roles  # cargos não relacionados preservados
    # clique repetido logo em seguida é recusado (cooldown compartilhado com o Discord)
    assert env.post('/api/notificacoes', json={'modo': 'nenhuma'}, headers=ORIGIN).status_code == 429
