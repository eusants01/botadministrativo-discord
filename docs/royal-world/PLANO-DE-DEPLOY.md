# ROYAL CHRISTMAS WORLD 2026: plano de deploy (Fases A a I)

Este plano leva tudo à produção no Railway, de uma vez ou fase por fase. As Fases A a G já estão na `main` do GitHub, publicadas por você. As Fases H e I ainda não foram publicadas: o deploy delas só acontece com a sua autorização.

## 1. O que vai para produção

| Fase | Branch | O que muda |
|---|---|---|
| A | `fase-a-royal-christmas-world` | Loader, navegação por áreas, mapa da vila, privacidade dos perfis. Remove o módulo CGEx. |
| B | `fase-b-correio-notificacoes` | Correio V2 (canal e DM), rascunhos, recebidas, central de notificações (5 cargos). |
| C | `fase-c-vila-3d` | Vila 3D (Three.js) e modelos do Blender. |
| D | `fase-d-comunidade` | Vila v2 animada, árvore comunitária, jogo da memória, coleção, Royal TV e museu. |
| E | `fase-e-cosmeticos-quarto` | Cosméticos dos 5 cargos e Meu quarto Royal. |
| F | `fase-f-qa-deploy` | Arte dos cargos animada, desempenho, acessibilidade, cabeçalhos de segurança e verificação de deploy. |
| G | `fase-g-modelos-configuracoes` | Modelos 3D refeitos no Blender (vila v3, Câmara da Lucky, itens do quarto), Configurações, Minha sorte, eventos editoriais, Quiz e Quebra-cabeça de brasões. |
| H + I | `fase-h-i-redesign` | Tema Noite Gelada + dourado no site inteiro, ícones 3D do cabeçalho, herói e intro renderizados no Blender, Royal Radio com 9 faixas, Caça aos enfeites, Trenó Royal e Montagem de presentes. |

**Como as branches se encadeiam:** de A a G, cada branch parte da anterior. A `fase-h-i-redesign` parte da `main` atual do GitHub (15e79fb), que já tem A a G e as suas edições (cartinhas, Lucky e a pasta `utils` restaurada).

**Patch:** o pacote das Fases H e I traz `fases-h-i.patch`, aplicável sobre a `main` atual (15e79fb).

**Variáveis e dependências:** nenhuma variável de ambiente nova e nenhuma dependência nova no `requirements.txt`. Continuam valendo as atuais:
- `DISCORD_CLIENT_ID`, `DISCORD_CLIENT_SECRET` e o Redirect URI do OAuth;
- `ROYAL_SITE_SECRET`;
- `GUILD_ID`;
- URL do Postgres.

## 2. Banco de dados

As migrações rodam sozinhas, na primeira chamada de cada rota. São idempotentes, só criam o que falta e não apagam dados.

| Fase | Tabelas e colunas |
|---|---|
| B | Colunas novas em `royal_cartinhas` (`request_key`, `channel_id`, `template`, `updated_at`), índice único parcial `royal_cartinhas_req_uq` e a tabela `royal_cartinhas_rascunhos`. |
| D | `royal_arvore_enfeites`, `royal_jogo_partidas` e `royal_conteudo`. |
| E | `royal_cosmeticos` e `royal_quartos`. |
| G | Colunas novas em `royal_events`: `ends_at`, `requisitos` e `premiacao`, com valor padrão. Os jogos novos usam a tabela `royal_jogo_partidas` da Fase D. |
| H + I | Nada novo. Os três jogos novos gravam na `royal_jogo_partidas`, com os valores `enfeites`, `treno` e `presentes` na coluna `jogo`. |

## 3. Passo a passo

1. **Backup do Postgres.** Pelo painel do Railway, em Postgres → Backups, ou com:

   ```bash
   pg_dump "$DATABASE_URL" -Fc -f royal-antes-do-natal.dump
   ```

2. **Testes locais.** Use um banco isolado, nunca o de produção:

   ```bash
   ROYAL_TEST_DATABASE_URL=postgresql://usuario@localhost:5432/royal_teste python -m pytest tests -q
   python -c "import uvicorn, painel; uvicorn.run(painel.app, port=8765)"   # em outro terminal
   for f in a b c d e g hi; do python tests/e2e_fase_$f.py http://127.0.0.1:8765; done
   ```

   Resultado esperado: 36 testes de backend e 44 + 20 + 14 + 24 + 31 + 35 + 34 de interface.

