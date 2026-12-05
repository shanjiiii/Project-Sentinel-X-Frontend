"""
Formatting, HTML helpers, and report export utilities (CSV & PDF) for SENTINEL X.
"""

from __future__ import annotations

import csv
import html
import io
import re
import textwrap
from datetime import datetime, timezone
from typing import Any, Dict, List


SEVERITY_COLORS: Dict[str, str] = {
    "CRITICAL": "#EF4444",
    "HIGH": "#F97316",
    "MEDIUM": "#F59E0B",
    "WARNING": "#F59E0B",
    "LOW": "#10B981",
    "INFO": "#00E5FF",
    "HEALTHY": "#10B981",
    "NOMINAL": "#10B981",
    "DEGRADED": "#F59E0B",
    "OUTAGE": "#EF4444",
    "RECOVERED": "#10B981",
    "SUCCEEDED": "#10B981",
    "FAILED": "#EF4444",
    "MITIGATED": "#00E5FF",
    "ROLLED BACK": "#F97316",
    "ROLLED_BACK": "#F97316",
    "REJECTED": "#94A3B8",
    "AWAITING APPROVAL": "#F59E0B",
    "PENDING": "#F59E0B",
    "APPROVED": "#3B82F6",
    "EXECUTING": "#8B5CF6",
    "VERIFIED": "#10B981",
}


def safe_text(value: Any) -> str:
    """HTML-escape arbitrary text for safe rendering inside styled blocks."""
    return html.escape(str(value if value is not None else ""))


def rich_inline_html(value: Any) -> str:
    """HTML-escape text and render `backtick` spans as styled NEXUS inline code badges."""
    escaped = safe_text(value)
    return re.sub(r"`([^`]+)`", r'<code class="sx-inline-code">\1</code>', escaped)


def status_color(status: str) -> str:
    """Return hex accent color for a status or severity label."""
    return SEVERITY_COLORS.get(str(status).upper().strip(), "#94A3B8")


def badge_html(label: str, color: str | None = None) -> str:
    """Render a compact enterprise status pill."""
    resolved = color or status_color(label)
    return (
        f'<span class="sx-badge" style="color:{resolved};'
        f'border-color:{resolved}55;background:{resolved}18;">'
        f'<span class="sx-badge-dot" style="background:{resolved};"></span>'
        f'{safe_text(label)}</span>'
    )


