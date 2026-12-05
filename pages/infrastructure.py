"""
Infrastructure Monitor — Node, Tier, Service History & Real Local Host Telemetry Explorer.
"""

from __future__ import annotations

from typing import Any, Dict

import pandas as pd
import plotly.express as px
import streamlit as st

from components.charts import build_service_history_chart
from components.metric_cards import render_kpi_grid, render_page_banner
from services.api_client import SentinelAPIClient
from services.formatting import badge_html, safe_text, status_color


def render(client: SentinelAPIClient, health: Dict[str, Any], environment: str) -> None:
    render_page_banner(
        "Infrastructure Monitor",
        f"Real-time Cluster Inventory, Per-Service History & Local Host Hardware (psutil) · {environment}",
        right_badge="12 MANAGED NODES",
    )

    services_resp = client.get_services()
    services = services_resp.data["services"]
    df = pd.DataFrame(services)

    tab_fleet, tab_host = st.tabs(["⬡ Managed Service Fleet", "◈ Local Host Hardware (psutil)"])

    with tab_fleet:
        f1, f2, f3 = st.columns([2, 2, 3])
        with f1:
            tier_filter = st.selectbox("Architecture Tier", ["ALL"] + sorted(df["tier"].unique().tolist()), key="inf_tier")
        with f2:
            status_filter = st.selectbox("Health State", ["ALL", "CRITICAL", "DEGRADED", "HEALTHY"], key="inf_status")
        with f3:
            search_q = st.text_input("Search Service / Host / Owner", placeholder="e.g. postgres, auth, compute...", key="inf_search")

        filtered = df.copy()
        if tier_filter != "ALL":
            filtered = filtered[filtered["tier"] == tier_filter]
        if status_filter != "ALL":
            filtered = filtered[filtered["status"] == status_filter]
        if search_q.strip():
            q = search_q.strip().lower()
            filtered = filtered[
                filtered["name"].str.lower().str.contains(q)
                | filtered["id"].str.lower().str.contains(q)
                | filtered["host"].str.lower().str.contains(q)
                | filtered["owner"].str.lower().str.contains(q)
            ]

        avg_cpu = filtered["cpu"].mean() if not filtered.empty else 0.0
        avg_mem = filtered["memory"].mean() if not filtered.empty else 0.0
        total_rps = int(filtered["rps"].sum()) if not filtered.empty else 0
        render_kpi_grid(
            [
                {"label": "Visible Nodes", "value": str(len(filtered)), "delta": f"of {len(df)} total services", "delta_color": "#00E5FF"},
                {"label": "Mean CPU", "value": f"{avg_cpu:.1f}%", "delta": "Across filtered nodes", "delta_color": "#3B82F6"},
                {"label": "Mean Memory", "value": f"{avg_mem:.1f}%", "delta": "Peak monitored node", "delta_color": "#8B5CF6"},
                {"label": "Aggregate RPS", "value": f"{total_rps:,}", "delta": "East-west + ingress", "delta_color": "#10B981"},
            ]
        )

        if filtered.empty:
            st.info("No infrastructure services match the active filters.")
        else:
            chart_col, table_col = st.columns([1.05, 1.35])
            with chart_col:
                with st.container(border=True):
                    st.markdown('<div class="sx-section-title">⬡ Resource Pressure by Service</div>', unsafe_allow_html=True)
                    fig = px.bar(
                        filtered.sort_values("cpu", ascending=True),
                        x=["cpu", "memory"],
                        y="id",
                        orientation="h",
                        barmode="group",
                        color_discrete_map={"cpu": "#00E5FF", "memory": "#8B5CF6"},
                        labels={"value": "Utilization (%)", "id": "Service", "variable": "Metric"},
                    )
                    fig.update_layout(
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(9,15,31,0.45)",
                        font=dict(color="#CBD5E1", size=11),
                        height=380,
                        margin=dict(l=10, r=10, t=20, b=10),
                        legend=dict(orientation="h", y=1.06, x=0, bgcolor="rgba(0,0,0,0)"),
                    )
                    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

            with table_col:
                with st.container(border=True):
                    st.markdown('<div class="sx-section-title">▤ Live Service Matrix</div>', unsafe_allow_html=True)
                    display_df = filtered[["id", "tier", "status", "cpu", "memory", "disk", "latency_ms", "error_rate", "availability"]].rename(
                        columns={
                            "id": "Service ID",
                            "tier": "Tier",
                            "status": "Status",
                            "cpu": "CPU %",
                            "memory": "Mem %",
                            "disk": "Disk %",
                            "latency_ms": "Latency (ms)",
                            "error_rate": "Error %",
                            "availability": "Avail %",
                        }
                    )
                    st.dataframe(display_df, width="stretch", hide_index=True, height=380)

            with st.container(border=True):
                st.markdown('<div class="sx-section-title">◈ Node Deep-Dive Inspector</div>', unsafe_allow_html=True)
                selected_id = st.selectbox("Select Service Node to Inspect", options=filtered["id"].tolist(), key="inf_node_inspect")
                node = next(s for s in services if s["id"] == selected_id)
                col = status_color(node["status"])
                deps = ", ".join(node["depends_on"]) if node["depends_on"] else "None (Leaf Data / Infra Tier)"

                detail_html = (
                    '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin-top:8px;">'
                    f'<div style="padding:12px;border-radius:10px;background:rgba(15,23,42,0.72);border:1px solid {col}44;">'
                    '<div style="font-size:0.75rem;color:#94A3B8;">NODE IDENTITY</div>'
                    f'<div style="font-size:1.05rem;font-weight:700;color:#F8FAFC;margin:4px 0;">{safe_text(node["name"])}</div>'
                    f'<div>{badge_html(node["status"], col)}</div>'
                    f'<div class="sx-mono" style="font-size:0.74rem;color:#94A3B8;margin-top:6px;">{safe_text(node["host"])}</div>'
                    '</div>'
                    '<div style="padding:12px;border-radius:10px;background:rgba(15,23,42,0.72);border:1px solid rgba(56,189,248,0.16);">'
                    '<div style="font-size:0.75rem;color:#94A3B8;">RESOURCE TELEMETRY</div>'
                    f'<div style="font-size:0.86rem;color:#E2E8F0;margin-top:6px;">CPU: <b>{node["cpu"]}%</b> · Memory: <b>{node["memory"]}%</b></div>'
                    f'<div style="font-size:0.86rem;color:#E2E8F0;margin-top:4px;">Disk: <b>{node["disk"]}%</b> · Throughput: <b>{node["rps"]:,} RPS</b></div>'
                    '</div>'
                    '<div style="padding:12px;border-radius:10px;background:rgba(15,23,42,0.72);border:1px solid rgba(139,92,246,0.22);">'
                    '<div style="font-size:0.75rem;color:#94A3B8;">SLA & DEPENDENCIES</div>'
                    f'<div style="font-size:0.86rem;color:#E2E8F0;margin-top:6px;">Latency: <b>{node["latency_ms"]} ms</b> · Error Rate: <b>{node["error_rate"]}%</b></div>'
                    f'<div style="font-size:0.82rem;color:#CBD5E1;margin-top:4px;">Downstream Deps: <code>{safe_text(deps)}</code></div>'
                    f'<div style="font-size:0.76rem;color:#94A3B8;margin-top:4px;">Owner: {safe_text(node["owner"])} · Origin: <code>{safe_text(node.get("metric_origin", "simulated_app"))}</code></div>'
                    '</div>'
                    '</div>'
                )
                st.markdown(detail_html, unsafe_allow_html=True)

                svc_hist = client.get_metrics(window="1h", service_id=selected_id if selected_id in {"k8s-worker-pool-a", "postgres-primary-01", "api-gateway"} else "cluster-aggregate")
                if svc_hist.ok and svc_hist.data.get("series"):
                    hist_df = pd.DataFrame(svc_hist.data["series"])
                    st.plotly_chart(build_service_history_chart(hist_df, selected_id), width="stretch", config={"displayModeBar": False})

    with tab_host:
        host_resp = client.get_host_telemetry()
        host = host_resp.data
        st.markdown(
            '<div class="sx-guardrail-banner">'
            '<b>Authorized Hardware Telemetry (`psutil`):</b> The measurements below reflect the real local machine '
            'running the FastAPI backend (`origin=host_psutil`, `is_simulated=false`), kept strictly separate from simulated fleet nodes.</div>',
            unsafe_allow_html=True,
        )
        render_kpi_grid(
            [
                {"label": "Host CPU", "value": f"{host.get('cpu_pct', 0)}%", "delta": f"{host.get('cpu_cores_physical', 0)}P / {host.get('cpu_cores_logical', 0)}L cores", "delta_color": "#00E5FF"},
                {"label": "Host Memory", "value": f"{host.get('memory_pct', 0)}%", "delta": f"{host.get('ram_used_gb', 0)} / {host.get('ram_total_gb', 0)} GB", "delta_color": "#8B5CF6"},
                {"label": "Host Disk", "value": f"{host.get('disk_pct', 0)}%", "delta": f"{host.get('disk_used_gb', 0)} / {host.get('disk_total_gb', 0)} GB", "delta_color": "#10B981"},
                {"label": "Host Net I/O", "value": f"{host.get('network_gbps', 0)} Gbps", "delta": "Live NIC delta rate", "delta_color": "#3B82F6"},
            ]
        )
        procs = host.get("top_processes", [])
        if procs:
            with st.container(border=True):
                st.markdown('<div class="sx-section-title">▤ Top Active Local Processes (Read-Only psutil)</div>', unsafe_allow_html=True)
                st.dataframe(pd.DataFrame(procs), width="stretch", hide_index=True)
        else:
            st.info("Start the FastAPI backend (`scripts/start_all.py`) to inspect live local machine processes via `psutil`.")
