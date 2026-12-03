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
