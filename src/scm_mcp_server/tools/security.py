"""Security 域 MCP tools。

规范：config/sase/security/security-services-R2-2026.yaml
Base URL：https://api.strata.paloaltonetworks.com/config/security/v1

DESIGN.md §3.2 + §3.3  Batch 1：46 tools
  只读 31：list × 16 + get × 15
  写操作 12：create/update/delete × 4 规则类
  (move_* 留下步实现)
"""
from __future__ import annotations
from mcp.types import Tool
from ._params import (
    SCOPE_LIST_PROPS, RULE_LIST_PROPS, P_UUID,
    build_list_schema, build_rule_list_schema, build_get_schema,
    build_create_schema, build_update_schema, build_delete_schema,
    dispatch_list, dispatch_get,
    dispatch_create, dispatch_update, dispatch_delete, dispatch_move,
    unwrap,
)

_BASE = "/config/security/v1"

# ---------------------------------------------------------------------------
# 只读路由表
# ---------------------------------------------------------------------------
_LIST_TOOLS: dict[str, tuple[str, tuple[str, ...]]] = {
    # 规范：security-services-R2-2026.yaml  GET /security-rules  (position required=True default=pre)
    "scm_list_security_rules":                  (f"{_BASE}/security-rules",                   ("folder","snippet","device","name","limit","offset","position")),
    # 规范：security-services-R2-2026.yaml  GET /decryption-rules
    "scm_list_decryption_rules":                (f"{_BASE}/decryption-rules",                 ("folder","snippet","device","name","limit","offset","position")),
    # 规范：security-services-R2-2026.yaml  GET /app-override-rules
    "scm_list_app_override_rules":              (f"{_BASE}/app-override-rules",               ("folder","snippet","device","name","limit","offset","position")),
    # 规范：security-services-R2-2026.yaml  GET /dos-protection-rules  (no position param)
    "scm_list_dos_protection_rules":            (f"{_BASE}/dos-protection-rules",             ("folder","snippet","device","name","limit","offset")),
    # 规范：security-services-R2-2026.yaml  GET /anti-spyware-profiles
    "scm_list_anti_spyware_profiles":           (f"{_BASE}/anti-spyware-profiles",            ("folder","snippet","device","name","limit","offset")),
    # 规范：security-services-R2-2026.yaml  GET /dns-security-profiles
    "scm_list_dns_security_profiles":           (f"{_BASE}/dns-security-profiles",            ("folder","snippet","device","name","limit","offset")),
    # 规范：security-services-R2-2026.yaml  GET /vulnerability-protection-profiles
    "scm_list_vulnerability_protection_profiles": (f"{_BASE}/vulnerability-protection-profiles", ("folder","snippet","device","name","limit","offset")),
    # 规范：security-services-R2-2026.yaml  GET /wildfire-anti-virus-profiles
    "scm_list_wildfire_av_profiles":            (f"{_BASE}/wildfire-anti-virus-profiles",     ("folder","snippet","device","name","limit","offset")),
    # 规范：security-services-R2-2026.yaml  GET /file-blocking-profiles
    "scm_list_file_blocking_profiles":          (f"{_BASE}/file-blocking-profiles",           ("folder","snippet","device","name","limit","offset")),
    # 规范：security-services-R2-2026.yaml  GET /dos-protection-profiles
    "scm_list_dos_protection_profiles":         (f"{_BASE}/dos-protection-profiles",          ("folder","snippet","device","name","limit","offset")),
    # 规范：security-services-R2-2026.yaml  GET /decryption-profiles
    "scm_list_decryption_profiles":             (f"{_BASE}/decryption-profiles",              ("folder","snippet","device","name","limit","offset")),
    # 规范：security-services-R2-2026.yaml  GET /profile-groups
    "scm_list_profile_groups":                  (f"{_BASE}/profile-groups",                   ("folder","snippet","device","name","limit","offset")),
    # 规范：security-services-R2-2026.yaml  GET /url-categories
    "scm_list_url_categories":                  (f"{_BASE}/url-categories",                   ("folder","snippet","device","name","limit","offset")),
    # 规范：security-services-R2-2026.yaml  GET /url-filtering-categories  (list only, no {id})
    "scm_list_url_filtering_categories":        (f"{_BASE}/url-filtering-categories",         ("folder","snippet","device","name","limit","offset")),
    # 规范：security-services-R2-2026.yaml  GET /url-access-profiles
    "scm_list_url_access_profiles":             (f"{_BASE}/url-access-profiles",              ("folder","snippet","device","name","limit","offset")),
    # 规范：security-services-R2-2026.yaml  GET /http-header-profiles
    "scm_list_http_header_profiles":            (f"{_BASE}/http-header-profiles",             ("folder","snippet","device","name","limit","offset")),
}

