"""
Persistent Top Command Bar for SENTINEL X.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List

import streamlit as st

from services.formatting import safe_text


def render_top_header(
    health: Dict[str, Any],
    environment: str,
    data_source: str,
    notifications: List[Dict[str, str]],
) -> None:
    """Render the persistent NEXUS top bar with status, environment, incidents, notifications, time, and profile."""
    status = str(health.get("status", "NOMINAL")).upper()
    active_incidents = int(health.get("active_incidents", 0))
    critical_alerts = int(health.get("critical_alerts", 0))

    status_color = "#10B981" if status in {"NOMINAL", "HEALTHY"} else ("#F59E0B" if status == "DEGRADED" else "#EF4444")
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d · %H:%M:%S UTC")

    source_badge = (
        '<span class="sx-chip sx-chip-cyan">LIVE FASTAPI TELEMETRY</span>'
        if data_source == "backend"
        else '<span class="sx-chip sx-chip-amber">SIMULATED / MOCK TELEMETRY</span>'
    )

    col_bar, col_notif = st.columns([8.2, 1.8], vertical_alignment="center")
    with col_bar:
        topbar_html = (
            '<div class="sx-topbar">'
            '<div class="sx-topbar-left">'
            f'<span class="sx-chip" style="border-color:{status_color}55;color:{status_color};">'
            f'<span class="sx-pulse-dot" style="background:{status_color};color:{status_color};"></span>'
            f'SYSTEM: {safe_text(status)}</span>'
            f'<span class="sx-chip sx-chip-violet">ENV: {safe_text(environment)}</span>'
            f'<span class="sx-chip" style="border-color:#EF444455;color:#FCA5A5;">'
            f'INCIDENTS: <b style="color:#FFFFFF;">{active_incidents}</b> · CRIT ALERTS: <b style="color:#FFFFFF;">{critical_alerts}</b></span>'
            f'{source_badge}'
            '</div>'
            '<div class="sx-topbar-right">'
            f'<span class="sx-chip sx-mono" style="color:#CBD5E1;">{now_utc}</span>'
            '<span class="sx-chip" style="border-color:rgba(0,229,255,0.3);">'
            '<span style="color:#00E5FF;font-weight:700;">AV</span> Alex Vance · Principal SRE</span>'
            '</div>'
            '</div>'
        )
        st.markdown(topbar_html, unsafe_allow_html=True)

    with col_notif:
        notif_count = len(notifications)
        if hasattr(st, "popover"):
            with st.popover(f"Alerts ({notif_count})", width="stretch"):
                st.markdown("**Live Operational Notifications**")
                for item in notifications:
                    st.markdown(
                        f"- **{item.get('severity', 'INFO')}** · `{item.get('title', '')}`  \n"
                        f"<span style='color:#94A3B8;font-size:0.78rem;'>{safe_text(item.get('time', ''))}</span>",
                        unsafe_allow_html=True,
                    )
        else:
            st.button(f"Alerts ({notif_count})", key="hdr_notif_fallback", width="stretch")
