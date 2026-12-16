{
    "name": "MCP Server Hardening",
    "version": "20.0.1.0.0",
    "summary": "Security-hardened defaults and admin guards for MCP Server",
    "description": """
MCP Server Hardening
====================

Independent security-hardening extension for the Odoo MCP Server module
(``mcp_server``).

This module depends on ``mcp_server`` without copying any upstream source code
and layers stricter production defaults and additional administrator controls
on top of it:

* OAuth 2.1 disabled by default (opt-in only; API-key auth works out of the box)
* Independent kill-switch for OAuth Dynamic Client Registration (``/mcp/oauth/register``)
* Per-user rate limiting enabled by default
* Chatter email guard restricting ``post_message`` to internal notes by default
* Optional toggle to disable unauthenticated signed attachment download links
    """,
    "author": "MPI GmbH, Michael Plöckinger",
    "website": "https://mpi-erp.at",
    "category": "Productivity",
    "depends": ["mcp_server"],
    "data": [
        "views/res_config_settings_views.xml",
    ],
    "images": [
        "static/description/icon.png",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
    "license": "LGPL-3",
}
