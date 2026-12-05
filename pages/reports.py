"""
Signature Feature 04 — Automated AI Post-Incident Reports (PIR) with PDF & CSV Export.
"""

from __future__ import annotations

from typing import Any, Dict, List

import streamlit as st

from components.metric_cards import render_kpi_card, render_page_banner
from services.api_client import SentinelAPIClient
from services.formatting import (
    badge_html,
    report_to_csv_bytes,
    report_to_pdf_bytes,
    safe_text,
    status_color,
)


def render(client: SentinelAPIClient, health: Dict[str, Any], environment: str) -> None:
    render_page_banner(
        "Post-Incident Reports",
        "Automated Root-Cause Documentation, Audit Trails & Executive PDF / CSV Exports",
        right_badge="SIGNATURE FEATURE 04",
    )

    reports: List[Dict[str, Any]] = st.session_state.get("reports", [])
    if not reports:
        resp = client.get_reports()
        reports = resp.data.get("reports", [])
        st.session_state["reports"] = reports

    f1, f2, f3 = st.columns([3.5, 2.0, 2.0])
    with f1:
        search_text = st.text_input(
            "Search Reports",
            placeholder="Search by PIR ID, incident ID, service, or root cause...",
            key="pir_search",
        ).strip().lower()
    with f2:
        status_filter = st.selectbox("Outcome Status", ["ALL", "RECOVERED", "ROLLED BACK", "MITIGATED"], key="pir_status")
    with f3:
        sev_filter = st.selectbox("Severity", ["ALL", "CRITICAL", "HIGH", "MEDIUM", "LOW"], key="pir_sev")

    filtered = []
    for r in reports:
        if status_filter != "ALL" and r.get("status", "").upper() != status_filter:
            continue
        if sev_filter != "ALL" and r.get("severity", "").upper() != sev_filter:
            continue
        if search_text:
            blob = " ".join(
                [
                    str(r.get("report_id", "")),
                    str(r.get("incident_id", "")),
                    str(r.get("title", "")),
                    " ".join(r.get("services_affected", [])),
                    str(r.get("what_happened", "")),
                    str(r.get("why_it_happened", "")),
                ]
            ).lower()
            if search_text not in blob:
                continue
        filtered.append(r)

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Total Reports", str(len(reports)), f"{len(filtered)} matching filter", "#00E5FF")
    with k2:
        rec_cnt = sum(1 for r in reports if r.get("status") == "RECOVERED")
        render_kpi_card("Verified Recoveries", str(rec_cnt), "Clean SLO restoration", "#10B981")
    with k3:
        rb_cnt = sum(1 for r in reports if r.get("status") == "ROLLED BACK")
        render_kpi_card("Safe Rollbacks", str(rb_cnt), "Zero-downtime reversion", "#F97316")
    with k4:
        render_kpi_card("Export Formats", "PDF + CSV", "Audit-ready compliance", "#8B5CF6")

    if not filtered:
        st.info("No Post-Incident Reports match the selected filters.")
        return

    st.download_button(
        label=f"⬇ Export Filtered Reports ({len(filtered)}) as CSV",
        data=report_to_csv_bytes(filtered),
        file_name="sentinel_x_post_incident_reports.csv",
        mime="text/csv",
        key="pir_bulk_csv",
    )

    options = {
        f"{r['report_id']} · {r['title']} [{r['status']}]": r for r in filtered
    }
    selected_label = st.selectbox("Select Post-Incident Report to Inspect", options=list(options.keys()), key="pir_select")
    rep = options[selected_label]

    sev_col = status_color(rep.get("severity", "INFO"))
    st_col = status_color(rep.get("status", "RECOVERED"))

    with st.container(border=True):
        st.markdown(
            '<div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:10px;border-bottom:1px solid rgba(148,163,184,0.16);padding-bottom:12px;margin-bottom:12px;">'
            f'<div><div class="sx-mono" style="color:#00E5FF;font-size:0.82rem;font-weight:700;">{safe_text(rep["report_id"])} · INCIDENT {safe_text(rep["incident_id"])}</div>'
            f'<h2 style="margin:4px 0 0 0;font-size:1.25rem;color:#F8FAFC;">{safe_text(rep["title"])}</h2>'
            f'<div style="color:#94A3B8;font-size:0.78rem;margin-top:4px;">Generated: {safe_text(rep["generated_at"])} · Time to Recover: <b style="color:#10B981;">{safe_text(rep["time_to_recover"])}</b></div></div>'
            f'<div>{badge_html(rep["severity"], sev_col)} {badge_html(rep["status"], st_col)}</div></div>',
            unsafe_allow_html=True,
        )

        c_a, c_b = st.columns(2)
        with c_a:
            st.markdown("#### 1. Incident Overview & Services Affected")
            svc_badges = " ".join(badge_html(s, "#3B82F6") for s in rep.get("services_affected", []))
            st.markdown(svc_badges, unsafe_allow_html=True)
            st.markdown("#### 2. What Happened?")
            st.write(rep.get("what_happened", ""))
            st.markdown("#### 3. Why It Happened?")
            st.write(rep.get("why_it_happened", ""))
            st.markdown("#### 4. Supporting Evidence")
            for ev in rep.get("supporting_evidence", []):
                st.markdown(f"- {ev}")

        with c_b:
            st.markdown("#### 5. Recovery Action Performed")
            st.info(rep.get("recovery_action", ""))
            st.markdown("#### 6. Approval Details & Outcome")
            st.markdown(f"**Approval Audit:** {rep.get('approval_details', '')}")
            st.markdown(f"**Outcome:** `{rep.get('status', '')}` · **Time Taken to Recover:** `{rep.get('time_to_recover', '')}`")
            st.markdown("#### 7. Preventive Recommendations")
            for rec_item in rep.get("preventive_recommendations", []):
                st.markdown(f"- {rec_item}")

    dl1, dl2, _ = st.columns([1.8, 1.8, 5.4])
    with dl1:
        pdf_bytes = report_to_pdf_bytes(rep)
        st.download_button(
            label="✦ Export Report (PDF)",
            data=pdf_bytes,
            file_name=f"{rep['report_id']}.pdf",
            mime="application/pdf",
            type="primary",
            key=f"dl_pdf_{rep['report_id']}",
            width="stretch",
        )
    with dl2:
        csv_bytes = report_to_csv_bytes([rep])
        st.download_button(
            label="▤ Export Report (CSV)",
            data=csv_bytes,
            file_name=f"{rep['report_id']}.csv",
            mime="text/csv",
            key=f"dl_csv_{rep['report_id']}",
            width="stretch",
        )
