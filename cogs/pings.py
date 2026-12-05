from __future__ import annotations

import asyncio
import logging
import time
from weakref import WeakValueDictionary
from pathlib import Path

import discord
from discord.ext import commands
from fastapi import HTTPException, Request  # rotas do portal (anotações resolvidas no módulo)

LOG = logging.getLogger('royal.notificacoes')
# Identidade Natal ROYAL — vermelho, verde e dourado.
COR = discord.Colour.from_rgb(139, 32, 45)
COR_SUCESSO = discord.Colour.from_rgb(35, 122, 83)
COR_ALERTA = discord.Colour.from_rgb(212, 175, 55)
SEM_MENCOES = discord.AllowedMentions.none()
EMOJI_SINO = '<a:animated_Notifications:1557622860569120821>'
BANNER = Path(__file__).resolve().parent.parent / 'assets' / 'notificacoes_royal.png'
STAFF_IDS = {1553832098404499516, 1553832097905377422}
COOLDOWN = 3.0

# Somente estes cinco cargos podem ser alterados pelo painel.
NOTIFICACOES = {
    'sorteios': {
        'nome': 'Sorteios', 'emoji': '🎁', 'id': 1555798698410377246,
        'desc': 'Presentes, premiações e novos sorteios.',
    },
    'eventos': {
        'nome': 'Eventos', 'emoji': '🎉', 'id': 1555798699643375717,
        'desc': 'Encontros, desafios e atividades especiais.',
    },
    'anuncios': {
        'nome': 'Anúncio', 'emoji': '📢', 'id': 1555798703586152458,
        'desc': 'Comunicados oficiais e novidades da Royal.',
    },
    'videos': {
        'nome': 'Vídeos', 'emoji': '🎬', 'id': 1557612576798544002,
        'desc': 'Vídeos, clipes e conteúdos da Família.',
    },
    'parcerias': {
        'nome': 'Parcerias', 'emoji': '🤝', 'id': 1568869492040138883,
        'desc': 'Novas conexões e comunidades parceiras.',
    },
}


CREATE_TABLE = '''
CREATE TABLE IF NOT EXISTS pings_paineis (
  guild_id BIGINT NOT NULL,
  channel_id BIGINT NOT NULL,
  message_id BIGINT NOT NULL,
  PRIMARY KEY (guild_id, message_id)
)'''


def staff(m: discord.Member) -> bool:
    return m.guild_permissions.manage_guild or m.guild_permissions.administrator or any(
        r.id in STAFF_IDS for r in m.roles
    )


def ids_ativos(member: discord.Member) -> set[str]:
    member_ids = {r.id for r in member.roles}
    return {k for k, value in NOTIFICACOES.items() if value['id'] in member_ids}


def cargos_gerenciaveis(guild: discord.Guild) -> tuple[dict[str, discord.Role], list[str]]:
    me = guild.me
    if me is None:
        return {}, ['Não foi possível identificar o cargo do bot.']
    if not me.guild_permissions.manage_roles:
        return {}, ['O bot precisa da permissão Gerenciar Cargos.']
    available, errors = {}, []
    for key, info in NOTIFICACOES.items():
        role = guild.get_role(info['id'])
        if role is None:
            errors.append(f"{info['nome']}: cargo {info['id']} não encontrado.")
        elif role.is_default() or role.managed or role >= me.top_role:
            errors.append(f"{info['nome']}: cargo não gerenciável pela hierarquia do bot.")
        else:
            available[key] = role
    return available, errors


def card(title: str, body: str, *, tone: discord.Colour = COR) -> discord.ui.LayoutView:
    view = discord.ui.LayoutView(timeout=None)
    cont = discord.ui.Container(accent_colour=tone)
    cont.add_item(discord.ui.TextDisplay(f'## {title}'))
    cont.add_item(discord.ui.Separator(spacing=discord.SeparatorSpacing.small))
    cont.add_item(discord.ui.TextDisplay(body))
    view.add_item(cont)
    return view


def resumo_preferencias(active: set[str]) -> str:
    linhas = [f"> `{'✅' if k in active else '🔕'}` **{i['nome']}** — "
              f"{'Ativada' if k in active else 'Desativada'}"
              for k, i in NOTIFICACOES.items()]
    return ("**☰・SUAS PREFERÊNCIAS**\n" + "\n".join(linhas)
            + f"\n\n-# {len(active)}/{len(NOTIFICACOES)} categorias ativas • Família ROYAL")


