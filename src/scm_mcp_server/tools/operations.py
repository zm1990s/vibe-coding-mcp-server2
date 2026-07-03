"""Operations 域 MCP tools。

规范：config/sase/operations/config-operations-march.yaml
Base URL：https://api.strata.paloaltonetworks.com/config/operations/v1

DESIGN.md §3.4  Batch 1：8 tools
  只读 5：list_jobs, get_job, list_config_versions, get_config_version, get_running_config_version
  写操作 3：push_candidate_config, load_config_version, delete_candidate_config
"""
from __future__ import annotations
from mcp.types import Tool
from ._params import (
    build_list_schema, build_get_schema,
    build_create_schema, build_delete_schema,
    dispatch_list, dispatch_get,
    dispatch_create, dispatch_delete,
    unwrap,
)
import scm_mcp_server.rest_client as _rc
from ._params import _pick

_BASE = "/config/operations/v1"

# ---------------------------------------------------------------------------
# 只读路由表
# 规范参数：
#   GET /jobs           — 无参数
#   GET /jobs/{id}      — path: jobid (string)
#   GET /config-versions — limit, offset
#   GET /config-versions/running — 无参数
#   GET /config-versions/{version} — path: version (integer)
# ---------------------------------------------------------------------------
_LIST_TOOLS: dict[str, tuple[str, tuple[str, ...]]] = {
    # 规范：config-operations-march.yaml  GET /jobs
    "scm_list_jobs":                   (f"{_BASE}/jobs",                    ()),
    # 规范：config-operations-march.yaml  GET /config-versions
    "scm_list_config_versions":        (f"{_BASE}/config-versions",         ("limit", "offset")),
    # 规范：config-operations-march.yaml  GET /config-versions/running  (no params)
    "scm_get_running_config_version":  (f"{_BASE}/config-versions/running", ()),
}

_GET_BY_ID_TOOLS: dict[str, tuple[str, tuple[str, ...]]] = {
    # 规范：config-operations-march.yaml  GET /jobs/{id}  path param: jobid (string)
    "scm_get_job":            (f"{_BASE}/jobs/{{id}}",                    ()),
    # 规范：config-operations-march.yaml  GET /config-versions/{version}  path param: version (integer)
    "scm_get_config_version": (f"{_BASE}/config-versions/{{version}}",    ()),
}

# ---------------------------------------------------------------------------
# 写操作路由表
#
# push_candidate_config：
#   规范：config-operations-march.yaml  POST /config-versions/candidate:push
#   body（均可选）：admin(array of string), description(string)
#
# load_config_version：
#   规范：config-operations-march.yaml  POST /config-versions:load
#   body（可选）：version(integer)
#
# delete_candidate_config：
#   规范：config-operations-march.yaml  DELETE /config-versions/candidate  无 body
# ---------------------------------------------------------------------------
_CREATE_TOOLS: dict[str, tuple[str, tuple[str, ...], tuple[str, ...]]] = {
    # 规范：config-operations-march.yaml  POST /config-versions/candidate:push
    "scm_push_candidate_config":  (f"{_BASE}/config-versions/candidate:push", ("admin", "description"), ()),
    # 规范：config-operations-march.yaml  POST /config-versions:load
    "scm_load_config_version":    (f"{_BASE}/config-versions:load",            ("version",),             ()),
}

_DELETE_TOOLS: dict[str, tuple[str]] = {
    # 规范：config-operations-march.yaml  DELETE /config-versions/candidate
    "scm_delete_candidate_config": (f"{_BASE}/config-versions/candidate",),
}

# ---------------------------------------------------------------------------
# Tool 定义
# ---------------------------------------------------------------------------
TOOLS: list[Tool] = [
    # --- 只读 ---
    Tool(name="scm_list_jobs",
         description="列出异步任务",
         inputSchema={"type": "object", "properties": {}}),
    Tool(name="scm_get_job",
         description="按 ID 获取任务状态",
         inputSchema=build_get_schema("id", "string")),
    Tool(name="scm_list_config_versions",
         description="列出已提交的配置版本",
         inputSchema=build_list_schema(
             extra_props={"limit": {"type": "integer", "default": 200},
                          "offset": {"type": "integer", "default": 0}},
             required=None)),
    Tool(name="scm_get_config_version",
         description="按版本号获取配置",
         inputSchema=build_get_schema("version", "integer")),
    Tool(name="scm_get_running_config_version",
         description="获取当前运行中的配置版本",
         inputSchema={"type": "object", "properties": {}}),
    # --- 写操作 ---
    # 规范：config-operations-march.yaml  POST /config-versions/candidate:push
    # body 字段：admin(array, 可选), description(string, 可选)
    Tool(name="scm_push_candidate_config",
         description="⚠️ 高风险写操作：会将候选配置下发到真实设备 推送候选配置",
         inputSchema=build_create_schema(
             {"admin":       {"type": "array", "items": {"type": "string"},
                              "description": "限定推送范围的管理员列表，为空时推送全部"},
              "description": {"type": "string", "description": "推送任务描述"}})),
    # 规范：config-operations-march.yaml  POST /config-versions:load
    # body 字段：version(integer, 可选)
    Tool(name="scm_load_config_version",
         description="⚠️ 写操作 将指定版本加载为候选配置",
         inputSchema=build_create_schema(
             {"version": {"type": "integer", "description": "要加载的配置版本号"}})),
    # 规范：config-operations-march.yaml  DELETE /config-versions/candidate
    Tool(name="scm_delete_candidate_config",
         description="⚠️ 写操作 删除当前候选配置",
         inputSchema={"type": "object", "properties": {}}),
]

# ---------------------------------------------------------------------------
# 统一分发入口
# ---------------------------------------------------------------------------

def call(name: str, arguments: dict) -> dict:
    for dispatch_fn, table in (
        (dispatch_list,   _LIST_TOOLS),
        (dispatch_get,    _GET_BY_ID_TOOLS),
        (dispatch_create, _CREATE_TOOLS),
        (dispatch_delete, _DELETE_TOOLS),
    ):
        result = dispatch_fn(table, name, arguments)
        if result is not None:
            status, body = result
            return unwrap(status, body)
    return {}
