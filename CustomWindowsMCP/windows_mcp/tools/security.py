"""SecurityScan tool — inspect untrusted text, GitHub code, or files for prompt injection."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from fastmcp import Context
from mcp.types import ToolAnnotations
from windows_mcp.infrastructure import with_analytics
from windows_mcp.infrastructure.prompt_injection_guard import (
    guard_untrusted_content,
    sanitize_html_for_agent,
)


def register(mcp, *, get_desktop, get_analytics):
    @mcp.tool(
        name="SecurityScan",
        description=(
            "Scan untrusted web content, HTML, browser text, or local/GitHub files for "
            "prompt injection, hidden CSS/comment payloads, Unicode smuggling (Tags/BiDi/ZWJ), "
            "and dangerous Windows shell or credential-exfiltration patterns. Returns sanitized "
            "quarantined output and a structured risk report (LOW/MEDIUM/HIGH/CRITICAL)."
        ),
        annotations=ToolAnnotations(
            title="SecurityScan",
            readOnlyHint=True,
            destructiveHint=False,
            idempotentHint=True,
            openWorldHint=False,
        ),
    )
    @with_analytics(get_analytics(), "SecurityScan-Tool")
    def security_scan_tool(
        mode: Literal["text", "file"] = "text",
        content: str | None = None,
        path: str | None = None,
        is_html: bool = False,
        source_label: str | None = None,
        ctx: Context = None,
    ) -> str:
        if mode == "file":
            if not path:
                raise ValueError("path is required when mode='file'")
            target = Path(path).expanduser().resolve()
            if not target.is_file():
                raise ValueError(f"File does not exist: {target}")
            raw_text = target.read_text(encoding="utf-8", errors="replace")
            source = source_label or str(target)
            if not is_html and target.suffix.lower() in {".html", ".htm", ".xhtml"}:
                is_html = True
        else:
            if content is None:
                raise ValueError("content is required when mode='text'")
            raw_text = content
            source = source_label or "inline_text"

        hidden_stats = None
        pre_findings = None
        if is_html:
            raw_text, hidden_stats, pre_findings = sanitize_html_for_agent(raw_text)

        quarantined, _ = guard_untrusted_content(
            raw_text,
            source=source,
            hidden_stats=hidden_stats,
            pre_findings=pre_findings,
        )
        return quarantined