class PreferenceEngine:
    """Atualiza exclusivamente os cargos autorizados; confirmações sempre privadas."""

    def __init__(self, cog: 'NotificacoesRoyal'):
        self.cog = cog

    async def aplicar(self, guild: discord.Guild, member_id: int, target_of) -> dict:
        """Núcleo único (Discord e site): consulta o estado real, aplica só a diferença
        nos cinco cargos autorizados e confirma o resultado. Deve rodar sob lock_for."""
        manage, _ = cargos_gerenciaveis(guild)
        if not manage:
            return {'erro': 'Não consigo gerenciar os cargos agora. Avise a equipe.'}
        member = await guild.fetch_member(member_id)
        active = ids_ativos(member)
        target = target_of(active) & NOTIFICACOES.keys()
        unavailable = {k for k in (active ^ target) if k not in manage}
        added, removed, failed = set(), set(), set()
        for k, role in manage.items():
            if (k in active) == (k in target):
                continue
            try:
                if k in target:
                    await member.add_roles(role, reason='Royal — ativar notificação', atomic=True)
                    added.add(k)
                else:
                    await member.remove_roles(role, reason='Royal — desativar notificação', atomic=True)
                    removed.add(k)
            except discord.HTTPException:
                failed.add(k)
                LOG.exception('Falha ao alterar %s para %s', k, member.id)
        after = (active | added) - removed
        confirmed = True
        if failed:
            try:
                after = ids_ativos(await guild.fetch_member(member.id))
            except discord.HTTPException:
                confirmed = False
        return {'added': added, 'removed': removed, 'failed': failed, 'unavailable': unavailable,
                'after': after, 'confirmed': confirmed}

    async def change(self, interaction: discord.Interaction, selected: set[str], mode: str = 'toggle'):
        guild, member = interaction.guild, interaction.user
        if guild is None or not isinstance(member, discord.Member):
            return await interaction.response.send_message('❌ Utilize este painel no servidor.', ephemeral=True)
        if mode not in {'toggle', 'all', 'none'} or (mode == 'toggle' and not selected <= NOTIFICACOES.keys()):
            return await interaction.response.send_message(
                '⚠️ Esta opção pertence a um painel antigo. Utilize a central atualizada.', ephemeral=True)
        # Reconhece a interação antes de aguardar lock ou chamadas HTTP.
        await interaction.response.defer(ephemeral=True, thinking=True)
        key = (guild.id, member.id)
        async with self.cog.lock_for(key):
            now = time.monotonic()
            if now - self.cog.last_used.get(key, -100) < COOLDOWN:
                return await interaction.followup.send('⏳ Aguarde alguns segundos para alterar novamente.', ephemeral=True)
            self.cog.remember_use(key, now)
            def target_of(active):
                if mode == 'toggle':
                    return active ^ selected
                return active | set(NOTIFICACOES) if mode == 'all' else set()
            try:
                res = await self.aplicar(guild, member.id, target_of)
            except discord.HTTPException:
                LOG.exception('Falha ao consultar membro %s', member.id)
                return await interaction.followup.send('❌ Não consegui consultar seus cargos. Tente novamente.', ephemeral=True)
            if 'erro' in res:
                return await interaction.followup.send('❌ ' + res['erro'], ephemeral=True)
            added, removed, failed, unavailable = res['added'], res['removed'], res['failed'], res['unavailable']
            after, confirmed = res['after'], res['confirmed']
            def nomes(keys):
                return ', '.join(i['nome'] for k, i in NOTIFICACOES.items() if k in keys)
            details = []
            if added:
                details.append('> `✅` **Ativadas:** ' + nomes(added))
            if removed:
                details.append('> `🔕` **Desativadas:** ' + nomes(removed))
            if unavailable:
                details.append('> `⚠️` **Indisponíveis:** ' + nomes(unavailable))
            if failed:
                details.append('> `⚠️` **Falha de alteração:** ' + nomes(failed))
            if not details:
                details.append('Suas preferências já estavam configuradas dessa forma.')
            details.append(resumo_preferencias(after) if confirmed else
                           '-# Não consegui confirmar todos os cargos. Consulte Minhas notificações.')
            warning = bool(failed or unavailable)
            title = '⚠️ ATUALIZAÇÃO PARCIAL' if warning else '🔔 PREFERÊNCIAS SALVAS'
            await interaction.followup.send(
                view=card(title, '\n'.join(details[:-1]) + '\n\n' + details[-1],
                          tone=COR_ALERTA if warning else COR_SUCESSO),
                ephemeral=True, allowed_mentions=SEM_MENCOES)

    async def mine(self, interaction: discord.Interaction):
        if interaction.guild is None or not isinstance(interaction.user, discord.Member):
            return await interaction.response.send_message('❌ Este recurso funciona apenas no servidor.', ephemeral=True)
        await interaction.response.defer(ephemeral=True, thinking=True)
        try:
            async with self.cog.lock_for((interaction.guild.id, interaction.user.id)):
                member = await interaction.guild.fetch_member(interaction.user.id)
                active = ids_ativos(member)
        except discord.HTTPException:
            return await interaction.followup.send('❌ Não consegui consultar seus cargos. Tente novamente.', ephemeral=True)
        await interaction.followup.send(view=card('📋 MEU CENTRO DE NOTIFICAÇÕES', resumo_preferencias(active)),
                                        ephemeral=True, allowed_mentions=SEM_MENCOES)


