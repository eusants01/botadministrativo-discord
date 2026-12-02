import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import discord
from fastapi import HTTPException

import painel


class PortalMembershipTests(unittest.IsolatedAsyncioTestCase):
    async def test_cached_member(self):
        member = object()
        guild = SimpleNamespace(get_member=lambda _: member, fetch_member=AsyncMock())
        with patch.object(painel, 'guild', return_value=guild):
            self.assertIs(await painel.portal_member(42), member)
        guild.fetch_member.assert_not_awaited()

    async def test_not_found_means_not_a_member(self):
        response = SimpleNamespace(status=404, reason='Not Found')
        missing = discord.NotFound(response, 'Not Found')
        guild = SimpleNamespace(get_member=lambda _: None, fetch_member=AsyncMock(side_effect=missing))
        with patch.object(painel, 'guild', return_value=guild):
            self.assertIsNone(await painel.portal_member(42))
        guild.fetch_member.assert_awaited_once_with(42)

    async def test_unavailable_discord_has_explicit_error(self):
        with patch.object(painel, 'guild', return_value=None):
            with self.assertRaises(HTTPException) as ctx:
                await painel.portal_member(42)
        self.assertEqual(ctx.exception.status_code, 503)

    async def test_active_session_requires_current_membership(self):
        request = SimpleNamespace(cookies={'royal_session': 'test-cookie'})
        signer = SimpleNamespace(loads=lambda *_args, **_kwargs: {'id': '42', 'secret': 'example'})
        pool = SimpleNamespace(fetchrow=AsyncMock(return_value={'user_id': 42}))
        with (
            patch.object(painel, 'signing', return_value=signer),
            patch.object(painel, 'profile_db', new=AsyncMock(return_value=pool)),
            patch.object(painel, 'portal_member', new=AsyncMock(return_value=None)) as member,
        ):
            self.assertIsNone(await painel.authenticated(request, require=False))
            with self.assertRaises(HTTPException) as ctx:
                await painel.authenticated(request)
            member.assert_awaited_with(42)
        self.assertEqual(ctx.exception.status_code, 401)


class PortalRouteTests(unittest.TestCase):
    def test_only_royal_oauth_remains(self):
        paths = {route.path for route in painel.app.routes}
        self.assertIn('/auth/callback', paths)
        self.assertIn('/healthz', paths)
        self.assertNotIn('/cgex', paths)
        self.assertFalse(any(path.startswith('/api/cgex') for path in paths))
