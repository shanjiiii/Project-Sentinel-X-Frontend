"""
Interactive Service Dependency & Blast-Radius Topology Graph for SENTINEL X.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Set, Tuple

import plotly.graph_objects as go


_NODE_POSITIONS: Dict[str, Tuple[float, float]] = {
    "ingress-edge-waf": (0.6, 3.6),
    "api-gateway": (2.3, 3.6),
    "auth-service": (4.2, 4.8),
    "identity-provider": (6.2, 5.3),
    "checkout-api": (4.2, 3.2),
    "payment-processor": (6.2, 2.7),
    "telemetry-ingest": (1.8, 1.4),
    "k8s-worker-pool-a": (4.4, 1.4),
    "kafka-event-bus": (7.0, 1.4),
    "postgres-primary-01": (8.2, 4.2),
    "postgres-replica-02": (8.2, 2.5),
    "redis-session-cluster": (8.2, 5.5),
}

_SHORT_LABELS: Dict[str, str] = {
    "ingress-edge-waf": "Edge WAF",
    "api-gateway": "API Gateway",
    "auth-service": "Auth Service",
    "identity-provider": "OIDC Broker",
    "checkout-api": "Checkout API",
    "payment-processor": "Payment Engine",
    "telemetry-ingest": "Telemetry Ingest",
    "k8s-worker-pool-a": "K8s Pool Alpha",
    "kafka-event-bus": "Kafka Bus",
    "postgres-primary-01": "PG Primary",
    "postgres-replica-02": "PG Replica",
    "redis-session-cluster": "Redis Cluster",
}


def build_service_dependency_graph(
    services: List[Dict[str, Any]],
    highlighted_services: Optional[List[str]] = None,
    root_cause_service: Optional[str] = None,
    height: int = 400,
) -> go.Figure:
    """
    Build an interactive Plotly service topology graph showing service health,
    dependencies, and highlighted incident blast-radius paths.
    """
    svc_map: Dict[str, Dict[str, Any]] = {s["id"]: s for s in services}
    highlight_set: Set[str] = set(highlighted_services or [])

    normal_edge_x: List[Optional[float]] = []
    normal_edge_y: List[Optional[float]] = []
    impact_edge_x: List[Optional[float]] = []
    impact_edge_y: List[Optional[float]] = []

    for svc in services:
        src = svc["id"]
        if src not in _NODE_POSITIONS:
            continue
        x0, y0 = _NODE_POSITIONS[src]
        for dep in svc.get("depends_on", []):
            if dep not in _NODE_POSITIONS:
                continue
            x1, y1 = _NODE_POSITIONS[dep]
            is_impact_edge = (src in highlight_set and dep in highlight_set) or (
                root_cause_service in {src, dep} and (src in highlight_set or dep in highlight_set)
            )
            if is_impact_edge:
                impact_edge_x.extend([x0, x1, None])
                impact_edge_y.extend([y0, y1, None])
            else:
                normal_edge_x.extend([x0, x1, None])
                normal_edge_y.extend([y0, y1, None])

    fig = go.Figure()

    # Standard dependency links
    fig.add_trace(
        go.Scatter(
            x=normal_edge_x,
            y=normal_edge_y,
            mode="lines",
            line=dict(width=1.4, color="rgba(148, 163, 184, 0.28)"),
            hoverinfo="none",
            showlegend=False,
        )
    )

    # Impacted / Blast-Radius links
    if impact_edge_x:
        fig.add_trace(
            go.Scatter(
                x=impact_edge_x,
                y=impact_edge_y,
                mode="lines",
                line=dict(width=2.8, color="rgba(239, 68, 68, 0.78)"),
                hoverinfo="none",
                name="Incident Propagation Path",
            )
        )

    # Nodes
    node_x: List[float] = []
    node_y: List[float] = []
    node_colors: List[str] = []
    node_sizes: List[int] = []
    node_borders: List[str] = []
    node_labels: List[str] = []
    node_hover: List[str] = []

    status_palette = {
        "HEALTHY": "#10B981",
        "DEGRADED": "#F59E0B",
        "CRITICAL": "#EF4444",
    }

    for svc_id, (nx, ny) in _NODE_POSITIONS.items():
        svc = svc_map.get(svc_id)
        if not svc:
            continue
        status = str(svc.get("status", "HEALTHY")).upper()
        base_color = status_palette.get(status, "#00E5FF")
        is_root = svc_id == root_cause_service
        is_affected = svc_id in highlight_set

        node_x.append(nx)
        node_y.append(ny)
        node_colors.append(base_color)
        node_sizes.append(34 if is_root else (27 if is_affected else 22))
        node_borders.append("#FFFFFF" if is_root else ("#00E5FF" if is_affected else "rgba(255,255,255,0.28)"))
        short_name = _SHORT_LABELS.get(svc_id, svc["name"])
        prefix = "★ " if is_root else ""
        node_labels.append(f"{prefix}{short_name}")
        node_hover.append(
            f"<b>{svc['name']}</b> ({svc['id']})<br>"
            f"Status: <b>{status}</b> · Tier: {svc['tier']}<br>"
            f"CPU: {svc['cpu']}% · Mem: {svc['memory']}%<br>"
            f"Latency: {svc['latency_ms']} ms · Errors: {svc['error_rate']}%<br>"
            f"Availability: {svc['availability']}%"
        )

    fig.add_trace(
        go.Scatter(
            x=node_x,
            y=node_y,
            mode="markers+text",
            text=node_labels,
            textposition="bottom center",
            textfont=dict(size=10.5, color="#E2E8F0", family="Inter, sans-serif"),
            hovertext=node_hover,
            hoverinfo="text",
            marker=dict(
                size=node_sizes,
                color=node_colors,
                line=dict(width=2.2, color=node_borders),
                opacity=0.95,
            ),
            showlegend=False,
        )
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(7, 13, 29, 0.55)",
        height=height,
        margin=dict(l=14, r=14, t=18, b=18),
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-0.6, 9.4]),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[0.4, 6.3]),
        hoverlabel=dict(bgcolor="#0B1328", bordercolor="#00E5FF", font=dict(color="#F8FAFC", size=12)),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.0,
            xanchor="left",
            x=0.01,
            font=dict(size=11, color="#FCA5A5"),
            bgcolor="rgba(0,0,0,0)",
        ),
    )
    return fig
