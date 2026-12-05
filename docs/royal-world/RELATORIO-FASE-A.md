# ROYAL CHRISTMAS WORLD 2026: relatório da Fase A

- **Base:** `main` @ `2e21007` (04/12/2026 01:24)
- **Branch de trabalho:** `fase-a-royal-christmas-world`
- **Autorizado:** somente a Fase A. Nada foi publicado em produção.

## 1. O que foi implementado

### Backend (`painel.py`)

| Mudança | Antes | Agora |
|---|---|---|
| Remoção da área CGEx | `/auth/callback` importava `cogs.cgex_assistente`, que não existe. Quem não estava no servidor recebia erro 500. As rotas `/cgex` e `/api/cgex/*` liam `cgex.html`, que também não existe. | O login devolve **403** com uma mensagem clara, e as rotas CGEx saíram. |
| Privacidade em `/api/royal/membro/{id}` | A rota devolvia bio, título, frase, link e assinatura mesmo de perfis **privados ou suspensos**. | A rota só devolve esses campos para perfis públicos e ativos. |

### Frontend

**Loader “Portal de Inverno”**
- **Progresso real:** acompanha duas fontes, a imagem do topo e o DOM. Sem medição disponível, o anel fica em modo indeterminado.
- **Sem espera artificial:** não há tempo mínimo. A tela também sai no máximo 4 s depois do script.
- **Pular:** o botão funciona desde o primeiro instante, com teclado, toque e Esc.
- **Introdução:** não se repete na mesma sessão.
- **Celular e movimento reduzido:** o celular recebe a versão leve, sem partículas. Com movimento reduzido, a transição é simples.
- **Proteções contra travamento:**
  - Um script no `<head>`, que roda antes dos estilos, esconde a tela em 5 s.
  - Uma animação CSS a esconde em 8 s.
  - Sem JavaScript, a tela nem aparece.
  - O bloqueio de rolagem só é aplicado por JavaScript, então nunca prende a página.
- **Storyboard:**
  - A (brasão, flocos e pontos dourados convergindo) e C (portas se abrindo) estão em CSS.
  - B (a mansão) depende dos modelos da Fase C e ainda não foi feito.

**Home**
- **Textos:** novos título e subtítulo.
- **Botões:** Explorar a Família, Correio Natalino, Mundo Royal e Entrar no Discord.
- **Contagem regressiva:** removida, junto com o timer de 1 s.
- **“Novidades da casa”:** mostra o próximo evento e os avisos reais do mural. Sem dados, mostra um estado vazio ou indisponível, e não faz requisições novas.
- **Estatísticas:** “Dias para o Natal” virou **Contribuidores**, um número real que aparece como “—” quando o Discord está fora.

**Navegação por áreas**
- **Áreas próprias:** cada aba abre uma área sua, em vez de rolar uma página interminável.
- **Endereços:** links profundos, aliases antigos, voltar e avançar e o título da aba funcionam.
- **Acessibilidade:** o foco vai para o título da área aberta, e um aviso discreto é lido em leitores de tela.
- **Desktop:** os menus agrupados funcionam com teclado (Enter, setas e Esc).
- **Celular:** barra inferior compacta e menu completo agrupado, com foco preso no menu e devolvido ao fechar.
- **Link “Pular para o conteúdo”** adicionado.

**Mundo Royal (área nova)**
- **Mapa 2D da vila** em SVG próprio, com 8 construções acessíveis. Ao clicar ou apertar Enter, aparecem nome, descrição e o botão real de navegação.
- **Lista acessível de destinos** abaixo do mapa.
- **No celular**, dá para arrastar o mapa para os lados.
- **O mapa já serve de fallback** do futuro modo 3D.

**Design system**
- **Paleta:** a nova paleta virou tokens CSS. Os tokens antigos agora apontam para ela.
- **Ícones:** 17 novos, em SVG avulso, sprite e PNG transparente.
- **Detalhes:** veja `design-system.md`.

**Correções de honestidade**
- **Evento inventado:** a seção Eventos mostrava “Ceia de Natal da Família · 25 dez” quando não havia evento publicado. Agora mostra “Nenhum evento publicado”.
- **Lucky Blocks:** “Ao vivo” passou a “Recentes”, porque o mural é consultado de 20 em 20 s, e não em tempo real.

### Figma

**Arquivo:** https://www.figma.com/design/zVBmhOS8ylbnaCyedZaWAE

