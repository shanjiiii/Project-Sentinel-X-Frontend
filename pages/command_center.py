"""
Command Center — Primary Enterprise Operations Dashboard for SENTINEL X.
Supports real-time auto-streaming fragment updates, real psutil host telemetry,
interactive live incident injection, and full-stack topology visualization.
"""

from __future__ import annotations

from typing import Any, Dict

import pandas as pd
import streamlit as st

from components.charts import (
    build_latency_percentiles_chart,
    build_network_error_chart,
    build_resource_utilization_chart,
)
from components.metric_cards import render_kpi_grid, render_page_banner
from components.service_graph import build_service_dependency_graph
from services.api_client import SentinelAPIClient, invalidate_read_cache
from services.formatting import badge_html, format_duration_seconds, rich_inline_html, safe_text, status_color


def _render_live_telemetry_section(
    client: SentinelAPIClient,
    health: Dict[str, Any],
    window: str,
) -> None:
    """Render live KPIs, host telemetry strip, charts, topology, and incident feeds."""
    tick = st.session_state.get("telemetry_tick", 0)
    live_health_resp = client.get_health(environment=st.session_state.get("environment", "PROD-US-EAST-1"))
    live_health = live_health_resp.data if (live_health_resp.ok and isinstance(live_health_resp.data, dict)) else health

    metrics_resp = client.get_metrics(window=window, tick=tick)
    services_resp = client.get_services()
    corr_resp = client.get_correlations()
    host_resp = client.get_host_telemetry()

    metrics_df = pd.DataFrame(metrics_resp.data["series"])
    services = services_resp.data["services"]
    clusters = corr_resp.data["clusters"]
    host_info = host_resp.data if host_resp.ok else {}

    # Row 1: Core Autonomous Operations KPIs
    hs = float(live_health.get("health_score", 84.2))
    mttr_s = int(live_health.get("mttr_seconds", 194))
    render_kpi_grid(
        [
            {
                "label": "Infra Health Score",
                "value": f"{hs:.1f}/100",
                "delta": "-4.1 pts vs 1h baseline" if hs < 90 else "SLO nominal",
                "delta_color": "#F59E0B" if hs < 90 else "#10B981",
            },
            {
                "label": "Monitored Services",
                "value": f"{live_health.get('monitored_services', len(services))}",
                "delta": f"{live_health.get('healthy_services', 9)} healthy · {live_health.get('critical_services', 1)} critical",
                "delta_color": "#00E5FF",
            },
            {
                "label": "Active Incidents",
                "value": f"{live_health.get('active_incidents', len(clusters))}",
                "delta": f"{sum(len(c['child_alerts']) for c in clusters)} alerts -> {len(clusters)} clusters",
                "delta_color": "#F97316",
                "accent_color": "#F97316",
            },
            {
                "label": "Critical Alerts",
                "value": f"{live_health.get('critical_alerts', 4)}",
                "delta": "Correlated root-cause triage",
                "delta_color": "#EF4444",
                "accent_color": "#EF4444",
            },
            {
                "label": "Recovery Success",
                "value": f"{live_health.get('recovery_success_rate', 96.8):.1f}%",
                "delta": "Audit-verified execution",
                "delta_color": "#10B981",
                "accent_color": "#10B981",
            },
            {
                "label": "Mean Time to Recover",
                "value": format_duration_seconds(mttr_s),
                "delta": "-38% vs manual triage",
                "delta_color": "#10B981",
                "accent_color": "#8B5CF6",
            },
        ]
    )

    # Row 2: Infrastructure Utilization & SLA Strip
    latest = metrics_df.iloc[-1]
    render_kpi_grid(
        [
            {"label": "Fleet CPU Avg", "value": f"{latest['cpu_pct']:.1f}%", "delta": "Simulated fleet average", "delta_color": "#94A3B8"},
            {"label": "Fleet Memory Avg", "value": f"{latest['memory_pct']:.1f}%", "delta": "Pool Alpha elevated", "delta_color": "#F59E0B"},
            {"label": "Fleet Disk Avg", "value": f"{latest['disk_pct']:.1f}%", "delta": "NVMe tier nominal", "delta_color": "#10B981"},
            {"label": "Network Throughput", "value": f"{latest['network_gbps']:.2f} Gbps", "delta": "Ingress + east-west", "delta_color": "#00E5FF"},
            {"label": "API Latency (p95)", "value": f"{latest['latency_p95_ms']:.0f} ms", "delta": "SLA target <= 300ms", "delta_color": "#EF4444"},
            {"label": "Service Availability", "value": f"{latest['availability_pct']:.2f}%", "delta": "30d rolling SLA 99.94%", "delta_color": "#10B981"},
        ]
    )

    # Live Local Host Hardware Card (Real psutil telemetry vs simulated fleet)
    if host_info and host_info.get("origin") == "host_psutil":
        host_html = (
            '<div class="sx-panel" style="padding:10px 15px;border-left:3px solid #10B981;margin-bottom:12px;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;">'
            f'<div style="font-size:0.82rem;"><b style="color:#10B981;">LIVE LOCAL HOST TELEMETRY (psutil · Non-Simulated):</b> '
            f'<span style="color:#F8FAFC;">CPU <b>{host_info.get("cpu_pct", 0)}%</b> ({host_info.get("cpu_cores_logical", 0)} threads) · '
            f'RAM <b>{host_info.get("ram_used_gb", 0)} / {host_info.get("ram_total_gb", 0)} GB</b> ({host_info.get("memory_pct", 0)}%) · '
            f'Disk <b>{host_info.get("disk_used_gb", 0)} / {host_info.get("disk_total_gb", 0)} GB</b> ({host_info.get("disk_pct", 0)}%)</span></div>'
            f'{badge_html("REAL HARDWARE SENSOR", "#10B981")}</div></div>'
        )
        st.markdown(host_html, unsafe_allow_html=True)

    if "last_ws_frame" in st.session_state:
        ws_meta = st.session_state["last_ws_frame"]
        frame = ws_meta.get("frame", {})
        st.caption(
            f"WebSocket Telemetry Frame (`{ws_meta.get('source', 'mock_ws_emulation')}`) · "
            f"TS `{frame.get('timestamp', 'now')}` · CPU `{frame.get('cpu_pct', 0)}%` · "
            f"p95 `{frame.get('latency_p95_ms', 0)}ms`"
        )

    # Row 3: Real-time Metric Charts
    ch_left, ch_right = st.columns(2)
    with ch_left:
        with st.container(border=True):
            st.markdown('<div class="sx-section-title">◈ Compute & Storage Telemetry</div>', unsafe_allow_html=True)
            st.plotly_chart(build_resource_utilization_chart(metrics_df), width="stretch", config={"displayModeBar": False})
    with ch_right:
        with st.container(border=True):
            st.markdown('<div class="sx-section-title">⚡ API Latency Distribution (p50 / p95 / p99)</div>', unsafe_allow_html=True)
            st.plotly_chart(build_latency_percentiles_chart(metrics_df), width="stretch", config={"displayModeBar": False})

    # Row 4: Topology Map + Throughput/Error Chart
    topo_col, net_col = st.columns([1.35, 1.0])
    with topo_col:
        with st.container(border=True):
            st.markdown('<div class="sx-section-title">⟁ Live Infrastructure Topology & Blast Radius</div>', unsafe_allow_html=True)
            primary_cluster = clusters[0]
            fig_topo = build_service_dependency_graph(
                services=services,
                highlighted_services=primary_cluster["affected_services"],
                root_cause_service=primary_cluster["root_cause_candidate"],
                height=330,
            )
            st.plotly_chart(fig_topo, width="stretch", config={"displayModeBar": False})

    with net_col:
        with st.container(border=True):
            st.markdown('<div class="sx-section-title">⬡ Throughput vs. HTTP Error Rate</div>', unsafe_allow_html=True)
            st.plotly_chart(build_network_error_chart(metrics_df), width="stretch", config={"displayModeBar": False})

    # Row 5: Incident Activity Feed | Recent Recovery Operations | AI Operational Insights
    col_feed, col_rec, col_ai = st.columns(3)

    with col_feed:
        with st.container(border=True):
            st.markdown('<div class="sx-section-title">▤ Active Incident Feed</div>', unsafe_allow_html=True)
            for c in clusters[:4]:
                sev = c["severity"]
                col = status_color(sev)
                item_html = (
                    f'<div style="padding:9px 11px;border-radius:10px;border:1px solid rgba(148,163,184,0.14);'
                    f'border-left:3px solid {col};background:rgba(15,23,42,0.65);margin-bottom:8px;">'
                    f'<div style="display:flex;justify-content:space-between;align-items:center;">'
                    f'<span class="sx-mono" style="font-size:0.74rem;color:#00E5FF;font-weight:700;">{safe_text(c["incident_id"])}</span>'
                    f'{badge_html(sev, col)}</div>'
                    f'<div style="font-size:0.83rem;font-weight:600;color:#F8FAFC;margin-top:4px;">{safe_text(c["title"])}</div>'
                    f'<div style="font-size:0.74rem;color:#94A3B8;margin-top:3px;">{safe_text(c["noise_reduction"])}</div>'
                    '</div>'
                )
                st.markdown(item_html, unsafe_allow_html=True)
            if st.button("Inspect Correlation Graph →", key="cc_goto_corr", width="stretch"):
                st.session_state["current_page"] = "incident_correlation"
                st.rerun()

    with col_rec:
        with st.container(border=True):
            st.markdown('<div class="sx-section-title">⚡ Recent & Queued Recoveries</div>', unsafe_allow_html=True)
            actions = st.session_state.get("recovery_actions", [])
            for act in actions[:4]:
                st_label = act["status"]
                col = status_color(st_label)
                act_html = (
                    f'<div style="padding:9px 11px;border-radius:10px;border:1px solid rgba(148,163,184,0.14);'
                    f'background:rgba(15,23,42,0.65);margin-bottom:8px;">'
                    f'<div style="display:flex;justify-content:space-between;align-items:center;">'
                    f'<span class="sx-mono" style="font-size:0.74rem;color:#C4B5FD;font-weight:700;">{safe_text(act["action_id"])} · {safe_text(act["target_service"])}</span>'
                    f'{badge_html(st_label, col)}</div>'
                    f'<div style="font-size:0.80rem;color:#E2E8F0;margin-top:4px;">{safe_text(act["recommended_action"][:95])}...</div>'
                    f'<div style="font-size:0.73rem;color:#94A3B8;margin-top:3px;">Risk Score: <b>{act["risk_score"]}/100</b> ({safe_text(act["risk_classification"])})</div>'
                    '</div>'
                )
                st.markdown(act_html, unsafe_allow_html=True)
            if st.button("Open Recovery Control Center →", key="cc_goto_rec", width="stretch"):
                st.session_state["current_page"] = "autonomous_recovery"
                st.rerun()

    with col_ai:
        with st.container(border=True):
            st.markdown('<div class="sx-section-title">◎ AI Operational Insights</div>', unsafe_allow_html=True)
            insights = [
                ("Correlation Engine", "5 simultaneous alerts across Auth, Checkout, and Gateway map with 84% probability to `postgres-primary-01` lock contention."),
                ("Predictive Radar", "`k8s-worker-pool-a` memory rising steadily across observed history. Threshold breach projected in forecast window."),
                ("Resilience Posture", "All medium/high-risk mitigations remain gated behind human approval with dry-run defaults & verified rollback plans."),
            ]
            for title_i, body_i in insights:
                ins_html = (
                    '<div style="padding:9px 11px;border-radius:10px;border:1px solid rgba(0,229,255,0.18);'
                    'background:rgba(0,229,255,0.05);margin-bottom:8px;">'
                    f'<div style="font-size:0.75rem;font-weight:700;color:#00E5FF;text-transform:uppercase;letter-spacing:0.06em;">{safe_text(title_i)}</div>'
                    f'<div style="font-size:0.80rem;color:#CBD5E1;margin-top:3px;line-height:1.4;">{rich_inline_html(body_i)}</div>'
                    '</div>'
                )
                st.markdown(ins_html, unsafe_allow_html=True)
            if st.button("Launch Predictive Radar →", key="cc_goto_pred", width="stretch"):
                st.session_state["current_page"] = "predictive_radar"
                st.rerun()