class PingSelect(discord.ui.Select):
    def __init__(self, cog: 'NotificacoesRoyal', *, legacy: bool = False):
        opts = [discord.SelectOption(label=i['nome'], value=k, description=i['desc'], emoji=i['emoji'])
                for k, i in NOTIFICACOES.items()]
        if legacy:
            opts.extend([
                discord.SelectOption(label='Ativar todas', value='__todas', emoji='✅'),
                discord.SelectOption(label='Desativar todas', value='__nenhuma', emoji='🚫'),
            ])
        super().__init__(placeholder='🔔 Ativar ou desativar categorias', min_values=1,
                         max_values=len(opts) if legacy else len(NOTIFICACOES), options=opts,
                         custom_id='pings:select' if legacy else 'royal:pings:select:v2')
        self.cog = cog
        self.legacy = legacy

    async def callback(self, interaction: discord.Interaction):
        selected = set(self.values)
        especiais = selected & {'__nenhuma', '__todas'}
        if especiais and (len(selected) != 1):
            return await interaction.response.send_message('⚠️ Selecione apenas uma ação geral por vez.', ephemeral=True)
        mode = 'none' if '__nenhuma' in selected else 'all' if '__todas' in selected else 'toggle'
        await PreferenceEngine(self.cog).change(interaction, selected, mode)


class OptionButton(discord.ui.Button):
    def __init__(self, cog: 'NotificacoesRoyal', mode: str, *, legacy: bool = False):
        items = {
            'mine': ('Minhas notificações', '📋', 'pings:minhas' if legacy else 'royal:pings:mine:v2'),
            'all': ('Ativar todas', '✅', 'royal:pings:all:v2'),
            'none': ('Desativar todas', '🔕', 'royal:pings:none:v2'),
        }
        label, emoji, custom_id = items[mode]
        super().__init__(label=label, emoji=emoji, custom_id=custom_id, style={'mine': discord.ButtonStyle.secondary, 'all': discord.ButtonStyle.success, 'none': discord.ButtonStyle.secondary}[mode])
        self.cog, self.mode = cog, mode

    async def callback(self, interaction: discord.Interaction):
        engine = PreferenceEngine(self.cog)
        if self.mode == 'mine':
            return await engine.mine(interaction)
        await engine.change(interaction, set(), self.mode)


