from odoo import api, fields, models

from .mcp_enabled_models import (
    PARAM_ALLOW_DOWNLOAD_LINKS,
    PARAM_ALLOW_EXTERNAL_CHATTER,
    PARAM_ALLOW_OAUTH_DCR,
    PARAM_OAUTH_ENABLED,
    PARAM_RATE_LIMITING_ENABLED,
)

_HARDENED_BOOLEAN_PARAMS = {
    "mcp_enable_oauth": (PARAM_OAUTH_ENABLED, "False"),
    "mcp_allow_oauth_dcr": (PARAM_ALLOW_OAUTH_DCR, "True"),
    "mcp_enable_rate_limiting": (PARAM_RATE_LIMITING_ENABLED, "True"),
    "mcp_allow_external_chatter_messages": (
        PARAM_ALLOW_EXTERNAL_CHATTER,
        "False",
    ),
    "mcp_allow_attachment_download_links": (
        PARAM_ALLOW_DOWNLOAD_LINKS,
        "True",
    ),
}


def _invalidate_ormcache(env):
    if hasattr(env, "transaction") and hasattr(
        env.transaction, "invalidate_ormcache"
    ):
        env.transaction.invalidate_ormcache()
    elif hasattr(env.registry, "clear_cache"):
        env.registry.clear_cache()
    elif hasattr(env.registry, "clear_caches"):
        env.registry.clear_caches()


class ResConfigSettingsHardening(models.TransientModel):
    _inherit = "res.config.settings"

    mcp_enable_oauth = fields.Boolean(
        default=False,
        help="Allow browser MCP clients to authenticate via OAuth 2.1. "
        "Disabled by default by MCP Server Hardening; configure Allowed "
        "Browser Origins when enabling OAuth.",
    )
    mcp_allow_oauth_dcr = fields.Boolean(
        string="Allow Dynamic Client Registration",
        config_parameter=PARAM_ALLOW_OAUTH_DCR,
        default=True,
        help="Allow MCP clients to self-register at /mcp/oauth/register "
        "(RFC 7591). Disable this when using only pre-registered OAuth "
        "clients so /mcp/oauth/register returns HTTP 404 and is omitted from "
        "discovery metadata.",
    )
    mcp_enable_rate_limiting = fields.Boolean(
        default=True,
        help="Limit requests per user per minute across /mcp, REST, and "
        "XML-RPC endpoints. Enabled by default by MCP Server Hardening.",
    )
    mcp_allow_external_chatter_messages = fields.Boolean(
        string="Allow External Chatter Comments",
        config_parameter=PARAM_ALLOW_EXTERNAL_CHATTER,
        default=False,
        help="Allow post_message to post public chatter comments "
        "(subtype='comment') and notify explicit partner_ids. Disabled by "
        "default so AI clients can only post internal notes without emailing "
        "external followers or customers.",
    )
    mcp_allow_attachment_download_links = fields.Boolean(
        string="Allow Unauthenticated Download Links",
        config_parameter=PARAM_ALLOW_DOWNLOAD_LINKS,
        default=True,
        help="Allow read_attachment to generate time-limited signed "
        "/web/content download links that work without an Odoo login. Disable "
        "to permit only inline text, image, and blob reads.",
    )

    @api.model
    def get_values(self):
        res = super().get_values()
        params = self.env["ir.config_parameter"].sudo()
        for field_name, (key, default) in _HARDENED_BOOLEAN_PARAMS.items():
            res[field_name] = params.get_param(key, default) == "True"
        return res

    def set_values(self):
        result = super().set_values()
        params = self.env["ir.config_parameter"].sudo()
        params.set_param(PARAM_ALLOW_OAUTH_DCR, str(self.mcp_allow_oauth_dcr))
        params.set_param(
            PARAM_ALLOW_EXTERNAL_CHATTER,
            str(self.mcp_allow_external_chatter_messages),
        )
        params.set_param(
            PARAM_ALLOW_DOWNLOAD_LINKS,
            str(self.mcp_allow_attachment_download_links),
        )
        _invalidate_ormcache(self.env)
        return result
