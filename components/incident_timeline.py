"""
Correlated Alert Timeline and 6-Stage Autonomous Recovery Pipeline components.
"""

from __future__ import annotations

from typing import Any, Dict, List

import streamlit as st

from services.formatting import badge_html, safe_text, status_color


def render_correlated_event_timeline(alerts: List[Dict[str, Any]]) -> None:
    """Render chronological timeline of correlated alerts leading to a parent incident."""
    for idx, alert in enumerate(alerts):
        sev = str(alert.get("severity", "INFO")).upper()
        color = status_color(sev)
        weight = int(round(float(alert.get("correlation_weight", 0.8)) * 100))
        row_html = (
            f'<div class="sx-panel" style="padding:11px 14px;border-left:3px solid {color};margin-bottom:8px;">'
            '<div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;">'
            f'<div><span class="sx-mono" style="color:#00E5FF;font-size:0.76rem;font-weight:700;">'
            f'T+{idx} · {safe_text(alert.get("timestamp", ""))}</span> '
            f'<span style="color:#F8FAFC;font-weight:600;margin-left:8px;">{safe_text(alert.get("title", ""))}</span></div>'
            f'<div>{badge_html(sev, color)}</div></div>'
            '<div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px;margin-top:6px;font-size:0.79rem;color:#94A3B8;">'
            f'<span>Service: <b style="color:#E2E8F0;">{safe_text(alert.get("service", ""))}</b> · '
            f'Metric: <code>{safe_text(alert.get("metric", ""))}</code></span>'
            f'<span>Observed: <b style="color:#F8FAFC;">{safe_text(alert.get("observed", ""))}</b> · '
            f'Correlation Weight: <b style="color:#00E5FF;">{weight}%</b></span>'
            '</div></div>'
        )
        st.markdown(row_html, unsafe_allow_html=True)


def render_recovery_pipeline(stages: List[Dict[str, str]]) -> None:
    """
    Render the 6-stage Autonomous Recovery Execution Timeline:
    Detection -> Investigation -> Recommendation -> Approval -> Execution -> Verification.
    """
    cards: List[str] = []
    for idx, stg in enumerate(stages, start=1):
        state = str(stg.get("status", "pending")).lower()
        css_cls = "sx-stage"
        badge_txt = "PENDING"
        badge_col = "#64748B"
        if state == "completed":
            css_cls += " sx-stage-completed"
            badge_txt = "DONE"
            badge_col = "#10B981"
        elif state == "active":
            css_cls += " sx-stage-active"
            badge_txt = "ACTIVE"
            badge_col = "#00E5FF"
        elif state == "rejected":
            css_cls += " sx-stage-rejected"
            badge_txt = "HALTED"
            badge_col = "#EF4444"

        cards.append(
            f'<div class="{css_cls}">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;">'
            f'<span style="font-weight:700;color:#F8FAFC;font-size:0.78rem;">{idx}. {safe_text(stg.get("stage", ""))}</span>'
            f'<span style="color:{badge_col};font-size:0.65rem;font-weight:700;">{badge_txt}</span></div>'
            f'<div class="sx-mono" style="color:#94A3B8;font-size:0.68rem;margin-bottom:4px;">{safe_text(stg.get("time", "—"))}</div>'
            f'<div style="color:#CBD5E1;font-size:0.72rem;line-height:1.35;">{safe_text(stg.get("detail", ""))}</div>'
            '</div>'
        )

    st.markdown(f'<div class="sx-pipeline">{"".join(cards)}</div>', unsafe_allow_html=True)
