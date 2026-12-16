# odoo_mcp_server_mpi

Independent security-hardening extension (`mpi_mcp_server_hardening`) for the Odoo `mcp_server` module, maintained by **MPI GmbH, Michael Plöckinger** ([https://mpi-erp.at](https://mpi-erp.at)).

This repository contains **only** MPI GmbH's original extension module (`depends: ["mcp_server"]`) and does not copy or redistribute any source code or assets from `mcp_server`.

## Branches by Odoo Version

| Branch | Odoo Version | Module Version |
| ------ | ------------ | -------------- |
| `16.0` | Odoo 16.0    | `16.0.1.0.0`   |
| `17.0` | Odoo 17.0    | `17.0.1.0.0`   |
| `18.0` | Odoo 18.0    | `18.0.1.0.0`   |
| `19.0` | Odoo 19.0    | `19.0.1.0.0`   |
| `20.0` | Odoo 20.0    | `20.0.1.0.0`   |

## Prerequisites

Install the upstream [`mcp_server`](https://apps.odoo.com/apps/modules/20.0/mcp_server) module (by much. Consulting) separately in your Odoo addons path before installing `mpi_mcp_server_hardening`.

For Odoo.sh deployments, `requirements.txt` at the repository root provides the Python dependencies required by `mcp_server`:

```text
authlib>=1.6.12,<1.7.0
defusedxml
packaging
```

## Security Hardening Controls

- **OAuth 2.1 disabled by default** (`mcp_server.enable_oauth`) — API-key authentication works out of the box; OAuth 2.1 routes return HTTP 404 until opted in.
- **OAuth Dynamic Client Registration kill-switch** (`mpi_mcp_server_hardening.allow_oauth_dcr`) — independently disable `/mcp/oauth/register` and omit `registration_endpoint` from `/.well-known/oauth-authorization-server`.
- **Rate limiting enabled by default** (`mcp_server.enable_rate_limiting`) — per-user request limits active across `/mcp`, REST, and XML-RPC endpoints out of the box.
- **Chatter email guard** (`mpi_mcp_server_hardening.allow_external_chatter_messages`, default `False`) — restricts `post_message` to internal notes (`subtype="note"`) without `partner_ids` notifications unless explicitly enabled.
- **Attachment download link control** (`mpi_mcp_server_hardening.allow_attachment_download_links`, default `True`) — toggle whether `read_attachment` may generate unauthenticated signed `/web/content` download links.

## License

Licensed under [LGPL-3](LICENSE).
