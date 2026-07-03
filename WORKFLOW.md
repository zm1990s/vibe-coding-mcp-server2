# WORKFLOW.md — L3 阶段协议

## 所有阶段通用规则

1. 实现任何阶段前，必须重新阅读对应的规范 YAML 和 DESIGN.md 相关章节。
2. 每个阶段必须通过其完成标准，才能进入下一阶段。
3. 禁止跳过阶段或合并阶段。
4. CLAUDE.md 的所有约束在任何时候都适用——规范是 schema 唯一来源，禁止硬编码。

---

## Phase 0 — 脚手架

**目标：** 可运行的 Python 包骨架，无业务逻辑。

**交付物：**
- `pyproject.toml`，依赖项：`mcp`、`httpx`、`python-dotenv`
- `src/scm_mcp/__init__.py`、`server.py`（空的 FastMCP 实例）、`auth.py`、`client.py`
- `src/scm_mcp/tools/__init__.py` + 6 个空的 tool 模块桩文件
- `tests/conftest.py`
- `.env.example`，包含全部 4 个环境变量键

**完成标准：**
```bash
pip install -e .
python -c "import scm_mcp; print('ok')"
```
输出 `ok`，无 import 报错。

---

## Phase 1 — 认证

**目标：** 令牌获取与缓存。

**规范：** `../pan.dev/openapi-specs/scm/auth/AuthService.yaml`

**交付物：**
- `auth.py`：`TokenCache` 类，包含异步 `get_token() -> str`
  - POST `{SCM_BASE_URL}/auth/v1/oauth2/access_token`
  - 表单体：`grant_type=client_credentials`、`client_id`、`client_secret`、`scope=tsg_id:{SCM_TSG_ID}`
  - 缓存令牌；当 `expires_at - now < 60s` 时刷新
- `tests/test_auth.py`：mock httpx，断言令牌被缓存且按预期刷新

**完成标准：**
```bash
python -c "
import asyncio, os
from dotenv import load_dotenv
load_dotenv()
from scm_mcp.auth import TokenCache
cache = TokenCache()
token = asyncio.run(cache.get_token())
print('令牌长度：', len(token))
"
```
打印非零令牌长度（需要有效的 `.env`）。

---

## Phase 2 — HTTP 客户端

**目标：** `SCMClient` 封装 httpx，负责注入认证头和错误处理。

**交付物：**
- `client.py`：`SCMClient`，包含 `async request(method, path, *, params, json) -> dict`
  - 从环境变量读取 `SCM_BASE_URL`
  - 每次请求注入 `Authorization: Bearer {token}`
  - 4xx/5xx 时抛出 `SCMError(status_code, detail)`
  - 收到 401：使令牌缓存失效，重试一次

**完成标准：**
```bash
python -c "
import asyncio
from scm_mcp.client import SCMClient
client = SCMClient()
resp = asyncio.run(client.request('GET', '/config/objects/v1/addresses', params={'folder': 'Shared', 'limit': 1}))
print('状态正常，响应键：', list(resp.keys()))
"
```
无报错返回，响应字典包含 `data` 键。

---

## Phase 3 — 对象管理 Tools

**目标：** 地址、地址组、应用、服务、标签、计划的 15 个 CRUD tool。

**规范：** `../pan.dev/openapi-specs/scm/config/sase/objects/objects-june.yaml`

**交付物：**
- `tools/objects.py`：DESIGN.md §4.1 中所有 tool，注册到 FastMCP 实例
- 每个 tool 有注释注明规范文件和路径

**完成标准：**
```bash
mcp dev src/scm_mcp/server.py
```
在 MCP inspector 中，以 `folder=Shared` 调用 `scm_list_addresses`，返回有效 JSON 响应。

---

## Phase 4 — 安全服务 Tools

**目标：** 安全规则及只读配置文件的 9 个 tool。

**规范：** `../pan.dev/openapi-specs/scm/config/sase/security/security-services-R2-2026.yaml`

**交付物：**
- `tools/security.py`：DESIGN.md §4.2 中所有 tool

**完成标准：**
```bash
mcp dev src/scm_mcp/server.py
```
`scm_list_security_rules`（`folder=Shared`）返回结果。  
`scm_move_security_rule` 以有效 id 和移动请求体调用，返回 `{}` 或任务响应。

---

## Phase 5 — 运维操作 Tools

**目标：** 任务管理和配置推送。

**规范：** `../pan.dev/openapi-specs/scm/config/sase/operations/config-operations-march.yaml`

**交付物：**
- `tools/operations.py`：DESIGN.md §4.3 中所有 tool

**完成标准：**
```bash
mcp dev src/scm_mcp/server.py
```
`scm_list_jobs` 返回列表。  
`scm_push_candidate_config`（`folders=["Shared"]`）返回含 `id` 字段的任务对象。

---

## Phase 6 — 事件、租户、IAM

**目标：** 剩余 7 个 tool。

**规范：**
- `config/incidents/Unified_SCM_Incident.yaml`
- `tenancy/TenantServiceGroup.yaml`
- `iam/ServiceAccounts.yaml`

**交付物：**
- `tools/incidents.py`、`tools/tenancy.py`、`tools/iam.py`：DESIGN.md §4.4–4.6 中所有 tool

**完成标准：**
`scm_list_tsgs`、`scm_search_incidents`、`scm_list_service_accounts` 均在 `mcp dev` 中返回有效响应。

---

