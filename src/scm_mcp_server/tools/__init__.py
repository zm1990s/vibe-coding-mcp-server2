"""Tool 分发入口。

call(name, arguments) 依次查询各模块，无 if/elif 分支。
各模块的 call() 对不属于自己的 tool 返回空 dict {}。
"""
from __future__ import annotations

from scm_mcp_server.tools import objects, security, iam, operations

# incidents / tenancy 在后续阶段追加
_MODULES = [objects, security, iam, operations]


def call(name: str, arguments: dict) -> dict:
    for module in _MODULES:
        result = module.call(name, arguments)
        if result:   # 非空 dict 表示本模块处理了该 tool
            return result
    return {"error": f"未知 tool：{name}", "status_code": 404}
