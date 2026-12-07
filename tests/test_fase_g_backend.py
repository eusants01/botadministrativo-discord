"""Testes da Fase G: Quiz natalino, Quebra-cabeça de brasões e eventos editoriais.
MOCKS identificados: reaproveita FakeBot/FakeGuild/FakeMember de test_fase_b_backend (Discord simulado).
Uso: ROYAL_TEST_DATABASE_URL=postgresql://... python -m pytest tests/test_fase_g_backend.py -q
"""
from __future__ import annotations

import hashlib
import random
import secrets
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from test_fase_b_backend import DB, ORIGIN, FakeBot, FakeChannel, FakeGuild, FakeMember, FakeRole  # noqa: E402

pytestmark = pytest.mark.skipif(not DB, reason='defina ROYAL_TEST_DATABASE_URL (banco isolado de teste)')


def sessao(c, member):
    import painel
    raw = secrets.token_urlsafe(16)
    c.portal.call(c.pool.execute, "INSERT INTO royal_site_sessions(user_id,token_hash,expires_at) VALUES($1,$2,NOW()+INTERVAL '1 day')",
                  member.id, hashlib.sha256(raw.encode()).hexdigest())
    c.cookies.set('royal_session', painel.signing().dumps({'id': str(member.id), 'secret': raw}))


@pytest.fixture()
def env():
    import asyncpg
    from fastapi.testclient import TestClient
    import painel
    from cogs import royal_comunidade, royal_jogos

    a, b, chefe = FakeMember(10**17 + 41, 'Tatah'), FakeMember(10**17 + 42, 'Kananda'), FakeMember(10**17 + 43, 'Sants')
    for x in (a, b, chefe):
        x.guild_permissions = SimpleNamespace(manage_guild=False)
    chefe.roles = [FakeRole(painel.STAFF[0][1])]
    with TestClient(painel.app) as c:
        pool = c.portal.call(lambda: asyncpg.create_pool(DB, min_size=1, max_size=3))
        for t in ('royal_jogo_partidas', 'royal_site_sessions'):
            c.portal.call(pool.execute, f'DROP TABLE IF EXISTS {t} CASCADE')
        bot = FakeBot(pool, FakeGuild([a, b, chefe], FakeChannel(1), []))
        painel._bot = bot; painel._profile_schema_ready = False
        c.portal.call(royal_comunidade.RoyalComunidade(bot).cog_load)
        jogos = royal_jogos.RoyalJogos(bot); c.portal.call(jogos.cog_load)
        c.portal.call(painel.profile_db)
        c.pool, c.a, c.b, c.chefe, c.jogos = pool, a, b, chefe, royal_jogos
        yield c
        painel._bot = None
        c.portal.call(pool.close)


# ------------------------------------------------------------------ quiz
def test_quiz_nao_revela_resposta_e_confere_no_servidor(env):
    sessao(env, env.a)
    assert env.post('/api/jogos/quiz', json={}).status_code == 403            # sem Origin
    r = env.post('/api/jogos/quiz', json={}, headers=ORIGIN); assert r.status_code == 200, r.text
    d = r.json(); pid = d['id']
    assert d['total'] == 8 and set(d['pergunta']) == {'indice', 'texto', 'opcoes'}   # nada de "correta"
    assert len(d['pergunta']['opcoes']) == 4
    # ordem obrigatória e opção válida
    assert env.post(f'/api/jogos/quiz/{pid}/responder', json={'indice': 1, 'opcao': 0}, headers=ORIGIN).status_code == 409
    assert env.post(f'/api/jogos/quiz/{pid}/responder', json={'indice': 0, 'opcao': 7}, headers=ORIGIN).status_code == 422
    assert env.post(f'/api/jogos/quiz/{pid}/responder', json={'indice': 0, 'opcao': '1'}, headers=ORIGIN).status_code == 422
    perguntas = {q[0]: q[1] for q in env.jogos.PERGUNTAS}
    p = d['pergunta']; acertos = 0
    for i in range(8):
        certa = p['opcoes'].index(perguntas[p['texto']])
        escolha = certa if i % 2 == 0 else (certa + 1) % 4                   # metade certa, metade errada
        r = env.post(f'/api/jogos/quiz/{pid}/responder', json={'indice': i, 'opcao': escolha}, headers=ORIGIN).json()
        assert r['correta'] == certa and r['certo'] == (escolha == certa)
        acertos += r['certo']; assert r['acertos'] == acertos
        if i < 7:
            assert not r['concluido'] and r['proxima']['indice'] == i + 1; p = r['proxima']
    assert r['concluido'] and r['proxima'] is None and 'tempo' in r and acertos == 4
    assert env.post(f'/api/jogos/quiz/{pid}/responder', json={'indice': 8, 'opcao': 0}, headers=ORIGIN).status_code == 409
    rk = env.get('/api/jogos/quiz/ranking').json()
    assert rk['total'] == 8 and rk['ranking'][0]['nome'] == 'Tatah' and rk['ranking'][0]['acertos'] == 4


def test_quiz_partida_de_outra_pessoa_e_id_invalido(env):
    sessao(env, env.a)
    pid = env.post('/api/jogos/quiz', json={}, headers=ORIGIN).json()['id']
    sessao(env, env.b)
    assert env.post(f'/api/jogos/quiz/{pid}/responder', json={'indice': 0, 'opcao': 0}, headers=ORIGIN).status_code == 404
    assert env.post('/api/jogos/quiz/nao-e-uuid/responder', json={'indice': 0, 'opcao': 0}, headers=ORIGIN).status_code == 404


