# Lucky Block ROYAL 4.0 — instalação

Atualização sobre o ZIP `botadministrativo-discord(20261203-231324).zip`.

## Instalar
1. Faça backup do repositório e do PostgreSQL.
2. Extraia **na raiz** do projeto, ao lado de `main.py`, preservando os caminhos. Substitua somente os arquivos do pacote. Não apague `painel.py`, `cogs/tickets_royal.py`, `sistemas/lucky_block/natal.py`, as artes anteriores nem os demais arquivos.
3. Confira `sistemas/lucky_block/config.py`. Os 13 prêmios e as configurações originais foram preservados. Se alterou o config depois de enviar o ZIP, mescle suas mudanças antes de substituir.
4. Os canais `CANAL_LOGS_RESGATES` e `CANAL_LOGS_TECNICOS` começam em `0`: auditoria no banco e logs do Railway. Para enviar ao Discord, preencha com canais privados apropriados, acessíveis apenas à equipe autorizada. O canal de estoque e os IDs de permissões anteriores continuam iguais. `BANNER_ADMINISTRATIVO` aponta para `assets/lucky_block/painel_admin.webp`, arte natalina reaproveitada da coleção da Família.
5. As dependências atuais continuam sendo necessárias: `discord.py>=2.6`, `asyncpg`, FastAPI e demais requisitos originais. Envie os arquivos alterados ao GitHub e implante no Railway. O carregamento do cog executa migrações aditivas; não há script manual nem reset de estoque/histórico. Se o banco não permitir criar funções/triggers, o cog não será carregado até resolver a permissão de migração.
6. Rode `!luckydiagnostico`, `!testarlucky admin`, `!paineladminlucky`, `!painellucky` e `!luckymeusresgates`. Confira o site em `/#lucky` com login Discord. O mural público existente permanece; a nova seção privada permite consultar e solicitar recompensas próprias. As aberturas continuam exclusivamente no Discord.

## Novos comandos
| Comando | Ação |
|---|---|
| `!paineladminlucky` | Envia painel administrativo privado, filtrado por permissão |
| `!luckymanutencao on` / `off` | Suspende/reativa novas aberturas (dono); preserva resgates |
| `!luckyadicionarestoque clover 5` | Soma 5 unidades, atomicamente, com a permissão existente |
| `!luckyadicionarestoque clover -1 ajuste de inventário` | Reduz uma unidade (somente dono, motivo obrigatório) |
| `!luckyreenviardm 123` | Reativa a fila de DM de prêmio ainda sem envio (dono) |
| `!luckycomparar clover` | Compara código, banco e catálogo efetivo (dono) |
| `!luckyrestaurarcatalogo clover CONFIRMAR` | Remove override específico e restaura cadastro definido no Python, sem alterar estoque (dono) |
| `!luckycolecionaveis` | Lista seis lembranças cosméticas |
| `!luckycolecionar coroa` | Guarda uma lembrança gratuitamente, sem efeito sobre sorteios |
| `!testarlucky admin` | Prévia administrativa com menu desativado |

Os 35 comandos anteriores continuam presentes. `!luckyestoque CODIGO QUANTIDADE` continua ajustando o total disponível; reduções agora exigem motivo. O menu de premiações permanece separado e organizado como no painel anterior. A central pessoal permite filtros e paginação de 8 registros. Os colecionáveis também aparecem na central privada do site e permitem optar por substituir o título do próprio perfil já criado. Não concedem privilégios.

## Cuidados de implantação
- A nova integração descobre o módulo do `TicketsCog` carregado, incluindo `cogs/tickets_royal.py`. Comprovantes só são enviados em tickets explicitamente identificados como resgates Lucky. Denúncias, outros atendimentos e tickets fechados/trancados não são reutilizados. Continua valendo o limite de tickets da Central: se outro atendimento impedir a abertura, a recompensa ficará registrada até que a equipe resolva.
- O painel web usa a sessão OAuth existente, verifica associação ao servidor, origem de requisições de escrita e propriedade de cada prêmio. Os registros privados não entram no mural público. O URL de retorno OAuth deve continuar corretamente configurado.
- Logs em canais são opcionais, e os novos eventos são gravados a partir da instalação; o histórico antigo não é reconstruído. Os relatórios de motivos detalhados não inventam motivos para aberturas antigas.
- As filas são separadas por tipo de operação. O backoff progressivo é aplicado às DMs de vitória. Não foram criadas novas tabelas agregadas de ranking; permanecem índices e cache existentes. A modularização é incremental, não uma reescrita total. As atividades natalinas anteriores permanecem no módulo separado `natal.py` e comandos legados, sem mudança na navegação principal.
- Os testes locais verificaram sintaxe Python/JS, preservação integral da classe PainelLucky e dos 13 cadastros, manutenção dos 35 comandos anteriores, resolução dinâmica do módulo de tickets, rejeição de tickets indevidos, paginação, predicados e colecionáveis com dados simulados, integridade da imagem e referências HTML/JS. Não houve execução com Discord, PostgreSQL real nem teste ponta a ponta no Railway. Teste com um prêmio próprio já registrado antes de anunciar o upgrade.

Commit sugerido:
`feat: evolui Lucky Block Royal 4.0 com central administrativa, resgates e portal integrado`
