# ROYAL CHRISTMAS WORLD 2026: relatório das Fases H e I (Noite Gelada, Royal Radio e jogos)

- **Branch:** `fase-h-i-redesign`, criada a partir da `main` atual do GitHub (15e79fb). Ela mantém as suas edições nas cartinhas e na Lucky e a pasta `utils` restaurada.
- **Produção:** nada foi publicado.

**Suas escolhas para esta fase:**
- **Paleta:** noite gelada + dourado.
- **Alcance:** o site inteiro.
- **Ícones:** mini-objetos 3D feitos no Blender.
- **Herói:** uma cena da vila renderizada no Blender.

## 1. Visual novo: Noite Gelada + dourado

**Paleta:**
- **Base:** azul-noite (`#060D1C`) e gelo (`#9CC9EE`).
- **Destaque:** o dourado Royal continua nos botões, no item ativo do menu e nos títulos em itálico.
- **Alerta:** "ao vivo" e erros usam um rosa quente (`#E2566C`).

**Onde está:**
- `assets/royal-world/css/royal-noite.css` é carregado por último e só troca tokens e acabamento.
- As cores fixas antigas, em vinho, foram trocadas nos outros CSS (cerca de 70 pontos). Os cosméticos dos cargos mantêm as próprias cores.

**Referências:** as duas telas que você mandou inspiraram a composição:
- herói em tela cheia com título serifado grande;
- cartão de vidro à direita;
- botão principal em pílula;
- faixa de números;
- carrossel de destinos.

**Os números são reais.** Na referência havia "500+ destinos" e "10K+ viajantes". No site aparecem só membros, equipe e contribuidores vindos do servidor, ou "—" quando o dado não existe.

**Cabeçalho:**
- **Ícones 3D:** cada botão tem um mini-objeto 3D do Blender, nos 5 botões do topo, nos 14 itens dos menus, no menu "Todas as áreas" e na barra do celular.
- **Botão ativo:** fica numa pílula dourada.
- **Ao passar o mouse:** o ícone sobe e gira 7°.
- **Desabilitado:** fica em cinza.
- **Conta:** o botão "Entrar" virou uma pílula dourada.
- **Música:** o botão mostra o rádio 3D, com o estado num selo.
- **Correção:** "Esc" agora fecha o menu aberto mesmo com o foco no botão. Antes só fechava com o foco dentro da lista.

**Página inicial:**
- **Fundo:** a vila à noite, renderizada no Blender. São 1200, 1600 ou 2400 px no computador (50 a 110 KB) e uma versão em retrato no celular (43 a 71 KB).
- **Layout:**
  - título à esquerda;
  - "Novidades da casa" num cartão de vidro;
  - números reais;
  - carrossel **Destinos da vila**, com 10 cartões renderizados à noite que levam a cada área.
- **Ícones do "Explorar":** também viraram 3D.
- **Ilustrações da Família:** saíram do herói, como você escolheu, e continuam na faixa "Ainda não é da Família?".

## 2. Portal de Inverno com filme do Blender

**Como funciona:**
1. O brasão aparece primeiro, em CSS (cena A).
2. Começa um filme de 2,75 s: a câmera atravessa a vila, as janelas acendem e as portas da mansão se abrem com a luz do salão (cenas B e C).
3. Quando a porta fica toda iluminada, a página aparece.

**Arquivos:** `intro-portal.mp4` (480 KB) e `.webm` (530 KB), mais um pôster.

**Regras mantidas:**
- **Pular:** funciona desde o início.
- **Limite de tempo:** a tela sai em no máximo 4 s desde a navegação. Se o vídeo não começar em 1,7 s, fica só a animação do brasão.
- **Celular, economia de dados e movimento reduzido:** recebem a versão leve, sem filme.
- **Som:** nenhum.

**Medido:** a tela saiu em 4,35 s na primeira visita pelo computador. O teste exige menos de 5,5 s.

## 3. Royal Radio completo

- **9 faixas originais:** a "Lofi de Natal" de antes, mais 8 novas com os nomes sugeridos no prompt (Lareira da Royal, Neve na Janela, Cartinhas à Meia-Noite e as outras).
  - **Como foram feitas:** compostas e gravadas por `ferramentas/compor_radio.py`, sem samples e sem melodias de terceiros.
  - **Tamanho:** 96 kbps, entre 2 e 2,5 minutos cada.
  - **Licenças:** registradas em `assets/royal26/audio/radio/LICENCAS.md`.
- **Capas:** 8 vistas da vila renderizadas no Blender.
- **Controles:** play e pausa, anterior e próxima, aleatório, repetir (todas, uma ou desligado), volume e uma lista de faixas com capa e duração.
- **Memória:** o rádio lembra a faixa escolhida, o modo aleatório e a repetição.
- **Sem autoplay e sem download antecipado:** nenhum áudio é baixado antes do play. O teste confirma isso.

## 4. Três jogos novos, conferidos no servidor

Os três jogos novos ficam no `cogs/royal_jogos.py`, junto com o Quiz e o Quebra-cabeça. As peças (trenó, chaminé, estrela, boneco de neve, bengala doce e meia) também foram modeladas no Blender.

