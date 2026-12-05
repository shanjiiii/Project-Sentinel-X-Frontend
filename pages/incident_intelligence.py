"""
Incident Intelligence — Historical Alert Analytics, Noise Reduction & Explorer.
"""

from __future__ import annotations

from typing import Any, Dict

import pandas as pd
import plotly.express as px
import streamlit as st

from components.metric_cards import render_kpi_card, render_page_banner
from services.api_client import SentinelAPIClient
from services.formatting import badge_html, safe_text, status_color


def render(client: SentinelAPIClient, health: Dict[str, Any], environment: str) -> None:
    render_page_banner(
        "Incident Intelligence",
        "Cross-Cluster Incident Telemetry, Alert Consolidation Efficiency & Root-Domain Trends",
        right_badge="GOVERNANCE & ANALYTICS",
    )

    inc_resp = client.get_incidents()
    corr_resp = client.get_correlations()
    incidents = inc_resp.data["incidents"]
    clusters = corr_resp.data["clusters"]

    all_alerts = []
    for cl in clusters:
        for al in cl["child_alerts"]:
            row = dict(al)
            row["parent_incident"] = cl["incident_id"]
            all_alerts.append(row)

    total_raw_alerts = len(all_alerts)
    total_incidents = len(incidents)
    consolidation_pct = round((1 - total_incidents / max(total_raw_alerts, 1)) * 100.0, 1)

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Active Parent Incidents", str(total_incidents), "Across 12 services", "#00E5FF")
    with k2:
        render_kpi_card("Correlated Child Alerts", str(total_raw_alerts), "Deduplicated in real time", "#8B5CF6")
    with k3:
        render_kpi_card("Alert Noise Reduction", f"{consolidation_pct}%", f"{total_raw_alerts} alerts -> {total_incidents} incidents", "#10B981")
    with k4:
        render_kpi_card("Top Root-Cause Domain", "Data / Storage", "PostgreSQL Primary contention", "#EF4444")

    c_left, c_right = st.columns(2)
    with c_left:
        with st.container(border=True):
            st.markdown('<div class="sx-section-title">▤ Alerts by Service & Severity</div>', unsafe_allow_html=True)
            al_df = pd.DataFrame(all_alerts)
            fig = px.histogram(
                al_df,
                x="service",
                color="severity",
                color_discrete_map={"CRITICAL": "#EF4444", "HIGH": "#F97316", "MEDIUM": "#F59E0B", "LOW": "#10B981"},
            )
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(9,15,31,0.45)",
                font=dict(color="#CBD5E1", size=11),
                height=275,
                margin=dict(l=12, r=12, t=18, b=16),
                legend=dict(orientation="h", y=1.08, x=0, bgcolor="rgba(0,0,0,0)"),
            )
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

    with c_right:
        with st.container(border=True):
            st.markdown('<div class="sx-section-title">◎ Weekly MTTR Improvement (Minutes)</div>', unsafe_allow_html=True)
            mttr_trend = pd.DataFrame(
                {
                    "Week": ["W-5", "W-4", "W-3", "W-2", "W-1", "Current"],
                    "Manual Triage (min)": [14.2, 13.8, 12.9, 13.4, 12.1, 11.8],
                    "Sentinel X Autonomous (min)": [6.4, 5.1, 4.3, 3.8, 3.5, 3.2],
                }
            )
            fig2 = px.line(
                mttr_trend,
                x="Week",
                y=["Manual Triage (min)", "Sentinel X Autonomous (min)"],
                markers=True,
                color_discrete_map={"Manual Triage (min)": "#64748B", "Sentinel X Autonomous (min)": "#00E5FF"},
            )
            fig2.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(9,15,31,0.45)",
                font=dict(color="#CBD5E1", size=11),
                height=275,
                margin=dict(l=12, r=12, t=18, b=16),
                legend=dict(orientation="h", y=1.08, x=0, bgcolor="rgba(0,0,0,0)"),
            )
            st.plotly_chart(fig2, width="stretch", config={"displayModeBar": False})

    with st.container(border=True):
        st.markdown('<div class="sx-section-title">◈ Active Incident & Alert Explorer</div>', unsafe_allow_html=True)
        f1, f2 = st.columns([2, 4])
        with f1:
            sev_filter = st.selectbox("Filter Severity", ["ALL", "CRITICAL", "HIGH", "MEDIUM", "LOW"], key="intel_sev")
        with f2:
            q = st.text_input("Search Incident or Service", placeholder="Filter by ID, service, or alert title...", key="intel_q").strip().lower()

        for inc in incidents:
            if sev_filter != "ALL" and inc["severity"] != sev_filter:
                continue
            if q and q not in inc["id"].lower() and q not in inc["title"].lower() and q not in inc["root_cause_service"].lower():
                continue

            col = status_color(inc["severity"])
            card_html = (
                f'<div style="padding:11px 14px;border-radius:10px;border:1px solid rgba(148,163,184,0.16);'
                f'border-left:3px solid {col};background:rgba(15,23,42,0.72);margin-bottom:8px;">'
                '<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">'
                f'<div><span class="sx-mono" style="color:#00E5FF;font-weight:700;">{safe_text(inc["id"])}</span> '
                f'<b style="color:#F8FAFC;margin-left:6px;">{safe_text(inc["title"])}</b></div>'
                f'<div>{badge_html(inc["severity"], col)} {badge_html(inc["status"], "#3B82F6")}</div></div>'
                f'<div style="font-size:0.81rem;color:#CBD5E1;margin-top:5px;">{safe_text(inc["impact_assessment"])}</div>'
                f'<div style="font-size:0.75rem;color:#94A3B8;margin-top:4px;">Root Candidate: <code>{safe_text(inc["root_cause_service"])}</code> '
                f'({inc["top_probability"]}%) · Correlated Alerts: <b>{inc["alert_count"]}</b> · Detected: {safe_text(inc["detected_at"])}</div></div>'
            )
            st.markdown(card_html, unsafe_allow_html=True)

        with st.expander("View Raw Correlated Alert Ledger"):
            st.dataframe(pd.DataFrame(all_alerts), width="stretch", hide_index=True)
