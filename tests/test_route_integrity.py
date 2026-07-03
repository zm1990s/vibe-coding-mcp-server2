"""路由完整性验证：断言每个模块的路由表 key 集合 == TOOLS name 集合。

规则：
- 收集模块内所有以 _ 开头、以 _TOOLS 结尾的 dict（如 _LIST_TOOLS、_CREATE_TOOLS 等）
- 将它们的 key 合并为"路由 key 集合"
- 与 TOOLS 列表的 name 集合做双向 diff
- iam 模块的 scm_reset_service_account 通过 _handle_reset 特殊处理，
  不在任何路由表中——列入白名单，不视为错误
"""
import pytest
from scm_mcp_server.tools import objects, security, iam, operations

# 已知不走标准路由表、通过特殊 handler 处理的 tool 名白名单
_SPECIAL_HANDLERS = {
    "iam": {"scm_reset_service_account"},
}


def _route_keys(module) -> set[str]:
    keys: set[str] = set()
    for attr in dir(module):
        if attr.startswith("_") and attr.endswith("_TOOLS"):
            obj = getattr(module, attr)
            if isinstance(obj, dict):
                keys.update(obj.keys())
    return keys


def _tool_names(module) -> set[str]:
    return {t.name for t in module.TOOLS}


@pytest.mark.parametrize("mod_name,module", [
    ("objects",    objects),
    ("security",   security),
    ("iam",        iam),
    ("operations", operations),
])
def test_route_completeness(mod_name: str, module):
    """路由表 key ∪ 特殊 handler 白名单 == TOOLS name 集合，双向无遗漏。"""
    routes = _route_keys(module)
    tools  = _tool_names(module)
    whitelist = _SPECIAL_HANDLERS.get(mod_name, set())

    # 路由表有但 TOOLS 没有（路由孤儿）
    orphan_routes = routes - tools
    # TOOLS 有但路由表和白名单都没有（未注册 tool）
    unrouted_tools = tools - routes - whitelist

    assert not orphan_routes, (
        f"[{mod_name}] 路由表存在但 TOOLS 未声明的 key（{len(orphan_routes)} 个）:\n"
        + "\n".join(f"  - {k}" for k in sorted(orphan_routes))
    )
    assert not unrouted_tools, (
        f"[{mod_name}] TOOLS 声明但路由表和白名单均未覆盖的 tool（{len(unrouted_tools)} 个）:\n"
        + "\n".join(f"  - {k}" for k in sorted(unrouted_tools))
    )


@pytest.mark.parametrize("mod_name,module", [
    ("objects",    objects),
    ("security",   security),
    ("iam",        iam),
    ("operations", operations),
])
def test_no_duplicate_tool_names_per_module(mod_name: str, module):
    """同一模块内 TOOLS 列表不含重名。"""
    names = [t.name for t in module.TOOLS]
    dupes = [n for n in names if names.count(n) > 1]
    assert not dupes, f"[{mod_name}] TOOLS 列表存在重名: {list(set(dupes))}"


def test_no_cross_module_duplicates():
    """跨模块不得出现同名 tool。"""
    all_names: list[str] = []
    for module in (objects, security, iam, operations):
        all_names.extend(t.name for t in module.TOOLS)
    dupes = [n for n in all_names if all_names.count(n) > 1]
    assert not dupes, f"跨模块存在重名 tool: {list(set(dupes))}"
