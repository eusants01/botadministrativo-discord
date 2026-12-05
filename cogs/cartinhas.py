"""Família Royal · Cartinhas de Natal.

O usuário monta a cartinha no site (Correio) e escolhe a entrega:
  • canal de cartinhas do servidor (opcionalmente marcando alguém),
  • DM de um integrante da Família, ou
  • ambos — cada destino tem estado próprio e a mesma chave de envio
    (idempotência): um destino que já deu certo nunca é reenviado.
A mensagem no Discord usa Components V2 (TextDisplay, Separator,
MediaGallery e botões de link), sem content/embeds.

Segurança: sessão OAuth do portal, CSRF por Origin, limite de envios no banco,
validação/reencode da imagem (PIL), allowed_mentions restrito (nunca @everyone/@here/cargos),
opt-out de DM por pessoa e bloqueio de remetentes pela equipe.

Configuração (opcional):
  Canal padrão: 1554189668319502426 (pode ser trocado com `!cartinhascanal #canal`
  ou pela variável CARTINHAS_CHANNEL_ID). CARTINHAS_EMOJI troca o emoji do título.
"""
from __future__ import annotations

import asyncio
import base64
import binascii
import hashlib
import io
import logging
import os
import json
import re
import secrets
import time
from urllib.parse import urlsplit

import discord
from discord.ext import commands
from fastapi import HTTPException, Request
from PIL import Image, UnidentifiedImageError

LOG = logging.getLogger('royal.cartinhas')
COR = discord.Colour.from_rgb(224, 67, 90)

DEFAULT_CHANNEL_ID = 1554189668319502426      # canal de cartinhas da Família Royal
EMOJI_NATAL = os.getenv('CARTINHAS_EMOJI', '<a:05_christmas:1578141616579944698>')
MAX_MSG = 600
MAX_NAME = 40
MAX_IMG_BYTES = 6 * 1024 * 1024        # data URL decodificada
MAX_DIM = 4096
MAX_PER_HOUR = 10
MAX_PER_DAY = 20
MAX_TO_SAME_PER_DAY = 3
ALLOWED_FMT = {'PNG', 'JPEG', 'WEBP'}
# Formatos aceitos (largura, altura) — os mesmos que o editor gera.
FORMATOS = {(1200, 675), (1080, 1350)}
# Modelos conhecidos (somente registro/estatística; a arte é gerada no site).
MODELOS = {'bruna', 'vila', 'imperial', 'aurora', 'amizade', 'memorias', 'sonhos', 'lareira',
           'borboletas', 'estrela', 'presente', 'classico', 'royal', 'carta', 'bengala', 'noite',
           'gengibre', 'globo'}
ASSETS = __import__('pathlib').Path(__file__).resolve().parent.parent / 'assets' / 'royal26' / 'img'
# Banners de postagem opcionais: só arquivos do próprio projeto, escolhidos por chave.
BANNERS = {
    'temporada': ('Natal 2026 · Família Royal', ASSETS / 'banner-2026.webp'),
    'bruna': ('Bruna recebe a Família', ASSETS / 'bruna-banner.webp'),
}
CHAVE_RE = re.compile(r'[A-Za-z0-9_-]{16,64}')
ENVIO_PRESO = 120.0  # s: um envio "enviando" mais antigo que isso pode ser retomado
DISCORD_FILE_LIMIT = 7_800_000          # margem abaixo de 8 MB (limite mínimo do Discord)

