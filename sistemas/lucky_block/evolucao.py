"""Lucky 4.0: consultas e migrações aditivas. Nunca altera chances ou estoque."""
from __future__ import annotations

from decimal import Decimal
from . import config

SQL_EVOLUCAO = '''
ALTER TABLE lucky_settings ADD COLUMN IF NOT EXISTS maintenance BOOLEAN NOT NULL DEFAULT FALSE;
ALTER TABLE lucky_openings ADD COLUMN IF NOT EXISTS interaction_id BIGINT;
ALTER TABLE lucky_openings ADD COLUMN IF NOT EXISTS outcome_reason TEXT;
ALTER TABLE lucky_openings ADD COLUMN IF NOT EXISTS selected_code TEXT;
CREATE UNIQUE INDEX IF NOT EXISTS lucky_openings_interaction_uidx ON lucky_openings(interaction_id) WHERE interaction_id IS NOT NULL;
CREATE INDEX IF NOT EXISTS lucky_wins_personal_page_idx ON lucky_wins(guild_id,user_id,opening_id DESC);
CREATE INDEX IF NOT EXISTS lucky_wins_public_feed_idx ON lucky_wins(guild_id,public_message_id DESC) WHERE public_message_id IS NOT NULL;
CREATE TABLE IF NOT EXISTS lucky_mementos (
 guild_id BIGINT NOT NULL, user_id BIGINT NOT NULL, code TEXT NOT NULL, created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), PRIMARY KEY(guild_id,user_id,code)
);
CREATE TABLE IF NOT EXISTS lucky_web_claim_limit (
 guild_id BIGINT NOT NULL, user_id BIGINT NOT NULL, last_request TIMESTAMPTZ NOT NULL, PRIMARY KEY(guild_id,user_id)
);
CREATE TABLE IF NOT EXISTS lucky_events_v4 (
 id BIGSERIAL PRIMARY KEY, guild_id BIGINT NOT NULL, opening_id BIGINT,
 actor_id BIGINT, kind TEXT NOT NULL, detail TEXT NOT NULL DEFAULT '',
 created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), log_sent_at TIMESTAMPTZ,
 log_claimed_at TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS lucky_events_v4_guild_idx ON lucky_events_v4(guild_id,id DESC);
CREATE INDEX IF NOT EXISTS lucky_events_v4_log_idx ON lucky_events_v4(id) WHERE log_sent_at IS NULL;
CREATE OR REPLACE FUNCTION royal_lucky_audit_v4() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
 IF TG_OP = 'INSERT' THEN
  INSERT INTO lucky_events_v4(guild_id,opening_id,actor_id,kind,detail)
    VALUES(NEW.guild_id,NEW.opening_id,NEW.user_id,'ganho',NEW.reward_code);
  RETURN NEW;
 END IF;
 IF NEW.ticket_channel_id IS DISTINCT FROM OLD.ticket_channel_id OR NEW.receipt_message_id IS DISTINCT FROM OLD.receipt_message_id THEN
  IF NEW.receipt_message_id IS NOT NULL THEN
   INSERT INTO lucky_events_v4(guild_id,opening_id,actor_id,kind,detail) VALUES(NEW.guild_id,NEW.opening_id,NEW.user_id,'comprovante',concat('ticket=',NEW.ticket_channel_id,'; mensagem=',NEW.receipt_message_id));
  END IF;
 END IF;
 IF NEW.validated_at IS DISTINCT FROM OLD.validated_at AND NEW.validated_at IS NOT NULL THEN
  INSERT INTO lucky_events_v4(guild_id,opening_id,actor_id,kind) VALUES(NEW.guild_id,NEW.opening_id,NEW.validated_by,'validacao');
 END IF;
 IF NEW.review_at IS DISTINCT FROM OLD.review_at AND NEW.review_at IS NOT NULL THEN
  INSERT INTO lucky_events_v4(guild_id,opening_id,actor_id,kind) VALUES(NEW.guild_id,NEW.opening_id,NEW.review_by,'revisao');
 END IF;
 IF NEW.status IS DISTINCT FROM OLD.status AND NEW.status='delivered' THEN
  INSERT INTO lucky_events_v4(guild_id,opening_id,actor_id,kind) VALUES(NEW.guild_id,NEW.opening_id,NEW.delivered_by,'entrega');
 END IF;
 RETURN NEW;
END; $$;
DROP TRIGGER IF EXISTS royal_lucky_audit_v4 ON lucky_wins;
CREATE TRIGGER royal_lucky_audit_v4 AFTER INSERT OR UPDATE ON lucky_wins FOR EACH ROW EXECUTE FUNCTION royal_lucky_audit_v4();
'''

