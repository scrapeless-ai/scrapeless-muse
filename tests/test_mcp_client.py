"""Offline regression checks for the optional MCP companion."""
import importlib.util
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock

if importlib.util.find_spec("mcp"):
    from mcp_client import discover, tool_failed


@unittest.skipUnless(importlib.util.find_spec("mcp"), "Install the optional MCP SDK")
class MCPTests(unittest.IsolatedAsyncioTestCase):
    async def test_discovery_follows_cursor(self):
        tool = SimpleNamespace(name="scrape_html", inputSchema={"type": "object"})
        pages = [SimpleNamespace(tools=[], nextCursor="more"),
                 SimpleNamespace(tools=[tool], nextCursor=None)]
        session = SimpleNamespace(list_tools=AsyncMock(side_effect=pages))
        self.assertEqual(await discover(session), {"scrape_html": tool.inputSchema})
        session.list_tools.assert_called_with(cursor="more")

    def test_embedded_errors_are_detected(self):
        for text, failed in [
            ("Failed to fetch data. Error: internal poll returned 400", True),
            ('Response: {"statusCode":500,"message":"Page failed"}', True),
            ('Response: [{"title":"Phone"}]', False),
            ('Response: "<html>Phone</html>"', False),
        ]:
            block = SimpleNamespace(type="text", text=text)
            self.assertEqual(tool_failed(SimpleNamespace(isError=False, content=[block])), failed)