**Coleções de variáveis**
| Coleção | Conteúdo |
|---|---|
| Primitivas | 14 cores, ocultas |
| Cor | 14 tokens semânticos que apontam para as primitivas, cada um com escopo próprio |
| Espaçamento e raio | 11 valores |

Todas as variáveis têm a sintaxe CSS do código: `var(--rw-…)`.

**Componentes:** 17 componentes `Ícone/<nome>`, com traço e detalhe ligados às variáveis, e uma prancha de visualização.

**Fora desta fase:** wireframes e protótipos de alta fidelidade das telas. A conta tem assento View no plano Starter, mas a criação do arquivo funcionou.

### Blender

Não foi usado nesta fase: os modelos 3D ficam para a Fase C. O MCP do Blender respondeu e está pronto, com a cena padrão aberta no seu PC.

## 2. Testes executados

### Backend: `tests/test_fase_a_backend.py`

- **Ambiente:** PostgreSQL 16 isolado com Discord simulado (mocks identificados).
- **Resultado: 4/4 aprovados.**
  - O teste de CGEx e o de privacidade **falham no código original**, o que confirma os dois bugs.
  - Os outros dois cobrem as rotas públicas, os redirecionamentos legados e os IDs que o JS usa.

### Navegador: `tests/e2e_fase_a.py`

- **Ambiente:** Playwright + Chrome, com o portal servido localmente sem bot (Discord indisponível).
- **Resultado: 44/44 aprovados.**

**Loader**
- Sai sozinho em cerca de 1,5 s no desktop.
- Não se repete na mesma sessão.
- O botão Pular funciona.
- Com JavaScript falhando, a tela sai e a rolagem fica livre.
- Sem JavaScript, a tela não aparece.
- Com movimento reduzido, a transição leva 0,5 s.
- Em rede lenta (400 ms de latência, 400 kbit/s), sai 4,3 s depois do HTML.

**Navegação**
- As áreas abrem isoladas.
- Voltar e avançar funcionam.
- Aliases (`#advento` → Eventos) e âncoras internas (`#perfis`) funcionam.
- O menu agrupado funciona por teclado.

**Mundo Royal**
- Clique e Enter nas construções funcionam.
- O botão leva à área certa.
- A lista tem 8 destinos.

**Responsivo**
- Sem rolagem horizontal em 320, 375, 390, 768, 1024, 1440 e 1920 px.
- No celular, a barra inferior aparece, o menu completo abre e Esc devolve o foco.

**Console**
- Sem erros de JavaScript.
- Os únicos 404 e 503 vêm das APIs que dependem do bot e do banco no ambiente local.

### Medições de laboratório

| Cenário | LCP | CLS |
|---|---|---|
| Desktop 1440, sem limitação | 1,76 s | 0,000 |
| Celular 390, 4G lento (150 ms, 1,6 Mbit/s), CPU 4× | **2,78 s** (acima da meta de 2,5 s) | 0,001 |

- **Transferência crítica comprimida:** cerca de 511 KB, dentro da meta de 1 MB. Desse total, 259 KB são a imagem do topo, e o JS inicial tem 34,6 KB.
- **Contraste:** todas as cores de texto ficam entre 7,6:1 e 17,2:1 sobre o fundo.
- **Lighthouse:** não foi executado. A execução foi bloqueada neste ambiente, então não há relatório do Lighthouse.
- **INP:** não foi medido. Só dá para medir com dados reais de usuários.

## 3. O que não foi testado ou ficou pendente

- **Firefox e WebKit:** não testei, só o Chromium.
- **Discord e PostgreSQL de produção:** não tive acesso. Login OAuth real, perfis reais e envio de cartinhas não foram testados nesta fase. O código dessas partes não mudou, exceto os itens do backend acima.
- **Leitor de tela:** só a estrutura ARIA foi verificada; não testei com NVDA nem VoiceOver.
- **LCP no celular:** acima da meta no perfil limitado. O próximo passo é gerar versões menores da `hero-familia.webp` com `srcset`.
- **Assets sem uso:** os 278 assets sem referência (26 MB) e as duplicatas “(1)” não foram apagados. Isso exige a sua confirmação.

## 4. Riscos

- **Imagens das áreas:** as imagens de cada área só carregam quando a área abre. É o comportamento esperado.
- **Links externos para `#seção`:** continuam funcionando, mas agora abrem a área em vez de rolar até ela.
- **Texto do Correio:** ainda diz “No canal vai só a imagem”. Esse texto muda na Fase B, quando entrar a mensagem Components V2 que você aprovou.
