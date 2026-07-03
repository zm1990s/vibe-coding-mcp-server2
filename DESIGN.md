# DESIGN.md — L2 设计文档

## 1. 认证流程

**规范：** `../pan.dev/openapi-specs/scm/auth/AuthService.yaml`  
**端点：** `POST {SCM_BASE_URL}/auth/v1/oauth2/access_token`  
**说明：** 仅供 `auth.py` 内部使用，不暴露为 MCP tool。

### 请求（表单编码）

| 字段 | 值 |
|------|----|
| `grant_type` | `client_credentials` |
| `client_id` | `$SCM_CLIENT_ID` |
| `client_secret` | `$SCM_CLIENT_SECRET` |
| `scope` | `tsg_id:{SCM_TSG_ID}` |

### 响应

```json
{
  "access_token": "...",
  "token_type": "Bearer",
  "expires_in": 899
}
```

### 令牌缓存（`auth.py`）

- 单例 `TokenCache`，存储 token 和 `expires_at` 时间戳
- `get_token()` 若 `expires_at - now > 60s` 则返回缓存令牌
- 任意 API 调用收到 401 时：强制过期缓存并再调用一次 `get_token()`

---

## 2. 公共查询参数

以下参数出现在所有 LIST 端点（来源于 objects 规范的 `components/parameters`）：

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `folder` | string | 否* | — | 配置文件夹范围 |
| `snippet` | string | 否* | — | 配置片段范围 |
| `device` | string | 否* | — | 设备范围 |
| `name` | string | 否 | — | 按名称过滤 |
| `limit` | integer | 否 | 200 | 最大返回条数 |
| `offset` | integer | 否 | 0 | 分页偏移量 |

*`folder`、`snippet`、`device` 三者通常需要填写其中一个。

---

## 3. Tool ↔ REST 端点映射表

**规则：**
- 每个 `(path, method)` 对应一个 tool，命名为 `scm_{动词}_{资源}`
- ⚠️ 写操作 = POST / PUT / PATCH / DELETE
- `POST …:move` 单独命名为 `scm_move_{资源}`
- Auth 端点（`/auth/v1/oauth2/*`）不暴露，由 `auth.py` 内部处理
- 具体 schema 字段以对应 YAML 文件为唯一来源，本表不展开

---

### Batch 1 — MVP（101 个 tool）

#### 3.1 Objects — `config/sase/objects/objects-june.yaml`
**Base URL：** `https://api.strata.paloaltonetworks.com/config/objects/v1`

##### 地址（Addresses）

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_addresses` | GET | `/addresses` | 只读 |
| `scm_create_address` | POST | `/addresses` | ⚠️ 写操作 |
| `scm_get_address` | GET | `/addresses/{id}` | 只读 |
| `scm_update_address` | PUT | `/addresses/{id}` | ⚠️ 写操作 |
| `scm_delete_address` | DELETE | `/addresses/{id}` | ⚠️ 写操作 |

##### 地址组（Address Groups）

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_address_groups` | GET | `/address-groups` | 只读 |
| `scm_create_address_group` | POST | `/address-groups` | ⚠️ 写操作 |
| `scm_get_address_group` | GET | `/address-groups/{id}` | 只读 |
| `scm_update_address_group` | PUT | `/address-groups/{id}` | ⚠️ 写操作 |
| `scm_delete_address_group` | DELETE | `/address-groups/{id}` | ⚠️ 写操作 |

##### 服务（Services）

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_services` | GET | `/services` | 只读 |
| `scm_create_service` | POST | `/services` | ⚠️ 写操作 |
| `scm_get_service` | GET | `/services/{id}` | 只读 |
| `scm_update_service` | PUT | `/services/{id}` | ⚠️ 写操作 |
| `scm_delete_service` | DELETE | `/services/{id}` | ⚠️ 写操作 |

##### 服务组（Service Groups）

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_service_groups` | GET | `/service-groups` | 只读 |
| `scm_create_service_group` | POST | `/service-groups` | ⚠️ 写操作 |
| `scm_get_service_group` | GET | `/service-groups/{id}` | 只读 |
| `scm_update_service_group` | PUT | `/service-groups/{id}` | ⚠️ 写操作 |
| `scm_delete_service_group` | DELETE | `/service-groups/{id}` | ⚠️ 写操作 |

