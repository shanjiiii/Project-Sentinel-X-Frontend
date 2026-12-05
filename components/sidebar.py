"""
Enterprise NEXUS Sidebar Navigation for SENTINEL X.
"""

from __future__ import annotations

from typing import Dict

import streamlit as st

from config import APP_NAME, APP_TAGLINE, APP_VERSION, ENVIRONMENTS, NAV_ITEMS


_LOGO_SVG = (
    '<svg width="36" height="36" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<defs><linearGradient id="sxGrad" x1="0" y1="0" x2="40" y2="40" gradientUnits="userSpaceOnUse">'
    '<stop offset="0%" stop-color="#00F0FF"/><stop offset="55%" stop-color="#9D4EDD"/>'
    '<stop offset="100%" stop-color="#FF2E93"/></linearGradient></defs>'
    '<polygon points="20,2 36,11 36,29 20,38 4,29 4,11" stroke="url(#sxGrad)" stroke-width="2.2" fill="rgba(0,240,255,0.10)"/>'
    '<polygon points="20,9 29,14 29,26 20,31 11,26 11,14" stroke="#FF2E93" stroke-width="1.3" stroke-opacity="0.85" fill="rgba(157,78,221,0.16)"/>'
    '<circle cx="20" cy="20" r="3.6" fill="#00F0FF"/>'
    '</svg>'
)


def render_sidebar(backend_status: str, latency_ms: float | None, active_incidents: int) -> str:
    """Render the NEXUS sidebar and return the active page id."""
    with st.sidebar:
        brand_html = (
            f'<div class="sx-brand-box">{_LOGO_SVG}'
            f'<div><div class="sx-brand-title">{APP_NAME}</div>'
            f'<div class="sx-brand-sub">{APP_TAGLINE}</div></div></div>'
        )
        st.markdown(brand_html, unsafe_allow_html=True)

        # System & Autonomous Engine Status Card
        sys_color = "#F59E0B" if active_incidents > 0 else "#10B981"
        sys_label = "AUTONOMOUS GUARD ACTIVE" if active_incidents > 0 else "ALL SYSTEMS NOMINAL"
        status_html = (
            '<div style="padding:9px 11px;border-radius:10px;background:rgba(15,23,42,0.85);'
            'border:1px solid rgba(56,189,248,0.16);margin-bottom:10px;font-size:0.75rem;">'
            f'<div style="display:flex;align-items:center;gap:8px;color:{sys_color};font-weight:700;">'
            f'<span class="sx-pulse-dot" style="background:{sys_color};color:{sys_color};"></span>'
            f'{sys_label}</div>'
            f'<div style="color:#94A3B8;margin-top:4px;">Active Incidents: <b style="color:#F8FAFC;">{active_incidents}</b>'
            ' · Engine: <b style="color:#00E5FF;">NEXUS-AI v2.4</b></div></div>'
        )
        st.markdown(status_html, unsafe_allow_html=True)

        # Environment selector
        current_env = st.session_state.get("environment", ENVIRONMENTS[0])
        selected_env = st.selectbox(
            "Target Environment",
            options=ENVIRONMENTS,
            index=ENVIRONMENTS.index(current_env) if current_env in ENVIRONMENTS else 0,
            key="sidebar_env_select",
        )
        st.session_state["environment"] = selected_env

        # Grouped Navigation
        current_page = st.session_state.get("current_page", "command_center")
        last_group = None
        for item in NAV_ITEMS:
            if item["group"] != last_group:
                st.markdown(f'<div class="sx-nav-group">{item["group"]}</div>', unsafe_allow_html=True)
                last_group = item["group"]

            is_active = current_page == item["id"]
            label = f"{item['icon']}  {item['label']}"
            if st.button(
                label,
                key=f"nav_{item['id']}",
                type="primary" if is_active else "secondary",
                width="stretch",
            ):
                st.session_state["current_page"] = item["id"]
                st.rerun()

        st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

        # Backend Connectivity Indicator
        conn_map: Dict[str, tuple[str, str]] = {
            "CONNECTED": ("#10B981", "FastAPI Backend Online"),
            "DEGRADED": ("#F59E0B", "Backend Degraded"),
            "MOCK_FALLBACK": ("#8B5CF6", "Mock Fallback Active"),
            "DISCONNECTED": ("#EF4444", "Backend Offline"),
        }
        conn_color, conn_text = conn_map.get(backend_status, ("#8B5CF6", "Mock Fallback Active"))
        lat_str = f"{latency_ms:.0f} ms" if latency_ms is not None else "Local"
        api_url = st.session_state.get("backend_config").base_url if "backend_config" in st.session_state else "http://localhost:8000"

        conn_html = (
            '<div style="padding:10px 11px;border-radius:11px;background:rgba(9,15,31,0.92);'
            f'border:1px solid {conn_color}44;font-size:0.73rem;">'
            '<div style="color:#64748B;font-weight:700;letter-spacing:0.08em;text-transform:uppercase;margin-bottom:4px;">'
            'Backend Link</div>'
            f'<div style="display:flex;align-items:center;gap:7px;color:{conn_color};font-weight:700;">'
            f'<span class="sx-pulse-dot" style="background:{conn_color};color:{conn_color};"></span>'
            f'{conn_text}</div>'
            f'<div class="sx-mono" style="color:#94A3B8;font-size:0.68rem;margin-top:4px;">{api_url}</div>'
            f'<div style="color:#64748B;font-size:0.68rem;margin-top:2px;">Probe: {lat_str} · {APP_VERSION}</div>'
            '</div>'
        )
        st.markdown(conn_html, unsafe_allow_html=True)

    return st.session_state.get("current_page", "command_center")