def format_utc_now() -> str:
    """Return formatted UTC timestamp."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def format_duration_seconds(seconds: int | float) -> str:
    """Human-readable duration formatting."""
    sec = max(0, int(round(seconds)))
    if sec < 60:
        return f"{sec}s"
    mins, rem = divmod(sec, 60)
    if mins < 60:
        return f"{mins}m {rem:02d}s"
    hrs, mins = divmod(mins, 60)
    return f"{hrs}h {mins:02d}m"


def report_to_csv_bytes(reports: List[Dict[str, Any]]) -> bytes:
    """Serialize one or more Post-Incident Reports to UTF-8 CSV bytes."""
    output = io.StringIO()
    fieldnames = [
        "report_id",
        "incident_id",
        "title",
        "severity",
        "status",
        "generated_at",
        "time_to_recover",
        "services_affected",
        "what_happened",
        "why_it_happened",
        "supporting_evidence",
        "recovery_action",
        "approval_details",
        "preventive_recommendations",
    ]
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    for rep in reports:
        writer.writerow(
            {
                "report_id": rep.get("report_id", ""),
                "incident_id": rep.get("incident_id", ""),
                "title": rep.get("title", ""),
                "severity": rep.get("severity", ""),
                "status": rep.get("status", ""),
                "generated_at": rep.get("generated_at", ""),
                "time_to_recover": rep.get("time_to_recover", ""),
                "services_affected": "; ".join(rep.get("services_affected", [])),
                "what_happened": rep.get("what_happened", ""),
                "why_it_happened": rep.get("why_it_happened", ""),
                "supporting_evidence": " | ".join(rep.get("supporting_evidence", [])),
                "recovery_action": rep.get("recovery_action", ""),
                "approval_details": rep.get("approval_details", ""),
                "preventive_recommendations": " | ".join(rep.get("preventive_recommendations", [])),
            }
        )
    return output.getvalue().encode("utf-8")


def _pdf_escape(text: str) -> str:
    """Escape ASCII text for PDF literal strings."""
    ascii_safe = text.encode("latin-1", "replace").decode("latin-1")
    return ascii_safe.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _build_minimal_pdf(lines: List[str]) -> bytes:
    """
    Pure-Python minimal PDF 1.4 generator (multi-page capable).
    Used as an automatic fallback when fpdf2 is not installed.
    """
    lines_per_page = 48
    pages = [lines[i : i + lines_per_page] for i in range(0, max(1, len(lines)), lines_per_page)]

    objects: List[bytes] = []

    # 1: Catalog, 2: Pages, 3: Font
    objects.append(b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")
    page_obj_nums = [4 + idx * 2 for idx in range(len(pages))]
    kids_str = " ".join(f"{num} 0 R" for num in page_obj_nums)
    objects.append(f"2 0 obj\n<< /Type /Pages /Kids [{kids_str}] /Count {len(pages)} >>\nendobj\n".encode("latin-1"))
    objects.append(b"3 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n")

    for idx, page_lines in enumerate(pages):
        page_num = 4 + idx * 2
        content_num = page_num + 1

        stream_cmds = ["BT", "/F1 10 Tf", "48 756 Td", "14 TL"]
        for line_idx, line in enumerate(page_lines):
            escaped = _pdf_escape(line)
            if line_idx == 0:
                stream_cmds.append(f"({escaped}) Tj")
            else:
                stream_cmds.append(f"T* ({escaped}) Tj")
        stream_cmds.append("ET")
        stream_bytes = "\n".join(stream_cmds).encode("latin-1")

        objects.append(
            (
                f"{page_num} 0 obj\n"
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
                f"/Resources << /Font << /F1 3 0 R >> >> /Contents {content_num} 0 R >>\n"
                f"endobj\n"
            ).encode("latin-1")
        )
        objects.append(
            (
                f"{content_num} 0 obj\n"
                f"<< /Length {len(stream_bytes)} >>\nstream\n"
            ).encode("latin-1")
            + stream_bytes
            + b"\nendstream\nendobj\n"
        )

    pdf_buffer = io.BytesIO()
    pdf_buffer.write(b"%PDF-1.4\n")
    offsets: List[int] = [0]
    for obj in objects:
        offsets.append(pdf_buffer.tell())
        pdf_buffer.write(obj)

    xref_pos = pdf_buffer.tell()
    pdf_buffer.write(f"xref\n0 {len(objects) + 1}\n".encode("latin-1"))
    pdf_buffer.write(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        pdf_buffer.write(f"{offset:010d} 00000 n \n".encode("latin-1"))

    pdf_buffer.write(
        (
            f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref_pos}\n%%EOF\n"
        ).encode("latin-1")
    )
    return pdf_buffer.getvalue()


def report_to_pdf_bytes(report: Dict[str, Any]) -> bytes:
    """
    Generate an enterprise Post-Incident Report PDF.
    Uses fpdf2 when available; falls back cleanly to pure-Python PDF 1.4.
    """
    sections = [
        ("OVERVIEW", f"Report ID: {report.get('report_id')}  |  Incident: {report.get('incident_id')}"),
        ("TITLE", str(report.get("title", ""))),
        (
            "METADATA",
            f"Severity: {report.get('severity')}  |  Outcome: {report.get('status')}  |  "
            f"MTTR: {report.get('time_to_recover')}  |  Generated: {report.get('generated_at')}",
        ),
        ("SERVICES AFFECTED", ", ".join(report.get("services_affected", []))),
        ("WHAT HAPPENED", str(report.get("what_happened", ""))),
        ("WHY IT HAPPENED", str(report.get("why_it_happened", ""))),
        ("SUPPORTING EVIDENCE", "\n".join(f"- {item}" for item in report.get("supporting_evidence", []))),
        ("RECOVERY ACTION PERFORMED", str(report.get("recovery_action", ""))),
        ("APPROVAL DETAILS", str(report.get("approval_details", ""))),
        (
            "PREVENTIVE RECOMMENDATIONS",
            "\n".join(f"- {item}" for item in report.get("preventive_recommendations", [])),
        ),
    ]

    try:
        from fpdf import FPDF  # type: ignore

        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 16)
        pdf.cell(0, 10, "SENTINEL X - POST-INCIDENT REPORT", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 9)
        pdf.cell(0, 6, "Intelligent Infrastructure. Autonomous Resilience.", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(4)

        for heading, body in sections:
            pdf.set_font("Helvetica", "B", 11)
            pdf.cell(0, 7, heading, new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("Helvetica", "", 10)
            clean_body = body.encode("latin-1", "replace").decode("latin-1")
            pdf.multi_cell(0, 5.5, clean_body)
            pdf.ln(2)

        raw = pdf.output()
        if isinstance(raw, (bytes, bytearray)):
            return bytes(raw)
        return str(raw).encode("latin-1")
    except Exception:
        lines: List[str] = [
            "SENTINEL X - POST-INCIDENT REPORT",
            "Intelligent Infrastructure. Autonomous Resilience.",
            "=" * 78,
            "",
        ]
        for heading, body in sections:
            lines.append(heading)
            lines.append("-" * len(heading))
            for para in str(body).splitlines():
                wrapped = textwrap.wrap(para, width=82) or [""]
                lines.extend(wrapped)
            lines.append("")
        return _build_minimal_pdf(lines)
