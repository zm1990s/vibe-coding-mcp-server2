"""objects.py 写操作 tool 单元测试。

所有测试均 mock rest_client.request，不发真实 SCM 请求。
集成测试需真实凭据，标注 @pytest.mark.integration，默认跳过。
"""
import pytest
from scm_mcp_server.tools.objects import call
from tests.conftest import assert_request_called_with

pytestmark = pytest.mark.usefixtures()


# ---------------------------------------------------------------------------
# create_address
# ---------------------------------------------------------------------------
class TestCreateAddress:
    def test_post_with_ip_netmask(self, mock_request):
        mock_request.return_value = (200, {"id": "uuid-1", "name": "test-addr"})
        result = call("scm_create_address", {
            "name": "test-addr", "ip_netmask": "10.0.0.0/24", "folder": "Shared"
        })
        assert_request_called_with(
            mock_request, "POST", "/config/objects/v1/addresses",
            params=None,
            json={"name": "test-addr", "ip_netmask": "10.0.0.0/24", "folder": "Shared"},
        )
        assert result["id"] == "uuid-1"

    def test_returns_error_on_400(self, mock_request):
        mock_request.return_value = (400, {"message": "bad request"})
        result = call("scm_create_address", {"name": "x", "folder": "Shared"})
        assert result["status_code"] == 400

    def test_none_fields_excluded(self, mock_request):
        mock_request.return_value = (200, {"id": "uuid-2", "name": "y"})
        call("scm_create_address", {
            "name": "y", "folder": "Shared",
            "description": None, "tag": None, "ip_netmask": None,
        })
        _, kwargs = mock_request.call_args
        assert "description" not in kwargs.get("json", {})
        assert "tag" not in kwargs.get("json", {})


# ---------------------------------------------------------------------------
# update_address
# ---------------------------------------------------------------------------
class TestUpdateAddress:
    def test_put_only_provided_fields(self, mock_request):
        mock_request.return_value = (200, {"id": "uuid-1", "name": "updated"})
        result = call("scm_update_address", {"id": "uuid-1", "name": "updated"})
        assert_request_called_with(
            mock_request, "PUT", "/config/objects/v1/addresses/uuid-1",
            params=None,
            json={"name": "updated"},
        )
        assert result["name"] == "updated"

    def test_returns_error_on_404(self, mock_request):
        mock_request.return_value = (404, {"message": "not found"})
        result = call("scm_update_address", {"id": "no-such", "name": "x"})
        assert result["status_code"] == 404


# ---------------------------------------------------------------------------
# delete_address
# ---------------------------------------------------------------------------
class TestDeleteAddress:
    def test_delete_sends_no_body(self, mock_request):
        mock_request.return_value = (200, {})
        call("scm_delete_address", {"id": "uuid-1"})
        assert_request_called_with(
            mock_request, "DELETE", "/config/objects/v1/addresses/uuid-1",
            params=None, json=None,
        )

    def test_returns_error_on_404(self, mock_request):
        mock_request.return_value = (404, {"message": "not found"})
        result = call("scm_delete_address", {"id": "missing"})
        assert result["status_code"] == 404


# ---------------------------------------------------------------------------
# create_address_group
# ---------------------------------------------------------------------------
class TestCreateAddressGroup:
    def test_static_group(self, mock_request):
        mock_request.return_value = (200, {"id": "ag-1", "name": "ag"})
        call("scm_create_address_group", {
            "name": "ag", "static": ["addr-1", "addr-2"], "folder": "Shared"
        })
        _, kwargs = mock_request.call_args
        assert kwargs["json"]["static"] == ["addr-1", "addr-2"]
        assert mock_request.call_args.args[0] == "POST"

    def test_dynamic_group(self, mock_request):
        mock_request.return_value = (200, {"id": "ag-2"})
        call("scm_create_address_group", {
            "name": "dg", "dynamic": {"filter": "'tag1'"}, "folder": "Shared"
        })
        _, kwargs = mock_request.call_args
        assert "dynamic" in kwargs["json"]


# ---------------------------------------------------------------------------
# update_address_group / delete_address_group
# ---------------------------------------------------------------------------
class TestUpdateDeleteAddressGroup:
    def test_update(self, mock_request):
        mock_request.return_value = (200, {"id": "ag-1"})
        call("scm_update_address_group", {"id": "ag-1", "static": ["new"]})
        assert_request_called_with(
            mock_request, "PUT", "/config/objects/v1/address-groups/ag-1",
            params=None, json={"static": ["new"]},
        )

    def test_delete(self, mock_request):
        mock_request.return_value = (200, {})
        call("scm_delete_address_group", {"id": "ag-1"})
        assert_request_called_with(
            mock_request, "DELETE", "/config/objects/v1/address-groups/ag-1",
            params=None, json=None,
        )


