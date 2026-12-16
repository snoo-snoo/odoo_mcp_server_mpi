from odoo.http import request

from odoo.addons.mcp_server.controllers import api as mcp_api
from odoo.addons.mcp_server.controllers import rate_limiting as mcp_rate_limiting

_ORIGINAL_IS_RATE_LIMITING_ENABLED = getattr(
    mcp_rate_limiting.is_rate_limiting_enabled,
    "_mpi_original_fn",
    mcp_rate_limiting.is_rate_limiting_enabled,
)


def _hardened_is_rate_limiting_enabled():
    """Default rate limiting to enabled for databases with this addon installed."""
    enabled_model = request.env["mcp.enabled.model"]
    if hasattr(enabled_model, "_mpi_is_rate_limiting_enabled"):
        return enabled_model.sudo()._mpi_is_rate_limiting_enabled()
    return _ORIGINAL_IS_RATE_LIMITING_ENABLED()


_hardened_is_rate_limiting_enabled._mpi_original_fn = (
    _ORIGINAL_IS_RATE_LIMITING_ENABLED
)

mcp_rate_limiting.is_rate_limiting_enabled = _hardened_is_rate_limiting_enabled
mcp_api.is_rate_limiting_enabled = _hardened_is_rate_limiting_enabled
