# Fase D: instalação, deploy e rollback

A Fase D depende das Fases A, B e C.

## O que muda

| Item | Mudança |
|---|---|
| `cogs/royal_comunidade.py` | Cog novo, carregado automaticamente pelo `main.py` (que carrega todos os arquivos de `cogs/`). |
| Banco de dados | Na primeira chamada às rotas novas, são criadas as tabelas `royal_arvore_enfeites`, `royal_jogo_partidas` e `royal_conteudo`, com índices. A migração é idempotente e não apaga nada. |
| Dependências | Nenhuma nova. |
| Variáveis de ambiente | Nenhuma nova. |
| Vila 3D | O arquivo do site passa a ser `assets/royal-world/models/vila_royal_blocos.glb`. O decodificador meshopt fica em `vendor/three/addons/libs/`. |

## Antes do deploy

1. Faça backup do Postgres, como na Fase B.
2. Rode os testes. Os testes de backend precisam de um banco isolado.

```bash
ROYAL_TEST_DATABASE_URL=postgresql://usuario@localhost:5432/royal_teste python -m pytest tests -q
python -c "import uvicorn, painel; uvicorn.run(painel.app, port=8765)"   # em outro terminal
for f in a b c d; do python tests/e2e_fase_$f.py http://127.0.0.1:8765; done
```

3. Depois do deploy, confira à mão:
   - pendure um enfeite e retire-o;
   - jogue uma partida até o fim;
   - publique e remova um vídeo de teste com uma conta da equipe;
   - abra a Vila 3D.

## Rollback

- **Código:** use “Redeploy” no deploy anterior, ou `git revert`.
- **Banco:** as tabelas novas ficam sem uso e não atrapalham o código antigo. Se quiser removê-las depois de conferir o backup:

```sql
DROP TABLE IF EXISTS royal_arvore_enfeites, royal_jogo_partidas, royal_conteudo;
```