SCHEMA = '''
CREATE TABLE IF NOT EXISTS royal_cartinhas (
 id BIGSERIAL PRIMARY KEY, sender_id BIGINT NOT NULL, recipient_id BIGINT,
 mode VARCHAR(8) NOT NULL, anonymous BOOLEAN NOT NULL DEFAULT FALSE,
 message VARCHAR(700) NOT NULL DEFAULT '', image_hash CHAR(64) NOT NULL DEFAULT '',
 status VARCHAR(12) NOT NULL DEFAULT 'ok', discord_message_id BIGINT,
 created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS royal_cartinhas_sender_idx ON royal_cartinhas(sender_id,created_at);
CREATE INDEX IF NOT EXISTS royal_cartinhas_rcpt_idx ON royal_cartinhas(recipient_id,created_at);
CREATE TABLE IF NOT EXISTS royal_cartinhas_prefs (
 user_id BIGINT PRIMARY KEY, dm_ok BOOLEAN NOT NULL DEFAULT TRUE
);
CREATE TABLE IF NOT EXISTS royal_cartinhas_block (
 user_id BIGINT PRIMARY KEY, by_id BIGINT, created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS royal_cartinhas_cfg (
 guild_id BIGINT PRIMARY KEY, channel_id BIGINT NOT NULL
);
-- Fase B: envio por destino com chave idempotente, caixa postal e rascunhos
ALTER TABLE royal_cartinhas ADD COLUMN IF NOT EXISTS request_key VARCHAR(64);
ALTER TABLE royal_cartinhas ADD COLUMN IF NOT EXISTS channel_id BIGINT;
ALTER TABLE royal_cartinhas ADD COLUMN IF NOT EXISTS template VARCHAR(32) NOT NULL DEFAULT '';
ALTER TABLE royal_cartinhas ADD COLUMN IF NOT EXISTS updated_at TIMESTAMPTZ NOT NULL DEFAULT now();
CREATE UNIQUE INDEX IF NOT EXISTS royal_cartinhas_req_uq
 ON royal_cartinhas(sender_id, request_key, mode) WHERE request_key IS NOT NULL;
CREATE TABLE IF NOT EXISTS royal_cartinhas_rascunhos (
 id BIGSERIAL PRIMARY KEY, user_id BIGINT NOT NULL, dados JSONB NOT NULL,
 updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS royal_cartinhas_rasc_idx ON royal_cartinhas_rascunhos(user_id, updated_at DESC);
'''
MAX_RASCUNHOS = 5


def limpar(texto: str, limite: int, *, multilinha: bool = False) -> str:
    """Remove controles/zero-width perigosos e corta no limite."""
    if not isinstance(texto, str):
        return ''
    ok = '\n' if multilinha else ''
    out = ''.join(c for c in texto if c.isprintable() or c in ok)
    out = re.sub(r'[​-‏‪-‮⁦-⁩﻿]', '', out)
    out = re.sub(r'\n{3,}', '\n\n', out).strip()
    return out[:limite]


def neutralizar(texto: str) -> str:
    """Escapa markdown e quebra qualquer menção (@everyone, @here, <@id>, <@&id>)."""
    t = discord.utils.escape_markdown(texto)
    t = discord.utils.escape_mentions(t)
    return re.sub(r'<(@[!&]?|#)(\d+)>', lambda m: f'<​{m.group(1)}{m.group(2)}>', t)


def decodificar_imagem(data_url: str) -> tuple[bytes, str]:
    """Valida o data URL, reencoda (remove metadados) e devolve (bytes, extensão)."""
    if not isinstance(data_url, str) or len(data_url) > int(MAX_IMG_BYTES * 1.4):
        raise HTTPException(422, 'Imagem inválida ou grande demais.')
    m = re.fullmatch(r'data:image/(png|jpeg|webp);base64,([A-Za-z0-9+/=\s]+)', data_url)
    if not m:
        raise HTTPException(422, 'Envie a cartinha como imagem PNG, JPEG ou WEBP.')
    try:
        raw = base64.b64decode(m.group(2), validate=False)
    except (binascii.Error, ValueError):
        raise HTTPException(422, 'Imagem corrompida.')
    if not raw or len(raw) > MAX_IMG_BYTES:
        raise HTTPException(422, 'A imagem passa de 6 MB.')
    try:
        Image.MAX_IMAGE_PIXELS = MAX_DIM * MAX_DIM
        img = Image.open(io.BytesIO(raw))
        if img.format not in ALLOWED_FMT:
            raise HTTPException(422, 'Formato de imagem não permitido.')
        img.load()
    except HTTPException:
        raise
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError, ValueError):
        raise HTTPException(422, 'Não consegui ler essa imagem.')
    if img.size not in FORMATOS:
        raise HTTPException(422, 'Dimensões da cartinha fora dos formatos do editor.')
    if img.mode not in ('RGB', 'RGBA'):
        img = img.convert('RGBA' if 'A' in img.mode else 'RGB')
    buf = io.BytesIO()
    img.save(buf, 'PNG', optimize=True)
    if buf.tell() > DISCORD_FILE_LIMIT:
        buf = io.BytesIO()
        img.convert('RGB').save(buf, 'JPEG', quality=88, optimize=True)
        ext = 'jpg'
        if buf.tell() > DISCORD_FILE_LIMIT:
            raise HTTPException(422, 'A imagem ficou pesada demais para o Discord.')
    else:
        ext = 'png'
    return buf.getvalue(), ext


def link_mensagem(g, r) -> str | None:
    """URL pública de uma mensagem do canal (nunca de DMs)."""
    if not (g and r['channel_id'] and r['discord_message_id']):
        return None
    return f'https://discord.com/channels/{g.id}/{r["channel_id"]}/{r["discord_message_id"]}'


