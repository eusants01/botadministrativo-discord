"""Royal Studio: read-only website bridge for real public Lucky Block announcements.
Loaded before painel.start_painel by the existing extension loader.
"""
from __future__ import annotations

import asyncio
import logging
from time import monotonic

from fastapi import HTTPException
from fastapi.responses import JSONResponse

LOG = logging.getLogger('royal.web.live')

# The Discord message snowflake orders by actual publication, not opening time.
# No private claims, odds, stock, protocols or ticket information cross this API.
PUBLIC_WINS = '''SELECT public_message_id, user_id, reward_name, reward_rarity, created_at
 FROM lucky_wins
 WHERE guild_id=$1 AND public_message_id IS NOT NULL AND reward_name IS NOT NULL
 ORDER BY public_message_id DESC LIMIT 30'''

RARITIES = {'rare':'Rara', 'epic':'Épica', 'legendary':'Lendária', 'secret':'Secreta'}

class PublicLuckyFeed:
    def __init__(self, bot, guild_id):
        self.bot, self.guild_id = bot, guild_id
        self.lock = asyncio.Lock()
        self.cached = None
        self.expires = 0.0

    async def get(self):
        if self.cached is not None and monotonic() < self.expires:
            return self.cached
        async with self.lock:
            if self.cached is not None and monotonic() < self.expires:
                return self.cached
            pool = getattr(self.bot, 'pool', None)
            guild = self.bot.get_guild(self.guild_id)
            if pool is None or guild is None or not self.bot.is_ready():
                raise HTTPException(503, 'Sincronização temporariamente indisponível.')
            try:
                rows = await asyncio.wait_for(pool.fetch(PUBLIC_WINS, self.guild_id), timeout=4)
            except Exception:
                LOG.exception('Falha ao consultar mural público Lucky Block')
                raise HTTPException(503, 'Conquistas temporariamente indisponíveis.') from None
            items = []
            for row in rows:
                rarity = row['reward_rarity']
                if rarity not in RARITIES:
                    continue
                member = guild.get_member(row['user_id'])
                # No network calls per winner; avoid revealing departed users' IDs.
                if member is None or member.bot:
                    continue
                items.append({'id': str(row['public_message_id']),
                    'winner': member.display_name[:100],
                    'avatar': str(member.display_avatar.replace(size=128).url),
                    'reward': row['reward_name'][:100], 'rarity': rarity,
                    'rarity_label': RARITIES[rarity],
                    'created_at': row['created_at'].isoformat()})
            self.cached = {'wins': items, 'poll_seconds': 20}
            self.expires = monotonic() + 8
            return self.cached

async def setup(bot):
    import painel
    from painel import app, GUILD_ID
    from sistemas.lucky_block.portal import instalar
    instalar(app,bot,painel)
    path = '/api/royal/lucky-live'
    if any(getattr(route, 'path', None) == path for route in app.routes):
        return
    feed = PublicLuckyFeed(bot, GUILD_ID)

    async def lucky_live():
        data = await feed.get()
        return JSONResponse(data, headers={'Cache-Control': 'no-store'})

    app.add_api_route(path, lucky_live, methods=['GET'], include_in_schema=False)
    LOG.info('Royal Studio: mural Lucky Block integrado ao portal')
