"""
Signature Feature 05 — Predictive Failure Radar (Evidence-Based Statistical Forecasting).
"""

from __future__ import annotations

from typing import Any, Dict

import pandas as pd
import streamlit as st

from components.charts import build_forecast_chart
from components.metric_cards import render_kpi_card, render_page_banner
from services.api_client import SentinelAPIClient
from services.formatting import badge_html, safe_text, status_color


def render(client: SentinelAPIClient, health: Dict[str, Any], environment: str) -> None:
    render_page_banner(
        "Predictive Failure Radar",
        "Statistical Trend Forecasting, Resource Exhaustion Early Warnings & Confidence Intervals",
        right_badge="SIGNATURE FEATURE 05",
    )

    h_col, _ = st.columns([2.5, 7.5])
    with h_col:
        horizon = st.selectbox(
            "Statistical Forecast Horizon",
            options=[15, 30, 60],
            index=1,
            format_func=lambda m: f"Next {m} Minutes",
            key="pred_horizon_select",
        )

    pred_resp = client.get_predictions(horizon_minutes=horizon)
    pred_data = pred_resp.data
    forecasts = pred_data["forecasts"]
    warnings = pred_data["warnings"]

    st.markdown(
        f'<div class="sx-guardrail-banner">'
        f'<b>Statistical Integrity Policy:</b> {safe_text(pred_data["methodology"])} '
        'Solid cyan lines indicate measured historical telemetry; dashed violet lines and shaded bands represent '
        'extrapolated statistical trends.</div>',
        unsafe_allow_html=True,
    )

    mem_f = forecasts[0]
    cpu_f = forecasts[1]
    disk_f = forecasts[2]
    lat_f = forecasts[3]

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card(
            "Memory Exhaustion ETA",
            f"~{mem_f['eta_to_threshold_min']} min" if mem_f["eta_to_threshold_min"] else "Nominal",
            delta=f"{mem_f['service']} · +{mem_f['slope_per_min']}%/min",
            delta_color="#EF4444",
        )
    with k2:
        render_kpi_card(
            "CPU Saturation ETA",
            f"~{cpu_f['eta_to_threshold_min']} min" if cpu_f["eta_to_threshold_min"] else "Nominal",
            delta=f"{cpu_f['service']} · R²={cpu_f['r_squared']}",
            delta_color="#F97316",
        )
    with k3:
        render_kpi_card(
            "Disk Headroom",
            f"{100 - disk_f['projected_end_value']:.1f}% free",
            delta=f"Projected {disk_f['projected_end_value']}% at +{horizon}m",
            delta_color="#10B981",
        )
    with k4:
        render_kpi_card(
            "Mean Forecast Confidence",
            f"{sum(f['confidence_pct'] for f in forecasts) / len(forecasts):.1f}%",
            delta="Derived from measured R² fit",
            delta_color="#00E5FF",
        )

    with st.container(border=True):
        st.markdown('<div class="sx-section-title">◎ Active Predictive Exhaustion Warnings</div>', unsafe_allow_html=True)
        for w in warnings:
            col = status_color(w["severity"])
            conf_badge = badge_html(f"CONFIDENCE: {w['confidence_pct']}%", "#8B5CF6")
            warn_html = (
                f'<div style="padding:11px 14px;border-radius:11px;border:1px solid {col}44;'
                f'border-left:4px solid {col};background:rgba(15,23,42,0.78);margin-bottom:9px;">'
                '<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">'
                f'<div><span class="sx-mono" style="color:#00E5FF;font-weight:700;">{safe_text(w["id"])}</span> '
                f'<b style="color:#F8FAFC;margin-left:6px;">{safe_text(w["service"])} · {safe_text(w["metric"])}</b></div>'
                f'<div>{badge_html(w["severity"], col)} {conf_badge}</div></div>'
                f'<div style="color:#F8FAFC;font-size:0.86rem;margin-top:6px;">{safe_text(w["message"])}</div>'
                f'<div style="color:#94A3B8;font-size:0.78rem;margin-top:4px;"><b>Measured Evidence:</b> {safe_text(w["observed_evidence"])}</div></div>'
            )
            st.markdown(warn_html, unsafe_allow_html=True)

    r1_c1, r1_c2 = st.columns(2)
    with r1_c1:
        with st.container(border=True):
            st.plotly_chart(build_forecast_chart(cpu_f), width="stretch", config={"displayModeBar": False})
    with r1_c2:
        with st.container(border=True):
            st.plotly_chart(build_forecast_chart(mem_f), width="stretch", config={"displayModeBar": False})

    r2_c1, r2_c2 = st.columns(2)
    with r2_c1:
        with st.container(border=True):
            st.plotly_chart(build_forecast_chart(disk_f), width="stretch", config={"displayModeBar": False})
    with r2_c2:
        with st.container(border=True):
            st.plotly_chart(build_forecast_chart(lat_f), width="stretch", config={"displayModeBar": False})

    with st.container(border=True):
        st.markdown('<div class="sx-section-title">▤ Forecast Model Statistical Diagnostics</div>', unsafe_allow_html=True)
        diag_rows = [
            {
                "Metric": f["metric_name"],
                "Service": f["service"],
                "Observed Now": f"{f['current_value']} {f['unit']}",
                f"Projected (+{horizon}m)": f"{f['projected_end_value']} {f['unit']}",
                "Slope / min": f"{f['slope_per_min']:+.3f} {f['unit']}/m",
                "Fit (R²)": f["r_squared"],
                "Confidence": f"{f['confidence_pct']}%",
                "Threshold ETA": f"~{f['eta_to_threshold_min']} min" if f["eta_to_threshold_min"] else "Safe Margin",
                "Measured Samples": f["sample_count"],
            }
            for f in forecasts
        ]
        st.dataframe(pd.DataFrame(diag_rows), width="stretch", hide_index=True)
