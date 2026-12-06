# ROYAL CHRISTMAS WORLD 2026: relatório da Fase F (QA final, desempenho e deploy)

- **Branch:** `fase-f-qa-deploy`, por cima da Fase E.
- **Produção:** nada foi publicado. O plano de deploy está em `PLANO-DE-DEPLOY.md`.

## 1. Arte nova dos cargos, animada

**Arte usada**
- **Peças novas:** você enviou ícone e banner novos para Corregedoria, Poder Judiciário, Influenciador e Booster.
- **Afiliados:** não tinha arte nova, então continua com o emblema e o banner animado em CSS da Fase E.
- **Fidelidade:** a arte não foi redesenhada. As animações são aplicadas por cima da imagem original.

**Ferramenta: `ferramentas/animar_cosmeticos.py`**
- NumPy e OpenCV geram os quadros. O ffmpeg e a libwebp codificam o resultado.
- **Efeitos:**
  - uma faixa de brilho metálico passa só pelas áreas douradas (máscara por matiz e brilho);
  - faíscas de 4 pontas piscam nos pontos dourados mais claros;
  - a gema, a luz ou o rubi de cada arte pulsa com brilho;
  - poeira luminosa sobe na cor do cargo.
- **Loop:** 4 s, sem emenda visível.
- **Saída:**

  | Peça | Formatos | Peso |
  |---|---|---|
  | Banners | WebM VP9, MP4 H.264 e pôster WebP, 1200 px | 175 a 235 KB por vídeo |
  | Ícones | WebP animado com transparência, 128 px; versão estática de 192 px | 110 a 150 KB |

  As artes originais ficam em `ferramentas/arte-cargos/` (WebP q95), para gerar tudo de novo.

**No site**
- **Banner do cartão de perfil:** usa a arte animada.
- **Quando o vídeo toca:** só quando o banner aparece na tela (IntersectionObserver), e ele só é baixado nesse momento (`preload="none"`).
- **Sem movimento:** com “Animar títulos e molduras” desligado ou com `prefers-reduced-motion`, aparecem o pôster e o ícone estáticos.
- **Ícone no título e no selo da moldura:** usa o WebP animado.
- **Cores:** as paletas dos títulos e das molduras seguem a arte nova.
  - Influenciador: verde e ouro.
  - Booster: magenta e ouro.
  - Corregedoria: verde e ouro.
  - Judiciário: vinho e ouro.
- **Meu quarto Royal:** os 4 estandartes foram renderizados de novo no Blender do seu PC, com o emblema oficial aplicado no tecido.

## 2. Desempenho (Lighthouse 12.8, servidor local, página inicial)

| | Antes | Depois |
|---|---|---|
| Celular: desempenho | 47 | **70** |
| Celular: LCP / TBT | 11,7 s / 600 ms | **6,6 s / 150 ms** |
| Celular: bytes no primeiro acesso | 2.452 KB | **1.744 KB** |
| Computador: desempenho | 87 | **92** |
| Computador: LCP / TBT | 2,0 s / 80 ms | **1,8 s / 0 ms** |
| Acessibilidade (celular / computador) | 91 / 95 | **100 / 100** |
| Boas práticas | 93 | **96** |
| SEO | 100 | 100 |

**O que mudou**
1. **Compressão gzip seletiva.**
   - Vale para HTML, CSS, JS, JSON e SVG, o que poupa cerca de 300 KB.
   - Imagens, vídeos, fontes e modelos passam direto, porque já vêm comprimidos. Os vídeos continuam aceitando Range (206).
2. **Cache.**
   - Arquivos com `?v=` ficam em cache por 1 ano (`immutable`), porque o número muda a cada versão.
   - Os demais ficam 1 h, com revalidação em segundo plano.
   - O HTML continua `no-store`.
