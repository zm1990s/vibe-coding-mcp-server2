# CLAUDE.md — L1 工程契约

## 项目身份

**名称：** SCM MCP Server  
**目的：** 将 Palo Alto Networks Strata Cloud Manager（SCM）REST API 封装为 MCP tools，让 AI 智能体可以通过自然语言查询和管理 SCM 资源。  
**仓库根目录：** `/Users/mazhang/AI/vibe-coding-mcp-server2/`  
**OpenAPI 规范：** `../pan.dev/openapi-specs/scm/`（相对于仓库根目录）

---

## 技术栈 — 已锁定，禁止更换

| 组件 | 选型 | 说明 |
|------|------|------|
| 语言 | Python ≥ 3.11 | 异步支持、类型注解 |
| MCP 框架 | `mcp`（官方 Anthropic SDK） | stdio 传输、tool 注册 |
| 传输方式 | **仅 stdio** | Claude CLI / Cursor 集成要求 |
| HTTP 客户端 | `httpx`（异步） | 非阻塞、现代 API |
| 配置加载 | `python-dotenv` | 读取 `.env` 文件 |

**禁止**引入 `requests`、`aiohttp`、`fastapi`、`flask` 或任何替代 MCP 库。  
**禁止**将传输方式改为 SSE 或 HTTP。

---

## 目录约定

```
vibe-coding-mcp-server2/
├── CLAUDE.md
├── DESIGN.md
├── WORKFLOW.md
├── README.md
├── pyproject.toml
├── .env.example
├── docs/
│   └── PRD.md                 # 产品需求文档（目标用户、MVP 边界、验收标准）
├── src/
│   └── scm_mcp_server/        # 包名（python -m scm_mcp_server）
│       ├── __init__.py
│       ├── __main__.py        # 入口：python -m scm_mcp_server
│       ├── config.py          # 读取环境变量，缺必填项时 raise RuntimeError
│       ├── auth.py            # OAuth2 令牌缓存（threading.Lock，提前 60s 刷新）
│       ├── rest_client.py     # request() → (status, body)，注入 bearer，不抛非 2xx
│       ├── server.py          # MCP Server + stdio，list_tools/call_tool
│       ├── check.py           # 连通性自检，exit 0/1
│       └── tools/
│           ├── __init__.py    # call() 分发入口
│           ├── objects.py     # _TBD_ Phase 3：地址、地址组、应用、服务、标签、计划
│           ├── security.py    # _TBD_ Phase 4：安全规则、URL 分类、安全配置文件
│           ├── operations.py  # _TBD_ Phase 5：任务、配置版本、推送
│           ├── incidents.py   # _TBD_ Phase 6：事件搜索与详情
│           ├── tenancy.py     # _TBD_ Phase 6：租户服务组
│           └── iam.py         # _TBD_ Phase 6：服务账号
└── tests/
    ├── __init__.py
    ├── conftest.py
    ├── test_auth.py
    └── test_tools.py
```

---

## Tool 命名规范

所有 MCP tool 使用 `scm_{动词}_{资源}` 蛇形命名：

- `scm_list_addresses`、`scm_get_address`、`scm_create_address`、`scm_update_address`、`scm_delete_address`
- 动词：`list`、`get`、`create`、`update`、`delete`、`search`、`push`、`move`

---

## Schema 来源 — 唯一可信源

> Tool 的入参/出参 schema **必须**来自 `../pan.dev/openapi-specs/scm/` 下的 OpenAPI YAML 文件。  
> **禁止**手写 schema 或凭空猜测字段名。

各 tool 模块与规范文件的对应关系：

| 模块 | 规范文件 |
|------|---------|
| `tools/objects.py` | `config/sase/objects/objects-june.yaml` |
| `tools/security.py` | `config/sase/security/security-services-R2-2026.yaml` |
| `tools/operations.py` | `config/sase/operations/config-operations-march.yaml` |
| `tools/incidents.py` | `config/incidents/Unified_SCM_Incident.yaml` |
| `tools/tenancy.py` | `tenancy/TenantServiceGroup.yaml` |
| `tools/iam.py` | `iam/ServiceAccounts.yaml` |
| `auth.py` | `auth/AuthService.yaml` |

实现任何 tool 之前，必须先打开对应 YAML，逐字复制字段名、类型和 `required` 数组。

---

## 环境变量

| 变量名 | 必填 | 默认值 | 说明 |
|--------|------|--------|------|
| `SCM_CLIENT_ID` | 是 | — | OAuth2 客户端 ID |
| `SCM_CLIENT_SECRET` | 是 | — | OAuth2 客户端密钥 |
| `SCM_TSG_ID` | 是 | — | 租户服务组 ID |
| `SCM_BASE_URL` | 否 | `https://api.strata.paloaltonetworks.com` | SCM API 基址 |

---

## 禁止事项

- 在源代码中硬编码凭据、令牌或基址 URL
- 使用 `requests` 库（只允许 `httpx`）
- 添加 OpenAPI 规范中不存在的端点
- 更改传输方式（只支持 stdio）
- 重新实现本应由 SCM 负责的业务逻辑（如策略评估）
- 缓存或转换 API 响应——必须原样返回 SCM 的 JSON

---

## 必须执行

- 所有 tool 原样返回 SCM 的 JSON 响应，不做转换
- 令牌缓存：在过期前 ≥60 秒刷新 access token
- 收到 401 响应时：使缓存失效并重新获取令牌一次，若仍为 401 则抛出异常
- 所有 HTTP 调用必须经过 `SCMClient`，tool 文件中禁止直接使用 `httpx`
- `SCM_BASE_URL` 只能在 `client.py` 和 `auth.py` 中读取
- 每个 tool 必须有注释注明规范文件和路径，例如：
  ```python
  # 规范：config/sase/objects/objects-june.yaml  GET /addresses
  ```
