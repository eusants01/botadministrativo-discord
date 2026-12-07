"""Família Royal · Royal Games (Fase G): Quiz natalino e Quebra-cabeça de brasões.

Os dois jogos são conferidos no servidor, como a Memória natalina:
  - Quiz: o servidor sorteia 8 perguntas e embaralha as opções; o navegador nunca
    recebe a resposta antes de responder. Perguntas sobre o Natal em geral, sem
    fatos inventados sobre integrantes.
  - Quebra-cabeça: tabuleiro 3×3 do brasão; o servidor embaralha com movimentos
    válidos (sempre tem solução) e valida cada jogada.
Prêmio só de placar: não dá cargo, chance nem vantagem nas Lucky Blocks.
Usa a tabela royal_jogo_partidas (criada pelo cog royal_comunidade).
"""
from __future__ import annotations

import asyncio
import json
import secrets
import time
import uuid
from urllib.parse import urlsplit

import discord
from discord.ext import commands
from fastapi import HTTPException, Request

QUIZ_TOTAL = 8
PARTIDA_EXPIRA = 30 * 60
MAX_PARTIDAS_HORA = 30

# (pergunta, resposta certa, erradas…) — a certa é sempre a primeira opção aqui;
# o servidor embaralha antes de mandar e guarda a ordem na partida.
PERGUNTAS = [
    ('Em que mês é comemorado o Natal?', 'Dezembro', 'Novembro', 'Janeiro', 'Outubro'),
    ('No Brasil, em que estação do ano cai o Natal?', 'Verão', 'Inverno', 'Outono', 'Primavera'),
    ('Que animais puxam o trenó do Papai Noel nas histórias?', 'Renas', 'Cavalos', 'Ursos', 'Cães'),
    ('Qual é o nome da rena de nariz vermelho?', 'Rudolph', 'Corredora', 'Relâmpago', 'Cometa'),
    ('Qual é a cor tradicional da roupa do Papai Noel?', 'Vermelha', 'Verde', 'Azul', 'Roxa'),
    ('O panetone é um pão doce de origem…', 'Italiana', 'Francesa', 'Alemã', 'Portuguesa'),
    ('Qual fruta seca costuma aparecer no panetone?', 'Uva-passa', 'Damasco', 'Figo', 'Ameixa-preta'),
    ('A rabanada é feita principalmente com…', 'Pão', 'Arroz', 'Mandioca', 'Milho'),
    ('O que se pendura na lareira para receber presentes?', 'Meias', 'Luvas', 'Chapéus', 'Cachecóis'),
    ('Qual planta de folhas vermelhas é símbolo do Natal?', 'Bico-de-papagaio', 'Girassol', 'Lavanda', 'Samambaia'),
    ('Como se diz “Feliz Natal” em inglês?', 'Merry Christmas', 'Happy Holidays', 'Good Night', 'Season Greetings'),
    ('Como se diz “Feliz Natal” em espanhol?', 'Feliz Navidad', 'Buen Año', 'Felices Fiestas', 'Buenas Noches'),
    ('Em que dia se comemora o Dia de Reis?', '6 de janeiro', '1º de janeiro', '25 de dezembro', '31 de dezembro'),
    ('Quantos dias tem o mês de dezembro?', '31', '30', '29', '28'),
    ('Qual árvore é tradicionalmente decorada no Natal?', 'Pinheiro', 'Palmeira', 'Ipê', 'Jabuticabeira'),
    ('Como se chama a refeição festiva da noite de 24 de dezembro?', 'Ceia de Natal', 'Almoço de Reis', 'Café colonial', 'Jantar de gala'),
    ('Qual doce listrado em forma de bengala é típico do Natal?', 'Bengala doce', 'Pirulito', 'Algodão-doce', 'Paçoca'),
    ('Qual é um apelido carinhoso do Papai Noel no Brasil?', 'Bom Velhinho', 'Velho do Saco', 'Homem do Gelo', 'Mago do Norte'),
    ('Em que dia do ano começa o verão no Hemisfério Sul?', 'Por volta de 21 de dezembro', 'Por volta de 21 de março', 'Por volta de 21 de junho', 'Por volta de 21 de setembro'),
    ('Na brincadeira de amigo secreto, cada pessoa…', 'Presenteia quem tirou no sorteio', 'Escolhe o próprio presente', 'Dá presente para todos', 'Recebe só cartas'),
    ('O que costuma ficar no topo da árvore de Natal?', 'Uma estrela', 'Uma meia', 'Um sino de mesa', 'Uma vela grande'),
    ('Qual é o nome das luzinhas que piscam na decoração?', 'Pisca-pisca', 'Lampião', 'Holofote', 'Lanterna'),
]