_GET_BY_ID_TOOLS: dict[str, tuple[str, tuple[str, ...]]] = {
    # 规范：security-services-R2-2026.yaml  GET /security-rules/{id}
    "scm_get_security_rule":                        (f"{_BASE}/security-rules/{{id}}",                    ()),
    # 规范：security-services-R2-2026.yaml  GET /decryption-rules/{id}
    "scm_get_decryption_rule":                      (f"{_BASE}/decryption-rules/{{id}}",                  ()),
    # 规范：security-services-R2-2026.yaml  GET /app-override-rules/{id}
    "scm_get_app_override_rule":                    (f"{_BASE}/app-override-rules/{{id}}",                ()),
    # 规范：security-services-R2-2026.yaml  GET /dos-protection-rules/{id}
    "scm_get_dos_protection_rule":                  (f"{_BASE}/dos-protection-rules/{{id}}",              ()),
    # 规范：security-services-R2-2026.yaml  GET /anti-spyware-profiles/{id}
    "scm_get_anti_spyware_profile":                 (f"{_BASE}/anti-spyware-profiles/{{id}}",             ()),
    # 规范：security-services-R2-2026.yaml  GET /dns-security-profiles/{id}
    "scm_get_dns_security_profile":                 (f"{_BASE}/dns-security-profiles/{{id}}",             ()),
    # 规范：security-services-R2-2026.yaml  GET /vulnerability-protection-profiles/{id}
    "scm_get_vulnerability_protection_profile":     (f"{_BASE}/vulnerability-protection-profiles/{{id}}", ()),
    # 规范：security-services-R2-2026.yaml  GET /wildfire-anti-virus-profiles/{id}
    "scm_get_wildfire_av_profile":                  (f"{_BASE}/wildfire-anti-virus-profiles/{{id}}",      ()),
    # 规范：security-services-R2-2026.yaml  GET /file-blocking-profiles/{id}
    "scm_get_file_blocking_profile":                (f"{_BASE}/file-blocking-profiles/{{id}}",            ()),
    # 规范：security-services-R2-2026.yaml  GET /dos-protection-profiles/{id}
    "scm_get_dos_protection_profile":               (f"{_BASE}/dos-protection-profiles/{{id}}",           ()),
    # 规范：security-services-R2-2026.yaml  GET /decryption-profiles/{id}
    "scm_get_decryption_profile":                   (f"{_BASE}/decryption-profiles/{{id}}",               ()),
    # 规范：security-services-R2-2026.yaml  GET /profile-groups/{id}
    "scm_get_profile_group":                        (f"{_BASE}/profile-groups/{{id}}",                    ()),
    # 规范：security-services-R2-2026.yaml  GET /url-categories/{id}
    "scm_get_url_category":                         (f"{_BASE}/url-categories/{{id}}",                    ()),
    # 规范：security-services-R2-2026.yaml  GET /url-access-profiles/{id}
    "scm_get_url_access_profile":                   (f"{_BASE}/url-access-profiles/{{id}}",               ()),
    # 规范：security-services-R2-2026.yaml  GET /http-header-profiles/{id}
    "scm_get_http_header_profile":                  (f"{_BASE}/http-header-profiles/{{id}}",              ()),
}

# ---------------------------------------------------------------------------
# 写操作路由表
#
# security-rules POST：position query param（required=True default=pre）
# decryption-rules POST：position query param（required=True default=pre）
# app-override-rules POST：position query param（required=True default=pre）
# dos-protection-rules POST：无 position query param
#
# folder/snippet/device 在 requestBody（anyOf container_type），不是 query param
# ---------------------------------------------------------------------------

