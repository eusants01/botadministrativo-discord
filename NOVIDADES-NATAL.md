# Portal Royal: Vila de Natal 2026

Nova versão do visual e das funções do portal (`royal_site.html`). O backend Python, as rotas e as APIs continuam iguais.

## Arquivos

| Arquivo | O que é |
| --- | --- |
| `royal_site.html` | Página reescrita, com abas: Início, Família, Vila de Natal, Comunidade e Meu perfil |
| `assets/royal-noel.css` | Visual novo: tema claro de cartão de Natal, modo "Noite Feliz" e detalhes em pixel art |
| `assets/royal-noel.js` | Núcleo do site: abas, Discord, eventos, diário, talentos, Lucky ao vivo, perfil, recados e administração |
| `assets/royal-noel-fun.js` | Funções natalinas que rodam no navegador |

Os arquivos antigos (`royal-studio.*`, `royal-christmas.*`, `royal_next.*`) não são mais carregados, mas continuam na pasta. Você pode apagá-los depois de testar.

## Novidades

- **Abas de verdade:** cada parte do site tem seu próprio endereço, como `#advento`, `#amigo-secreto` e `#cartoes`. Os endereços antigos (`#membros`, `#eventos`, `#meu-perfil`, `#ao-vivo`…) continuam funcionando.
- **Contagem regressiva** para o Natal no horário de Brasília. Depois do Natal, ela conta até o Ano Novo.
- **Calendário do Advento:** 24 janelinhas, uma por dia de dezembro. Cada uma traz uma curiosidade, um desafio ou um atalho para o site.
- **Amigo secreto:** para montar a lista, dá para importar os personagens ou os integrantes do Discord. Casais não se tiram (opção que pode ser desligada). Cada pessoa recebe um link próprio (`#revelar=…`) que mostra só quem ela tirou.
  - O link é embaralhado, não criptografado. Serve para manter a surpresa, não para guardar segredo de verdade.
- **Cartões de Natal:** 4 modelos e adesivos. Você escreve a mensagem e baixa em PNG.
- **Minha árvore:** é só tocar para pendurar 8 tipos de enfeite. Tem pisca-pisca e dá para baixar a foto da árvore.
- **Jogos:**
  - Trenó Royal: pegar presentes, com controle pelo teclado ou pelo toque.
  - Quiz da Família: gerado a partir da lista de personagens.
  - Memória.
- **Rádio Royal:** caixinha de música com Jingle Bells, Noite Feliz, We Wish You a Merry Christmas e Deck the Halls. O som é gerado no navegador, sem arquivos de áudio.
- **Busca do Floquinho:** abre com Ctrl+K ou `/` e procura abas, personagens e integrantes.
- **Modo Noite Feliz:** tema escuro, que fica salvo no navegador.
- No perfil de um membro, o botão **"Mandar cartão"** abre o criador de cartões já com o nome da pessoa.

Advento, amigo secreto, árvore, recordes e tema ficam salvos no `localStorage`. Ou seja, valem só para aquele navegador e não mudam nada no Discord nem no banco de dados.

## Personalizar

- **Cores:** variáveis no início de `assets/royal-noel.css`. O tema claro fica em `html[data-theme=dia]` e o escuro em `html[data-theme=noite]`.
- **Textos do Advento:** lista `ADVENT` em `assets/royal-noel-fun.js`.
- **Mensagens sugeridas dos cartões:** lista `MSGS`.
- **Casais do amigo secreto:** lista `COUPLES`.
- **Músicas:** lista `SONGS`.
- **Personagens:** seção `#personagens` do HTML. O quiz e a busca leem os nomes direto dali.