class RoyalPingPanel(discord.ui.LayoutView):
    def __init__(self, cog: 'NotificacoesRoyal', banner_uri: str | None = None):
        super().__init__(timeout=None)
        c = discord.ui.Container(accent_colour=COR)
        if banner_uri:
            c.add_item(discord.ui.MediaGallery(discord.MediaGalleryItem(media=banner_uri)))
        c.add_item(discord.ui.TextDisplay(
            f'## {EMOJI_SINO} CONEXÃO ROYAL・NOTIFICAÇÕES\n'
            'O melhor da Família, do seu jeito. Escolha as novidades que deseja receber '
            'e fique por dentro dos momentos que mais importam para você. ❤️'))
        c.add_item(discord.ui.Separator(spacing=discord.SeparatorSpacing.small))
        c.add_item(discord.ui.TextDisplay(
            '**☰・ESCOLHA O QUE ACOMPANHAR**\n' + '\n'.join(
                f"> `{i['emoji']}` **{i['nome']}**\n> -# {i['desc']}"
                for i in NOTIFICACOES.values())))
        c.add_item(discord.ui.Separator(spacing=discord.SeparatorSpacing.small))
        c.add_item(discord.ui.TextDisplay(
            '**☰・PERSONALIZE SUA EXPERIÊNCIA**\n'
            '> `🔔` Selecione uma ou mais categorias para alternar o estado.\n'
            '> `📋` Consulte suas preferências a qualquer momento.'))
        c.add_item(discord.ui.ActionRow(PingSelect(cog)))
        c.add_item(discord.ui.ActionRow(OptionButton(cog, 'mine'), OptionButton(cog, 'all'), OptionButton(cog, 'none')))
        self.add_item(c)


class LegacyPingPanel(discord.ui.View):
    """Mantém interativos os embeds de notificações enviados pelo cog antigo."""
    def __init__(self, cog: 'NotificacoesRoyal'):
        super().__init__(timeout=None)
        self.add_item(PingSelect(cog, legacy=True))
        self.add_item(OptionButton(cog, 'mine', legacy=True))