# security-rule body：base-rule-properties + security-rule-type allOf[1]
# 必填（security-rule-type）: from, to, source, source_user, destination, service, action
# 必填（security-rule-type allOf[1]）: category, application
# 必填（base）: name
# 规范：security-services-R2-2026.yaml  #/components/schemas/security-rule-type
_SEC_RULE_BODY = (
    "name", "policy_type", "description", "tag", "disabled",
    "from", "to", "source", "negate_source", "source_user",
    "destination", "negate_destination", "service", "schedule",
    "application", "category",
    "source_hip", "destination_hip",
    "action", "profile_setting", "log_setting", "log_start", "log_end",
    "tenant_restrictions",
    "folder", "snippet", "device",
)

# decryption-rule body
# 规范：security-services-R2-2026.yaml  POST /decryption-rules requestBody
# 必填：name, action, category, destination, service, source, source_user, from, to
_DECR_RULE_BODY = (
    "name", "action", "description", "tag", "disabled",
    "category", "destination", "destination_hip", "profile",
    "service", "source", "source_hip", "source_user",
    "from", "to",
    "negate_source", "negate_destination",
    "log_setting", "log_fail", "log_success", "type",
    "folder", "snippet", "device",
)

# app-override-rule body
# 规范：security-services-R2-2026.yaml  POST /app-override-rules requestBody
# 必填：name
_AOR_BODY = (
    "name", "application", "description", "destination", "disabled",
    "from", "group_tag", "negate_destination", "negate_source",
    "port", "protocol", "source", "tag", "to",
    "folder", "snippet", "device",
)

# dos-protection-rule body
# 规范：security-services-R2-2026.yaml  POST /dos-protection-rules requestBody
# 必填：name
_DOS_RULE_BODY = (
    "name", "description", "disabled", "position", "schedule", "tag",
    "from", "to", "source", "source_user", "destination", "service",
    "action", "protection", "log_setting",
    "folder", "snippet", "device",
)

_CREATE_TOOLS: dict[str, tuple[str, tuple[str, ...], tuple[str, ...]]] = {
    # 规范：security-services-R2-2026.yaml  POST /security-rules  (position query required)
    "scm_create_security_rule":      (f"{_BASE}/security-rules",       _SEC_RULE_BODY,  ("position",)),
    # 规范：security-services-R2-2026.yaml  POST /decryption-rules  (position query required)
    "scm_create_decryption_rule":    (f"{_BASE}/decryption-rules",     _DECR_RULE_BODY, ("position",)),
    # 规范：security-services-R2-2026.yaml  POST /app-override-rules  (position query required)
    "scm_create_app_override_rule":  (f"{_BASE}/app-override-rules",   _AOR_BODY,       ("position",)),
    # 规范：security-services-R2-2026.yaml  POST /dos-protection-rules  (no position query)
    "scm_create_dos_protection_rule":(f"{_BASE}/dos-protection-rules", _DOS_RULE_BODY,  ()),
}

_UPDATE_TOOLS: dict[str, tuple[str, tuple[str, ...]]] = {
    # 规范：security-services-R2-2026.yaml  PUT /security-rules/{id}
    "scm_update_security_rule":      (f"{_BASE}/security-rules/{{id}}",       _SEC_RULE_BODY),
    # 规范：security-services-R2-2026.yaml  PUT /decryption-rules/{id}
    "scm_update_decryption_rule":    (f"{_BASE}/decryption-rules/{{id}}",     _DECR_RULE_BODY),
    # 规范：security-services-R2-2026.yaml  PUT /app-override-rules/{id}
    "scm_update_app_override_rule":  (f"{_BASE}/app-override-rules/{{id}}",   _AOR_BODY),
    # 规范：security-services-R2-2026.yaml  PUT /dos-protection-rules/{id}
    "scm_update_dos_protection_rule":(f"{_BASE}/dos-protection-rules/{{id}}", _DOS_RULE_BODY),
}