def test_quiz_banco_sem_respostas_repetidas():
    from cogs.royal_jogos import PERGUNTAS, QUIZ_TOTAL
    assert len(PERGUNTAS) >= QUIZ_TOTAL
    for q in PERGUNTAS:
        assert len(q) == 5 and len(set(q[1:])) == 4, q[0]


# ---------------------------------------------------------- quebra-cabeça
def test_embaralhar_brasao_sempre_tem_solucao():
    from cogs.royal_jogos import RESOLVIDO, embaralhar_brasao
    rng = random.Random(7)
    for _ in range(50):
        est = embaralhar_brasao(rng)
        assert sorted(est) == RESOLVIDO and est != RESOLVIDO
        # paridade: inversões (sem o vazio) + distância do vazio até o canto devem ser pares
        seq = [x for x in est if x != 8]
        inv = sum(1 for i in range(8) for j in range(i + 1, 8) if seq[i] > seq[j])
        v = est.index(8); dist = (2 - v // 3) + (2 - v % 3)
        assert (inv + dist) % 2 == 0


def test_brasao_movimentos_validos_e_conclusao(env):
    from cogs.royal_jogos import RESOLVIDO, VIZ
    sessao(env, env.a)
    d = env.post('/api/jogos/brasao', json={}, headers=ORIGIN).json(); pid, est = d['id'], d['pecas']
    vazio = est.index(8)
    longe = next(i for i in range(9) if i not in VIZ[vazio] and i != vazio)
    assert env.post(f'/api/jogos/brasao/{pid}/mover', json={'posicao': longe}, headers=ORIGIN).status_code == 422
    assert env.post(f'/api/jogos/brasao/{pid}/mover', json={'posicao': 'x'}, headers=ORIGIN).status_code == 422
    # força um estado a uma jogada da solução para testar a conclusão
    est = RESOLVIDO[:]; est[8], est[7] = est[7], est[8]                       # vazio em 7
    env.portal.call(env.pool.execute, "UPDATE royal_jogo_partidas SET baralho=$2::jsonb WHERE id=$1::uuid", pid, __import__('json').dumps(est))
    r = env.post(f'/api/jogos/brasao/{pid}/mover', json={'posicao': 8}, headers=ORIGIN).json()
    assert r['concluido'] and r['pecas'] == RESOLVIDO and r['movimentos'] == 1 and 'tempo' in r
    assert env.post(f'/api/jogos/brasao/{pid}/mover', json={'posicao': 7}, headers=ORIGIN).status_code == 409
    rk = env.get('/api/jogos/brasao/ranking').json()['ranking']
    assert rk[0]['nome'] == 'Tatah' and rk[0]['movimentos'] == 1


def test_jogos_exigem_login(env):
    assert env.post('/api/jogos/quiz', json={}, headers=ORIGIN).status_code == 401
    assert env.post('/api/jogos/brasao', json={}, headers=ORIGIN).status_code == 401


def test_limite_de_partidas_por_hora(env):
    sessao(env, env.a)
    env.post('/api/jogos/brasao', json={}, headers=ORIGIN)
    env.portal.call(env.pool.execute, '''INSERT INTO royal_jogo_partidas(id,user_id,jogo,baralho)
        SELECT gen_random_uuid(), $1, 'quiz', '[]'::jsonb FROM generate_series(1,40)''', env.a.id)
    assert env.post('/api/jogos/quiz', json={}, headers=ORIGIN).status_code == 429


# -------------------------------------------------------- eventos editoriais
def test_evento_editorial_validacao_e_status(env):
    agora = datetime.now(timezone.utc)
    ev = {'title': 'Noite do Karaokê', 'description': 'Venha cantar com a Família.',
          'starts_at': (agora - timedelta(minutes=30)).isoformat(), 'ends_at': (agora + timedelta(hours=1)).isoformat(),
          'requisitos': 'Estar no servidor e no canal de voz.', 'premiacao': 'Só diversão.'}
    sessao(env, env.a)
    assert env.post('/api/kingdom/admin/event', json=ev, headers=ORIGIN).status_code == 403   # só equipe
    sessao(env, env.chefe)
    ruim = dict(ev, ends_at=(agora - timedelta(hours=2)).isoformat())
    assert env.post('/api/kingdom/admin/event', json=ruim, headers=ORIGIN).status_code == 422  # termina antes de começar
    ruim = dict(ev, ends_at=(agora + timedelta(hours=1)).replace(tzinfo=None).isoformat())
    assert env.post('/api/kingdom/admin/event', json=ruim, headers=ORIGIN).status_code == 422  # sem fuso
    r = env.post('/api/kingdom/admin/event', json=ev, headers=ORIGIN); assert r.status_code == 200, r.text
    lista = env.get('/api/kingdom/events').json()
    e = next(x for x in lista['events'] if x['title'] == 'Noite do Karaokê')
    assert e['requisitos'].startswith('Estar no servidor') and e['premiacao'] == 'Só diversão.'
    # o servidor manda a hora dele ("agora") para o site decidir "Em andamento" sem depender do relógio do aparelho
    servidor = datetime.fromisoformat(lista['agora'])
    assert datetime.fromisoformat(e['starts_at']) <= servidor <= datetime.fromisoformat(e['ends_at'])
