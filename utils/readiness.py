"""Verifica se o processo principal pode atender Discord e portal."""
import asyncio

BOT_EXTENSIONS = (
    "cogs.beneficios_royal",
    "cogs.convites",
    "cogs.historia_royal",
    "cogs.insignias_royal",
    "cogs.logs_royal",
    "cogs.lucky_block",
    "cogs.pings",
    "cogs.portaria",
    "cogs.sorteios_royal",
    "cogs.tickets_royal",
)


async def is_service_ready(bot, *, timeout=2.0):
    """Não informa detalhes internos ao cliente do endpoint de saúde."""
    if bot is None or bot.is_closed() or not bot.is_ready():
        return False
    if not all(name in bot.extensions for name in BOT_EXTENSIONS):
        return False
    pool = getattr(bot, "pool", None)
    if pool is None:
        return False
    try:
        return await asyncio.wait_for(pool.fetchval("SELECT 1"), timeout) == 1
    except Exception:
        return False