_DELETE_TOOLS: dict[str, tuple[str]] = {
    # 规范：security-services-R2-2026.yaml  DELETE /security-rules/{id}
    "scm_delete_security_rule":      (f"{_BASE}/security-rules/{{id}}",),
    # 规范：security-services-R2-2026.yaml  DELETE /decryption-rules/{id}
    "scm_delete_decryption_rule":    (f"{_BASE}/decryption-rules/{{id}}",),
    # 规范：security-services-R2-2026.yaml  DELETE /app-override-rules/{id}
    "scm_delete_app_override_rule":  (f"{_BASE}/app-override-rules/{{id}}",),
    # 规范：security-services-R2-2026.yaml  DELETE /dos-protection-rules/{id}
    "scm_delete_dos_protection_rule":(f"{_BASE}/dos-protection-rules/{{id}}",),
}

# ---------------------------------------------------------------------------
# move 路由表
# 规范：security-services-R2-2026.yaml
#   POST /security-rules/{id}:move      body required: destination, rulebase
#   POST /decryption-rules/{id}:move    body required: destination, rulebase
#   POST /app-override-rules/{id}:move  body required: destination, rulebase
#   可选字段：destination_rule（string）
# ---------------------------------------------------------------------------
_MOVE_BODY = ("destination", "rulebase", "destination_rule")

_MOVE_TOOLS: dict[str, tuple[str, tuple[str, ...]]] = {
    # 规范：security-services-R2-2026.yaml  POST /security-rules/{id}:move
    "scm_move_security_rule":     (f"{_BASE}/security-rules/{{id}}:move",     _MOVE_BODY),
    # 规范：security-services-R2-2026.yaml  POST /decryption-rules/{id}:move
    "scm_move_decryption_rule":   (f"{_BASE}/decryption-rules/{{id}}:move",   _MOVE_BODY),
    # 规范：security-services-R2-2026.yaml  POST /app-override-rules/{id}:move
    "scm_move_app_override_rule": (f"{_BASE}/app-override-rules/{{id}}:move", _MOVE_BODY),
}

# ---------------------------------------------------------------------------
# Tool 定义（供 server.py list_tools 聚合）
# ---------------------------------------------------------------------------
_RULE_LIST_SCHEMA  = build_rule_list_schema()
_SCOPE_LIST_SCHEMA = build_list_schema()
_GET_SCHEMA        = build_get_schema()

# security-rule create inputSchema（关键必填字段标注）
_SEC_RULE_CREATE_PROPS = {
    "name":              {"type": "string"},
    "policy_type":       {"type": "string", "enum": ["Security", "Internet"]},
    "description":       {"type": "string"},
    "tag":               {"type": "array", "items": {"type": "string"}},
    "disabled":          {"type": "boolean"},
    "from":              {"type": "array", "items": {"type": "string"}},
    "to":                {"type": "array", "items": {"type": "string"}},
    "source":            {"type": "array", "items": {"type": "string"}},
    "negate_source":     {"type": "boolean"},
    "source_user":       {"type": "array", "items": {"type": "string"}},
    "destination":       {"type": "array", "items": {"type": "string"}},
    "negate_destination":{"type": "boolean"},
    "service":           {"type": "array", "items": {"type": "string"}},
    "schedule":          {"type": "string"},
    "application":       {"type": "array", "items": {"type": "string"}},
    "category":          {"type": "array", "items": {"type": "string"}},
    "source_hip":        {"type": "array", "items": {"type": "string"}},
    "destination_hip":   {"type": "array", "items": {"type": "string"}},
    "action":            {"type": "string", "enum": ["allow","deny","drop","reset-client","reset-server","reset-both"]},
    "profile_setting":   {"type": "object"},
    "log_setting":       {"type": "string"},
    "log_start":         {"type": "boolean"},
    "log_end":           {"type": "boolean"},
    "tenant_restrictions":{"type": "array", "items": {"type": "string"}},
    "position":          {"type": "string", "enum": ["pre","post"], "default": "pre"},
    "folder":            {"type": "string"},
    "snippet":           {"type": "string"},
    "device":            {"type": "string"},
}

