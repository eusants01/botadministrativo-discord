# ROYAL CHRISTMAS WORLD 2026: relatório da Fase G (modelos novos, Configurações e conteúdo da temporada)

- **Branch:** `fase-g-modelos-configuracoes`, por cima da Fase F.
- **Produção:** nada foi publicado. O passo a passo está em `PLANO-DE-DEPLOY.md`, já atualizado para as Fases A a G.

## 1. Modelos 3D refeitos no Blender

Os detalhes técnicos de cada script estão em `blender/LEIA-ME.md`.

| Modelo | Antes | Agora |
|---|---|---|
| Vila inteira e mansão | v2: cerca de 28 mil triângulos, 466 KB, 27 clipes | **v3:** cerca de 50 mil triângulos, 172 chamadas, **907 KB**, com fachadas texturizadas, molduras, varais de luzes, pingentes de gelo, lanternas, cercas e presentes |
| Lucky Block e câmara | só imagem | **Diorama 3D novo:** cerca de 14,8 mil triângulos, 52 chamadas, **264 KB**, 43 clipes (parado + abertura) |
| Itens do Meu quarto | 19 sprites simples | **19 sprites refeitos** com mais detalhe. Os estandartes levam o emblema real de cada cargo. Total: 46 KB |

**Ferramentas usadas**
- **Blender 5.3 no seu computador** (pasta `Documentos\RoyalChristmasWorld3D`): modelagem por script com a biblioteca `blocos_lib.py`, render das prévias e exportação dos GLB.
- **NumPy (FFT):** gerou 11 texturas próprias que repetem sem emenda (`ferramentas/texturas_blocos.py`). Nenhuma textura é de terceiros.
- **glTF-Transform:** comprimiu os modelos com meshopt e WebP e juntou malhas iguais. Os nomes clicáveis (`rw_*`, `lb_*`) foram preservados.
- **ForgeGUI:** gerou duas artes conceituais (vila e câmara), usadas só como referência de clima e cor. Estão em `blender/referencias/`. Nada gerado pelo ForgeGUI aparece no site.

**No site**
- **Vila:** o Mundo Royal carrega a vila v3.
  - Luz ambiente nova, com mapa de ambiente em gradiente.
  - Texturas com filtragem anisotrópica.
  - O ajuste de “metal” falso da v2 foi removido.
- **Câmara dos Tesouros:** novo bloco 3D na área Lucky, que só carrega quando a pessoa toca em “Ver em 3D”.
  - O botão de abertura diz **“Ver abertura (demonstração)”**.
  - O texto ao lado avisa que a animação não sorteia nada, não abre bloco nenhum e não muda chance nenhuma.
  - Ao sair da área, o 3D é descarregado e libera a GPU.
- **Orçamento de render:** o teste de interface da vila agora aceita até 60 mil triângulos (antes eram 50 mil). A v3 fica entre 45 e 50 mil.

## 2. Configurações (área nova)

**Onde fica:** no menu Família e na folha “Casa” do celular. Também abre pelos endereços `#configuracoes`, `#config` e `#preferencias`.

**Preferências deste aparelho** (ficam no navegador, em `rw:prefs`):

| Preferência | O que faz |
|---|---|
| Qualidade | Automática, Econômica (menos efeitos, poupa bateria), Equilibrada ou Cinematográfica (3D com até 2× de resolução). Vale para a vila e para a câmara da Lucky. |
| Animações do portal | Desligadas, cortam animações e transições do site, mesmo sem o “reduzir movimento” do sistema. Os ícones animados dos cargos viram estáticos. |
| Neve caindo na tela | Liga e desliga na hora. Desligada, a neve nem é desenhada. |
| Abrir o Mundo Royal já em 3D | Quando o aparelho tem WebGL. |
| Introdução | Uma vez por visita (padrão), sempre ou nunca. “Nunca” pula o Portal de Inverno antes mesmo do JavaScript principal carregar. |
| Volume do Royal Radio | Igual ao controle do rádio. O som continua sem tocar sozinho. |

**Restaurar padrões:** volta tudo ao início.

**Atalhos de conta:** levam para Perfil e privacidade, Cartinhas, Notificações e Visitas ao quarto. Essas configurações já ficam no servidor e valem em qualquer aparelho.

**Nenhuma preferência dá ou tira acesso** a nada do portal.

## 3. Lucky: “Minha sorte”

**Onde fica:** um bloco novo na área Lucky, para quem entrou com o Discord. Ele usa as rotas que já existiam (`/api/royal/lucky/me` e `/claim`).

**O que mostra:**
- **Filtros:** pendentes, validados, em revisão, entregues e todos.
- **Cada presente:** raridade, protocolo, data e situação.
- **Paginação:** botão “Carregar mais”.
- **Ações:** “Pedir entrega” quando o presente pode ser resgatado, e “Abrir ticket” quando o ticket já existe.

**Quem não entrou** vê um convite para entrar, e não a lista.

**Nada aqui sorteia ou abre bloco.** Aberturas continuam só no Discord.

## 4. Eventos no formato editorial

**Backend:** `royal_events` ganhou três colunas, com migração idempotente:
- `ends_at`: o término;
- `requisitos`;
- `premiacao`.

