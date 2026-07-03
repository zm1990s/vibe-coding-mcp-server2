"""IAM 域 MCP tools。

规范：
  iam/ServiceAccounts.yaml
  iam/Roles.yaml
  iam/AccessPolicies.yaml

Base URL：https://api.sase.paloaltonetworks.com
（路径已含 /iam/v1/，rest_client 拼接 BASE_URL 前缀即可）

DESIGN.md §3.5  Batch 1：12 tools
  只读 6：list × 3 + get × 3
  写操作 6：create/update/delete service_account + reset + create/delete access_policy
"""
from __future__ import annotations
from mcp.types import Tool
from ._params import (
    build_list_schema, build_get_schema,
    build_create_schema, build_update_schema, build_delete_schema,
    dispatch_list, dispatch_get,
    dispatch_create, dispatch_update, dispatch_delete,
    unwrap,
)
import scm_mcp_server.rest_client as _rc
from ._params import _pick

# IAM API 使用独立的 base path（sase domain）
_IAM = ""   # 路径直接以 /iam/v1/ 开头，rest_client 会拼 BASE_URL

# ---------------------------------------------------------------------------
# 只读路由表
# ---------------------------------------------------------------------------
_LIST_TOOLS: dict[str, tuple[str, tuple[str, ...]]] = {
    # 规范：iam/ServiceAccounts.yaml  GET /iam/v1/service_accounts  (无分页参数)
    "scm_list_service_accounts": ("/iam/v1/service_accounts", ()),
    # 规范：iam/Roles.yaml  GET /iam/v1/roles  (无分页参数)
    "scm_list_roles":            ("/iam/v1/roles",            ()),
    # 规范：iam/AccessPolicies.yaml  GET /iam/v1/access_policies  (role, principal 可选)
    "scm_list_access_policies":  ("/iam/v1/access_policies",  ("role", "principal")),
}

_GET_BY_ID_TOOLS: dict[str, tuple[str, tuple[str, ...]]] = {
    # 规范：iam/ServiceAccounts.yaml  GET /iam/v1/service_accounts/{id}
    "scm_get_service_account": ("/iam/v1/service_accounts/{id}", ()),
    # 规范：iam/Roles.yaml  GET /iam/v1/roles/{name}  (路径参数名为 name)
    "scm_get_role":            ("/iam/v1/roles/{name}",           ()),
    # 规范：iam/AccessPolicies.yaml  GET /iam/v1/access_policies/{id}
    "scm_get_access_policy":   ("/iam/v1/access_policies/{id}",   ()),
}

# ---------------------------------------------------------------------------
# 写操作路由表
# ---------------------------------------------------------------------------

# service_account create body：iam/ServiceAccounts.yaml  POST /iam/v1/service_accounts
#   字段（均非 required）：name, contact_email, description
_SVC_ACCT_CREATE_BODY = ("name", "contact_email", "description")
# service_account update body：iam/ServiceAccounts.yaml  PUT /iam/v1/service_accounts/{id}
#   字段（均非 required）：contact_email, description
_SVC_ACCT_UPDATE_BODY = ("contact_email", "description")

# access_policy create body：iam/AccessPolicies.yaml  POST /iam/v1/access_policies
#   必填：principal, resource, role
_ACCESS_POLICY_BODY = ("principal", "resource", "role")

_CREATE_TOOLS: dict[str, tuple[str, tuple[str, ...], tuple[str, ...]]] = {
    # 规范：iam/ServiceAccounts.yaml  POST /iam/v1/service_accounts
    "scm_create_service_account": ("/iam/v1/service_accounts", _SVC_ACCT_CREATE_BODY, ()),
    # 规范：iam/AccessPolicies.yaml  POST /iam/v1/access_policies
    "scm_create_access_policy":   ("/iam/v1/access_policies",  _ACCESS_POLICY_BODY,   ()),
}

_UPDATE_TOOLS: dict[str, tuple[str, tuple[str, ...]]] = {
    # 规范：iam/ServiceAccounts.yaml  PUT /iam/v1/service_accounts/{id}
    "scm_update_service_account": ("/iam/v1/service_accounts/{id}", _SVC_ACCT_UPDATE_BODY),
}