| Jogo | Como funciona | Como o servidor confere |
|---|---|---|
| **Caça aos enfeites** | Seis enfeites escondidos numa grade de neve 5×7. Cada cavada vazia mostra a distância até o enfeite mais perto, no estilo "quente ou frio". | O servidor esconde os enfeites e responde a cada cavada. O navegador nunca recebe as posições. Placar: menos cavadas. |
| **Trenó Royal** | Corrida de 45 s em três faixas sobre os telhados: pegue os presentes e desvie das chaminés. Tem 3 vidas. Joga-se com as setas, A/D ou toque. | O servidor sorteia a semente e o navegador manda só as trocas de faixa. O servidor refaz a corrida inteira com o mesmo gerador. O teste confirma que o gerador dá os mesmos números em Python e em JavaScript. Uma pontuação enviada pelo navegador é ignorada, e uma corrida que termina rápido demais é recusada. |
| **Montagem de presentes** | Seis pedidos do Papai Noel. O bilhete some em 3 s, e você escolhe caixa, fita e enfeite de memória. | Os pedidos são sorteados e conferidos um a um no servidor. Placar: acertos e tempo. |

**Pausa e reinício:**
- A Caça e o Trenó têm pausa.
- Trocar de aba ou sair da área pausa o jogo, e esconder a página pausa o Trenó.
- Todos os jogos têm reinício.

**Sem login:** o Trenó roda em modo treino, sem placar.

**Prêmio:** só placar. Nenhum dos jogos dá cargo, chance ou vantagem nas Lucky Blocks.

## 5. Ferramentas usadas

| Ferramenta | Para quê |
|---|---|
| **Blender 5.3** (no seu computador) | Scripts `icones_3d.py` e `heroi_noite.py`: 26 ícones 3D, os heróis do computador e do celular, os 66 quadros da intro, as 8 capas e os 10 destinos. Os renders saíram em segundos no EEVEE. |
| **ffmpeg** | Monta a intro (MP4 e WebM) e codifica as músicas em MP3. |
| **NumPy e SciPy** | Síntese das 8 faixas novas. |
| **Figma** (arquivo do Design System) | Tokens reconciliados com o código. Detalhes abaixo. |
| **Playwright, axe-core e Lighthouse** | Testes de interface, acessibilidade e desempenho. |

**O que mudou no Figma:**
- **Cores:**
  - `night/*`, `ice/400`, `mist/*` e `pine/*` agora têm os valores novos;
  - `red/*` virou `royal/*` e `color/brand/red` virou `color/brand/royal`;
  - entraram `frost/50`, `ice/200` e `berry/500`, mais os semânticos `color/text/ice` e `color/status/live`.
- **Nova página "Noite Gelada · Fase H":** paleta ligada às variáveis, tipografia, o cabeçalho em pílula e os botões.

**ForgeGUI:** não foi usado desta vez. Para as músicas, preferi compor por código, porque assim os direitos são todos da Família. Não consegui confirmar a licença das músicas geradas pelo ForgeGUI.

## 6. Testes

| Conjunto | Resultado |
|---|---|
| Backend (pytest, banco isolado) | **36/36**, com 6 novos: caça (quente ou frio, repetição, conclusão e placar), simulação do trenó (determinismo e entradas inválidas), trenó no servidor (pontuação refeita e tempo mínimo), presentes (ordem, validação e placar), e login e origem obrigatórios. |
| Interface Fases H e I (Chromium, API simulada) | **34/34**: filme da intro, tema, ícones do cabeçalho e dos menus, Esc, herói, destinos, rádio (lista, próxima, anterior, aleatório e repetir, sem download), os três jogos, versão leve no celular e treino sem login. |
| Regressão | A 44/44, B 20/20, C 14/14, D 24/24, E 31/31 e G 35/35. |
| Larguras | 7 larguras (320, 375, 390, 768, 1024, 1440 e 1920) × 16 áreas = **112 telas, nenhuma com rolagem lateral**. |
| Acessibilidade (axe-core) | 0 problemas sérios ou críticos nas 16 áreas, nos 3 jogos novos e no rádio. |
| `verificar_deploy.py` (servidor local completo) | “Tudo certo.” Agora também confere o herói, a intro, um ícone 3D, a lista de faixas, o CSS do tema e os placares dos jogos novos. |

**Ajustes em testes antigos:**
- **Teste da Fase B:** você mudou o texto da cartinha ("CORREIO NATALINO **ROYAL**", sem o rodapé "Honra, União e Lealdade"). Ajustei o teste ao texto novo, sem mexer no seu código.
- **Teste da Fase G:** contava exatamente 3 abas de jogos. Agora confere que as 3 originais continuam lá.

**Lighthouse local** (página inicial, `docs/royal-world/lighthouse-fase-h-i.json`):

| | Agora | Fase G |
|---|---|---|
| Celular, desempenho | 69 a 82 em quatro execuções | 60 a 68 |
| Computador, desempenho | 91 | 87 |
| Peso da página | 1,28 MB | 1,75 MB |
| Acessibilidade | 100 | 100 |

O herói renderizado é bem mais leve que a ilustração antiga.

## 7. O que não deu e o que continua pendente

- **Firefox e Safari (WebKit):** continuam sem teste automático. A rede deste ambiente bloqueia `cdn.playwright.dev` e `playwright.download.prss.microsoft.com`, de onde o Playwright baixa esses navegadores. O teste da Fase H/I já aceita `BROWSER=firefox` e `BROWSER=webkit`.
- **Imagens no Figma:** os ícones 3D e as capturas da home não foram para o arquivo, porque a rede bloqueou o envio para `mcp.figma.com`. As variáveis e a página de especificação foram feitas. As imagens estão no repositório e no pacote.
- **Pendências:** continuam a CSP (depois do Natal), os personagens em 3D, a arte nova para Afiliados e o LCP do celular, que melhorou mas ainda está acima de 2,5 s no teste de laboratório.