_DECR_RULE_CREATE_PROPS = {
    "name":              {"type": "string"},
    "action":            {"type": "string", "enum": ["decrypt","no-decrypt"]},
    "description":       {"type": "string"},
    "tag":               {"type": "array", "items": {"type": "string"}},
    "disabled":          {"type": "boolean"},
    "category":          {"type": "array", "items": {"type": "string"}},
    "destination":       {"type": "array", "items": {"type": "string"}},
    "destination_hip":   {"type": "array", "items": {"type": "string"}},
    "profile":           {"type": "string"},
    "service":           {"type": "array", "items": {"type": "string"}},
    "source":            {"type": "array", "items": {"type": "string"}},
    "source_hip":        {"type": "array", "items": {"type": "string"}},
    "source_user":       {"type": "array", "items": {"type": "string"}},
    "from":              {"type": "array", "items": {"type": "string"}},
    "to":                {"type": "array", "items": {"type": "string"}},
    "negate_source":     {"type": "boolean"},
    "negate_destination":{"type": "boolean"},
    "log_setting":       {"type": "string"},
    "log_fail":          {"type": "boolean"},
    "log_success":       {"type": "boolean"},
    "type":              {"type": "object"},
    "position":          {"type": "string", "enum": ["pre","post"], "default": "pre"},
    "folder":            {"type": "string"},
    "snippet":           {"type": "string"},
    "device":            {"type": "string"},
}

_AOR_CREATE_PROPS = {
    "name":              {"type": "string"},
    "application":       {"type": "string"},
    "description":       {"type": "string"},
    "destination":       {"type": "array", "items": {"type": "string"}},
    "disabled":          {"type": "boolean"},
    "from":              {"type": "array", "items": {"type": "string"}},
    "group_tag":         {"type": "string"},
    "negate_destination":{"type": "boolean"},
    "negate_source":     {"type": "boolean"},
    "port":              {"type": "string"},
    "protocol":          {"type": "string", "enum": ["tcp","udp"]},
    "source":            {"type": "array", "items": {"type": "string"}},
    "tag":               {"type": "array", "items": {"type": "string"}},
    "to":                {"type": "array", "items": {"type": "string"}},
    "position":          {"type": "string", "enum": ["pre","post"], "default": "pre"},
    "folder":            {"type": "string"},
    "snippet":           {"type": "string"},
    "device":            {"type": "string"},
}

_DOS_RULE_CREATE_PROPS = {
    "name":        {"type": "string"},
    "description": {"type": "string"},
    "disabled":    {"type": "boolean"},
    "position":    {"type": "string", "enum": ["pre","post"]},
    "schedule":    {"type": "string"},
    "tag":         {"type": "array", "items": {"type": "string"}},
    "from":        {"type": "array", "items": {"type": "string"}},
    "to":          {"type": "array", "items": {"type": "string"}},
    "source":      {"type": "array", "items": {"type": "string"}},
    "source_user": {"type": "array", "items": {"type": "string"}},
    "destination": {"type": "array", "items": {"type": "string"}},
    "service":     {"type": "array", "items": {"type": "string"}},
    "action":      {"type": "object"},
    "protection":  {"type": "object"},
    "log_setting": {"type": "string"},
    "folder":      {"type": "string"},
    "snippet":     {"type": "string"},
    "device":      {"type": "string"},
}

