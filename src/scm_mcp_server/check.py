"""连通性自检脚本。

执行两步验证：
  1. 获取 OAuth2 access token
  2. GET /config/operations/v1/jobs（规范：config/sase/operations/config-operations-march.yaml）

退出码：
  0 — 两步均成功
  1 — 任一步失败

用法：
  python -m scm_mcp_server.check
"""

import sys
import json

from scm_mcp_server import auth, rest_client


def main() -> None:
    # 步骤 1：获取令牌
    print("【步骤 1】获取 OAuth2 access token ...", flush=True)
    try:
        token = auth.get_token()
        print(f"  ✓ 令牌获取成功，长度 {len(token)} 字符")
    except Exception as exc:
        print(f"  ✗ 令牌获取失败：{exc}", file=sys.stderr)
        sys.exit(1)

    # 步骤 2：调用 GET /config/operations/v1/jobs
    # 规范：config/sase/operations/config-operations-march.yaml  GET /jobs
    print("【步骤 2】GET /config/operations/v1/jobs ...", flush=True)
    try:
        status, body = rest_client.request(
            "GET",
            "/config/operations/v1/jobs",
            params={"limit": 1},
        )
        print(f"  HTTP {status}")
        if status == 200:
            print(f"  ✓ 响应键：{list(body.keys())}")
        else:
            print(f"  ✗ 非预期状态码，响应体：{json.dumps(body, ensure_ascii=False)[:200]}")
            sys.exit(1)
    except Exception as exc:
        print(f"  ✗ 请求失败：{exc}", file=sys.stderr)
        sys.exit(1)

    print("\n连通性自检通过。")
    sys.exit(0)


if __name__ == "__main__":
    main()
