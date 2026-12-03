"""Correio Natalino Royal — API do portal e entregas Discord persistentes."""
from __future__ import annotations

import asyncio
import io
import logging
import os
import re
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit

import discord
from discord.ext import commands, tasks
from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse, Response
from PIL import Image, ImageDraw, ImageFont, ImageOps

# ================= CONFIGURAÇÃO =================
CANAL_CARTINHAS = 1554189668319502426  # ID do canal de cartinhas (ou variável no Railway)
CANAL_LOGS_CARTINHAS = 0  # canal privado da equipe, opcional
PERMITIR_ENVIO_DM = True
PERMITIR_ENVIO_PUBLICO = True
PERMITIR_ANONIMO = True
PERMITIR_AGENDAMENTO = True
LIMITE_CARTAS_DIARIAS = 5
COOLDOWN_ENVIO_SEGUNDOS = 60
MAX_CARACTERES_MENSAGEM = 180
PUBLIC_URL = 'https://botadministrativo-discord-production.up.railway.app'
BASE = Path(__file__).resolve().parents[1]
ART = BASE / 'assets' / 'royal-studio-art'
LOG = logging.getLogger('royal.cartinhas')
TEMPLATES = {'neve', 'royal', 'foto', 'bruna'}
POST_BANNERS = {'carta', 'neve', 'arvore'}
POST_ART = BASE / 'assets' / 'royal-wonder'
STICKERS = {'estrela', 'presente', 'coracao', 'floquinho', 'nenhum'}
SCHEMA = '''
CREATE TABLE IF NOT EXISTS royal_mail_preferences(
 guild_id BIGINT NOT NULL, user_id BIGINT NOT NULL,
 receive_cards BOOLEAN NOT NULL DEFAULT TRUE,
 receive_anonymous BOOLEAN NOT NULL DEFAULT TRUE,
 PRIMARY KEY(guild_id,user_id));
CREATE TABLE IF NOT EXISTS royal_mail_cards(
 id BIGSERIAL PRIMARY KEY, guild_id BIGINT NOT NULL, sender_id BIGINT NOT NULL,
 recipient_id BIGINT NOT NULL, request_id UUID NOT NULL,
 sender_name TEXT NOT NULL, recipient_name TEXT NOT NULL, message TEXT NOT NULL,
 template TEXT NOT NULL, sticker TEXT NOT NULL, anonymous BOOLEAN NOT NULL,
 image BYTEA NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
 deliver_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
 channel_status TEXT NOT NULL, dm_status TEXT NOT NULL,
 channel_message_id BIGINT, dm_message_id BIGINT,
 channel_attempt_at TIMESTAMPTZ, dm_attempt_at TIMESTAMPTZ,
 seen_at TIMESTAMPTZ, UNIQUE(guild_id,sender_id,request_id));
ALTER TABLE royal_mail_cards ADD COLUMN IF NOT EXISTS post_banner TEXT NOT NULL DEFAULT 'carta';
CREATE INDEX IF NOT EXISTS royal_mail_due ON royal_mail_cards(guild_id,deliver_at,id)
 WHERE channel_status='pending' OR dm_status='pending';
CREATE INDEX IF NOT EXISTS royal_mail_sender ON royal_mail_cards(guild_id,sender_id,created_at DESC);
CREATE INDEX IF NOT EXISTS royal_mail_recipient ON royal_mail_cards(guild_id,recipient_id,deliver_at DESC);
'''


def env_id(name, default):
    try:
        return int(os.getenv(name, str(default)))
    except ValueError:
        return 0


def now():
    return datetime.now(timezone.utc)


def clean_text(value, limit):
    if not isinstance(value, str):
        raise HTTPException(422, 'Texto inválido.')
    value = ' '.join(value.split())
    if not value or len(value) > limit or any(ord(c)<32 for c in value):
        raise HTTPException(422, f'Informe um texto de até {limit} caracteres.')
    return value


