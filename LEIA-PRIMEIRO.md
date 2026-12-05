# Fase A: instalação, deploy e rollback

## Requisitos

- **Para produção:** nada novo. As dependências continuam as de `requirements.txt`: Python 3.11+, discord.py, FastAPI e asyncpg.
- **Para testes (opcional):**
  - `pip install pytest httpx playwright`
  - `python -m playwright install chromium`
- **Banco de dados:** nenhuma migração nova. As colunas `is_public` e `suspended` já são criadas por `royal_features.initialize`.
- **Variáveis de ambiente no Railway:** nenhuma nova. As que já existem continuam iguais:

| Variável | Observação |
|---|---|
| `DISCORD_TOKEN` | |
| `DATABASE_URL` | |
| `DISCORD_CLIENT_ID` | |
| `DISCORD_CLIENT_SECRET` | |
| `DISCORD_REDIRECT_URI` | |
| `ROYAL_SITE_SECRET` | mínimo de 32 caracteres |
| `GUILD_ID` | opcional |

## Aplicar no seu repositório local

1. Faça backup do repositório: `git stash` ou uma cópia da pasta.
2. Crie uma branch para a fase: `git checkout -b fase-a-royal-christmas-world`.
3. Copie os arquivos do ZIP por cima do repositório, mantendo os caminhos. A lista completa está em `MANIFEST.txt`.
4. Confira o que mudou: `git status` e `git diff --stat`.
5. Faça o commit com a mensagem de `COMMIT_MSG.txt`: `git add -A && git commit -F COMMIT_MSG.txt`.

## Testar antes de publicar

```bash
python -m py_compile painel.py royal_features.py main.py
node --check assets/royal-world/js/royal-world.js assets/royal26/royal26.js

# backend (banco ISOLADO, nunca o de produção)
ROYAL_TEST_DATABASE_URL=postgresql://usuario@localhost:5432/royal_teste python -m pytest tests/test_fase_a_backend.py -q

# navegador: em um terminal suba o portal sem bot…
python -c "import uvicorn, painel; uvicorn.run(painel.app, port=8765)"
# …e em outro rode os testes
python tests/e2e_fase_a.py http://127.0.0.1:8765
```

## Deploy no Railway

Só faça o deploy quando decidir.

1. Envie a branch: `git push -u origin fase-a-royal-christmas-world`.
2. Abra um PR para a `main` e revise o diff.
3. Faça o merge. O Railway publica a `main` automaticamente.
4. Depois do deploy, confira:
   - A home abre e a tela de abertura sai sozinha.
   - O login pelo Discord funciona.
   - `/membro/<slug>` continua com as prévias (OG).
   - `#cartoes`, `#lucky` e `#eventos` abrem as áreas certas.
   - Abra o site numa aba anônima e com o cache limpo. Os assets usam `?v=2026.12.05`.

## Rollback

- **Pelo Railway:** use “Redeploy” no deploy anterior. É imediato e não mexe no banco.
- **Pelo Git:** `git revert <hash do merge>` seguido de `git push`.
- **Banco de dados:** não precisa de rollback. A Fase A não altera o esquema nem os dados.
