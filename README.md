# SCM MCP Server

将 Palo Alto Networks Strata Cloud Manager（SCM）REST API 封装为 MCP tools，供 Claude CLI、Cursor 及其他兼容 MCP 的 AI 客户端使用。

当前实现：**Batch 1 MVP，101 个 tool**，覆盖对象管理、安全规则、安全配置文件、运维操作、IAM 五大域。

---

## 前置条件

- Python 3.11 或更高版本
- 具备 API 访问权限的 Palo Alto Networks SCM 租户
- OAuth2 客户端凭据（client ID + client secret + TSG ID）

---

## 安装

```bash
git clone <本仓库地址>
cd vibe-coding-mcp-server2
pip install -e .
```

---

## 配置

复制示例环境变量文件并填写凭据：

```bash
cp .env.example .env
```

编辑 `.env`：

```env
SCM_CLIENT_ID=your-service-account@<tsg_id>.iam.panserviceaccount.com
SCM_CLIENT_SECRET=your-client-secret
SCM_TSG_ID=your-tsg-id
SCM_BASE_URL=https://api.strata.paloaltonetworks.com
```

`SCM_BASE_URL` 为可选项，默认值为 `https://api.strata.paloaltonetworks.com`。

---

## 连通性自检

安装并配置好 `.env` 后，运行以下命令验证凭据和网络连通：

```bash
python -m scm_mcp_server.check
```

**预期输出：**
```
【步骤 1】获取 OAuth2 access token ...
  ✓ 令牌获取成功，长度 XXXX 字符
【步骤 2】GET /config/operations/v1/jobs ...
  HTTP 200
  ✓ 响应键：['data', 'total', 'limit', 'offset']

连通性自检通过。
```

若返回错误，检查 `SCM_CLIENT_ID` / `SCM_CLIENT_SECRET` / `SCM_TSG_ID` 是否正确。

---

## 启动服务

```bash
python -m scm_mcp_server
```

或使用 MCP CLI（开发/调试模式）：

```bash
mcp dev src/scm_mcp_server/server.py
```

---

## 在 Claude CLI 中注册

```bash
claude mcp add scm-server -- python -m scm_mcp_server
```

若需通过命令行传入凭据（不使用 `.env` 文件）：

```bash
claude mcp add scm-server \
  -e SCM_CLIENT_ID=your-client-id \
  -e SCM_CLIENT_SECRET=your-client-secret \
  -e SCM_TSG_ID=your-tsg-id \
  -- python -m scm_mcp_server
```

验证注册：

```bash
claude mcp list
```

---

## 在 Cursor IDE 中注册

在项目根目录创建或编辑 `.cursor/mcp.json`（全局注册使用 `~/.cursor/mcp.json`）：

```json
{
  "mcpServers": {
    "scm-server": {
      "command": "python",
      "args": ["-m", "scm_mcp_server"],
      "env": {
        "SCM_CLIENT_ID": "your-client-id",
        "SCM_CLIENT_SECRET": "your-client-secret",
        "SCM_TSG_ID": "your-tsg-id",
        "SCM_BASE_URL": "https://api.strata.paloaltonetworks.com"
      }
    }
  }
}
```

保存后重启 Cursor。

---

## 可用 Tool 列表（Batch 1 MVP — 101 个）

### 对象管理（`/config/objects/v1`）