class NotificacoesRoyal(commands.Cog, name='Pings'):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.last_used: dict[tuple[int, int], float] = {}
        self.locks = WeakValueDictionary()
        self._last_cleanup = 0.0
        self._views = []

    def lock_for(self, key: tuple[int, int]) -> asyncio.Lock:
        lock = self.locks.get(key)
        if lock is None:
            lock = asyncio.Lock()
            self.locks[key] = lock
        return lock

    def remember_use(self, key, now):
        if now - self._last_cleanup >= 60:
            self.last_used = {k: t for k, t in self.last_used.items() if now - t < COOLDOWN}
            self._last_cleanup = now
        self.last_used[key] = now

    @property
    def pool(self):
        return getattr(self.bot, 'pool', None)

    async def cog_load(self):
        self._registrar_site()
        self._views = [RoyalPingPanel(self), LegacyPingPanel(self)]
        for view in self._views:
            self.bot.add_view(view)
        if self.pool is not None:
            try:
                await self.pool.execute(CREATE_TABLE)
            except Exception:
                LOG.exception('Não consegui preparar o registro de painéis; seleção de cargos continua disponível.')
        LOG.info('Central de Notificações Royal inicializada.')

    def _registrar_site(self):
        """Central de notificações do portal: mesmas regras, cargos e lock do painel do Discord."""
        try:
            import painel
        except Exception:
            LOG.warning('Portal indisponível; central web de notificações não registrada.')
            return
        app = painel.app
        first = getattr(app.state, 'pings_cog', None) is None
        app.state.pings_cog = self
        if not first:
            return
        get = lambda: app.state.pings_cog

        async def sessao(req):
            uid = await painel.authenticated(req)
            g = painel.guild()
            if g is None:
                raise HTTPException(503, 'Discord indisponível agora. Tente em instantes.')
            return g, uid

        def estado(g, member):
            manage, _ = cargos_gerenciaveis(g)
            active = ids_ativos(member)
            return {'categorias': [{'id': k, 'nome': i['nome'], 'emoji': i['emoji'], 'descricao': i['desc'],
                                    'ativa': k in active, 'disponivel': k in manage}
                                   for k, i in NOTIFICACOES.items()],
                    'gerenciavel': bool(manage)}

        @app.get('/api/notificacoes')
        async def ver(req: Request):
            g, uid = await sessao(req)
            try:
                member = await g.fetch_member(uid)
            except discord.HTTPException:
                raise HTTPException(403, 'É necessário estar no servidor da Família Royal.')
            return estado(g, member)

        @app.post('/api/notificacoes')
        async def alterar(req: Request):
            g, uid = await sessao(req)
            origin = req.headers.get('origin', '').rstrip('/')
            from urllib.parse import urlsplit
            red = urlsplit(painel.oauth_status()['redirect_uri'])
            if red.scheme != 'https' or origin != f'{red.scheme}://{red.netloc}':
                raise HTTPException(403, 'Origem não autorizada.')
            try:
                body = await req.json()
            except Exception:
                raise HTTPException(400, 'JSON inválido.')
            # Só chaves conhecidas: o cliente nunca envia IDs de cargo.
            mode = body.get('modo') if isinstance(body, dict) else None
            desejado = body.get('desejado') if isinstance(body, dict) else None
            if mode == 'definir':
                if not (isinstance(desejado, dict) and desejado and set(desejado) <= NOTIFICACOES.keys()
                        and all(isinstance(v, bool) for v in desejado.values())):
                    raise HTTPException(422, 'Preferências inválidas.')
                def target_of(active):
                    return (active - {k for k, v in desejado.items() if not v}) | {k for k, v in desejado.items() if v}
            elif mode in ('todas', 'nenhuma'):
                def target_of(active):
                    return set(NOTIFICACOES) if mode == 'todas' else set()
            else:
                raise HTTPException(422, 'Modo inválido.')
            cog = get(); key = (g.id, uid)
            async with cog.lock_for(key):
                now = time.monotonic()
                if now - cog.last_used.get(key, -100) < COOLDOWN:
                    raise HTTPException(429, 'Aguarde alguns segundos para alterar novamente.')
                cog.remember_use(key, now)
                try:
                    res = await PreferenceEngine(cog).aplicar(g, uid, target_of)
                except discord.HTTPException:
                    raise HTTPException(502, 'Não consegui consultar seus cargos no Discord. Tente novamente.')
            if 'erro' in res:
                raise HTTPException(503, res['erro'])
            nomes = lambda ks: [NOTIFICACOES[k]['nome'] for k in NOTIFICACOES if k in ks]
            return {'ok': not (res['failed'] or res['unavailable']), 'confirmado': res['confirmed'],
                    'ativadas': nomes(res['added']), 'desativadas': nomes(res['removed']),
                    'falharam': nomes(res['failed']), 'indisponiveis': nomes(res['unavailable']),
                    'categorias': [{'id': k, 'ativa': k in res['after']} for k in NOTIFICACOES]}

    async def cog_unload(self):
        for view in self._views:
            view.stop()
        self._views.clear()

    async def _record(self, guild_id: int, channel_id: int, message_id: int):
        if self.pool:
            await self.pool.execute(CREATE_TABLE)
            await self.pool.execute('''INSERT INTO pings_paineis(guild_id,channel_id,message_id)
                                       VALUES($1,$2,$3) ON CONFLICT DO NOTHING''', guild_id, channel_id, message_id)

    @staticmethod
    def _image_reference(message: discord.Message) -> str | None:
        # A URL do anexo continua válida ao editar componentes, sem reenviar arquivo.
        for attachment in message.attachments:
            if attachment.filename == BANNER.name:
                return f'attachment://{attachment.filename}'
        return None

    async def _publish(self, channel: discord.TextChannel, *, attach: bool = True):
        if attach and BANNER.is_file():
            try:
                with BANNER.open('rb') as image:
                    return await channel.send(view=RoyalPingPanel(self, f'attachment://{BANNER.name}'),
                                              file=discord.File(image, filename=BANNER.name),
                                              allowed_mentions=SEM_MENCOES)
            except OSError:
                LOG.exception('Banner indisponível; publicando sem imagem.')
            except discord.HTTPException as exc:
                if exc.status not in (400, 413):
                    raise
                LOG.warning('Banner recusado; publicando sem imagem: %s', exc)
        return await channel.send(view=RoyalPingPanel(self), allowed_mentions=SEM_MENCOES)

    @commands.command(name='painelpings', aliases=['painel_notificacoes'])
    @commands.guild_only()
    async def painelpings(self, ctx: commands.Context, canal: discord.TextChannel | None = None):
        if not staff(ctx.author):
            return await ctx.reply('⛔ Comando exclusivo da equipe Royal.', mention_author=False)
        dest = canal or ctx.channel
        if not isinstance(dest, discord.TextChannel) or ctx.guild.me is None:
            return await ctx.reply('❌ Informe um canal de texto válido.', mention_author=False)
        perms = dest.permissions_for(ctx.guild.me)
        if not perms.view_channel or not perms.send_messages:
            return await ctx.reply('❌ Verifique as permissões de visualizar e enviar mensagens.', mention_author=False)
        try:
            msg = await self._publish(dest, attach=perms.attach_files)
        except discord.HTTPException:
            LOG.exception('Falha ao publicar painel')
            return await ctx.reply('❌ Não foi possível publicar o painel.', mention_author=False)
        notice = ''
        try:
            if self.pool is None:
                raise RuntimeError('Pool indisponível')
            await self._record(ctx.guild.id, dest.id, msg.id)
        except Exception:
            LOG.exception('Painel publicado, mas não registrado')
            notice = '\n⚠️ Publicado, mas não registrado no PostgreSQL para futuras atualizações.'
        await ctx.reply(f'✅ Central Royal publicada em {dest.mention}: {msg.jump_url}' + notice,
                        mention_author=False, allowed_mentions=SEM_MENCOES)

    @commands.command(name='atualizarpings')
    @commands.guild_only()
    async def atualizarpings(self, ctx: commands.Context):
        if not staff(ctx.author):
            return await ctx.reply('⛔ Comando exclusivo da equipe Royal.', mention_author=False)
        if not self.pool:
            return await ctx.reply('❌ PostgreSQL indisponível.', mention_author=False)
        try:
            rows = await self.pool.fetch('SELECT channel_id,message_id FROM pings_paineis WHERE guild_id=$1', ctx.guild.id)
        except Exception:
            LOG.exception('Falha ao consultar painéis')
            return await ctx.reply('❌ Não consegui consultar os painéis no PostgreSQL.', mention_author=False)
        updated, old, lost, errors = 0, 0, 0, 0
        for row in rows:
            channel = ctx.guild.get_channel(row['channel_id'])
            try:
                if channel is None:
                    channel = await ctx.guild.fetch_channel(row['channel_id'])
                msg = await channel.fetch_message(row['message_id'])
                # Mensagens antigas com embeds são mantidas, mas o comando pode criar a versão nova.
                if bool(getattr(msg.flags, 'is_components_v2', False)):
                    await msg.edit(view=RoyalPingPanel(self, self._image_reference(msg)), attachments=msg.attachments, allowed_mentions=SEM_MENCOES)
                    updated += 1
                else:
                    old += 1
            except discord.NotFound:
                await self.pool.execute('DELETE FROM pings_paineis WHERE guild_id=$1 AND message_id=$2', ctx.guild.id, row['message_id'])
                lost += 1
            except (discord.HTTPException, AttributeError):
                errors += 1
                LOG.exception('Não foi possível atualizar painel %s', row['message_id'])
        await ctx.reply(f'✅ Atualizados: **{updated}**. Legados ainda ativos: **{old}**. Removidos: **{lost}**. Falhas: **{errors}**.\n'
                        'Use `!painelpings` para publicar o layout novo caso tenha painéis antigos.', mention_author=False)

    @commands.command(name='statuspings')
    @commands.guild_only()
    async def statuspings(self, ctx: commands.Context):
        if not staff(ctx.author):
            return await ctx.reply('⛔ Comando exclusivo da equipe Royal.', mention_author=False)
        usable, problems = cargos_gerenciaveis(ctx.guild)
        lines = [f"> `{n['emoji']}` **{n['nome']}** — {len(ctx.guild.get_role(n['id']).members)} integrantes"
                 if ctx.guild.get_role(n['id']) else f"> `⚠️` {n['nome']} — cargo ausente"
                 for n in NOTIFICACOES.values()]
        body = '\n'.join(lines) + (f'\n\n**Atenção**\n' + '\n'.join(problems) if problems else '\n\n✅ Cargos configurados corretamente.')
        body += f'\n-# {len(usable)}/{len(NOTIFICACOES)} cargos gerenciáveis.'
        await ctx.send(view=card('📊 STATUS DAS NOTIFICAÇÕES', body), allowed_mentions=SEM_MENCOES)


async def setup(bot: commands.Bot):
    await bot.add_cog(NotificacoesRoyal(bot))
