# Lucky Block ROYAL — Christmas Edition 2026

## Instalação
1. Faça backup do PostgreSQL e do `cogs/lucky_block.py` atualmente em produção.
2. Extraia o ZIP na raiz do repositório (junto ao `main.py`). Substitua `cogs/lucky_block.py` e adicione `sistemas/lucky_block/`. Não coloque os módulos de apoio dentro de `cogs/`.
3. Edite `sistemas/lucky_block/config.py`. Todos os IDs, permissões, recompensas, preços cosméticos e referências de banners ficam ali. Informe `CANAL_ARVORE_NATAL` para publicar a árvore no canal existente; `0` desativa apenas o painel público.
4. Reinicie o bot (discord.py 2.6+ e `bot.pool` PostgreSQL). As migrações são aditivas. Não é necessário apagar as tabelas atuais.
5. Execute `!painellucky` e `!luckydiagnostico`. Se configurou o canal da árvore, execute `!painelarvoreroyal`.

## Regras preservadas
- 10 aberturas, recarga de 4h após a última. As 13 premiações do arquivo enviado mantêm todos os campos antigos e as chances absolutas (total de 6,191% com o catálogo Python original). Overrides existentes no banco podem alterar a soma efetiva.
- `CATALOGO_PRIORIDADE = "banco"` preserva overrides do editor ao carregar. Se você prefere o Python para o catálogo já cadastrado, use `"codigo"`; mudanças no editor desses itens deixam de prevalecer após reiniciar. As configurações de anúncio/alerta explícitas no Python prevalecem em ambos os modos.
- `anunciar`, `banner_anuncio`, `mencionar_everyone` (`None` usa a regra global) e `notificar_equipe` (alertas de estoque) são configuráveis por prêmio. O comando `!luckycatalogo` passa a ser exclusivo do proprietário (configure `CATALOGO_PRIVADO` se preferir o acesso anterior).
- Abertura cinematográfica continua desativada, conforme o arquivo enviado (`ATIVAR_ABERTURA_CINEMATOGRAFICA = False`). Pode ativá-la no config após testar os banners. Prêmios indisponíveis não são redistribuídos; a abertura sem prêmio concede fragmentos conforme a regra anterior.
- A oficina utiliza fragmentos disponíveis, mas os selos históricos usam o total já obtido. Enfeites únicos, sem transferência ou troca por prêmios reais. O calendário libera os dias anteriores de dezembro até 31/12 no horário de São Paulo; após esse prazo a temporada fica somente para consulta. Alterar o ano cria uma temporada nova.
- A árvore é um contador comunitário independente, sem integração direta ao banco de outro cog. Pode publicar no canal existente, sem apagar mensagens ou editar o sistema anterior. A publicação inicial é manual.

## Comandos novos
`!luckycalendario`, `!luckyoficina`, `!luckyarvore`, `!luckynatalcolecao`, `!luckyfestival`, `!luckymeusresgates` (alias `!luckymeuspresentes`), `!painelarvoreroyal` (dono).

Pré-visualizações privadas sem alterações: `!testarlucky painel`, `!testarlucky calendario`, `!testarlucky oficina`, `!testarlucky arvore`, `!testarlucky natal_colecao`, `!testarlucky festival`, `!testarlucky meus_resgates`.

## Banners (opcionais, nenhum arquivo de imagem é incluído)
Dentro de `assets/lucky_block/`: `natal_painel.png`, `natal_perfil.png`, `natal_calendario.png`, `natal_oficina.png`, `natal_arvore.png`, `natal_colecao.png`, `natal_resgates.png`, `natal_festival.png`, `natal_ranking.png`, `natal_meta.png`, `natal_reposicao.png`, `natal_caixa_vazia.png`, `natal_anuncio_raro.png`, `natal_anuncio_epico.png`, `natal_anuncio_lendario.png`, `natal_anuncio_secreto.png`. Enfeites: `enfeites/sino.png`, `enfeites/floco.png`, `enfeites/esfera.png`, `enfeites/biscoito.png`, `enfeites/fenix.png`, `enfeites/estrela.png`. Banners existentes e arte individual das premiações continuam válidos. O sistema usa fallback quando disponível.

## Validação
Compilação de todos os arquivos, comparação AST do catálogo e comandos, checagem de parâmetros SQL, simulação estrutural de views e testes isolados de calendário, oficina e árvore passaram. Não foi possível instalar discord.py ou asyncpg no ambiente de teste, e não há acesso ao PostgreSQL real. Não houve teste integrado ao servidor. A fila de DMs cobre somente novos ganhos e tem até cinco tentativas automáticas; falhas permanentes (DM fechada) são encaminhadas ao fluxo manual. Falhas entre o envio ao Discord e a confirmação no banco ainda podem ocasionar duplicação. O cache de ranking/meta é de 15 segundos; não há uma tabela de estatísticas agregadas. Antes do deploy, valide o módulo de tickets atual e os botões em ambiente de testes.