| Tool | 说明 | 类型 |
|------|------|------|
| `scm_list_addresses` | 列出地址对象 | 只读 |
| `scm_get_address` | 按 ID 获取地址对象 | 只读 |
| `scm_create_address` | 创建地址对象 | ⚠️ 写 |
| `scm_update_address` | 更新地址对象 | ⚠️ 写 |
| `scm_delete_address` | 删除地址对象 | ⚠️ 写 |
| `scm_list_address_groups` | 列出地址组 | 只读 |
| `scm_get_address_group` | 按 ID 获取地址组 | 只读 |
| `scm_create_address_group` | 创建地址组 | ⚠️ 写 |
| `scm_update_address_group` | 更新地址组 | ⚠️ 写 |
| `scm_delete_address_group` | 删除地址组 | ⚠️ 写 |
| `scm_list_services` | 列出服务对象 | 只读 |
| `scm_get_service` | 按 ID 获取服务对象 | 只读 |
| `scm_create_service` | 创建服务对象 | ⚠️ 写 |
| `scm_update_service` | 更新服务对象 | ⚠️ 写 |
| `scm_delete_service` | 删除服务对象 | ⚠️ 写 |
| `scm_list_service_groups` | 列出服务组 | 只读 |
| `scm_get_service_group` | 按 ID 获取服务组 | 只读 |
| `scm_create_service_group` | 创建服务组 | ⚠️ 写 |
| `scm_update_service_group` | 更新服务组 | ⚠️ 写 |
| `scm_delete_service_group` | 删除服务组 | ⚠️ 写 |
| `scm_list_tags` | 列出标签 | 只读 |
| `scm_get_tag` | 按 ID 获取标签 | 只读 |
| `scm_create_tag` | 创建标签 | ⚠️ 写 |
| `scm_update_tag` | 更新标签 | ⚠️ 写 |
| `scm_delete_tag` | 删除标签 | ⚠️ 写 |
| `scm_list_app_groups` | 列出应用组 | 只读 |
| `scm_get_app_group` | 按 ID 获取应用组 | 只读 |
| `scm_create_app_group` | 创建应用组 | ⚠️ 写 |
| `scm_update_app_group` | 更新应用组 | ⚠️ 写 |
| `scm_delete_app_group` | 删除应用组 | ⚠️ 写 |
| `scm_list_external_dynamic_lists` | 列出外部动态列表 | 只读 |
| `scm_get_external_dynamic_list` | 按 ID 获取外部动态列表 | 只读 |
| `scm_create_external_dynamic_list` | 创建外部动态列表 | ⚠️ 写 |
| `scm_update_external_dynamic_list` | 更新外部动态列表 | ⚠️ 写 |
| `scm_delete_external_dynamic_list` | 删除外部动态列表 | ⚠️ 写 |

### 安全规则（`/config/security/v1`）

| Tool | 说明 | 类型 |
|------|------|------|
| `scm_list_security_rules` | 列出安全规则 | 只读 |
| `scm_get_security_rule` | 按 ID 获取安全规则 | 只读 |
| `scm_create_security_rule` | 创建安全规则 | ⚠️ 写 |
| `scm_update_security_rule` | 更新安全规则 | ⚠️ 写 |
| `scm_delete_security_rule` | 删除安全规则 | ⚠️ 写 |
| `scm_move_security_rule` | 移动安全规则位置 | ⚠️ 写 |
| `scm_list_decryption_rules` | 列出解密规则 | 只读 |
| `scm_get_decryption_rule` | 按 ID 获取解密规则 | 只读 |
| `scm_create_decryption_rule` | 创建解密规则 | ⚠️ 写 |
| `scm_update_decryption_rule` | 更新解密规则 | ⚠️ 写 |
| `scm_delete_decryption_rule` | 删除解密规则 | ⚠️ 写 |
| `scm_move_decryption_rule` | 移动解密规则位置 | ⚠️ 写 |
| `scm_list_app_override_rules` | 列出应用覆盖规则 | 只读 |
| `scm_get_app_override_rule` | 按 ID 获取应用覆盖规则 | 只读 |
| `scm_create_app_override_rule` | 创建应用覆盖规则 | ⚠️ 写 |
| `scm_update_app_override_rule` | 更新应用覆盖规则 | ⚠️ 写 |
| `scm_delete_app_override_rule` | 删除应用覆盖规则 | ⚠️ 写 |
| `scm_move_app_override_rule` | 移动应用覆盖规则位置 | ⚠️ 写 |
| `scm_list_dos_protection_rules` | 列出 DoS 防护规则 | 只读 |
| `scm_get_dos_protection_rule` | 按 ID 获取 DoS 防护规则 | 只读 |
| `scm_create_dos_protection_rule` | 创建 DoS 防护规则 | ⚠️ 写 |
| `scm_update_dos_protection_rule` | 更新 DoS 防护规则 | ⚠️ 写 |
| `scm_delete_dos_protection_rule` | 删除 DoS 防护规则 | ⚠️ 写 |

