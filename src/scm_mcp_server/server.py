"""MCP Server 入口。

使用官方 mcp SDK 低层接口 + stdio 传输。
list_tools 聚合所有已实现模块的 TOOLS 列表。
call_tool 分发到 tools.call()。
"""
import sys
import json
import logging

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types

import scm_mcp_server.tools as tools
from scm_mcp_server.tools import objects, security, iam, operations

logging.basicConfig(level=logging.INFO, stream=sys.stderr)
logger = logging.getLogger(__name__)

app = Server("scm-mcp-server")

# 聚合所有已实现模块的 TOOLS（incidents / tenancy 在后续阶段追加）
_ALL_TOOLS: list[types.Tool] = [
    *objects.TOOLS,
    *security.TOOLS,
    *iam.TOOLS,
    *operations.TOOLS,
]


@app.list_tools()
async def list_tools() -> list[types.Tool]:
    return _ALL_TOOLS


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    result = tools.call(name, arguments)
    return [types.TextContent(type="text", text=json.dumps(result, ensure_ascii=False))]


def main() -> None:
    import asyncio

    async def _run() -> None:
        async with stdio_server() as (read_stream, write_stream):
            await app.run(read_stream, write_stream, app.create_initialization_options())

    asyncio.run(_run())
