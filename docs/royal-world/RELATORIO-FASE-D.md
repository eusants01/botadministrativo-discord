# ROYAL CHRISTMAS WORLD 2026: relatório da Fase D e da vila v2

- **Branch:** `fase-d-comunidade`, por cima da Fase C.
- **Produção:** nada foi publicado.

## 1. Vila v2 em blocos, animada

**Pedido:** você pediu um novo modelo animado no estilo dos jogos de blocos, mantendo a mesma proporção. A vila foi feita no Blender 5.3 do seu PC pelo script `blender/scripts/vila_royal_blocos.py`.

**Planta mantida**
- As mesmas 8 construções, nas mesmas posições e tamanhos da v1.
- O brasão oficial e o retrato oficial da Bruna continuam na mansão.

**Visual novo**
- **Peças:** blocos com chanfro e telhados de cunhas. A placa de neve é quadriculada.
- **Árvores e postes:** pinheiros em camadas de blocos e postes em blocos.
- **Cores:** plástico liso, com cores saturadas e sombreamento plano.
- **Sem material de terceiros:** nenhum logotipo, personagem ou textura vinda de outro jogo.

**Animações (27 clipes em loop de 10 s)**
- estrela da árvore;
- Lucky Block dourado diante da Câmara dos Tesouros;
- fumaça das chaminés;
- trenó com rena dando a volta na praça;
- antena do estúdio;
- luzes da praça piscando;
- bandeira do conselho;
- boneco de neve acenando.

**Comportamento no site**
- Com movimento reduzido, a vila fica parada.
- No modo leve (celular), a animação roda a no máximo 30 quadros por segundo.

**Desempenho**

| Item | v1 | v2 |
|---|---|---|
| Triângulos | 9,7 mil | cerca de 28 mil |
| Draw calls | 69 | 194 |
| GLB no site | 280 KB | 466 KB |
| Decodificador meshopt | não usa | 25 KB |

- Os triângulos continuam dentro do orçamento de 50 mil.
- O decodificador meshopt é baixado só quando a pessoa ativa o 3D.
- As draw calls sobem porque cada peça animada é um objeto separado.

**A árvore central agora é um destino:** no mapa 2D e no 3D, clicar nela leva à Árvore comunitária.

**Arquivo antigo:** a v1 saiu de `assets/` e continua só como histórico em `blender/`.

## 2. Fase D

### Árvore comunitária (área nova)

**Como funciona**
- Uma árvore em SVG com 48 galhos e 7 tipos de enfeite: bola, laço, sino, estrela, borboleta, presente e coroa.
- O enfeite pode levar uma mensagem de até 120 caracteres, sem links nem menções.
- **O nome de quem pendurou só aparece com consentimento.**
- O painel mostra quantos enfeites já estão na árvore do Discord (Lucky Blocks), só para leitura.

**Regras no servidor (PostgreSQL)**
- No máximo 3 enfeites por pessoa e um intervalo de 20 s entre eles.
- Um galho só pode ter um enfeite. Se duas pessoas tentarem o mesmo galho ao mesmo tempo, a segunda recebe 409.
- Só quem pendurou ou a equipe pode retirar um enfeite (moderação).
- A lista se atualiza a cada 45 s enquanto a área está aberta, e o painel mostra o horário da última atualização.

**Acessibilidade:** dá para escolher o galho só pelo teclado (Tab, setas e Enter), e a árvore também aparece em lista de texto.

### Royal Games: memória natalina

**Validação no servidor**
- O baralho fica no servidor e o navegador só recebe o símbolo da carta virada.
- Jogadas e conclusão são conferidas com a partida travada no banco.
- Cada pessoa só joga as próprias partidas.
- Limites: 20 partidas por hora, e cada partida expira em 1 h.

**Placar:** mostra os 10 melhores integrantes atuais, só pelo nome.

**Recompensa:** só cosmética, o Patinho Natalino da coleção.

**Interface**
- Instruções, botões Pausar e Nova partida, e controle pelo teclado com setas e Enter.
- O jogo pausa sozinho ao sair da área.
- Visitantes sem login jogam em **modo treino**, sem registro e sem placar.

### Coleção de lembranças (área nova)

As 6 lembranças pedidas são calculadas no servidor a partir do que a pessoa realmente fez. Nada vem do navegador.

| Lembrança | Como conseguir |
|---|---|
| Coroa de Inverno | primeiro enfeite na árvore |
| Borboleta da Tatah | enfeite de borboleta |
| Melodia da Kananda | confirmar presença em um evento |
| Lembrança da Bruna | cartinha no modelo Carta da Bruna |
| Patinho Natalino | concluir o jogo da memória |
| Memórias do Golgos | 3 cartinhas enviadas |

- **Coleção do Discord preservada:** a coleção natalina das Lucky Blocks aparece só para leitura, com os enfeites da oficina e do calendário.
- **Sem vantagem:** nenhuma lembrança mexe em sorteios ou chances.

### Royal TV e Museu Royal

**Royal TV**
- Categorias, busca e lista.
- O iframe só carrega quando a pessoa clica num vídeo, sempre pelo `youtube-nocookie` ou pelo player da Twitch.
- Os links são validados no servidor: só YouTube e Twitch.
- Os itens falsos de “em breve” foram removidos. Agora aparece “Nenhum vídeo publicado ainda”.

**Museu**
- O acervo atual foi mantido: 14 artes, agora com categoria.
- Novidades: filtros, busca, lightbox com zoom no ponto tocado, setas do teclado e gesto de deslizar.

**Publicação pela equipe**
- A equipe publica e remove conteúdo pelo próprio site, num formulário que só a equipe vê. Não é preciso editar o HTML.
- As artes só aceitam imagens do Discord ou do próprio site.

### Backend (`cogs/royal_comunidade.py`)

- **Migração:** incremental e idempotente, cria 3 tabelas e índices e não apaga nada.
- **Segurança:** todas as escritas exigem sessão do portal e origem do site (proteção CSRF).
- **Equipe:** a permissão vem dos cargos da equipe em `painel.STAFF`, do dono do servidor ou da permissão Gerenciar Servidor.

## 3. Testes

| Bloco | Resultado |
|---|---|
| Backend (Postgres isolado e mocks identificados) | **16/16**, sendo 4 da Fase D |
| Interface da Fase D (API simulada) | **24/24** |
| 3D (vila v2) | **14/14** |
| Regressão da Fase A | 44/44 |
| Regressão da Fase B | 20/20 |

**Backend da Fase D cobre:**
- os limites e o consentimento da árvore, o galho disputado e a moderação;
- o jogo validado no servidor, incluindo a tentativa de jogar a partida de outra pessoa;
- o placar e a coleção;
- a publicação só pela equipe e os links proibidos (`javascript:`, caminhos com `..` e domínios fora da lista).

**Testes 3D da vila v2 cobrem:** as animações tocando, a vila parada com movimento reduzido, os 9 destinos clicáveis, o orçamento de render, a perda de contexto, a falha do modelo e o navegador sem WebGL.

## 4. Pendências

- **Placas de vídeo reais:** a vila v2 tem mais draw calls que a v1. Vale abrir em um celular comum. Se ficar pesado, o próximo passo é juntar as luzes da praça numa única malha animada.
- **Quartos (item 9):** o “Meu quarto Royal” não entrou nesta fase.
- **Jogos:** os outros minijogos (caça aos enfeites, trenó, quiz, presentes, quebra-cabeça) também ficaram de fora. Entrou um jogo completo, como o prompt sugere começar.
- **Envios reais:** não publiquei nenhum vídeo ou arte real e não testei com o Discord de produção.
