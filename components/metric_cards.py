"""
KPI metric cards, responsive KPI grids, and structured page banners for SENTINEL X.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import streamlit as st

from services.formatting import badge_html, safe_text


def render_page_banner(title: str, subtitle: str, right_badge: Optional[str] = None) -> None:
    """Render an enterprise header banner at the top of a page."""
    badge_markup = badge_html(right_badge, "#00E5FF") if right_badge else ""
    html_block = (
        '<div class="sx-page-banner">'
        f'<div><h1 class="sx-page-title">{safe_text(title)}</h1>'
        f'<div class="sx-page-subtitle">{safe_text(subtitle)}</div></div>'
        f'<div>{badge_markup}</div></div>'
    )
    st.markdown(html_block, unsafe_allow_html=True)


def _kpi_card_html(
    label: str,
    value: str,
    delta: str = "",
    delta_color: str = "#94A3B8",
    accent_color: str = "#00E5FF",
) -> str:
    delta_html = f'<div class="sx-kpi-delta" style="color:{delta_color};">{safe_text(delta)}</div>' if delta else ""
    return (
        f'<div class="sx-kpi-card" style="border-top-color:{accent_color}66;">'
        f'<div class="sx-kpi-label">{safe_text(label)}</div>'
        f'<div class="sx-kpi-value" style="color:#F8FAFC;">{safe_text(value)}</div>'
        f'{delta_html}</div>'
    )


def render_kpi_card(
    label: str,
    value: str,
    delta: str = "",
    delta_color: str = "#94A3B8",
    accent_color: str = "#00E5FF",
) -> None:
    """Render a single glassmorphism KPI card."""
    st.markdown(_kpi_card_html(label, value, delta, delta_color, accent_color), unsafe_allow_html=True)


def render_kpi_grid(cards: List[Dict[str, Any]]) -> None:
    """Render a responsive auto-fit KPI grid that never squeezes text mid-word."""
    items = "".join(
        _kpi_card_html(
            label=str(c.get("label", "")),
            value=str(c.get("value", "")),
            delta=str(c.get("delta", "")),
            delta_color=str(c.get("delta_color", "#94A3B8")),
            accent_color=str(c.get("accent_color", "#00E5FF")),
        )
        for c in cards
    )
    st.markdown(f'<div class="sx-kpi-grid">{items}</div>', unsafe_allow_html=True)
