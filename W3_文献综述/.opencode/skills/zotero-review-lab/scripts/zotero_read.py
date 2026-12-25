"""在课程项目根目录，按本地项目配置调用一个只读 Zotero 工具。"""

import argparse
import asyncio
import json
import sys
from pathlib import Path

from fastmcp import Client
from fastmcp.client.transports import StdioTransport


READ_TOOLS = (
    "zotero_search_items",
    "zotero_semantic_search",
    "zotero_get_item_metadata",
    "zotero_get_item_fulltext",
    "zotero_read_pdf_pages",
)


async def read(tool, arguments):
    config = json.loads(Path("opencode.jsonc").read_text(encoding="utf-8-sig"))
    mcp = config["mcp"]
    server = mcp.get("servers", mcp)["zotero"]
    command, *args = server["command"]
    environment = {**server["environment"], "ZOTERO_LOCAL_WRITE": "false"}
    transport = StdioTransport(command=command, args=args, env=environment)
    async with Client(transport) as client:
        result = await client.call_tool(tool, arguments)
        for part in result.content:
            if part.type == "text":
                print(part.text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tool", choices=READ_TOOLS)
    options = parser.parse_args()
    asyncio.run(read(options.tool, json.load(sys.stdin)))