def font(size, bold=False):
    options = ['DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf',
               'LiberationSans-Bold.ttf' if bold else 'LiberationSans-Regular.ttf',
               '/usr/share/fonts/truetype/dejavu/' + ('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')]
    for path in options:
        try: return ImageFont.truetype(path, size)
        except OSError: pass
    return ImageFont.load_default(size=size)


def wrap(draw, text, f, max_width):
    # Quebra inclusive palavras longas; não corta a mensagem silenciosamente.
    lines, line = [], ''
    for word in text.split():
        candidate = f'{line} {word}'.strip()
        if draw.textlength(candidate, font=f) <= max_width:
            line = candidate; continue
        if line: lines.append(line); line = ''
        for ch in word:
            if line and draw.textlength(line+ch, font=f) > max_width:
                lines.append(line); line = ch
            else: line += ch
    if line: lines.append(line)
    return lines


def render_card(data):
    """Renderização no servidor: a assinatura não pode ser falsificada pelo navegador."""
    w,h = 1080,630
    palette = {'neve':('#e9f1f4','#183e50','#397d86'), 'royal':('#651f35','#fff2df','#efc67d'),
               'foto':('#202d31','#fff2df','#ecbe79'), 'bruna':('#562539','#fff2df','#ecbe79')}
    bg, ink, accent = palette[data['template']]
    im = Image.new('RGB',(w,h),bg)
    art = POST_ART / {'neve':'feature-tree.webp','royal':'village.webp','foto':'family.webp','bruna':'mail.webp'}[data['template']]
    if art.is_file():
        with Image.open(art) as src:
            photo = ImageOps.fit(src.convert('RGB'),(430,h),centering=(.52,.5))
        im.paste(photo,(650,0))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((22,22,1057,607),radius=27,outline=accent,width=3)
    d.line((58,88,602,88),fill=accent,width=2)
    d.text((58,54),'CORREIO NATALINO  /  ROYAL',font=font(21,True),fill=accent)
    recipient = data['recipient_name']
    recipient_lines = wrap(d,'Para '+recipient+',',font(30,True),540)
    for i,line in enumerate(recipient_lines[:2]): d.text((58,112+i*37),line,font=font(30,True),fill=ink)
    d.text((58,194),'Feliz Natal!',font=font(65,True),fill=ink)
    for size in (31,28,25,22):
        f=font(size); lines=wrap(d,data['message'],f,540)
        if len(lines)*(size+8)<=215: break
    y=286
    for line in lines:
        d.text((60,y),line,font=f,fill=ink); y+=size+8
    sign='De alguém especial' if data['anonymous'] else data['sender_name']
    for i,line in enumerate(wrap(d,'Com carinho, '+sign,font(24,True),540)[:2]):
        d.text((60,515+i*29),line,font=font(24,True),fill=accent)
    # Adesivos vetoriais sem pixel art.
    cx,cy=1000,76
    if data['sticker']=='coracao':
        d.ellipse((cx-25,cy-20,cx,cy+5),fill=accent);d.ellipse((cx,cy-20,cx+25,cy+5),fill=accent)
        d.polygon([(cx-24,cy-3),(cx+24,cy-3),(cx,cy+25)],fill=accent)
    elif data['sticker']=='presente':
        d.rounded_rectangle((cx-25,cy-15,cx+25,cy+26),radius=5,fill='#ba4257',outline=accent,width=3)
        d.line((cx,cy-15,cx,cy+26),fill=accent,width=6);d.line((cx-26,cy-3,cx+26,cy-3),fill=accent,width=5)
    elif data['sticker']=='floquinho':
        d.ellipse((cx-23,cy-23,cx+23,cy+23),fill='#fff4e5',outline=accent,width=3)
        d.ellipse((cx-10,cy-6,cx-5,cy-1),fill='#243a40');d.ellipse((cx+5,cy-6,cx+10,cy-1),fill='#243a40')
        d.arc((cx-11,cy-4,cx+11,cy+14),0,180,fill='#243a40',width=2)
    elif data['sticker']=='estrela':
        import math
        pts=[(cx+math.cos(-math.pi/2+i*math.pi/5)*(28 if i%2==0 else 12),cy+math.sin(-math.pi/2+i*math.pi/5)*(28 if i%2==0 else 12)) for i in range(10)]
        d.polygon(pts,fill=accent)
    out=io.BytesIO();im.save(out,'PNG',optimize=True);return out.getvalue()


