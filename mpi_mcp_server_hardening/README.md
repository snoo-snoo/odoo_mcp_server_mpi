# MCP Server Hardening (`mpi_mcp_server_hardening`)

Independent security-hardening extension module for Odoo (`18.0`) that depends on `mcp_server` without copying any upstream source code.

## What It Adds

1. **OAuth 2.1 disabled by default (`mcp_server.enable_oauth`)**
   OAuth endpoints (`/mcp/oauth/*` and `/.well-known/oauth-*`) return HTTP 404 until explicitly enabled by an administrator. API-key authentication continues to work out of the box.
2. **Independent OAuth Dynamic Client Registration kill-switch (`mpi_mcp_server_hardening.allow_oauth_dcr`)**
   When OAuth 2.1 is enabled, administrators can disable `/mcp/oauth/register` independently for deployments using pre-registered clients only. When off, `/mcp/oauth/register` returns HTTP 404 and `registration_endpoint` is omitted from `/.well-known/oauth-authorization-server`.
3. **Per-user rate limiting enabled by default (`mcp_server.enable_rate_limiting`)**
   Enables per-user rate limiting across `/mcp`, REST, and XML-RPC endpoints out of the box while remaining configurable in Settings.
4. **Chatter email guard (`mpi_mcp_server_hardening.allow_external_chatter_messages`, default `False`)**
   Restricts `post_message` to internal notes (`subtype="note"`) without explicit `partner_ids` notifications unless an administrator opts in under **Settings > MCP Server**.
5. **Attachment download link toggle (`mpi_mcp_server_hardening.allow_attachment_download_links`, default `True`)**
   Allows administrators to disable unauthenticated signed `/web/content` download links in `read_attachment` (including truncated inline text fallback links) so only inline reads are allowed.

## Installation

1. Install the upstream `mcp_server` module in your Odoo addons path (and its Python dependencies).
2. Place `mpi_mcp_server_hardening` in your addons path.
3. Update the Apps list and install **MCP Server Hardening**.
4. Configure all toggles under **Settings > MCP Server**.

## Running Tests

```bash
/path/to/odoo-bin \
  -d your_database \
  -u mpi_mcp_server_hardening \
  --test-enable \
  --test-tags /mpi_mcp_server_hardening \
  --stop-after-init
```

## License

Licensed under [LGPL-3](LICENSE) (compatible with OPL-1 via the library-dependency clause).
