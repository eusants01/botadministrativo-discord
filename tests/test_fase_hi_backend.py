"""Testes das Fases H e I: Caça aos enfeites, Trenó Royal e Montagem de presentes.
MOCKS identificados: reaproveita FakeBot/FakeGuild/FakeMember de test_fase_b_backend (Discord simulado).
Uso: ROYAL_TEST_DATABASE_URL=postgresql://... python -m pytest tests/test_fase_hi_backend.py -q
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_fase_b_backend import DB, ORIGIN  # noqa: E402
from test_fase_g_backend import env, sessao  # noqa: E402,F401  (mesma montagem: cogs reais + Discord simulado)

pytestmark = pytest.mark.skipif(not DB, reason='defina ROYAL_TEST_DATABASE_URL (banco isolado de teste)')


def _baralho(env, pid):
    return json.loads(env.portal.call(env.pool.fetchval, 'SELECT baralho FROM royal_jogo_partidas WHERE id=$1::uuid', pid))


# ------------------------------------------------------------- caça aos enfeites
def test_enfeites_quente_frio_e_conclusao(env):
    from cogs.royal_jogos import ENF_COL, ENF_LIN, distancia_enfeite
    sessao(env, env.a)
    d = env.post('/api/jogos/enfeites', json={}, headers=ORIGIN).json(); pid = d['id']
    assert (d['linhas'], d['colunas'], d['total']) == (ENF_LIN, ENF_COL, 6) and 'escondidos' not in d
    esc = {int(k): v for k, v in _baralho(env, pid).items()}
    vazia = next(c for c in range(ENF_LIN * ENF_COL) if c not in esc)
    r = env.post(f'/api/jogos/enfeites/{pid}/cavar', json={'celula': vazia}, headers=ORIGIN).json()
    assert r['achou'] is False and r['distancia'] == distancia_enfeite(vazia, list(esc)) and 'tipo' not in r
    assert env.post(f'/api/jogos/enfeites/{pid}/cavar', json={'celula': vazia}, headers=ORIGIN).status_code == 409  # já cavada
    assert env.post(f'/api/jogos/enfeites/{pid}/cavar', json={'celula': 99}, headers=ORIGIN).status_code == 422
    for i, (c, tipo) in enumerate(esc.items()):
        r = env.post(f'/api/jogos/enfeites/{pid}/cavar', json={'celula': c}, headers=ORIGIN).json()
        assert r['achou'] and r['tipo'] == tipo and r['achados'] == i + 1
    assert r['concluido'] and r['cavadas'] == 7 and 'tempo' in r
    rk = env.get('/api/jogos/enfeites/ranking').json()['ranking']
    assert rk[0]['nome'] == 'Tatah' and rk[0]['cavadas'] == 7


def test_distancia_manhattan():
    from cogs.royal_jogos import distancia_enfeite
    assert distancia_enfeite(0, [8]) == 2      # (0,0) → (1,1) numa grade de 7 colunas
    assert distancia_enfeite(34, [0, 33]) == 1


# ------------------------------------------------------------- trenó Royal
def test_treno_simulacao_deterministica():
    from cogs.royal_jogos import TRENO_TICKS, treno_objetos, treno_simular
    objs = treno_objetos(424242)
    assert objs == treno_objetos(424242) and all(0 <= f < 3 for _, f, _ in objs)
    # piloto perfeito: vai sempre para a faixa do próximo presente que não colide com chaminé
    movs, faixa = [], 1
    for chega, f, tipo in objs:
        if tipo == 'p' and f != faixa and chega - 1 > (movs[-1][0] if movs else -1):
            perigo = any(c == chega and ff == f and t == 'c' for c, ff, t in objs)
            if not perigo:
                movs.append([chega - 1, f]); faixa = f
    res = treno_simular(424242, movs)
    assert res['pontos'] > 0 and res['fim'] == TRENO_TICKS or res['vidas'] == 0
    with pytest.raises(ValueError):
        treno_simular(1, [[5, 1], [5, 2]])          # ticks repetidos
    with pytest.raises(ValueError):
        treno_simular(1, [[5, 7]])                  # faixa inexistente
    with pytest.raises(ValueError):
        treno_simular(1, [['5', 1]])


def test_treno_pontuacao_vem_do_servidor(env, monkeypatch):
    from cogs import royal_jogos
    sessao(env, env.a)
    d = env.post('/api/jogos/treno', json={}, headers=ORIGIN).json()
    assert d['ticks'] == 450 and d['semente'] > 0
    # corrida enviada cedo demais (o servidor confere o tempo mínimo)
    r = env.post(f"/api/jogos/treno/{d['id']}/fim", json={'movimentos': []}, headers=ORIGIN)
    assert r.status_code == 422 and 'rápido' in r.json()['detail']
    # simula 50 s depois do início
    env.portal.call(env.pool.execute, "UPDATE royal_jogo_partidas SET iniciado_em = now() - interval '50 seconds' WHERE id=$1::uuid", d['id'])
    esperado = royal_jogos.treno_simular(d['semente'], [[10, 0], [80, 2]])
    r = env.post(f"/api/jogos/treno/{d['id']}/fim", json={'movimentos': [[10, 0], [80, 2]], 'pontos': 9999}, headers=ORIGIN).json()
    assert r['pontos'] == esperado['pontos'] and r['vidas'] == esperado['vidas']   # "pontos" do cliente é ignorado
    assert env.post(f"/api/jogos/treno/{d['id']}/fim", json={'movimentos': []}, headers=ORIGIN).status_code == 409
    rk = env.get('/api/jogos/treno/ranking').json()['ranking']
    assert rk[0]['pontos'] == esperado['pontos']


# ------------------------------------------------------------- montagem de presentes
def test_presentes_ordem_validacao_e_placar(env):
    sessao(env, env.a)
    d = env.post('/api/jogos/presentes', json={}, headers=ORIGIN).json(); pid = d['id']
    pedidos = _baralho(env, pid)
    assert d['pedido'] == pedidos[0] and d['total'] == 6 and set(d['opcoes']) == {'caixa', 'fita', 'enfeite'}
    assert env.post(f'/api/jogos/presentes/{pid}/montar', json={'indice': 0, 'caixa': 'roxa', 'fita': 'dourada', 'enfeite': 'sino'}, headers=ORIGIN).status_code == 422
    assert env.post(f'/api/jogos/presentes/{pid}/montar', json={'indice': 3, **pedidos[0]}, headers=ORIGIN).status_code == 409
    for i, ped in enumerate(pedidos):
        errado = dict(ped, caixa=next(c for c in ('azul', 'vermelha', 'verde', 'dourada') if c != ped['caixa']))
        r = env.post(f'/api/jogos/presentes/{pid}/montar', json={'indice': i, **(ped if i % 3 else errado)}, headers=ORIGIN).json()
        assert r['certo'] == bool(i % 3) and r['correto'] == ped
    assert r['concluido'] and r['acertos'] == 4 and r['pedido'] is None
    rk = env.get('/api/jogos/presentes/ranking').json()
    assert rk['ranking'][0]['acertos'] == 4 and rk['total'] == 6


def test_jogos_novos_exigem_login_e_origem(env):
    for rota in ('/api/jogos/enfeites', '/api/jogos/treno', '/api/jogos/presentes'):
        assert env.post(rota, json={}, headers=ORIGIN).status_code == 401
    sessao(env, env.b)
    for rota in ('/api/jogos/enfeites', '/api/jogos/treno', '/api/jogos/presentes'):
        assert env.post(rota, json={}).status_code == 403          # sem Origin
