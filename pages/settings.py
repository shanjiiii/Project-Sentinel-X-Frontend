"""
System Configuration — Backend API Connection, Telemetry & Safety Policy Settings.
"""

from __future__ import annotations

from typing import Any, Dict

import streamlit as st

from components.metric_cards import render_page_banner
from config import BackendConfig
from services import mock_data
from services.api_client import SentinelAPIClient, reset_backend_circuit


def render(client: SentinelAPIClient, health: Dict[str, Any], environment: str) -> None:
    render_page_banner(
        "System Configuration",
        "FastAPI Backend Integration, WebSocket Stream Endpoints & Autonomous Risk Guardrails",
        right_badge="PLATFORM SETTINGS",
    )

    cfg: BackendConfig = st.session_state["backend_config"]

    c_left, c_right = st.columns(2)

    with c_left:
        with st.container(border=True):
            st.markdown('<div class="sx-section-title">⚙ FastAPI Backend & WebSocket Connectivity</div>', unsafe_allow_html=True)
            base_url = st.text_input("FastAPI Base URL", value=cfg.base_url, key="cfg_base_url")
            ws_url = st.text_input("WebSocket Telemetry URL", value=cfg.ws_url, key="cfg_ws_url")
            timeout_sec = st.slider("HTTP Request Timeout (seconds)", min_value=1.0, max_value=15.0, value=float(cfg.timeout_seconds), step=0.5, key="cfg_timeout")
            poll_sec = st.slider("Telemetry Poll Cadence (seconds)", min_value=2, max_value=30, value=int(cfg.poll_interval_seconds), step=1, key="cfg_poll")
            allow_mock = st.toggle(
                "Enable Mock-Data Fallback when Backend Unreachable",
                value=bool(cfg.allow_mock_fallback),
                key="cfg_allow_mock",
                help="When enabled, SENTINEL X transparently switches to clearly labelled mock telemetry if FastAPI is offline.",
            )

            b1, b2 = st.columns(2)
            with b1:
                if st.button("Save Connection Settings", type="primary", key="cfg_save_btn", width="stretch"):
                    cfg.base_url = base_url.strip()
                    cfg.ws_url = ws_url.strip()
                    cfg.timeout_seconds = timeout_sec
                    cfg.poll_interval_seconds = poll_sec
                    cfg.allow_mock_fallback = allow_mock
                    st.session_state["backend_config"] = cfg
                    reset_backend_circuit(cfg.base_url)
                    st.success("Backend configuration updated.")
            with b2:
                if st.button("Test Backend Health (/api/health)", key="cfg_test_btn", width="stretch"):
                    cfg.base_url = base_url.strip()
                    cfg.timeout_seconds = timeout_sec
                    probe_client = SentinelAPIClient(cfg)
                    probe = probe_client.test_connection()
                    if probe.ok:
                        st.success(f"Connected to FastAPI backend ({probe.latency_ms} ms · HTTP {probe.status_code}).")
                    else:
                        st.warning(
                            f"FastAPI backend unreachable at `{cfg.base_url}` ({probe.error}). "
                            f"Mock fallback is {'ACTIVE' if cfg.allow_mock_fallback else 'DISABLED'}."
                        )

    with c_right:
        with st.container(border=True):
            st.markdown('<div class="sx-section-title">⚡ Autonomous Safety & Governance Guardrails</div>', unsafe_allow_html=True)
            require_human = st.toggle(
                "Enforce Human Approval for All Destructive / State-Changing Actions",
                value=True,
                disabled=True,
                key="cfg_human_lock",
                help="Hard-locked by SENTINEL X enterprise safety policy.",
            )
            _ = require_human
            high_risk_threshold = st.slider(
                "High-Risk Escalation Threshold (0-100)",
                min_value=50,
                max_value=90,
                value=st.session_state.get("high_risk_threshold", 66),
                key="cfg_risk_thresh",
            )
            st.session_state["high_risk_threshold"] = high_risk_threshold

            st.markdown("**Supported FastAPI Endpoints Contract:**")
            endpoints_md = "\n".join(f"- `{k}` → `{v}`" for k, v in cfg.api_endpoints.items())
            st.markdown(endpoints_md)

            if st.button("↺ Reset Demo Recovery & Report Session State", key="cfg_reset_demo", width="stretch"):
                rb = client.reset_demo_backend()
                st.session_state["recovery_actions"] = mock_data.get_mock_recovery_actions()
                st.session_state["reports"] = mock_data.get_mock_reports()
                st.session_state.pop("last_simulation", None)
                if rb.ok:
                    st.success("SQLite backend DB & session state reset cleanly to initial baseline.")
                else:
                    st.success("Session recovery queue, simulator, and report ledger reset to initial baseline.")
