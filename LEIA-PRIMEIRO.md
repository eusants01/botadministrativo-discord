# Fase B: instalação, deploy e rollback

A Fase B **depende da Fase A**. Se a Fase A ainda não foi aplicada, aplique os dois pacotes em ordem: primeiro A, depois B.

## O que muda no servidor

- **Dependências:** nenhuma nova.
- **Variáveis de ambiente:** nenhuma nova. A variável `CARTINHAS_CHANNEL_ID`, que já existia, continua opcional.
- **Banco de dados:** a migração roda sozinha na primeira chamada às rotas de cartinhas, pelo `SCHEMA` do cog. Ela é idempotente: pode rodar mais de uma vez sem problema.
  - Em `royal_cartinhas`: as colunas `request_key`, `channel_id`, `template` e `updated_at`, e o índice único parcial `royal_cartinhas_req_uq`.
  - A tabela nova `royal_cartinhas_rascunhos`.
  - Nenhuma tabela ou dado é apagado. As linhas antigas ficam com `request_key` nulo.
- **Rotas novas:**

| Rota | Função |
|---|---|
| `GET /api/cartinhas/recebidas` | caixa postal |
| `GET /api/cartinhas/rascunhos` | lista os rascunhos |
| `POST /api/cartinhas/rascunhos` | salva um rascunho |
| `DELETE /api/cartinhas/rascunhos/{id}` | apaga um rascunho |
| `GET /api/notificacoes` | estado atual das notificações |
| `POST /api/notificacoes` | altera as notificações |

- **Rota alterada:** `POST /api/cartinhas/enviar` passa a aceitar `modo` igual a `ambos`, além de `chave`, `modelo` e `banner`. Ela continua compatível com o site antigo.

## Antes do deploy

1. **Backup do banco.** No Railway: Postgres → Backups → criar backup. Ou, pelo terminal: `pg_dump "$DATABASE_URL" -Fc -f royal-antes-fase-b.dump`.
2. **Testes locais** (sempre num banco isolado):

```bash
ROYAL_TEST_DATABASE_URL=postgresql://usuario@localhost:5432/royal_teste python -m pytest tests -q
python -c "import uvicorn, painel; uvicorn.run(painel.app, port=8765)"   # em outro terminal
python tests/e2e_fase_a.py http://127.0.0.1:8765
python tests/e2e_fase_b.py http://127.0.0.1:8765
```

3. **Envio de teste recomendado.**
   1. Faça o deploy num ambiente de testes do Railway, ou aponte `!cartinhascanal` para um canal privado da equipe.
   2. Envie uma cartinha nos três modos: canal, DM e ambos.
   3. Envie uma anônima e confira que o remetente não aparece.
   4. Feche a DM de uma conta de teste e envie no modo “ambos”: o canal deve receber e a DM deve aparecer como falha.
   5. No site, alterne um cargo de notificação e confirme a mudança no Discord.

## Deploy e rollback

- **Deploy:** igual ao da Fase A (branch → PR → merge → Railway).
- **Rollback do código:** use “Redeploy” no deploy anterior, ou `git revert`.
- **Rollback do banco:** não é necessário. As colunas novas são ignoradas pelo código antigo.
  - Se ainda assim quiser remover as estruturas novas, rode o SQL abaixo depois de conferir o backup:

```sql
DROP INDEX IF EXISTS royal_cartinhas_req_uq;
DROP TABLE IF EXISTS royal_cartinhas_rascunhos;
```
