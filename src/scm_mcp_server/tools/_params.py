"""共享参数常量与 inputSchema 构建工具，供全部 tool 模块复用。

规范来源：
  objects   — config/sase/objects/objects-june.yaml        components/parameters
  security  — config/sase/security/security-services-R2-2026.yaml  components/parameters
  operations — config/sase/operations/config-operations-march.yaml  components/parameters
"""

from __future__ import annotations
from typing import Any

import scm_mcp_server.rest_client as _rc

# ---------------------------------------------------------------------------
# 单个 param schema（只读，不可变）
# ---------------------------------------------------------------------------
P_FOLDER   = {"type": "string", "description": "配置文件夹范围"}
P_SNIPPET  = {"type": "string", "description": "配置片段范围"}
P_DEVICE   = {"type": "string", "description": "设备范围"}
P_NAME     = {"type": "string", "description": "按名称过滤"}
P_LIMIT    = {"type": "integer", "description": "最大返回条数", "default": 200}
P_OFFSET   = {"type": "integer", "description": "分页偏移量", "default": 0}
P_POSITION = {"type": "string", "enum": ["pre", "post"],
               "description": "规则库位置", "default": "pre"}
P_UUID     = {"type": "string", "description": "资源 UUID"}

# ---------------------------------------------------------------------------
# 组合 properties dict（用于 inputSchema["properties"]）
# ---------------------------------------------------------------------------
SCOPE_LIST_PROPS: dict[str, Any] = {
    "folder":  P_FOLDER,
    "snippet": P_SNIPPET,
    "device":  P_DEVICE,
    "name":    P_NAME,
    "limit":   P_LIMIT,
    "offset":  P_OFFSET,
}

RULE_LIST_PROPS: dict[str, Any] = {
    **SCOPE_LIST_PROPS,
    "position": P_POSITION,
}

# ---------------------------------------------------------------------------
# inputSchema 构建辅助
# ---------------------------------------------------------------------------

def build_list_schema(
    extra_props: dict[str, Any] | None = None,
    required: list[str] | None = None,
) -> dict:
    props = {**SCOPE_LIST_PROPS, **(extra_props or {})}
    schema: dict = {"type": "object", "properties": props}
    if required:
        schema["required"] = required
    return schema


def build_rule_list_schema(required: list[str] | None = None) -> dict:
    """list 规则类专用——含 position 参数。"""
    schema: dict = {"type": "object", "properties": dict(RULE_LIST_PROPS)}
    if required:
        schema["required"] = required
    return schema


def build_get_schema(id_name: str = "id", id_type: str = "string") -> dict:
    return {
        "type": "object",
        "properties": {id_name: {"type": id_type, "description": f"资源 {id_name}"}},
        "required": [id_name],
    }


def build_create_schema(
    body_props: dict[str, Any],
    required: list[str] | None = None,
) -> dict:
    schema: dict = {"type": "object", "properties": body_props}
    if required:
        schema["required"] = required
    return schema


def build_update_schema(
    body_props: dict[str, Any],
    required: list[str] | None = None,
) -> dict:
    """id 在 path 中必填，body 字段均可选（调用方用 _pick 过滤 None）。"""
    props = {"id": P_UUID, **body_props}
    req = ["id"] + (required or [])
    return {"type": "object", "properties": props, "required": req}


def build_delete_schema(id_name: str = "id") -> dict:
    return {
        "type": "object",
        "properties": {id_name: {"type": "string", "description": f"资源 {id_name}"}},
        "required": [id_name],
    }


# ---------------------------------------------------------------------------
# _pick：过滤 None 值，只保留调用方实际传入的字段
# ---------------------------------------------------------------------------

def _pick(d: dict, keys: tuple[str, ...]) -> dict:
    return {k: d[k] for k in keys if k in d and d[k] is not None}


# ---------------------------------------------------------------------------
# 只读路由分发
# ---------------------------------------------------------------------------

