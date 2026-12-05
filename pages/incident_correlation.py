"""
Signature Feature 01 — AI Incident Correlation & Root-Cause Probability Mapping.
"""

from __future__ import annotations

from typing import Any, Dict

import streamlit as st

from components.charts import build_correlation_radar_chart, build_probability_bar_chart
from components.incident_timeline import render_correlated_event_timeline
from components.metric_cards import render_kpi_grid, render_page_banner
from components.service_graph import build_service_dependency_graph
from services.api_client import SentinelAPIClient
from services.formatting import badge_html, rich_inline_html, safe_text


def render(client: SentinelAPIClient, health: Dict[str, Any], environment: str) -> None:
    render_page_banner(
        "AI Incident Correlation",
        "Alert Clustering, Service Dependency Blast-Radius & Probabilistic Root-Cause Analysis",
        right_badge="SIGNATURE FEATURE 01",
    )

    corr_resp = client.get_correlations()
    services_resp = client.get_services()
    clusters = corr_resp.data["clusters"]
    services = services_resp.data["services"]

    st.markdown(
        '<div class="sx-guardrail-banner">'
        '<b>Epistemic Correlation Policy:</b> SENTINEL X groups simultaneous symptoms using temporal proximity, '
        'service topology, metric coupling, and event similarity. Correlation probabilities represent statistical '
        'likelihoods backed by telemetry—never claimed as proven causation without direct execution-level verification.</div>',
        unsafe_allow_html=True,
    )

    options = {f"{c['incident_id']} — {c['title']} ({c['severity']})": c for c in clusters}
    selected_label = st.selectbox("Select Correlated Parent Incident", options=list(options.keys()), key="corr_select")
    cluster = options[selected_label]

    top_prob = cluster["root_cause_probabilities"][0]
    conf_score = cluster.get("confidence_score", top_prob["probability"])
    render_kpi_grid(
        [
            {"label": "Parent Incident", "value": cluster["incident_id"], "delta": f"{cluster['status']} · Confidence {conf_score}%", "delta_color": "#00E5FF"},
            {"label": "Correlated Child Alerts", "value": str(len(cluster["child_alerts"])), "delta": cluster["noise_reduction"], "delta_color": "#8B5CF6"},
            {"label": "Primary Suspect Node", "value": cluster["root_cause_candidate"], "delta": f"{top_prob['probability']}% ranked likelihood", "delta_color": "#EF4444"},
            {"label": "Affected Services", "value": str(len(cluster["affected_services"])), "delta": ", ".join(cluster["affected_services"][:2]) + "...", "delta_color": "#F59E0B"},
        ]
    )

    g_col, p_col = st.columns([1.3, 1.0])
    with g_col:
        with st.container(border=True):
            st.markdown('<div class="sx-section-title">⟁ Interactive Service Dependency & Blast-Radius Map</div>', unsafe_allow_html=True)
            fig_graph = build_service_dependency_graph(
                services=services,
                highlighted_services=cluster["affected_services"],
                root_cause_service=cluster["root_cause_candidate"],
                height=395,
            )
            st.plotly_chart(fig_graph, width="stretch", config={"displayModeBar": False})
            st.caption("★ denotes highest-probability root-cause candidate. Red edges highlight correlated impact propagation.")

    with p_col:
        with st.container(border=True):
            st.markdown('<div class="sx-section-title">◎ Root-Cause Probability Scores</div>', unsafe_allow_html=True)
            st.plotly_chart(build_probability_bar_chart(cluster["root_cause_probabilities"]), width="stretch", config={"displayModeBar": False})
            for hyp in cluster["root_cause_probabilities"]:
                h_html = (
                    '<div style="padding:8px 10px;border-radius:9px;background:rgba(15,23,42,0.7);'
                    'border:1px solid rgba(148,163,184,0.16);margin-bottom:6px;font-size:0.79rem;">'
                    f'<div style="display:flex;justify-content:space-between;"><b style="color:#F8FAFC;">{safe_text(hyp["hypothesis"])}</b>'
                    f'<span style="color:#00E5FF;font-weight:700;">{hyp["probability"]}%</span></div>'
                    f'<div style="color:#94A3B8;margin-top:3px;">Evidence: {safe_text(hyp["evidence"])}</div></div>'
                )
                st.markdown(h_html, unsafe_allow_html=True)

    # AI Explanation, Weighted Correlation Radar & Supporting Evidence
    exp_col, radar_col, ev_col = st.columns([1.2, 0.9, 1.1])
    with exp_col:
        with st.container(border=True):
            st.markdown('<div class="sx-section-title">✦ AI Correlation Analysis & Impact</div>', unsafe_allow_html=True)
            st.markdown(
                f'<div style="font-size:0.85rem;color:#E2E8F0;line-height:1.55;margin-bottom:10px;">'
                f'<b style="color:#00E5FF;">Explanation ({safe_text(cluster.get("ai_attribution", "rule_based"))}):</b> '
                f'{rich_inline_html(cluster["ai_explanation"])}</div>'
                f'<div style="font-size:0.83rem;color:#FDE68A;line-height:1.5;padding:10px;border-radius:9px;'
                f'background:rgba(245,158,11,0.09);border:1px solid rgba(245,158,11,0.28);">'
                f'<b>Operational Impact:</b> {safe_text(cluster["impact_assessment"])}</div>'
                f'<div style="font-size:0.76rem;color:#C4B5FD;margin-top:10px;">{safe_text(cluster["causation_disclaimer"])}</div>',
                unsafe_allow_html=True,
            )

    with radar_col:
        with st.container(border=True):
            st.markdown('<div class="sx-section-title">⬡ Weighted Correlation Model</div>', unsafe_allow_html=True)
            breakdown = cluster.get("scoring_breakdown", {})
            st.plotly_chart(build_correlation_radar_chart(breakdown), width="stretch", config={"displayModeBar": False})

    with ev_col:
        with st.container(border=True):
            st.markdown('<div class="sx-section-title">▤ Supporting Telemetry Evidence</div>', unsafe_allow_html=True)
            for ev in cluster["supporting_evidence"]:
                st.markdown(f"- {ev}")
            affected_badges = " ".join(badge_html(svc, "#3B82F6") for svc in cluster["affected_services"])
            st.markdown(f'<div style="margin-top:10px;"><span style="font-size:0.76rem;color:#94A3B8;">Affected Services:</span><br>{affected_badges}</div>', unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown('<div class="sx-section-title">⏱ Parent Incident → Child Alert Propagation Timeline</div>', unsafe_allow_html=True)
        render_correlated_event_timeline(cluster["child_alerts"])
        if st.button("Proceed to Autonomous Recovery Control →", type="primary", key="corr_to_rec", width="stretch"):
            st.session_state["current_page"] = "autonomous_recovery"
            st.rerun()
