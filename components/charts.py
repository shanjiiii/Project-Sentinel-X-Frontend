"""
Interactive dark-theme Plotly visualizations for SENTINEL X.
"""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd
import plotly.graph_objects as go


_LAYOUT_BASE: Dict[str, Any] = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(9, 15, 31, 0.45)",
    font=dict(family="Inter, sans-serif", color="#CBD5E1", size=12),
    margin=dict(l=16, r=16, t=34, b=18),
    hoverlabel=dict(
        bgcolor="#0B1328",
        bordercolor="#00E5FF",
        font=dict(color="#F8FAFC", size=12),
    ),
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="right",
        x=1,
        bgcolor="rgba(0,0,0,0)",
        font=dict(size=11, color="#94A3B8"),
    ),
)


def _apply_dark_axes(fig: go.Figure, y_title: str = "") -> go.Figure:
    fig.update_xaxes(
        showgrid=True,
        gridcolor="rgba(148, 163, 184, 0.08)",
        zeroline=False,
        linecolor="rgba(148, 163, 184, 0.16)",
        tickfont=dict(size=10, color="#94A3B8"),
    )
    fig.update_yaxes(
        title=y_title,
        showgrid=True,
        gridcolor="rgba(148, 163, 184, 0.09)",
        zeroline=False,
        linecolor="rgba(148, 163, 184, 0.16)",
        tickfont=dict(size=10, color="#94A3B8"),
    )
    return fig


def build_resource_utilization_chart(df: pd.DataFrame) -> go.Figure:
    """Multi-line telemetry chart for CPU, Memory, and Disk utilization."""
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["timestamp"],
            y=df["cpu_pct"],
            name="CPU %",
            mode="lines",
            line=dict(color="#00F0FF", width=2.4),
            fill="tozeroy",
            fillcolor="rgba(0, 240, 255, 0.10)",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["timestamp"],
            y=df["memory_pct"],
            name="Memory %",
            mode="lines",
            line=dict(color="#FF2E93", width=2.3),
            fill="tozeroy",
            fillcolor="rgba(255, 46, 147, 0.08)",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["timestamp"],
            y=df["disk_pct"],
            name="Disk %",
            mode="lines",
            line=dict(color="#9D4EDD", width=1.9, dash="dot"),
        )
    )
    fig.update_layout(**_LAYOUT_BASE, height=300, hovermode="x unified")
    _apply_dark_axes(fig, y_title="Utilization (%)")
    fig.update_yaxes(range=[0, 102])
    return fig


def build_latency_percentiles_chart(df: pd.DataFrame) -> go.Figure:
    """API latency percentiles (p50, p95, p99) with SLA threshold line."""
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["timestamp"],
            y=df["latency_p99_ms"],
            name="p99 (ms)",
            mode="lines",
            line=dict(color="#FF2E93", width=2.0),
            fill="tozeroy",
            fillcolor="rgba(255, 46, 147, 0.08)",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["timestamp"],
            y=df["latency_p95_ms"],
            name="p95 (ms)",
            mode="lines",
            line=dict(color="#FFB800", width=2.3),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["timestamp"],
            y=df["latency_p50_ms"],
            name="p50 (ms)",
            mode="lines",
            line=dict(color="#00FF9D", width=2.0),
        )
    )
    fig.add_hline(
        y=300,
        line_dash="dash",
        line_color="rgba(239, 68, 68, 0.55)",
        annotation_text="p95 SLA Ceiling (300ms)",
        annotation_position="top left",
        annotation_font=dict(size=10, color="#FCA5A5"),
    )
    fig.update_layout(**_LAYOUT_BASE, height=300, hovermode="x unified")
    _apply_dark_axes(fig, y_title="Latency (ms)")
    return fig


