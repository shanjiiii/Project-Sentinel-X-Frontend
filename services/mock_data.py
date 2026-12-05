"""
Realistic, clearly-labelled mock data generators for SENTINEL X.
Used ONLY when the FastAPI backend is unavailable or mock mode is selected.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd

from config import classify_risk


def _now_utc() -> datetime:
    return datetime.now(timezone.utc).replace(microsecond=0)


def get_mock_health(environment: str = "PROD-US-EAST-1") -> Dict[str, Any]:
    return {
        "status": "DEGRADED",
        "environment": environment,
        "health_score": 84.2,
        "monitored_services": 12,
        "healthy_services": 9,
        "degraded_services": 2,
        "critical_services": 1,
        "active_incidents": 3,
        "critical_alerts": 4,
        "recovery_success_rate": 96.8,
        "mttr_seconds": 194,
        "uptime_sla": 99.94,
        "cpu_avg": 61.4,
        "memory_avg": 74.8,
        "disk_avg": 58.2,
        "network_gbps": 4.82,
        "api_latency_p95_ms": 286.0,
        "service_availability": 99.62,
        "data_source": "mock",
        "timestamp": _now_utc().isoformat(),
    }


def get_mock_services() -> Dict[str, Any]:
    now_str = _now_utc().isoformat()
    services: List[Dict[str, Any]] = [
        {
            "id": "ingress-edge-waf",
            "name": "Ingress Edge WAF",
            "tier": "Edge",
            "status": "HEALTHY",
            "region": "us-east-1",
            "cpu": 38.4,
            "memory": 46.2,
            "disk": 31.0,
            "latency_ms": 14.2,
            "error_rate": 0.12,
            "rps": 18420,
            "availability": 99.99,
            "owner": "NetSec Platform",
            "host": "edge-waf-01.nexus.internal",
            "depends_on": ["api-gateway"],
            "updated_at": now_str,
        },
        {
            "id": "api-gateway",
            "name": "Core API Gateway",
            "tier": "Gateway",
            "status": "DEGRADED",
            "region": "us-east-1",
            "cpu": 71.8,
            "memory": 68.5,
            "disk": 42.1,
            "latency_ms": 286.0,
            "error_rate": 4.95,
            "rps": 14950,
            "availability": 99.12,
            "owner": "Core Routing SRE",
            "host": "apigw-cluster-a.nexus.internal",
            "depends_on": ["auth-service", "checkout-api", "telemetry-ingest"],
            "updated_at": now_str,
        },
        {
            "id": "auth-service",
            "name": "Authentication Service",
            "tier": "Application",
            "status": "DEGRADED",
            "region": "us-east-1",
            "cpu": 64.2,
            "memory": 72.1,
            "disk": 39.4,
            "latency_ms": 612.0,
            "error_rate": 14.8,
            "rps": 4380,
            "availability": 96.40,
            "owner": "Identity & Access",
            "host": "auth-svc-04.nexus.internal",
            "depends_on": ["postgres-primary-01", "redis-session-cluster", "identity-provider"],
            "updated_at": now_str,
        },
        {
            "id": "identity-provider",
            "name": "OIDC Token Broker",
            "tier": "Application",
            "status": "HEALTHY",
            "region": "us-east-1",
            "cpu": 41.0,
            "memory": 52.3,
            "disk": 28.0,
            "latency_ms": 34.5,
            "error_rate": 0.21,
            "rps": 2910,
            "availability": 99.97,
            "owner": "Identity & Access",
            "host": "oidc-broker-02.nexus.internal",
            "depends_on": ["redis-session-cluster"],
            "updated_at": now_str,
        },
        {
            "id": "checkout-api",
            "name": "Checkout Orchestrator",
            "tier": "Application",
            "status": "DEGRADED",
            "region": "us-east-1",
            "cpu": 69.5,
            "memory": 76.4,
            "disk": 45.2,
            "latency_ms": 495.0,
            "error_rate": 6.40,
            "rps": 3620,
            "availability": 98.35,
            "owner": "Commerce Core",
            "host": "checkout-pod-11.nexus.internal",
            "depends_on": ["postgres-primary-01", "payment-processor", "kafka-event-bus"],
            "updated_at": now_str,
        },
        {
            "id": "payment-processor",
            "name": "Payment Settlement Engine",
            "tier": "Application",
            "status": "HEALTHY",
            "region": "us-east-1",
            "cpu": 48.2,
            "memory": 59.1,
            "disk": 37.8,
            "latency_ms": 88.0,
            "error_rate": 0.18,
            "rps": 1410,
            "availability": 99.98,
            "owner": "FinOps Systems",
            "host": "pay-engine-03.nexus.internal",
            "depends_on": ["postgres-replica-02", "kafka-event-bus"],
            "updated_at": now_str,
        },
        {
            "id": "postgres-primary-01",
            "name": "PostgreSQL Primary DB",
            "tier": "Data",
            "status": "CRITICAL",
            "region": "us-east-1",
            "cpu": 91.6,
            "memory": 88.4,
            "disk": 76.9,
            "latency_ms": 1840.0,
            "error_rate": 18.2,
            "rps": 9120,
            "availability": 94.10,
            "owner": "Data Reliability",
            "host": "pg-primary-01.db.internal",
            "depends_on": ["postgres-replica-02"],
            "updated_at": now_str,
        },
        {
            "id": "postgres-replica-02",
            "name": "PostgreSQL Read Replica",
            "tier": "Data",
            "status": "HEALTHY",
            "region": "us-east-1",
            "cpu": 44.1,
            "memory": 61.8,
            "disk": 75.4,
            "latency_ms": 21.4,
            "error_rate": 0.05,
            "rps": 6840,
            "availability": 99.99,
            "owner": "Data Reliability",
            "host": "pg-replica-02.db.internal",
            "depends_on": [],
            "updated_at": now_str,
        },
        {
            "id": "redis-session-cluster",
            "name": "Redis Session Cluster",
            "tier": "Cache",
            "status": "HEALTHY",
            "region": "us-east-1",
            "cpu": 36.8,
            "memory": 64.9,
            "disk": 22.0,
            "latency_ms": 3.8,
            "error_rate": 0.02,
            "rps": 24100,
            "availability": 99.99,
            "owner": "Cache Infra",
            "host": "redis-clus-01.cache.internal",
            "depends_on": [],
            "updated_at": now_str,
        },
        {
            "id": "kafka-event-bus",
            "name": "Kafka Event Backbone",
            "tier": "Messaging",
            "status": "HEALTHY",
            "region": "us-east-1",
            "cpu": 52.3,
            "memory": 67.0,
            "disk": 68.5,
            "latency_ms": 11.2,
            "error_rate": 0.04,
            "rps": 31200,
            "availability": 99.99,
            "owner": "Streaming Platform",
            "host": "kafka-brk-01.msg.internal",
            "depends_on": [],
            "updated_at": now_str,
        },
        {
            "id": "k8s-worker-pool-a",
            "name": "K8s Compute Pool Alpha",
            "tier": "Compute",
            "status": "DEGRADED",
            "region": "us-east-1",
            "cpu": 74.2,
            "memory": 86.7,
            "disk": 59.3,
            "latency_ms": 29.0,
            "error_rate": 0.45,
            "rps": 7600,
            "availability": 99.78,
            "owner": "Cloud Compute",
            "host": "k8s-pool-a.compute.internal",
            "depends_on": ["telemetry-ingest"],
            "updated_at": now_str,
        },
        {
            "id": "telemetry-ingest",
            "name": "Telemetry Stream Collector",
            "tier": "Observability",
            "status": "HEALTHY",
            "region": "us-east-1",
            "cpu": 47.9,
            "memory": 58.6,
            "disk": 64.2,
            "latency_ms": 16.4,
            "error_rate": 0.01,
            "rps": 42800,
            "availability": 99.99,
            "owner": "Observability Eng",
            "host": "otel-ingest-01.obs.internal",
            "depends_on": ["kafka-event-bus"],
            "updated_at": now_str,
        },
    ]
    return {"services": services, "data_source": "mock", "updated_at": now_str}


def get_mock_metrics(window: str = "1h", tick: int = 0) -> Dict[str, Any]:
    window_points = {"15m": 30, "1h": 60, "6h": 72, "24h": 96}.get(window, 60)
    step_minutes = {"15m": 0.5, "1h": 1, "6h": 5, "24h": 15}.get(window, 1)

    now = _now_utc()
    rng = np.random.default_rng(seed=2026 + tick)
    timestamps = [
        (now - timedelta(minutes=step_minutes * (window_points - 1 - i))).strftime("%H:%M:%S")
        for i in range(window_points)
    ]

    x = np.linspace(0, 4 * np.pi, window_points)
    # Realistic surge in final 20% of window representing DB pool contention
    surge = np.zeros(window_points)
    surge_start = int(window_points * 0.78)
    surge[surge_start:] = np.linspace(0, 1, window_points - surge_start) ** 1.3

    cpu = np.clip(52 + 8 * np.sin(x) + 18 * surge + rng.normal(0, 1.8, window_points), 15, 98)
    memory = np.clip(64 + 4 * np.cos(x * 0.6) + 16 * surge + rng.normal(0, 0.9, window_points), 25, 97)
    disk = np.clip(54 + np.linspace(0, 3.5, window_points) + rng.normal(0, 0.4, window_points), 20, 95)
    network_gbps = np.clip(3.8 + 0.7 * np.sin(x * 1.2) + 1.4 * surge + rng.normal(0, 0.18, window_points), 0.8, 12.0)

    latency_p50 = np.clip(38 + 6 * np.sin(x) + 115 * surge + rng.normal(0, 4, window_points), 12, 600)
    latency_p95 = np.clip(92 + 14 * np.sin(x) + 340 * surge + rng.normal(0, 9, window_points), 28, 1900)
    latency_p99 = np.clip(148 + 22 * np.sin(x) + 620 * surge + rng.normal(0, 16, window_points), 45, 2900)
    error_rate = np.clip(0.25 + 7.2 * surge + rng.normal(0, 0.12, window_points), 0.02, 25.0)
    availability = np.clip(99.98 - 0.65 * surge + rng.normal(0, 0.02, window_points), 94.0, 100.0)

    df = pd.DataFrame(
        {
            "timestamp": timestamps,
            "cpu_pct": np.round(cpu, 2),
            "memory_pct": np.round(memory, 2),
            "disk_pct": np.round(disk, 2),
            "network_gbps": np.round(network_gbps, 2),
            "latency_p50_ms": np.round(latency_p50, 1),
            "latency_p95_ms": np.round(latency_p95, 1),
            "latency_p99_ms": np.round(latency_p99, 1),
            "error_rate_pct": np.round(error_rate, 2),
            "availability_pct": np.round(availability, 3),
        }
    )
    return {
        "window": window,
        "series": df.to_dict(orient="records"),
        "data_source": "mock",
        "generated_at": now.isoformat(),
    }


def get_mock_correlations() -> Dict[str, Any]:
    now = _now_utc()
    t0 = now - timedelta(minutes=11)

    clusters: List[Dict[str, Any]] = [
        {
            "incident_id": "INC-2026-0412",
            "title": "Primary PostgreSQL Pool Saturation & Downstream Auth Cascade",
            "severity": "CRITICAL",
            "status": "ACTIVE",
            "detected_at": t0.strftime("%Y-%m-%d %H:%M:%S UTC"),
            "root_cause_candidate": "postgres-primary-01",
            "affected_services": [
                "postgres-primary-01",
                "auth-service",
                "checkout-api",
                "api-gateway",
            ],
            "noise_reduction": "5 raw alerts collapsed into 1 parent incident (80% alert reduction)",
            "impact_assessment": (
                "14.8% of authentication requests returning HTTP 503/504; checkout p95 latency "
                "elevated by 412%; ~4,200 active user sessions experiencing degraded login/token refresh."
            ),
            "ai_explanation": (
                "Temporal ordering and dependency topology strongly indicate that lock contention and "
                "connection pool exhaustion on `postgres-primary-01` preceded downstream failures in "
                "`auth-service`, `checkout-api`, and `api-gateway` by 35–90 seconds. "
                "Note: Correlation telemetry supports this as the highest-probability hypothesis (84%), "
                "not proven causation until pg_stat_activity lock trees are verified."
            ),
            "causation_disclaimer": (
                "Epistemic Guardrail: Statistical correlation & temporal precedence indicate probable "
                "database origin (84% confidence). Direct causal confirmation requires execution-plan inspection."
            ),
            "root_cause_probabilities": [
                {
                    "hypothesis": "PostgreSQL Primary Lock Contention & Pool Exhaustion",
                    "service": "postgres-primary-01",
                    "probability": 84,
                    "evidence": "Pool saturation hit 98/100 connections 42s before auth-service 503s.",
                },
                {
                    "hypothesis": "Auth Service Thread Pool Deadlock on Retry Storm",
                    "service": "auth-service",
                    "probability": 11,
                    "evidence": "Auth worker threads spiked to 92% after DB timeouts began.",
                },
                {
                    "hypothesis": "Redis Session Cluster Cache Stampede",
                    "service": "redis-session-cluster",
                    "probability": 5,
                    "evidence": "Cache hit ratio dipped slightly (98.4% -> 94.1%), remaining healthy.",
                },
            ],
            "supporting_evidence": [
                "T+00:00 — `postgres-primary-01` query p95 climbed from 42ms to 1,840ms (43.8x baseline).",
                "T+00:18 — PgBouncer active client connections reached 98/100 (98% pool saturation).",
                "T+00:42 — `auth-service` DB acquisition wait exceeded 2,000ms timeout threshold.",
                "T+00:58 — `api-gateway` upstream 504 error rate rose from 0.14% to 4.95%.",
                "T+01:15 — `checkout-api` Apdex score dropped from 0.98 to 0.61.",
            ],
            "child_alerts": [
                {
                    "alert_id": "ALT-901",
                    "service": "postgres-primary-01",
                    "metric": "db.query.latency_p95",
                    "title": "Database response time increased",
                    "observed": "1,840 ms (baseline 42 ms)",
                    "severity": "CRITICAL",
                    "timestamp": (t0 + timedelta(seconds=0)).strftime("%H:%M:%S UTC"),
                    "correlation_weight": 0.96,
                },
                {
                    "alert_id": "ALT-902",
                    "service": "postgres-primary-01",
                    "metric": "db.pool.utilization",
                    "title": "Database connection pool exhausted",
                    "observed": "98 / 100 active slots",
                    "severity": "CRITICAL",
                    "timestamp": (t0 + timedelta(seconds=18)).strftime("%H:%M:%S UTC"),
                    "correlation_weight": 0.94,
                },
                {
                    "alert_id": "ALT-903",
                    "service": "api-gateway",
                    "metric": "http.server.duration_p95",
                    "title": "API latency increased",
                    "observed": "286 ms (baseline 64 ms)",
                    "severity": "HIGH",
                    "timestamp": (t0 + timedelta(seconds=42)).strftime("%H:%M:%S UTC"),
                    "correlation_weight": 0.88,
                },
                {
                    "alert_id": "ALT-904",
                    "service": "auth-service",
                    "metric": "auth.login.failure_rate",
                    "title": "Authentication requests failing",
                    "observed": "14.8% HTTP 503/504",
                    "severity": "CRITICAL",
                    "timestamp": (t0 + timedelta(seconds=58)).strftime("%H:%M:%S UTC"),
                    "correlation_weight": 0.91,
                },
                {
                    "alert_id": "ALT-905",
                    "service": "checkout-api",
                    "metric": "app.apdex.score",
                    "title": "Application response time deteriorating",
                    "observed": "Apdex 0.61 (SLA 0.95)",
                    "severity": "HIGH",
                    "timestamp": (t0 + timedelta(seconds=75)).strftime("%H:%M:%S UTC"),
                    "correlation_weight": 0.85,
                },
            ],
        },
        {
            "incident_id": "INC-2026-0413",
            "title": "K8s Compute Pool Alpha Gradual Heap Exhaustion",
            "severity": "HIGH",
            "status": "ACTIVE",
            "detected_at": (now - timedelta(minutes=24)).strftime("%Y-%m-%d %H:%M:%S UTC"),
            "root_cause_candidate": "k8s-worker-pool-a",
            "affected_services": ["k8s-worker-pool-a", "checkout-api"],
            "noise_reduction": "3 raw alerts collapsed into 1 parent incident (67% alert reduction)",
            "impact_assessment": (
                "Node memory utilization at 86.7% with monotonic +1.42%/min slope over 10 minutes. "
                "No user-facing outage yet, but OOMKill risk projected if trend continues."
            ),
            "ai_explanation": (
                "Memory growth isolated to `k8s-worker-pool-a` worker pods running batch invoice PDF serialization. "
                "Garbage collection pause durations increased 2.8x over the past 10 minutes."
            ),
            "causation_disclaimer": (
                "Epistemic Guardrail: High statistical correlation with recent worker deployment v2.18.4; "
                "heap dump confirmation recommended before permanent code attribution."
            ),
            "root_cause_probabilities": [
                {
                    "hypothesis": "Unbounded Buffer Allocation in Batch Worker v2.18.4",
                    "service": "k8s-worker-pool-a",
                    "probability": 79,
                    "evidence": "RSS grew linearly (+1.42%/min) starting 12m post-rollout.",
                },
                {
                    "hypothesis": "Telemetry Collector Sidecar Memory Pressure",
                    "service": "telemetry-ingest",
                    "probability": 14,
                    "evidence": "Sidecar RSS up 9%, still within container cgroup limit.",
                },
                {
                    "hypothesis": "Traffic Burst from Checkout Webhook Retries",
                    "service": "checkout-api",
                    "probability": 7,
                    "evidence": "Pod request rate up only 6% over hourly mean.",
                },
            ],
            "supporting_evidence": [
                "T+00:00 — Pod RSS crossed 72% warning watermark on `k8s-worker-pool-a`.",
                "T+05:00 — JVM/Python GC pause time rose from 18ms to 51ms.",
                "T+10:00 — Linear regression confirms +1.42%/min climb (R² = 0.96).",
            ],
            "child_alerts": [
                {
                    "alert_id": "ALT-911",
                    "service": "k8s-worker-pool-a",
                    "metric": "node.memory.utilization",
                    "title": "Sustained memory pressure rising",
                    "observed": "86.7% (+1.42%/min)",
                    "severity": "HIGH",
                    "timestamp": (now - timedelta(minutes=14)).strftime("%H:%M:%S UTC"),
                    "correlation_weight": 0.93,
                },
                {
                    "alert_id": "ALT-912",
                    "service": "k8s-worker-pool-a",
                    "metric": "runtime.gc.pause_ms",
                    "title": "Garbage collection pause spike",
                    "observed": "51.4 ms avg",
                    "severity": "MEDIUM",
                    "timestamp": (now - timedelta(minutes=9)).strftime("%H:%M:%S UTC"),
                    "correlation_weight": 0.81,
                },
                {
                    "alert_id": "ALT-913",
                    "service": "checkout-api",
                    "metric": "worker.queue.lag",
                    "title": "Async export queue lag increasing",
                    "observed": "1,420 pending jobs",
                    "severity": "MEDIUM",
                    "timestamp": (now - timedelta(minutes=4)).strftime("%H:%M:%S UTC"),
                    "correlation_weight": 0.74,
                },
            ],
        },
        {
            "incident_id": "INC-2026-0414",
            "title": "API Gateway Upstream Rate-Limiter Burst Throttling",
            "severity": "MEDIUM",
            "status": "MONITORING",
            "detected_at": (now - timedelta(minutes=38)).strftime("%Y-%m-%d %H:%M:%S UTC"),
            "root_cause_candidate": "api-gateway",
            "affected_services": ["api-gateway", "ingress-edge-waf"],
            "noise_reduction": "2 raw alerts collapsed into 1 parent incident (50% alert reduction)",
            "impact_assessment": (
                "Elevated 429 responses on public `/v2/oauth/token` endpoint caused by client retry loop."
            ),
            "ai_explanation": (
                "WAF and API Gateway telemetry indicate concentrated burst traffic from 3 enterprise API clients "
                "triggering token-bucket throttling without degrading internal core compute."
            ),
            "causation_disclaimer": (
                "Epistemic Guardrail: Pattern matches automated client retry storm; IP reputation check pending."
            ),
            "root_cause_probabilities": [
                {
                    "hypothesis": "Partner Client Unbacked Retry Loop",
                    "service": "api-gateway",
                    "probability": 88,
                    "evidence": "82% of 429s originate from 3 static partner CIDR blocks.",
                },
                {
                    "hypothesis": "WAF Edge Rule Misconfiguration",
                    "service": "ingress-edge-waf",
                    "probability": 12,
                    "evidence": "Rule hash unchanged for 9 days.",
                },
            ],
            "supporting_evidence": [
                "T+00:00 — `/v2/oauth/token` 429 rate climbed to 3.2%.",
                "T+02:10 — Top 3 API keys accounted for 82% of throttled requests.",
            ],
            "child_alerts": [
                {
                    "alert_id": "ALT-921",
                    "service": "api-gateway",
                    "metric": "http.status.429_rate",
                    "title": "Gateway rate-limit rejections elevated",
                    "observed": "3.2% of requests",
                    "severity": "MEDIUM",
                    "timestamp": (now - timedelta(minutes=35)).strftime("%H:%M:%S UTC"),
                    "correlation_weight": 0.89,
                },
                {
                    "alert_id": "ALT-922",
                    "service": "ingress-edge-waf",
                    "metric": "waf.burst.score",
                    "title": "Anomalous client token burst detected",
                    "observed": "Burst index 7.4",
                    "severity": "LOW",
                    "timestamp": (now - timedelta(minutes=32)).strftime("%H:%M:%S UTC"),
                    "correlation_weight": 0.77,
                },
            ],
        },
    ]
    return {"clusters": clusters, "data_source": "mock", "updated_at": now.isoformat()}


def get_mock_incidents() -> Dict[str, Any]:
    clusters = get_mock_correlations()["clusters"]
    incidents: List[Dict[str, Any]] = []
    for c in clusters:
        incidents.append(
            {
                "id": c["incident_id"],
                "title": c["title"],
                "severity": c["severity"],
                "status": c["status"],
                "detected_at": c["detected_at"],
                "root_cause_service": c["root_cause_candidate"],
                "affected_services": c["affected_services"],
                "alert_count": len(c["child_alerts"]),
                "top_probability": c["root_cause_probabilities"][0]["probability"],
                "impact_assessment": c["impact_assessment"],
            }
        )
    return {"incidents": incidents, "data_source": "mock"}


def get_mock_recovery_actions() -> List[Dict[str, Any]]:
    now = _now_utc()
    actions = [
        {
            "action_id": "REC-8801",
            "incident_id": "INC-2026-0412",
            "target_service": "postgres-primary-01",
            "incident_description": (
                "Primary PostgreSQL connection pool saturated at 98/100 slots, causing cascading "
                "auth-service timeouts (14.8% 503s) and checkout latency spike."
            ),
            "root_cause_hypothesis": (
                "Long-running idle-in-transaction locks from reporting queries combined with "
                "under-provisioned PgBouncer transaction pool ceiling (84% AI confidence)."
            ),
            "recommended_action": (
                "Terminate idle-in-transaction sessions >120s, scale PgBouncer pool limit from 100 to 180, "
                "and route read-only auth lookups to postgres-replica-02."
            ),
            "execution_payload": (
                "sentinel-ctl db terminate-idle --min-age=120s --target=postgres-primary-01 && "
                "sentinel-ctl pgbouncer set-max-pool --size=180 && "
                "sentinel-ctl mesh shift-read-traffic --service=auth-service --replica=postgres-replica-02"
            ),
            "risk_score": 58,
            "risk_classification": classify_risk(58).label,
            "expected_impact": (
                "Expected to reduce DB p95 latency from 1,840ms to <65ms within 45s and restore "
                "auth-service success rate above 99.8%. Brief (<2s) connection drain on idle sessions."
            ),
            "approval_requirement": "HUMAN_APPROVAL_REQUIRED (Medium Risk · Production Data Tier)",
            "rollback_available": True,
            "rollback_plan": {
                "summary": "Restore PgBouncer max_client_conn=100 and revert read-replica traffic split to 100% primary.",
                "estimated_duration": "18 seconds",
                "steps": [
                    "Revert Envoy/Mesh read-routing rule for `auth-service` back to `postgres-primary-01`.",
                    "Reset PgBouncer `default_pool_size` to baseline (100) with graceful reload.",
                    "Verify replication lag <50ms and zero dropped active transactions.",
                ],
            },
            "status": "AWAITING APPROVAL",
            "approved_by": None,
            "rejection_reason": None,
            "timeline": [
                {"stage": "Detection", "status": "completed", "time": (now - timedelta(minutes=11)).strftime("%H:%M:%S UTC"), "detail": "5 correlated alerts detected across DB, Auth, Gateway."},
                {"stage": "Investigation", "status": "completed", "time": (now - timedelta(minutes=10)).strftime("%H:%M:%S UTC"), "detail": "Topology & temporal analysis isolated postgres-primary-01 (84%)."},
                {"stage": "Recommendation", "status": "completed", "time": (now - timedelta(minutes=9)).strftime("%H:%M:%S UTC"), "detail": "Generated PgBouncer + read-replica shift plan (Risk 58/100)."},
                {"stage": "Approval", "status": "active", "time": "Pending SRE", "detail": "Awaiting authorized operator confirmation before execution."},
                {"stage": "Execution", "status": "pending", "time": "—", "detail": "Backend-controlled execution gated on approval."},
                {"stage": "Verification", "status": "pending", "time": "—", "detail": "Post-action SLO & latency probe check."},
            ],
        },
        {
            "action_id": "REC-8802",
            "incident_id": "INC-2026-0413",
            "target_service": "k8s-worker-pool-a",
            "incident_description": (
                "K8s Compute Pool Alpha memory climbing steadily (+1.42%/min) toward 95% OOM threshold."
            ),
            "root_cause_hypothesis": (
                "Suspected buffer retention in batch worker v2.18.4 causing elevated GC pause durations (79% confidence)."
            ),
            "recommended_action": (
                "Perform rolling graceful pod recycle on k8s-worker-pool-a (maxUnavailable=1) and scale horizontal "
                "replicas from 6 to 9 to drain queued jobs safely."
            ),
            "execution_payload": (
                "kubectl rollout restart deployment/batch-worker -n prod-core && "
                "kubectl scale deployment/batch-worker --replicas=9 -n prod-core"
            ),
            "risk_score": 26,
            "risk_classification": classify_risk(26).label,
            "expected_impact": (
                "Reclaims ~42% heap memory across pool within 90s with zero dropped jobs due to graceful SIGTERM drain."
            ),
            "approval_requirement": "HUMAN_APPROVAL_REQUIRED (Standard Policy · Autonomous Guardrail)",
            "rollback_available": True,
            "rollback_plan": {
                "summary": "Scale replicas back to 6 and halt rolling restart if readiness probes fail.",
                "estimated_duration": "25 seconds",
                "steps": [
                    "Pause deployment rollout immediately.",
                    "Restore replica count to 6 baseline pods.",
                    "Verify queue lag stabilizes.",
                ],
            },
            "status": "AWAITING APPROVAL",
            "approved_by": None,
            "rejection_reason": None,
            "timeline": [
                {"stage": "Detection", "status": "completed", "time": (now - timedelta(minutes=14)).strftime("%H:%M:%S UTC"), "detail": "Predictive radar flagged +1.42%/min memory slope."},
                {"stage": "Investigation", "status": "completed", "time": (now - timedelta(minutes=12)).strftime("%H:%M:%S UTC"), "detail": "Isolated RSS growth to batch-worker pods."},
                {"stage": "Recommendation", "status": "completed", "time": (now - timedelta(minutes=10)).strftime("%H:%M:%S UTC"), "detail": "Low-risk rolling recycle + scale-out prepared (Risk 26/100)."},
                {"stage": "Approval", "status": "active", "time": "Pending SRE", "detail": "Awaiting operator approval."},
                {"stage": "Execution", "status": "pending", "time": "—", "detail": "Queued for K8s controller."},
                {"stage": "Verification", "status": "pending", "time": "—", "detail": "Memory <65% & queue lag <100 check."},
            ],
        },
        {
            "action_id": "REC-8803",
            "incident_id": "INC-2026-0414",
            "target_service": "api-gateway",
            "incident_description": (
                "Concentrated 429 burst traffic on `/v2/oauth/token` from 3 partner CIDR blocks."
            ),
            "root_cause_hypothesis": (
                "Partner SDK misconfiguration triggering unbacked retry loop without exponential jitter (88% confidence)."
            ),
            "recommended_action": (
                "Apply adaptive per-client token bucket cap (120 req/s) at Ingress Edge WAF for the 3 offending CIDRs."
            ),
            "execution_payload": (
                "sentinel-ctl waf apply-adaptive-cap --cidrs=198.51.100.14/32,203.0.113.8/32 --rps=120"
            ),
            "risk_score": 74,
            "risk_classification": classify_risk(74).label,
            "expected_impact": (
                "Eliminates gateway CPU overhead from retry storm; temporarily caps 3 partner tenants to 120 req/s."
            ),
            "approval_requirement": "SENIOR_SRE_APPROVAL_REQUIRED (High Risk · External Tenant Impact)",
            "rollback_available": True,
            "rollback_plan": {
                "summary": "Remove adaptive CIDR WAF override policy and restore default tenant quota.",
                "estimated_duration": "10 seconds",
                "steps": [
                    "Delete temporary WAF rate-override rule `waf-cap-8803`.",
                    "Confirm partner traffic flows under standard quota.",
                ],
            },
            "status": "AWAITING APPROVAL",
            "approved_by": None,
            "rejection_reason": None,
            "timeline": [
                {"stage": "Detection", "status": "completed", "time": (now - timedelta(minutes=35)).strftime("%H:%M:%S UTC"), "detail": "429 spike detected at API Gateway."},
                {"stage": "Investigation", "status": "completed", "time": (now - timedelta(minutes=32)).strftime("%H:%M:%S UTC"), "detail": "82% of burst traced to 3 partner CIDRs."},
                {"stage": "Recommendation", "status": "completed", "time": (now - timedelta(minutes=30)).strftime("%H:%M:%S UTC"), "detail": "Adaptive WAF cap scored 74/100 (High Risk)."},
                {"stage": "Approval", "status": "active", "time": "Pending SRE", "detail": "Requires senior approval due to tenant throttling."},
                {"stage": "Execution", "status": "pending", "time": "—", "detail": "Awaiting approval."},
                {"stage": "Verification", "status": "pending", "time": "—", "detail": "Confirm 429 rate <0.5%."},
            ],
        },
    ]
    return actions


def _build_forecast_series(
    values_hist: np.ndarray,
    horizon_steps: int,
    step_minutes: int,
    threshold: float,
    unit: str,
    metric_name: str,
    service: str,
) -> Dict[str, Any]:
    now = _now_utc()
    n_hist = len(values_hist)
    x_hist = np.arange(n_hist, dtype=float)

    # Linear regression on measured historical window
    slope, intercept = np.polyfit(x_hist, values_hist, 1)
    fitted_hist = slope * x_hist + intercept
    residuals = values_hist - fitted_hist
    ss_res = float(np.sum(residuals ** 2))
    ss_tot = float(np.sum((values_hist - np.mean(values_hist)) ** 2)) or 1e-6
    r2 = max(0.0, min(0.99, 1.0 - ss_res / ss_tot))
    std_err = float(np.std(residuals))

    x_fore = np.arange(n_hist, n_hist + horizon_steps, dtype=float)
    y_fore = np.clip(slope * x_fore + intercept, 0.0, 100.0 if unit == "%" else 5000.0)
    # Expanding 95% confidence band across horizon
    horizon_spread = np.sqrt(1.0 + (x_fore - n_hist + 1) / max(n_hist, 1))
    margin = 1.96 * max(std_err, 0.6) * horizon_spread
    y_upper = np.clip(y_fore + margin, 0.0, 100.0 if unit == "%" else 5000.0)
    y_lower = np.clip(y_fore - margin, 0.0, 100.0 if unit == "%" else 5000.0)

    hist_times = [
        (now - timedelta(minutes=step_minutes * (n_hist - 1 - i))).strftime("%H:%M")
        for i in range(n_hist)
    ]
    fore_times = [
        (now + timedelta(minutes=step_minutes * (i + 1))).strftime("%H:%M")
        for i in range(horizon_steps)
    ]

    slope_per_min = slope / max(step_minutes, 1)
    current_val = float(values_hist[-1])
    eta_minutes: float | None = None
    if slope_per_min > 0.05 and current_val < threshold:
        eta_minutes = round((threshold - current_val) / slope_per_min, 1)

    confidence_pct = round(max(42.0, min(96.0, 55.0 + 40.0 * r2)), 1)

    return {
        "metric_name": metric_name,
        "service": service,
        "unit": unit,
        "threshold": threshold,
        "current_value": round(current_val, 2),
        "projected_end_value": round(float(y_fore[-1]), 2),
        "slope_per_min": round(slope_per_min, 3),
        "r_squared": round(r2, 3),
        "confidence_pct": confidence_pct,
        "eta_to_threshold_min": eta_minutes,
        "sample_count": n_hist,
        "hist_timestamps": hist_times,
        "hist_values": [round(float(v), 2) for v in values_hist],
        "fore_timestamps": fore_times,
        "fore_values": [round(float(v), 2) for v in y_fore],
        "fore_upper": [round(float(v), 2) for v in y_upper],
        "fore_lower": [round(float(v), 2) for v in y_lower],
    }


def get_mock_predictions(horizon_minutes: int = 30) -> Dict[str, Any]:
    step_minutes = 1
    n_hist = 20
    horizon_steps = max(10, int(horizon_minutes // step_minutes))
    rng = np.random.default_rng(42)

    # 1. Memory trend: consistent +1.42%/min increase over last 10+ min
    mem_base = np.concatenate(
        [
            np.linspace(68.0, 72.5, 10) + rng.normal(0, 0.35, 10),
            np.linspace(72.6, 86.8, 10) + rng.normal(0, 0.25, 10),
        ]
    )
    mem_forecast = _build_forecast_series(
        mem_base,
        horizon_steps=horizon_steps,
        step_minutes=step_minutes,
        threshold=95.0,
        unit="%",
        metric_name="Memory Utilization",
        service="k8s-worker-pool-a",
    )

    # 2. CPU trend: rising toward saturation on postgres-primary-01
    cpu_base = np.linspace(64.0, 90.4, n_hist) + rng.normal(0, 1.1, n_hist)
    cpu_forecast = _build_forecast_series(
        cpu_base,
        horizon_steps=horizon_steps,
        step_minutes=step_minutes,
        threshold=95.0,
        unit="%",
        metric_name="CPU Utilization",
        service="postgres-primary-01",
    )

    # 3. Disk utilization: steady gradual growth (healthy margin)
    disk_base = np.linspace(74.8, 76.9, n_hist) + rng.normal(0, 0.08, n_hist)
    disk_forecast = _build_forecast_series(
        disk_base,
        horizon_steps=horizon_steps,
        step_minutes=step_minutes,
        threshold=90.0,
        unit="%",
        metric_name="Disk Utilization",
        service="postgres-primary-01",
    )

    # 4. API Latency trend: elevated slope
    lat_base = np.linspace(95.0, 286.0, n_hist) + rng.normal(0, 8.0, n_hist)
    lat_forecast = _build_forecast_series(
        lat_base,
        horizon_steps=horizon_steps,
        step_minutes=step_minutes,
        threshold=500.0,
        unit="ms",
        metric_name="API Latency (p95)",
        service="api-gateway",
    )

    warnings: List[Dict[str, Any]] = [
        {
            "id": "PRD-001",
            "severity": "HIGH",
            "service": "k8s-worker-pool-a",
            "metric": "Memory Utilization",
            "message": (
                "Memory consumption has increased consistently over the last 10 minutes. "
                "Based on the observed trend, resource exhaustion may occur if the current pattern continues."
            ),
            "observed_evidence": (
                f"Measured 20-sample window slope: +{mem_forecast['slope_per_min']}%/min "
                f"(R² = {mem_forecast['r_squared']}). Projected threshold (95%) breach in "
                f"~{mem_forecast['eta_to_threshold_min']} min."
            ),
            "confidence_pct": mem_forecast["confidence_pct"],
        },
        {
            "id": "PRD-002",
            "severity": "CRITICAL",
            "service": "postgres-primary-01",
            "metric": "CPU Utilization",
            "message": (
                "PostgreSQL Primary CPU utilization shows sustained upward acceleration across the "
                "last 20 minutes; saturation above 95% is statistically likely without load shedding."
            ),
            "observed_evidence": (
                f"Measured slope: +{cpu_forecast['slope_per_min']}%/min "
                f"(R² = {cpu_forecast['r_squared']}). ETA to 95% ceiling: "
                f"~{cpu_forecast['eta_to_threshold_min']} min."
            ),
            "confidence_pct": cpu_forecast["confidence_pct"],
        },
        {
            "id": "PRD-003",
            "severity": "MEDIUM",
            "service": "api-gateway",
            "metric": "API Latency (p95)",
            "message": (
                "Gateway p95 latency trend indicates probable SLA breach (>500ms) if upstream DB "
                "query queueing continues."
            ),
            "observed_evidence": (
                f"Observed trend: +{lat_forecast['slope_per_min']} ms/min "
                f"(R² = {lat_forecast['r_squared']})."
            ),
            "confidence_pct": lat_forecast["confidence_pct"],
        },
    ]

    return {
        "horizon_minutes": horizon_minutes,
        "forecasts": [mem_forecast, cpu_forecast, disk_forecast, lat_forecast],
        "warnings": warnings,
        "methodology": (
            "Ordinary least-squares linear trend regression over measured 1-minute telemetry intervals "
            "with 95% residual prediction intervals. Forecasts reflect statistical continuation of "
            "measured trends, not deterministic guarantees."
        ),
        "data_source": "mock",
        "generated_at": _now_utc().isoformat(),
    }


def get_mock_reports() -> List[Dict[str, Any]]:
    now = _now_utc()
    return [
        {
            "report_id": "PIR-2026-0089",
            "incident_id": "INC-2026-0398",
            "title": "Redis Session Cluster Eviction Storm & Token Cache Miss Spike",
            "severity": "HIGH",
            "status": "RECOVERED",
            "generated_at": (now - timedelta(hours=6)).strftime("%Y-%m-%d %H:%M:%S UTC"),
            "time_to_recover": "2m 48s",
            "services_affected": ["redis-session-cluster", "auth-service", "identity-provider"],
            "what_happened": (
                "At 08:14 UTC, Redis eviction rate spiked to 4,100 keys/sec after an uncached session "
                "metadata migration doubled average key size, causing auth-service p95 latency to rise to 390ms."
            ),
            "why_it_happened": (
                "The `session:v3` payload change omitted TTL compression, pushing cluster memory above the "
                "volatile-lru 85% maxmemory threshold."
            ),
            "supporting_evidence": [
                "Redis `evicted_keys` counter jumped from 0/s to 4,120/s at 08:14:12 UTC.",
                "Cache hit ratio declined from 99.1% to 81.4% within 90 seconds.",
                "Auth-service fallback DB reads increased by 340%.",
            ],
            "recovery_action": (
                "Expanded Redis cluster memory quota by +8 GB across 3 shards and enabled zstd session compression."
            ),
            "approval_details": "Approved by Alex Vance (Principal SRE) · Risk Score 34/100 (MEDIUM) · Verified 08:17 UTC.",
            "preventive_recommendations": [
                "Enforce CI payload-size budget tests on `session:v3` schemas.",
                "Add Predictive Failure Radar alert on Redis memory fragmentation ratio >1.4.",
                "Pre-warm read-through cache limits prior to schema migrations.",
            ],
        },
        {
            "report_id": "PIR-2026-0088",
            "incident_id": "INC-2026-0381",
            "title": "Kafka Consumer Lag Surge on Payment Settlement Topic",
            "severity": "MEDIUM",
            "status": "RECOVERED",
            "generated_at": (now - timedelta(days=1, hours=4)).strftime("%Y-%m-%d %H:%M:%S UTC"),
            "time_to_recover": "3m 15s",
            "services_affected": ["kafka-event-bus", "payment-processor", "checkout-api"],
            "what_happened": (
                "Payment settlement consumer group lagged by 48,000 messages following a flash-sale traffic burst."
            ),
            "why_it_happened": (
                "Consumer concurrency was pinned to 4 partitions while inbound event throughput tripled to 29k msg/s."
            ),
            "supporting_evidence": [
                "Kafka `records-lag-max` crossed 48,200 on partition group `pay-settle-prod`.",
                "Payment settlement end-to-end delay climbed from 110ms to 4.2s.",
            ],
            "recovery_action": (
                "Scaled `payment-processor` consumer pods from 4 to 12 and rebalanced partition assignments."
            ),
            "approval_details": "Approved by Priya Nair (Staff SRE) · Risk Score 22/100 (LOW) · Auto-verified.",
            "preventive_recommendations": [
                "Increase topic partition count from 12 to 24 for headroom.",
                "Bind KEDA autoscaler directly to Kafka consumer lag metric.",
            ],
        },
        {
            "report_id": "PIR-2026-0087",
            "incident_id": "INC-2026-0364",
            "title": "Edge WAF TLS Handshake Regression After Cipher Policy Update",
            "severity": "CRITICAL",
            "status": "ROLLED BACK",
            "generated_at": (now - timedelta(days=3, hours=2)).strftime("%Y-%m-%d %H:%M:%S UTC"),
            "time_to_recover": "1m 52s",
            "services_affected": ["ingress-edge-waf", "api-gateway"],
            "what_happened": (
                "Legacy mobile SDK clients failed TLS negotiation immediately after cipher suite policy v4.2 rollout."
            ),
            "why_it_happened": (
                "Policy v4.2 deprecated TLS 1.2 ECDHE-RSA suites still used by 6.4% of pinned enterprise IoT gateways."
            ),
            "supporting_evidence": [
                "TLS handshake error counter jumped 19x within 45s of policy deployment.",
                "Synthetic Canary probe flagged 100% failure on legacy SDK user-agent.",
            ],
            "recovery_action": (
                "Executed Sentinel X one-click Rollback to Edge WAF cipher profile v4.1."
            ),
            "approval_details": "Approved by Alex Vance (Principal SRE) · Risk Score 68/100 (HIGH) · Rollback Verified.",
            "preventive_recommendations": [
                "Add client TLS fingerprint telemetry audit prior to cipher deprecation.",
                "Require 5% canary rollout gate before global WAF policy promotion.",
            ],
        },
    ]