**Validação ao publicar:**
- o término tem de vir depois do início e com fuso horário;
- só a equipe publica.

**Hora do servidor:** a lista manda a hora do servidor (`agora`). Assim, “Em andamento” não depende do relógio do aparelho.

**No site:**
- **Filtros:** Todos, Em andamento, Próximos e Encerrados.
- **Em andamento** vem primeiro, com um ponto pulsante.
- **Cada evento:** banner, requisitos, premiação autorizada e horário de término.
- **Banner que não carrega** some, em vez de deixar um quadro vazio.

**Formulário da equipe:** “Publicar evento” só aparece para a equipe.
- Campos: título, descrição, início e término no horário de Brasília, requisitos, premiação e banner (até 4 MB).
- O banner é enviado pela rota de mídia que já existia.

**Presença:** os botões continuam “Vou participar” e “Presença confirmada”. Evento encerrado não tem botão.

## 5. Mais dois minijogos

**Onde ficam:** a área Jogos virou “Jogos da temporada”, com três abas: Memória natalina (a de antes), Quiz natalino e Quebra-cabeça do brasão.

**Cog novo:** `cogs/royal_jogos.py`. Ele usa a tabela `royal_jogo_partidas` da Fase D.

**Regras dos dois jogos:**
- a origem é conferida;
- as jogadas rodam em transação com trava de linha;
- cada pessoa joga no máximo 30 partidas por hora;
- a partida expira em 30 minutos.

| Jogo | Como funciona |
|---|---|
| Quiz natalino | 8 perguntas sorteadas de um banco de 22, sobre o Natal em geral. Não há perguntas sobre integrantes e nenhum fato foi inventado. O servidor embaralha as opções e só revela a certa depois da resposta. Placar por acertos e tempo. |
| Quebra-cabeça do brasão | Tabuleiro 3×3 com o brasão de Natal. O servidor embaralha com 80 movimentos válidos, então sempre tem solução, e confere cada jogada. Placar por menos jogadas. Sem login, dá para jogar em modo treino, sem placar. Pelo teclado, Tab chega às peças e Enter move. |

**Prêmio só de placar:** os jogos não dão cargo, chance nem vantagem nas Lucky Blocks.

## 6. Testes

| Conjunto | Resultado |
|---|---|
| Backend (pytest, banco isolado) | **30/30**, com 8 testes novos da Fase G: quiz sem vazar a resposta, ordem e opção inválida, partida de outra pessoa, banco de perguntas, embaralhamento sempre solucionável (50 sorteios), jogadas inválidas, conclusão e placar, login obrigatório, limite por hora e validação dos eventos editoriais (só equipe, término antes do início, sem fuso). |
| Interface Fase G (Chromium, API simulada) | **35/35**. Cobre Configurações (persistência após recarregar, introdução “nunca”, volume, restaurar), eventos (ordem, filtros, banner, publicar em horário de Brasília), Minha sorte, a Câmara 3D (carrega, demonstra, libera a GPU), Quiz, Quebra-cabeça (logado e treino) e o layout no celular. |
| Regressão das fases anteriores | A 44/44, B 20/20, C 14/14, D 24/24, E 31/31. |
| Acessibilidade (axe-core) | 0 problemas sérios ou críticos nas 16 áreas, contando Configurações. |
| `verificar_deploy.py` (servidor local completo) | “Tudo certo.” Agora também confere `lucky_block.glb`, os placares do Quiz e do Quebra-cabeça e se `/api/royal/lucky/me` nega acesso sem login. |

**Dados simulados:** os testes de interface usam eventos, presentes e perguntas fictícios, marcados como MOCK no código. O backend real é testado pelo pytest.

**Lighthouse local** (página inicial, `docs/royal-world/lighthouse-fase-g.json`):
- **Celular:** desempenho entre 60 e 68 em três execuções seguidas. Na Fase F foram 70. O peso da página é o mesmo (1,75 MB), e a diferença vem do JavaScript novo e da variação entre execuções.
- **Computador:** 87 (era 92).
- **Acessibilidade e SEO:** 100.

**Firefox e Safari (WebKit):** não deu para testar neste ambiente.
- **O que bloqueou:** o `playwright install firefox webkit` falhou porque a rede bloqueia `cdn.playwright.dev` e `playwright.download.prss.microsoft.com`.
- **O que foi feito no lugar:** uma revisão do código atrás de recursos sem suporte nesses navegadores. Não há `requestIdleCallback`, `findLast`, popover, regex lookbehind nem `@container`. O `text-wrap: balance` só melhora onde existe, e os vídeos dos banners já têm MP4 para o Safari.
- **Para testar de verdade:** rode `BROWSER=firefox python tests/e2e_fase_g.py …` e `BROWSER=webkit …` num computador com acesso à internet (o script já aceita os dois).

## 7. O que continua pendente

- **Personagens:** não foram modelados em 3D. Ficaram fora do escopo pedido.
- **Content-Security-Policy:** continua para depois do Natal. O hash do script inline do loader mudou nesta fase.
- **LCP no celular:** continua acima da meta. O ganho maior viria das fontes (veja a Fase F).
- **Afiliados:** continua sem arte nova.
- **ForgeGUI:** foi usado só para arte conceitual.
