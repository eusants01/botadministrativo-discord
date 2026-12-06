"""Família Royal · Fase D do portal: árvore comunitária, coleção de lembranças,
Royal Games (jogo da memória validado no servidor) e conteúdo da Royal TV/Museu.

Todas as rotas usam a sessão OAuth do portal, CSRF por Origin nas escritas,
consultas parametrizadas e limites no servidor. Nada aqui mexe em sorteios,
Lucky Blocks, cargos ou mensagens do Discord: as recompensas são só cosméticas.
"""
from __future__ import annotations

import asyncio
import json
import logging
import re
import secrets
import time
import uuid
from urllib.parse import urlsplit

import discord
from discord.ext import commands
from fastapi import HTTPException, Request

LOG = logging.getLogger('royal.comunidade')

SCHEMA = '''
CREATE TABLE IF NOT EXISTS royal_arvore_enfeites (
 id BIGSERIAL PRIMARY KEY, user_id BIGINT NOT NULL, slot SMALLINT NOT NULL CHECK (slot BETWEEN 0 AND 47),
 tipo VARCHAR(16) NOT NULL, mensagem VARCHAR(140) NOT NULL DEFAULT '', mostrar_autor BOOLEAN NOT NULL DEFAULT TRUE,
 status VARCHAR(10) NOT NULL DEFAULT 'ok', removido_por BIGINT, created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE UNIQUE INDEX IF NOT EXISTS royal_arvore_slot_uq ON royal_arvore_enfeites(slot) WHERE status = 'ok';
CREATE INDEX IF NOT EXISTS royal_arvore_user_idx ON royal_arvore_enfeites(user_id, created_at DESC);
CREATE TABLE IF NOT EXISTS royal_jogo_partidas (
 id UUID PRIMARY KEY, user_id BIGINT NOT NULL, jogo VARCHAR(16) NOT NULL, baralho JSONB NOT NULL,
 achados JSONB NOT NULL DEFAULT '[]'::jsonb, aberta SMALLINT, movimentos INT NOT NULL DEFAULT 0,
 iniciado_em TIMESTAMPTZ NOT NULL DEFAULT now(), concluido_em TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS royal_jogo_user_idx ON royal_jogo_partidas(user_id, iniciado_em DESC);
CREATE INDEX IF NOT EXISTS royal_jogo_rank_idx ON royal_jogo_partidas(jogo, movimentos) WHERE concluido_em IS NOT NULL;
CREATE TABLE IF NOT EXISTS royal_conteudo (
 id BIGSERIAL PRIMARY KEY, tipo VARCHAR(8) NOT NULL, titulo VARCHAR(90) NOT NULL, descricao VARCHAR(280) NOT NULL DEFAULT '',
 categoria VARCHAR(32) NOT NULL DEFAULT '', url VARCHAR(400) NOT NULL, criado_por BIGINT NOT NULL,
 ativo BOOLEAN NOT NULL DEFAULT TRUE, created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS royal_conteudo_tipo_idx ON royal_conteudo(tipo, created_at DESC) WHERE ativo;
'''

# --------------------------------------------------------------- árvore
SLOTS = 48
TIPOS_ENFEITE = {'bola': 'Bola', 'laco': 'Laço', 'sino': 'Sino', 'estrela': 'Estrela', 'borboleta': 'Borboleta',
                 'presente': 'Presente', 'coroa': 'Coroa Royal'}
MAX_ENFEITES_POR_PESSOA = 3
INTERVALO_ENFEITE = 20  # s entre enfeites da mesma pessoa

# --------------------------------------------------------------- jogo da memória
SIMBOLOS = ['estrela', 'sino', 'presente', 'arvore', 'coroa', 'coracao', 'floco', 'enfeite']
MAX_PARTIDAS_HORA = 20
PARTIDA_EXPIRA = 3600  # s