def build_network_error_chart(df: pd.DataFrame) -> go.Figure:
    """Dual-axis chart for Network Throughput (Gbps) and Error Rate (%)."""
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=df["timestamp"],
            y=df["error_rate_pct"],
            name="Error Rate %",
            marker_color="rgba(239, 68, 68, 0.55)",
            yaxis="y2",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["timestamp"],
            y=df["network_gbps"],
            name="Throughput (Gbps)",
            mode="lines",
            line=dict(color="#00E5FF", width=2.2),
            fill="tozeroy",
            fillcolor="rgba(0, 229, 255, 0.09)",
        )
    )
    fig.update_layout(
        **_LAYOUT_BASE,
        height=265,
        hovermode="x unified",
        yaxis=dict(title="Gbps", showgrid=True, gridcolor="rgba(148,163,184,0.08)"),
        yaxis2=dict(title="Error %", overlaying="y", side="right", showgrid=False, range=[0, 20]),
    )
    fig.update_xaxes(showgrid=False, tickfont=dict(size=10, color="#94A3B8"))
    return fig


def build_probability_bar_chart(probabilities: List[Dict[str, Any]]) -> go.Figure:
    """Horizontal root-cause probability ranking chart."""
    labels = [p["service"] for p in probabilities][::-1]
    values = [p["probability"] for p in probabilities][::-1]
    colors = ["#00E5FF" if v >= 70 else ("#8B5CF6" if v >= 15 else "#475569") for v in values]

    fig = go.Figure(
        go.Bar(
            x=values,
            y=labels,
            orientation="h",
            marker=dict(color=colors, line=dict(color="rgba(255,255,255,0.18)", width=1)),
            text=[f"{v}%" for v in values],
            textposition="outside",
            textfont=dict(color="#F8FAFC", size=12),
        )
    )
    fig.update_layout(**_LAYOUT_BASE, height=225, showlegend=False)
    fig.update_layout(margin=dict(l=16, r=28, t=22, b=36))
    _apply_dark_axes(fig)
    fig.update_xaxes(range=[0, 112], title="Probability (%)")
    return fig


def build_risk_gauge(score: int, label: str, color: str) -> go.Figure:
    """Enterprise circular gauge for Autonomous Recovery Risk Score (0-100)."""
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number={"suffix": "/100", "font": {"size": 24, "color": "#F8FAFC", "family": "Space Grotesk"}},
            title={"text": f"RISK · {label}", "font": {"size": 12, "color": color, "family": "Inter"}},
            gauge={
                "axis": {"range": [0, 100], "tickcolor": "#64748B", "tickfont": {"size": 10, "color": "#94A3B8"}},
                "bar": {"color": color, "thickness": 0.28},
                "bgcolor": "rgba(15, 23, 42, 0.9)",
                "borderwidth": 1,
                "bordercolor": "rgba(148, 163, 184, 0.2)",
                "steps": [
                    {"range": [0, 30], "color": "rgba(16, 185, 129, 0.14)"},
                    {"range": [30, 65], "color": "rgba(245, 158, 11, 0.14)"},
                    {"range": [65, 85], "color": "rgba(249, 115, 22, 0.14)"},
                    {"range": [85, 100], "color": "rgba(239, 68, 68, 0.16)"},
                ],
            },
        )
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=18, r=18, t=34, b=8),
        height=195,
    )
    return fig


