"""security.py move_* tool 单元测试。

规范：config/sase/security/security-services-R2-2026.yaml
  POST /security-rules/{id}:move      body required: destination, rulebase
  POST /decryption-rules/{id}:move    body required: destination, rulebase
  POST /app-override-rules/{id}:move  body required: destination, rulebase
  可选：destination_rule（string）

mock rest_client.request，不发真实 SCM 请求。
"""
import pytest
from scm_mcp_server.tools.security import call
from tests.conftest import assert_request_called_with

_BASE = "/config/security/v1"


class TestMoveSecurityRule:
    def test_post_to_move_endpoint_with_id_in_path(self, mock_request):
        mock_request.return_value = (200, {})
        call("scm_move_security_rule", {
            "id": "sr-uuid-1",
            "destination": "top",
            "rulebase": "pre",
        })
        assert_request_called_with(
            mock_request,
            "POST",
            f"{_BASE}/security-rules/sr-uuid-1:move",
            params=None,
            json={"destination": "top", "rulebase": "pre"},
        )

    def test_destination_rule_included_when_provided(self, mock_request):
        mock_request.return_value = (200, {})
        call("scm_move_security_rule", {
            "id": "sr-uuid-1",
            "destination": "before",
            "rulebase": "post",
            "destination_rule": "sr-uuid-2",
        })
        _, kwargs = mock_request.call_args
        assert kwargs["json"]["destination_rule"] == "sr-uuid-2"

    def test_destination_rule_excluded_when_none(self, mock_request):
        mock_request.return_value = (200, {})
        call("scm_move_security_rule", {
            "id": "sr-uuid-1",
            "destination": "bottom",
            "rulebase": "pre",
            "destination_rule": None,
        })
        _, kwargs = mock_request.call_args
        assert "destination_rule" not in (kwargs["json"] or {})

    def test_returns_error_on_404(self, mock_request):
        mock_request.return_value = (404, {"message": "rule not found"})
        result = call("scm_move_security_rule", {
            "id": "no-such", "destination": "top", "rulebase": "pre"
        })
        assert result["status_code"] == 404


class TestMoveDecryptionRule:
    def test_post_to_move_endpoint(self, mock_request):
        mock_request.return_value = (200, {})
        call("scm_move_decryption_rule", {
            "id": "dr-uuid-1",
            "destination": "after",
            "rulebase": "pre",
            "destination_rule": "dr-uuid-2",
        })
        assert_request_called_with(
            mock_request,
            "POST",
            f"{_BASE}/decryption-rules/dr-uuid-1:move",
            params=None,
            json={"destination": "after", "rulebase": "pre", "destination_rule": "dr-uuid-2"},
        )

    def test_returns_error_on_400(self, mock_request):
        mock_request.return_value = (400, {"message": "bad request"})
        result = call("scm_move_decryption_rule", {
            "id": "dr-uuid-1", "destination": "top", "rulebase": "pre"
        })
        assert result["status_code"] == 400


class TestMoveAppOverrideRule:
    def test_post_to_move_endpoint(self, mock_request):
        mock_request.return_value = (200, {})
        call("scm_move_app_override_rule", {
            "id": "aor-uuid-1",
            "destination": "bottom",
            "rulebase": "post",
        })
        assert_request_called_with(
            mock_request,
            "POST",
            f"{_BASE}/app-override-rules/aor-uuid-1:move",
            params=None,
            json={"destination": "bottom", "rulebase": "post"},
        )

    def test_different_id_reflected_in_path(self, mock_request):
        mock_request.return_value = (200, {})
        call("scm_move_app_override_rule", {
            "id": "aor-uuid-99",
            "destination": "top",
            "rulebase": "pre",
        })
        called_path = mock_request.call_args.args[1]
        assert "aor-uuid-99" in called_path
        assert called_path.endswith(":move")
