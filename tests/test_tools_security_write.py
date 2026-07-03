"""security.py 写操作 tool 单元测试。

mock rest_client.request，不发真实 SCM 请求。
集成测试标注 @pytest.mark.integration 跳过。
"""
import pytest
from scm_mcp_server.tools.security import call
from tests.conftest import assert_request_called_with

_BASE = "/config/security/v1"


class TestCreateSecurityRule:
    def test_post_with_position_query_param(self, mock_request):
        mock_request.return_value = (200, {"id": "sr-1", "name": "allow-web"})
        call("scm_create_security_rule", {
            "name": "allow-web",
            "from": ["trust"], "to": ["untrust"],
            "source": ["any"], "source_user": ["any"],
            "destination": ["any"], "service": ["application-default"],
            "action": "allow", "application": ["web-browsing"], "category": ["any"],
            "folder": "Shared",
            "position": "pre",
        })
        _, kwargs = mock_request.call_args
        assert mock_request.call_args.args[0] == "POST"
        assert mock_request.call_args.args[1] == f"{_BASE}/security-rules"
        assert kwargs["params"] == {"position": "pre"}
        assert kwargs["json"]["action"] == "allow"
        assert "folder" in kwargs["json"]

    def test_position_defaults_excluded_when_not_passed(self, mock_request):
        mock_request.return_value = (200, {"id": "sr-2"})
        call("scm_create_security_rule", {
            "name": "deny-all", "folder": "Shared",
            "from": ["any"], "to": ["any"],
            "source": ["any"], "source_user": ["any"],
            "destination": ["any"], "service": ["any"],
            "action": "deny", "application": ["any"], "category": ["any"],
        })
        _, kwargs = mock_request.call_args
        # position 未传时不在 params 里
        assert kwargs.get("params") is None or "position" not in (kwargs.get("params") or {})

    def test_returns_error_on_400(self, mock_request):
        mock_request.return_value = (400, {"message": "invalid"})
        result = call("scm_create_security_rule", {"name": "bad", "folder": "Shared"})
        assert result["status_code"] == 400


class TestUpdateSecurityRule:
    def test_put_id_in_path(self, mock_request):
        mock_request.return_value = (200, {"id": "sr-1"})
        call("scm_update_security_rule", {"id": "sr-1", "action": "deny"})
        assert_request_called_with(
            mock_request, "PUT", f"{_BASE}/security-rules/sr-1",
            params=None, json={"action": "deny"},
        )

    def test_none_fields_excluded(self, mock_request):
        mock_request.return_value = (200, {"id": "sr-1"})
        call("scm_update_security_rule", {"id": "sr-1", "description": None, "action": "allow"})
        _, kwargs = mock_request.call_args
        assert "description" not in kwargs["json"]


class TestDeleteSecurityRule:
    def test_delete_no_body(self, mock_request):
        mock_request.return_value = (200, {})
        call("scm_delete_security_rule", {"id": "sr-1"})
        assert_request_called_with(
            mock_request, "DELETE", f"{_BASE}/security-rules/sr-1",
            params=None, json=None,
        )


class TestCreateDecryptionRule:
    def test_post_with_position(self, mock_request):
        mock_request.return_value = (200, {"id": "dr-1"})
        call("scm_create_decryption_rule", {
            "name": "inspect-web",
            "action": "decrypt",
            "category": ["any"], "destination": ["any"],
            "service": ["any"], "source": ["any"],
            "source_user": ["any"], "from": ["trust"], "to": ["untrust"],
            "folder": "Shared", "position": "pre",
        })
        _, kwargs = mock_request.call_args
        assert kwargs["params"] == {"position": "pre"}
        assert kwargs["json"]["action"] == "decrypt"

    def test_returns_error_on_404(self, mock_request):
        mock_request.return_value = (404, {"message": "not found"})
        result = call("scm_create_decryption_rule", {"name": "x", "folder": "Shared"})
        assert result["status_code"] == 404


class TestUpdateDecryptionRule:
    def test_put(self, mock_request):
        mock_request.return_value = (200, {"id": "dr-1"})
        call("scm_update_decryption_rule", {"id": "dr-1", "disabled": True})
        assert_request_called_with(
            mock_request, "PUT", f"{_BASE}/decryption-rules/dr-1",
            params=None, json={"disabled": True},
        )


class TestDeleteDecryptionRule:
    def test_delete(self, mock_request):
        mock_request.return_value = (200, {})
        call("scm_delete_decryption_rule", {"id": "dr-1"})
        assert_request_called_with(
            mock_request, "DELETE", f"{_BASE}/decryption-rules/dr-1",
            params=None, json=None,
        )


class TestCreateAppOverrideRule:
    def test_post_with_position(self, mock_request):
        mock_request.return_value = (200, {"id": "aor-1"})
        call("scm_create_app_override_rule", {
            "name": "override-1", "application": "my-app",
            "folder": "Shared", "position": "post",
        })
        _, kwargs = mock_request.call_args
        assert kwargs["params"] == {"position": "post"}
        assert kwargs["json"]["application"] == "my-app"


class TestUpdateAppOverrideRule:
    def test_put(self, mock_request):
        mock_request.return_value = (200, {"id": "aor-1"})
        call("scm_update_app_override_rule", {"id": "aor-1", "description": "updated"})
        assert_request_called_with(
            mock_request, "PUT", f"{_BASE}/app-override-rules/aor-1",
            params=None, json={"description": "updated"},
        )


class TestDeleteAppOverrideRule:
    def test_delete(self, mock_request):
        mock_request.return_value = (200, {})
        call("scm_delete_app_override_rule", {"id": "aor-1"})
        assert_request_called_with(
            mock_request, "DELETE", f"{_BASE}/app-override-rules/aor-1",
            params=None, json=None,
        )


class TestCreateDosProtectionRule:
    def test_post_no_position_query(self, mock_request):
        """dos-protection-rules POST 无 position query param（规范确认）。"""
        mock_request.return_value = (200, {"id": "dos-1"})
        call("scm_create_dos_protection_rule", {
            "name": "dos-rule-1", "folder": "Shared",
        })
        _, kwargs = mock_request.call_args
        assert kwargs["params"] is None
        assert kwargs["json"]["name"] == "dos-rule-1"


class TestUpdateDosProtectionRule:
    def test_put(self, mock_request):
        mock_request.return_value = (200, {"id": "dos-1"})
        call("scm_update_dos_protection_rule", {"id": "dos-1", "disabled": True})
        assert_request_called_with(
            mock_request, "PUT", f"{_BASE}/dos-protection-rules/dos-1",
            params=None, json={"disabled": True},
        )


class TestDeleteDosProtectionRule:
    def test_delete(self, mock_request):
        mock_request.return_value = (200, {})
        call("scm_delete_dos_protection_rule", {"id": "dos-1"})
        assert_request_called_with(
            mock_request, "DELETE", f"{_BASE}/dos-protection-rules/dos-1",
            params=None, json=None,
        )
