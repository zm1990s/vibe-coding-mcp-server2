"""读取并校验 SCM 所需的环境变量。

必填项在首次被访问时校验，防止测试环境 import 时报错，
同时保证运行时缺失必填项时立即 raise RuntimeError。
"""

import os
from dotenv import load_dotenv

load_dotenv()


def _require(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"缺少必填环境变量：{name}")
    return value


def _optional(name: str, default: str) -> str:
    return os.getenv(name, "").strip() or default


def get_client_id() -> str:
    return _require("SCM_CLIENT_ID")


def get_client_secret() -> str:
    return _require("SCM_CLIENT_SECRET")


def get_tsg_id() -> str:
    return _require("SCM_TSG_ID")


def get_base_url() -> str:
    return _optional("SCM_BASE_URL", "https://api.strata.paloaltonetworks.com")


def get_auth_url() -> str:
    custom = os.getenv("SCM_AUTH_URL", "").strip()
    if custom:
        return custom
    return f"{get_base_url()}/auth/v1/oauth2/access_token"


# 模块级属性：首次访问时惰性求值
# 用法：from scm_mcp_server import config; config.BASE_URL
class _LazyConfig:
    @property
    def CLIENT_ID(self) -> str:      return get_client_id()
    @property
    def CLIENT_SECRET(self) -> str:  return get_client_secret()
    @property
    def TSG_ID(self) -> str:         return get_tsg_id()
    @property
    def BASE_URL(self) -> str:       return get_base_url()
    @property
    def AUTH_URL(self) -> str:       return get_auth_url()


import sys as _sys
_sys.modules[__name__].__class__ = type(
    "_LazyConfigModule",
    (_sys.modules[__name__].__class__,),
    {k: v for k, v in _LazyConfig.__dict__.items() if not k.startswith("__")},
)
