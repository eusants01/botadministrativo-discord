# ROYAL — Christmas Studio 2026

Atualização do portal existente, baseada no `royal_site.html` natalino atualmente no repositório `eusants01/botadministrativo-discord` (blob `c92c3e0c7190821db6ffcda1f2bdd79a33dae4ca`).

## Instalação no VS Code

1. Faça backup do PostgreSQL e das alterações locais. Confira `git status`. Não remova o `painel.py` ou o `royal_features.py`.
2. Extraia os arquivos deste ZIP **na raiz do repositório, junto ao `main.py`**. Não crie uma pasta `assets/assets`. O `royal_site.html` substitui o anterior; os demais arquivos são novos.
3. No terminal, na raiz, execute:

```powershell
python aplicar_backend_royal.py
python -m py_compile main.py painel.py royal_features.py cogs/royal_portal.py
```

O script identifica os trechos exatos das versões consultadas no GitHub. Ele interrompe a operação antes de escrever se os trechos esperados não estiverem presentes; valida a sintaxe dos dois arquivos e salva um backup fora do repositório. Não apaga dados nem executa migrações destrutivas. Pode ser executado novamente sem repetir as alterações. O script altera `painel.py` e `royal_features.py` no seu projeto, sem substituir seus arquivos por versões incompletas.

4. Confira o diff e envie os arquivos:

```powershell
git diff --stat
git add royal_site.html painel.py royal_features.py cogs/royal_portal.py assets/royal-studio.css assets/royal-studio.js aplicar_backend_royal.py INSTALACAO-ROYAL-STUDIO.md
git commit -m "feat: remodela portal Royal Studio e integra conquistas do Lucky Block"
git push origin main
```

5. Confira o novo deploy no Railway. O log esperado é `Royal Studio: mural Lucky Block integrado ao portal`. Teste `/api/royal/lucky-live` no navegador (deve retornar JSON com `wins` e `poll_seconds`). Se a API retornar 503, verifique a conexão do bot, o servidor Discord e o PostgreSQL nos logs.

## Estrutura

```
main.py                       # já existente, sem mudanças
painel.py                     # atualização pontual pelo script
royal_features.py             # atualização pontual pelo script
royal_site.html               # substituição completa
aplicar_backend_royal.py      # atualização do backend
cogs/royal_portal.py          # novo módulo carregado automaticamente pelo main.py
assets/royal-studio.css        # novo visual
assets/royal-studio.js         # novo frontend
assets/royal_next.css          # existente, manter
assets/royal-christmas.css     # existente, manter
assets/royal-christmas/        # existente, manter todas as artes e conteudo.json
```

Não substitua `main.py`, `cogs/lucky_block.py`, as configurações do Lucky Block, o módulo de tickets ou `.env`. O `painel.py` permanece servindo o `royal_site.html`. O novo script JS é carregado apenas pela home atualizada; não precisa apagar o JS anterior ou as páginas legadas.

## Lucky Block ao vivo

A API GET `/api/royal/lucky-live` consulta somente os 30 registros públicos mais recentes da tabela `lucky_wins`, restritos ao servidor configurado no `painel.py`. O critério é `public_message_id IS NOT NULL`, isto é, anúncios cujo envio ao Discord já foi confirmado. A ordem é a do ID da mensagem pública, não do protocolo de abertura. Só mostra membros ainda presentes no cache do servidor e recompensas com nome e raridade conhecidos. Não mostra estoque, chances, ID de comprovante ou ticket. Não cria ganhos, abre caixas, envia DMs nem altera premiações. Prêmios configurados para não gerar anúncio público não passam a ser divulgados pelo site. O mural pode incluir anúncios antigos que foram públicos na época, mesmo se a configuração mudar depois.

O cache compartilhado dura 8 segundos; a interface consulta a cada 20 segundos com a aba visível, ou sob solicitação pelo botão de atualizar. O carregamento inicial preenche o histórico sem uma enxurrada de avisos. Novos anúncios exibem avisos temporários, com opção de silenciar. São notificações dentro do site, não push do sistema operacional ou notificações com o navegador fechado. Se a publicação no Discord falhar, o site aguarda a recuperação pelo bot.

## XP, insígnias e calendário

A home não inclui ranking de XP, insígnias, seletor de insígnias, calendário do Advento nem calendário de eventos. O script desativa as rotas antigas de XP/insígnias do portal e as novas concessões de XP web, incluindo XP por mensagens; os registros anteriores são mantidos no PostgreSQL. O sistema Discord `cogs/insignias_royal.py` permanece intacto. A seleção histórica de insígnias permanece gravada sem ficar editável. Os eventos continuam disponíveis em formato de lista. A árvore pessoal permanece local ao navegador, sem sincronizar com a árvore do Discord.

## Verificação realizada

- Compilação Python dos dois arquivos novos; `node --check` no JavaScript.
- HTML sem IDs duplicados ou links internos quebrados.
- Testes no Chromium com HTML/CSS embutidos e respostas simuladas: navegação, busca, paginação de membros, perfil, salvamento de perfil, mural, aviso de novo ganho, não duplicação, e largura de 390px sem rolagem horizontal.
- Teste simulado da API com cache, filtro de servidor, exclusão de membro ausente e campos públicos restritos.
- Transformações do backend testadas em amostras representativas dos trechos consultados, com validação de sintaxe e idempotência. O script valida novamente os arquivos reais quando executado.

**Limitações:** não foi possível executar o backend completo com as credenciais do Discord e PostgreSQL reais. O Chromium bloqueou navegação para endereços locais; a prévia foi exercitada com dados e rede simulados, sem o CSS legado `royal_next.css` e sem fontes externas. Os testes não comprovam o deploy real no Railway. Nenhuma alteração foi publicada diretamente no GitHub.
