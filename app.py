"""
SENTINEL X — Enterprise AI Autonomous Operations Platform
Main Streamlit Entrypoint & NEXUS Application Router.
"""

from __future__ import annotations

from pathlib import Path
from typing import Callable, Dict

import streamlit as st

from components.header import render_top_header
from components.sidebar import render_sidebar
from config import APP_NAME, ENVIRONMENTS, BackendConfig
from pages import (
    autonomous_recovery,
    command_center,
    incident_correlation,
    incident_intelligence,
    infrastructure,
    predictive_radar,
    reports,
    settings,
    simulator,
)
from services import mock_data
from services.api_client import SentinelAPIClient


PAGE_ROUTES: Dict[str, Callable[..., None]] = {
    "command_center": command_center.render,
    "infrastructure": infrastructure.render,
    "incident_correlation": incident_correlation.render,
    "autonomous_recovery": autonomous_recovery.render,
    "simulator": simulator.render,
    "predictive_radar": predictive_radar.render,
    "incident_intelligence": incident_intelligence.render,
    "reports": reports.render,
    "settings": settings.render,
}


@st.cache_data(show_spinner=False)
def _read_css_text() -> str:
    css_path = Path(__file__).parent / "assets" / "styles.css"
    return css_path.read_text(encoding="utf-8") if css_path.exists() else ""


def _load_css() -> None:
    css_text = _read_css_text()
    if css_text:
        st.markdown(f"<style>{css_text}</style>", unsafe_allow_html=True)


def _init_state() -> None:
    if "current_page" not in st.session_state:
        st.session_state["current_page"] = "command_center"
    if "environment" not in st.session_state:
        st.session_state["environment"] = ENVIRONMENTS[0]
    if "backend_config" not in st.session_state:
        st.session_state["backend_config"] = BackendConfig()
    if "recovery_actions" not in st.session_state:
        st.session_state["recovery_actions"] = mock_data.get_mock_recovery_actions()
    if "reports" not in st.session_state:
        st.session_state["reports"] = mock_data.get_mock_reports()
    if "telemetry_tick" not in st.session_state:
        st.session_state["telemetry_tick"] = 0


def main() -> None:
    st.set_page_config(
        page_title=f"{APP_NAME} · Autonomous Operations Platform",
        page_icon="◈",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    _load_css()
    _init_state()

    cfg: BackendConfig = st.session_state["backend_config"]
    client = SentinelAPIClient(cfg)
    environment = st.session_state["environment"]

    health_resp = client.get_health(environment=environment)
    if health_resp.ok and isinstance(health_resp.data, dict):
        health_data = dict(health_resp.data)
        data_source = health_resp.source
    else:
        health_data = {
            "status": "OFFLINE",
            "active_incidents": 0,
            "critical_alerts": 0,
            "health_score": 0.0,
            "data_source": "backend",
        }
        data_source = "backend"

    # Sync persistent recovery queue and reports when connected to live FastAPI backend
    if data_source == "backend":
        rec_resp = client.get_recovery_actions()
        if rec_resp.ok and isinstance(rec_resp.data, dict) and "actions" in rec_resp.data:
            st.session_state["recovery_actions"] = rec_resp.data["actions"]
            st.session_state["backend_dry_run"] = rec_resp.data.get("dry_run_mode", True)
        rep_resp = client.get_reports()
        if rep_resp.ok and isinstance(rep_resp.data, dict) and "reports" in rep_resp.data:
            st.session_state["reports"] = rep_resp.data["reports"]

    # Reflect verified autonomous recoveries dynamically in mock mode
    if data_source == "mock":
        actions = st.session_state.get("recovery_actions", [])
        verified_count = sum(1 for a in actions if a.get("status") in {"VERIFIED", "SUCCEEDED"})
        if verified_count > 0:
            base_active = int(health_data.get("active_incidents", 3))
            remaining = max(0, base_active - verified_count)
            health_data["active_incidents"] = remaining
            health_data["critical_alerts"] = max(0, int(health_data.get("critical_alerts", 4)) - verified_count * 2)
            health_data["health_score"] = min(99.6, round(float(health_data.get("health_score", 84.2)) + verified_count * 4.8, 1))
            if remaining == 0:
                health_data["status"] = "NOMINAL"

    active_page = render_sidebar(
        backend_status=client.last_status,
        latency_ms=client.last_latency_ms,
        active_incidents=int(health_data.get("active_incidents", 0)),
    )

    notifications = []
    for act in st.session_state.get("recovery_actions", []):
        if act["status"] in {"VERIFIED", "SUCCEEDED"}:
            notifications.append({"severity": "INFO", "title": f"{act['action_id']} verified clean on {act['target_service']}", "time": "Just now"})
        elif act["status"] in {"AWAITING APPROVAL", "PENDING"}:
            notifications.append({"severity": "HIGH", "title": f"{act['action_id']} awaiting approval ({act['target_service']})", "time": "Active"})
    if not notifications:
        notifications.append({"severity": "INFO", "title": "All autonomous workflows nominal", "time": "Now"})
    render_top_header(
        health=health_data,
        environment=environment,
        data_source=data_source,
        notifications=notifications,
    )

    if not health_resp.ok and not cfg.allow_mock_fallback:
        st.error(
            f"FastAPI backend unavailable ({health_resp.error}) and Mock Fallback is disabled. "
            "Enable Mock Fallback or update the Backend URL in System Configuration."
        )
        if active_page != "settings":
            settings.render(client, health_data, environment)
            return

    route_fn = PAGE_ROUTES.get(active_page, command_center.render)
    route_fn(client, health_data, environment)


if __name__ == "__main__":
    main()