def dispatch_list(
    table: dict[str, tuple[str, tuple[str, ...]]],
    name: str,
    arguments: dict,
) -> tuple[int, dict] | None:
    """在 _LIST_TOOLS 表中查找并执行；未找到返回 None。"""
    entry = table.get(name)
    if entry is None:
        return None
    path, param_keys = entry
    params = _pick(arguments, param_keys) or None
    return _rc.request("GET", path, params=params, json=None)


def dispatch_get(
    table: dict[str, tuple[str, tuple[str, ...]]],
    name: str,
    arguments: dict,
) -> tuple[int, dict] | None:
    """在 _GET_BY_ID_TOOLS 表中查找并执行；未找到返回 None。"""
    entry = table.get(name)
    if entry is None:
        return None
    path_tpl, param_keys = entry
    # 路径参数替换：从 arguments 里取 {id} 或 {name} 或 {version}
    path = path_tpl
    for key in ("id", "name", "version"):
        val = arguments.get(key)
        if val is not None:
            path = path.replace(f"{{{key}}}", str(val))
    extra_params = _pick(arguments, param_keys) or None
    return _rc.request("GET", path, params=extra_params, json=None)


# ---------------------------------------------------------------------------
# 写操作路由分发
# ---------------------------------------------------------------------------

def dispatch_create(
    table: dict[str, tuple],
    name: str,
    arguments: dict,
) -> tuple[int, dict] | None:
    """_CREATE_TOOLS 表：(path, body_keys, query_keys)。"""
    entry = table.get(name)
    if entry is None:
        return None
    path, body_keys, query_keys = entry
    body = _pick(arguments, body_keys) or None
    params = _pick(arguments, query_keys) or None
    return _rc.request("POST", path, params=params, json=body)


def dispatch_update(
    table: dict[str, tuple],
    name: str,
    arguments: dict,
) -> tuple[int, dict] | None:
    """_UPDATE_TOOLS 表：(path_tpl, body_keys)。id 从 arguments 取，放 path 里。"""
    entry = table.get(name)
    if entry is None:
        return None
    path_tpl, body_keys = entry
    resource_id = arguments.get("id", "")
    path = path_tpl.replace("{id}", str(resource_id))
    body = _pick(arguments, body_keys) or None
    return _rc.request("PUT", path, params=None, json=body)


def dispatch_delete(
    table: dict[str, tuple],
    name: str,
    arguments: dict,
) -> tuple[int, dict] | None:
    """_DELETE_TOOLS 表：(path_tpl,)。"""
    entry = table.get(name)
    if entry is None:
        return None
    (path_tpl,) = entry
    # 支持 {id} 或 {name} 路径参数
    path = path_tpl
    for key in ("id", "name"):
        val = arguments.get(key)
        if val is not None:
            path = path.replace(f"{{{key}}}", str(val))
    return _rc.request("DELETE", path, params=None, json=None)


# ---------------------------------------------------------------------------
# move 操作路由分发（POST path:move，id 在路径，body 用 _pick）
# 表格式：{tool名: (path_template, body_keys)}
# path_template 含 {id}，路径末尾为 :move（如 /security-rules/{id}:move）
# ---------------------------------------------------------------------------

def dispatch_move(
    table: dict[str, tuple[str, tuple[str, ...]]],
    name: str,
    arguments: dict,
) -> tuple[int, dict] | None:
    """_MOVE_TOOLS 表：(path_template, body_keys)。id 拼入路径，body 用 _pick。"""
    entry = table.get(name)
    if entry is None:
        return None
    path_tpl, body_keys = entry
    resource_id = arguments.get("id", "")
    path = path_tpl.replace("{id}", str(resource_id))
    body = _pick(arguments, body_keys) or None
    return _rc.request("POST", path, params=None, json=body)


# ---------------------------------------------------------------------------
# 统一错误响应格式
# ---------------------------------------------------------------------------

def make_error(status: int, body: dict) -> dict:
    return {"error": body, "status_code": status}


def unwrap(status: int, body: dict) -> dict:
    if status >= 400:
        return make_error(status, body)
    return body