def build_forecast_chart(forecast: Dict[str, Any]) -> go.Figure:
    """
    Predictive Failure Radar chart strictly separating Historical Observations
    from Statistical Forecast Values and 95% confidence bands.
    """
    hist_x = forecast["hist_timestamps"]
    hist_y = forecast["hist_values"]
    fore_x = [hist_x[-1]] + forecast["fore_timestamps"]
    fore_y = [hist_y[-1]] + forecast["fore_values"]
    upper_y = [hist_y[-1]] + forecast["fore_upper"]
    lower_y = [hist_y[-1]] + forecast["fore_lower"]

    fig = go.Figure()

    # Confidence interval band
    fig.add_trace(
        go.Scatter(
            x=fore_x + fore_x[::-1],
            y=upper_y + lower_y[::-1],
            fill="toself",
            fillcolor="rgba(139, 92, 246, 0.18)",
            line=dict(color="rgba(0,0,0,0)"),
            hoverinfo="skip",
            name="95% Confidence Band",
        )
    )
    # Measured Historical Series
    fig.add_trace(
        go.Scatter(
            x=hist_x,
            y=hist_y,
            name="Observed (Measured)",
            mode="lines+markers",
            line=dict(color="#00E5FF", width=2.5),
            marker=dict(size=4, color="#00E5FF"),
        )
    )
    # Statistical Forecast Series
    fig.add_trace(
        go.Scatter(
            x=fore_x,
            y=fore_y,
            name="Forecast (Statistical Trend)",
            mode="lines",
            line=dict(color="#A78BFA", width=2.5, dash="dash"),
        )
    )
    # Threshold Ceiling
    fig.add_hline(
        y=forecast["threshold"],
        line_dash="dot",
        line_color="#EF4444",
        annotation_text=f"Exhaustion Threshold ({forecast['threshold']}{forecast['unit']})",
        annotation_font=dict(size=10, color="#FCA5A5"),
    )

    fig.update_layout(
        **_LAYOUT_BASE,
        height=275,
        hovermode="x unified",
        title=dict(
            text=f"{forecast['metric_name']} · {forecast['service']}",
            font=dict(size=13, color="#F8FAFC"),
            x=0.01,
        ),
    )
    _apply_dark_axes(fig, y_title=forecast["unit"])
    return fig


def build_simulation_trajectory_chart(trajectory: List[Dict[str, Any]]) -> go.Figure:
    """Render the What-If Simulator timeline from Baseline -> Fault Cascade -> Autonomous Recovery."""
    df = pd.DataFrame(trajectory)
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["step"],
            y=df["health_score"],
            name="Health Score (Simulated)",
            line=dict(color="#10B981", width=2.5),
            fill="tozeroy",
            fillcolor="rgba(16, 185, 129, 0.08)",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["step"],
            y=df["cpu_pct"],
            name="CPU % (Simulated)",
            line=dict(color="#00E5FF", width=2.0),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["step"],
            y=df["memory_pct"],
            name="Memory % (Simulated)",
            line=dict(color="#8B5CF6", width=2.0),
        )
    )
    fig.add_vrect(
        x0="T+120s",
        x1="T+225s",
        fillcolor="rgba(239, 68, 68, 0.10)",
        line_width=0,
        annotation_text="Fault Injection Window",
        annotation_font=dict(size=10, color="#FCA5A5"),
    )
    fig.update_layout(**_LAYOUT_BASE, height=300, hovermode="x unified")
    _apply_dark_axes(fig, y_title="Score / %")
    fig.update_yaxes(range=[0, 105])
    return fig


def build_before_after_chart(before: Dict[str, float], peak: Dict[str, float], after: Dict[str, float]) -> go.Figure:
    """Grouped bar chart comparing Baseline vs Peak Fault vs Post-Recovery metrics."""
    categories = ["CPU (%)", "Memory (%)", "Health Score", "Error Rate (%)"]
    keys = ["cpu_pct", "memory_pct", "health_score", "error_rate_pct"]

    fig = go.Figure()
    fig.add_trace(go.Bar(name="Before (Baseline)", x=categories, y=[before[k] for k in keys], marker_color="#3B82F6"))
    fig.add_trace(go.Bar(name="During Fault (Peak)", x=categories, y=[peak[k] for k in keys], marker_color="#EF4444"))
    fig.add_trace(go.Bar(name="After Recovery", x=categories, y=[after[k] for k in keys], marker_color="#10B981"))
    fig.update_layout(**_LAYOUT_BASE, barmode="group", height=275)
    _apply_dark_axes(fig, y_title="Value")
    return fig