3. **Integrar na `main`.** Abra um PR de `fase-h-i-redesign` para a `main` (ou aplique o patch acumulado) e faça o merge.
4. **Deploy.** O Railway publica a `main`. Acompanhe o log até aparecer `📦 Cog carregado` para estes cogs:
   - `royal_comunidade`;
   - `royal_jogos`;
   - `royal_cosmeticos`;
   - `royal_quarto`;
   - `cartinhas`;
   - `pings`.
5. **Verificação automática.** O script só faz GET, sem login:

   ```bash
   python ferramentas/verificar_deploy.py https://botadministrativo-discord-production.up.railway.app
   ```

   Ele precisa terminar com “Tudo certo.”.
6. **Verificação manual.** Leva uns 10 minutos, com uma conta da equipe e uma conta comum:

   | Área | O que conferir |
   |---|---|
   | Página inicial | O loader sai sozinho e o “Pular” funciona. |
   | Celular | A barra inferior abre todas as áreas. |
   | Mundo | Abre a Vila 3D e a animação roda. Com a conexão fraca, cai no mapa 2D. |
   | Correio | Mande uma cartinha de teste para você mesmo, em canal e DM, e confira a mensagem V2 no Discord. |
   | Notificações | Ative e desative um aviso e confira o cargo no Discord. |
   | Árvore | Pendure um enfeite e retire-o. |
   | Visual (Fase H) | O cabeçalho mostra os ícones 3D. Na primeira visita pelo computador, o filme da mansão roda e o “Pular” funciona. Os destinos da vila abrem as áreas. |
   | Royal Radio | Dê play, pule para a próxima faixa e abra a lista. |
   | Jogos | Jogue os seis jogos até o fim e confira o placar: Memória, Quiz, Quebra-cabeça, Caça aos enfeites, Trenó (45 s) e Montagem de presentes. |
   | Eventos | Pela conta da equipe, publique um evento de teste com banner, término, requisitos e premiação; confira o filtro “Em andamento” e apague-o. |
   | Lucky | Abra a Câmara 3D e a demonstração. Em “Minha sorte”, confira a lista e o pedido de entrega com um presente real pendente (se houver). |
   | Configurações | Desligue a neve, troque a qualidade e recarregue: tudo deve continuar como você deixou. |
   | Meu perfil, com um dos 5 cargos | Equipe título, moldura e banner. O banner animado deve tocar. |
   | Meu quarto | Monte, salve e visite o quarto pela outra conta. |
   | Royal TV | Publique e remova um vídeo de teste (conta da equipe). |

7. **Acompanhamento nas primeiras 24 h.** Olhe os logs do Railway atrás de `ERROR`, de `royal.quarto`, `royal.cosmeticos`, `royal.comunidade` e das rotas `/api/jogos/`, e de respostas 5xx.

## 4. Rollback

| Situação | O que fazer |
|---|---|
| Erro visual ou de JS | No Railway, use “Redeploy” no deploy anterior. O HTML é `no-store` e os arquivos usam `?v=`, então todo mundo volta na hora. |
| Erro em rota nova | Use o mesmo Redeploy. As tabelas novas ficam paradas e não atrapalham o código antigo. |
| Precisa desfazer o banco | Restaure o backup do passo 1. Também é possível remover só as tabelas novas: `DROP TABLE IF EXISTS royal_cosmeticos, royal_quartos, royal_arvore_enfeites, royal_jogo_partidas, royal_conteudo;` As colunas novas de `royal_events` podem ficar: o código antigo não as lê. |

**O rollback não mexe em cargos do Discord:** o portal só lê os cargos. A única exceção é a central de notificações, que liga e desliga cargos de aviso quando a própria pessoa pede.

## 5. Depois do Natal (opcional)

- **Content-Security-Policy:** comece em modo `Report-Only`, liberando:
  - `'self'`;
  - o hash do script inline do loader e o do importmap (o do loader mudou na Fase G, por causa das preferências);
  - `frame-src` para `www.youtube-nocookie.com` e `player.twitch.tv`;
  - `img-src` para `cdn.discordapp.com` e `media.discordapp.net`.

  Depois de uma semana sem relatos, passe para o modo valendo.
- **Fontes:** reduzir as fontes ajudaria o LCP no celular (veja o relatório da Fase F, seção 2).
- **Fim da temporada:** para desligar o tema de Natal, basta esconder as áreas no `royal-world.js`. As tabelas e os cosméticos continuam guardados para 2027.
