import json
import logging

from odoo import http
from odoo.http import Response, request

from odoo.addons.mcp_server.controllers.oauth_server import (
    OAuthFlowController,
    OAuthMetadataController,
    oauth_surface_enabled,
)

_logger = logging.getLogger(__name__)


def _is_oauth_dcr_enabled(env):
    try:
        return env["mcp.enabled.model"].sudo()._mpi_is_oauth_dcr_enabled()
    except Exception as err:
        _logger.error("Error checking OAuth DCR setting: %s", err)
        return False


class HardenedOAuthMetadataController(OAuthMetadataController):
    @http.route()
    def authorization_server_metadata(self, **kwargs):
        response = super().authorization_server_metadata(**kwargs)
        if response.status_code == 200 and not _is_oauth_dcr_enabled(
            request.env
        ):
            metadata = json.loads(response.get_data(as_text=True))
            metadata.pop("registration_endpoint", None)
            return request.make_json_response(metadata)
        return response


class HardenedOAuthFlowController(OAuthFlowController):
    @http.route()
    def register(self, **kwargs):
        if not oauth_surface_enabled() or not _is_oauth_dcr_enabled(
            request.env
        ):
            return Response(status=404)
        return super().register(**kwargs)