def build_correlation_radar_chart(scoring_breakdown: Dict[str, Any]) -> go.Figure:
    """Polar radar chart visualizing the 4 weighted AI incident correlation dimensions."""
    axes = ["Temporal Proximity", "Service Dependency", "Metric Coupling", "Event Similarity"]
    vals = [
        round(float(scoring_breakdown.get("temporal_score", 0.85)) * 100, 1),
        round(float(scoring_breakdown.get("dependency_score", 0.82)) * 100, 1),
        round(float(scoring_breakdown.get("metric_score", 0.88)) * 100, 1),
        round(float(scoring_breakdown.get("similarity_score", 0.90)) * 100, 1),
    ]
    fig = go.Figure(
        go.Scatterpolar(
            r=vals + [vals[0]],
            theta=axes + [axes[0]],
            fill="toself",
            fillcolor="rgba(0, 229, 255, 0.18)",
            line=dict(color="#00E5FF", width=2.2),
            marker=dict(size=6, color="#8B5CF6"),
            name="Correlation Weights",
        )
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#CBD5E1", size=11),
        height=245,
        margin=dict(l=38, r=38, t=26, b=24),
        polar=dict(
            bgcolor="rgba(9, 15, 31, 0.55)",
            radialaxis=dict(visible=True, range=[0, 100], gridcolor="rgba(148,163,184,0.16)", tickfont=dict(size=9, color="#94A3B8")),
            angularaxis=dict(gridcolor="rgba(148,163,184,0.16)", tickfont=dict(size=10, color="#E2E8F0")),
        ),
        showlegend=False,
    )
    return fig


def build_risk_breakdown_chart(risk_breakdown: Dict[str, Any]) -> go.Figure:
    """Horizontal breakdown of the 5 risk scoring factors contributing to 0-100 Risk Score."""
    mapping = [
        ("Service Criticality", risk_breakdown.get("service_criticality_pts", 20), "#3B82F6"),
        ("Failure Severity", risk_breakdown.get("failure_severity_pts", 15), "#EF4444"),
        ("User / Dep Impact", risk_breakdown.get("dependency_user_impact_pts", 15), "#F59E0B"),
        ("Action Disruption", risk_breakdown.get("action_disruption_reversibility_pts", 12), "#8B5CF6"),
        ("Uncertainty", risk_breakdown.get("operational_uncertainty_pts", 6), "#00E5FF"),
    ]
    labels = [m[0] for m in mapping][::-1]
    vals = [m[1] for m in mapping][::-1]
    cols = [m[2] for m in mapping][::-1]

    fig = go.Figure(
        go.Bar(
            x=vals,
            y=labels,
            orientation="h",
            marker=dict(color=cols),
            text=[f"+{v}" for v in vals],
            textposition="outside",
            textfont=dict(color="#F8FAFC", size=11),
        )
    )
    fig.update_layout(**_LAYOUT_BASE, height=205, showlegend=False)
    fig.update_layout(margin=dict(l=12, r=32, t=12, b=24))
    _apply_dark_axes(fig)
    fig.update_xaxes(range=[0, 32], title="Risk Points")
    return fig


def build_service_history_chart(df: pd.DataFrame, service_id: str) -> go.Figure:
    """Service-specific historical CPU, Memory, and Latency telemetry chart."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df["timestamp"], y=df["cpu_pct"], name="CPU %", line=dict(color="#00E5FF", width=2.0)))
    fig.add_trace(go.Scatter(x=df["timestamp"], y=df["memory_pct"], name="Memory %", line=dict(color="#8B5CF6", width=2.0)))
    fig.add_trace(
        go.Scatter(
            x=df["timestamp"],
            y=df["latency_p95_ms"],
            name="Latency p95 (ms)",
            line=dict(color="#F59E0B", width=2.0, dash="dot"),
            yaxis="y2",
        )
    )
    fig.update_layout(
        **_LAYOUT_BASE,
        height=250,
        hovermode="x unified",
        title=dict(text=f"Telemetry Trend · {service_id}", font=dict(size=12.5, color="#F8FAFC"), x=0.01),
        yaxis=dict(title="%", range=[0, 102], showgrid=True, gridcolor="rgba(148,163,184,0.08)"),
        yaxis2=dict(title="ms", overlaying="y", side="right", showgrid=False),
    )
    fig.update_xaxes(showgrid=False, tickfont=dict(size=10, color="#94A3B8"))
    return fig
