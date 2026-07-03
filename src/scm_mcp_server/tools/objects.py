"""Objects 域 MCP tools。

规范：config/sase/objects/objects-june.yaml
Base URL：https://api.strata.paloaltonetworks.com/config/objects/v1

DESIGN.md §3.1  Batch 1：35 tools
  只读 14：list × 7 + get × 7
  写操作 21：create/update/delete × 7
"""
from __future__ import annotations
from mcp.types import Tool
from ._params import (
    SCOPE_LIST_PROPS, P_UUID,
    build_list_schema, build_get_schema,
    build_create_schema, build_update_schema, build_delete_schema,
    dispatch_list, dispatch_get,
    dispatch_create, dispatch_update, dispatch_delete,
    unwrap,
)

# ---------------------------------------------------------------------------
# 只读路由表
# 格式：tool名 -> (path, param_keys_tuple)
# 规范：GET /addresses  parameters: name, folder, snippet, device, offset, limit
# ---------------------------------------------------------------------------
_LIST_TOOLS: dict[str, tuple[str, tuple[str, ...]]] = {
    # 规范：objects-june.yaml  GET /addresses
    "scm_list_addresses": (
        "/config/objects/v1/addresses",
        ("folder", "snippet", "device", "name", "limit", "offset"),
    ),
    # 规范：objects-june.yaml  GET /address-groups
    "scm_list_address_groups": (
        "/config/objects/v1/address-groups",
        ("folder", "snippet", "device", "name", "limit", "offset"),
    ),
    # 规范：objects-june.yaml  GET /services
    "scm_list_services": (
        "/config/objects/v1/services",
        ("folder", "snippet", "device", "name", "limit", "offset"),
    ),
    # 规范：objects-june.yaml  GET /service-groups
    "scm_list_service_groups": (
        "/config/objects/v1/service-groups",
        ("folder", "snippet", "device", "name", "limit", "offset"),
    ),
    # 规范：objects-june.yaml  GET /tags
    "scm_list_tags": (
        "/config/objects/v1/tags",
        ("folder", "snippet", "device", "name", "limit", "offset"),
    ),
    # 规范：objects-june.yaml  GET /application-groups
    "scm_list_app_groups": (
        "/config/objects/v1/application-groups",
        ("folder", "snippet", "device", "name", "limit", "offset"),
    ),
    # 规范：objects-june.yaml  GET /external-dynamic-lists
    "scm_list_external_dynamic_lists": (
        "/config/objects/v1/external-dynamic-lists",
        ("folder", "snippet", "device", "name", "limit", "offset"),
    ),
}

_GET_BY_ID_TOOLS: dict[str, tuple[str, tuple[str, ...]]] = {
    # 规范：objects-june.yaml  GET /addresses/{id}
    "scm_get_address":                ("/config/objects/v1/addresses/{id}",               ()),
    # 规范：objects-june.yaml  GET /address-groups/{id}
    "scm_get_address_group":          ("/config/objects/v1/address-groups/{id}",          ()),
    # 规范：objects-june.yaml  GET /services/{id}
    "scm_get_service":                ("/config/objects/v1/services/{id}",                ()),
    # 规范：objects-june.yaml  GET /service-groups/{id}
    "scm_get_service_group":          ("/config/objects/v1/service-groups/{id}",          ()),
    # 规范：objects-june.yaml  GET /tags/{id}
    "scm_get_tag":                    ("/config/objects/v1/tags/{id}",                    ()),
    # 规范：objects-june.yaml  GET /application-groups/{id}
    "scm_get_app_group":              ("/config/objects/v1/application-groups/{id}",      ()),
    # 规范：objects-june.yaml  GET /external-dynamic-lists/{id}
    "scm_get_external_dynamic_list":  ("/config/objects/v1/external-dynamic-lists/{id}", ()),
}

# ---------------------------------------------------------------------------
# 写操作路由表
# create：(path, body_keys, query_keys)
# update：(path_tpl, body_keys)
# delete：(path_tpl,)
#
# 规范说明：folder/snippet/device 在 requestBody anyOf container_type 中，
# 不是 query param，统一放 body_keys。
# ---------------------------------------------------------------------------

# 地址 body 字段：objects-june.yaml  #/components/schemas/addresses
#   必填：name；可选：description, tag, ip_netmask, ip_range, ip_wildcard, fqdn
#   container：folder / snippet / device（anyOf，放 body）
_ADDR_BODY = ("name", "description", "tag", "ip_netmask", "ip_range", "ip_wildcard", "fqdn",
              "folder", "snippet", "device")

