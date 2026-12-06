# ROYAL CHRISTMAS WORLD 2026: relatório da Fase E

- **Branch:** `fase-e-cosmeticos-quarto`, por cima da Fase D.
- **Produção:** nada foi publicado. Nenhum cargo do servidor foi alterado.

## 1. Cosméticos exclusivos por cargo

**Pedido:** títulos criativos e animados, mais um banner e uma moldura animada para cada um de 5 cargos. Quem tem o cargo pode equipar no site.

| Cargo | ID | Título | Moldura | Banner |
|---|---|---|---|---|
| Corregedoria Geral do Exército | 1560374403051684012 | Sentinela da Corregedoria | Moldura da Corregedoria: anel oliva, ouro e vermelho girando, com aro tracejado em sentido contrário | Listras táticas e uma varredura de luz |
| Afiliados do Exército Brasileiro | 1560374401592070235 | Aliado de Honra | Moldura Verde e Ouro: anel verde, amarelo e azul, com coroa de raios dourados | Verde e ouro tremulando, com estrelas |
| Poder Judiciário | 1564666295964926142 | Guardião da Justiça | Moldura de Mármore e Bronze: giro lento e aro duplo, com a balança do emblema oscilando | Mármore, colunas e balança |
| Influenciador | 1565443626388164790 | Estrela em Ascensão | Moldura Holofote: rosa, dourado e laranja, com brilho pulsante | Holofotes cruzados e brilhos |
| Booster | 1553852246104477898 | Impulso Royal | Moldura Hiperimpulso: violeta e rosa em giro rápido, com o emblema flutuando | Hiperimpulso no espaço, com estrelas em movimento |

- **Títulos de temporada:** há também 8 títulos animados liberados para todos: Estrela de Inverno, Coração da Royal, Guardião das Luzes, Mensageiro do Natal, Lenda da Neve, Encanto Imperial, Aurora Dourada e Eterno Royal.
- **Emblemas:** são os PNG que você enviou, da pasta `sitesmodels`. Não foram redesenhados.
- **Onde aparece:** no **Meu perfil** há o editor “Seu visual”, com pré-visualização no cartão antes de salvar. O conjunto aparece em qualquer cartão de perfil: no seu, no modal de outra pessoa e na página `/membro/<id>`.
- **Regras, todas no servidor (`cogs/royal_cosmeticos.py`):**
  - **Equipar:** o cargo é consultado ao vivo na API do Discord. O cliente não consegue equipar um item de cargo que não tem.
  - **Perda do cargo:** o item some sozinho do perfil público e do editor.
  - **Perfil privado ou suspenso:** quem não é dono do perfil não vê os cosméticos.
  - **Só aparência:** não dão cargo, permissão nem vantagem nas Lucky Blocks.
- **Animações:**
  - Há uma chave “Animar títulos e molduras neste aparelho”, guardada no navegador.
  - `prefers-reduced-motion` também é respeitado.
- **Banners estáticos:** ficam em `assets/royal-world/cosmeticos/banners/*.webp` (1200×300), para uso fora do site.

## 2. Meu quarto Royal (área nova, grupo Família)

Cada integrante monta um quarto isométrico 6×6, no mesmo estilo em blocos da vila v2.

**Os 19 itens**
- **Origem:** foram modelados e renderizados no Blender 5.3 do seu PC pelo script `blender/scripts/quarto_itens.py`.
- **No site:** viram sprites WebP, 28 KB no total.
- **Lista:**
  - **Móveis:** cama, sofá, lareira, tapete, poltrona, mesa, estante, abajur, árvore, presentes e boneco de neve.
  - **Troféus:** cada um exige uma lembrança da Coleção.
    - Taça da Árvore: Coroa de Inverno.
    - Troféu da Memória: Patinho Natalino.
    - Troféu do Correio: Memórias do Golgos.
  - **Estandartes:** um por cargo, com as mesmas cores dos cosméticos. Só aparece para quem tem o cargo e some da visita se o cargo sair.

