"""同步 REST 客户端，封装 httpx，注入 Bearer 认证头。

接口：
    request(method, full_path, *, params=None, json=None) -> (status_code, body)

设计原则（来自 CLAUDE.md）：
- full_path 为相对路径，函数内拼接 config.BASE_URL
- 返回 (int, dict)，不抛出非 2xx 异常，由调用方决定如何处理
- 收到 401 时自动刷新令牌并重试一次
- 所有 tool 文件必须经由本模块发起请求，禁止直接使用 httpx
"""

import httpx

from scm_mcp_server import auth, config


def request(
    method: str,
    full_path: str,
    *,
    params: dict | None = None,
    json: dict | None = None,
) -> tuple[int, dict]:
    """发起 SCM REST 请求。

    Args:
        method:     HTTP 方法，如 "GET"、"POST"。
        full_path:  相对于 BASE_URL 的路径，如 "/config/objects/v1/addresses"。
        params:     URL 查询参数。
        json:       请求体（自动序列化为 JSON）。

    Returns:
        (status_code, body_dict)  ——  body_dict 在非 JSON 响应时为 {"_raw": text}。
    """
    url = config.BASE_URL.rstrip("/") + full_path
    status, body = _do_request(method, url, params=params, json=json)

    if status == 401:
        # 令牌失效：刷新后重试一次
        auth.invalidate()
        status, body = _do_request(method, url, params=params, json=json)

    return status, body


def _do_request(
    method: str,
    url: str,
    *,
    params: dict | None,
    json: dict | None,
) -> tuple[int, dict]:
    headers = auth.bearer_headers()
    with httpx.Client(timeout=30) as client:
        response = client.request(
            method,
            url,
            params=params,
            json=json,
            headers=headers,
        )
    try:
        body: dict = response.json()
    except Exception:
        body = {"_raw": response.text}
    return response.status_code, body