# 地址组 body：objects-june.yaml  #/components/schemas/address-groups
#   必填：name；可选：description, tag, static, dynamic
_AGROUP_BODY = ("name", "description", "tag", "static", "dynamic", "folder", "snippet", "device")

# 服务 body：objects-june.yaml  #/components/schemas/services
#   必填：name；可选：description, protocol(object), tag
_SVC_BODY = ("name", "description", "protocol", "tag", "folder", "snippet", "device")

# 服务组 body：objects-june.yaml  #/components/schemas/service-groups
#   必填：name, members；可选：tag
_SGRP_BODY = ("name", "members", "tag", "folder", "snippet", "device")

# 标签 body：objects-june.yaml  #/components/schemas/tags
#   必填：name；可选：color(enum), comments
_TAG_BODY = ("name", "color", "comments", "folder", "snippet", "device")

# 应用组 body：objects-june.yaml  #/components/schemas/application-groups
#   必填：name, members
_APPGRP_BODY = ("name", "members", "folder", "snippet", "device")

# 外部动态列表 body：objects-june.yaml  #/components/schemas/external-dynamic-lists
#   必填：name；可选：type(object, oneOf 7 种)
_EDL_BODY = ("name", "type", "folder", "snippet", "device")

_CREATE_TOOLS: dict[str, tuple[str, tuple[str, ...], tuple[str, ...]]] = {
    # 规范：objects-june.yaml  POST /addresses
    "scm_create_address":               ("/config/objects/v1/addresses",               _ADDR_BODY,  ()),
    # 规范：objects-june.yaml  POST /address-groups
    "scm_create_address_group":         ("/config/objects/v1/address-groups",          _AGROUP_BODY,()),
    # 规范：objects-june.yaml  POST /services
    "scm_create_service":               ("/config/objects/v1/services",                _SVC_BODY,   ()),
    # 规范：objects-june.yaml  POST /service-groups
    "scm_create_service_group":         ("/config/objects/v1/service-groups",          _SGRP_BODY,  ()),
    # 规范：objects-june.yaml  POST /tags
    "scm_create_tag":                   ("/config/objects/v1/tags",                    _TAG_BODY,   ()),
    # 规范：objects-june.yaml  POST /application-groups
    "scm_create_app_group":             ("/config/objects/v1/application-groups",      _APPGRP_BODY,()),
    # 规范：objects-june.yaml  POST /external-dynamic-lists
    "scm_create_external_dynamic_list": ("/config/objects/v1/external-dynamic-lists",  _EDL_BODY,   ()),
}

# update body_keys 不含 container（container 已在 POST 时写入 body，PUT 只改字段）
_UPDATE_TOOLS: dict[str, tuple[str, tuple[str, ...]]] = {
    # 规范：objects-june.yaml  PUT /addresses/{id}
    "scm_update_address":               ("/config/objects/v1/addresses/{id}",              ("name", "description", "tag", "ip_netmask", "ip_range", "ip_wildcard", "fqdn")),
    # 规范：objects-june.yaml  PUT /address-groups/{id}
    "scm_update_address_group":         ("/config/objects/v1/address-groups/{id}",         ("name", "description", "tag", "static", "dynamic")),
    # 规范：objects-june.yaml  PUT /services/{id}
    "scm_update_service":               ("/config/objects/v1/services/{id}",               ("name", "description", "protocol", "tag")),
    # 规范：objects-june.yaml  PUT /service-groups/{id}
    "scm_update_service_group":         ("/config/objects/v1/service-groups/{id}",         ("name", "members", "tag")),
    # 规范：objects-june.yaml  PUT /tags/{id}
    "scm_update_tag":                   ("/config/objects/v1/tags/{id}",                   ("name", "color", "comments")),
    # 规范：objects-june.yaml  PUT /application-groups/{id}
    "scm_update_app_group":             ("/config/objects/v1/application-groups/{id}",     ("name", "members")),
    # 规范：objects-june.yaml  PUT /external-dynamic-lists/{id}
    "scm_update_external_dynamic_list": ("/config/objects/v1/external-dynamic-lists/{id}", ("name", "type")),
}

