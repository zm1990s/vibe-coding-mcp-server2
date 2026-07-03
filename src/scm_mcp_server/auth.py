"""OAuth2 client_credentials 令牌获取与缓存。

规范：auth/AuthService.yaml  POST /auth/v1/oauth2/access_token

缓存策略：
- 令牌有效期按 expires_in 字段计算，固定提前 60 秒视为过期
- threading.Lock 保证多线程环境下只有一个线程执行刷新
- 外部调用 bearer_headers() 获取可直接注入请求头的字典
"""

import time
import threading
import httpx

from scm_mcp_server import config

# 提前多少秒触发刷新
_REFRESH_BEFORE_EXPIRY = 60


class _TokenCache:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._token: str = ""
        self._expires_at: float = 0.0

    def _fetch_token(self) -> tuple[str, float]:
        """向 SCM 认证端点获取新令牌，返回 (access_token, expires_at)。"""
        # 规范：auth/AuthService.yaml  POST /auth/v1/oauth2/access_token
        response = httpx.post(
            config.AUTH_URL,
            data={
                "grant_type": "client_credentials",
                "client_id": config.CLIENT_ID,
                "client_secret": config.CLIENT_SECRET,
                "scope": f"tsg_id:{config.TSG_ID}",
            },
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=30,
        )
        response.raise_for_status()
        body = response.json()
        token: str = body["access_token"]
        expires_in: int = body.get("expires_in", 900)
        expires_at = time.monotonic() + expires_in - _REFRESH_BEFORE_EXPIRY
        return token, expires_at

    def get_token(self) -> str:
        """返回有效的 access token，必要时自动刷新。"""
        if time.monotonic() < self._expires_at:
            return self._token
        with self._lock:
            # 二次检查：可能在等锁期间已由另一线程刷新
            if time.monotonic() < self._expires_at:
                return self._token
            self._token, self._expires_at = self._fetch_token()
        return self._token

    def invalidate(self) -> None:
        """强制使缓存失效，下次调用 get_token() 时重新获取。"""
        with self._lock:
            self._expires_at = 0.0


# 模块级单例
_cache = _TokenCache()


def get_token() -> str:
    return _cache.get_token()


def invalidate() -> None:
    _cache.invalidate()


def bearer_headers() -> dict[str, str]:
    return {"Authorization": f"Bearer {get_token()}"}
