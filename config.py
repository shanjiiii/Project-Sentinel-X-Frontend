"""
Central configuration for SENTINEL X — Enterprise AI Autonomous Operations Platform.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List


APP_NAME = "SENTINEL X"
APP_TAGLINE = "Intelligent Infrastructure. Autonomous Resilience."
APP_VERSION = "2.4.0-nexus"
HACKATHON_EDITION = "TRIVORA 2026 Enterprise Build"

NAV_ITEMS: List[Dict[str, str]] = [
    {"id": "command_center", "label": "Command Center", "icon": "◈", "group": "OPERATIONS"},
    {"id": "infrastructure", "label": "Infrastructure Monitor", "icon": "⬡", "group": "OPERATIONS"},
    {"id": "incident_correlation", "label": "AI Incident Correlation", "icon": "⟁", "group": "AUTONOMOUS AI"},
    {"id": "autonomous_recovery", "label": "Autonomous Recovery", "icon": "⚡", "group": "AUTONOMOUS AI"},
    {"id": "simulator", "label": "What-If Simulator", "icon": "⚗", "group": "RESILIENCE LAB"},
    {"id": "predictive_radar", "label": "Predictive Failure Radar", "icon": "◎", "group": "RESILIENCE LAB"},
    {"id": "incident_intelligence", "label": "Incident Intelligence", "icon": "▤", "group": "GOVERNANCE"},
    {"id": "reports", "label": "Post-Incident Reports", "icon": "✦", "group": "GOVERNANCE"},
    {"id": "settings", "label": "System Configuration", "icon": "⚙", "group": "SYSTEM"},
]

ENVIRONMENTS: List[str] = [
    "PROD-US-EAST-1",
    "PROD-EU-WEST-1",
    "STAGING-CORE-01",
    "DR-AP-SOUTH-1",
]


@dataclass(frozen=True)
class RiskTier:
    label: str
    min_score: int
    max_score: int
    color: str
    requires_approval: bool


RISK_TIERS: List[RiskTier] = [
    RiskTier("LOW", 0, 30, "#10B981", True),
    RiskTier("MEDIUM", 31, 65, "#F59E0B", True),
    RiskTier("HIGH", 66, 85, "#F97316", True),
    RiskTier("CRITICAL", 86, 100, "#EF4444", True),
]


@dataclass
class BackendConfig:
    base_url: str = "http://127.0.0.1:8000"
    ws_url: str = "ws://127.0.0.1:8000/ws/telemetry"
    timeout_seconds: float = 2.0
    poll_interval_seconds: int = 5
    allow_mock_fallback: bool = True
    verify_ssl: bool = True
    api_endpoints: Dict[str, str] = field(
        default_factory=lambda: {
            "health": "/api/health",
            "host": "/api/host",
            "demo_reset": "/api/demo/reset",
            "metrics": "/api/metrics",
            "services": "/api/services",
            "incidents": "/api/incidents",
            "incident_detail": "/api/incidents/{id}",
            "incident_inject": "/api/incidents/inject",
            "correlations": "/api/correlations",
            "recovery_list": "/api/recovery",
            "recovery_approve": "/api/recovery/approve",
            "recovery_reject": "/api/recovery/reject",
            "recovery_execute": "/api/recovery/execute",
            "recovery_rollback": "/api/recovery/rollback",
            "recovery_audit": "/api/recovery/audit",
            "simulator_run": "/api/simulator/run",
            "predictions": "/api/predictions",
            "reports": "/api/reports",
        }
    )


def classify_risk(score: int) -> RiskTier:
    """Map a 0-100 risk score to its enterprise risk classification."""
    clamped = max(0, min(100, int(score)))
    for tier in RISK_TIERS:
        if tier.min_score <= clamped <= tier.max_score:
            return tier
    return RISK_TIERS[-1]