def render(client: SentinelAPIClient, health: Dict[str, Any], environment: str) -> None:
    render_page_banner(
        "NEXUS Command Center",
        f"Autonomous Operations & Telemetry Overview · Environment: {environment}",
        right_badge="LIVE STREAM READY" if health.get("data_source") == "backend" else "DEMO TELEMETRY",
    )

    if "cc_toast" in st.session_state:
        st.success(st.session_state.pop("cc_toast"))

    c_win, c_ws, c_inj, c_rst, c_auto = st.columns([1.8, 2.2, 2.2, 1.8, 2.0], vertical_alignment="bottom")
    with c_win:
        window = st.selectbox(
            "Telemetry Window",
            options=["15m", "1h", "6h", "24h"],
            index=1,
            key="cc_window_select",
        )
    with c_ws:
        if st.button("⚡ Pull Telemetry Frame", key="cc_pulse_btn", width="stretch"):
            invalidate_read_cache()
            st.session_state["telemetry_tick"] = st.session_state.get("telemetry_tick", 0) + 1
            st.session_state["last_ws_frame"] = client.poll_ws_telemetry_frame(tick=st.session_state["telemetry_tick"])
    with c_inj:
        if st.button("🔥 Inject Live Incident", key="cc_inject_btn", width="stretch"):
            res = client.inject_demo_incident("Redis Eviction & Session Latency Surge")
            invalidate_read_cache()
            if res.ok:
                st.session_state["cc_toast"] = (
                    f"Injected live incident {res.data['incident_id']} + recovery {res.data['action_id']} into backend DB."
                )
            else:
                st.session_state["cc_toast"] = "Backend offline — inspect existing mock incidents or start FastAPI backend."
            st.rerun()
    with c_rst:
        if st.button("↺ Reset Baseline", key="cc_reset_btn", width="stretch"):
            client.reset_demo_backend()
            invalidate_read_cache()
            st.session_state.pop("last_ws_frame", None)
            st.session_state["cc_toast"] = "Baseline telemetry, incidents, and recovery queue reset."
            st.rerun()
    with c_auto:
        auto_stream = st.toggle("Live Stream (5s)", value=False, key="cc_auto_stream")

    if auto_stream and hasattr(st, "fragment"):
        @st.fragment(run_every=5)
        def _auto_panel() -> None:
            _render_live_telemetry_section(client, health, window)

        _auto_panel()
    else:
        _render_live_telemetry_section(client, health, window)
