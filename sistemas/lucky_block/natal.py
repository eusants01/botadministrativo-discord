"""Persistência das atividades cosméticas; nenhuma operação altera sorteios."""
from datetime import datetime
from zoneinfo import ZoneInfo
from .config import NATAL_ANO, NATAL_ID, ENFEITES, CALENDARIO

SQL_NATAL = '''
CREATE TABLE IF NOT EXISTS lucky_natal_dias (
 guild_id BIGINT NOT NULL, user_id BIGINT NOT NULL, temporada TEXT NOT NULL,
 dia SMALLINT NOT NULL CHECK(dia BETWEEN 1 AND 24), criado_em TIMESTAMPTZ DEFAULT NOW(),
 PRIMARY KEY(guild_id,user_id,temporada,dia));
CREATE TABLE IF NOT EXISTS lucky_natal_enfeites (
 guild_id BIGINT NOT NULL, user_id BIGINT NOT NULL, temporada TEXT NOT NULL,
 codigo TEXT NOT NULL, origem TEXT NOT NULL, colocado BOOLEAN NOT NULL DEFAULT FALSE,
 criado_em TIMESTAMPTZ DEFAULT NOW(), PRIMARY KEY(guild_id,user_id,temporada,codigo));
CREATE TABLE IF NOT EXISTS lucky_natal_gastos (
 guild_id BIGINT NOT NULL, user_id BIGINT NOT NULL, temporada TEXT NOT NULL,
 codigo TEXT NOT NULL, custo INTEGER NOT NULL CHECK(custo >= 0), criado_em TIMESTAMPTZ DEFAULT NOW(),
 PRIMARY KEY(guild_id,user_id,temporada,codigo));
CREATE TABLE IF NOT EXISTS lucky_natal_tree_panels (
 guild_id BIGINT NOT NULL, temporada TEXT NOT NULL, channel_id BIGINT NOT NULL, message_id BIGINT NOT NULL,
 PRIMARY KEY(guild_id,temporada));
CREATE INDEX IF NOT EXISTS lucky_natal_arvore_idx ON lucky_natal_enfeites(guild_id,temporada) WHERE colocado;
'''

def hoje_natal(now=None):
    d=(now or datetime.now(ZoneInfo('America/Sao_Paulo'))).astimezone(ZoneInfo('America/Sao_Paulo')).date()
    if d.year != NATAL_ANO or d.month != 12:
        return 0
    return min(d.day,24)

async def calendario(pool,g,u,dia):
    if not 1 <= dia <= hoje_natal():
        return '🔒 Este dia não está disponível. A temporada vai de 1 a 31 de dezembro.'
    titulo, mensagem, item = CALENDARIO[dia-1]
    async with pool.acquire() as con:
        async with con.transaction():
            novo=await con.fetchval('''INSERT INTO lucky_natal_dias(guild_id,user_id,temporada,dia)
                VALUES($1,$2,$3,$4) ON CONFLICT DO NOTHING RETURNING dia''',g,u,NATAL_ID,dia)
            if novo and item:
                await con.execute('''INSERT INTO lucky_natal_enfeites(guild_id,user_id,temporada,codigo,origem)
                    VALUES($1,$2,$3,$4,'calendario') ON CONFLICT DO NOTHING''',g,u,NATAL_ID,item)
    return f"{'✅ Dia registrado' if novo else 'ℹ️ Dia já registrado'} — **{titulo}**\n{mensagem}" + (f"\n`🎁` Enfeite: **{ENFEITES[item][0]}** (coleção única)." if item else '')

async def oficina(pool,g,u,codigo):
    if not hoje_natal() or codigo not in ENFEITES:
        return '❌ Oficina indisponível.'
    nome,raridade,custo,banner=ENFEITES[codigo]
    async with pool.acquire() as con:
        async with con.transaction():
            await con.execute('INSERT INTO lucky_fragments(guild_id,user_id,total) VALUES($1,$2,0) ON CONFLICT DO NOTHING',g,u)
            total=await con.fetchval('SELECT total FROM lucky_fragments WHERE guild_id=$1 AND user_id=$2 FOR UPDATE',g,u)
            gastos=await con.fetchval('SELECT COALESCE(SUM(custo),0) FROM lucky_natal_gastos WHERE guild_id=$1 AND user_id=$2',g,u)
            if await con.fetchval('SELECT EXISTS(SELECT 1 FROM lucky_natal_enfeites WHERE guild_id=$1 AND user_id=$2 AND temporada=$3 AND codigo=$4)',g,u,NATAL_ID,codigo):
                return 'ℹ️ Você já possui este enfeite.'
            if total-gastos<custo:
                return f'❌ Saldo cosmético insuficiente: {max(0,total-gastos)}/{custo} fragmentos.'
            novo=await con.fetchval('''INSERT INTO lucky_natal_enfeites(guild_id,user_id,temporada,codigo,origem)
                VALUES($1,$2,$3,$4,'oficina') ON CONFLICT DO NOTHING RETURNING codigo''',g,u,NATAL_ID,codigo)
            if not novo:
                return 'ℹ️ Você já possui este enfeite.'
            await con.execute('INSERT INTO lucky_natal_gastos(guild_id,user_id,temporada,codigo,custo) VALUES($1,$2,$3,$4,$5)',g,u,NATAL_ID,codigo,custo)
    return f'✅ **{nome}** criado! {custo} fragmentos utilizados. Nenhuma chance de sorteio foi alterada.'

async def decorar(pool,g,u,codigo):
    if not hoje_natal() or codigo not in ENFEITES:
        return '❌ Decoração indisponível.'
    novo=await pool.fetchval('''UPDATE lucky_natal_enfeites SET colocado=TRUE
        WHERE guild_id=$1 AND user_id=$2 AND temporada=$3 AND codigo=$4 AND NOT colocado RETURNING codigo''',g,u,NATAL_ID,codigo)
    return f'✅ **{ENFEITES[codigo][0]}** colocado na árvore da Família!' if novo else 'ℹ️ Enfeite não encontrado ou já colocado.'

async def dados(pool,g,u):
    import asyncio
    return await asyncio.gather(
        pool.fetch('SELECT dia FROM lucky_natal_dias WHERE guild_id=$1 AND user_id=$2 AND temporada=$3 ORDER BY dia',g,u,NATAL_ID),
        pool.fetch('SELECT codigo,colocado,origem FROM lucky_natal_enfeites WHERE guild_id=$1 AND user_id=$2 AND temporada=$3',g,u,NATAL_ID),
        pool.fetchval('''SELECT COALESCE((SELECT total FROM lucky_fragments WHERE guild_id=$1 AND user_id=$2),0)-
            COALESCE((SELECT SUM(custo) FROM lucky_natal_gastos WHERE guild_id=$1 AND user_id=$2),0)''',g,u),
        pool.fetch('SELECT codigo,COUNT(*) AS total FROM lucky_natal_enfeites WHERE guild_id=$1 AND temporada=$2 AND colocado GROUP BY codigo',g,NATAL_ID))
