"""Família Royal · Meu quarto Royal (Fase E).

Cada integrante monta um quarto isométrico 6×6 com móveis em blocos (mesmo estilo
da vila 3D). Tudo é validado no servidor:
  - só itens do catálogo, com limite por item e no máximo 20 no total;
  - pegada dentro da grade e sem sobreposição (tapetes ficam numa camada própria);
  - troféus exigem a lembrança correspondente; estandartes exigem o cargo no Discord
    (o estandarte some sozinho da visita se o cargo sair);
  - visibilidade: só eu, integrantes da Família ou público.
Nada aqui dá cargo, permissão ou vantagem: é só decoração.
"""
from __future__ import annotations

import asyncio
import json
import logging
from urllib.parse import urlsplit

import discord
from discord.ext import commands
from fastapi import HTTPException, Request

from cogs.royal_cosmeticos import CARGO_DE, permitidos

LOG = logging.getLogger('royal.quarto')

SCHEMA = '''
CREATE TABLE IF NOT EXISTS royal_quartos (
 user_id BIGINT PRIMARY KEY,
 parede VARCHAR(16) NOT NULL DEFAULT 'creme',
 piso VARCHAR(16) NOT NULL DEFAULT 'madeira',
 luz VARCHAR(16) NOT NULL DEFAULT 'aconchego',
 visibilidade VARCHAR(10) NOT NULL DEFAULT 'membros',
 itens JSONB NOT NULL DEFAULT '[]'::jsonb,
 updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
'''

GRADE = 6
MAX_ITENS = 20
PAREDES = {'creme': 'Creme de baunilha', 'vinho': 'Vinho Royal', 'pinheiro': 'Verde pinheiro', 'noite': 'Azul noite de Natal'}
PISOS = {'madeira': 'Tábuas de madeira', 'xadrez': 'Xadrez Royal', 'neve': 'Mármore de neve'}
LUZES = {'dia': 'Dia de inverno', 'aconchego': 'Lareira acesa', 'noite': 'Noite estrelada'}
VISIBILIDADE = {'eu': 'Só eu', 'membros': 'Integrantes da Família', 'publico': 'Público'}

# id: (nome, largura em x, profundidade em y, limite, requisito)
# requisito: None | ('lembranca', id da lembrança) | ('cargo', id do conjunto do cargo)
ITENS: dict[str, tuple] = {
    'cama': ('Cama de inverno', 2, 1, 1, None),
    'sofa': ('Sofá Royal', 2, 1, 1, None),
    'lareira': ('Lareira', 2, 1, 1, None),
    'tapete': ('Tapete dourado', 2, 2, 2, None),
    'poltrona': ('Poltrona de pinheiro', 1, 1, 2, None),
    'mesa': ('Mesinha com vela', 1, 1, 2, None),
    'estante': ('Estante de livros', 1, 1, 2, None),
    'abajur': ('Abajur', 1, 1, 2, None),
    'arvore': ('Árvore de Natal', 1, 1, 1, None),
    'presentes': ('Pilha de presentes', 1, 1, 3, None),
    'boneco': ('Boneco de neve', 1, 1, 1, None),
    'taca-arvore': ('Taça da Árvore', 1, 1, 1, ('lembranca', 'coroa')),
    'trofeu-memoria': ('Troféu da Memória', 1, 1, 1, ('lembranca', 'patinho')),
    'trofeu-correio': ('Troféu do Correio', 1, 1, 1, ('lembranca', 'golgos')),
    **{f'estandarte-{k}': (f'Estandarte · {n}', 1, 1, 1, ('cargo', k)) for k, n in (
        ('cgex', 'Corregedoria'), ('afex', 'Afiliados'), ('judiciario', 'Judiciário'),
        ('influenciador', 'Influenciador'), ('booster', 'Booster'))},
}
CAMADA_CHAO = {'tapete'}
COMO = {'coroa': 'Pendure um enfeite na árvore comunitária.', 'patinho': 'Conclua o jogo da memória natalina.',
        'golgos': 'Envie três cartinhas pelo Correio Natalino.'}

PADRAO = {'parede': 'creme', 'piso': 'madeira', 'luz': 'aconchego', 'visibilidade': 'membros',
          'itens': [{'id': 'tapete', 'x': 2, 'y': 2}, {'id': 'cama', 'x': 0, 'y': 4},
                    {'id': 'arvore', 'x': 4, 'y': 5}, {'id': 'abajur', 'x': 0, 'y': 3}]}


