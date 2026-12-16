from odoo import api, models, tools

_ormcache = getattr(api, "ormcache", tools.ormcache)

PARAM_OAUTH_ENABLED = "mcp_server.enable_oauth"
PARAM_RATE_LIMITING_ENABLED = "mcp_server.enable_rate_limiting"
PARAM_ALLOW_OAUTH_DCR = "mpi_mcp_server_hardening.allow_oauth_dcr"
PARAM_ALLOW_EXTERNAL_CHATTER = (
    "mpi_mcp_server_hardening.allow_external_chatter_messages"
)
PARAM_ALLOW_DOWNLOAD_LINKS = (
    "mpi_mcp_server_hardening.allow_attachment_download_links"
)


class McpEnabledModelHardening(models.Model):
    _inherit = "mcp.enabled.model"

    @api.model
    @_ormcache()
    def _get_oauth_enabled(self):
        return (
            self.env["ir.config_parameter"]
            .sudo()
            .get_param(PARAM_OAUTH_ENABLED, "False")
            == "True"
        )

    @api.model
    def _mpi_is_rate_limiting_enabled(self):
        return (
            self.env["ir.config_parameter"]
            .sudo()
            .get_param(PARAM_RATE_LIMITING_ENABLED, "True")
            == "True"
        )

    @api.model
    def _mpi_is_oauth_dcr_enabled(self):
        return (
            self.env["ir.config_parameter"]
            .sudo()
            .get_param(PARAM_ALLOW_OAUTH_DCR, "True")
            == "True"
        )

    @api.model
    def _mpi_is_external_chatter_allowed(self):
        return (
            self.env["ir.config_parameter"]
            .sudo()
            .get_param(PARAM_ALLOW_EXTERNAL_CHATTER, "False")
            == "True"
        )

    @api.model
    def _mpi_is_attachment_download_links_allowed(self):
        return (
            self.env["ir.config_parameter"]
            .sudo()
            .get_param(PARAM_ALLOW_DOWNLOAD_LINKS, "True")
            == "True"
        )