##### 标签（Tags）

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_tags` | GET | `/tags` | 只读 |
| `scm_create_tag` | POST | `/tags` | ⚠️ 写操作 |
| `scm_get_tag` | GET | `/tags/{id}` | 只读 |
| `scm_update_tag` | PUT | `/tags/{id}` | ⚠️ 写操作 |
| `scm_delete_tag` | DELETE | `/tags/{id}` | ⚠️ 写操作 |

##### 应用组（Application Groups）

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_app_groups` | GET | `/application-groups` | 只读 |
| `scm_create_app_group` | POST | `/application-groups` | ⚠️ 写操作 |
| `scm_get_app_group` | GET | `/application-groups/{id}` | 只读 |
| `scm_update_app_group` | PUT | `/application-groups/{id}` | ⚠️ 写操作 |
| `scm_delete_app_group` | DELETE | `/application-groups/{id}` | ⚠️ 写操作 |

##### 外部动态列表（External Dynamic Lists）

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_external_dynamic_lists` | GET | `/external-dynamic-lists` | 只读 |
| `scm_create_external_dynamic_list` | POST | `/external-dynamic-lists` | ⚠️ 写操作 |
| `scm_get_external_dynamic_list` | GET | `/external-dynamic-lists/{id}` | 只读 |
| `scm_update_external_dynamic_list` | PUT | `/external-dynamic-lists/{id}` | ⚠️ 写操作 |
| `scm_delete_external_dynamic_list` | DELETE | `/external-dynamic-lists/{id}` | ⚠️ 写操作 |

**Objects Batch 1 小计：35 个**

---

#### 3.2 Security Rules — `config/sase/security/security-services-R2-2026.yaml`
**Base URL：** `https://api.strata.paloaltonetworks.com/config/security/v1`

##### 安全规则（Security Rules）

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_security_rules` | GET | `/security-rules` | 只读 |
| `scm_create_security_rule` | POST | `/security-rules` | ⚠️ 写操作 |
| `scm_get_security_rule` | GET | `/security-rules/{id}` | 只读 |
| `scm_update_security_rule` | PUT | `/security-rules/{id}` | ⚠️ 写操作 |
| `scm_delete_security_rule` | DELETE | `/security-rules/{id}` | ⚠️ 写操作 |
| `scm_move_security_rule` | POST | `/security-rules/{id}:move` | ⚠️ 写操作 |

##### 解密规则（Decryption Rules）

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_decryption_rules` | GET | `/decryption-rules` | 只读 |
| `scm_create_decryption_rule` | POST | `/decryption-rules` | ⚠️ 写操作 |
| `scm_get_decryption_rule` | GET | `/decryption-rules/{id}` | 只读 |
| `scm_update_decryption_rule` | PUT | `/decryption-rules/{id}` | ⚠️ 写操作 |
| `scm_delete_decryption_rule` | DELETE | `/decryption-rules/{id}` | ⚠️ 写操作 |
| `scm_move_decryption_rule` | POST | `/decryption-rules/{id}:move` | ⚠️ 写操作 |

##### 应用覆盖规则（Application Override Rules）

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_app_override_rules` | GET | `/app-override-rules` | 只读 |
| `scm_create_app_override_rule` | POST | `/app-override-rules` | ⚠️ 写操作 |
| `scm_get_app_override_rule` | GET | `/app-override-rules/{id}` | 只读 |
| `scm_update_app_override_rule` | PUT | `/app-override-rules/{id}` | ⚠️ 写操作 |
| `scm_delete_app_override_rule` | DELETE | `/app-override-rules/{id}` | ⚠️ 写操作 |
| `scm_move_app_override_rule` | POST | `/app-override-rules/{id}:move` | ⚠️ 写操作 |

##### DoS 防护规则（DoS Protection Rules）

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_dos_protection_rules` | GET | `/dos-protection-rules` | 只读 |
| `scm_create_dos_protection_rule` | POST | `/dos-protection-rules` | ⚠️ 写操作 |
| `scm_get_dos_protection_rule` | GET | `/dos-protection-rules/{id}` | 只读 |
| `scm_update_dos_protection_rule` | PUT | `/dos-protection-rules/{id}` | ⚠️ 写操作 |
| `scm_delete_dos_protection_rule` | DELETE | `/dos-protection-rules/{id}` | ⚠️ 写操作 |