### 安全配置文件（`/config/security/v1`，只读）

| Tool | 说明 |
|------|------|
| `scm_list_anti_spyware_profiles` / `scm_get_anti_spyware_profile` | 反间谍软件配置文件 |
| `scm_list_dns_security_profiles` / `scm_get_dns_security_profile` | DNS 安全配置文件 |
| `scm_list_vulnerability_protection_profiles` / `scm_get_vulnerability_protection_profile` | 漏洞防护配置文件 |
| `scm_list_wildfire_av_profiles` / `scm_get_wildfire_av_profile` | WildFire 防病毒配置文件 |
| `scm_list_file_blocking_profiles` / `scm_get_file_blocking_profile` | 文件阻断配置文件 |
| `scm_list_dos_protection_profiles` / `scm_get_dos_protection_profile` | DoS 防护配置文件 |
| `scm_list_decryption_profiles` / `scm_get_decryption_profile` | 解密配置文件 |
| `scm_list_profile_groups` / `scm_get_profile_group` | 配置文件组 |
| `scm_list_url_categories` / `scm_get_url_category` | 自定义 URL 分类 |
| `scm_list_url_filtering_categories` | URL 过滤分类（仅 list） |
| `scm_list_url_access_profiles` / `scm_get_url_access_profile` | URL 访问配置文件 |
| `scm_list_http_header_profiles` / `scm_get_http_header_profile` | HTTP 头配置文件 |

### 运维操作（`/config/operations/v1`）

| Tool | 说明 | 类型 |
|------|------|------|
| `scm_list_jobs` | 列出异步任务 | 只读 |
| `scm_get_job` | 按 ID 获取任务状态 | 只读 |
| `scm_list_config_versions` | 列出已提交配置版本 | 只读 |
| `scm_get_config_version` | 按版本号获取配置 | 只读 |
| `scm_get_running_config_version` | 获取当前运行中配置版本 | 只读 |
| `scm_push_candidate_config` | 将候选配置推送到设备 | ⚠️ 高风险写 |
| `scm_load_config_version` | 将指定版本加载为候选配置 | ⚠️ 写 |
| `scm_delete_candidate_config` | 删除当前候选配置 | ⚠️ 写 |

### IAM（服务账号 / 角色 / 访问策略）

| Tool | 说明 | 类型 |
|------|------|------|
| `scm_list_service_accounts` | 列出服务账号 | 只读 |
| `scm_get_service_account` | 按 ID 获取服务账号 | 只读 |
| `scm_create_service_account` | 创建服务账号 | ⚠️ 写 |
| `scm_update_service_account` | 更新服务账号 | ⚠️ 写 |
| `scm_delete_service_account` | 删除服务账号 | ⚠️ 写 |
| `scm_reset_service_account` | 重置服务账号凭据 | ⚠️ 写 |
| `scm_list_roles` | 列出角色 | 只读 |
| `scm_get_role` | 按名称获取角色 | 只读 |
| `scm_list_access_policies` | 列出访问策略 | 只读 |
| `scm_get_access_policy` | 按 ID 获取访问策略 | 只读 |
| `scm_create_access_policy` | 创建访问策略 | ⚠️ 写 |
| `scm_delete_access_policy` | 删除访问策略 | ⚠️ 写 |

---

## 故障排查

**401 未授权**
- 检查 `SCM_CLIENT_ID` 和 `SCM_CLIENT_SECRET` 是否正确。
- 确认 `SCM_TSG_ID` 与您的租户匹配。
- 确保服务账号在 SCM 中已分配所需的 API 权限。

**403 禁止访问**
- 当前认证主体对所请求资源没有权限。
- 在 SCM IAM 中检查角色分配。

**Tool 返回 `{"error": "...", "status_code": 404}`**
- 指定的资源 ID 在该 folder/scope 下不存在。
- 检查 `folder`、`snippet` 或 `device` 范围是否正确。

**`mcp add` 后 Claude CLI 中看不到任何 tool**
- 手动运行 `python -m scm_mcp_server`，检查是否有 import 报错。
- 确保 `python` 指向已安装 `mcp` 包的虚拟环境。
- 运行 `python -m scm_mcp_server.check` 确认连通性。
