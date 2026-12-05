"""
What-If Failure Simulation Engine for SENTINEL X.
Generates isolated, clearly-labelled synthetic failure cascades across 8 operational phases.
Never touches live or production infrastructure.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List

import numpy as np


SIMULATION_SCENARIOS: Dict[str, Dict[str, Any]] = {
    "CPU Overload": {
        "default_target": "k8s-worker-pool-a",
        "severity": "HIGH",
        "fault_summary": "Injected synthetic compute saturation loop (+45% thread contention) on worker nodes.",
        "degradation": [
            "CPU utilization spiked from 48% baseline to 96.4% across 6 worker pods.",
            "Linux scheduler run-queue depth exceeded 18 threads/core, throttling request workers.",
        ],
        "affected_services": ["k8s-worker-pool-a", "checkout-api", "api-gateway"],
        "alerts": [
            ("SIM-ALT-01", "k8s-worker-pool-a", "node.cpu.utilization", "CPU usage exceeded 95% ceiling", "CRITICAL"),
            ("SIM-ALT-02", "checkout-api", "http.server.latency_p95", "Checkout p95 response time degraded", "HIGH"),
            ("SIM-ALT-03", "api-gateway", "gateway.upstream.timeout", "Upstream worker queue timeouts rising", "HIGH"),
        ],
        "correlation": "3 synthetic alerts clustered under parent incident SIM-INC-CPU-01 (67% alert noise reduction).",
        "diagnosis": (
            "Simulated CPU starvation on `k8s-worker-pool-a` increased task context-switching by 4.2x, "
            "propagating request queueing up to `checkout-api` and `api-gateway`."
        ),
        "recommended_recovery": (
            "Trigger horizontal pod autoscaling (+4 replicas) and shed non-critical batch jobs (Risk Score: 29/100 · LOW)."
        ),
        "verification": (
            "Post-simulation recovery restored CPU to 51.2%, normalized checkout p95 latency to 74ms, and cleared all 3 alerts."
        ),
        "baseline": {"cpu_pct": 48.0, "memory_pct": 62.0, "latency_ms": 68.0, "error_rate_pct": 0.18, "health_score": 96.5},
        "peak": {"cpu_pct": 96.4, "memory_pct": 74.0, "latency_ms": 485.0, "error_rate_pct": 6.80, "health_score": 61.0},
        "recovered": {"cpu_pct": 51.2, "memory_pct": 63.5, "latency_ms": 74.0, "error_rate_pct": 0.22, "health_score": 95.8},
    },
    "Memory Exhaustion": {
        "default_target": "k8s-worker-pool-a",
        "severity": "CRITICAL",
        "fault_summary": "Injected simulated heap retention leak causing rapid page-cache exhaustion and GC stalls.",
        "degradation": [
            "Heap utilization surged from 64% to 97.8%, triggering Linux cgroup memory pressure.",
            "Stop-the-world GC pauses expanded from 16ms to 420ms per cycle.",
        ],
        "affected_services": ["k8s-worker-pool-a", "auth-service", "checkout-api"],
        "alerts": [
            ("SIM-ALT-11", "k8s-worker-pool-a", "node.memory.utilization", "Memory exhaustion imminent (>97%)", "CRITICAL"),
            ("SIM-ALT-12", "k8s-worker-pool-a", "runtime.gc.pause_ms", "Severe GC pause stalls detected", "HIGH"),
            ("SIM-ALT-13", "auth-service", "auth.token.latency", "Token signing latency elevated", "HIGH"),
            ("SIM-ALT-14", "checkout-api", "pod.oom_kill.warning", "Worker pod OOMKill risk flagged", "CRITICAL"),
        ],
        "correlation": "4 synthetic alerts grouped under parent incident SIM-INC-MEM-02 (75% alert noise reduction).",
        "diagnosis": (
            "Simulated memory exhaustion caused severe GC pauses in compute workers, stalling downstream "
            "session verification calls."
        ),
        "recommended_recovery": (
            "Execute graceful rolling pod recycle with +30% memory limit headroom (Risk Score: 34/100 · MEDIUM)."
        ),
        "verification": (
            "Heap utilization dropped to 58.4% post-recycle; GC pause times returned to 18ms with zero dropped requests."
        ),
        "baseline": {"cpu_pct": 44.0, "memory_pct": 64.0, "latency_ms": 58.0, "error_rate_pct": 0.14, "health_score": 97.2},
        "peak": {"cpu_pct": 78.5, "memory_pct": 97.8, "latency_ms": 710.0, "error_rate_pct": 9.40, "health_score": 52.5},
        "recovered": {"cpu_pct": 46.2, "memory_pct": 58.4, "latency_ms": 61.0, "error_rate_pct": 0.16, "health_score": 96.9},
    },
    "Database Unavailable": {
        "default_target": "postgres-primary-01",
        "severity": "CRITICAL",
        "fault_summary": "Simulated primary PostgreSQL node outage & PgBouncer socket refusal.",
        "degradation": [
            "Primary DB write availability dropped to 0% in synthetic sandbox; connection pool exhausted at 100/100.",
            "Cascading HTTP 503 failures propagated immediately to Auth Service and Checkout API.",
        ],
        "affected_services": ["postgres-primary-01", "auth-service", "checkout-api", "api-gateway"],
        "alerts": [
            ("SIM-ALT-21", "postgres-primary-01", "db.node.reachable", "Primary database unreachable", "CRITICAL"),
            ("SIM-ALT-22", "postgres-primary-01", "db.pool.exhausted", "Connection pool exhausted (100/100)", "CRITICAL"),
            ("SIM-ALT-23", "auth-service", "auth.login.failure_rate", "Authentication requests failing (42% 503)", "CRITICAL"),
            ("SIM-ALT-24", "checkout-api", "app.tx.aborted", "Checkout transactions timing out", "CRITICAL"),
            ("SIM-ALT-25", "api-gateway", "http.5xx.rate", "Gateway 5xx rate breached 18%", "HIGH"),
        ],
        "correlation": "5 synthetic alerts collapsed into 1 primary root cluster SIM-INC-DB-03 (80% noise reduction).",
        "diagnosis": (
            "Topology precedence isolates `postgres-primary-01` unavailability (92% simulated confidence) as the "
            "single origin behind auth and checkout cascading outages."
        ),
        "recommended_recovery": (
            "Promote `postgres-replica-02` to primary via Patroni failover and redirect PgBouncer VIP (Risk Score: 72/100 · HIGH)."
        ),
        "verification": (
            "Failover completed in 38s (simulated); auth error rate fell from 42% to 0.21% and DB p95 normalized to 39ms."
        ),
        "baseline": {"cpu_pct": 49.0, "memory_pct": 66.0, "latency_ms": 44.0, "error_rate_pct": 0.11, "health_score": 98.1},
        "peak": {"cpu_pct": 94.0, "memory_pct": 91.0, "latency_ms": 2450.0, "error_rate_pct": 42.0, "health_score": 31.0},
        "recovered": {"cpu_pct": 53.0, "memory_pct": 68.0, "latency_ms": 49.0, "error_rate_pct": 0.21, "health_score": 95.2},
    },
    "API Latency Spike": {
        "default_target": "api-gateway",
        "severity": "HIGH",
        "fault_summary": "Injected simulated 1,100ms upstream network jitter & TLS re-negotiation bottleneck.",
        "degradation": [
            "Gateway p95 latency jumped from 62ms to 1,240ms across public `/v2/*` routes.",
            "Client retry amplification increased inbound gateway RPS by 1.8x.",
        ],
        "affected_services": ["api-gateway", "ingress-edge-waf", "auth-service", "checkout-api"],
        "alerts": [
            ("SIM-ALT-31", "api-gateway", "http.server.duration_p95", "API latency spike >1,200ms", "CRITICAL"),
            ("SIM-ALT-32", "ingress-edge-waf", "edge.retry.amplification", "Client retry amplification surge", "HIGH"),
            ("SIM-ALT-33", "checkout-api", "client.sla.breach", "Checkout SLA latency budget breached", "HIGH"),
        ],
        "correlation": "3 synthetic alerts consolidated into SIM-INC-API-04 (67% noise reduction).",
        "diagnosis": (
            "Upstream keep-alive pool exhaustion at `api-gateway` forced repeated TLS handshakes, compounding p95 latency."
        ),
        "recommended_recovery": (
            "Enable adaptive circuit breaker + increase Envoy upstream keepalive connections (Risk Score: 41/100 · MEDIUM)."
        ),
        "verification": (
            "Circuit breaker dampened retry storm; gateway p95 latency converged back to 69ms within 30s."
        ),
        "baseline": {"cpu_pct": 46.0, "memory_pct": 58.0, "latency_ms": 62.0, "error_rate_pct": 0.15, "health_score": 97.0},
        "peak": {"cpu_pct": 84.0, "memory_pct": 71.0, "latency_ms": 1240.0, "error_rate_pct": 11.4, "health_score": 58.0},
        "recovered": {"cpu_pct": 49.5, "memory_pct": 59.8, "latency_ms": 69.0, "error_rate_pct": 0.19, "health_score": 96.1},
    },
}


def run_local_simulation(
    scenario_name: str,
    intensity: float = 1.0,
    target_service: str | None = None,
) -> Dict[str, Any]:
    """
    Execute an isolated local simulation run.
    intensity scales fault amplitude between 0.5x and 1.5x.
    """
    cfg = SIMULATION_SCENARIOS.get(scenario_name, SIMULATION_SCENARIOS["CPU Overload"])
    scale = max(0.5, min(1.5, float(intensity)))
    target = target_service or cfg["default_target"]

    base = cfg["baseline"]
    peak_raw = cfg["peak"]
    rec = cfg["recovered"]

    peak = {
        "cpu_pct": round(min(99.5, base["cpu_pct"] + (peak_raw["cpu_pct"] - base["cpu_pct"]) * scale), 1),
        "memory_pct": round(min(99.5, base["memory_pct"] + (peak_raw["memory_pct"] - base["memory_pct"]) * scale), 1),
        "latency_ms": round(base["latency_ms"] + (peak_raw["latency_ms"] - base["latency_ms"]) * scale, 1),
        "error_rate_pct": round(min(85.0, base["error_rate_pct"] + (peak_raw["error_rate_pct"] - base["error_rate_pct"]) * scale), 2),
        "health_score": round(max(12.0, base["health_score"] - (base["health_score"] - peak_raw["health_score"]) * scale), 1),
    }

    # Build 24-step synthetic trajectory: 0-7 baseline, 8-15 fault peak, 16-23 recovery
    steps = [f"T+{i * 15}s" for i in range(24)]
    rng = np.random.default_rng(abs(hash(f"{scenario_name}:{scale:.2f}")) % 10000)

    def _curve(b: float, p: float, r: float, noise: float, upper: float = 10000.0) -> List[float]:
        seg1 = np.linspace(b, b * 1.02, 8)
        seg2 = np.linspace(b, p, 8)
        seg3 = np.linspace(p, r, 8)
        raw = np.concatenate([seg1, seg2, seg3]) + rng.normal(0, noise, 24)
        return [round(float(np.clip(v, 0.0, upper)), 2) for v in raw]

    timeline_df_records = []
    cpu_curve = _curve(base["cpu_pct"], peak["cpu_pct"], rec["cpu_pct"], 1.2, 100.0)
    mem_curve = _curve(base["memory_pct"], peak["memory_pct"], rec["memory_pct"], 0.8, 100.0)
    lat_curve = _curve(base["latency_ms"], peak["latency_ms"], rec["latency_ms"], 8.0, 5000.0)
    err_curve = _curve(base["error_rate_pct"], peak["error_rate_pct"], rec["error_rate_pct"], 0.15, 100.0)
    hlth_curve = _curve(base["health_score"], peak["health_score"], rec["health_score"], 0.6, 100.0)

    for idx, ts in enumerate(steps):
        phase = "Baseline" if idx < 8 else ("Fault Cascade" if idx < 16 else "Autonomous Recovery")
        timeline_df_records.append(
            {
                "step": ts,
                "phase": phase,
                "cpu_pct": cpu_curve[idx],
                "memory_pct": mem_curve[idx],
                "latency_ms": lat_curve[idx],
                "error_rate_pct": err_curve[idx],
                "health_score": hlth_curve[idx],
            }
        )

    alerts = [
        {
            "alert_id": a[0],
            "service": target if idx == 0 else a[1],
            "metric": a[2],
            "title": a[3],
            "severity": a[4],
            "is_simulated": True,
        }
        for idx, a in enumerate(cfg["alerts"])
    ]

    phases = [
        {"phase": "1. Infrastructure Degradation", "detail": cfg["degradation"][0]},
        {"phase": "2. Resource Utilization Shift", "detail": f"CPU peaked at {peak['cpu_pct']}% · Memory peaked at {peak['memory_pct']}% (Simulated)."},
        {"phase": "3. Service Health Impact", "detail": f"Cluster health dropped from {base['health_score']} to {peak['health_score']}; affected: {', '.join(cfg['affected_services'])}."},
        {"phase": "4. Alert Generation", "detail": f"Generated {len(alerts)} synthetic alerts across affected tiers."},
        {"phase": "5. AI Incident Correlation", "detail": cfg["correlation"]},
        {"phase": "6. AI Root-Cause Diagnosis", "detail": cfg["diagnosis"]},
        {"phase": "7. Recommended Recovery", "detail": cfg["recommended_recovery"]},
        {"phase": "8. Recovery Verification", "detail": cfg["verification"]},
    ]

    return {
        "is_simulated": True,
        "scenario": scenario_name,
        "target_service": target,
        "intensity": scale,
        "severity": cfg["severity"],
        "fault_summary": cfg["fault_summary"],
        "affected_services": cfg["affected_services"],
        "before_metrics": base,
        "peak_metrics": peak,
        "after_metrics": rec,
        "alerts": alerts,
        "phases": phases,
        "trajectory": timeline_df_records,
        "executed_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
    }
