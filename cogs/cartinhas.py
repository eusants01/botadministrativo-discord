"""Família Royal · Cartinhas de Natal.

O usuário monta a cartinha no site (aba Cartões) e escolhe:
  • postar no canal de cartinhas do servidor (opcionalmente marcando alguém), ou
  • mandar direto na DM de um integrante da Família.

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
import re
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
'''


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
    w, h = img.size
    if w < 200 or h < 200 or w > MAX_DIM or h > MAX_DIM:
        raise HTTPException(422, 'Dimensões da imagem fora do permitido.')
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
            usadas = await p.fetchval("SELECT COUNT(*) FROM royal_cartinhas WHERE sender_id=$1 AND status='ok' AND created_at>now()-interval '1 hour'", m.id)
            return {'canal': bool(canal), 'canal_nome': canal.name if canal else None,
                    'receber_dm': True if dm_ok is None else bool(dm_ok), 'bloqueado': bool(bloq),
                    'restantes_hora': max(0, MAX_PER_HOUR - int(usadas)),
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
            rows = await p.fetch('''SELECT id,recipient_id,mode,anonymous,status,created_at FROM royal_cartinhas
                                    WHERE sender_id=$1 ORDER BY id DESC LIMIT 8''', m.id)
            g = guild()
            def nome(i):
                x = g.get_member(i) if (g and i) else None
                return x.display_name if x else None
            return {'cartinhas': [{'id': r['id'], 'modo': r['mode'], 'anonima': r['anonymous'],
                                   'status': r['status'], 'para': nome(r['recipient_id']),
                                   'quando': r['created_at'].isoformat()} for r in rows]}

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
        if modo not in ('canal', 'dm'):
            raise HTTPException(422, 'Escolha onde enviar: canal ou DM.')
        msg = limpar(data.get('mensagem', ''), MAX_MSG, multilinha=True)
        if len(msg) < 2:
            raise HTTPException(422, 'Escreva a mensagem da cartinha.')
        anon = data.get('anonima') is True
        assinatura = limpar(data.get('assinatura', ''), MAX_NAME) or remetente.display_name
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
        if modo == 'dm' and dest is None:
            raise HTTPException(422, 'Escolha quem vai receber a cartinha.')

        p = await self.pool()
        if await p.fetchval('SELECT 1 FROM royal_cartinhas_block WHERE user_id=$1', remetente.id):
            raise HTTPException(403, 'Seu envio de cartinhas está suspenso pela equipe.')
        if modo == 'dm' and dest.id != remetente.id:
            if await p.fetchval('SELECT 1 FROM royal_cartinhas_prefs WHERE user_id=$1 AND dm_ok=FALSE', dest.id):
                raise HTTPException(403, f'{dest.display_name} prefere não receber cartinhas por DM. Poste no canal marcando a pessoa.')

        canal = None
        if modo == 'canal':
            canal = await self.canal()
            if canal is None:
                raise HTTPException(503, 'O canal de cartinhas ainda não foi configurado. Avise a equipe (!cartinhascanal).')
            me = g.me
            perms = canal.permissions_for(me)
            if not (perms.view_channel and perms.send_messages and perms.embed_links and perms.attach_files):
                raise HTTPException(503, 'O bot não tem permissão de enviar imagens no canal de cartinhas.')

        async with self._lock(remetente.id):
            hora = await p.fetchval("SELECT COUNT(*) FROM royal_cartinhas WHERE sender_id=$1 AND status='ok' AND created_at>now()-interval '1 hour'", remetente.id)
            dia = await p.fetchval("SELECT COUNT(*) FROM royal_cartinhas WHERE sender_id=$1 AND status='ok' AND created_at>now()-interval '1 day'", remetente.id)
            if hora >= MAX_PER_HOUR or dia >= MAX_PER_DAY:
                raise HTTPException(429, 'Você já enviou muitas cartinhas por agora. Tente de novo mais tarde.')
            if dest and dest.id != remetente.id:
                mesmo = await p.fetchval("SELECT COUNT(*) FROM royal_cartinhas WHERE sender_id=$1 AND recipient_id=$2 AND status='ok' AND created_at>now()-interval '1 day'", remetente.id, dest.id)
                if mesmo >= MAX_TO_SAME_PER_DAY:
                    raise HTTPException(429, 'Já são três cartinhas para essa pessoa hoje. Que carinho! Continue amanhã.')
            if await p.fetchval("SELECT 1 FROM royal_cartinhas WHERE sender_id=$1 AND image_hash=$2 AND created_at>now()-interval '2 minutes'", remetente.id, digest):
                raise HTTPException(429, 'Essa cartinha acabou de ser enviada.')

            arquivo = discord.File(io.BytesIO(img), filename=f'cartinha-royal.{ext}', description=neutralizar(msg)[:1000])
            quem = 'Alguém especial' if anon else remetente.mention
            remetente_linha = '`anônimo(a)`' if anon else quem
            if modo == 'dm' and dest is not None:
                texto = (
                    f'> {EMOJI_NATAL} **Correio Natalino • Família ROYAL**\n'
                    f'> ❤️ {dest.mention}, chegou uma cartinha especial para você.\n'
                    f'> - Remetente: {remetente_linha}\n'
                    f'> - Entrega: `mensagem direta`\n'
                    f'> - Abra a imagem abaixo e aproveite o carinho recebido.\n\n'
                    f'`Desejamos um Natal leve, bonito e cheio de bons momentos.`'
                )
            elif dest is not None:
                texto = (
                    f'> {EMOJI_NATAL} **Correio Natalino • Família ROYAL**\n'
                    f'> 💌 {dest.mention}, uma cartinha acabou de chegar para você.\n'
                    f'> - Remetente: {remetente_linha}\n'
                    f'> - Entrega: `canal de cartinhas`\n'
                    f'> - Veja a imagem abaixo e guarde esse momento com carinho.\n\n'
                    f'`Que a magia do Natal continue viva na nossa Família.`'
                )
            else:
                texto = (
                    f'> {EMOJI_NATAL} **Correio Natalino • Família ROYAL**\n'
                    f'> 🎄 Uma nova cartinha foi enviada para a nossa casa.\n'
                    f'> - Remetente: {remetente_linha}\n'
                    f'> - Entrega: `canal de cartinhas`\n'
                    f'> - Aproveitem a mensagem e espalhem carinho pela Família.\n\n'
                    f'`Natal é tempo de união, cuidado e presença.`'
                )
            status, mid = 'ok', None
            try:
                if modo == 'canal':
                    permitidos = discord.AllowedMentions(everyone=False, roles=False, replied_user=False,
                                                         users=[dest] if dest else False)
                    enviada = await canal.send(content=texto, file=arquivo, allowed_mentions=permitidos)
                    mid = enviada.id
                else:
                    enviada = await dest.send(content=texto, file=arquivo, allowed_mentions=discord.AllowedMentions.none())
                    mid = enviada.id
            except discord.Forbidden:
                status = 'falhou'
                await self._log(p, remetente, dest, modo, anon, msg, digest, status, None)
                raise HTTPException(409, 'Não consegui entregar: a pessoa fechou as mensagens diretas do servidor. Poste no canal marcando ela.' if modo == 'dm' else 'O bot não pode escrever nesse canal.')
            except discord.HTTPException as e:
                LOG.warning('Falha ao enviar cartinha: %s', e)
                await self._log(p, remetente, dest, modo, anon, msg, digest, 'falhou', None)
                raise HTTPException(502, 'O Discord recusou o envio agora. Tente novamente em instantes.')
            await self._log(p, remetente, dest, modo, anon, msg, digest, status, mid)
        return {'ok': True, 'modo': modo, 'canal': canal.name if canal else None,
                'para': dest.display_name if dest else None, 'anonima': anon,
                'link': enviada.jump_url if modo == 'canal' else None}

    async def _log(self, p, remetente, dest, modo, anon, msg, digest, status, mid):
        try:
            await p.execute('''INSERT INTO royal_cartinhas(sender_id,recipient_id,mode,anonymous,message,image_hash,status,discord_message_id)
                               VALUES($1,$2,$3,$4,$5,$6,$7,$8)''', remetente.id, dest.id if dest else None, modo, anon, msg[:700], digest, status, mid)
        except Exception:
            LOG.exception('Falha registrando cartinha')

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