# ---------------------------------------------------------------------------
# create/update/delete service
# ---------------------------------------------------------------------------
class TestServiceWrite:
    def test_create_with_protocol(self, mock_request):
        mock_request.return_value = (200, {"id": "svc-1"})
        call("scm_create_service", {
            "name": "http-svc",
            "protocol": {"tcp": {"port": "80"}},
            "folder": "Shared",
        })
        _, kwargs = mock_request.call_args
        assert kwargs["json"]["protocol"] == {"tcp": {"port": "80"}}

    def test_update(self, mock_request):
        mock_request.return_value = (200, {"id": "svc-1"})
        call("scm_update_service", {"id": "svc-1", "description": "updated"})
        assert_request_called_with(
            mock_request, "PUT", "/config/objects/v1/services/svc-1",
            params=None, json={"description": "updated"},
        )

    def test_delete(self, mock_request):
        mock_request.return_value = (200, {})
        call("scm_delete_service", {"id": "svc-1"})
        assert_request_called_with(
            mock_request, "DELETE", "/config/objects/v1/services/svc-1",
            params=None, json=None,
        )


# ---------------------------------------------------------------------------
# create/update/delete service_group
# ---------------------------------------------------------------------------
class TestServiceGroupWrite:
    def test_create(self, mock_request):
        mock_request.return_value = (200, {"id": "sg-1"})
        call("scm_create_service_group", {
            "name": "sg", "members": ["svc1"], "folder": "Shared"
        })
        _, kwargs = mock_request.call_args
        assert kwargs["json"]["members"] == ["svc1"]

    def test_delete(self, mock_request):
        mock_request.return_value = (200, {})
        call("scm_delete_service_group", {"id": "sg-1"})
        assert_request_called_with(
            mock_request, "DELETE", "/config/objects/v1/service-groups/sg-1",
            params=None, json=None,
        )


# ---------------------------------------------------------------------------
# create/update/delete tag
# ---------------------------------------------------------------------------
class TestTagWrite:
    def test_create_with_color(self, mock_request):
        mock_request.return_value = (200, {"id": "tag-1"})
        call("scm_create_tag", {"name": "env-prod", "color": "Red", "folder": "Shared"})
        _, kwargs = mock_request.call_args
        assert kwargs["json"]["color"] == "Red"

    def test_update(self, mock_request):
        mock_request.return_value = (200, {"id": "tag-1"})
        call("scm_update_tag", {"id": "tag-1", "comments": "updated comment"})
        assert_request_called_with(
            mock_request, "PUT", "/config/objects/v1/tags/tag-1",
            params=None, json={"comments": "updated comment"},
        )

    def test_delete(self, mock_request):
        mock_request.return_value = (200, {})
        call("scm_delete_tag", {"id": "tag-1"})
        assert_request_called_with(
            mock_request, "DELETE", "/config/objects/v1/tags/tag-1",
            params=None, json=None,
        )


# ---------------------------------------------------------------------------
# create/update/delete app_group
# ---------------------------------------------------------------------------
class TestAppGroupWrite:
    def test_create(self, mock_request):
        mock_request.return_value = (200, {"id": "apg-1"})
        call("scm_create_app_group", {
            "name": "web-apps", "members": ["ssl", "web-browsing"], "folder": "Shared"
        })
        _, kwargs = mock_request.call_args
        assert kwargs["json"]["members"] == ["ssl", "web-browsing"]

    def test_update(self, mock_request):
        mock_request.return_value = (200, {"id": "apg-1"})
        call("scm_update_app_group", {"id": "apg-1", "members": ["ssl"]})
        assert_request_called_with(
            mock_request, "PUT", "/config/objects/v1/application-groups/apg-1",
            params=None, json={"members": ["ssl"]},
        )

    def test_delete(self, mock_request):
        mock_request.return_value = (200, {})
        call("scm_delete_app_group", {"id": "apg-1"})
        assert_request_called_with(
            mock_request, "DELETE", "/config/objects/v1/application-groups/apg-1",
            params=None, json=None,
        )


# ---------------------------------------------------------------------------
# create/update/delete external_dynamic_list
# ---------------------------------------------------------------------------
class TestEDLWrite:
    def test_create(self, mock_request):
        mock_request.return_value = (200, {"id": "edl-1"})
        call("scm_create_external_dynamic_list", {
            "name": "my-edl",
            "type": {"ip": {"url": "https://example.com/list.txt", "recurring": {"daily": {}}}},
            "folder": "Shared",
        })
        _, kwargs = mock_request.call_args
        assert "type" in kwargs["json"]

    def test_update(self, mock_request):
        mock_request.return_value = (200, {"id": "edl-1"})
        call("scm_update_external_dynamic_list", {"id": "edl-1", "name": "renamed"})
        assert_request_called_with(
            mock_request, "PUT", "/config/objects/v1/external-dynamic-lists/edl-1",
            params=None, json={"name": "renamed"},
        )

    def test_delete(self, mock_request):
        mock_request.return_value = (200, {})
        call("scm_delete_external_dynamic_list", {"id": "edl-1"})
        assert_request_called_with(
            mock_request, "DELETE", "/config/objects/v1/external-dynamic-lists/edl-1",
            params=None, json=None,
        )
