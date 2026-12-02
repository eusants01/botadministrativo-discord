import asyncio
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

from utils.readiness import BOT_EXTENSIONS, is_service_ready


def bot_ready():
    return SimpleNamespace(
        is_closed=lambda: False,
        is_ready=lambda: True,
        extensions=dict.fromkeys(BOT_EXTENSIONS),
        pool=SimpleNamespace(fetchval=AsyncMock(return_value=1)),
    )


class ReadinessTest(unittest.IsolatedAsyncioTestCase):
    async def test_ready(self):
        bot = bot_ready()
        self.assertTrue(await is_service_ready(bot))
        bot.pool.fetchval.assert_awaited_once_with("SELECT 1")

    async def test_missing_bot_or_closed(self):
        self.assertFalse(await is_service_ready(None))
        bot = bot_ready()
        bot.is_closed = lambda: True
        self.assertFalse(await is_service_ready(bot))
        bot.pool.fetchval.assert_not_awaited()

    async def test_discord_not_ready(self):
        bot = bot_ready()
        bot.is_ready = lambda: False
        self.assertFalse(await is_service_ready(bot))
        bot.pool.fetchval.assert_not_awaited()

    async def test_missing_extension(self):
        bot = bot_ready()
        del bot.extensions["cogs.convites"]
        self.assertFalse(await is_service_ready(bot))
        bot.pool.fetchval.assert_not_awaited()

    async def test_no_pool(self):
        bot = bot_ready()
        del bot.pool
        self.assertFalse(await is_service_ready(bot))

    async def test_database_failure(self):
        bot = bot_ready()
        bot.pool.fetchval.side_effect = ConnectionError()
        self.assertFalse(await is_service_ready(bot))

    async def test_probe_times_out(self):
        bot = bot_ready()
        started = asyncio.Event()
        cancelled = asyncio.Event()

        async def slow(_query):
            started.set()
            try:
                await asyncio.Future()
            finally:
                cancelled.set()

        bot.pool.fetchval.side_effect = slow
        self.assertFalse(await is_service_ready(bot, timeout=0.1))
        self.assertTrue(started.is_set())
        self.assertTrue(cancelled.is_set())


class ExtensionManifestTest(unittest.TestCase):
    def test_extensions_resolve_and_invites_are_unique(self):
        root = Path(__file__).resolve().parents[1]
        self.assertEqual(len(BOT_EXTENSIONS), len(set(BOT_EXTENSIONS)))
        self.assertEqual([name for name in BOT_EXTENSIONS if "convites" in name], ["cogs.convites"])
        for name in BOT_EXTENSIONS:
            with self.subTest(extension=name):
                self.assertTrue((root / (name.replace(".", "/") + ".py")).is_file())