# --------------------------------------------------------------- conteúdo
CATEGORIAS = {'video': ['Recaps', 'Bastidores', 'Eventos', 'Clipes'],
              'arte': ['Banners', 'Ilustrações', 'Eventos', 'Identidade']}
HOSTS_VIDEO = {'youtube.com', 'youtu.be', 'twitch.tv'}
HOSTS_ARTE = {'cdn.discordapp.com', 'media.discordapp.net'}

# --------------------------------------------------------------- coleção (cosmética)
LEMBRANCAS = [
    ('coroa', 'Coroa de Inverno', 'Pendure seu primeiro enfeite na árvore comunitária.'),
    ('borboleta', 'Borboleta da Tatah', 'Pendure um enfeite de borboleta na árvore.'),
    ('melodia', 'Melodia da Kananda', 'Confirme presença em um evento da Família.'),
    ('bruna', 'Lembrança da Bruna', 'Envie uma cartinha com o modelo Carta da Bruna.'),
    ('patinho', 'Patinho Natalino', 'Conclua o jogo da memória natalina.'),
    ('golgos', 'Memórias do Golgos', 'Envie três cartinhas pelo Correio Natalino.'),
]


def limpar(texto, limite: int) -> str:
    if not isinstance(texto, str):
        return ''
    t = ''.join(c for c in texto if c.isprintable())
    t = re.sub(r'[​-‏‪-‮⁦-⁩﻿]', '', t)
    return re.sub(r'\s+', ' ', t).strip()[:limite]


def url_video_ok(url: str) -> bool:
    try:
        u = urlsplit(url)
    except ValueError:
        return False
    host = (u.hostname or '').removeprefix('www.').removeprefix('m.')
    if u.scheme != 'https' or host not in HOSTS_VIDEO or u.username or u.password:
        return False
    if host == 'youtu.be':
        return bool(re.fullmatch(r'/[\w-]{6,20}', u.path))
    if host == 'youtube.com':
        return bool(re.search(r'(^|&)v=[\w-]{6,20}', u.query or '') or re.fullmatch(r'/(shorts|embed|live)/[\w-]{6,20}', u.path))
    return bool(re.fullmatch(r'/(videos/\d+|[\w]{3,25})', u.path))


def url_arte_ok(url: str) -> bool:
    if re.fullmatch(r'/assets/[\w./-]+\.(webp|png|jpe?g)', url or '') and '..' not in url:
        return True
    try:
        u = urlsplit(url)
    except ValueError:
        return False
    return u.scheme == 'https' and (u.hostname or '') in HOSTS_ARTE and not u.username and bool(re.search(r'\.(webp|png|jpe?g)$', u.path, re.I))