3. **Correio sob demanda.** As 18 miniaturas e a prévia da cartinha só são desenhadas quando a área Correio abre. Antes, isso gastava cerca de 2 s de CPU no celular a cada acesso ao site.
4. **Imagens do hero:**
   - versões de 960 px e 480 px com `srcset` e `sizes`;
   - miniaturas de 480 px;
   - o preload responsivo usa `imagesrcset`;
   - as imagens fora da tela usam `decoding="async"`.
5. **Título do hero:** as letras já vêm separadas no HTML, e o texto de apoio do hero aparece no primeiro quadro. O efeito de entrada continua igual, mas o LCP não espera mais o JavaScript.
6. **Loader:**
   - O limite de 4 s agora conta desde o início da navegação, e não desde a chegada do JS.
   - O botão “Pular” funciona antes de o JavaScript principal carregar.
   - Rede lenta simulada: o loader sai em 4,9 s.

**Limites que ficaram**
- **LCP no celular:** fica em cerca de 6,6 s na rede simulada do Lighthouse, por causa da imagem do hero (140 KB) e de 5 famílias de fonte (cerca de 420 KB).
- **Próximo passo possível:** reduzir as fontes, por exemplo fixando eixos da Fraunces ou carregando a Pinyon e a Mountains of Christmas só quando forem usadas. Isso muda o desenho das letras, então fica para você decidir.

## 3. Acessibilidade

- **Lighthouse:** 100 no celular e no computador.
- **axe-core 4 (WCAG 2.0 A/AA e 2.1 AA):** rodado em todas as 15 áreas. Nenhuma violação grave ou crítica.
- **Correções:**
  - título do hero com o texto completo para leitores de tela, em vez de `aria-label` em `span`;
  - nome acessível no botão Entrar/Meu perfil;
  - rótulo da marca igual ao texto visível;
  - títulos do rodapé na ordem certa;
  - brasão sem distorção;
  - tabuleiro da memória com `role="group"`.

## 4. Segurança

- **Cabeçalhos em todas as respostas:**
  - `X-Content-Type-Options: nosniff`;
  - `Referrer-Policy: strict-origin-when-cross-origin`;
  - `X-Frame-Options: SAMEORIGIN`;
  - `Permissions-Policy` (câmera, microfone, localização, pagamento e USB desligados);
  - HSTS por 180 dias em HTTPS.
- **Rotas novas das Fases D e E, revisadas:**
  - toda gravação exige login e confere a origem (CSRF);
  - os cargos são consultados ao vivo no Discord;
  - os dados do cliente nunca são usados como verdade para permissões;
  - perfis privados ou suspensos não aparecem.
- **Arquivos sensíveis:** nenhum segredo, `.env`, token ou banco entra no repositório (conferido no manifesto).
- **Pendente (não feito de propósito):** um `Content-Security-Policy` rígido. O site tem 2 scripts inline (o failsafe do loader e o importmap), além de atributos `style` gerados pelo JS e embeds do YouTube e da Twitch. Um CSP mal calibrado quebraria o site, então está descrito como próximo passo no plano de deploy.

## 5. Testes

| Conjunto | Resultado |
|---|---|
| Backend (pytest, banco isolado) | 22/22 |
| Interface das Fases A, B, C, D e E (Playwright) | 44/44, 20/20, 14/14, 24/24 e **31/31** |
| Lighthouse (celular e computador) | veja a seção 2 |
| axe-core (15 áreas) | 0 violações graves ou críticas |
| `ferramentas/verificar_deploy.py` em servidor local completo | todos os itens das rotas carregadas |

Os 3 testes novos da Fase E (31/31) conferem três coisas:
- o vídeo do banner toca quando aparece;
- o ícone animado aparece no selo;
- com a animação desligada, tudo vira estático.

A ferramenta nova `ferramentas/verificar_deploy.py` confere, só com GET:
- página inicial, gzip, cabeçalhos e cache;
- Range no vídeo;
- arquivos 3D e sprites;
- rotas que devem negar acesso sem login e rotas públicas em JSON.

É o teste rápido depois do deploy.