_DELETE_TOOLS: dict[str, tuple[str]] = {
    # 规范：objects-june.yaml  DELETE /addresses/{id}
    "scm_delete_address":               ("/config/objects/v1/addresses/{id}",),
    # 规范：objects-june.yaml  DELETE /address-groups/{id}
    "scm_delete_address_group":         ("/config/objects/v1/address-groups/{id}",),
    # 规范：objects-june.yaml  DELETE /services/{id}
    "scm_delete_service":               ("/config/objects/v1/services/{id}",),
    # 规范：objects-june.yaml  DELETE /service-groups/{id}
    "scm_delete_service_group":         ("/config/objects/v1/service-groups/{id}",),
    # 规范：objects-june.yaml  DELETE /tags/{id}
    "scm_delete_tag":                   ("/config/objects/v1/tags/{id}",),
    # 规范：objects-june.yaml  DELETE /application-groups/{id}
    "scm_delete_app_group":             ("/config/objects/v1/application-groups/{id}",),
    # 规范：objects-june.yaml  DELETE /external-dynamic-lists/{id}
    "scm_delete_external_dynamic_list": ("/config/objects/v1/external-dynamic-lists/{id}",),
}

# ---------------------------------------------------------------------------
# Tool 定义（供 server.py list_tools 聚合）
# ---------------------------------------------------------------------------
_TAG_COLOR_ENUM = [
    "Red","Green","Blue","Yellow","Copper","Orange","Purple","Gray","Light Green","Cyan",
    "Light Gray","Blue Gray","Lime","Black","Gold","Brown","Olive","Maroon","Red-Orange",
    "Yellow-Orange","Forest Green","Turquoise Blue","Azure Blue","Cerulean Blue",
    "Midnight Blue","Medium Blue","Cobalt Blue","Violet Blue","Blue Violet","Medium Violet",
    "Medium Rose","Lavender","Orchid","Thistle","Peach","Salmon","Magenta","Red Violet",
    "Mahogany","Burnt Sienna","Chestnut",
]

