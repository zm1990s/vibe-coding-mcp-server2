"""Batch 1 收口断言：验证 DESIGN.md §3 Batch 1 全部 tool 均已注册，无遗漏、无多余。

tool 名称列表直接来自 DESIGN.md Batch 1 映射表（共 101 个），
手工提取后硬编码于此，不做动态解析。
"""
import asyncio
import pytest
from scm_mcp_server.server import list_tools

# ---------------------------------------------------------------------------
# DESIGN.md Batch 1 全部 tool 名（101 个）
# 来源：DESIGN.md §3.1–§3.5
# ---------------------------------------------------------------------------
BATCH1_TOOLS = {
    # §3.1 Objects — 35 tools
    # Addresses
    "scm_list_addresses",
    "scm_create_address",
    "scm_get_address",
    "scm_update_address",
    "scm_delete_address",
    # Address Groups
    "scm_list_address_groups",
    "scm_create_address_group",
    "scm_get_address_group",
    "scm_update_address_group",
    "scm_delete_address_group",
    # Services
    "scm_list_services",
    "scm_create_service",
    "scm_get_service",
    "scm_update_service",
    "scm_delete_service",
    # Service Groups
    "scm_list_service_groups",
    "scm_create_service_group",
    "scm_get_service_group",
    "scm_update_service_group",
    "scm_delete_service_group",
    # Tags
    "scm_list_tags",
    "scm_create_tag",
    "scm_get_tag",
    "scm_update_tag",
    "scm_delete_tag",
    # Application Groups
    "scm_list_app_groups",
    "scm_create_app_group",
    "scm_get_app_group",
    "scm_update_app_group",
    "scm_delete_app_group",
    # External Dynamic Lists
    "scm_list_external_dynamic_lists",
    "scm_create_external_dynamic_list",
    "scm_get_external_dynamic_list",
    "scm_update_external_dynamic_list",
    "scm_delete_external_dynamic_list",

    # §3.2 Security Rules — 23 tools
    # Security Rules
    "scm_list_security_rules",
    "scm_create_security_rule",
    "scm_get_security_rule",
    "scm_update_security_rule",
    "scm_delete_security_rule",
    "scm_move_security_rule",
    # Decryption Rules
    "scm_list_decryption_rules",
    "scm_create_decryption_rule",
    "scm_get_decryption_rule",
    "scm_update_decryption_rule",
    "scm_delete_decryption_rule",
    "scm_move_decryption_rule",
    # App Override Rules
    "scm_list_app_override_rules",
    "scm_create_app_override_rule",
    "scm_get_app_override_rule",
    "scm_update_app_override_rule",
    "scm_delete_app_override_rule",
    "scm_move_app_override_rule",
    # DoS Protection Rules（规范无 move）
    "scm_list_dos_protection_rules",
    "scm_create_dos_protection_rule",
    "scm_get_dos_protection_rule",
    "scm_update_dos_protection_rule",
    "scm_delete_dos_protection_rule",

    # §3.3 Security Profiles 只读 — 23 tools
    "scm_list_anti_spyware_profiles",
    "scm_get_anti_spyware_profile",
    "scm_list_dns_security_profiles",
    "scm_get_dns_security_profile",
    "scm_list_vulnerability_protection_profiles",
    "scm_get_vulnerability_protection_profile",
    "scm_list_wildfire_av_profiles",
    "scm_get_wildfire_av_profile",
    "scm_list_file_blocking_profiles",
    "scm_get_file_blocking_profile",
    "scm_list_dos_protection_profiles",
    "scm_get_dos_protection_profile",
    "scm_list_decryption_profiles",
    "scm_get_decryption_profile",
    "scm_list_profile_groups",
    "scm_get_profile_group",
    "scm_list_url_categories",
    "scm_get_url_category",
    "scm_list_url_filtering_categories",   # 规范仅 list，无 get/{id}
    "scm_list_url_access_profiles",
    "scm_get_url_access_profile",
    "scm_list_http_header_profiles",
    "scm_get_http_header_profile",

    # §3.4 Operations — 8 tools
    "scm_list_jobs",
    "scm_get_job",
    "scm_list_config_versions",
    "scm_get_config_version",
    "scm_get_running_config_version",
    "scm_push_candidate_config",
    "scm_delete_candidate_config",
    "scm_load_config_version",

    # §3.5 IAM — 12 tools
    "scm_list_service_accounts",
    "scm_create_service_account",
    "scm_get_service_account",
    "scm_update_service_account",
    "scm_delete_service_account",
    "scm_reset_service_account",
    "scm_list_roles",
    "scm_get_role",
    "scm_list_access_policies",
    "scm_create_access_policy",
    "scm_get_access_policy",
    "scm_delete_access_policy",
}


def _registered_names() -> set[str]:
    tools = asyncio.run(list_tools())
    return {t.name for t in tools}


def test_batch1_count():
    """DESIGN.md 定义 101 个 Batch 1 tool，硬编码集合应恰好 101 个。"""
    assert len(BATCH1_TOOLS) == 101, \
        f"BATCH1_TOOLS 硬编码数量错误，当前 {len(BATCH1_TOOLS)} 个"


def test_no_missing_tools():
    """server 已注册的 tool 必须覆盖全部 Batch 1 tool，无遗漏。"""
    registered = _registered_names()
    missing = BATCH1_TOOLS - registered
    assert not missing, f"以下 Batch 1 tool 未注册（{len(missing)} 个）:\n" + "\n".join(sorted(missing))


def test_no_extra_tools():
    """server 已注册的 tool 不应出现 Batch 1 定义之外的名称（Batch 2 尚未实现）。"""
    registered = _registered_names()
    extra = registered - BATCH1_TOOLS
    assert not extra, f"以下 tool 不在 Batch 1 定义中（{len(extra)} 个）:\n" + "\n".join(sorted(extra))


def test_registered_count_equals_batch1():
    """已注册 tool 总数 == Batch 1 定义数 == 101。"""
    registered = _registered_names()
    assert len(registered) == 101, \
        f"已注册 {len(registered)} 个 tool，预期 101 个"