_DELETE_TOOLS: dict[str, tuple[str]] = {
    # 规范：iam/ServiceAccounts.yaml  DELETE /iam/v1/service_accounts/{id}
    "scm_delete_service_account": ("/iam/v1/service_accounts/{id}",),
    # 规范：iam/AccessPolicies.yaml  DELETE /iam/v1/access_policies/{id}
    "scm_delete_access_policy":   ("/iam/v1/access_policies/{id}",),
}

# reset 是特殊 POST（无 body）：POST /iam/v1/service_accounts/{id}/operations/reset
# 不放入 _CREATE_TOOLS（CREATE_TOOLS 表假设路径不含 path 变量）；单独处理
def _handle_reset(arguments: dict) -> tuple[int, dict] | None:
    # 规范：iam/ServiceAccounts.yaml  POST /iam/v1/service_accounts/{id}/operations/reset
    resource_id = arguments.get("id")
    if resource_id is None:
        return None
    return _rc.request("POST", f"/iam/v1/service_accounts/{resource_id}/operations/reset",
                       params=None, json=None)

# ---------------------------------------------------------------------------
# Tool 定义
# ---------------------------------------------------------------------------
TOOLS: list[Tool] = [
    # --- 只读 ---
    Tool(name="scm_list_service_accounts", description="列出所有服务账号",
         inputSchema={"type": "object", "properties": {}}),
    Tool(name="scm_get_service_account",   description="按 ID 获取服务账号",
         inputSchema=build_get_schema("id")),
    Tool(name="scm_list_roles",            description="列出所有角色",
         inputSchema={"type": "object", "properties": {}}),
    Tool(name="scm_get_role",              description="按名称获取角色",
         inputSchema=build_get_schema("name")),
    Tool(name="scm_list_access_policies",  description="列出所有访问策略",
         inputSchema=build_create_schema(
             {"role": {"type": "string"}, "principal": {"type": "string"}})),
    Tool(name="scm_get_access_policy",     description="按 ID 获取访问策略",
         inputSchema=build_get_schema("id")),
    # --- 写操作 ---
    Tool(name="scm_create_service_account", description="⚠️ 写操作 创建服务账号",
         inputSchema=build_create_schema(
             {"name": {"type": "string"},
              "contact_email": {"type": "string"},
              "description": {"type": "string"}})),
    Tool(name="scm_update_service_account", description="⚠️ 写操作 更新服务账号",
         inputSchema=build_update_schema(
             {"contact_email": {"type": "string"},
              "description": {"type": "string"}})),
    Tool(name="scm_delete_service_account", description="⚠️ 写操作 删除服务账号",
         inputSchema=build_delete_schema()),
    Tool(name="scm_reset_service_account",  description="⚠️ 写操作 重置服务账号凭据",
         inputSchema=build_delete_schema()),   # 同样只需 id
    Tool(name="scm_create_access_policy",   description="⚠️ 写操作 创建访问策略",
         inputSchema=build_create_schema(
             {"principal": {"type": "string"},
              "resource":  {"type": "string"},
              "role":      {"type": "string"}},
             required=["principal", "resource", "role"])),
    Tool(name="scm_delete_access_policy",   description="⚠️ 写操作 删除访问策略",
         inputSchema=build_delete_schema()),
]

# ---------------------------------------------------------------------------
# 统一分发入口
# ---------------------------------------------------------------------------

def call(name: str, arguments: dict) -> dict:
    # reset 特殊处理
    if name == "scm_reset_service_account":
        result = _handle_reset(arguments)
        if result is not None:
            status, body = result
            return unwrap(status, body)
        return {"error": "缺少 id 参数", "status_code": 400}

    for dispatch_fn, table in (
        (dispatch_list,   _LIST_TOOLS),
        (dispatch_get,    _GET_BY_ID_TOOLS),
        (dispatch_create, _CREATE_TOOLS),
        (dispatch_update, _UPDATE_TOOLS),
        (dispatch_delete, _DELETE_TOOLS),
    ):
        result = dispatch_fn(table, name, arguments)
        if result is not None:
            status, body = result
            return unwrap(status, body)
    return {}