def _quiz_publica(baralho, i):
    qid, ordem = baralho[i]
    q = PERGUNTAS[qid]
    return {'indice': i, 'texto': q[0], 'opcoes': [q[1 + k] for k in ordem]}


VIZ = {i: [j for j in range(9) if abs(j // 3 - i // 3) + abs(j % 3 - i % 3) == 1] for i in range(9)}
RESOLVIDO = list(range(9))  # 8 = espaço vazio


def embaralhar_brasao(rng) -> list[int]:
    est = RESOLVIDO[:]; vazio = 8; ant = None
    for _ in range(80):
        opcoes = [v for v in VIZ[vazio] if v != ant]
        v = rng.choice(opcoes)
        est[vazio], est[v] = est[v], est[vazio]; ant, vazio = vazio, v
    if est == RESOLVIDO:
        return embaralhar_brasao(rng)
    return est


class RoyalJogos(commands.Cog):
    def __init__(self, bot):
        self.bot = bot; self._ready = False; self._lock = asyncio.Lock()

    async def pool(self):
        pool = getattr(self.bot, 'pool', None)
        if pool is None:
            raise HTTPException(503, 'Banco de dados indisponível.')
        if not self._ready:
            async with self._lock:
                if not self._ready:
                    from cogs.royal_comunidade import SCHEMA as SC
                    await pool.execute(SC); self._ready = True
        return pool

    async def cog_load(self):
        import painel
        first = getattr(painel.app.state, 'jogos_cog', None) is None
        painel.app.state.jogos_cog = self
        if first:
            registrar(painel)


def registrar(painel):
    app = painel.app
    get = lambda: app.state.jogos_cog
    rng = secrets.SystemRandom()

    async def membro(req: Request):
        uid = await painel.authenticated(req)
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

    async def corpo(req: Request) -> dict:
        origin = req.headers.get('origin', '').rstrip('/')
        red = urlsplit(painel.oauth_status()['redirect_uri'])
        if red.scheme != 'https' or origin != f'{red.scheme}://{red.netloc}':
            raise HTTPException(403, 'Origem não autorizada.')
        try:
            d = await req.json()
        except Exception:
            d = {}
        if not isinstance(d, dict):
            raise HTTPException(400, 'Formato inválido.')
        return d

    async def limite(p, uid):
        n = await p.fetchval("SELECT COUNT(*) FROM royal_jogo_partidas WHERE user_id=$1 AND iniciado_em > now() - interval '1 hour'", uid)
        if n >= MAX_PARTIDAS_HORA:
            raise HTTPException(429, 'Muitas partidas nesta hora. Descanse um pouco e volte!')

    async def partida(con, pid, uid, jogo):
        try:
            pid_u = uuid.UUID(pid)
        except ValueError:
            raise HTTPException(404, 'Partida não encontrada.')
        r = await con.fetchrow('SELECT * FROM royal_jogo_partidas WHERE id=$1 AND user_id=$2 AND jogo=$3 FOR UPDATE', pid_u, uid, jogo)
        if not r:
            raise HTTPException(404, 'Partida não encontrada.')
        if r['concluido_em'] is not None:
            raise HTTPException(409, 'Essa partida já terminou.')
        if time.time() - r['iniciado_em'].timestamp() > PARTIDA_EXPIRA:
            raise HTTPException(410, 'A partida expirou. Comece outra.')
        return pid_u, r

    def nome(uid):
        g = painel.guild(); m = g.get_member(uid) if g else None
        return m.display_name if m else None

    # =================================================================== quiz
    @app.post('/api/jogos/quiz')
    async def quiz_novo(req: Request):
        m = await membro(req); await corpo(req)
        p = await get().pool(); await limite(p, m.id)
        ids = rng.sample(range(len(PERGUNTAS)), QUIZ_TOTAL)
        baralho = []
        for qid in ids:
            ordem = [0, 1, 2, 3]; rng.shuffle(ordem); baralho.append([qid, ordem])
        pid = uuid.uuid4()
        await p.execute("INSERT INTO royal_jogo_partidas(id,user_id,jogo,baralho) VALUES($1,$2,'quiz',$3::jsonb)", pid, m.id, json.dumps(baralho))
        return {'id': str(pid), 'total': QUIZ_TOTAL, 'pergunta': _quiz_publica(baralho, 0)}

    @app.post('/api/jogos/quiz/{pid}/responder')
    async def quiz_responder(pid: str, req: Request):
        m = await membro(req); d = await corpo(req)
        i, op = d.get('indice'), d.get('opcao')
        p = await get().pool()
        async with p.acquire() as con:
            async with con.transaction():
                pid_u, r = await partida(con, pid, m.id, 'quiz')
                baralho, respostas = json.loads(r['baralho']), json.loads(r['achados'])
                if type(i) is not int or i != len(respostas):
                    raise HTTPException(409, 'Responda as perguntas na ordem.')
                if type(op) is not int or not 0 <= op <= 3:
                    raise HTTPException(422, 'Opção inválida.')
                qid, ordem = baralho[i]
                correta = ordem.index(0); certo = op == correta
                respostas.append(1 if certo else 0)
                acertos = sum(respostas); done = len(respostas) == QUIZ_TOTAL
                await con.execute('''UPDATE royal_jogo_partidas SET achados=$2::jsonb, movimentos=$3,
                                     concluido_em = CASE WHEN $4 THEN now() ELSE NULL END WHERE id=$1''',
                                  pid_u, json.dumps(respostas), acertos, done)
                out = {'certo': certo, 'correta': correta, 'acertos': acertos, 'concluido': done,
                       'proxima': None if done else _quiz_publica(baralho, i + 1)}
                if done:
                    out['tempo'] = round(time.time() - r['iniciado_em'].timestamp(), 1)
                return out

    @app.get('/api/jogos/quiz/ranking')
    async def quiz_ranking():
        p = await get().pool()
        rows = await p.fetch('''SELECT DISTINCT ON (user_id) user_id, movimentos, EXTRACT(EPOCH FROM concluido_em - iniciado_em) seg
                                FROM royal_jogo_partidas WHERE jogo='quiz' AND concluido_em IS NOT NULL
                                ORDER BY user_id, movimentos DESC, seg''')
        out = []
        for r in sorted(rows, key=lambda r: (-r['movimentos'], r['seg'])):
            n = nome(r['user_id'])
            if n:
                out.append({'nome': n, 'acertos': r['movimentos'], 'segundos': round(float(r['seg']), 1)})
            if len(out) == 10:
                break
        return {'ranking': out, 'total': QUIZ_TOTAL}

    # ========================================================= quebra-cabeça
    @app.post('/api/jogos/brasao')
    async def brasao_novo(req: Request):
        m = await membro(req); await corpo(req)
        p = await get().pool(); await limite(p, m.id)
        est = embaralhar_brasao(rng); pid = uuid.uuid4()
        await p.execute("INSERT INTO royal_jogo_partidas(id,user_id,jogo,baralho) VALUES($1,$2,'brasao',$3::jsonb)", pid, m.id, json.dumps(est))
        return {'id': str(pid), 'pecas': est}

    @app.post('/api/jogos/brasao/{pid}/mover')
    async def brasao_mover(pid: str, req: Request):
        m = await membro(req); d = await corpo(req)
        pos = d.get('posicao')
        p = await get().pool()
        async with p.acquire() as con:
            async with con.transaction():
                pid_u, r = await partida(con, pid, m.id, 'brasao')
                est = json.loads(r['baralho']); vazio = est.index(8)
                if type(pos) is not int or pos not in VIZ[vazio]:
                    raise HTTPException(422, 'Essa peça não está ao lado do espaço vazio.')
                est[vazio], est[pos] = est[pos], est[vazio]
                mov = r['movimentos'] + 1; done = est == RESOLVIDO
                await con.execute('''UPDATE royal_jogo_partidas SET baralho=$2::jsonb, movimentos=$3,
                                     concluido_em = CASE WHEN $4 THEN now() ELSE NULL END WHERE id=$1''', pid_u, json.dumps(est), mov, done)
                out = {'pecas': est, 'movimentos': mov, 'concluido': done}
                if done:
                    out['tempo'] = round(time.time() - r['iniciado_em'].timestamp(), 1)
                return out

    @app.get('/api/jogos/brasao/ranking')
    async def brasao_ranking():
        p = await get().pool()
        rows = await p.fetch('''SELECT DISTINCT ON (user_id) user_id, movimentos, EXTRACT(EPOCH FROM concluido_em - iniciado_em) seg
                                FROM royal_jogo_partidas WHERE jogo='brasao' AND concluido_em IS NOT NULL
                                ORDER BY user_id, movimentos, seg''')
        out = []
        for r in sorted(rows, key=lambda r: (r['movimentos'], r['seg'])):
            n = nome(r['user_id'])
            if n:
                out.append({'nome': n, 'movimentos': r['movimentos'], 'segundos': round(float(r['seg']), 1)})
            if len(out) == 10:
                break
        return {'ranking': out}


async def setup(bot):
    await bot.add_cog(RoyalJogos(bot))
