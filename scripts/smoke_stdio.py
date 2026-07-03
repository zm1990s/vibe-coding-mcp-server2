"""stdio 冒烟测试脚本。

通过官方 mcp SDK client over stdio 驱动本 server，验证传输层完整握手：
  1. initialize
  2. tools/list  → 断言 tool 数量 == 101，名称集合与 BATCH1_TOOLS 完全匹配
  3. call_tool(scm_list_jobs, {})  → 打印返回，证明请求经过传输层抵达 SCM

运行方式：
  python scripts/smoke_stdio.py

需要有效的 SCM_CLIENT_ID / SCM_CLIENT_SECRET / SCM_TSG_ID 环境变量。
"""
import asyncio
import json
import os
import sys

# 确保 src/ 在路径中
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent.parent / "src"))

from mcp.client.stdio import stdio_client, StdioServerParameters
from mcp import ClientSession

# Batch 1 全量 tool 名（101 个），与 test_batch1_completeness.py 保持一致
BATCH1_TOOLS = {
    "scm_list_addresses","scm_create_address","scm_get_address","scm_update_address","scm_delete_address",
    "scm_list_address_groups","scm_create_address_group","scm_get_address_group","scm_update_address_group","scm_delete_address_group",
    "scm_list_services","scm_create_service","scm_get_service","scm_update_service","scm_delete_service",
    "scm_list_service_groups","scm_create_service_group","scm_get_service_group","scm_update_service_group","scm_delete_service_group",
    "scm_list_tags","scm_create_tag","scm_get_tag","scm_update_tag","scm_delete_tag",
    "scm_list_app_groups","scm_create_app_group","scm_get_app_group","scm_update_app_group","scm_delete_app_group",
    "scm_list_external_dynamic_lists","scm_create_external_dynamic_list","scm_get_external_dynamic_list",
    "scm_update_external_dynamic_list","scm_delete_external_dynamic_list",
    "scm_list_security_rules","scm_create_security_rule","scm_get_security_rule","scm_update_security_rule",
    "scm_delete_security_rule","scm_move_security_rule",
    "scm_list_decryption_rules","scm_create_decryption_rule","scm_get_decryption_rule","scm_update_decryption_rule",
    "scm_delete_decryption_rule","scm_move_decryption_rule",
    "scm_list_app_override_rules","scm_create_app_override_rule","scm_get_app_override_rule","scm_update_app_override_rule",
    "scm_delete_app_override_rule","scm_move_app_override_rule",
    "scm_list_dos_protection_rules","scm_create_dos_protection_rule","scm_get_dos_protection_rule",
    "scm_update_dos_protection_rule","scm_delete_dos_protection_rule",
    "scm_list_anti_spyware_profiles","scm_get_anti_spyware_profile",
    "scm_list_dns_security_profiles","scm_get_dns_security_profile",
    "scm_list_vulnerability_protection_profiles","scm_get_vulnerability_protection_profile",
    "scm_list_wildfire_av_profiles","scm_get_wildfire_av_profile",
    "scm_list_file_blocking_profiles","scm_get_file_blocking_profile",
    "scm_list_dos_protection_profiles","scm_get_dos_protection_profile",
    "scm_list_decryption_profiles","scm_get_decryption_profile",
    "scm_list_profile_groups","scm_get_profile_group",
    "scm_list_url_categories","scm_get_url_category",
    "scm_list_url_filtering_categories",
    "scm_list_url_access_profiles","scm_get_url_access_profile",
    "scm_list_http_header_profiles","scm_get_http_header_profile",
    "scm_list_jobs","scm_get_job","scm_list_config_versions","scm_get_config_version",
    "scm_get_running_config_version","scm_push_candidate_config","scm_delete_candidate_config","scm_load_config_version",
    "scm_list_service_accounts","scm_create_service_account","scm_get_service_account","scm_update_service_account",
    "scm_delete_service_account","scm_reset_service_account",
    "scm_list_roles","scm_get_role",
    "scm_list_access_policies","scm_create_access_policy","scm_get_access_policy","scm_delete_access_policy",
}

PASS = "\033[32mPASS\033[0m"
FAIL = "\033[31mFAIL\033[0m"


def _check(label: str, condition: bool, detail: str = "") -> bool:
    status = PASS if condition else FAIL
    print(f"  [{status}] {label}" + (f"\n         {detail}" if detail else ""))
    return condition


async def run_smoke():
    print("SCM MCP Server — stdio 冒烟测试")
    print("=" * 50)

    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "scm_mcp_server"],
        env={
            **os.environ,
            "SCM_CLIENT_ID":     os.environ["SCM_CLIENT_ID"],
            "SCM_CLIENT_SECRET": os.environ["SCM_CLIENT_SECRET"],
            "SCM_TSG_ID":        os.environ["SCM_TSG_ID"],
        },
    )

    all_pass = True

    async with stdio_client(params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:

            # ── Step 1: initialize ───────────────────────────────────
            print("\n[1] initialize")
            init_result = await session.initialize()
            ok = _check(
                "server 名称 = scm-mcp-server",
                init_result.serverInfo.name == "scm-mcp-server",
                f"实际: {init_result.serverInfo.name}",
            )
            all_pass = all_pass and ok

            # ── Step 2: tools/list ───────────────────────────────────
            print("\n[2] tools/list")
            list_result = await session.list_tools()
            registered = {t.name for t in list_result.tools}
            count = len(registered)

            ok1 = _check(f"tool 数量 == 101（实际 {count}）", count == 101)
            missing = BATCH1_TOOLS - registered
            extra   = registered - BATCH1_TOOLS
            ok2 = _check(
                "名称集合与 BATCH1_TOOLS 完全匹配",
                not missing and not extra,
                (f"缺少: {sorted(missing)}" if missing else "") +
                (f"\n         多余: {sorted(extra)}" if extra else ""),
            )
            all_pass = all_pass and ok1 and ok2

            # ── Step 3: call_tool(scm_list_jobs) ─────────────────────
            print("\n[3] call_tool(scm_list_jobs, {})")
            call_result = await session.call_tool("scm_list_jobs", {})
            raw_text = call_result.content[0].text if call_result.content else ""
            try:
                body = json.loads(raw_text)
                is_json = True
            except Exception:
                body = {}
                is_json = False

            ok3 = _check("返回内容可解析为 JSON", is_json, f"raw: {raw_text[:120]}")
            has_no_transport_error = "error" not in body or body.get("status_code", 0) < 500
            ok4 = _check(
                "无传输层 5xx 错误（SCM API 错误可接受）",
                has_no_transport_error,
                f"body: {json.dumps(body, ensure_ascii=False)[:200]}",
            )
            all_pass = all_pass and ok3 and ok4

            print(f"\n  返回内容：{json.dumps(body, ensure_ascii=False, indent=2)[:400]}")

    print("\n" + "=" * 50)
    print(f"冒烟结果：{'ALL PASS ✓' if all_pass else 'FAILED ✗'}")
    return all_pass


if __name__ == "__main__":
    # 检查必填凭据
    for var in ("SCM_CLIENT_ID", "SCM_CLIENT_SECRET", "SCM_TSG_ID"):
        if not os.environ.get(var):
            print(f"错误：缺少环境变量 {var}")
            sys.exit(1)

    ok = asyncio.run(run_smoke())
    sys.exit(0 if ok else 1)