TOOLS: list[Tool] = [
    # --- 只读 ---
    Tool(name="scm_list_addresses",      description="列出地址对象",    inputSchema=build_list_schema()),
    Tool(name="scm_get_address",         description="按 ID 获取地址对象", inputSchema=build_get_schema()),
    Tool(name="scm_list_address_groups", description="列出地址组",      inputSchema=build_list_schema()),
    Tool(name="scm_get_address_group",   description="按 ID 获取地址组", inputSchema=build_get_schema()),
    Tool(name="scm_list_services",       description="列出服务对象",    inputSchema=build_list_schema()),
    Tool(name="scm_get_service",         description="按 ID 获取服务对象", inputSchema=build_get_schema()),
    Tool(name="scm_list_service_groups", description="列出服务组",      inputSchema=build_list_schema()),
    Tool(name="scm_get_service_group",   description="按 ID 获取服务组", inputSchema=build_get_schema()),
    Tool(name="scm_list_tags",           description="列出标签",        inputSchema=build_list_schema()),
    Tool(name="scm_get_tag",             description="按 ID 获取标签",  inputSchema=build_get_schema()),
    Tool(name="scm_list_app_groups",     description="列出应用组",      inputSchema=build_list_schema()),
    Tool(name="scm_get_app_group",       description="按 ID 获取应用组", inputSchema=build_get_schema()),
    Tool(name="scm_list_external_dynamic_lists", description="列出外部动态列表", inputSchema=build_list_schema()),
    Tool(name="scm_get_external_dynamic_list",   description="按 ID 获取外部动态列表", inputSchema=build_get_schema()),
    # --- 写操作 ---
    Tool(name="scm_create_address", description="⚠️ 写操作 创建地址对象",
         inputSchema=build_create_schema(
             {"name": {"type": "string"}, "description": {"type": "string"},
              "tag": {"type": "array", "items": {"type": "string"}},
              "ip_netmask": {"type": "string"}, "ip_range": {"type": "string"},
              "ip_wildcard": {"type": "string"}, "fqdn": {"type": "string"},
              "folder": {"type": "string"}, "snippet": {"type": "string"}, "device": {"type": "string"}},
             required=["name"])),
    Tool(name="scm_update_address", description="⚠️ 写操作 更新地址对象",
         inputSchema=build_update_schema(
             {"name": {"type": "string"}, "description": {"type": "string"},
              "tag": {"type": "array", "items": {"type": "string"}},
              "ip_netmask": {"type": "string"}, "ip_range": {"type": "string"},
              "ip_wildcard": {"type": "string"}, "fqdn": {"type": "string"}})),
    Tool(name="scm_delete_address", description="⚠️ 写操作 删除地址对象", inputSchema=build_delete_schema()),

    Tool(name="scm_create_address_group", description="⚠️ 写操作 创建地址组",
         inputSchema=build_create_schema(
             {"name": {"type": "string"}, "description": {"type": "string"},
              "tag": {"type": "array", "items": {"type": "string"}},
              "static": {"type": "array", "items": {"type": "string"}},
              "dynamic": {"type": "object"},
              "folder": {"type": "string"}, "snippet": {"type": "string"}, "device": {"type": "string"}},
             required=["name"])),
    Tool(name="scm_update_address_group", description="⚠️ 写操作 更新地址组",
         inputSchema=build_update_schema(
             {"name": {"type": "string"}, "description": {"type": "string"},
              "tag": {"type": "array", "items": {"type": "string"}},
              "static": {"type": "array", "items": {"type": "string"}},
              "dynamic": {"type": "object"}})),
    Tool(name="scm_delete_address_group", description="⚠️ 写操作 删除地址组", inputSchema=build_delete_schema()),

    Tool(name="scm_create_service", description="⚠️ 写操作 创建服务对象",
         inputSchema=build_create_schema(
             {"name": {"type": "string"}, "description": {"type": "string"},
              "protocol": {"type": "object"}, "tag": {"type": "array", "items": {"type": "string"}},
              "folder": {"type": "string"}, "snippet": {"type": "string"}, "device": {"type": "string"}},
             required=["name"])),
    Tool(name="scm_update_service", description="⚠️ 写操作 更新服务对象",
         inputSchema=build_update_schema(
             {"name": {"type": "string"}, "description": {"type": "string"},
              "protocol": {"type": "object"}, "tag": {"type": "array", "items": {"type": "string"}}})),
    Tool(name="scm_delete_service", description="⚠️ 写操作 删除服务对象", inputSchema=build_delete_schema()),

    Tool(name="scm_create_service_group", description="⚠️ 写操作 创建服务组",
         inputSchema=build_create_schema(
             {"name": {"type": "string"}, "members": {"type": "array", "items": {"type": "string"}},
              "tag": {"type": "array", "items": {"type": "string"}},
              "folder": {"type": "string"}, "snippet": {"type": "string"}, "device": {"type": "string"}},
             required=["name", "members"])),
    Tool(name="scm_update_service_group", description="⚠️ 写操作 更新服务组",
         inputSchema=build_update_schema(
             {"name": {"type": "string"}, "members": {"type": "array", "items": {"type": "string"}},
              "tag": {"type": "array", "items": {"type": "string"}}},
             required=["members"])),
    Tool(name="scm_delete_service_group", description="⚠️ 写操作 删除服务组", inputSchema=build_delete_schema()),

    Tool(name="scm_create_tag", description="⚠️ 写操作 创建标签",
         inputSchema=build_create_schema(
             {"name": {"type": "string"}, "color": {"type": "string", "enum": _TAG_COLOR_ENUM},
              "comments": {"type": "string"},
              "folder": {"type": "string"}, "snippet": {"type": "string"}, "device": {"type": "string"}},
             required=["name"])),
    Tool(name="scm_update_tag", description="⚠️ 写操作 更新标签",
         inputSchema=build_update_schema(
             {"name": {"type": "string"}, "color": {"type": "string", "enum": _TAG_COLOR_ENUM},
              "comments": {"type": "string"}})),
    Tool(name="scm_delete_tag", description="⚠️ 写操作 删除标签", inputSchema=build_delete_schema()),

    Tool(name="scm_create_app_group", description="⚠️ 写操作 创建应用组",
         inputSchema=build_create_schema(
             {"name": {"type": "string"}, "members": {"type": "array", "items": {"type": "string"}},
              "folder": {"type": "string"}, "snippet": {"type": "string"}, "device": {"type": "string"}},
             required=["name", "members"])),
    Tool(name="scm_update_app_group", description="⚠️ 写操作 更新应用组",
         inputSchema=build_update_schema(
             {"name": {"type": "string"}, "members": {"type": "array", "items": {"type": "string"}}},
             required=["members"])),
    Tool(name="scm_delete_app_group", description="⚠️ 写操作 删除应用组", inputSchema=build_delete_schema()),

    Tool(name="scm_create_external_dynamic_list", description="⚠️ 写操作 创建外部动态列表",
         inputSchema=build_create_schema(
             {"name": {"type": "string"}, "type": {"type": "object"},
              "folder": {"type": "string"}, "snippet": {"type": "string"}, "device": {"type": "string"}},
             required=["name"])),
    Tool(name="scm_update_external_dynamic_list", description="⚠️ 写操作 更新外部动态列表",
         inputSchema=build_update_schema({"name": {"type": "string"}, "type": {"type": "object"}})),
    Tool(name="scm_delete_external_dynamic_list", description="⚠️ 写操作 删除外部动态列表",
         inputSchema=build_delete_schema()),
]


# ---------------------------------------------------------------------------
# 统一分发入口
# ---------------------------------------------------------------------------

def call(name: str, arguments: dict) -> dict:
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
    return {}   # 不属于本模块
