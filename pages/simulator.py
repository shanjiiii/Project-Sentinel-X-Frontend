"""
Signature Feature 03 — What-If Infrastructure Failure Simulator.
"""

from __future__ import annotations

from typing import Any, Dict

import streamlit as st

from components.charts import build_before_after_chart, build_simulation_trajectory_chart
from components.metric_cards import render_kpi_card, render_page_banner
from services.api_client import SentinelAPIClient
from services.formatting import badge_html, safe_text, status_color
from services.simulation_engine import SIMULATION_SCENARIOS


def render(client: SentinelAPIClient, health: Dict[str, Any], environment: str) -> None:
    render_page_banner(
        "What-If Failure Simulator",
        "Isolated Resilience Chaos Laboratory — Test Cascade Correlation & Recovery Before Production Impact",
        right_badge="SIGNATURE FEATURE 03",
    )

    st.markdown(
        '<div class="sx-sim-banner">'
        'SIMULATION SANDBOX NOTICE: All metrics, alerts, correlations, and recovery trajectories generated on this '
        'page are 100% SYNTHETIC SIMULATED DATA and do not mutate or impact real infrastructure.</div>',
        unsafe_allow_html=True,
    )

    services_resp = client.get_services()
    service_ids = [s["id"] for s in services_resp.data["services"]]

    with st.container(border=True):
        c1, c2, c3, c4 = st.columns([2.2, 2.0, 2.0, 1.8], vertical_alignment="bottom")
        with c1:
            scenario = st.selectbox(
                "Failure Scenario",
                options=list(SIMULATION_SCENARIOS.keys()),
                key="sim_scenario_select",
            )
            default_target = SIMULATION_SCENARIOS[scenario]["default_target"]
            if st.session_state.get("sim_last_scenario") != scenario or "sim_target_select" not in st.session_state:
                st.session_state["sim_last_scenario"] = scenario
                st.session_state["sim_target_select"] = (
                    default_target if default_target in service_ids else service_ids[0]
                )
        with c2:
            target_service = st.selectbox("Target Node", options=service_ids, key="sim_target_select")
        with c3:
            intensity_label = st.select_slider(
                "Fault Intensity",
                options=["Low (0.6x)", "Moderate (1.0x)", "Severe (1.25x)", "Catastrophic (1.45x)"],
                value="Moderate (1.0x)",
                key="sim_intensity_slider",
            )
            intensity_map = {
                "Low (0.6x)": 0.6,
                "Moderate (1.0x)": 1.0,
                "Severe (1.25x)": 1.25,
                "Catastrophic (1.45x)": 1.45,
            }
            intensity = intensity_map[intensity_label]
        with c4:
            launch = st.button("⚗ Launch Simulation", type="primary", key="sim_launch_btn", width="stretch")

    if launch or "last_simulation" not in st.session_state:
        resp = client.run_simulation(scenario=scenario, intensity=intensity, target_service=target_service)
        st.session_state["last_simulation"] = resp.data

    sim = st.session_state["last_simulation"]
    before = sim["before_metrics"]
    peak = sim["peak_metrics"]
    after = sim["after_metrics"]

    st.markdown(
        f'<div class="sx-panel" style="border-left:3px solid #F59E0B;">'
        f'<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">'
        f'<div><b style="color:#FCD34D;">SIMULATED SCENARIO:</b> <span style="color:#F8FAFC;font-weight:700;">{safe_text(sim["scenario"])}</span>'
        f' · Target: <code>{safe_text(sim["target_service"])}</code> · Intensity: <b>{sim["intensity"]}x</b></div>'
        f'{badge_html("SIMULATED DATA ONLY", "#F59E0B")}</div>'
        f'<div style="color:#CBD5E1;font-size:0.84rem;margin-top:6px;">{safe_text(sim["fault_summary"])}</div></div>',
        unsafe_allow_html=True,
    )

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card(
            "Health Score (Peak -> Post)",
            f"{peak['health_score']} -> {after['health_score']}",
            delta=f"Baseline was {before['health_score']}",
            delta_color="#10B981",
        )
    with k2:
        render_kpi_card(
            "CPU Peak -> Recovered",
            f"{peak['cpu_pct']}% -> {after['cpu_pct']}%",
            delta=f"Baseline {before['cpu_pct']}%",
            delta_color="#00E5FF",
        )
    with k3:
        render_kpi_card(
            "Latency Peak -> Recovered",
            f"{peak['latency_ms']}ms -> {after['latency_ms']}ms",
            delta=f"Baseline {before['latency_ms']}ms",
            delta_color="#8B5CF6",
        )
    with k4:
        render_kpi_card(
            "Error Rate Peak -> Post",
            f"{peak['error_rate_pct']}% -> {after['error_rate_pct']}%",
            delta=f"{len(sim['alerts'])} synthetic alerts correlated",
            delta_color="#F59E0B",
        )

    c_left, c_right = st.columns(2)
    with c_left:
        with st.container(border=True):
            st.markdown('<div class="sx-section-title">◈ Simulated Cascade & Recovery Trajectory</div>', unsafe_allow_html=True)
            st.plotly_chart(build_simulation_trajectory_chart(sim["trajectory"]), width="stretch", config={"displayModeBar": False})

    with c_right:
        with st.container(border=True):
            st.markdown('<div class="sx-section-title">▤ Before / During Fault / After Recovery Comparison</div>', unsafe_allow_html=True)
            st.plotly_chart(build_before_after_chart(before, peak, after), width="stretch", config={"displayModeBar": False})

    p_col, a_col = st.columns([1.35, 1.0])
    with p_col:
        with st.container(border=True):
            st.markdown('<div class="sx-section-title">⚡ 8-Stage Autonomous Response Walkthrough (Simulated)</div>', unsafe_allow_html=True)
            for ph in sim["phases"]:
                ph_html = (
                    '<div style="padding:8px 11px;border-radius:9px;background:rgba(15,23,42,0.72);'
                    'border:1px solid rgba(56,189,248,0.16);margin-bottom:7px;">'
                    f'<div style="font-size:0.78rem;font-weight:700;color:#00E5FF;">{safe_text(ph["phase"])}</div>'
                    f'<div style="font-size:0.81rem;color:#E2E8F0;margin-top:2px;">{safe_text(ph["detail"])}</div></div>'
                )
                st.markdown(ph_html, unsafe_allow_html=True)

    with a_col:
        with st.container(border=True):
            st.markdown('<div class="sx-section-title">⟁ Simulated Alerts & Blast Radius</div>', unsafe_allow_html=True)
            affected = " ".join(badge_html(s, "#F97316") for s in sim["affected_services"])
            st.markdown(f'<div style="margin-bottom:10px;"><span style="font-size:0.76rem;color:#94A3B8;">Affected Services:</span><br>{affected}</div>', unsafe_allow_html=True)
            for al in sim["alerts"]:
                col = status_color(al["severity"])
                al_html = (
                    f'<div style="padding:8px 10px;border-radius:9px;border-left:3px solid {col};'
                    'background:rgba(15,23,42,0.72);margin-bottom:7px;font-size:0.80rem;">'
                    f'<div style="display:flex;justify-content:space-between;"><b class="sx-mono" style="color:#F8FAFC;">{safe_text(al["alert_id"])}</b>'
                    f'{badge_html(al["severity"], col)}</div>'
                    f'<div style="color:#E2E8F0;margin-top:3px;">{safe_text(al["title"])}</div>'
                    f'<div style="color:#94A3B8;font-size:0.74rem;">Service: <code>{safe_text(al["service"])}</code> · Metric: <code>{safe_text(al["metric"])}</code></div></div>'
                )
                st.markdown(al_html, unsafe_allow_html=True)