> 注：规范中 `/dos-protection-rules` 无 `:move` 端点，因此无 `scm_move_dos_protection_rule`。

**Security Rules Batch 1 小计：23 个**

---

#### 3.3 Security Profiles 只读 — `config/sase/security/security-services-R2-2026.yaml`

##### 反间谍软件配置文件（Anti-Spyware Profiles）

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_anti_spyware_profiles` | GET | `/anti-spyware-profiles` | 只读 |
| `scm_get_anti_spyware_profile` | GET | `/anti-spyware-profiles/{id}` | 只读 |

##### DNS 安全配置文件（DNS Security Profiles）

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_dns_security_profiles` | GET | `/dns-security-profiles` | 只读 |
| `scm_get_dns_security_profile` | GET | `/dns-security-profiles/{id}` | 只读 |

##### 漏洞防护配置文件（Vulnerability Protection Profiles）

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_vulnerability_protection_profiles` | GET | `/vulnerability-protection-profiles` | 只读 |
| `scm_get_vulnerability_protection_profile` | GET | `/vulnerability-protection-profiles/{id}` | 只读 |

##### WildFire 防病毒配置文件（WildFire Anti-Virus Profiles）

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_wildfire_av_profiles` | GET | `/wildfire-anti-virus-profiles` | 只读 |
| `scm_get_wildfire_av_profile` | GET | `/wildfire-anti-virus-profiles/{id}` | 只读 |

##### 文件阻断配置文件（File Blocking Profiles）

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_file_blocking_profiles` | GET | `/file-blocking-profiles` | 只读 |
| `scm_get_file_blocking_profile` | GET | `/file-blocking-profiles/{id}` | 只读 |

##### DoS 防护配置文件（DoS Protection Profiles）

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_dos_protection_profiles` | GET | `/dos-protection-profiles` | 只读 |
| `scm_get_dos_protection_profile` | GET | `/dos-protection-profiles/{id}` | 只读 |

##### 解密配置文件（Decryption Profiles）

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_decryption_profiles` | GET | `/decryption-profiles` | 只读 |
| `scm_get_decryption_profile` | GET | `/decryption-profiles/{id}` | 只读 |

##### 配置文件组（Profile Groups）

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_profile_groups` | GET | `/profile-groups` | 只读 |
| `scm_get_profile_group` | GET | `/profile-groups/{id}` | 只读 |

##### 自定义 URL 分类（URL Categories）

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_url_categories` | GET | `/url-categories` | 只读 |
| `scm_get_url_category` | GET | `/url-categories/{id}` | 只读 |

##### URL 过滤分类（URL Filtering Categories）

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_url_filtering_categories` | GET | `/url-filtering-categories` | 只读 |

> 注：规范中该端点仅有 `GET /url-filtering-categories`，无 `{id}` 路由，只提供 1 个 tool。

##### URL 访问配置文件（URL Access Profiles）

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_url_access_profiles` | GET | `/url-access-profiles` | 只读 |
| `scm_get_url_access_profile` | GET | `/url-access-profiles/{id}` | 只读 |

##### HTTP 头配置文件（HTTP Header Profiles）

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_http_header_profiles` | GET | `/http-header-profiles` | 只读 |
| `scm_get_http_header_profile` | GET | `/http-header-profiles/{id}` | 只读 |

**Security Profiles 只读 Batch 1 小计：23 个**

---