FILTERS = {
    'pendentes': "status='pending' AND validated_at IS NULL AND review_reason IS NULL",
    'revisao': "status='pending' AND review_reason IS NOT NULL",
    'validados': "status='pending' AND validated_at IS NOT NULL AND review_reason IS NULL",
    'entregues': "status='delivered'",
    'todos': 'TRUE',
}
LABELS = {'pendentes':'Pendentes', 'revisao':'Em revisão', 'validados':'Validados', 'entregues':'Entregues', 'todos':'Todos'}
PAGE_SIZE = 8


def estado(row):
    if row['status'] == 'delivered': return 'Entregue'
    if row['review_reason']: return 'Em revisão'
    if row['validated_at']: return 'Validado · aguardando entrega'
    if row['ticket_channel_id'] and row['receipt_message_id']: return 'Em análise · comprovante no ticket'
    return 'Aguardando solicitação'


async def pagina_pessoal(pool, guild_id, user_id, filtro='pendentes', pagina=0):
    if filtro not in FILTERS or not isinstance(pagina, int) or not 0 <= pagina <= 100000:
        raise ValueError('Filtro ou página inválida.')
    # A interpolação é exclusivamente de uma lista fixa de predicados.
    rows = await pool.fetch('''SELECT opening_id,reward_name,reward_code,reward_rarity,reward_banner_url,
        status,validated_at,review_reason,ticket_channel_id,receipt_message_id,created_at,delivered_at
        FROM lucky_wins WHERE guild_id=$1 AND user_id=$2 AND ''' + FILTERS[filtro] +
        ' ORDER BY opening_id DESC LIMIT $3 OFFSET $4', guild_id, user_id, PAGE_SIZE+1, pagina*PAGE_SIZE)
    return rows[:PAGE_SIZE], len(rows)>PAGE_SIZE


async def resumo(pool, guild_id):
    return await pool.fetchrow('''SELECT
       (SELECT COALESCE(SUM(stock_available),0) FROM lucky_reward_stock WHERE guild_id=$1) AS disponiveis,
       (SELECT COUNT(*) FROM lucky_wins WHERE guild_id=$1 AND status='pending') AS reservados,
       (SELECT COUNT(*) FROM lucky_wins WHERE guild_id=$1 AND status='delivered') AS entregues,
       (SELECT COUNT(*) FROM lucky_wins WHERE guild_id=$1 AND status='pending' AND validated_at IS NULL) AS pendentes,
       (SELECT COUNT(*) FROM lucky_wins WHERE guild_id=$1 AND winner_dm_pending AND winner_dm_attempts>=$2) AS falhas,
       (SELECT maintenance FROM lucky_settings WHERE guild_id=$1) AS maintenance''', guild_id, config.DM_MAX_TENTATIVAS)


async def evento(pool, guild_id, kind, actor_id=None, opening_id=None, detail=''):
    await pool.execute('INSERT INTO lucky_events_v4(guild_id,opening_id,actor_id,kind,detail) VALUES($1,$2,$3,$4,$5)',
                       guild_id, opening_id, actor_id, kind, str(detail)[:500])


def chances(catalogo, estoque):
    nominal = sum((Decimal(str(p['chance'])) for p in catalogo.values() if p['ativo']), Decimal(0))
    disponivel = sum((Decimal(str(p['chance'])) for c,p in catalogo.items() if p['ativo'] and estoque.get(c,0)>0), Decimal(0))
    return nominal, disponivel


async def colecionar(pool,guild_id,user_id,codigo):
    if codigo not in config.COLECIONAVEIS_V4:raise ValueError('Colecionável inválido.')
    return bool(await pool.fetchval('INSERT INTO lucky_mementos(guild_id,user_id,code) VALUES($1,$2,$3) ON CONFLICT DO NOTHING RETURNING code',guild_id,user_id,codigo))