class RoyalComunidade(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self._ready = False
        self._ready_lock = asyncio.Lock()
        self._locks: dict[int, asyncio.Lock] = {}

    async def pool(self):
        pool = getattr(self.bot, 'pool', None)
        if pool is None:
            raise HTTPException(503, 'Banco de dados indisponível.')
        if not self._ready:
            async with self._ready_lock:
                if not self._ready:
                    await pool.execute(SCHEMA)
                    self._ready = True
        return pool

    def lock(self, uid):
        return self._locks.setdefault(uid, asyncio.Lock())

    async def cog_load(self):
        import painel
        first = getattr(painel.app.state, 'comunidade_cog', None) is None
        painel.app.state.comunidade_cog = self
        if first:
            registrar(painel)


async def _existe(p, tabela: str) -> bool:
    return bool(await p.fetchval('SELECT to_regclass($1) IS NOT NULL', tabela))


async def conquistas(p, uid: int) -> dict:
    """Lembranças conquistadas (só leitura). Usado pela Coleção e pelo Meu quarto Royal."""
    ok = {}
    if await _existe(p, 'royal_arvore_enfeites'):
        ok['coroa'] = await p.fetchval('SELECT EXISTS(SELECT 1 FROM royal_arvore_enfeites WHERE user_id=$1)', uid)
        ok['borboleta'] = await p.fetchval("SELECT EXISTS(SELECT 1 FROM royal_arvore_enfeites WHERE user_id=$1 AND tipo='borboleta')", uid)
    if await _existe(p, 'royal_jogo_partidas'):
        ok['patinho'] = await p.fetchval("SELECT EXISTS(SELECT 1 FROM royal_jogo_partidas WHERE user_id=$1 AND jogo='memoria' AND concluido_em IS NOT NULL)", uid)
    ok['melodia'] = await p.fetchval('SELECT EXISTS(SELECT 1 FROM royal_rsvps WHERE user_id=$1)', uid) if await _existe(p, 'royal_rsvps') else False
    if await _existe(p, 'royal_cartinhas'):
        cols = {r['column_name'] for r in await p.fetch("SELECT column_name FROM information_schema.columns WHERE table_name='royal_cartinhas'")}
        ok['bruna'] = 'template' in cols and await p.fetchval("SELECT EXISTS(SELECT 1 FROM royal_cartinhas WHERE sender_id=$1 AND status='ok' AND template='bruna')", uid)
        ok['golgos'] = (await p.fetchval("SELECT COUNT(DISTINCT COALESCE(request_key, id::text)) FROM royal_cartinhas WHERE sender_id=$1 AND status='ok'" if 'request_key' in cols
                                         else "SELECT COUNT(*) FROM royal_cartinhas WHERE sender_id=$1 AND status='ok'", uid)) >= 3
    return ok


def registrar(painel):
    app = painel.app
    get = lambda: app.state.comunidade_cog
    staff_ids = {r[1] for r in painel.STAFF}

    async def membro(req: Request, required=True):
        uid = await painel.authenticated(req, require=required)
        if not uid:
            return None
        g = painel.guild()
        if not g:
            raise HTTPException(503, 'Discord indisponível agora.')
        m = g.get_member(uid)
        if not m:
            try:
                m = await g.fetch_member(uid)
            except discord.HTTPException:
                raise HTTPException(403, 'É necessário estar no servidor da Família Royal.')
        return m

    def is_staff(m) -> bool:
        g = painel.guild()
        return bool(m and ((g and g.owner_id == m.id) or any(r.id in staff_ids for r in m.roles)
                           or m.guild_permissions.manage_guild))

    async def corpo(req: Request) -> dict:
        origin = req.headers.get('origin', '').rstrip('/')
        red = urlsplit(painel.oauth_status()['redirect_uri'])
        if red.scheme != 'https' or origin != f'{red.scheme}://{red.netloc}':
            raise HTTPException(403, 'Origem não autorizada.')
        try:
            data = await req.json()
        except Exception:
            raise HTTPException(400, 'JSON inválido.')
        if not isinstance(data, dict):
            raise HTTPException(400, 'Formato inválido.')
        return data

    def nome(uid):
        g = painel.guild(); m = g.get_member(uid) if g else None
        return m.display_name if m else None

    # =============================================================== árvore
    @app.get('/api/arvore')
    async def arvore(req: Request):
        p = await get().pool()
        viewer = await membro(req, required=False)
        rows = await p.fetch("SELECT id,user_id,slot,tipo,mensagem,mostrar_autor,created_at FROM royal_arvore_enfeites WHERE status='ok' ORDER BY slot")
        discord_total = 0
        if await _existe(p, 'lucky_natal_enfeites'):
            try:
                from sistemas.lucky_block.config import NATAL_ID
                discord_total = await p.fetchval('SELECT COUNT(*) FROM lucky_natal_enfeites WHERE guild_id=$1 AND temporada=$2 AND colocado', painel.GUILD_ID, NATAL_ID)
            except Exception:
                LOG.warning('Contagem da árvore do Discord indisponível', exc_info=True)
        meus = sum(1 for r in rows if viewer and r['user_id'] == viewer.id)
        return {'slots': SLOTS, 'tipos': TIPOS_ENFEITE, 'limite': MAX_ENFEITES_POR_PESSOA, 'meus': meus,
                'moderador': is_staff(viewer), 'arvore_discord': int(discord_total or 0),
                'enfeites': [{'id': r['id'], 'slot': r['slot'], 'tipo': r['tipo'], 'mensagem': r['mensagem'],
                              # o autor só aparece com consentimento
                              'autor': nome(r['user_id']) if r['mostrar_autor'] else None,
                              'meu': bool(viewer and r['user_id'] == viewer.id),
                              'quando': r['created_at'].isoformat()} for r in rows]}

    @app.post('/api/arvore')
    async def pendurar(req: Request):
        m = await membro(req)
        d = await corpo(req)
        slot, tipo = d.get('slot'), d.get('tipo')
        if not isinstance(slot, int) or not 0 <= slot < SLOTS:
            raise HTTPException(422, 'Escolha um galho válido.')
        if tipo not in TIPOS_ENFEITE:
            raise HTTPException(422, 'Enfeite inválido.')
        msg = limpar(d.get('mensagem', ''), 120)
        if re.search(r'https?://|discord\.gg|<@|@everyone|@here', msg, re.I):
            raise HTTPException(422, 'A mensagem do enfeite não pode ter links nem menções.')
        mostrar = d.get('mostrar_autor', True) is True
        p = await get().pool()
        async with get().lock(m.id):
            row = await p.fetchrow("SELECT COUNT(*) FILTER (WHERE status='ok') ativos, MAX(created_at) ultimo FROM royal_arvore_enfeites WHERE user_id=$1", m.id)
            if row['ativos'] >= MAX_ENFEITES_POR_PESSOA:
                raise HTTPException(409, f'Você já tem {MAX_ENFEITES_POR_PESSOA} enfeites na árvore. Retire um para pendurar outro.')
            if row['ultimo'] and (time.time() - row['ultimo'].timestamp()) < INTERVALO_ENFEITE:
                raise HTTPException(429, 'Aguarde alguns segundos antes de pendurar outro enfeite.')
            try:
                eid = await p.fetchval('''INSERT INTO royal_arvore_enfeites(user_id,slot,tipo,mensagem,mostrar_autor)
                                          VALUES($1,$2,$3,$4,$5) RETURNING id''', m.id, slot, tipo, msg, mostrar)
            except Exception as e:  # índice único do galho: alguém chegou primeiro
                if 'royal_arvore_slot_uq' in str(e):
                    raise HTTPException(409, 'Esse galho acabou de ser enfeitado por outra pessoa. Escolha outro.')
                raise
        return {'ok': True, 'id': eid}

    @app.delete('/api/arvore/{eid}')
    async def retirar(eid: int, req: Request):
        m = await membro(req)
        await corpo_delete(req)
        p = await get().pool()
        row = await p.fetchrow("SELECT user_id FROM royal_arvore_enfeites WHERE id=$1 AND status='ok'", eid)
        if not row:
            raise HTTPException(404, 'Enfeite não encontrado.')
        if row['user_id'] != m.id and not is_staff(m):
            raise HTTPException(403, 'Só quem pendurou ou a equipe pode retirar este enfeite.')
        await p.execute("UPDATE royal_arvore_enfeites SET status='removido', removido_por=$2 WHERE id=$1 AND status='ok'", eid, m.id)
        return {'ok': True}

    async def corpo_delete(req: Request):
        origin = req.headers.get('origin', '').rstrip('/')
        red = urlsplit(painel.oauth_status()['redirect_uri'])
        if red.scheme != 'https' or origin != f'{red.scheme}://{red.netloc}':
            raise HTTPException(403, 'Origem não autorizada.')

    # =============================================================== coleção
    @app.get('/api/colecao/me')
    async def colecao(req: Request):
        m = await membro(req)
        p = await get().pool()
        ok = await conquistas(p, m.id)
        # lembranças já existentes no Discord (Lucky Blocks · Coleção natalina), só leitura
        discord_itens = []
        if await _existe(p, 'lucky_natal_enfeites'):
            try:
                from sistemas.lucky_block.config import ENFEITES, NATAL_ID
                rows = await p.fetch('SELECT codigo,colocado FROM lucky_natal_enfeites WHERE guild_id=$1 AND user_id=$2 AND temporada=$3', painel.GUILD_ID, m.id, NATAL_ID)
                tem = {r['codigo']: r['colocado'] for r in rows}
                discord_itens = [{'id': k, 'nome': v[0], 'raridade': v[1], 'obtida': k in tem, 'na_arvore': bool(tem.get(k))} for k, v in ENFEITES.items()]
            except Exception:
                LOG.warning('Coleção natalina do Discord indisponível', exc_info=True)
        return {'lembrancas': [{'id': k, 'nome': n, 'como': c, 'obtida': bool(ok.get(k))} for k, n, c in LEMBRANCAS],
                'discord': discord_itens}

    # =============================================================== jogo da memória
    @app.post('/api/jogos/memoria')
    async def nova_partida(req: Request):
        m = await membro(req)
        await corpo(req)
        p = await get().pool()
        if await p.fetchval("SELECT COUNT(*) FROM royal_jogo_partidas WHERE user_id=$1 AND iniciado_em > now() - interval '1 hour'", m.id) >= MAX_PARTIDAS_HORA:
            raise HTTPException(429, 'Muitas partidas nesta hora. Descanse um pouco e volte!')
        baralho = SIMBOLOS * 2
        secrets.SystemRandom().shuffle(baralho)
        pid = uuid.uuid4()
        await p.execute('INSERT INTO royal_jogo_partidas(id,user_id,jogo,baralho) VALUES($1,$2,$3,$4::jsonb)', pid, m.id, 'memoria', json.dumps(baralho))
        return {'id': str(pid), 'cartas': len(baralho)}

    @app.post('/api/jogos/memoria/{pid}/virar')
    async def virar(pid: str, req: Request):
        m = await membro(req)
        d = await corpo(req)
        try:
            pid_u = uuid.UUID(pid)
        except ValueError:
            raise HTTPException(404, 'Partida não encontrada.')
        i = d.get('carta')
        p = await get().pool()
        async with p.acquire() as con:
            async with con.transaction():
                r = await con.fetchrow('SELECT * FROM royal_jogo_partidas WHERE id=$1 AND user_id=$2 FOR UPDATE', pid_u, m.id)
                if not r:
                    raise HTTPException(404, 'Partida não encontrada.')
                if r['concluido_em'] is not None:
                    raise HTTPException(409, 'Essa partida já terminou.')
                if time.time() - r['iniciado_em'].timestamp() > PARTIDA_EXPIRA:
                    raise HTTPException(410, 'A partida expirou. Comece outra.')
                baralho, achados = json.loads(r['baralho']), set(json.loads(r['achados']))
                if not isinstance(i, int) or not 0 <= i < len(baralho) or i in achados or i == r['aberta']:
                    raise HTTPException(422, 'Carta inválida.')
                if r['aberta'] is None:
                    await con.execute('UPDATE royal_jogo_partidas SET aberta=$2 WHERE id=$1', pid_u, i)
                    return {'carta': i, 'simbolo': baralho[i], 'par': None, 'movimentos': r['movimentos'], 'concluido': False}
                a = r['aberta']; par = baralho[a] == baralho[i]; mov = r['movimentos'] + 1
                if par:
                    achados |= {a, i}
                done = len(achados) == len(baralho)
                await con.execute('''UPDATE royal_jogo_partidas SET aberta=NULL, movimentos=$2, achados=$3::jsonb,
                                     concluido_em = CASE WHEN $4 THEN now() ELSE NULL END WHERE id=$1''',
                                  pid_u, mov, json.dumps(sorted(achados)), done)
                tempo = round(time.time() - r['iniciado_em'].timestamp(), 1) if done else None
                return {'carta': i, 'simbolo': baralho[i], 'outra': a, 'simbolo_outra': baralho[a], 'par': par,
                        'movimentos': mov, 'concluido': done, 'tempo': tempo}

    @app.get('/api/jogos/memoria/ranking')
    async def ranking():
        p = await get().pool()
        rows = await p.fetch('''SELECT DISTINCT ON (user_id) user_id, movimentos, EXTRACT(EPOCH FROM concluido_em - iniciado_em) seg
                                FROM royal_jogo_partidas WHERE jogo='memoria' AND concluido_em IS NOT NULL
                                ORDER BY user_id, movimentos, seg''')
        lista = sorted(rows, key=lambda r: (r['movimentos'], r['seg']))
        out = []
        for r in lista:
            n = nome(r['user_id'])
            if n:  # só integrantes atuais; ninguém aparece por ID
                out.append({'nome': n, 'movimentos': r['movimentos'], 'segundos': round(float(r['seg']), 1)})
            if len(out) == 10:
                break
        return {'ranking': out}

    # =============================================================== conteúdo (TV e Museu)
    @app.get('/api/conteudo')
    async def conteudo(tipo: str = 'video'):
        if tipo not in CATEGORIAS:
            raise HTTPException(422, 'Tipo inválido.')
        p = await get().pool()
        rows = await p.fetch('SELECT id,titulo,descricao,categoria,url,created_at FROM royal_conteudo WHERE tipo=$1 AND ativo ORDER BY created_at DESC LIMIT 60', tipo)
        return {'categorias': CATEGORIAS[tipo], 'itens': [{**dict(r), 'created_at': r['created_at'].isoformat()} for r in rows]}

    @app.post('/api/conteudo')
    async def publicar(req: Request):
        m = await membro(req)
        if not is_staff(m):
            raise HTTPException(403, 'Só a equipe pode publicar conteúdo.')
        d = await corpo(req)
        tipo = d.get('tipo')
        if tipo not in CATEGORIAS:
            raise HTTPException(422, 'Tipo inválido.')
        titulo, desc = limpar(d.get('titulo'), 90), limpar(d.get('descricao', ''), 280)
        cat, url = d.get('categoria'), (d.get('url') or '').strip()
        if len(titulo) < 3:
            raise HTTPException(422, 'Informe um título.')
        if cat not in CATEGORIAS[tipo]:
            raise HTTPException(422, 'Categoria inválida.')
        if len(url) > 400 or not (url_video_ok(url) if tipo == 'video' else url_arte_ok(url)):
            raise HTTPException(422, 'Link não permitido. Vídeos: YouTube ou Twitch. Artes: imagens do Discord ou do próprio site.')
        p = await get().pool()
        cid = await p.fetchval('INSERT INTO royal_conteudo(tipo,titulo,descricao,categoria,url,criado_por) VALUES($1,$2,$3,$4,$5,$6) RETURNING id',
                               tipo, titulo, desc, cat, url, m.id)
        return {'ok': True, 'id': cid}

    @app.delete('/api/conteudo/{cid}')
    async def despublicar(cid: int, req: Request):
        m = await membro(req)
        if not is_staff(m):
            raise HTTPException(403, 'Só a equipe pode remover conteúdo.')
        await corpo_delete(req)
        p = await get().pool()
        if not await p.fetchval('UPDATE royal_conteudo SET ativo=FALSE WHERE id=$1 AND ativo RETURNING id', cid):
            raise HTTPException(404, 'Conteúdo não encontrado.')
        return {'ok': True}

    @app.get('/api/portal/eu')
    async def eu(req: Request):
        m = await membro(req, required=False)
        return {'autenticado': bool(m), 'equipe': is_staff(m)}


async def setup(bot):
    await bot.add_cog(RoyalComunidade(bot))
