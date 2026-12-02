![Família Royal: bot administrativo e portal](docs/images/familia-royal-banner.png)

# Família Royal | Bot administrativo e portal

O projeto reúne o **bot administrativo da Família Royal** e o **Portal Royal**. No Discord, a equipe atende membros, acompanha ocorrências e organiza eventos. No portal, a comunidade explora perfis, insígnias, rankings e a agenda da Família.

**Python · discord.py · PostgreSQL · FastAPI**

[Discord](#no-discord) · [Portal Royal](#portal-royal) · [Comandos](#comandos-de-referência) · [Configuração](#configuração)

## No Discord

| Sistema | O que faz |
| --- | --- |
| **Atendimento** | Organiza tickets por categoria e dá à equipe uma fila de chamados. Mantém histórico, transcrições, avaliações e relatórios de atendimento. |
| **Auditoria** | Registra eventos configuráveis, como alterações em cargos, membros e canais. A equipe pode consultar o histórico e acompanhar a fila de entrega dos logs. |
| **Sorteios** | Reúne criação, configuração e acompanhamento em painéis, com encerramento automático e ferramentas para a equipe. |
| **Lucky Block** | Oferece 10 aberturas por ciclo, com recarga de 4 horas após a última abertura, além de coleção, ranking e metas comunitárias. Prêmios com estoque têm um fluxo de solicitação, validação e entrega. |
| **Convites e portaria** | Recebe novos membros, acompanha convites e mostra rankings de indicações. |
| **Benefícios e identidade da comunidade** | Reúne painéis de benefícios, histórico da Família, insígnias, notificações por cargos, eventos e votações. |

O bot usa comandos com prefixo **`!`** e painéis com **Discord Components V2** em fluxos como tickets, sorteios e Lucky Block. As permissões de uso variam conforme o comando e a configuração do servidor.

## Portal Royal

O portal roda junto com o bot, via FastAPI, e usa o Discord como fonte de identidade.

- **Área pública:** membros, equipe, perfis, insígnias, rankings, eventos e talentos da comunidade.
- **Área autenticada:** login com Discord para membros do servidor, edição do próprio perfil e ações como inscrição em eventos e interação com outros perfis.
- **Gestão:** rotas restritas para administrar conteúdo e recursos do portal.

O PostgreSQL guarda o estado de sistemas como tickets, sorteios, Lucky Block, auditoria e perfis. No módulo de auditoria, eventos ocorridos enquanto o bot está offline não são recuperados retroativamente.

## Comandos de referência

| Comando | Ação |
| --- | --- |
| `!painelticket` | Publica o painel de atendimento. |
| `!painelstaff` | Abre as ferramentas da equipe de atendimento. |
| `!logs` e `!painellogs` | Consultam o histórico e abrem a configuração dos registros. |
| `!painelsorteio` | Abre a central de sorteios. |
| `!painellucky` e `!luckyperfil` | Acessam o painel e o perfil do Lucky Block. |
| `!painelconvites` e `!topconvites` | Acessam o painel e o ranking de convites. |
| `!painelbeneficios`, `!painelinsignias` e `!painelpings` | Acessam benefícios, insígnias e preferências de avisos. |

## Configuração

O projeto foi configurado para a Família Royal. Para usar em outro servidor, ajuste os IDs de canais, cargos e servidor nos módulos correspondentes. Use primeiro um servidor de teste.

1. Clone o repositório, crie um ambiente virtual e instale as dependências de [`requirements.txt`](requirements.txt). O workflow do projeto usa Python 3.12 para a checagem de sintaxe.

   ```bash
   git clone https://github.com/eusants01/botadministrativo-discord.git
   cd botadministrativo-discord
   python -m venv .venv
   # Ative o ambiente virtual antes de instalar as dependências.
   python -m pip install -r requirements.txt
   ```

2. Copie [`.env.example`](.env.example) para `.env` e preencha os valores do seu ambiente. No deploy, use as variáveis do provedor. Os valores abaixo são exemplos.

   ```dotenv
   DISCORD_TOKEN=token_do_bot
   DATABASE_URL=postgresql://usuario:senha@host:5432/banco
   GUILD_ID=id_do_servidor
   PORT=8000
   ```

   Para habilitar o login no portal, configure também `DISCORD_CLIENT_ID`, `DISCORD_CLIENT_SECRET`, `DISCORD_REDIRECT_URI` e `ROYAL_SITE_SECRET`. Cadastre no Discord a mesma URL HTTPS de callback (rota `/auth/callback`) e use uma chave de sessão aleatória com pelo menos 32 caracteres. Mantenha credenciais e o `.env` fora do Git.

3. No Portal de Desenvolvedores do Discord, habilite **Server Members Intent** e **Message Content Intent**. Dê ao bot só as permissões necessárias para os módulos ativados. Para a auditoria dos eventos que dependem do Discord, inclua **Ver Registro de Auditoria**.
4. Inicie o bot e o portal com `python main.py`. A porta padrão do portal é `8000`; o login usa cookies seguros e requer HTTPS.

## Verificação

- Execute `python -m unittest discover -s tests -v` para rodar os testes unitários, sem credenciais de produção.
- O endpoint `GET /healthz` retorna `200` quando o Discord, os módulos e o PostgreSQL estão prontos; caso contrário, retorna `503`. Use essa rota para verificar a prontidão do serviço.
- Para ativar um novo módulo do Discord, adicione-o à lista explícita em [`utils/readiness.py`](utils/readiness.py).

## Estrutura

| Caminho | Responsabilidade |
| --- | --- |
| [`main.py`](main.py) | Inicialização do bot, conexão com o banco e carregamento dos módulos. |
| [`cogs/`](cogs/) | Sistemas e painéis do Discord. |
| [`painel.py`](painel.py) e [`royal_features.py`](royal_features.py) | Portal, autenticação, perfis e recursos da comunidade. |
| [`royal_site.html`](royal_site.html) e [`assets/`](assets/) | Interface do portal e arquivos visuais. |
| [`.github/workflows/`](.github/workflows/) | Testes, verificação de sintaxe e monitor de commits. |

Desenvolvido por **Daniel (Sants)** · [GitHub](https://github.com/eusants01)
