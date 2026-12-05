"""
Backend API & WebSocket-compatible telemetry client for SENTINEL X.
Supports all FastAPI REST endpoints with structured error handling, fast-fail connect
timeouts, short-lived circuit breaking, connection diagnostics, and transparent mock fallback.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from typing import Any, Dict, Optional

import requests

from config import BackendConfig
from services import mock_data
from services.simulation_engine import run_local_simulation


# Module-level circuit breaker & shared keep-alive sessions / short read cache
_CIRCUIT_OPEN_UNTIL: Dict[str, float] = {}
_CIRCUIT_LAST_ERROR: Dict[str, str] = {}
_CIRCUIT_COOLDOWN_SECONDS = 15.0
_SHARED_SESSIONS: Dict[bool, requests.Session] = {}
_READ_CACHE: Dict[str, tuple[float, APIResponse]] = {}
_READ_CACHE_TTL_SECONDS = 3.0


def invalidate_read_cache() -> None:
    """Clear short-lived GET cache after mutations or manual connection tests."""
    _READ_CACHE.clear()


def reset_backend_circuit(base_url: Optional[str] = None) -> None:
    """Clear the offline circuit breaker so the next request probes the backend."""
    invalidate_read_cache()
    if base_url is None:
        _CIRCUIT_OPEN_UNTIL.clear()
        _CIRCUIT_LAST_ERROR.clear()
    else:
        key = base_url.rstrip("/")
        _CIRCUIT_OPEN_UNTIL.pop(key, None)
        _CIRCUIT_LAST_ERROR.pop(key, None)


@dataclass
class APIResponse:
    ok: bool
    data: Any
    source: str  # "backend" | "mock"
    status_code: Optional[int] = None
    latency_ms: Optional[float] = None
    error: Optional[str] = None


class SentinelAPIClient:
    """HTTP + WebSocket-compatible client targeting a FastAPI SENTINEL X backend."""

    def __init__(self, config: Optional[BackendConfig] = None) -> None:
        self.config = config or BackendConfig()
        verify_flag = bool(self.config.verify_ssl)
        if verify_flag not in _SHARED_SESSIONS:
            sess = requests.Session()
            sess.headers.update(
                {
                    "Accept": "application/json",
                    "Content-Type": "application/json",
                    "X-Client-Platform": "SENTINEL-X-NEXUS-UI",
                }
            )
            _SHARED_SESSIONS[verify_flag] = sess
        self.session = _SHARED_SESSIONS[verify_flag]
        self.last_status: str = "MOCK_FALLBACK"
        self.last_latency_ms: Optional[float] = None
        self.last_error: Optional[str] = None

    def _build_url(self, path: str) -> str:
        return f"{self.config.base_url.rstrip('/')}/{path.lstrip('/')}"

    def _is_circuit_open(self) -> bool:
        key = self.config.base_url.rstrip("/")
        until = _CIRCUIT_OPEN_UNTIL.get(key, 0.0)
        return time.monotonic() < until

    def _trip_circuit(self, error_msg: str) -> None:
        key = self.config.base_url.rstrip("/")
        _CIRCUIT_OPEN_UNTIL[key] = time.monotonic() + _CIRCUIT_COOLDOWN_SECONDS
        _CIRCUIT_LAST_ERROR[key] = error_msg

    def _request(
        self,
        method: str,
        path: str,
        params: Optional[Dict[str, Any]] = None,
        payload: Optional[Dict[str, Any]] = None,
        bypass_circuit: bool = False,
    ) -> APIResponse:
        key = self.config.base_url.rstrip("/")
        cache_key = f"{method}:{key}/{path}:{json.dumps(params or {}, sort_keys=True)}"
        if method == "GET" and not bypass_circuit:
            cached = _READ_CACHE.get(cache_key)
            if cached and time.monotonic() < cached[0]:
                cached_resp = cached[1]
                self.last_status = "CONNECTED" if cached_resp.source == "backend" else "MOCK_FALLBACK"
                self.last_latency_ms = cached_resp.latency_ms
                self.last_error = cached_resp.error
                return cached_resp

        if method != "GET":
            invalidate_read_cache()

        if not bypass_circuit and self.config.allow_mock_fallback and self._is_circuit_open():
            cached_err = _CIRCUIT_LAST_ERROR.get(key, "Backend unreachable (circuit open)")
            self.last_status = "MOCK_FALLBACK"
            self.last_latency_ms = 0.2
            self.last_error = cached_err
            return APIResponse(
                ok=False,
                data=None,
                source="mock",
                latency_ms=0.2,
                error=cached_err,
            )

        url = self._build_url(path)
        connect_timeout = min(0.5, float(self.config.timeout_seconds))
        read_timeout = float(self.config.timeout_seconds)
        start = time.perf_counter()
        try:
            resp = self.session.request(
                method=method,
                url=url,
                params=params,
                json=payload,
                timeout=(connect_timeout, read_timeout),
                verify=self.config.verify_ssl,
            )
            elapsed_ms = round((time.perf_counter() - start) * 1000.0, 1)
            self.last_latency_ms = elapsed_ms

            if 200 <= resp.status_code < 300:
                reset_backend_circuit(self.config.base_url)
                self.last_status = "CONNECTED"
                self.last_error = None
                try:
                    body = resp.json()
                except ValueError:
                    body = {"raw": resp.text}
                res_obj = APIResponse(
                    ok=True,
                    data=body,
                    source="backend",
                    status_code=resp.status_code,
                    latency_ms=elapsed_ms,
                )
                if method == "GET" and not bypass_circuit:
                    _READ_CACHE[cache_key] = (time.monotonic() + _READ_CACHE_TTL_SECONDS, res_obj)
                return res_obj

            err_msg = f"HTTP {resp.status_code}: {resp.text[:160]}"
            self.last_status = "DEGRADED"
            self.last_error = err_msg
            return APIResponse(
                ok=False,
                data=None,
                source="backend",
                status_code=resp.status_code,
                latency_ms=elapsed_ms,
                error=err_msg,
            )
        except requests.RequestException as exc:
            elapsed_ms = round((time.perf_counter() - start) * 1000.0, 1)
            self.last_latency_ms = elapsed_ms
            err_str = str(exc)
            if self.config.allow_mock_fallback:
                self._trip_circuit(err_str)
                self.last_status = "MOCK_FALLBACK"
            else:
                self.last_status = "DISCONNECTED"
            self.last_error = err_str
            return APIResponse(
                ok=False,
                data=None,
                source="mock" if self.config.allow_mock_fallback else "backend",
                latency_ms=elapsed_ms,
                error=err_str,
            )

    def _with_fallback(self, resp: APIResponse, fallback_fn: Any, *args: Any, **kwargs: Any) -> APIResponse:
        if resp.ok and resp.data is not None:
            return resp
        if self.config.allow_mock_fallback:
            data = fallback_fn(*args, **kwargs)
            return APIResponse(
                ok=True,
                data=data,
                source="mock",
                status_code=resp.status_code,
                latency_ms=resp.latency_ms,
                error=resp.error,
            )
        return resp

    # --- FastAPI Endpoint Methods ---

    def test_connection(self) -> APIResponse:
        """Direct health probe bypassing the circuit breaker and without mock fallback."""
        reset_backend_circuit(self.config.base_url)
        return self._request("GET", self.config.api_endpoints["health"], bypass_circuit=True)

    def get_health(self, environment: str = "PROD-US-EAST-1") -> APIResponse:
        resp = self._request("GET", self.config.api_endpoints["health"], params={"env": environment})
        return self._with_fallback(resp, mock_data.get_mock_health, environment)

    def get_metrics(self, window: str = "1h", tick: int = 0, service_id: str = "cluster-aggregate") -> APIResponse:
        resp = self._request(
            "GET",
            self.config.api_endpoints["metrics"],
            params={"window": window, "service_id": service_id},
        )
        return self._with_fallback(resp, mock_data.get_mock_metrics, window, tick)

    def get_host_telemetry(self) -> APIResponse:
        resp = self._request("GET", self.config.api_endpoints.get("host", "/api/host"))
        return self._with_fallback(
            resp,
            lambda: {
                "cpu_pct": 0.0,
                "memory_pct": 0.0,
                "disk_pct": 0.0,
                "network_gbps": 0.0,
                "cpu_cores_logical": 0,
                "cpu_cores_physical": 0,
                "ram_used_gb": 0.0,
                "ram_total_gb": 0.0,
                "disk_used_gb": 0.0,
                "disk_total_gb": 0.0,
                "top_processes": [],
                "origin": "mock_offline",
                "is_simulated": True,
            },
        )

    def inject_demo_incident(self, scenario: str = "Redis Eviction & Session Latency Surge") -> APIResponse:
        resp = self._request(
            "POST",
            self.config.api_endpoints.get("incident_inject", "/api/incidents/inject"),
            payload={"scenario": scenario},
        )
        return resp

    def reset_demo_backend(self) -> APIResponse:
        return self._request("POST", self.config.api_endpoints.get("demo_reset", "/api/demo/reset"))

    def get_audit_logs(self) -> APIResponse:
        resp = self._request("GET", self.config.api_endpoints.get("recovery_audit", "/api/recovery/audit"))
        return self._with_fallback(resp, lambda: {"audit_logs": []})

    def get_services(self) -> APIResponse:
        resp = self._request("GET", self.config.api_endpoints["services"])
        return self._with_fallback(resp, mock_data.get_mock_services)

    def get_incidents(self, status: Optional[str] = None, severity: Optional[str] = None) -> APIResponse:
        params = {k: v for k, v in {"status": status, "severity": severity}.items() if v}
        resp = self._request("GET", self.config.api_endpoints["incidents"], params=params)
        return self._with_fallback(resp, mock_data.get_mock_incidents)

    def get_incident_by_id(self, incident_id: str) -> APIResponse:
        path = self.config.api_endpoints["incident_detail"].format(id=incident_id)
        resp = self._request("GET", path)
        if resp.ok:
            return resp
        if self.config.allow_mock_fallback:
            clusters = mock_data.get_mock_correlations()["clusters"]
            match = next((c for c in clusters if c["incident_id"] == incident_id), clusters[0])
            return APIResponse(ok=True, data=match, source="mock", error=resp.error)
        return resp

    def get_correlations(self) -> APIResponse:
        resp = self._request("GET", self.config.api_endpoints["correlations"])
        return self._with_fallback(resp, mock_data.get_mock_correlations)

    def get_recovery_actions(self) -> APIResponse:
        resp = self._request("GET", self.config.api_endpoints.get("recovery_list", "/api/recovery"))
        return self._with_fallback(
            resp,
            lambda: {"actions": mock_data.get_mock_recovery_actions(), "dry_run_mode": True, "data_source": "mock"},
        )

    def reject_recovery(
        self,
        incident_id: str,
        action_id: str,
        operator: str,
        reason: str = "",
    ) -> APIResponse:
        payload = {
            "incident_id": incident_id,
            "action_id": action_id,
            "operator": operator,
            "reason": reason,
        }
        resp = self._request("POST", self.config.api_endpoints.get("recovery_reject", "/api/recovery/reject"), payload=payload)
        if resp.ok:
            return resp
        if self.config.allow_mock_fallback:
            return APIResponse(
                ok=True,
                data={"rejected": True, "action_id": action_id, "mode": "mock"},
                source="mock",
                error=resp.error,
            )
        return resp

    def approve_recovery(
        self,
        incident_id: str,
        action_id: str,
        approver: str,
        comment: str = "",
    ) -> APIResponse:
        payload = {
            "incident_id": incident_id,
            "action_id": action_id,
            "approver": approver,
            "comment": comment,
        }
        resp = self._request("POST", self.config.api_endpoints["recovery_approve"], payload=payload)
        if resp.ok:
            return resp
        if self.config.allow_mock_fallback:
            return APIResponse(
                ok=True,
                data={"approved": True, "action_id": action_id, "approver": approver, "mode": "mock"},
                source="mock",
                error=resp.error,
            )
        return resp

    def execute_recovery(self, incident_id: str, action_id: str, executor: str) -> APIResponse:
        payload = {"incident_id": incident_id, "action_id": action_id, "executor": executor}
        resp = self._request("POST", self.config.api_endpoints["recovery_execute"], payload=payload)
        if resp.ok:
            return resp
        if self.config.allow_mock_fallback:
            return APIResponse(
                ok=True,
                data={"executed": True, "verified": True, "action_id": action_id, "mode": "mock"},
                source="mock",
                error=resp.error,
            )
        return resp

    def rollback_recovery(self, incident_id: str, action_id: str, reason: str) -> APIResponse:
        payload = {"incident_id": incident_id, "action_id": action_id, "reason": reason}
        resp = self._request("POST", self.config.api_endpoints["recovery_rollback"], payload=payload)
        if resp.ok:
            return resp
        if self.config.allow_mock_fallback:
            return APIResponse(
                ok=True,
                data={"rolled_back": True, "action_id": action_id, "mode": "mock"},
                source="mock",
                error=resp.error,
            )
        return resp

    def run_simulation(self, scenario: str, intensity: float = 1.0, target_service: Optional[str] = None) -> APIResponse:
        payload = {"scenario": scenario, "intensity": intensity, "target_service": target_service}
        resp = self._request("POST", self.config.api_endpoints["simulator_run"], payload=payload)
        return self._with_fallback(resp, run_local_simulation, scenario, intensity, target_service)

    def get_predictions(self, horizon_minutes: int = 30) -> APIResponse:
        resp = self._request(
            "GET",
            self.config.api_endpoints["predictions"],
            params={"horizon_minutes": horizon_minutes},
        )
        return self._with_fallback(resp, mock_data.get_mock_predictions, horizon_minutes)

    def get_reports(self, search: str = "", status_filter: str = "ALL") -> APIResponse:
        params = {"search": search, "status": status_filter}
        resp = self._request("GET", self.config.api_endpoints["reports"], params=params)
        return self._with_fallback(resp, lambda: {"reports": mock_data.get_mock_reports(), "data_source": "mock"})

    # --- WebSocket-Compatible Live Telemetry Frame ---

    def poll_ws_telemetry_frame(self, tick: int = 0) -> Dict[str, Any]:
        """
        Attempt a quick single-frame WebSocket read from ws_url when websocket-client
        is available and circuit is closed; otherwise return a mock stream frame.
        """
        if self.config.allow_mock_fallback and self._is_circuit_open():
            metrics = mock_data.get_mock_metrics(window="15m", tick=tick)
            return {
                "source": "mock_ws_emulation",
                "frame": metrics["series"][-1],
                "ws_url": self.config.ws_url,
            }
        try:
            import websocket  # type: ignore

            ws = websocket.create_connection(self.config.ws_url, timeout=0.6)
            raw = ws.recv()
            ws.close()
            parsed = json.loads(raw)
            parsed["source"] = "websocket"
            return parsed
        except Exception:
            metrics = mock_data.get_mock_metrics(window="15m", tick=tick)
            latest = metrics["series"][-1]
            return {
                "source": "mock_ws_emulation",
                "frame": latest,
                "ws_url": self.config.ws_url,
            }
