"""operations.py tool 单元测试。

规范：config/sase/operations/config-operations-march.yaml
mock rest_client.request，不发真实 SCM 请求。
"""
import pytest
from scm_mcp_server.tools.operations import call
from tests.conftest import assert_request_called_with

_BASE = "/config/operations/v1"


class TestListJobs:
    def test_get_no_params(self, mock_request):
        mock_request.return_value = (200, {"data": []})
        result = call("scm_list_jobs", {})
        assert_request_called_with(
            mock_request, "GET", f"{_BASE}/jobs",
            params=None, json=None,
        )
        assert result == {"data": []}

    def test_returns_error_on_non_200(self, mock_request):
        mock_request.return_value = (403, {"message": "forbidden"})
        result = call("scm_list_jobs", {})
        assert result["status_code"] == 403


class TestGetJob:
    def test_get_by_id(self, mock_request):
        mock_request.return_value = (200, {"id": "job-1", "status": "FIN"})
        result = call("scm_get_job", {"id": "job-1"})
        assert_request_called_with(
            mock_request, "GET", f"{_BASE}/jobs/job-1",
            params=None, json=None,
        )
        assert result["status"] == "FIN"


class TestListConfigVersions:
    def test_get_with_pagination(self, mock_request):
        mock_request.return_value = (200, {"data": []})
        call("scm_list_config_versions", {"limit": 10, "offset": 5})
        assert_request_called_with(
            mock_request, "GET", f"{_BASE}/config-versions",
            params={"limit": 10, "offset": 5}, json=None,
        )

    def test_get_no_params(self, mock_request):
        mock_request.return_value = (200, {"data": []})
        call("scm_list_config_versions", {})
        assert_request_called_with(
            mock_request, "GET", f"{_BASE}/config-versions",
            params=None, json=None,
        )


class TestGetConfigVersion:
    def test_version_in_path(self, mock_request):
        mock_request.return_value = (200, {"version": 42})
        result = call("scm_get_config_version", {"version": 42})
        assert_request_called_with(
            mock_request, "GET", f"{_BASE}/config-versions/42",
            params=None, json=None,
        )
        assert result["version"] == 42


class TestGetRunningConfigVersion:
    def test_get_no_params(self, mock_request):
        mock_request.return_value = (200, {"version": 7})
        call("scm_get_running_config_version", {})
        assert_request_called_with(
            mock_request, "GET", f"{_BASE}/config-versions/running",
            params=None, json=None,
        )


class TestPushCandidateConfig:
    def test_post_with_description(self, mock_request):
        mock_request.return_value = (200, {"id": "job-push-1"})
        result = call("scm_push_candidate_config", {
            "description": "deploy prod",
        })
        assert_request_called_with(
            mock_request, "POST",
            f"{_BASE}/config-versions/candidate:push",
            params=None,
            json={"description": "deploy prod"},
        )
        assert result["id"] == "job-push-1"

    def test_post_with_admin_list(self, mock_request):
        mock_request.return_value = (200, {"id": "job-push-2"})
        call("scm_push_candidate_config", {
            "admin": ["admin1@example.com"],
            "description": "scoped push",
        })
        _, kwargs = mock_request.call_args
        assert kwargs["json"]["admin"] == ["admin1@example.com"]

    def test_post_no_body_when_no_args(self, mock_request):
        mock_request.return_value = (200, {"id": "job-push-3"})
        call("scm_push_candidate_config", {})
        _, kwargs = mock_request.call_args
        assert kwargs["json"] is None

    def test_returns_error_on_400(self, mock_request):
        mock_request.return_value = (400, {"message": "no candidate config"})
        result = call("scm_push_candidate_config", {})
        assert result["status_code"] == 400


class TestLoadConfigVersion:
    def test_post_with_version(self, mock_request):
        mock_request.return_value = (200, {})
        call("scm_load_config_version", {"version": 5})
        assert_request_called_with(
            mock_request, "POST",
            f"{_BASE}/config-versions:load",
            params=None,
            json={"version": 5},
        )

    def test_post_no_version(self, mock_request):
        mock_request.return_value = (200, {})
        call("scm_load_config_version", {})
        _, kwargs = mock_request.call_args
        assert kwargs["json"] is None


class TestDeleteCandidateConfig:
    def test_delete_no_body(self, mock_request):
        mock_request.return_value = (200, {})
        call("scm_delete_candidate_config", {})
        assert_request_called_with(
            mock_request, "DELETE",
            f"{_BASE}/config-versions/candidate",
            params=None, json=None,
        )

    def test_returns_error_on_404(self, mock_request):
        mock_request.return_value = (404, {"message": "no candidate"})
        result = call("scm_delete_candidate_config", {})
        assert result["status_code"] == 404
