"""Família Royal · Cosméticos do perfil (títulos animados, molduras e banners).

- Conjuntos exclusivos de 5 cargos: só quem TEM o cargo no Discord (consultado ao
  vivo) pode equipar, e o item some sozinho do perfil público se o cargo sair.
- Títulos de temporada liberados para todos os integrantes.
- Cosméticos não dão cargo, permissão nem vantagem: são só aparência.
"""
from __future__ import annotations

import asyncio
import logging
from urllib.parse import urlsplit

import discord
from discord.ext import commands
from fastapi import HTTPException, Request

LOG = logging.getLogger('royal.cosmeticos')

SCHEMA = '''
CREATE TABLE IF NOT EXISTS royal_cosmeticos (
 user_id BIGINT PRIMARY KEY, titulo VARCHAR(32), moldura VARCHAR(32), banner VARCHAR(32),
 updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
'''

# Conjuntos exclusivos por cargo: (id, cargo, nome do cargo, título, moldura, banner)
EXCLUSIVOS = [
    ('cgex', 1560374403051684012, 'Corregedoria Geral do Exército', 'Sentinela da Corregedoria', 'Moldura da Corregedoria', 'Banner da Corregedoria'),
    ('afex', 1560374401592070235, 'Afiliados do Exército Brasileiro', 'Aliado de Honra', 'Moldura Verde e Ouro', 'Banner dos Afiliados'),
    ('judiciario', 1564666295964926142, 'Poder Judiciário', 'Guardião da Justiça', 'Moldura de Mármore e Bronze', 'Banner do Judiciário'),
    ('influenciador', 1565443626388164790, 'Influenciador', 'Estrela em Ascensão', 'Moldura Holofote', 'Banner dos Holofotes'),
    ('booster', 1553852246104477898, 'Booster', 'Impulso Royal', 'Moldura Hiperimpulso', 'Banner Hiperimpulso'),
]
# Títulos de temporada (todos os integrantes)
TEMPORADA = [
    ('estrela-inverno', 'Estrela de Inverno'), ('coracao-royal', 'Coração da Royal'), ('guardiao-luzes', 'Guardião das Luzes'),
    ('mensageiro-natal', 'Mensageiro do Natal'), ('lenda-neve', 'Lenda da Neve'), ('encanto-imperial', 'Encanto Imperial'),
    ('aurora-dourada', 'Aurora Dourada'), ('eterno-royal', 'Eterno Royal'),
]
CARGO_DE = {k: rid for k, rid, *_ in EXCLUSIVOS}


def catalogo():
    titulos = [{'id': k, 'nome': t, 'exclusivo': True, 'cargo': cn} for k, _, cn, t, _, _ in EXCLUSIVOS]
    titulos += [{'id': k, 'nome': n, 'exclusivo': False, 'cargo': None} for k, n in TEMPORADA]
    molduras = [{'id': k, 'nome': f, 'exclusivo': True, 'cargo': cn} for k, _, cn, _, f, _ in EXCLUSIVOS]
    banners = [{'id': k, 'nome': b, 'exclusivo': True, 'cargo': cn} for k, _, cn, _, _, b in EXCLUSIVOS]
    return {'titulo': titulos, 'moldura': molduras, 'banner': banners}


def permitidos(member) -> set[str]:
    """IDs de conjuntos exclusivos liberados para o membro (cargos atuais)."""
    ids = {r.id for r in getattr(member, 'roles', [])}
    return {k for k, rid in CARGO_DE.items() if rid in ids}


def pode(item: str | None, tipo: str, liberados: set[str]) -> bool:
    if item is None:
        return True
    if tipo == 'titulo' and item in dict(TEMPORADA):
        return True
    return item in CARGO_DE and item in liberados


