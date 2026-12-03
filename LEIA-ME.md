# ROYAL. — Christmas Edition 2026

Atualização visual e funcional do frontend baseada nos três HTMLs fornecidos. Não substitui o backend, os scripts de integração ou o banco de dados já existentes. Todos os IDs originais foram mantidos nos respectivos HTMLs.

## Arquivos e implantação

Os nomes dos arquivos HTML de origem não foram enviados (apenas os textos colados). Identifique as páginas pelo conteúdo, não somente pelo nome sugerido:

| Arquivo deste pacote | Substitui |
| --- | --- |
| `royal_next.html` | Primeiro HTML enviado: portal Royal com `royal_next.css` e `royal_next.js` |
| `index.html` | Segundo HTML enviado: portal legado com `portal.css`, `portal.js` e `portal-upgrade.js` |
| `painel.html` | Terceiro HTML enviado: painel administrativo com `portal-admin.js` e script embutido |
| `assets/royal-christmas.css` | Nova camada visual, carregada após os estilos antigos |
| `assets/royal-christmas.js` | Novas interações, sem operações administrativas ou acesso direto ao banco |
| `assets/royal-christmas/` | Artes, brasão, dados editoriais e personalização natalina |
| `PREVIA.html` | Demonstração local, não é uma página de produção |

1. Faça backup do site e confirme os nomes e diretórios que o servidor utiliza para cada página HTML. Se os templates estiverem em `templates/`, coloque os três HTMLs nos respectivos caminhos existentes, preservando os nomes usados nas rotas.
2. Copie os novos arquivos e a pasta `royal-christmas/` para o diretório servido como `/assets/`. **Não apague** o conteúdo anterior de `assets/`.
3. Preserve `royal_next.js`, `royal_next.css`, `portal.js`, `portal.css`, `portal-upgrade.js`, `portal-upgrade.css`, `portal-admin.js` e `portal-admin.css` existentes. Não foram enviados e não foram substituídos. O script inline do painel administrativo continua incluído no HTML.
4. Preserve o backend, as configurações OAuth, o armazenamento e as rotas existentes. O frontend usa as mesmas referências do HTML original, inclusive `/auth/discord`, `/login`, `/logout`, `/conta`, `/painel`, `/membros` e `/hierarquia` onde já existiam. Não adicione credenciais ao frontend.
5. Faça o deploy e teste primeiro em ambiente de homologação. Confira login, permissões, perfis, membros, eventos, publicações, insígnias, ranking e ações administrativas com a sessão correta. Se o servidor aplica CSP, verifique a autorização aos arquivos locais e aos recursos já empregados; não desative a política de segurança.

## Prévia sem backend

Extraia o ZIP completo. Na raiz extraída, execute `python -m http.server 8000` e abra `http://localhost:8000/PREVIA.html`. A prévia não consulta o Discord nem simula usuários ou estatísticas falsas. Você também pode abrir o HTML separado de prévia, que incorpora CSS, JS e artes, diretamente no navegador.

## Personalizações

- Paleta: variáveis no início de `assets/royal-christmas.css`.
- Brasão: `assets/royal-christmas/royal-crest.png` preserva o desenho fornecido; `royal-crest-natal.svg` usa a imagem original e uma decoração vetorial natalina. O emblema original não foi substituído por um redesenho gerado.
- Bruna: `bruna-hero.webp`, arte recortada do conceito ilustrado criado para o projeto. A página é HTML real, não uma imagem de interface com áreas clicáveis.
- Royal TV: edite o array `videos` em `assets/royal-christmas/conteudo.json`. Exemplo de formato: `{"titulo":"Título do vídeo","url":"https://www.youtube.com/watch?v=ID_DO_VIDEO"}`. A lista aceita links HTTPS de YouTube e Twitch e não inventa vídeos.
- Lista editorial de personagens: 19 integrantes, conforme a última lista fornecida. Está na seção `cast-book` dos HTMLs públicos; `conteudo.json` contém também uma referência editável para futura integração. Essa lista não é prova de vínculo, de cargo, nem substitui a lista oficial do Discord.
- Navegação: links e seções reais da página, com menu secundário. Não requer novas rotas no servidor.
- Árvore pessoal e Advento: dados salvos no `localStorage` do navegador, por origem. Não são coletivos, não concedem prêmios, não alteram fragmentos nem inventário do bot. Os 24 dias abrem conforme a data de Brasília em dezembro de 2026; o calendário permanece consultável após a temporada. Esses recursos são uma prévia local enquanto os sistemas separados não são implementados.
- Lucky Blocks: página informativa com link para Discord, sem sorteio no site, sem catálogo privado nem acesso a comprovantes.
- Os conteúdos de cassino e ranking de moedas antigos foram ocultados na página legada, pois não representam o projeto atual. Os IDs de compatibilidade permanecem para evitar falhas em scripts antigos.

## Revisão realizada

- Todos os IDs dos três HTMLs de origem preservados; sem duplicatas nos novos HTMLs.
- Conferência dos links internos e arquivos de arte referenciados.
- Validação de sintaxe do JavaScript novo e do script inline de administração.
- Análise sintática do CSS.
- Testes de interação via DOM simulado: limite e reset da árvore, persistência local, calendário com bloqueio de dias futuros, galeria, menu móvel, efeitos e configuração de horário.
- Limitação: o Chromium do ambiente bloqueou tanto `file://` quanto HTTP local; não foi possível concluir inspeção visual real de desktop/celular. Também não foi possível validar o CSS legado, os scripts externos originais, autenticação, permissões de servidor ou integração PostgreSQL. A implantação deve ser testada no seu ambiente antes de substituir a produção.

## Commit sugerido

`feat: reformula portal Royal com identidade natalina, galeria e experiências interativas`
