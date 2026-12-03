"""API autenticada dos presentes. O sorteio permanece exclusivamente no Discord."""
from __future__ import annotations

import logging
import re
from urllib.parse import urlsplit

import discord
from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse

from . import config, evolucao
from .tickets_bridge import modulo_tickets, ticket_de_resgate

LOG = logging.getLogger('royal.web.lucky_private')


def resposta(data, status=200):
    return JSONResponse(data,status_code=status,headers={'Cache-Control':'private, no-store','Vary':'Cookie'})


def validar_origem(request, redirect_uri):
    parsed=urlsplit(redirect_uri or '')
    allowed=f'{parsed.scheme}://{parsed.netloc}' if parsed.scheme=='https' and parsed.netloc else ''
    if not allowed or request.headers.get('origin','').rstrip('/')!=allowed:
        raise HTTPException(403,'Origem não autorizada. Confira a configuração OAuth do portal.')


def instalar(app,bot,painel):
    async def contexto(req):
        if not config.PORTAL_RESGATES_ATIVO:
            raise HTTPException(503,'Central de presentes temporariamente desabilitada.')
        uid=await painel.authenticated(req)
        guild=painel.guild()
        cog=bot.get_cog('LuckyBlockRoyal')
        if not guild or not cog or not getattr(bot,'pool',None):
            raise HTTPException(503,'Sincronização com Discord indisponível.')
        if guild.id!=painel.GUILD_ID or not guild.get_channel(config.CANAL_PAINEL):
            raise HTTPException(503,'Servidor do Lucky Block indisponível.')
        membro=guild.get_member(uid)
        if membro is None:
            try:membro=await guild.fetch_member(uid)
            except discord.HTTPException:raise HTTPException(403,'É necessário participar da Família ROYAL.') from None
        if membro.bot:raise HTTPException(403,'Conta indisponível.')
        return guild,cog,membro

    def link_ticket(guild,cog,membro,row):
        uid=membro.id
        if not row['ticket_channel_id'] or not row['receipt_message_id']:return None
        canal=guild.get_channel(row['ticket_channel_id'])
        if not canal:return None
        try:
            tickets=modulo_tickets(bot);st=tickets.ler_ticket(canal)
            if st.get('owner')!=uid or not ticket_de_resgate(canal,st):return None
            if not canal.permissions_for(membro).view_channel:return None
        except Exception:return None
        return f'https://discord.com/channels/{guild.id}/{canal.id}'

    async def meus_presentes(request:Request,filtro:str='pendentes',pagina:int=0):
        guild,cog,membro=await contexto(request)
        try:rows,mais=await evolucao.pagina_pessoal(bot.pool,guild.id,membro.id,filtro,pagina)
        except ValueError as exc:raise HTTPException(422,str(exc)) from None
        items=[]
        for r in rows:
            items.append({'id':str(r['opening_id']),'protocol':f"LB-{r['opening_id']:06d}",
                'reward':r['reward_name'] or r['reward_code'],'rarity':r['reward_rarity'] or 'unknown',
                'status':evolucao.estado(r),'claimable':r['status']=='pending',
                'created_at':r['created_at'].isoformat(),'ticket_url':link_ticket(guild,cog,membro,r)})
        return resposta({'items':items,'page':pagina,'has_more':mais})

    async def solicitar(request:Request,opening_id:int):
        validar_origem(request,painel.oauth_status().get('redirect_uri'))
        guild,cog,membro=await contexto(request)
        if not 0<opening_id<2**63:raise HTTPException(422,'Protocolo inválido.')
        row=await bot.pool.fetchrow('SELECT status FROM lucky_wins WHERE guild_id=$1 AND user_id=$2 AND opening_id=$3',guild.id,membro.id,opening_id)
        if not row:raise HTTPException(404,'Premiação não encontrada.')
        if row['status']=='delivered':raise HTTPException(409,'Premiação já entregue.')
        # Limite persistente por usuário; não é uma abertura de caixa e não altera chances.
        allowed=await bot.pool.fetchval('''INSERT INTO lucky_web_claim_limit(guild_id,user_id,last_request)
           VALUES($1,$2,NOW()) ON CONFLICT(guild_id,user_id) DO UPDATE SET last_request=NOW()
           WHERE lucky_web_claim_limit.last_request<NOW()-INTERVAL '10 seconds' RETURNING user_id''',guild.id,membro.id)
        if not allowed:raise HTTPException(429,'Aguarde alguns segundos antes de solicitar novamente.')
        await evolucao.evento(bot.pool,guild.id,'solicitacao_web',membro.id,opening_id)
        msg=await cog.resgatar_premio(guild.id,opening_id,membro.id)
        row=await bot.pool.fetchrow('SELECT status,ticket_channel_id,receipt_message_id FROM lucky_wins WHERE guild_id=$1 AND user_id=$2 AND opening_id=$3',guild.id,membro.id,opening_id)
        link=link_ticket(guild,cog,membro,row) if row else None
        # Remove links/menções Markdown da resposta textual. Apenas link validado separadamente.
        texto=re.sub(r'\[[^\]]+\]\(https://discord\.com/channels/\d+/\d+\)','',msg).strip()
        texto=re.sub(r'<#\d+>','um atendimento existente',texto).replace('`','').replace('**','')
        return resposta({'message':texto,'ticket_url':link,'ok':bool(link and msg.startswith('✅'))})

    async def lembrancas(request:Request):
        guild,cog,membro=await contexto(request)
        rows=await bot.pool.fetch('SELECT code FROM lucky_mementos WHERE guild_id=$1 AND user_id=$2',guild.id,membro.id)
        obtidos={r['code'] for r in rows}
        return resposta({'items':[{'code':c,'name':nome,'emoji':emoji,'owned':c in obtidos} for c,(nome,emoji) in config.COLECIONAVEIS_V4.items()]})

    async def guardar_lembranca(request:Request,codigo:str):
        validar_origem(request,painel.oauth_status().get('redirect_uri'))
        guild,cog,membro=await contexto(request)
        if codigo not in config.COLECIONAVEIS_V4:raise HTTPException(404,'Lembrança não encontrada.')
        await evolucao.colecionar(bot.pool,guild.id,membro.id,codigo)
        return resposta({'ok':True})

    async def usar_titulo(request:Request,codigo:str):
        validar_origem(request,painel.oauth_status().get('redirect_uri'))
        guild,cog,membro=await contexto(request)
        if codigo not in config.COLECIONAVEIS_V4:raise HTTPException(404,'Lembrança não encontrada.')
        possui=await bot.pool.fetchval('SELECT 1 FROM lucky_mementos WHERE guild_id=$1 AND user_id=$2 AND code=$3',guild.id,membro.id,codigo)
        if not possui:raise HTTPException(403,'Guarde a lembrança primeiro.')
        # A escolha é explícita, altera somente o título do próprio perfil já criado.
        profile_pool=await painel.profile_db()
        nome=config.COLECIONAVEIS_V4[codigo][0]
        ok=await profile_pool.fetchval('UPDATE royal_site_profiles SET title=$2,updated_at=NOW() WHERE user_id=$1 AND NOT suspended RETURNING user_id',membro.id,nome)
        if not ok:raise HTTPException(409,'Crie seu perfil no portal primeiro ou procure a equipe se estiver suspenso.')
        return resposta({'ok':True,'title':nome})

    for path,endpoint,method in (('/api/royal/lucky/me',meus_presentes,'GET'),('/api/royal/lucky/claim/{opening_id}',solicitar,'POST'),('/api/royal/lucky/mementos',lembrancas,'GET'),('/api/royal/lucky/mementos/{codigo}',guardar_lembranca,'POST'),('/api/royal/lucky/title/{codigo}',usar_titulo,'POST')):
        if not any(getattr(r,'path',None)==path for r in app.routes):
            app.add_api_route(path,endpoint,methods=[method],include_in_schema=False)
