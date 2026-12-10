"""Inspect the hosted Scrapeless MCP tools and save one complete tool result."""
import argparse
import asyncio
import json
import os
from pathlib import Path
from urllib.parse import urlsplit

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

ENDPOINT = "https://api.scrapeless.com/mcp"


async def discover(session):
    tools = {}
    cursor = None
    seen = set()
    while True:
        page = await session.list_tools(cursor=cursor)
        tools.update((tool.name, tool.inputSchema) for tool in page.tools)
        cursor = page.nextCursor
        if not cursor:
            return tools
        if cursor in seen:
            raise ValueError("The server repeated a tool list cursor.")
        seen.add(cursor)


def tool_failed(result):
    """Some tool failures arrive in a normal MCP text block."""
    if result.isError:
        return True
    for block in result.content:
        if block.type != "text":
            continue
        text = block.text.strip().removeprefix("Response:").strip()
        if text.lower().startswith(("failed to fetch", "error:")):
            return True
        if text.startswith("{"):
            try:
                value = json.loads(text)
            except json.JSONDecodeError:
                continue
            status = value.get("statusCode")
            if value.get("error") or (str(status).isdigit() and int(status) >= 400):
                return True
    return False


async def run(args, key):
    if args.url:
        url = urlsplit(args.url)
        if url.scheme not in ("https", "http") or not url.hostname or url.username:
            raise ValueError("Supply a public HTTP or HTTPS product URL.")
    args.out.mkdir(parents=True, exist_ok=False, mode=0o700)
    async with httpx.AsyncClient(headers={"x-api-token": key}, follow_redirects=False,
                                 timeout=httpx.Timeout(180, connect=20)) as http:
        async with streamable_http_client(ENDPOINT, http_client=http) as (read, write, _):
            async with ClientSession(read, write) as session:
                info = await session.initialize()
                tools = await discover(session)
                catalog = {"protocol": info.protocolVersion, "tools": tools}
                (args.out / "tools.json").write_text(json.dumps(catalog, indent=2), encoding="utf-8")
                print(f"Discovered {len(tools)} tools. See {args.out / 'tools.json'}")
                if args.list:
                    return
                if args.query:
                    name = "google_search"
                    inputs = {"q": args.query, "gl": "us", "hl": "en"}
                else:
                    name = "scrape_html"
                    inputs = {"url": args.url}
                if name not in tools:
                    raise ValueError(f"{name} is unavailable. Check tools.json and account access.")
                result = await session.call_tool(name, inputs)
                path = args.out / "result.json"
                path.write_text(result.model_dump_json(by_alias=True, indent=2), encoding="utf-8")
                print(f"{name} saved to {path}. isError={result.isError}")
                if tool_failed(result):
                    raise ValueError("The tool reported an error. Inspect the saved result.")
                print("Check the saved content for page errors and variant details.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--list", action="store_true")
    action.add_argument("--query")
    action.add_argument("--url")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    key = os.environ.get("SCRAPELESS_API_KEY")
    if not key:
        parser.error("Set SCRAPELESS_API_KEY in your environment.")
    try:
        asyncio.run(run(args, key))
    except Exception as exc:
        while isinstance(exc, BaseExceptionGroup):
            exc = exc.exceptions[0]
        if isinstance(exc, (ValueError, FileExistsError)):
            parser.exit(1, str(exc).replace(key, "[redacted]") + "\n")
        parser.exit(1, f"MCP request failed ({type(exc).__name__}). Check access and connectivity.\n")


if __name__ == "__main__":
    main()
