"""iam.py 写操作 tool 单元测试。"""
import pytest
from scm_mcp_server.tools.iam import call
from tests.conftest import assert_request_called_with


class TestCreateServiceAccount:
    def test_post_with_name(self, mock_request):
        mock_request.return_value = (200, {"id": "sa-1", "name": "my-svc"})
        result = call("scm_create_service_account", {
            "name": "my-svc", "contact_email": "admin@example.com"
        })
        assert_request_called_with(
            mock_request, "POST", "/iam/v1/service_accounts",
            params=None,
            json={"name": "my-svc", "contact_email": "admin@example.com"},
        )
        assert result["id"] == "sa-1"

    def test_none_fields_excluded(self, mock_request):
        mock_request.return_value = (200, {"id": "sa-2"})
        call("scm_create_service_account", {"name": "x", "description": None})
        _, kwargs = mock_request.call_args
        assert "description" not in kwargs["json"]

    def test_returns_error_on_400(self, mock_request):
        mock_request.return_value = (400, {"message": "bad"})
        result = call("scm_create_service_account", {})
        assert result["status_code"] == 400


class TestUpdateServiceAccount:
    def test_put_id_in_path(self, mock_request):
        mock_request.return_value = (200, {"id": "sa-1"})
        call("scm_update_service_account", {
            "id": "sa-1", "contact_email": "new@example.com"
        })
        assert_request_called_with(
            mock_request, "PUT", "/iam/v1/service_accounts/sa-1",
            params=None,
            json={"contact_email": "new@example.com"},
        )

    def test_none_description_excluded(self, mock_request):
        mock_request.return_value = (200, {"id": "sa-1"})
        call("scm_update_service_account", {"id": "sa-1", "description": None})
        _, kwargs = mock_request.call_args
        assert kwargs["json"] is None or "description" not in (kwargs["json"] or {})


class TestDeleteServiceAccount:
    def test_delete(self, mock_request):
        mock_request.return_value = (200, {})
        call("scm_delete_service_account", {"id": "sa-1"})
        assert_request_called_with(
            mock_request, "DELETE", "/iam/v1/service_accounts/sa-1",
            params=None, json=None,
        )


class TestResetServiceAccount:
    def test_post_to_reset_endpoint(self, mock_request):
        mock_request.return_value = (200, {"client_secret": "new-secret"})
        result = call("scm_reset_service_account", {"id": "sa-1"})
        assert_request_called_with(
            mock_request, "POST",
            "/iam/v1/service_accounts/sa-1/operations/reset",
            params=None, json=None,
        )

    def test_missing_id_returns_error(self, mock_request):
        result = call("scm_reset_service_account", {})
        assert result["status_code"] == 400
        mock_request.assert_not_called()


class TestCreateAccessPolicy:
    def test_post_required_fields(self, mock_request):
        mock_request.return_value = (200, {"id": "ap-1"})
        call("scm_create_access_policy", {
            "principal": "user@example.com",
            "resource": "prn:111:::",
            "role": "superuser",
        })
        assert_request_called_with(
            mock_request, "POST", "/iam/v1/access_policies",
            params=None,
            json={"principal": "user@example.com", "resource": "prn:111:::", "role": "superuser"},
        )

    def test_returns_error_on_403(self, mock_request):
        mock_request.return_value = (403, {"message": "forbidden"})
        result = call("scm_create_access_policy", {
            "principal": "x", "resource": "y", "role": "z"
        })
        assert result["status_code"] == 403


class TestDeleteAccessPolicy:
    def test_delete(self, mock_request):
        mock_request.return_value = (200, {})
        call("scm_delete_access_policy", {"id": "ap-1"})
        assert_request_called_with(
            mock_request, "DELETE", "/iam/v1/access_policies/ap-1",
            params=None, json=None,
        )
