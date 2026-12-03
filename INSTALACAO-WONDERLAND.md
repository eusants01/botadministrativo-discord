# ROYAL — Christmas Wonderland 2026

Atualização baseada no ZIP `botadministrativo-discord (2)(6).zip`. Substitui a página pública e seus scripts, mantém o backend atual do portal, o PostgreSQL e os demais cogs. O pacote contém arquivos completos para substituição (não exige script de atualização). Os assets novos foram organizados em `assets/royal-wonder/`.

## Instalação no repositório existente

1. Faça um backup da versão atual do projeto e do PostgreSQL. Confira se o Git está atualizado e sem alterações locais que possam ser sobrescritas.
2. Extraia o conteúdo do ZIP na **raiz** de `botadministrativo-discord`, junto ao `main.py`. Autorize a substituição dos arquivos indicados. Não crie uma pasta `assets/assets` e não apague os assets antigos.
3. Confira `cogs/cartinhas.py`: foi preservado o ID do canal de cartinhas do ZIP original (`1554189668319502426`). Configure `CANAL_LOGS_CARTINHAS` para um canal privado da equipe, se desejar. O Railway também aceita variáveis de ambiente `CANAL_CARTINHAS`, `CANAL_LOGS_CARTINHAS` e `ROYAL_MAIL_PUBLIC_URL` para essas configurações. Não exponha o `.env` nem tokens.
4. O arquivo `painel.py` já existente continua servindo `royal_site.html` na rota `/`. **Não o renomeie, não o substitua pelo HTML e não execute novamente os atualizadores antigos.**
5. No PowerShell, execute `python -m py_compile main.py painel.py royal_features.py cogs/cartinhas.py`.
6. Verifique as diferenças com `git status` e faça o commit dos arquivos da atualização. O Railway deve iniciar um novo deployment a partir da branch configurada. Aguarde o deployment ativo antes de testar com `Ctrl + F5`.

```powershell
git add royal_site.html cogs/cartinhas.py assets/royal-noel.js assets/royal-noel-fun.js assets/royal-mail.js assets/royal-wonder.js assets/royal-wonder.css assets/royal-wonder/ INSTALACAO-WONDERLAND.md
git commit -m "feat: reformula portal natalino Royal e aprimora correio e perfis"
git push origin main
```

Se o Git rejeitar o push por divergência, não use `--force`: confira as alterações remotas primeiro.

## Integrações e regras preservadas

- Discord OAuth2, membros oficiais, equipe, perfil, publicações, eventos, moderação e Lucky Block continuam usando as APIs existentes.
- Os seis cargos administrativos são os mesmos IDs da versão enviada: Manager, Administrador, Coordenador, Supervisor, Moderador e Estagiário. Os ícones não modificam permissões. Ocupantes são sincronizados pelo Discord.
- Talentos, calendário do Advento e a estética pixel foram removidos da interface pública; dados históricos permanecem intactos. Os mecanismos já existentes de XP web desativado continuam desativados.
- A árvore, jogos e rascunho de cartinhas são locais ao navegador. A caixa postal, entregas e perfis usam o backend real.
- Títulos de Natal são personalizações cosméticas escolhidas pelo usuário, não concessões de cargos ou insígnias administrativas.
- O editor oferece quatro modelos de cartões (Vila Nevada, Bruna, Dourado Royal e Família), seis mensagens prontas e três banners de postagem. O envio real exige autenticação e destinatário selecionado; os destinos são canal, DM ou ambos. Confirmação explícita é exigida para publicação pública.
- A DM utiliza uma arte neutra quando o banner escolhido menciona publicação no canal. Os cartões enviados são renderizados pelo servidor com a identidade autenticada do remetente. A prévia oficial é a referência exata do PNG entregue; a prévia local pode variar em fontes e espaçamentos.
- A migração aditiva `ALTER TABLE ... ADD COLUMN IF NOT EXISTS post_banner` é executada automaticamente na inicialização do sistema de cartinhas. Não apaga registros antigos. O usuário PostgreSQL precisa ter permissão para alterar a tabela existente.
- Mantidos cooldown de 60 segundos, limite de cinco cartas em 24 horas, agendamento, anonimato e preferências de recebimento da configuração fornecida. Não há entrega pública automática se a DM falhar.

## Revisão e testes

- Compilação de todos os Python do ZIP original após as alterações: aprovada.
- Sintaxe dos quatro scripts JavaScript usados pelo portal: aprovada.
- IDs HTML, referências internas e caminhos estáticos dos assets: conferidos.
- 40 PNGs de cartinhas renderizados no servidor em teste local (quatro modelos × cinco adesivos × dois modos de identificação): aprovados.
- Chromium com HTML/CSS/JS incorporados, imagens de teste e respostas simuladas de API: navegação em 1440, 390 e 320 px; abertura do perfil; título animado; seleção de destinatário; envio duplo com banner; árvore; jogo da memória; nenhuma chamada às APIs antigas de XP/insígnias/talentos detectada; nenhum erro JS detectado nos cenários testados.
- Revisão visual inicial realizada com as artes reais; fontes externas não foram carregadas no navegador de teste. O ambiente bloqueou a navegação HTTP direta, por isso o teste utilizou conteúdo incorporado.
- Não houve deploy, envio real de DM ou publicação em canal. A validação completa do OAuth, PostgreSQL e Discord deve ser feita após instalação.

## Teste no Railway

1. Verifique se o log contém `Correio Natalino Royal integrado ao portal`.
2. Acesse o site, entre com Discord e abra a aba Cartinhas. Busque um membro que concorde em receber uma carta de teste. Gere a prévia oficial, selecione DM e envie. Confira o status na caixa postal.
3. Para testar canal, selecione Canal de cartinhas e confirme que o conteúdo será público. Confira se o bot tem permissões para visualizar o canal, enviar mensagens e anexar arquivos.
4. Abra o perfil, altere um título e salve. Abra o perfil público e confira a animação.
5. Confira a aba Ao vivo com uma premiação verdadeira anunciada no Discord. O código do Lucky Block não foi alterado.