TOOLS: list[Tool] = [
    # --- 只读：规则类 ---
    Tool(name="scm_list_security_rules",    description="列出安全规则",            inputSchema=_RULE_LIST_SCHEMA),
    Tool(name="scm_get_security_rule",      description="按 ID 获取安全规则",       inputSchema=_GET_SCHEMA),
    Tool(name="scm_list_decryption_rules",  description="列出解密规则",            inputSchema=_RULE_LIST_SCHEMA),
    Tool(name="scm_get_decryption_rule",    description="按 ID 获取解密规则",       inputSchema=_GET_SCHEMA),
    Tool(name="scm_list_app_override_rules",description="列出应用覆盖规则",         inputSchema=_RULE_LIST_SCHEMA),
    Tool(name="scm_get_app_override_rule",  description="按 ID 获取应用覆盖规则",   inputSchema=_GET_SCHEMA),
    Tool(name="scm_list_dos_protection_rules", description="列出 DoS 防护规则",    inputSchema=_SCOPE_LIST_SCHEMA),
    Tool(name="scm_get_dos_protection_rule",   description="按 ID 获取 DoS 防护规则", inputSchema=_GET_SCHEMA),
    # --- 只读：配置文件类 ---
    Tool(name="scm_list_anti_spyware_profiles",           description="列出反间谍软件配置文件",      inputSchema=_SCOPE_LIST_SCHEMA),
    Tool(name="scm_get_anti_spyware_profile",             description="按 ID 获取反间谍软件配置文件", inputSchema=_GET_SCHEMA),
    Tool(name="scm_list_dns_security_profiles",           description="列出 DNS 安全配置文件",       inputSchema=_SCOPE_LIST_SCHEMA),
    Tool(name="scm_get_dns_security_profile",             description="按 ID 获取 DNS 安全配置文件",  inputSchema=_GET_SCHEMA),
    Tool(name="scm_list_vulnerability_protection_profiles", description="列出漏洞防护配置文件",      inputSchema=_SCOPE_LIST_SCHEMA),
    Tool(name="scm_get_vulnerability_protection_profile", description="按 ID 获取漏洞防护配置文件",   inputSchema=_GET_SCHEMA),
    Tool(name="scm_list_wildfire_av_profiles",            description="列出 WildFire 防病毒配置文件", inputSchema=_SCOPE_LIST_SCHEMA),
    Tool(name="scm_get_wildfire_av_profile",              description="按 ID 获取 WildFire 防病毒配置文件", inputSchema=_GET_SCHEMA),
    Tool(name="scm_list_file_blocking_profiles",          description="列出文件阻断配置文件",         inputSchema=_SCOPE_LIST_SCHEMA),
    Tool(name="scm_get_file_blocking_profile",            description="按 ID 获取文件阻断配置文件",    inputSchema=_GET_SCHEMA),
    Tool(name="scm_list_dos_protection_profiles",         description="列出 DoS 防护配置文件",        inputSchema=_SCOPE_LIST_SCHEMA),
    Tool(name="scm_get_dos_protection_profile",           description="按 ID 获取 DoS 防护配置文件",  inputSchema=_GET_SCHEMA),
    Tool(name="scm_list_decryption_profiles",             description="列出解密配置文件",             inputSchema=_SCOPE_LIST_SCHEMA),
    Tool(name="scm_get_decryption_profile",               description="按 ID 获取解密配置文件",        inputSchema=_GET_SCHEMA),
    Tool(name="scm_list_profile_groups",                  description="列出配置文件组",               inputSchema=_SCOPE_LIST_SCHEMA),
    Tool(name="scm_get_profile_group",                    description="按 ID 获取配置文件组",          inputSchema=_GET_SCHEMA),
    Tool(name="scm_list_url_categories",                  description="列出自定义 URL 分类",          inputSchema=_SCOPE_LIST_SCHEMA),
    Tool(name="scm_get_url_category",                     description="按 ID 获取自定义 URL 分类",     inputSchema=_GET_SCHEMA),
    Tool(name="scm_list_url_filtering_categories",        description="列出 URL 过滤分类",            inputSchema=_SCOPE_LIST_SCHEMA),
    Tool(name="scm_list_url_access_profiles",             description="列出 URL 访问配置文件",         inputSchema=_SCOPE_LIST_SCHEMA),
    Tool(name="scm_get_url_access_profile",               description="按 ID 获取 URL 访问配置文件",   inputSchema=_GET_SCHEMA),
    Tool(name="scm_list_http_header_profiles",            description="列出 HTTP 头配置文件",          inputSchema=_SCOPE_LIST_SCHEMA),
    Tool(name="scm_get_http_header_profile",              description="按 ID 获取 HTTP 头配置文件",     inputSchema=_GET_SCHEMA),
    # --- 写操作：安全规则 ---
    Tool(name="scm_create_security_rule",   description="⚠️ 写操作 创建安全规则",
         inputSchema=build_create_schema(_SEC_RULE_CREATE_PROPS, required=["name"])),
    Tool(name="scm_update_security_rule",   description="⚠️ 写操作 更新安全规则",
         inputSchema=build_update_schema(_SEC_RULE_CREATE_PROPS)),
    Tool(name="scm_delete_security_rule",   description="⚠️ 写操作 删除安全规则",   inputSchema=build_delete_schema()),
    # --- 写操作：解密规则 ---
    Tool(name="scm_create_decryption_rule", description="⚠️ 写操作 创建解密规则",
         inputSchema=build_create_schema(_DECR_RULE_CREATE_PROPS, required=["name"])),
    Tool(name="scm_update_decryption_rule", description="⚠️ 写操作 更新解密规则",
         inputSchema=build_update_schema(_DECR_RULE_CREATE_PROPS)),
    Tool(name="scm_delete_decryption_rule", description="⚠️ 写操作 删除解密规则",   inputSchema=build_delete_schema()),
    # --- 写操作：应用覆盖规则 ---
    Tool(name="scm_create_app_override_rule", description="⚠️ 写操作 创建应用覆盖规则",
         inputSchema=build_create_schema(_AOR_CREATE_PROPS, required=["name"])),
    Tool(name="scm_update_app_override_rule", description="⚠️ 写操作 更新应用覆盖规则",
         inputSchema=build_update_schema(_AOR_CREATE_PROPS)),
    Tool(name="scm_delete_app_override_rule", description="⚠️ 写操作 删除应用覆盖规则", inputSchema=build_delete_schema()),
    # --- 写操作：DoS 防护规则 ---
    Tool(name="scm_create_dos_protection_rule", description="⚠️ 写操作 创建 DoS 防护规则",
         inputSchema=build_create_schema(_DOS_RULE_CREATE_PROPS, required=["name"])),
    Tool(name="scm_update_dos_protection_rule", description="⚠️ 写操作 更新 DoS 防护规则",
         inputSchema=build_update_schema(_DOS_RULE_CREATE_PROPS)),
    Tool(name="scm_delete_dos_protection_rule", description="⚠️ 写操作 删除 DoS 防护规则", inputSchema=build_delete_schema()),
    # --- move 操作：规则顺序调整 ---
    # 规范：security-services-R2-2026.yaml  POST /security-rules/{id}:move
    # body 必填：destination(enum), rulebase(enum)；可选：destination_rule(string)
    Tool(name="scm_move_security_rule",
         description="⚠️ 写操作，会改变规则顺序 移动安全规则位置",
         inputSchema=build_create_schema(
             {"id":               {"type": "string", "description": "规则 UUID"},
              "destination":      {"type": "string", "enum": ["top","bottom","before","after"]},
              "rulebase":         {"type": "string", "enum": ["pre","post"]},
              "destination_rule": {"type": "string", "description": "目标规则 UUID（before/after 时使用）"}},
             required=["id", "destination", "rulebase"])),
    Tool(name="scm_move_decryption_rule",
         description="⚠️ 写操作，会改变规则顺序 移动解密规则位置",
         inputSchema=build_create_schema(
             {"id":               {"type": "string", "description": "规则 UUID"},
              "destination":      {"type": "string", "enum": ["top","bottom","before","after"]},
              "rulebase":         {"type": "string", "enum": ["pre","post"]},
              "destination_rule": {"type": "string", "description": "目标规则 UUID（before/after 时使用）"}},
             required=["id", "destination", "rulebase"])),
    Tool(name="scm_move_app_override_rule",
         description="⚠️ 写操作，会改变规则顺序 移动应用覆盖规则位置",
         inputSchema=build_create_schema(
             {"id":               {"type": "string", "description": "规则 UUID"},
              "destination":      {"type": "string", "enum": ["top","bottom","before","after"]},
              "rulebase":         {"type": "string", "enum": ["pre","post"]},
              "destination_rule": {"type": "string", "description": "目标规则 UUID（before/after 时使用）"}},
             required=["id", "destination", "rulebase"])),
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
        (dispatch_move,   _MOVE_TOOLS),
    ):
        result = dispatch_fn(table, name, arguments)
        if result is not None:
            status, body = result
            return unwrap(status, body)
    return {}