---
## v3 (03/12/2026): menu, carregamento, Correio Natalino
Arquivos novos/alterados: `royal_site.html`, `assets/royal-noel.js`, `assets/royal-noel-fun.js` e a pasta inteira `assets/noel/`
(v3.css, v3.js, cards.js, fonts.css, fonts/, vendor/ com GSAP, ScrollTrigger e canvas-confetti, tudo autohospedado).
- Menu flutuante com painéis; no celular vira barra inferior.
- Tela de carregamento: texto em `royal_site.html` (#royal-loader) e tempo mínimo em `assets/noel/v3.js` (MIN).
- Cartas: modelos em `assets/noel/cards.js` (objeto T), mensagens em CATS.
- As fontes agora são locais: não dependem do Google Fonts (era o que quebrava os acentos no PNG).

## v3.1
- **Cartinhas** (`cogs/cartinhas.py`): monte a cartinha em Cartões e envie no canal de cartinhas (marcando alguém) ou na DM. Defina o canal com `!cartinhascanal #canal` (ou `CARTINHAS_CHANNEL_ID`). Comandos: `!cartinhasdm sim|nao`, `!cartinhasbloquear/!cartinhasliberar @pessoa`, `!cartinhasquem <id da mensagem>`. Proteções: login, CSRF, limite por hora/dia, imagem revalidada, sem @everyone/cargos, opt-out de DM.
- **Bug de atualização constante** corrigido (o efeito de revelar reagia ao relógio da contagem).
- **Floquinho** novo, vetorial e animado. Estética pixel removida do site.
- **Personagens** saiu de Família e foi para Comunidade.
- **Rádio Royal**: 5 faixas originais sintetizadas (lobby, batalha, trenó, Noite Feliz, chefe final), com baixo, bateria e guizos.

## v3.2
- **Cabeçalho novo**: faixa de neve com borda de nuvem, logo com gorro, enfeites balançando, trenó do Floquinho que cruza a tela e botão "Entrar" em estilo adesivo. Funciona no modo noite e no celular.
- **30 ícones exclusivos** desenhados para o site (casa, família, árvore, correio, coroa, coroa de Natal, globo de neve, advento, presente, bolinha, controle, rádio, confete, cupcake, Lucky Block, ao vivo, polaroid, TV, headset...). Cada um anima ao passar o mouse ou quando a aba está ativa (`assets/noel/header.css` e `header.js`; o desenho está no sprite `#ic-sprite` dentro do `royal_site.html`).
- **Removidos**: abas Personagens e Talentos (menu, rodapé, busca, quiz e painel da equipe) e o cargo Organizador de Leilões (`painel.py`). As rotas de talentos no `royal_features.py` continuam existindo no servidor, mas nada no site chama elas.
- **Cartinhas**: canal padrão 1554189668319502426. A mensagem sai assim: `## <a:05_christmas:1578141616579944698> Feliz Natal @pessoa` + `@remetente enviou uma cartinha para você!` e a imagem anexada. O emoji pode ser trocado pela variável `CARTINHAS_EMOJI`.

## v4 (03/12/2026): site refeito do zero
Arquivos: `royal_site.html`, `painel.py` (só as linhas das prévias do `/membro/...`) e a pasta nova `assets/royal26/`
(`royal26.css`, `royal26.js`, `fonts/` e `img/`). Nada do bot, das rotas ou do banco mudou.
- **Visual cinematográfico**: hero em tela cheia com 4 cenas que trocam sozinhas, miniaturas na lateral, varal de luzes piscando, neve que reage ao mouse e à rolagem, trenó cruzando o céu e contagem regressiva para a meia-noite de Natal (Brasília).
- **Fontes próprias, todas locais**: Fraunces (títulos), Cinzel (rótulos), Pinyon Script (caligrafia), Manrope (texto) e Mountains of Christmas (detalhes).
- **Dados reais do Discord** em todas as seções: membros oficiais e influencers (`/api/royal`), equipe e apoio, Lucky Blocks ao vivo com faixa rolante e aviso de novas raridades, agenda com confirmação de presença, mural, aniversariantes.
- **Perfis**: clicar em alguém abre o perfil com reações, seguir, recados e “Mandar cartinha”. Links `/membro/slug` abrem o perfil direto.
- **Meu perfil**: editor completo (título, frase, cor, moldura, efeito, aniversário, público/privado) com prévia ao vivo, notificações e aprovação de recados.
- **Correio Natalino**: 4 modelos redesenhados com brasão, azevinho e as fontes novas; no canal dá para marcar alguém (opcional); na DM é obrigatório.
- **Galeria** com todos os banners da temporada e visualização ampliada (setas, teclado e deslizar no celular). **Royal TV** toca os vídeos de `assets/royal-christmas/conteudo.json` (YouTube/Twitch).
- Sininhos opcionais (botão de som no topo), respeita “reduzir movimento” do sistema, menu em folha no celular.
- Imagens convertidas para WebP: os banners PNG de ~3 MB viraram arquivos de 150–400 KB.

## v4.1 (03/12/2026): cargos novos, lofi, estúdio de cartinhas e árvore da Família
- **Cargos** (`painel.py`): Diretor Geral, Administrador Geral, Coordenador Executivo, Supervisor Interno, Moderador e Auxiliar Administrativo; apoio: Analista Institucional (responsável pelas Famílias do E.B). Ícones de cargo em `assets/royal26/img/role-*.webp`.
- **Contribuidores**: `/api/royal` agora devolve `contribuidores` (cargo 1566514909267894352).
- **Família**: três abas (Staff, Membros oficiais, Contribuidores). Cada pessoa é um enfeite pendurado; o escolhido aparece no destaque à esquerda, que troca sozinho a cada 7 s enquanto a seção está na tela.
- **Cartinhas no canal**: o bot posta **só a imagem**, sem texto e sem marcação (`cogs/cartinhas.py`). A DM continua com a mensagem de entrega.
- **Estúdio de cartinhas**: 10 modelos (Dourado Royal, Aurora Boreal, Pergaminho, Vila Nevada, Bengala Doce, Noite Feliz, Biscoito de Gengibre, Globo de Neve, Lareira, Laço de Presente), passo a passo em 4 etapas, inclinação 3D da carta, animação do envelope ao enviar e caixa de saída.
- **Lofi de Natal** (`assets/royal26/audio/lofi-natal.mp3`, 1min48s, em loop): composto e sintetizado do zero, com o refrão de Jingle Bells e Deck the Halls (domínio público). Disco no canto inferior esquerdo e botão de som no topo. O navegador só deixa tocar depois de um clique; a escolha fica salva. Para recriar ou mudar: `python ferramentas/compor_lofi.py`.
- Ícones do site trocados pelo pacote escuro (`ic2-*.webp`, recortados de `icones.png`).