class RoyalCosmeticos(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self._ready = False
        self._lock = asyncio.Lock()

    async def pool(self):
        pool = getattr(self.bot, 'pool', None)
        if pool is None:
            raise HTTPException(503, 'Banco de dados indisponível.')
        if not self._ready:
            async with self._lock:
                if not self._ready:
                    await pool.execute(SCHEMA); self._ready = True
        return pool

    async def cog_load(self):
        import painel
        first = getattr(painel.app.state, 'cosmeticos_cog', None) is None
        painel.app.state.cosmeticos_cog = self
        if first:
            registrar(painel)


def registrar(painel):
    app = painel.app
    get = lambda: app.state.cosmeticos_cog

    async def membro_atual(uid: int, fresh: bool = False):
        """Cargos vêm do Discord, nunca do cliente. Para equipar, consulta a API
        (fresh); para exibir, usa o cache do gateway, que já é atualizado em tempo real."""
        g = painel.guild()
        if not g:
            raise HTTPException(503, 'Discord indisponível agora.')
        if not fresh:
            m = g.get_member(uid)
            if m:
                return m
        try:
            return await g.fetch_member(uid)
        except discord.HTTPException:
            return None

    def origem(req: Request):
        origin = req.headers.get('origin', '').rstrip('/')
        red = urlsplit(painel.oauth_status()['redirect_uri'])
        if red.scheme != 'https' or origin != f'{red.scheme}://{red.netloc}':
            raise HTTPException(403, 'Origem não autorizada.')

    @app.get('/api/cosmeticos')
    async def meus(req: Request):
        uid = await painel.authenticated(req)
        m = await membro_atual(uid)
        if not m:
            raise HTTPException(403, 'É necessário estar no servidor da Família Royal.')
        lib = permitidos(m)
        p = await get().pool()
        row = await p.fetchrow('SELECT titulo,moldura,banner FROM royal_cosmeticos WHERE user_id=$1', uid)
        cat = catalogo()
        for tipo, itens in cat.items():
            for it in itens:
                it['disponivel'] = pode(it['id'], tipo, lib)
        eq = dict(row) if row else {'titulo': None, 'moldura': None, 'banner': None}
        # equipado mas o cargo saiu: aparece como não equipado
        eq = {t: (v if pode(v, t, lib) else None) for t, v in eq.items()}
        return {'catalogo': cat, 'equipado': eq}

    @app.put('/api/cosmeticos')
    async def equipar(req: Request):
        uid = await painel.authenticated(req)
        origem(req)
        try:
            d = await req.json()
        except Exception:
            raise HTTPException(400, 'JSON inválido.')
        if not isinstance(d, dict):
            raise HTTPException(400, 'Formato inválido.')
        m = await membro_atual(uid, fresh=True)
        if not m:
            raise HTTPException(403, 'É necessário estar no servidor da Família Royal.')
        lib = permitidos(m)
        novo = {}
        for tipo in ('titulo', 'moldura', 'banner'):
            v = d.get(tipo)
            if v is not None and not isinstance(v, str):
                raise HTTPException(422, 'Cosmético inválido.')
            if not pode(v, tipo, lib):
                raise HTTPException(403, 'Esse item é exclusivo de um cargo que você não tem.')
            novo[tipo] = v
        p = await get().pool()
        await p.execute('''INSERT INTO royal_cosmeticos(user_id,titulo,moldura,banner) VALUES($1,$2,$3,$4)
                           ON CONFLICT (user_id) DO UPDATE SET titulo=EXCLUDED.titulo, moldura=EXCLUDED.moldura,
                           banner=EXCLUDED.banner, updated_at=now()''', uid, novo['titulo'], novo['moldura'], novo['banner'])
        return {'ok': True, 'equipado': novo}

    @app.get('/api/cosmeticos/de/{uid}')
    async def de(uid: int, req: Request):
        """Cosméticos que aparecem no perfil público (validados agora)."""
        vazio = {'titulo': None, 'moldura': None, 'banner': None}
        p = await get().pool()
        row = await p.fetchrow('SELECT titulo,moldura,banner FROM royal_cosmeticos WHERE user_id=$1', uid)
        if not row:
            return vazio
        viewer = await painel.authenticated(req, require=False)
        if viewer != uid and await p.fetchval('SELECT to_regclass($1) IS NOT NULL', 'royal_site_profiles'):
            try:
                priv = await p.fetchrow('SELECT is_public, suspended FROM royal_site_profiles WHERE user_id=$1', uid)
            except Exception:  # esquema antigo sem colunas de privacidade
                priv = None
            if priv and (not priv['is_public'] or priv['suspended']):
                return vazio
        m = await membro_atual(uid)
        if not m:
            return vazio
        lib = permitidos(m)
        return {t: (v if pode(v, t, lib) else None) for t, v in dict(row).items()}


async def setup(bot):
    await bot.add_cog(RoyalCosmeticos(bot))