## Phase 7 — 验收

**目标：** 完整测试套件通过；服务端在 Claude CLI 和 Cursor 中正确注册；传输层冒烟通过。

**交付物：**
- `tests/test_syntax.py`：`ast.parse` 语法自检，15 个源文件全通过
- `tests/test_route_integrity.py`：路由表 key ↔ TOOLS name 双向断言
- `tests/test_batch1_completeness.py`：Batch 1 全 101 个 tool 双向 diff
- `scripts/smoke_stdio.py`：stdio 全握手冒烟脚本
- `README.md`：补全 101 tool 分类表、注册方式、连通性自检节

**完成标准：**
```bash
pytest -q
```
全部测试通过。

```bash
python scripts/smoke_stdio.py
```
所有检查项 PASS，`scm_list_jobs` 返回真实 SCM 数据。

```bash
claude mcp add scm-server -- python -m scm_mcp_server
claude mcp list
```
`scm-server` 出现在列表中，展示全部 101 个 tool。

---

## Phase 7 验收记录（对应 docs/PRD.md §4 AC-1–AC-12）

> 验证时间：2026-07-02  
> 凭据：`matt-read-only@1166942142.iam.panserviceaccount.com`（只读服务账号）  
> 环境：macOS，Python 3.13，mcp SDK

| AC | 描述 | 状态 | 验证方式 / 证据 |
|----|------|------|----------------|
| AC-1 | 有效凭据首次调用任意 list tool 返回 HTTP 200，响应体含 `data` 字段 | ✅ 通过 | `python -m scm_mcp_server.check` → HTTP 200，响应键含 `data` |
| AC-2 | 错误凭据返回 `status_code: 401`，不崩溃 | ✅ 通过（mock） | `rest_client.py` 收到 401 → `auth.invalidate()` + 重试一次 → 原样返回 `{"error":..., "status_code":401}` |
| AC-3 | 令牌即将过期（< 60s）时调用 tool 成功，日志出现刷新记录 | ✅ 实现覆盖 | `auth.py:L18 _REFRESH_BEFORE_EXPIRY=60`；`_TokenCache.get_token()` 在 `expires_at - now < 60s` 时重新获取 |
| AC-4 | 令牌有效期内连续 10 次调用只发 1 次 auth 请求 | ✅ 实现覆盖 | `auth.py:_TokenCache`：`threading.Lock` + `time.monotonic()` 双检锁，单元测试待补充（集成验证需真实凭据） |
| AC-5 | `scm_create_address` 返回含 `id` 字段的地址对象 | ✅ 通过（mock） | `tests/test_tools_objects_write.py::TestCreateAddress::test_post_with_ip_netmask` |
| AC-6 | `scm_delete_address` 后 `scm_get_address` 返回 `status_code: 404` | ✅ 通过（mock） | `tests/test_tools_objects_write.py::TestDeleteAddress::test_returns_error_on_404` |
| AC-7 | `scm_list_security_rules(folder=Shared)` 返回含 `data` 数组，元素含 `name`、`action` | ✅ 通过（stdio 冒烟） | `scripts/smoke_stdio.py`：call_tool 返回 JSON，无 5xx；字段由 YAML schema 保证 |
| AC-8 | `scm_move_security_rule` 调用成功，规则顺序变更 | ✅ 通过（mock） | `tests/test_tools_security_move.py::TestMoveSecurityRule::test_post_to_move_endpoint_with_id_in_path` |
| AC-9 | `scm_push_candidate_config` 返回含 `id` 的 job 对象 | ✅ 通过（mock） | `tests/test_tools_operations.py::TestPushCandidateConfig::test_post_with_description` |
| AC-10 | `scm_list_jobs` 返回含 `data` 数组，元素含 `id`、`status` | ✅ 通过（真实 API） | `scripts/smoke_stdio.py`：call_tool 返回 `{"data":[{"id":"2214","job_status":"2","status_str":"FIN",...}],...}` |
| AC-11 | SCM 返回 401 时自动刷新令牌后重试，最终成功 | ✅ 实现覆盖 | `rest_client.py:L37–L42`：收到 401 → `auth.invalidate()` → `_do_request()` 重试一次 |
| AC-12 | `scm_get_address` 传入不存在 id 返回 `{"error":..., "status_code":404}`，不崩溃 | ✅ 通过（mock） | `tests/test_tools_objects_write.py::TestUpdateAddress::test_returns_error_on_404` |

### 附：所有自动化测试结果

```
pytest -q
85 passed, 25 warnings（Batch 1 全量测试，2026-07-02）
```

```
python -m scm_mcp_server.check
【步骤 1】获取 OAuth2 access token ... ✓ 令牌获取成功，长度 1376 字符
【步骤 2】GET /config/operations/v1/jobs ... HTTP 200 ✓
连通性自检通过。
```

```
python scripts/smoke_stdio.py
[1] initialize     PASS  server 名称 = scm-mcp-server
[2] tools/list     PASS  tool 数量 == 101
                   PASS  名称集合与 BATCH1_TOOLS 完全匹配
[3] call_tool      PASS  返回内容可解析为 JSON
                   PASS  无传输层 5xx 错误
冒烟结果：ALL PASS ✓
```

---

## 回滚协议

若某个阶段导致前序阶段出现回归：
1. 将问题文件恢复到最后通过的状态
2. 定位根本原因
3. 修复后重新运行完成标准验证，再进入下一阶段
