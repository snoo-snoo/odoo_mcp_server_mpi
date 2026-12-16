import base64
from unittest.mock import MagicMock, patch

from odoo.exceptions import UserError
from odoo.tests import common, tagged

from odoo.addons.mcp_server.controllers import api as mcp_api
from odoo.addons.mcp_server.controllers import rate_limiting as mcp_rate_limiting
from odoo.addons.mcp_server.models.mcp_mixin import MAX_INLINE_TEXT_CHARS

from ..models.mcp_enabled_models import (
    PARAM_ALLOW_DOWNLOAD_LINKS,
    PARAM_ALLOW_EXTERNAL_CHATTER,
    PARAM_ALLOW_OAUTH_DCR,
    PARAM_OAUTH_ENABLED,
    PARAM_RATE_LIMITING_ENABLED,
)
from ..models.res_config_settings import _invalidate_ormcache


@tagged("post_install", "-at_install")
class TestMcpServerHardeningUnit(common.TransactionCase):
    def setUp(self):
        super().setUp()
        self.params = self.env["ir.config_parameter"].sudo()
        self.gates = self.env["mcp.enabled.model"].sudo()
        self.mixin = self.env["mcp.mixin"]

    def _clear_hardening_params(self):
        for key in (
            PARAM_OAUTH_ENABLED,
            PARAM_RATE_LIMITING_ENABLED,
            PARAM_ALLOW_OAUTH_DCR,
            PARAM_ALLOW_EXTERNAL_CHATTER,
            PARAM_ALLOW_DOWNLOAD_LINKS,
        ):
            self.params.search([("key", "=", key)]).unlink()
        _invalidate_ormcache(self.env)

    def test_hardened_settings_defaults_and_persistence(self):
        self._clear_hardening_params()

        settings = self.env["res.config.settings"].create({})
        self.assertFalse(settings.mcp_enable_oauth)
        self.assertTrue(settings.mcp_allow_oauth_dcr)
        self.assertTrue(settings.mcp_enable_rate_limiting)
        self.assertFalse(settings.mcp_allow_external_chatter_messages)
        self.assertTrue(settings.mcp_allow_attachment_download_links)

        self.assertFalse(self.gates._get_oauth_enabled())
        self.assertTrue(self.gates._mpi_is_oauth_dcr_enabled())
        self.assertTrue(self.gates._mpi_is_rate_limiting_enabled())
        self.assertFalse(self.gates._mpi_is_external_chatter_allowed())
        self.assertTrue(self.gates._mpi_is_attachment_download_links_allowed())

        updated = self.env["res.config.settings"].create(
            {
                "mcp_enable_oauth": True,
                "mcp_allow_oauth_dcr": False,
                "mcp_enable_rate_limiting": False,
                "mcp_allow_external_chatter_messages": True,
                "mcp_allow_attachment_download_links": False,
            }
        )
        updated.execute()

        self.assertTrue(self.gates._get_oauth_enabled())
        self.assertFalse(self.gates._mpi_is_oauth_dcr_enabled())
        self.assertFalse(self.gates._mpi_is_rate_limiting_enabled())
        self.assertTrue(self.gates._mpi_is_external_chatter_allowed())
        self.assertFalse(self.gates._mpi_is_attachment_download_links_allowed())

        reloaded = self.env["res.config.settings"].create({})
        self.assertTrue(reloaded.mcp_enable_oauth)
        self.assertFalse(reloaded.mcp_allow_oauth_dcr)
        self.assertFalse(reloaded.mcp_enable_rate_limiting)
        self.assertTrue(reloaded.mcp_allow_external_chatter_messages)
        self.assertFalse(reloaded.mcp_allow_attachment_download_links)

    def test_rate_limiting_wrapper_defaults_to_enabled(self):
        self._clear_hardening_params()
        fake_req = MagicMock(env=self.env)
        with patch(
            "odoo.addons.mpi_mcp_server_hardening.controllers."
            "rate_limiting_hardening.request",
            fake_req,
        ):
            self.assertTrue(mcp_rate_limiting.is_rate_limiting_enabled())
            self.assertTrue(mcp_api.is_rate_limiting_enabled())

            self.params.set_param(PARAM_RATE_LIMITING_ENABLED, "False")
            self.assertFalse(mcp_rate_limiting.is_rate_limiting_enabled())
            self.assertFalse(mcp_api.is_rate_limiting_enabled())

    def test_post_message_tool_description_updated_without_mutating_parent(self):
        tools_index = self.mixin._get_mcp_tools()
        self.assertIn("post_message", tools_index)
        self.assertIn(
            "Allow External Chatter Comments",
            tools_index["post_message"]["description"],
        )

    def test_post_message_chatter_guard(self):
        self._clear_hardening_params()
        self.params.set_param("mcp_server.enabled", "True")
        _invalidate_ormcache(self.env)

        partner_model = self.env["ir.model"].sudo()._get("res.partner")
        gate = self.gates.search([("model_id", "=", partner_model.id)], limit=1)
        if gate:
            gate.write({"active": True, "allow_read": True, "allow_write": True})
        else:
            self.gates.create(
                {
                    "model_id": partner_model.id,
                    "active": True,
                    "allow_read": True,
                    "allow_write": True,
                }
            )
        _invalidate_ormcache(self.env)

        partner = self.env["res.partner"].create({"name": "MPI Hardening Test"})

        note_res = self.mixin.post_message(
            model="res.partner",
            record_id=partner.id,
            body="Internal note only",
            subtype="note",
        )
        self.assertTrue(note_res["structuredContent"]["message_id"])

        with self.assertRaisesRegex(UserError, "External chatter comments"):
            self.mixin.post_message(
                model="res.partner",
                record_id=partner.id,
                body="Public reply",
                subtype="comment",
            )

        with self.assertRaisesRegex(UserError, "partner_ids"):
            self.mixin.post_message(
                model="res.partner",
                record_id=partner.id,
                body="Notify partner",
                subtype="note",
                partner_ids=[partner.id],
            )

        self.params.set_param(PARAM_ALLOW_EXTERNAL_CHATTER, "True")
        comment_res = self.mixin.post_message(
            model="res.partner",
            record_id=partner.id,
            body="Allowed external comment",
            subtype="comment",
            partner_ids=[partner.id],
        )
        self.assertTrue(comment_res["structuredContent"]["message_id"])

    def test_attachment_download_link_gate(self):
        self._clear_hardening_params()
        self.params.set_param("mcp_server.enabled", "True")
        self.params.set_param(PARAM_ALLOW_DOWNLOAD_LINKS, "False")
        _invalidate_ormcache(self.env)

        att_model = self.env["ir.model"].sudo()._get("ir.attachment")
        gate = self.gates.search([("model_id", "=", att_model.id)], limit=1)
        if gate:
            gate.write({"active": True, "allow_read": True})
        else:
            self.gates.create(
                {
                    "model_id": att_model.id,
                    "active": True,
                    "allow_read": True,
                }
            )
        _invalidate_ormcache(self.env)

        att = self.env["ir.attachment"].create(
            {
                "name": "large.txt",
                "mimetype": "text/plain",
                "datas": base64.b64encode(
                    b"x" * (MAX_INLINE_TEXT_CHARS + 32)
                ).decode("ascii"),
            }
        )

        with self.assertRaisesRegex(UserError, "download links are disabled"):
            self.mixin.read_attachment(attachment_id=att.id, format="link")

        res = self.mixin.read_attachment(attachment_id=att.id)
        structured = res["structuredContent"]
        self.assertTrue(structured["truncated"])
        self.assertNotIn("download_url", structured)
        self.assertNotIn("download_path", structured)
        self.assertIn("disabled", res["content"][0]["text"].lower())


