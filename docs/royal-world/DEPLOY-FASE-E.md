# Fase E: instalação, deploy e rollback

A Fase E depende das Fases A, B, C e D.

## O que muda

| Item | Mudança |
|---|---|
| `cogs/royal_cosmeticos.py` | Cog novo, carregado automaticamente pelo `main.py`. |
| `cogs/royal_quarto.py` | Cog novo, carregado automaticamente. Importa `permitidos` de `royal_cosmeticos` e `conquistas` de `royal_comunidade`. |
| `cogs/royal_comunidade.py` | A contagem de lembranças virou a função `conquistas()`. A rota `/api/colecao/me` continua igual. |
| Banco de dados | Na primeira chamada às rotas novas, são criadas as tabelas `royal_cosmeticos` e `royal_quartos`. A migração é idempotente e não apaga nada. |
| Cargos usados | 1560374403051684012, 1560374401592070235, 1564666295964926142, 1565443626388164790 e 1553852246104477898. Os cargos só são lidos, nunca alterados. |
| Dependências e variáveis | Nenhuma nova. |
| Arquivos estáticos | `assets/royal-world/cosmeticos/`, `assets/royal-world/quarto/`, `css/royal-cosmeticos.css`, `css/royal-quarto.css`, `js/royal-cosmeticos.js`, `js/royal-quarto.js` e o ícone `rw-quarto`. |

**Rotas novas**

- `GET /api/cosmeticos`
- `PUT /api/cosmeticos`
- `GET /api/cosmeticos/de/{id}`
- `GET /api/quarto`
- `PUT /api/quarto`
- `GET /api/quarto/abertos`
- `GET /api/quarto/{id}`

## Antes do deploy

1. Faça backup do Postgres.
2. Rode os testes:

```bash
ROYAL_TEST_DATABASE_URL=postgresql://usuario@localhost:5432/royal_teste python -m pytest tests -q
python -c "import uvicorn, painel; uvicorn.run(painel.app, port=8765)"   # em outro terminal
for f in a b c d e; do python tests/e2e_fase_$f.py http://127.0.0.1:8765; done
```

3. Depois do deploy, confira à mão com uma conta que tenha um dos 5 cargos:
   - equipe o título, a moldura e o banner e abra seu perfil público;
   - monte e salve um quarto com o estandarte do cargo;
   - com outra conta, visite esse quarto pelo botão “Visitar quarto”.

## Rollback

- **Código:** use “Redeploy” no deploy anterior, ou `git revert`.
- **Banco:** as tabelas novas ficam sem uso e não atrapalham o código antigo. Se quiser removê-las depois de conferir o backup:

```sql
DROP TABLE IF EXISTS royal_cosmeticos, royal_quartos;
```