class Correio(commands.Cog):
    def __init__(self, bot, guild_id, auth, get_pool):
        self.bot,self.guild_id,self.auth,self.get_pool=bot,guild_id,auth,get_pool
        self.ready=False;self.schema_lock=asyncio.Lock();self.preview_slots=asyncio.Semaphore(2)
        self.preview_last={}

    async def cog_load(self):
        self.deliver_loop.start()

    def cog_unload(self):
        self.deliver_loop.cancel()

    async def db(self):
        p=await self.get_pool()
        if not self.ready:
            async with self.schema_lock:
                if not self.ready:
                    await p.execute(SCHEMA);self.ready=True
        return p

    def guild(self):
        g=self.bot.get_guild(self.guild_id)
        if not g or not self.bot.is_ready(): raise HTTPException(503,'Discord temporariamente indisponível.')
        return g

    async def member(self, uid):
        g=self.guild();m=g.get_member(uid)
        if not m:
            try: m=await g.fetch_member(uid)
            except discord.NotFound: raise HTTPException(404,'Membro não encontrado.') from None
            except discord.HTTPException: raise HTTPException(503,'Discord temporariamente indisponível.') from None
        if m.bot: raise HTTPException(422,'Selecione um membro, não um bot.')
        return m

    async def current(self, req):
        uid=await self.auth(req)
        return await self.member(uid)

    async def body(self, req):
        # Proteção CSRF, não aceita envio via sites externos.
        origin=req.headers.get('origin','').rstrip('/')
        allowed=os.getenv('ROYAL_MAIL_PUBLIC_URL',PUBLIC_URL).rstrip('/')
        if origin!=allowed or urlsplit(origin).scheme!='https':
            raise HTTPException(403,'Origem de envio não autorizada.')
        if not req.headers.get('content-type','').lower().startswith('application/json'):
            raise HTTPException(415,'Envie JSON.')
        raw=bytearray()
        async for chunk in req.stream():
            raw.extend(chunk)
            if len(raw)>8192: raise HTTPException(413,'Solicitação muito grande.')
        import json
        try: data=json.loads(raw)
        except (ValueError,UnicodeError): raise HTTPException(400,'JSON inválido.') from None
        if not isinstance(data,dict): raise HTTPException(422,'Dados inválidos.')
        return data

    async def payload(self, sender, data):
        rid=data.get('recipient_id')
        if not isinstance(rid,str) or not re.fullmatch(r'[0-9]{15,20}',rid) or int(rid)>=2**63:
            raise HTTPException(422,'Escolha um destinatário da lista.')
        recipient=await self.member(int(rid))
        if recipient.id==sender.id: raise HTTPException(422,'Escolha outro membro.')
        template,sticker=data.get('template'),data.get('sticker')
        if not isinstance(template,str) or not isinstance(sticker,str) or template not in TEMPLATES or sticker not in STICKERS: raise HTTPException(422,'Modelo inválido.')
        anon=data.get('anonymous',False)
        if not isinstance(anon,bool) or (anon and not PERMITIR_ANONIMO): raise HTTPException(422,'Envio anônimo indisponível.')
        return {'recipient_id':recipient.id,'recipient_name':recipient.display_name[:28], 'sender_name':sender.display_name[:28],
                'message':clean_text(data.get('message'),MAX_CARACTERES_MENSAGEM), 'template':template,'sticker':sticker,'anonymous':anon}

    async def preferences(self,p,uid):
        r=await p.fetchrow('SELECT receive_cards,receive_anonymous FROM royal_mail_preferences WHERE guild_id=$1 AND user_id=$2',self.guild_id,uid)
        return dict(r) if r else {'receive_cards':True,'receive_anonymous':True}

    async def check_recipient(self,p,uid,anon):
        pref=await self.preferences(p,uid)
        if not pref['receive_cards'] or (anon and not pref['receive_anonymous']): raise HTTPException(403,'O destinatário não aceita este tipo de cartinha.')

    def channel(self,kind='public'):
        cid=env_id('CANAL_CARTINHAS',CANAL_CARTINHAS) if kind=='public' else env_id('CANAL_LOGS_CARTINHAS',CANAL_LOGS_CARTINHAS)
        g=self.bot.get_guild(self.guild_id)
        c=g.get_channel(cid) if g and cid else None
        return c if isinstance(c,discord.TextChannel) else None

    async def api_members(self,request:Request,q:str=''):
        m=await self.current(request);g=self.guild();q=q.strip().casefold()[:64]
        if not q:return {'members':[],'sender_name':m.display_name[:28],'public_enabled':bool(PERMITIR_ENVIO_PUBLICO and self.channel()),'dm_enabled':PERMITIR_ENVIO_DM,'anonymous_enabled':PERMITIR_ANONIMO,'schedule_enabled':PERMITIR_AGENDAMENTO}
        matched=sorted((x for x in g.members if not x.bot and x.id!=m.id and (q in x.display_name.casefold() or q in x.name.casefold())),key=lambda x:x.display_name.casefold())[:25]
        return {'members':[{'id':str(x.id),'name':x.display_name,'username':x.name} for x in matched]}

    async def api_preview(self,request:Request):
        m=await self.current(request);data=await self.body(request)
        t=asyncio.get_running_loop().time()
        if t-self.preview_last.get(m.id,-100)<1:raise HTTPException(429,'Aguarde antes de gerar outra prévia.')
        self.preview_last={k:v for k,v in self.preview_last.items() if t-v<60};self.preview_last[m.id]=t
        info=await self.payload(m,data)
        async with self.preview_slots: png=await asyncio.to_thread(render_card,info)
        return Response(png,media_type='image/png',headers={'Cache-Control':'no-store'})

    async def api_send(self,request:Request):
        sender=await self.current(request);d=await self.body(request);info=await self.payload(sender,d)
        post_banner=d.get('post_banner','carta')
        if not isinstance(post_banner,str) or post_banner not in POST_BANNERS: raise HTTPException(422,'Banner inválido.')
        mode=d.get('mode');public=mode in ('channel','both');dm=mode in ('dm','both')
        if not(public or dm):raise HTTPException(422,'Escolha a entrega.')
        if public and (not PERMITIR_ENVIO_PUBLICO or not self.channel()):raise HTTPException(503,'Canal de cartinhas ainda não configurado.')
        if public and d.get('confirm_public') is not True:raise HTTPException(422,'Confirme a publicação visível no servidor.')
        if dm and not PERMITIR_ENVIO_DM:raise HTTPException(403,'Entrega por DM desativada.')
        try: request_id=uuid.UUID(str(d.get('request_id')))
        except (ValueError,TypeError):raise HTTPException(422,'Identificador de envio inválido.') from None
        deliver=now();schedule=d.get('deliver_at')
        if schedule:
            if not PERMITIR_AGENDAMENTO:raise HTTPException(403,'Agendamento desativado.')
            try: deliver=datetime.fromisoformat(schedule.replace('Z','+00:00')).astimezone(timezone.utc) if isinstance(schedule,str) and re.search(r'(Z|[+-]\d\d:\d\d)$',schedule) else None
            except ValueError:deliver=None
            if deliver is None or not now()+timedelta(seconds=30)<=deliver<=now()+timedelta(days=30):raise HTTPException(422,'Agende entre 30 segundos e 30 dias.')
        p=await self.db()
        existing=await p.fetchval('SELECT id FROM royal_mail_cards WHERE guild_id=$1 AND sender_id=$2 AND request_id=$3',self.guild_id,sender.id,request_id)
        if existing:return {'id':str(existing),'queued':True}
        await self.check_recipient(p,info['recipient_id'],info['anonymous'])
        async with self.preview_slots: png=await asyncio.to_thread(render_card,info)
        async with p.acquire() as con:
            async with con.transaction():
                await con.execute('SELECT pg_advisory_xact_lock($1::bigint)',sender.id)
                existing=await con.fetchval('SELECT id FROM royal_mail_cards WHERE guild_id=$1 AND sender_id=$2 AND request_id=$3',self.guild_id,sender.id,request_id)
                if existing:return {'id':str(existing),'queued':True}
                limit=await con.fetchrow('''SELECT COUNT(*) FILTER(WHERE created_at>NOW()-INTERVAL '24 hours') AS total,
                    MAX(created_at) AS last FROM royal_mail_cards WHERE guild_id=$1 AND sender_id=$2''',self.guild_id,sender.id)
                if limit['total']>=LIMITE_CARTAS_DIARIAS:raise HTTPException(429,'Limite de cartinhas das últimas 24 horas atingido.')
                if limit['last'] and (now()-limit['last']).total_seconds()<COOLDOWN_ENVIO_SEGUNDOS:raise HTTPException(429,'Aguarde um minuto entre envios.')
                await self.check_recipient(con,info['recipient_id'],info['anonymous'])
                cid=await con.fetchval('''INSERT INTO royal_mail_cards(guild_id,sender_id,recipient_id,request_id,sender_name,recipient_name,message,template,sticker,anonymous,image,deliver_at,channel_status,dm_status,post_banner)
                  VALUES($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12,$13,$14,$15) RETURNING id''',self.guild_id,sender.id,info['recipient_id'],request_id,info['sender_name'],info['recipient_name'],info['message'],info['template'],info['sticker'],info['anonymous'],png,deliver,'pending' if public else 'disabled','pending' if dm else 'disabled',post_banner)
        LOG.info('Cartinha %s registrada; remetente=%s destinatário=%s',cid,sender.id,info['recipient_id'])
        return {'id':str(cid),'queued':True}

    async def api_inbox(self,request:Request):
        m=await self.current(request);p=await self.db()
        rows=await p.fetch('''SELECT id,sender_id,recipient_id,sender_name,recipient_name,anonymous,message,deliver_at,channel_status,dm_status,seen_at
          FROM royal_mail_cards WHERE guild_id=$1 AND (sender_id=$2 OR (recipient_id=$2 AND deliver_at<=NOW() AND (channel_status IN ('delivered','failed','blocked','unknown') OR dm_status IN ('delivered','failed','blocked','unknown')))) ORDER BY id DESC LIMIT 80''',self.guild_id,m.id)
        result=[]
        for r in rows:
            sent=r['sender_id']==m.id
            if not sent and r['deliver_at']>now():continue
            result.append({'id':str(r['id']),'sent':sent,'sender':'Alguém especial' if r['anonymous'] and not sent else r['sender_name'],'recipient':r['recipient_name'], 'sender_id':str(r['sender_id']) if not r['anonymous'] and not sent else None,'message':r['message'],'deliver_at':r['deliver_at'].isoformat(),'channel_status':r['channel_status'],'dm_status':r['dm_status'],'seen':bool(r['seen_at'])})
        return {'cards':result,'preferences':await self.preferences(p,m.id)}

    async def api_image(self,request:Request,card_id:int):
        m=await self.current(request);p=await self.db();r=await p.fetchrow('''SELECT image FROM royal_mail_cards WHERE guild_id=$1 AND id=$2 AND (sender_id=$3 OR (recipient_id=$3 AND deliver_at<=NOW() AND (channel_status IN ('delivered','failed','blocked','unknown') OR dm_status IN ('delivered','failed','blocked','unknown'))))''',self.guild_id,card_id,m.id)
        if not r:raise HTTPException(404,'Cartinha não encontrada.')
        return Response(bytes(r['image']),media_type='image/png',headers={'Cache-Control':'private, no-store','X-Content-Type-Options':'nosniff'})

    async def api_seen(self,request:Request,card_id:int):
        m=await self.current(request);await self.body(request);p=await self.db()
        await p.execute('UPDATE royal_mail_cards SET seen_at=NOW() WHERE guild_id=$1 AND id=$2 AND recipient_id=$3 AND deliver_at<=NOW()',self.guild_id,card_id,m.id)
        return {'ok':True}

    async def api_preferences(self,request:Request):
        m=await self.current(request);d=await self.body(request)
        if any(not isinstance(d.get(k),bool) for k in ('receive_cards','receive_anonymous')):raise HTTPException(422,'Preferência inválida.')
        p=await self.db();await p.execute('''INSERT INTO royal_mail_preferences VALUES($1,$2,$3,$4) ON CONFLICT(guild_id,user_id) DO UPDATE SET receive_cards=$3,receive_anonymous=$4''',self.guild_id,m.id,d['receive_cards'],d['receive_anonymous'])
        return {'ok':True}

    async def deliver(self,p,row,kind):
        status_col=f'{kind}_status';attempt_col=f'{kind}_attempt_at';id_col=f'{kind}_message_id'
        # Os nomes de colunas são internos (channel/dm), nunca vindos da requisição.
        claimed=await p.fetchval(f'''UPDATE royal_mail_cards SET {status_col}='sending',{attempt_col}=NOW() WHERE id=$1 AND guild_id=$2 AND {status_col}='pending' AND deliver_at<=NOW() RETURNING id''',row['id'],self.guild_id)
        if not claimed:return
        status='failed';message_id=None
        try:
            try:
                await self.check_recipient(p,row['recipient_id'],row['anonymous'])
            except HTTPException:
                await p.execute(f"UPDATE royal_mail_cards SET {status_col}='suppressed' WHERE id=$1 AND guild_id=$2",row['id'],self.guild_id)
                return
            await self.member(row['sender_id']);recipient=await self.member(row['recipient_id'])
            dest=self.channel() if kind=='channel' else recipient
            if dest is None:raise HTTPException(503,'Canal indisponível.')
            if (kind=='channel' and not PERMITIR_ENVIO_PUBLICO) or (kind=='dm' and not PERMITIR_ENVIO_DM):raise HTTPException(403,'Entrega desativada.')
            sender='Alguém especial' if row['anonymous'] else discord.utils.escape_mentions(discord.utils.escape_markdown(row['sender_name']))
            name=discord.utils.escape_mentions(discord.utils.escape_markdown(row['recipient_name']))
            view=discord.ui.LayoutView(timeout=None)
            container=discord.ui.Container(accent_colour=discord.Colour.from_rgb(139,30,45))
            container.add_item(discord.ui.TextDisplay('## 💌・UMA CARTINHA CHEGOU!\n> `🎄` **Para:** '+name+'\n> `✉️` **De:** '+sender+'\n\nUma entrega do Correio Natalino ROYAL.'))
            banner_key = row['post_banner'] if row['post_banner'] in POST_BANNERS else 'carta'
            if kind == 'dm' and banner_key == 'neve':
                banner_key = 'carta'  # a arte 'neve' menciona postagem no canal
            banner = POST_ART / ('post-' + banner_key + '.png')
            files = [discord.File(io.BytesIO(row['image']),filename='cartinha.png')]
            gallery=discord.ui.MediaGallery()
            if banner.is_file():
                gallery.add_item(media='attachment://entrega.png',description='Correio Natalino Royal')
                files.append(discord.File(banner,filename='entrega.png'))
            gallery.add_item(media='attachment://cartinha.png',description='Cartão natalino ROYAL');container.add_item(gallery)
            actions=discord.ui.ActionRow();actions.add_item(discord.ui.Button(label='Criar cartinha',style=discord.ButtonStyle.link,url=os.getenv('ROYAL_MAIL_PUBLIC_URL',PUBLIC_URL).rstrip('/')+'/#cartoes'));container.add_item(actions);view.add_item(container)
            msg=await asyncio.wait_for(dest.send(view=view,files=files,allowed_mentions=discord.AllowedMentions.none()),timeout=30)
            status='delivered';message_id=msg.id
        except asyncio.TimeoutError:status='unknown'
        except discord.Forbidden:status='blocked'
        except HTTPException:status='blocked'
        except discord.HTTPException:LOG.exception('Discord recusou entrega %s/%s',row['id'],kind)
        except Exception:LOG.exception('Falha de entrega %s/%s',row['id'],kind)
        await p.execute(f'UPDATE royal_mail_cards SET {status_col}=$2,{id_col}=$3 WHERE id=$1 AND guild_id=$4',row['id'],status,message_id,self.guild_id)
        logs=self.channel('logs')
        if logs and logs!=self.channel() and not logs.permissions_for(logs.guild.default_role).view_channel:
            try:await logs.send(f'📮 Cartinha `CR-{row["id"]:06d}` • {kind}: **{status}**\nRemetente: `{row["sender_id"]}` • Destinatário: `{row["recipient_id"]}`',allowed_mentions=discord.AllowedMentions.none())
            except discord.HTTPException:LOG.warning('Não foi possível publicar log da cartinha %s',row['id'])

    @tasks.loop(seconds=5)
    async def deliver_loop(self):
        try:
            p=await self.db()
            # Não reenvia automaticamente uma entrega de resultado incerto após reinício.
            for kind in ('channel','dm'):
                await p.execute(f'''UPDATE royal_mail_cards SET {kind}_status='unknown' WHERE guild_id=$1 AND {kind}_status='sending' AND {kind}_attempt_at<NOW()-INTERVAL '10 minutes' ''',self.guild_id)
            rows=await p.fetch('''SELECT * FROM royal_mail_cards WHERE guild_id=$1 AND deliver_at<=NOW() AND (channel_status='pending' OR dm_status='pending') ORDER BY id LIMIT 5''',self.guild_id)
            for row in rows:
                for kind in ('channel','dm'):
                    if row[f'{kind}_status']=='pending':await self.deliver(p,row,kind)
        except asyncio.CancelledError:raise
        except Exception:LOG.exception('Falha na fila do Correio Natalino')

    @deliver_loop.before_loop
    async def before_delivery(self):await self.bot.wait_until_ready()


async def setup(bot):
    from painel import app, GUILD_ID, authenticated, profile_db
    cog=Correio(bot,GUILD_ID,authenticated,profile_db)
    routes=[('/api/royal/mail/members',cog.api_members,['GET']),('/api/royal/mail/preview',cog.api_preview,['POST']),('/api/royal/mail/send',cog.api_send,['POST']),('/api/royal/mail/inbox',cog.api_inbox,['GET']),('/api/royal/mail/image/{card_id}',cog.api_image,['GET']),('/api/royal/mail/seen/{card_id}',cog.api_seen,['POST']),('/api/royal/mail/preferences',cog.api_preferences,['POST'])]
    await bot.add_cog(cog)
    for path,handler,methods in routes:
        if not any(getattr(r,'path',None)==path for r in app.routes):app.add_api_route(path,handler,methods=methods,include_in_schema=False)
    LOG.info('Correio Natalino Royal integrado ao portal')