#### 3.4 Operations — `config/sase/operations/config-operations-march.yaml`
**Base URL：** `https://api.strata.paloaltonetworks.com/config/operations/v1`

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_jobs` | GET | `/jobs` | 只读 |
| `scm_get_job` | GET | `/jobs/{id}` | 只读 |
| `scm_list_config_versions` | GET | `/config-versions` | 只读 |
| `scm_get_config_version` | GET | `/config-versions/{version}` | 只读 |
| `scm_get_running_config_version` | GET | `/config-versions/running` | 只读 |
| `scm_push_candidate_config` | POST | `/config-versions/candidate:push` | ⚠️ 写操作 |
| `scm_delete_candidate_config` | DELETE | `/config-versions/candidate` | ⚠️ 写操作 |
| `scm_load_config_version` | POST | `/config-versions:load` | ⚠️ 写操作 |

**Operations Batch 1 小计：8 个**

---

#### 3.5 IAM — `iam/ServiceAccounts.yaml` + `iam/Roles.yaml` + `iam/AccessPolicies.yaml`
**Base URL：** `https://api.sase.paloaltonetworks.com`

##### 服务账号（Service Accounts） — `iam/ServiceAccounts.yaml`

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_service_accounts` | GET | `/iam/v1/service_accounts` | 只读 |
| `scm_create_service_account` | POST | `/iam/v1/service_accounts` | ⚠️ 写操作 |
| `scm_get_service_account` | GET | `/iam/v1/service_accounts/{id}` | 只读 |
| `scm_update_service_account` | PUT | `/iam/v1/service_accounts/{id}` | ⚠️ 写操作 |
| `scm_delete_service_account` | DELETE | `/iam/v1/service_accounts/{id}` | ⚠️ 写操作 |
| `scm_reset_service_account` | POST | `/iam/v1/service_accounts/{id}/operations/reset` | ⚠️ 写操作 |

##### 角色（Roles） — `iam/Roles.yaml`

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_roles` | GET | `/iam/v1/roles` | 只读 |
| `scm_get_role` | GET | `/iam/v1/roles/{name}` | 只读 |

##### 访问策略（Access Policies） — `iam/AccessPolicies.yaml`

| Tool 名 | 方法 | 路径 | 类型 |
|---------|------|------|------|
| `scm_list_access_policies` | GET | `/iam/v1/access_policies` | 只读 |
| `scm_create_access_policy` | POST | `/iam/v1/access_policies` | ⚠️ 写操作 |
| `scm_get_access_policy` | GET | `/iam/v1/access_policies/{id}` | 只读 |
| `scm_delete_access_policy` | DELETE | `/iam/v1/access_policies/{id}` | ⚠️ 写操作 |

**IAM Batch 1 小计：12 个**

---

### Batch 1 合计：**101 个 tool**

| 模块 | 小计 |
|------|------|
| Objects（7 资源类） | 35 |
| Security Rules（4 规则类） | 23 |
| Security Profiles 只读（12 配置文件类） | 23 |
| Operations | 8 |
| IAM | 12 |
| **合计** | **101** |

---

### Batch 2 — 扩展（约 107 个 tool）

#### 3.6 剩余 Objects — `config/sase/objects/objects-june.yaml`

| 资源组 | tool 列表 | 类型 | 备注 |
|--------|----------|------|------|
| Applications | list/create/get/update/delete | 读写 | 5 个 |
| Application Filters | list/create/get/update/delete | 读写 | 5 个 |
| Schedules | list/create/get/update/delete | 读写 | 5 个 |
| Regions | list/create/get/update/delete | 读写 | 5 个 |
| HIP Objects | list/create/get/update/delete | 读写 | 5 个 |
| HIP Profiles | list/create/get/update/delete | 读写 | 5 个 |
| Log Forwarding Profiles | list/create/get/update/delete | 读写 | 5 个 |
| HTTP Server Profiles | list/create/get/update/delete | 读写 | 5 个 |
| Syslog Server Profiles | list/create/get/update/delete | 读写 | 5 个 |
| Dynamic User Groups | list/create/get/update/delete | 读写 | 5 个 |
| Auto-Tag Actions | list/create/update(by-path)/delete(by-name) | 读写 | 4 个，规范无 get/{id} |
| Quarantined Devices | list/create/delete | 读写 | 3 个，规范无 get/{id} |
| Advanced Device Objects | list/create/get/update(by-id)/update(by-path)/delete(by-id)/delete(by-name) | 读写 | 7 个，含路径级和批量端点 |
| Device Context Segments | list/create/get/update/delete(by-id)/delete(by-name) | 读写 | 6 个 |