def liberado(req, cargos: set[str], lembr: dict) -> bool:
    if req is None:
        return True
    tipo, chave = req
    return chave in cargos if tipo == 'cargo' else bool(lembr.get(chave))


def validar_itens(itens, cargos: set[str], lembr: dict) -> list[dict]:
    """Valida a disposição inteira. Lança HTTPException(422/403) com mensagem clara."""
    if not isinstance(itens, list):
        raise HTTPException(422, 'Lista de itens inválida.')
    if len(itens) > MAX_ITENS:
        raise HTTPException(422, f'O quarto comporta no máximo {MAX_ITENS} itens.')
    ocup = {'chao': set(), 'movel': set()}
    contagem: dict[str, int] = {}
    limpo = []
    for it in itens:
        if not isinstance(it, dict) or set(it) - {'id', 'x', 'y'}:
            raise HTTPException(422, 'Item inválido.')
        iid, x, y = it.get('id'), it.get('x'), it.get('y')
        if iid not in ITENS or type(x) is not int or type(y) is not int:
            raise HTTPException(422, 'Item fora do catálogo.')
        nome, w, h, lim, req = ITENS[iid]
        if not liberado(req, cargos, lembr):
            raise HTTPException(403, f'{nome} ainda não está liberado para você.')
        contagem[iid] = contagem.get(iid, 0) + 1
        if contagem[iid] > lim:
            raise HTTPException(422, f'Limite de {nome}: {lim}.')
        if x < 0 or y < 0 or x + w > GRADE or y + h > GRADE:
            raise HTTPException(422, f'{nome} ficou fora do quarto.')
        camada = 'chao' if iid in CAMADA_CHAO else 'movel'
        cel = {(x + i, y + j) for i in range(w) for j in range(h)}
        if cel & ocup[camada]:
            raise HTTPException(422, f'{nome} está em cima de outro item.')
        ocup[camada] |= cel
        limpo.append({'id': iid, 'x': x, 'y': y})
    return limpo


def catalogo(cargos: set[str], lembr: dict) -> list[dict]:
    out = []
    for iid, (nome, w, h, lim, req) in ITENS.items():
        if req and req[0] == 'cargo' and req[1] not in cargos:
            continue  # estandartes de outros cargos nem aparecem
        d = {'id': iid, 'nome': nome, 'w': w, 'h': h, 'limite': lim, 'chao': iid in CAMADA_CHAO,
             'disponivel': liberado(req, cargos, lembr)}
        if req and req[0] == 'lembranca':
            d['como'] = COMO.get(req[1])
        out.append(d)
    return out


class RoyalQuarto(commands.Cog):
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
        first = getattr(painel.app.state, 'quarto_cog', None) is None
        painel.app.state.quarto_cog = self
        if first:
            registrar(painel)


