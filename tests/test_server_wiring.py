"""验证 list_tools 聚合结果：tool 总数、无重名。"""
import asyncio
import pytest
from scm_mcp_server.server import list_tools


def test_total_tool_count():
    tools = asyncio.run(list_tools())
    names = [t.name for t in tools]
    # Batch 1 全量：objects 35 + security 46 + iam 12 + operations 8 = 101
    assert len(tools) == 101, f"预期 101 个 tool，实际 {len(tools)}: {names}"


def test_no_duplicate_tool_names():
    tools = asyncio.run(list_tools())
    names = [t.name for t in tools]
    assert len(names) == len(set(names)), \
        f"存在重名 tool：{[n for n in names if names.count(n) > 1]}"


def test_write_tools_have_warning_in_description():
    tools = asyncio.run(list_tools())
    write_verbs = ("create", "update", "delete", "reset", "move", "push")
    for t in tools:
        parts = t.name.split("_", 2)
        if len(parts) >= 2 and parts[1] in write_verbs:
            assert "⚠️" in (t.description or ""), \
                f"写操作 tool {t.name!r} 的 description 缺少 ⚠️ 标注"


def test_all_tools_have_scm_prefix():
    tools = asyncio.run(list_tools())
    for t in tools:
        assert t.name.startswith("scm_"), f"tool {t.name!r} 不以 scm_ 开头"