**Objects Batch 2 小计：约 75 个**

#### 3.7 Security Profiles 写操作 — `config/sase/security/security-services-R2-2026.yaml`

Batch 1 中 11 种配置文件类型各补充 create / update / delete 三个写操作 tool：

| 配置文件类型 | 补充 tool | 数量 |
|------------|----------|------|
| Anti-Spyware Profiles | create/update/delete | 3 |
| DNS Security Profiles | create/update/delete | 3 |
| Vulnerability Protection Profiles | create/update/delete | 3 |
| WildFire Anti-Virus Profiles | create/update/delete | 3 |
| File Blocking Profiles | create/update/delete | 3 |
| DoS Protection Profiles | create/update/delete | 3 |
| Decryption Profiles | create/update/delete | 3 |
| Profile Groups | create/update/delete | 3 |
| URL Categories | create/update/delete | 3 |
| URL Access Profiles | create/update/delete | 3 |
| HTTP Header Profiles | create/update/delete | 3 |

**Security Profiles 写操作 Batch 2 小计：33 个**

#### 3.8 其他 Security 端点 — `config/sase/security/security-services-R2-2026.yaml`

| 资源 | tool 列表 | 类型 | 数量 |
|------|----------|------|------|
| Anti-Spyware Signatures | list/create/get/update/delete | 读写 | 5 |
| Vulnerability Protection Signatures | list/create/get/update/delete | 读写 | 5 |
| Data Filtering Profiles | list/create/get/update/delete | 读写 | 5 |
| Data Objects | list/create/get/update/delete | 读写 | 5 |
| SaaS Tenant Restrictions | get/update | 读写 | 2（规范仅 GET + PUT，无 list/{id}） |
| SSL Decryption Settings | get/create/update/delete | 读写 | 4 |
| URL Admin Override | list/create/delete | 读写 | 3（规范无 get/{id}） |

**其他 Security Batch 2 小计：29 个**

---

### Batch 2 合计：**约 107 个 tool**

| 模块 | 小计 |
|------|------|
| 剩余 Objects（14 资源类） | 约 75 |
| Security Profiles 写操作（11 配置文件类） | 33 |
| 其他 Security（7 资源） | 29 |
| **合计** | **约 107** |

---

### 总计

| Batch | tool 数 |
|-------|---------|
| Batch 1 MVP | **101** |
| Batch 2 扩展 | **约 107** |
| **全量合计** | **约 208** |

---

## 4. HTTP 客户端（`rest_client.py`）

```
request(method, full_path, *, params=None, json=None) -> (status_code, body)
  # full_path 为相对于 BASE_URL 的完整路径
  # 注入 Authorization: Bearer {token}（来自 auth.bearer_headers()）
  # 返回 (int, dict)，不抛出非 2xx 异常
  # 收到 401：调用 auth.invalidate()，重试一次
```

所有 tool 文件必须经由 `rest_client.request()` 发起请求，禁止直接使用 `httpx`。

---

## 5. 错误处理

- `rest_client.request()` 不抛非 2xx 异常，调用方通过 `status_code` 判断
- tool 层：`status_code >= 400` 时返回 `{"error": body, "status_code": status_code}`
- HTTP 401：`rest_client` 内部自动刷新令牌并重试一次；若仍为 401，原样返回给 tool 层

---

## 6. 模块依赖图

```
server.py
  └── tools/{objects, security, operations, incidents, tenancy, iam}.py
        └── rest_client.py
              └── auth.py
                    └── config.py
```

各 tool 模块之间禁止互相引用，所有共享状态集中在 `rest_client.py`、`auth.py`、`config.py`。