def url_portal(painel) -> str | None:
    red = urlsplit(painel.oauth_status()['redirect_uri'])
    return f'{red.scheme}://{red.netloc}' if red.scheme == 'https' and red.netloc else None


def montar_mensagem(painel, remetente, dest, anon, entrega, img, ext, msg, banner_bytes, banner):
    """Mensagem do Correio em Components V2 (sem content/embeds)."""
    nome = f'cartinha-royal.{ext}'
    files = [discord.File(io.BytesIO(img), filename=nome, description=neutralizar(msg)[:1000])]
    galeria = [discord.MediaGalleryItem(media=f'attachment://{nome}', description='Cartinha de Natal personalizada')]
    if banner_bytes:
        bnome = f'banner-{banner}.webp'
        files.append(discord.File(io.BytesIO(banner_bytes), filename=bnome))
        galeria.append(discord.MediaGalleryItem(media=f'attachment://{bnome}', description=BANNERS[banner][0]))
    quem = 'Alguém especial' if anon else remetente.mention
    para = dest.mention if dest else 'Família ROYAL'
    view = discord.ui.LayoutView(timeout=None)
    c = discord.ui.Container(accent_colour=COR)
    c.add_item(discord.ui.TextDisplay(
        '## 💌・CORREIO NATALINO ROYAL\n'
        'Uma cartinha especial acaba de chegar. Neste Natal, pequenos gestos se transformam em grandes lembranças. ❤️'))
    c.add_item(discord.ui.Separator(spacing=discord.SeparatorSpacing.small))
    c.add_item(discord.ui.TextDisplay(
        '**☰・INFORMAÇÕES DA ENTREGA**\n'
        f'> `🎅` **Remetente:** {quem}\n'
        f'> `🎁` **Destinatário:** {para}\n'
        f'> `📮` **Entrega:** {entrega}'))
    c.add_item(discord.ui.Separator(spacing=discord.SeparatorSpacing.small))
    c.add_item(discord.ui.TextDisplay('**☰・UMA LEMBRANÇA ESPECIAL**'))
    c.add_item(discord.ui.MediaGallery(*galeria))
    c.add_item(discord.ui.Separator(spacing=discord.SeparatorSpacing.small))
    c.add_item(discord.ui.TextDisplay('-# 🎄 Família ROYAL・Honra, União e Lealdade.'))
    base = url_portal(painel)
    if base:
        # Retribuir só aponta para o remetente quando ele não é anônimo (ID já visível na menção).
        retribuir = f'{base}/?para={remetente.id}#cartoes' if not anon else f'{base}/#cartoes'
        c.add_item(discord.ui.ActionRow(
            discord.ui.Button(style=discord.ButtonStyle.link, label='Retribuir carinho', emoji='💝', url=retribuir),
            discord.ui.Button(style=discord.ButtonStyle.link, label='Criar minha cartinha', emoji='✉️', url=f'{base}/#cartoes')))
    view.add_item(c)
    return view, files


