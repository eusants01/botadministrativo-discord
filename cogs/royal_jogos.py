"""Família Royal · Royal Games: Quiz natalino e Quebra-cabeça de brasões (Fase G);
Caça aos enfeites, Trenó Royal e Montagem de presentes (Fase I).

Os dois jogos são conferidos no servidor, como a Memória natalina:
  - Quiz: o servidor sorteia 8 perguntas e embaralha as opções; o navegador nunca
    recebe a resposta antes de responder. Perguntas sobre o Natal em geral, sem
    fatos inventados sobre integrantes.
  - Quebra-cabeça: tabuleiro 3×3 do brasão; o servidor embaralha com movimentos
    válidos (sempre tem solução) e valida cada jogada.
  - Caça aos enfeites: o servidor esconde 6 enfeites numa grade 5×7 e responde a cada
    cavada se achou (e o quê) ou a distância até o enfeite mais perto ("quente ou frio").
  - Trenó Royal: o servidor sorteia a semente; o navegador manda as trocas de faixa e o
    servidor REFAZ a corrida inteira com a mesma semente (mulberry32), então a pontuação
    não pode ser inventada. Também confere que a corrida não terminou rápido demais.
  - Montagem de presentes: 6 pedidos sorteados pelo servidor, conferidos um a um.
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


# --------------------------------------------------------------- caça aos enfeites
ENF_LIN, ENF_COL, ENF_TOTAL = 5, 7, 6
ENF_TIPOS = ['colecao', 'estrela', 'sino', 'presente', 'boneco', 'bengala', 'meia']


def esconder_enfeites(rng) -> dict:
    celulas = rng.sample(range(ENF_LIN * ENF_COL), ENF_TOTAL)
    tipos = rng.sample(ENF_TIPOS, ENF_TOTAL)
    return {str(c): tp for c, tp in zip(celulas, tipos)}


def distancia_enfeite(celula: int, restantes) -> int:
    lin, col = divmod(celula, ENF_COL)
    return min(abs(lin - r // ENF_COL) + abs(col - r % ENF_COL) for r in restantes)


# --------------------------------------------------------------- trenó Royal (simulação determinística)
TRENO_TICKS, TRENO_CHEGADA, TRENO_VIDAS, TRENO_FAIXAS, TRENO_TPS = 450, 24, 3, 3, 10


def mulberry32(semente: int):
    """Mesmo gerador do navegador (royal-comunidade.js), em aritmética de 32 bits."""
    a = semente & 0xFFFFFFFF
    M = 0xFFFFFFFF

    def imul(x, y):
        return (x * y) & M

    def prox():
        nonlocal a
        a = (a + 0x6D2B79F5) & M
        t = a
        t = imul(t ^ (t >> 15), t | 1)
        t = ((t + imul(t ^ (t >> 7), t | 61)) & M) ^ t
        return ((t ^ (t >> 14)) & M) / 4294967296
    return prox


def treno_objetos(semente: int):
    """Lista de (tick de chegada, faixa, tipo): 'p' presente, 'c' chaminé."""
    r = mulberry32(semente); out = []
    for t in range(TRENO_TICKS - TRENO_CHEGADA):
        x = r()
        if x < 0.16:
            out.append((t + TRENO_CHEGADA, int(r() * TRENO_FAIXAS), 'p'))
        elif x < 0.27:
            out.append((t + TRENO_CHEGADA, int(r() * TRENO_FAIXAS), 'c'))
    return out


def treno_simular(semente: int, movimentos) -> dict:
    """Refaz a corrida. movimentos = [[tick, faixa], ...] com ticks crescentes; o trenó começa na faixa do meio."""
    if not isinstance(movimentos, list) or len(movimentos) > 3000:
        raise ValueError('movimentos inválidos')
    ant = -1; trocas = []
    for m in movimentos:
        if not (isinstance(m, list) and len(m) == 2 and all(type(v) is int for v in m)):
            raise ValueError('movimento inválido')
        tk, fx = m
        if tk <= ant or not 0 <= tk < TRENO_TICKS or not 0 <= fx < TRENO_FAIXAS:
            raise ValueError('movimento fora de ordem')
        trocas.append((tk, fx)); ant = tk
    pontos, vidas, fim = 0, TRENO_VIDAS, TRENO_TICKS
    faixa, k = 1, 0
    for chegada, f_obj, tipo in treno_objetos(semente):
        while k < len(trocas) and trocas[k][0] <= chegada:
            faixa = trocas[k][1]; k += 1
        if f_obj != faixa:
            continue
        if tipo == 'p':
            pontos += 1
        else:
            vidas -= 1
            if vidas == 0:
                fim = chegada
                break
    return {'pontos': pontos, 'vidas': vidas, 'fim': fim}


# --------------------------------------------------------------- montagem de presentes
PRES_TOTAL = 6
PRES_OPCOES = {'caixa': ['azul', 'vermelha', 'verde', 'dourada'], 'fita': ['dourada', 'prateada', 'vermelha'],
               'enfeite': ['estrela', 'sino', 'floco', 'bengala']}


def sortear_pedidos(rng):
    return [{k: rng.choice(v) for k, v in PRES_OPCOES.items()} for _ in range(PRES_TOTAL)]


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


    # ============================================================ caça aos enfeites
    @app.post('/api/jogos/enfeites')
    async def enfeites_novo(req: Request):
        m = await membro(req); await corpo(req)
        p = await get().pool(); await limite(p, m.id)
        pid = uuid.uuid4()
        await p.execute("INSERT INTO royal_jogo_partidas(id,user_id,jogo,baralho) VALUES($1,$2,'enfeites',$3::jsonb)", pid, m.id, json.dumps(esconder_enfeites(rng)))
        return {'id': str(pid), 'linhas': ENF_LIN, 'colunas': ENF_COL, 'total': ENF_TOTAL}

    @app.post('/api/jogos/enfeites/{pid}/cavar')
    async def enfeites_cavar(pid: str, req: Request):
        m = await membro(req); d = await corpo(req)
        cel = d.get('celula')
        if type(cel) is not int or not 0 <= cel < ENF_LIN * ENF_COL:
            raise HTTPException(422, 'Casa inválida.')
        p = await get().pool()
        async with p.acquire() as con:
            async with con.transaction():
                pid_u, r = await partida(con, pid, m.id, 'enfeites')
                escondidos, cavadas = json.loads(r['baralho']), json.loads(r['achados'])
                if cel in cavadas:
                    raise HTTPException(409, 'Você já cavou aqui.')
                cavadas.append(cel)
                achados = [c for c in cavadas if str(c) in escondidos]
                done = len(achados) == ENF_TOTAL
                await con.execute("UPDATE royal_jogo_partidas SET achados=$2::jsonb, movimentos=$3, "
                                  "concluido_em = CASE WHEN $4 THEN now() ELSE NULL END WHERE id=$1", pid_u, json.dumps(cavadas), len(cavadas), done)
                out = {'achou': str(cel) in escondidos, 'achados': len(achados), 'cavadas': len(cavadas), 'concluido': done}
                if out['achou']:
                    out['tipo'] = escondidos[str(cel)]
                else:
                    out['distancia'] = distancia_enfeite(cel, [int(c) for c in escondidos if int(c) not in cavadas])
                if done:
                    out['tempo'] = round(time.time() - r['iniciado_em'].timestamp(), 1)
                return out

    @app.get('/api/jogos/enfeites/ranking')
    async def enfeites_ranking():
        return {'ranking': await ranking('enfeites', menor=True, campo='cavadas'), 'total': ENF_TOTAL}

    # ============================================================ trenó Royal
    @app.post('/api/jogos/treno')
    async def treno_novo(req: Request):
        m = await membro(req); await corpo(req)
        p = await get().pool(); await limite(p, m.id)
        pid = uuid.uuid4(); semente = rng.randrange(1, 2 ** 31)
        await p.execute("INSERT INTO royal_jogo_partidas(id,user_id,jogo,baralho) VALUES($1,$2,'treno',$3::jsonb)", pid, m.id, json.dumps({'semente': semente}))
        return {'id': str(pid), 'semente': semente, 'ticks': TRENO_TICKS, 'chegada': TRENO_CHEGADA, 'vidas': TRENO_VIDAS,
                'faixas': TRENO_FAIXAS, 'tps': TRENO_TPS}

    @app.post('/api/jogos/treno/{pid}/fim')
    async def treno_fim(pid: str, req: Request):
        m = await membro(req); d = await corpo(req)
        p = await get().pool()
        async with p.acquire() as con:
            async with con.transaction():
                pid_u, r = await partida(con, pid, m.id, 'treno')
                try:
                    res = treno_simular(json.loads(r['baralho'])['semente'], d.get('movimentos'))
                except ValueError as e:
                    raise HTTPException(422, f'Corrida inválida: {e}.')
                decorrido = time.time() - r['iniciado_em'].timestamp()
                if decorrido < res['fim'] / TRENO_TPS * 0.85:
                    raise HTTPException(422, 'A corrida terminou rápido demais para valer no placar.')
                await con.execute('UPDATE royal_jogo_partidas SET movimentos=$2, concluido_em=now() WHERE id=$1', pid_u, res['pontos'])
                return {**res, 'tempo': round(decorrido, 1)}

    @app.get('/api/jogos/treno/ranking')
    async def treno_ranking():
        return {'ranking': await ranking('treno', menor=False, campo='pontos')}

    # ============================================================ montagem de presentes
    @app.post('/api/jogos/presentes')
    async def presentes_novo(req: Request):
        m = await membro(req); await corpo(req)
        p = await get().pool(); await limite(p, m.id)
        pid = uuid.uuid4(); pedidos = sortear_pedidos(rng)
        await p.execute("INSERT INTO royal_jogo_partidas(id,user_id,jogo,baralho) VALUES($1,$2,'presentes',$3::jsonb)", pid, m.id, json.dumps(pedidos))
        return {'id': str(pid), 'total': PRES_TOTAL, 'opcoes': PRES_OPCOES, 'indice': 0, 'pedido': pedidos[0]}

    @app.post('/api/jogos/presentes/{pid}/montar')
    async def presentes_montar(pid: str, req: Request):
        m = await membro(req); d = await corpo(req)
        i = d.get('indice')
        escolha = {k: d.get(k) for k in PRES_OPCOES}
        if any(v not in PRES_OPCOES[k] for k, v in escolha.items()):
            raise HTTPException(422, 'Escolha inválida.')
        p = await get().pool()
        async with p.acquire() as con:
            async with con.transaction():
                pid_u, r = await partida(con, pid, m.id, 'presentes')
                pedidos, feitos = json.loads(r['baralho']), json.loads(r['achados'])
                if type(i) is not int or i != len(feitos):
                    raise HTTPException(409, 'Monte os presentes na ordem.')
                certo = escolha == pedidos[i]
                feitos.append(1 if certo else 0); acertos = sum(feitos); done = len(feitos) == PRES_TOTAL
                await con.execute("UPDATE royal_jogo_partidas SET achados=$2::jsonb, movimentos=$3, "
                                  "concluido_em = CASE WHEN $4 THEN now() ELSE NULL END WHERE id=$1", pid_u, json.dumps(feitos), acertos, done)
                out = {'certo': certo, 'correto': pedidos[i], 'acertos': acertos, 'concluido': done,
                       'indice': None if done else i + 1, 'pedido': None if done else pedidos[i + 1]}
                if done:
                    out['tempo'] = round(time.time() - r['iniciado_em'].timestamp(), 1)
                return out

    @app.get('/api/jogos/presentes/ranking')
    async def presentes_ranking():
        return {'ranking': await ranking('presentes', menor=False, campo='acertos'), 'total': PRES_TOTAL}

    async def ranking(jogo, *, menor, campo):
        """Melhor partida de cada pessoa: menos (ou mais) movimentos, depois menos tempo."""
        p = await get().pool()
        ordem = 'movimentos' if menor else 'movimentos DESC'
        rows = await p.fetch('SELECT DISTINCT ON (user_id) user_id, movimentos, EXTRACT(EPOCH FROM concluido_em - iniciado_em) seg '
                             'FROM royal_jogo_partidas WHERE jogo=$1 AND concluido_em IS NOT NULL '
                             f'ORDER BY user_id, {ordem}, seg', jogo)
        out = []
        for r in sorted(rows, key=lambda r: ((r['movimentos'] if menor else -r['movimentos']), r['seg'])):
            n = nome(r['user_id'])
            if n:
                out.append({'nome': n, campo: r['movimentos'], 'segundos': round(float(r['seg']), 1)})
            if len(out) == 10:
                break
        return out

async def setup(bot):
    await bot.add_cog(RoyalJogos(bot))
