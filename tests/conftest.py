"""pytest 全局 fixture 与辅助函数。"""
from __future__ import annotations
from unittest.mock import MagicMock, patch
import pytest


@pytest.fixture
def mock_request(monkeypatch):
    """mock rest_client.request，返回 (status, body) 可配置。

    用法：
        mock_request.return_value = (200, {"data": []})
        mock_request.assert_called_once_with("GET", "/foo", params=None, json=None)
    """
    mock = MagicMock(return_value=(200, {"data": []}))
    monkeypatch.setattr("scm_mcp_server.rest_client.request", mock)
    return mock


def assert_request_called_with(
    mock,
    method: str,
    path: str,
    *,
    params=None,
    json=None,
) -> None:
    """断言 mock_request 以指定参数被调用过一次。"""
    mock.assert_called_once_with(method, path, params=params, json=json)