class Cartinhas(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self._locks: dict[int, asyncio.Lock] = {}
        self._ready = False
        self._ready_lock = asyncio.Lock()

    # ---------------------------------------------------------------- infra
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

    def _lock(self, uid: int) -> asyncio.Lock:
        return self._locks.setdefault(uid, asyncio.Lock())

    async def cog_load(self):
        import painel  # import tardio: painel importa o bot, não o contrário
        if getattr(painel.app.state, 'cartinhas_cog', None) is not None:
            painel.app.state.cartinhas_cog = self      # recarregamento do cog: só troca a instância
            return
        painel.app.state.cartinhas_cog = self
        self._registrar(painel)

    def _registrar(self, painel):
        app = painel.app
        get = lambda: app.state.cartinhas_cog   # sempre a instância atual

        def guild():
            return painel.guild()

        async def membro(req: Request) -> discord.Member:
            uid = await painel.authenticated(req)
            g = guild()
            if not g:
                raise HTTPException(503, 'Discord indisponível agora. Tente em instantes.')
            m = g.get_member(uid)
            if not m:
                try:
                    m = await g.fetch_member(uid)
                except discord.HTTPException:
                    raise HTTPException(403, 'É necessário estar no servidor da Família Royal.')
            return m

        def origem(req: Request):
            origin = req.headers.get('origin', '').rstrip('/')
            red = urlsplit(painel.oauth_status()['redirect_uri'])
            allowed = f'{red.scheme}://{red.netloc}' if red.scheme == 'https' else ''
            if not origin or not allowed or origin != allowed:
                raise HTTPException(403, 'Origem não autorizada. Verifique DISCORD_REDIRECT_URI.')

        async def corpo(req: Request) -> dict:
            origem(req)
            try:
                data = await req.json()
            except Exception:
                raise HTTPException(400, 'JSON inválido.')
            if not isinstance(data, dict):
                raise HTTPException(400, 'Formato inválido.')
            return data

        @app.get('/api/cartinhas/config')
        async def cfg(req: Request):
            m = await membro(req)
            c = get()
            p = await c.pool()
            canal = await c.canal()
            dm_ok = await p.fetchval('SELECT dm_ok FROM royal_cartinhas_prefs WHERE user_id=$1', m.id)
            bloq = await p.fetchval('SELECT 1 FROM royal_cartinhas_block WHERE user_id=$1', m.id)
            usadas = await p.fetchval("SELECT COUNT(DISTINCT COALESCE(request_key, id::text)) FROM royal_cartinhas WHERE sender_id=$1 AND status='ok' AND created_at>now()-interval '1 hour'", m.id)
            return {'canal': bool(canal), 'canal_nome': canal.name if canal else None,
                    'receber_dm': True if dm_ok is None else bool(dm_ok), 'bloqueado': bool(bloq),
                    'restantes_hora': max(0, MAX_PER_HOUR - int(usadas)),
                    'banners': [{'id': k, 'nome': n} for k, (n, f) in BANNERS.items() if f.is_file()],
                    'limites': {'mensagem': MAX_MSG, 'nome': MAX_NAME, 'hora': MAX_PER_HOUR, 'dia': MAX_PER_DAY}}

        @app.get('/api/cartinhas/membros')
        async def buscar(req: Request, q: str = ''):
            m = await membro(req)
            c = get()
            p = await c.pool()
            q = limpar(q, 32).lower().lstrip('@')
            if len(q) < 2:
                return {'membros': []}
            g = guild()
            achados = []
            for x in g.members:
                if x.bot or x.id == m.id:
                    continue
                if q in x.display_name.lower() or q in x.name.lower():
                    achados.append(x)
                if len(achados) >= 40:
                    break
            achados.sort(key=lambda x: (not x.display_name.lower().startswith(q), x.display_name.lower()))
            achados = achados[:8]
            off = {r['user_id'] for r in await p.fetch(
                'SELECT user_id FROM royal_cartinhas_prefs WHERE dm_ok=FALSE AND user_id=ANY($1::bigint[])',
                [x.id for x in achados])}
            return {'membros': [{'id': str(x.id), 'nome': x.display_name, 'usuario': x.name,
                                 'avatar': str(x.display_avatar.replace(size=64).url),
                                 'dm': x.id not in off} for x in achados]}

        @app.post('/api/cartinhas/preferencia')
        async def preferencia(req: Request):
            m = await membro(req)
            data = await corpo(req)
            ok = data.get('receber_dm')
            if not isinstance(ok, bool):
                raise HTTPException(422, 'Valor inválido.')
            p = await get().pool()
            await p.execute('''INSERT INTO royal_cartinhas_prefs(user_id,dm_ok) VALUES($1,$2)
                               ON CONFLICT(user_id) DO UPDATE SET dm_ok=EXCLUDED.dm_ok''', m.id, ok)
            return {'ok': True, 'receber_dm': ok}

        @app.get('/api/cartinhas/minhas')
        async def minhas(req: Request):
            m = await membro(req)
            p = await get().pool()
            rows = await p.fetch('''SELECT id,recipient_id,mode,anonymous,status,created_at,channel_id,discord_message_id
                                    FROM royal_cartinhas WHERE sender_id=$1 ORDER BY id DESC LIMIT 12''', m.id)
            g = guild()
            def nome(i):
                x = g.get_member(i) if (g and i) else None
                return x.display_name if x else None
            return {'cartinhas': [{'id': r['id'], 'modo': r['mode'], 'anonima': r['anonymous'],
                                   'status': r['status'], 'para': nome(r['recipient_id']),
                                   'link': link_mensagem(g, r) if r['mode'] == 'canal' else None,
                                   'quando': r['created_at'].isoformat()} for r in rows]}

        @app.get('/api/cartinhas/recebidas')
        async def recebidas(req: Request):
            """Caixa postal: só as cartinhas do próprio usuário; anônimas não revelam o remetente."""
            m = await membro(req)
            p = await get().pool()
            rows = await p.fetch('''SELECT id,sender_id,mode,anonymous,created_at,channel_id,discord_message_id
                                    FROM royal_cartinhas WHERE recipient_id=$1 AND status='ok'
                                    ORDER BY id DESC LIMIT 20''', m.id)
            g = guild()
            def de(r):
                if r['anonymous']:
                    return 'Alguém especial'
                x = g.get_member(r['sender_id']) if g else None
                return x.display_name if x else 'Integrante da Família'
            return {'cartinhas': [{'id': r['id'], 'de': de(r), 'anonima': r['anonymous'], 'modo': r['mode'],
                                   'link': link_mensagem(g, r) if r['mode'] == 'canal' else None,
                                   'quando': r['created_at'].isoformat()} for r in rows]}

        @app.get('/api/cartinhas/rascunhos')
        async def rascunhos(req: Request):
            m = await membro(req)
            p = await get().pool()
            rows = await p.fetch('SELECT id,dados,updated_at FROM royal_cartinhas_rascunhos WHERE user_id=$1 ORDER BY updated_at DESC LIMIT $2', m.id, MAX_RASCUNHOS)
            return {'rascunhos': [{'id': r['id'], **json.loads(r['dados']), 'quando': r['updated_at'].isoformat()} for r in rows]}

        @app.post('/api/cartinhas/rascunhos')
        async def salvar_rascunho(req: Request):
            m = await membro(req)
            data = await corpo(req)
            dados = {'modelo': data.get('modelo') if data.get('modelo') in MODELOS else 'royal',
                     'formato': 'retrato' if data.get('formato') == 'retrato' else 'paisagem',
                     'mensagem': limpar(data.get('mensagem', ''), MAX_MSG, multilinha=True),
                     'assinatura': limpar(data.get('assinatura', ''), MAX_NAME),
                     'para_id': str(data['para_id']) if re.fullmatch(r'\d{15,22}', str(data.get('para_id') or '')) else '',
                     'para_nome': limpar(data.get('para_nome', ''), 48),
                     'anonima': data.get('anonima') is True}
            rid = data.get('id')
            p = await get().pool()
            async with get()._lock(m.id):
                if isinstance(rid, int):
                    row = await p.fetchval('''UPDATE royal_cartinhas_rascunhos SET dados=$3::jsonb,updated_at=now()
                                              WHERE id=$1 AND user_id=$2 RETURNING id''', rid, m.id, json.dumps(dados))
                    if not row:
                        raise HTTPException(404, 'Rascunho não encontrado.')
                    return {'ok': True, 'id': row}
                total = await p.fetchval('SELECT COUNT(*) FROM royal_cartinhas_rascunhos WHERE user_id=$1', m.id)
                if total >= MAX_RASCUNHOS:
                    raise HTTPException(409, f'Você já tem {MAX_RASCUNHOS} rascunhos. Apague um para salvar outro.')
                new_id = await p.fetchval('INSERT INTO royal_cartinhas_rascunhos(user_id,dados) VALUES($1,$2::jsonb) RETURNING id', m.id, json.dumps(dados))
            return {'ok': True, 'id': new_id}

        @app.delete('/api/cartinhas/rascunhos/{rid}')
        async def apagar_rascunho(rid: int, req: Request):
            m = await membro(req)
            origem(req)
            p = await get().pool()
            done = await p.fetchval('DELETE FROM royal_cartinhas_rascunhos WHERE id=$1 AND user_id=$2 RETURNING id', rid, m.id)
            if not done:
                raise HTTPException(404, 'Rascunho não encontrado.')
            return {'ok': True}

        @app.post('/api/cartinhas/enviar')
        async def enviar(req: Request):
            m = await membro(req)
            data = await corpo(req)
            return await get().processar(m, data)

    # ------------------------------------------------------------ regras
    async def canal(self) -> discord.TextChannel | None:
        import painel
        g = painel.guild()
        if not g:
            return None
        cid = None
        try:
            pool = getattr(self.bot, 'pool', None)
            if pool is not None:
                await self.pool()
                cid = await pool.fetchval('SELECT channel_id FROM royal_cartinhas_cfg WHERE guild_id=$1', g.id)
        except Exception:
            LOG.exception('Falha lendo canal de cartinhas')
        cid = cid or int(os.getenv('CARTINHAS_CHANNEL_ID', '0') or 0) or DEFAULT_CHANNEL_ID
        ch = g.get_channel(cid) if cid else None
        if ch is None:
            ch = next((c for c in g.text_channels if 'cartinha' in c.name.lower()), None)
        if ch is not None and not isinstance(ch, discord.TextChannel):
            return None
        return ch

    async def processar(self, remetente: discord.Member, data: dict):
        import painel
        g = painel.guild()
        modo = data.get('modo')
        if modo not in ('canal', 'dm', 'ambos'):
            raise HTTPException(422, 'Escolha onde entregar: canal, DM ou ambos.')
        destinos = ['canal', 'dm'] if modo == 'ambos' else [modo]
        chave = data.get('chave')
        if chave is None:
            chave = secrets.token_urlsafe(18)          # clientes antigos: sem retomada
        elif not (isinstance(chave, str) and CHAVE_RE.fullmatch(chave)):
            raise HTTPException(422, 'Chave de envio inválida.')
        msg = limpar(data.get('mensagem', ''), MAX_MSG, multilinha=True)
        if len(msg) < 2:
            raise HTTPException(422, 'Escreva a mensagem da cartinha.')
        anon = data.get('anonima') is True
        assinatura = limpar(data.get('assinatura', ''), MAX_NAME)
        modelo = data.get('modelo') if data.get('modelo') in MODELOS else ''
        banner = data.get('banner') or None
        if banner is not None and banner not in BANNERS:
            raise HTTPException(422, 'Banner de postagem inválido.')
        img, ext = decodificar_imagem(data.get('imagem'))
        digest = hashlib.sha256(img).hexdigest()

        dest = None
        raw_to = data.get('para')
        if raw_to not in (None, ''):
            if not (isinstance(raw_to, (str, int)) and re.fullmatch(r'\d{15,22}', str(raw_to))):
                raise HTTPException(422, 'Destinatário inválido.')
            dest = g.get_member(int(raw_to))
            if dest is None:
                try:
                    dest = await g.fetch_member(int(raw_to))
                except discord.HTTPException:
                    raise HTTPException(404, 'Essa pessoa não está no servidor.')
            if dest.bot:
                raise HTTPException(422, 'Bots não recebem cartinhas.')
        if 'dm' in destinos and dest is None:
            raise HTTPException(422, 'Escolha quem vai receber a cartinha na DM.')
        # Assinatura não pode se passar por outro integrante (o remetente real vai na mensagem).
        if assinatura and not anon:
            alvo = assinatura.casefold()
            for x in g.members:
                if x.id != remetente.id and alvo in {x.display_name.casefold(), x.name.casefold(), (x.global_name or '').casefold()}:
                    raise HTTPException(422, 'A assinatura não pode usar o nome de outro integrante.')

        p = await self.pool()
        if await p.fetchval('SELECT 1 FROM royal_cartinhas_block WHERE user_id=$1', remetente.id):
            raise HTTPException(403, 'Seu envio de cartinhas está suspenso pela equipe.')
        if 'dm' in destinos and dest.id != remetente.id:
            if await p.fetchval('SELECT 1 FROM royal_cartinhas_prefs WHERE user_id=$1 AND dm_ok=FALSE', dest.id):
                raise HTTPException(403, f'{dest.display_name} prefere não receber cartinhas por DM. Escolha só o canal.')

        canal = None
        if 'canal' in destinos:
            canal = await self.canal()
            if canal is None:
                raise HTTPException(503, 'O canal de cartinhas ainda não foi configurado. Avise a equipe (!cartinhascanal).')
            perms = canal.permissions_for(g.me)
            if not (perms.view_channel and perms.send_messages and perms.attach_files):
                raise HTTPException(503, 'O bot não tem permissão de enviar imagens no canal de cartinhas.')

        banner_bytes = None
        if banner:
            try:
                banner_bytes = BANNERS[banner][1].read_bytes()
            except OSError:
                LOG.warning('Banner de cartinha indisponível: %s', banner)

        resultado: dict[str, dict] = {}
        async with self._lock(remetente.id):
            anteriores = await p.fetch('SELECT mode,status,image_hash FROM royal_cartinhas WHERE sender_id=$1 AND request_key=$2', remetente.id, chave)
            if any(r['image_hash'] != digest for r in anteriores):
                raise HTTPException(409, 'Essa chave de envio já pertence a outra cartinha. Atualize a página.')
            retomada = any(r['status'] == 'ok' for r in anteriores)
            if not retomada:  # limites contam cartinhas (uma por chave), não destinos
                hora = await p.fetchval("SELECT COUNT(DISTINCT COALESCE(request_key, id::text)) FROM royal_cartinhas WHERE sender_id=$1 AND status='ok' AND created_at>now()-interval '1 hour'", remetente.id)
                dia = await p.fetchval("SELECT COUNT(DISTINCT COALESCE(request_key, id::text)) FROM royal_cartinhas WHERE sender_id=$1 AND status='ok' AND created_at>now()-interval '1 day'", remetente.id)
                if hora >= MAX_PER_HOUR or dia >= MAX_PER_DAY:
                    raise HTTPException(429, 'Você já enviou muitas cartinhas por agora. Tente de novo mais tarde.')
                if dest and dest.id != remetente.id:
                    mesmo = await p.fetchval("SELECT COUNT(DISTINCT COALESCE(request_key, id::text)) FROM royal_cartinhas WHERE sender_id=$1 AND recipient_id=$2 AND status='ok' AND created_at>now()-interval '1 day'", remetente.id, dest.id)
                    if mesmo >= MAX_TO_SAME_PER_DAY:
                        raise HTTPException(429, 'Já são três cartinhas para essa pessoa hoje. Que carinho! Continue amanhã.')
                if await p.fetchval("SELECT 1 FROM royal_cartinhas WHERE sender_id=$1 AND image_hash=$2 AND request_key IS DISTINCT FROM $3 AND status='ok' AND created_at>now()-interval '2 minutes'", remetente.id, digest, chave):
                    raise HTTPException(429, 'Essa cartinha acabou de ser enviada.')

            for destino in destinos:
                row_id, estado = await self._reservar(p, remetente, dest, destino, anon, msg, digest, chave, modelo)
                if estado is not None:
                    resultado[destino] = estado
                    continue
                entrega = 'Canal de cartinhas' if destino == 'canal' else 'Mensagem direta'
                view, files = montar_mensagem(painel, remetente, dest, anon, entrega, img, ext, msg, banner_bytes, banner)
                try:
                    if destino == 'canal':
                        mencoes = discord.AllowedMentions(everyone=False, roles=False, replied_user=False,
                                                          users=[dest] if dest else False)
                        enviada = await canal.send(view=view, files=files, allowed_mentions=mencoes)
                    else:
                        enviada = await dest.send(view=view, files=files, allowed_mentions=discord.AllowedMentions.none())
                except discord.Forbidden:
                    await self._concluir(p, row_id, 'falhou')
                    resultado[destino] = {'status': 'falhou', 'erro': (
                        'A pessoa fechou as mensagens diretas. A cartinha privada não foi publicada no canal.'
                        if destino == 'dm' else 'O bot não pode escrever no canal de cartinhas.')}
                    continue
                except discord.HTTPException as e:
                    LOG.warning('Falha ao enviar cartinha (%s): %s', destino, e)
                    await self._concluir(p, row_id, 'falhou')
                    resultado[destino] = {'status': 'falhou', 'erro': 'O Discord recusou o envio agora. Tente novamente em instantes.'}
                    continue
                await self._concluir(p, row_id, 'ok', enviada.id, enviada.channel.id)
                resultado[destino] = {'status': 'ok', 'link': enviada.jump_url if destino == 'canal' else None}

        return {'ok': all(r['status'] == 'ok' for r in resultado.values()), 'chave': chave, 'modo': modo,
                'destinos': resultado, 'canal': canal.name if canal else None,
                'para': dest.display_name if dest else None, 'anonima': anon,
                # compatibilidade com o site antigo
                'link': (resultado.get('canal') or {}).get('link')}

    async def _reservar(self, p, remetente, dest, destino, anon, msg, digest, chave, modelo):
        """Reserva o destino de forma atômica. Devolve (id, None) para enviar
        ou (None, estado) quando o destino já foi entregue ou está em andamento."""
        rid = await p.fetchval('''INSERT INTO royal_cartinhas(sender_id,recipient_id,mode,anonymous,message,image_hash,status,request_key,template)
            VALUES($1,$2,$3,$4,$5,$6,'enviando',$7,$8)
            ON CONFLICT (sender_id, request_key, mode) WHERE request_key IS NOT NULL DO NOTHING RETURNING id''',
            remetente.id, dest.id if dest else None, destino, anon, msg[:700], digest, chave, modelo)
        if rid:
            return rid, None
        row = await p.fetchrow('SELECT id,status,channel_id,discord_message_id FROM royal_cartinhas WHERE sender_id=$1 AND request_key=$2 AND mode=$3',
                               remetente.id, chave, destino)
        if row['status'] == 'ok':
            import painel
            return None, {'status': 'ok', 'ja_entregue': True,
                          'link': link_mensagem(painel.guild(), row) if destino == 'canal' else None}
        rid = await p.fetchval('''UPDATE royal_cartinhas SET status='enviando', updated_at=now()
            WHERE id=$1 AND (status='falhou' OR (status='enviando' AND updated_at < now() - make_interval(secs => $2)))
            RETURNING id''', row['id'], ENVIO_PRESO)
        if rid:
            return rid, None
        return None, {'status': 'em_andamento', 'erro': 'Este envio ainda está em andamento.'}

    async def _concluir(self, p, rid, status, mid=None, cid=None):
        try:
            await p.execute('''UPDATE royal_cartinhas SET status=$2, discord_message_id=COALESCE($3, discord_message_id),
                                 channel_id=COALESCE($4, channel_id), updated_at=now() WHERE id=$1''', rid, status, mid, cid)
        except Exception:
            LOG.exception('Falha registrando cartinha %s', rid)

    # ---------------------------------------------------------- comandos (!)
    def _staff(self, ctx) -> bool:
        p = ctx.author.guild_permissions
        return p.manage_guild or p.administrator

    @commands.command(name='cartinhascanal')
    @commands.guild_only()
    @commands.cooldown(1, 3, commands.BucketType.user)
    async def cartinhascanal(self, ctx, canal: discord.TextChannel | None = None):
        """!cartinhascanal #canal — define onde o site posta as cartinhas."""
        if not self._staff(ctx):
            return await ctx.send('❌ Só a equipe pode configurar as cartinhas.')
        canal = canal or ctx.channel
        perms = canal.permissions_for(ctx.guild.me)
        if not (perms.send_messages and perms.embed_links and perms.attach_files):
            return await ctx.send(f'❌ Preciso de **Enviar mensagens, Inserir links e Anexar arquivos** em {canal.mention}.')
        p = await self.pool()
        await p.execute('''INSERT INTO royal_cartinhas_cfg(guild_id,channel_id) VALUES($1,$2)
                           ON CONFLICT(guild_id) DO UPDATE SET channel_id=EXCLUDED.channel_id''', ctx.guild.id, canal.id)
        await ctx.send(f'💌 Cartinhas do site agora são postadas em {canal.mention}.', allowed_mentions=discord.AllowedMentions.none())

    @commands.command(name='cartinhasbloquear')
    @commands.guild_only()
    async def cartinhasbloquear(self, ctx, membro: discord.Member):
        if not self._staff(ctx):
            return await ctx.send('❌ Só a equipe pode bloquear envios.')
        p = await self.pool()
        await p.execute('INSERT INTO royal_cartinhas_block(user_id,by_id) VALUES($1,$2) ON CONFLICT DO NOTHING', membro.id, ctx.author.id)
        await ctx.send(f'🚫 {membro.display_name} não pode mais enviar cartinhas.', allowed_mentions=discord.AllowedMentions.none())

    @commands.command(name='cartinhasliberar')
    @commands.guild_only()
    async def cartinhasliberar(self, ctx, membro: discord.Member):
        if not self._staff(ctx):
            return await ctx.send('❌ Só a equipe pode liberar envios.')
        p = await self.pool()
        await p.execute('DELETE FROM royal_cartinhas_block WHERE user_id=$1', membro.id)
        await ctx.send(f'✅ {membro.display_name} pode enviar cartinhas novamente.', allowed_mentions=discord.AllowedMentions.none())

    @commands.command(name='cartinhasquem')
    @commands.guild_only()
    async def cartinhasquem(self, ctx, id_mensagem: int):
        """Equipe: revela o remetente de uma cartinha anônima (para moderação)."""
        if not self._staff(ctx):
            return await ctx.send('❌ Só a equipe pode consultar remetentes.')
        p = await self.pool()
        r = await p.fetchrow('SELECT sender_id,recipient_id,mode,created_at FROM royal_cartinhas WHERE discord_message_id=$1', id_mensagem)
        if not r:
            return await ctx.send('Não encontrei essa cartinha.')
        await ctx.send(f"💌 Remetente: <@{r['sender_id']}> · modo {r['mode']} · {r['created_at']:%d/%m %H:%M}", allowed_mentions=discord.AllowedMentions.none())

    @commands.command(name='cartinhasdm')
    @commands.guild_only()
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def cartinhasdm(self, ctx, opcao: str = ''):
        """!cartinhasdm sim|nao — escolhe se aceita cartinhas por DM."""
        o = opcao.lower()
        if o not in ('sim', 'nao', 'não'):
            return await ctx.send('Use `!cartinhasdm sim` ou `!cartinhasdm nao`.')
        ok = o == 'sim'
        p = await self.pool()
        await p.execute('''INSERT INTO royal_cartinhas_prefs(user_id,dm_ok) VALUES($1,$2)
                           ON CONFLICT(user_id) DO UPDATE SET dm_ok=EXCLUDED.dm_ok''', ctx.author.id, ok)
        await ctx.send('💌 Pronto! ' + ('Você receberá cartinhas por DM.' if ok else 'Ninguém vai te mandar cartinhas por DM; elas só chegam no canal.'))


async def setup(bot: commands.Bot):
    await bot.add_cog(Cartinhas(bot))