@tagged("post_install", "-at_install")
class TestMcpServerHardeningHttp(common.HttpCase):
    def setUp(self):
        super().setUp()
        self.params = self.env["ir.config_parameter"].sudo()
        self.params.set_param("mcp_server.enabled", "True")
        _invalidate_ormcache(self.env)

    def test_oauth_disabled_by_default_over_http(self):
        self.params.search([("key", "=", PARAM_OAUTH_ENABLED)]).unlink()
        _invalidate_ormcache(self.env)

        resp = self.url_open("/.well-known/oauth-authorization-server")
        self.assertEqual(resp.status_code, 404)

        reg = self.url_open(
            "/mcp/oauth/register",
            json={"redirect_uris": ["https://client.example.com/cb"]},
        )
        self.assertEqual(reg.status_code, 404)

    def test_oauth_dcr_kill_switch_over_http(self):
        self.params.set_param(PARAM_OAUTH_ENABLED, "True")
        self.params.set_param(PARAM_ALLOW_OAUTH_DCR, "False")
        _invalidate_ormcache(self.env)

        meta = self.url_open("/.well-known/oauth-authorization-server")
        self.assertEqual(meta.status_code, 200)
        payload = meta.json()
        self.assertIn("authorization_endpoint", payload)
        self.assertIn("token_endpoint", payload)
        self.assertNotIn("registration_endpoint", payload)

        reg = self.url_open(
            "/mcp/oauth/register",
            json={"redirect_uris": ["https://client.example.com/cb"]},
        )
        self.assertEqual(reg.status_code, 404)