**Ambiente**
- **Personalização:** 4 paredes, 3 pisos e 3 iluminações (dia, lareira acesa e noite).
- **Detalhes animados:** janela com neve caindo, guirlanda e varal de luzes piscando.

**Editor**
- **Mouse ou toque:**
  - Para colocar, escolha um item e clique no chão.
  - Clique num móvel para selecioná-lo. Clique de novo para movê-lo.
  - Os botões Mover e Remover ficam no painel.
- **Teclado:**
  - As setas movem o cursor.
  - Enter coloca ou pega um item. Delete remove e Esc cancela.
  - Cada ação é anunciada para leitores de tela.
- **Validação:** a pegada aparece em verde ou vermelho antes de colocar, e as mensagens dizem o motivo de cada recusa.
- **Proteção contra perda:** há “Desfazer mudanças” e um aviso ao sair da página com o quarto sem salvar.

**Visitas**
- **Quem pode visitar:** você escolhe entre só eu, integrantes da Família ou público.
- **Link:** fica em `/?quarto=<id>#quarto`, com botão para copiar.
- **Nos cartões:** o botão “Visitar quarto” aparece só para quem tem o quarto aberto para quem está olhando.
- **Visita:** é só leitura, com “Voltar ao meu quarto”.
- **Quarto fechado:** o site avisa que ele não está aberto para visitas.
- **Sem login:** a pessoa vê um quarto de exemplo e o convite para entrar.

**Validação no servidor (`cogs/royal_quarto.py`)**
- **Itens:** só entram itens do catálogo, com limite por item e no máximo 20 no total.
- **Posição:**
  - Coordenadas inteiras e dentro da grade.
  - Sem sobreposição. O tapete fica numa camada própria, então dá para pôr uma mesa em cima dele.
- **Requisitos:**
  - Troféus exigem a lembrança, conferida no banco.
  - Estandartes exigem o cargo, consultado ao vivo no Discord.
- **Segurança:** origem conferida (CSRF) em toda gravação.
- **Visibilidade:** perfil suspenso não abre para visitas.

## 3. Testes

| Conjunto | Resultado |
|---|---|
| Backend (pytest, banco isolado) | 22/22. Dos 6 testes da Fase E, 3 são de cosméticos e 3 do quarto: grade, sobreposição, limites, campos extras, troféu sem lembrança, estandarte sem cargo, cargo removido e as três visibilidades. |
| Interface da Fase E (Playwright, API simulada) | 28/28: editor de visual, pré-visualização, perfil de outra pessoa, botão de visita, editor do quarto com mouse e teclado, salvar, desfazer, quarto fechado, celular de 390 px, visitante sem login e nenhum erro de JavaScript. |
| Regressão das Fases A, B, C e D | 44/44, 20/20, 14/14 e 24/24. |

Os mocks ficam só nos testes e estão marcados com `# MOCK`. Os dados de exemplo dos testes (Tatah, Kananda) não aparecem no site.

**Prévias:** `docs/royal-world/previews/`
- `quarto-editor.webp`;
- `quarto-visita.webp`;
- `quarto-celular.webp`;
- `cosmeticos-perfil-booster.webp`;
- `cosmeticos-meu-cartao.webp`;
- `cosmeticos-banners.webp`.

## 4. Observações e pendências

- **Emblemas pequenos:** os da Corregedoria e dos Afiliados vieram em 48 px. Nos banners grandes eles ficam um pouco suaves. Se houver versões maiores (256 px ou mais), basta trocar os PNG em `assets/royal-world/cosmeticos/`.
- **Refatoração:** a lista de lembranças conquistadas virou uma função, `conquistas()`, em `cogs/royal_comunidade.py`. A Coleção e o quarto usam a mesma regra. O comportamento da Coleção não mudou.
- **Próxima fase:** QA final, desempenho (Lighthouse) e plano de deploy.