def registrar(painel):
    app = painel.app
    get = lambda: app.state.quarto_cog

    async def membro(uid: int | None, fresh: bool = False):
        if not uid:
            return None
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

    async def lembrancas(p, uid):
        try:
            from cogs.royal_comunidade import conquistas
            return await conquistas(p, uid)
        except Exception:
            LOG.warning('Lembranças indisponíveis para o quarto', exc_info=True)
            return {}

    def origem(req: Request):
        origin = req.headers.get('origin', '').rstrip('/')
        red = urlsplit(painel.oauth_status()['redirect_uri'])
        if red.scheme != 'https' or origin != f'{red.scheme}://{red.netloc}':
            raise HTTPException(403, 'Origem não autorizada.')

    def linha(row) -> dict:
        d = dict(row)
        d['itens'] = json.loads(d['itens']) if isinstance(d['itens'], str) else list(d['itens'] or [])
        d.pop('updated_at', None); d.pop('user_id', None)
        return d

    async def privado(p, uid) -> bool:
        if not await p.fetchval('SELECT to_regclass($1) IS NOT NULL', 'royal_site_profiles'):
            return False
        try:
            r = await p.fetchrow('SELECT suspended FROM royal_site_profiles WHERE user_id=$1', uid)
        except Exception:
            return False
        return bool(r and r['suspended'])

    @app.get('/api/quarto')
    async def meu(req: Request):
        uid = await painel.authenticated(req)
        m = await membro(uid)
        if not m:
            raise HTTPException(403, 'É necessário estar no servidor da Família Royal.')
        p = await get().pool()
        row = await p.fetchrow('SELECT * FROM royal_quartos WHERE user_id=$1', uid)
        lembr = await lembrancas(p, uid)
        q = linha(row) if row else dict(PADRAO, itens=list(PADRAO['itens']))
        return {'quarto': q, 'salvo': bool(row), 'catalogo': catalogo(permitidos(m), lembr),
                'opcoes': {'parede': PAREDES, 'piso': PISOS, 'luz': LUZES, 'visibilidade': VISIBILIDADE},
                'grade': GRADE, 'max': MAX_ITENS, 'nome': m.display_name, 'uid': str(uid)}

    @app.put('/api/quarto')
    async def salvar(req: Request):
        uid = await painel.authenticated(req)
        origem(req)
        try:
            d = await req.json()
        except Exception:
            raise HTTPException(400, 'JSON inválido.')
        if not isinstance(d, dict):
            raise HTTPException(400, 'Formato inválido.')
        for campo, op in (('parede', PAREDES), ('piso', PISOS), ('luz', LUZES), ('visibilidade', VISIBILIDADE)):
            if d.get(campo) not in op:
                raise HTTPException(422, f'Opção de {campo} inválida.')
        m = await membro(uid, fresh=True)
        if not m:
            raise HTTPException(403, 'É necessário estar no servidor da Família Royal.')
        p = await get().pool()
        itens = validar_itens(d.get('itens'), permitidos(m), await lembrancas(p, uid))
        await p.execute('''INSERT INTO royal_quartos(user_id,parede,piso,luz,visibilidade,itens) VALUES($1,$2,$3,$4,$5,$6::jsonb)
                           ON CONFLICT (user_id) DO UPDATE SET parede=EXCLUDED.parede, piso=EXCLUDED.piso, luz=EXCLUDED.luz,
                           visibilidade=EXCLUDED.visibilidade, itens=EXCLUDED.itens, updated_at=now()''',
                        uid, d['parede'], d['piso'], d['luz'], d['visibilidade'], json.dumps(itens))
        return {'ok': True, 'itens': len(itens)}

    async def pode_ver(p, dono: int, vis: str, viewer: int | None) -> bool:
        if viewer == dono:
            return True
        if vis == 'eu' or await privado(p, dono):
            return False
        if vis == 'publico':
            return True
        return bool(viewer and await membro(viewer))  # 'membros'

    @app.get('/api/quarto/abertos')
    async def abertos(req: Request):
        """Quem tem quarto que o visitante atual pode ver (para o botão “Visitar quarto”)."""
        viewer = await painel.authenticated(req, require=False)
        p = await get().pool()
        vis = ['publico', 'membros'] if viewer and await membro(viewer) else ['publico']
        rows = await p.fetch('SELECT user_id FROM royal_quartos WHERE visibilidade = ANY($1::text[]) ORDER BY updated_at DESC LIMIT 500', vis)
        g = painel.guild()
        return {'ids': [str(r['user_id']) for r in rows if g and g.get_member(r['user_id'])]}

    @app.get('/api/quarto/{uid}')
    async def visitar(uid: int, req: Request):
        viewer = await painel.authenticated(req, require=False)
        p = await get().pool()
        row = await p.fetchrow('SELECT * FROM royal_quartos WHERE user_id=$1', uid)
        dono = await membro(uid)
        if not row or not dono or not await pode_ver(p, uid, row['visibilidade'], viewer):
            raise HTTPException(404, 'Esse quarto não está aberto para visitas.')
        q = linha(row)
        cargos = permitidos(dono)
        # estandarte de cargo que saiu não aparece mais
        q['itens'] = [i for i in q['itens'] if i.get('id') in ITENS
                      and not (ITENS[i['id']][4] and ITENS[i['id']][4][0] == 'cargo' and ITENS[i['id']][4][1] not in cargos)]
        if viewer != uid:
            q.pop('visibilidade', None)
        return {'quarto': q, 'nome': dono.display_name, 'avatar': getattr(getattr(dono, 'display_avatar', None), 'url', None),
                'dono': viewer == uid, 'grade': GRADE}


async def setup(bot):
    await bot.add_cog(RoyalQuarto(bot))
