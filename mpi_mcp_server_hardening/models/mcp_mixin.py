import logging

from odoo import _, api, models
from odoo.exceptions import UserError

from odoo.addons.mcp_server.models.mcp_mixin import MAX_INLINE_TEXT_CHARS

_logger = logging.getLogger(__name__)

_CHATTER_GUARD_NOTE = (
    " External comments (subtype='comment') and explicit partner_ids "
    "notifications are disabled by default unless Allow External Chatter "
    "Comments is enabled in MCP Server settings."
)


class McpMixinHardening(models.AbstractModel):
    _inherit = "mcp.mixin"

    def _mpi_is_external_chatter_allowed(self):
        try:
            return (
                self.env["mcp.enabled.model"]
                .sudo()
                ._mpi_is_external_chatter_allowed()
            )
        except Exception as err:
            _logger.error("Error reading external chatter setting: %s", err)
            return False

    def _mpi_is_attachment_download_links_allowed(self):
        try:
            return (
                self.env["mcp.enabled.model"]
                .sudo()
                ._mpi_is_attachment_download_links_allowed()
            )
        except Exception as err:
            _logger.error("Error reading attachment link setting: %s", err)
            return False

    @api.model
    def _get_mcp_tools(self):
        index = super()._get_mcp_tools()
        post_msg = index.get("post_message")
        if not post_msg:
            return index
        updated = dict(index)
        post_msg_copy = dict(post_msg)
        desc = post_msg_copy.get("description") or ""
        if _CHATTER_GUARD_NOTE not in desc:
            post_msg_copy["description"] = desc + _CHATTER_GUARD_NOTE
        updated["post_message"] = post_msg_copy
        return updated

    @api.model
    def post_message(
        self,
        model,
        record_id,
        body,
        subject=None,
        subtype="note",
        message_type="comment",
        partner_ids=None,
        attachment_ids=None,
        body_is_html=False,
    ):
        self._resolve_model(model)
        self._check_op(model, "write")

        effective_subtype = subtype or "note"
        if isinstance(effective_subtype, str):
            effective_subtype = effective_subtype.strip().lower()

        if not self._mpi_is_external_chatter_allowed():
            if effective_subtype == "comment":
                raise UserError(
                    _(
                        "External chatter comments (subtype='comment') are "
                        "disabled in MCP settings. Use subtype='note' for "
                        "internal notes, or enable Allow External Chatter "
                        "Comments in MCP Server settings."
                    )
                )
            if partner_ids:
                raise UserError(
                    _(
                        "Notifying explicit partner_ids via post_message is "
                        "disabled in MCP settings to prevent unintended "
                        "emails. Omit partner_ids for internal notes, or "
                        "enable Allow External Chatter Comments in MCP Server "
                        "settings."
                    )
                )

        return super().post_message(
            model=model,
            record_id=record_id,
            body=body,
            subject=subject,
            subtype=subtype,
            message_type=message_type,
            partner_ids=partner_ids,
            attachment_ids=attachment_ids,
            body_is_html=body_is_html,
        )

    def _attachment_link_result(self, target, notice=None):
        if not self._mpi_is_attachment_download_links_allowed():
            raise UserError(
                _(
                    "Unauthenticated attachment download links are disabled in "
                    "MCP settings."
                )
            )
        return super()._attachment_link_result(target, notice=notice)

    def _attachment_inline_text(self, target, text, format_used):
        if (
            len(text) > MAX_INLINE_TEXT_CHARS
            and not self._mpi_is_attachment_download_links_allowed()
        ):
            truncated_text = text[:MAX_INLINE_TEXT_CHARS] + "\n\n" + _(
                "[Truncated after %(chars)s characters. Download links are "
                "disabled in MCP settings.]",
                chars=MAX_INLINE_TEXT_CHARS,
            )
            structured = self._attachment_structured(
                target, format_used, text=truncated_text, truncated=True
            )
            return {
                "content": [{"type": "text", "text": truncated_text}],
                "structuredContent": structured,
            }
        return super()._attachment_inline_text(target, text, format_used)
