"""
Signature Feature 02 — Autonomous Recovery Control Center with Risk Scoring & Approval Workflows.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List

import pandas as pd
import streamlit as st

from components.charts import build_risk_breakdown_chart, build_risk_gauge
from components.incident_timeline import render_recovery_pipeline
from components.metric_cards import render_page_banner
from config import classify_risk
from services.api_client import SentinelAPIClient
from services.formatting import badge_html, rich_inline_html, safe_text, status_color


def _now_hms() -> str:
    return datetime.now(timezone.utc).strftime("%H:%M:%S UTC")


def _append_generated_pir(action: Dict[str, Any], operator: str, outcome: str) -> None:
    """Auto-generate a structured Post-Incident Report when recovery completes or rolls back."""
    reports: List[Dict[str, Any]] = st.session_state.setdefault("reports", [])
    pir_id = f"PIR-2026-{90 + len(reports):04d}"
    now_full = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    if any(r.get("incident_id") == action["incident_id"] and r.get("status") == outcome for r in reports):
        return

    new_report = {
        "report_id": pir_id,
        "incident_id": action["incident_id"],
        "title": f"Autonomous Remediation · {action['target_service']} ({action['action_id']})",
        "severity": "CRITICAL" if action["risk_score"] >= 70 else "HIGH",
        "status": outcome,
        "generated_at": now_full,
        "time_to_recover": "1m 18s" if outcome == "RECOVERED" else "0m 22s",
        "services_affected": [action["target_service"], "api-gateway", "auth-service"],
        "what_happened": action["incident_description"],
        "why_it_happened": action["root_cause_hypothesis"],
        "supporting_evidence": [
            f"Automated correlation triggered remediation plan {action['action_id']}.",
            f"Pre-execution risk assessment scored {action['risk_score']}/100 ({action['risk_classification']}).",
            f"Execution payload: {action['execution_payload']}",
        ],
        "recovery_action": action["recommended_action"]
        if outcome == "RECOVERED"
        else f"Rolled back {action['action_id']}: {action['rollback_plan']['summary']}",
        "approval_details": (
            f"Approved & authorized by {operator} · Risk Score {action['risk_score']}/100 · "
            f"Backend-controlled workflow ({outcome})."
        ),
        "preventive_recommendations": [
            "Promote validated remediation thresholds into proactive Predictive Radar policies.",
            "Schedule load-test verification for connection pool / capacity guardrails.",
            "Review post-execution telemetry baseline over next 24h window.",
        ],
    }
    reports.insert(0, new_report)


def _sync_from_backend(client: SentinelAPIClient) -> None:
    rec_resp = client.get_recovery_actions()
    if rec_resp.ok and isinstance(rec_resp.data, dict) and "actions" in rec_resp.data:
        st.session_state["recovery_actions"] = rec_resp.data["actions"]
    rep_resp = client.get_reports()
    if rep_resp.ok and isinstance(rep_resp.data, dict) and "reports" in rep_resp.data:
        st.session_state["reports"] = rep_resp.data["reports"]


def _execute_recovery_action(
    client: SentinelAPIClient,
    action: Dict[str, Any],
    operator: str,
    comment: str,
) -> None:
    app_resp = client.approve_recovery(action["incident_id"], action["action_id"], operator, comment)
    exe_resp = client.execute_recovery(action["incident_id"], action["action_id"], operator)
    now_t = _now_hms()

    if app_resp.ok and exe_resp.ok:
        if exe_resp.source == "backend":
            _sync_from_backend(client)
            rep_id = exe_resp.data.get("report_id", "") if isinstance(exe_resp.data, dict) else ""
            st.session_state["recovery_toast"] = (
                f"{action['action_id']} approved, executed, and verified in backend DB "
                f"(Post-Incident Report {rep_id} persisted)."
            )
        else:
            action["status"] = "VERIFIED"
            action["approved_by"] = operator
            action["timeline"][3] = {"stage": "Approval", "status": "completed", "time": now_t, "detail": f"Approved by {operator}."}
            action["timeline"][4] = {"stage": "Execution", "status": "completed", "time": now_t, "detail": f"Executed via mock fallback ({exe_resp.source})."}
            action["timeline"][5] = {"stage": "Verification", "status": "completed", "time": now_t, "detail": "Post-recovery SLOs & latency verified nominal."}
            _append_generated_pir(action, operator, "RECOVERED")
            st.session_state["recovery_toast"] = f"{action['action_id']} approved, executed, and verified. Post-Incident Report generated."
    else:
        st.session_state["recovery_error"] = f"Backend execution failed: {exe_resp.error or app_resp.error}"


def _reject_recovery_action(client: SentinelAPIClient, action: Dict[str, Any], reason: str) -> None:
    rej_resp = client.reject_recovery(
        action["incident_id"],
        action["action_id"],
        "Alex Vance (Principal SRE)",
        reason or "Rejected by SRE operator during risk review.",
    )
    if rej_resp.ok and rej_resp.source == "backend":
        _sync_from_backend(client)
        st.session_state["recovery_toast"] = f"{action['action_id']} recommendation rejected in backend DB."
        return

    now_t = _now_hms()
    action["status"] = "REJECTED"
    action["rejection_reason"] = reason or "Rejected by SRE operator during risk review."
    action["timeline"][3] = {"stage": "Approval", "status": "rejected", "time": now_t, "detail": f"Rejected: {action['rejection_reason']}"}
    action["timeline"][4] = {"stage": "Execution", "status": "pending", "time": "Skipped", "detail": "Execution blocked by policy."}
    action["timeline"][5] = {"stage": "Verification", "status": "pending", "time": "Skipped", "detail": "Awaiting manual remediation."}
    st.session_state["recovery_toast"] = f"{action['action_id']} recommendation rejected. No infrastructure changes applied."


def _perform_rollback(client: SentinelAPIClient, action: Dict[str, Any], reason: str) -> None:
    rb_resp = client.rollback_recovery(action["incident_id"], action["action_id"], reason)
    now_t = _now_hms()
    if rb_resp.ok:
        if rb_resp.source == "backend":
            _sync_from_backend(client)
            st.session_state["recovery_toast"] = f"{action['action_id']} rolled back cleanly in backend DB."
        else:
            action["status"] = "ROLLED BACK"
            action["timeline"][5] = {
                "stage": "Verification",
                "status": "completed",
                "time": now_t,
                "detail": f"Rollback completed ({rb_resp.source}): baseline state restored.",
            }
            _append_generated_pir(action, action.get("approved_by") or "Alex Vance", "ROLLED BACK")
            st.session_state["recovery_toast"] = f"{action['action_id']} rolled back cleanly. Baseline state restored."
    else:
        st.session_state["recovery_error"] = f"Rollback failed: {rb_resp.error}"


def _show_execute_confirmation_body(client: SentinelAPIClient, action: Dict[str, Any]) -> None:
    tier = classify_risk(action["risk_score"])
    st.markdown(
        f"**Action:** `{action['action_id']}` · **Incident:** `{action['incident_id']}` · "
        f"**Target:** `{action['target_service']}`"
    )
    st.warning(
        f"Risk Score: **{action['risk_score']}/100 ({tier.label})** — {action['approval_requirement']}. "
        "SENTINEL X never executes state-changing operations without explicit operator authorization."
    )
    st.code(action["execution_payload"], language="bash")
    st.caption(f"Expected Impact: {action['expected_impact']}")
    st.caption(f"Rollback Plan Ready: {action['rollback_plan']['summary']} ({action['rollback_plan']['estimated_duration']})")

    operator = st.text_input("Authorizing Operator", value="Alex Vance (Principal SRE)", key=f"dlg_op_{action['action_id']}")
    comment = st.text_input("Approval Audit Note", value="Verified correlation evidence; approved for controlled execution.", key=f"dlg_note_{action['action_id']}")
    ack = st.checkbox("I verify that I have reviewed the risk score, blast radius, and rollback plan.", key=f"dlg_ack_{action['action_id']}")

    b1, b2 = st.columns(2)
    with b1:
        if st.button("Confirm & Execute Recovery", type="primary", disabled=not ack, key=f"dlg_confirm_{action['action_id']}", width="stretch"):
            _execute_recovery_action(client, action, operator, comment)
            st.session_state.pop("confirm_modal_action_id", None)
            st.rerun()
    with b2:
        if st.button("Cancel", key=f"dlg_cancel_{action['action_id']}", width="stretch"):
            st.session_state.pop("confirm_modal_action_id", None)
            st.rerun()


def render(client: SentinelAPIClient, health: Dict[str, Any], environment: str) -> None:
    render_page_banner(
        "Autonomous Recovery Control",
        "Risk-Scored Remediation, Human-in-the-Loop Approval Gates & Verified Rollback Orchestration",
        right_badge="SIGNATURE FEATURE 02",
    )

    st.markdown(
        '<div class="sx-guardrail-banner">'
        '<b>Autonomous Safety Policy:</b> Destructive or state-changing actions are NEVER executed automatically. '
        'Every remediation requires explicit risk review, operator confirmation, and backend-controlled execution.</div>',
        unsafe_allow_html=True,
    )

    if "recovery_toast" in st.session_state:
        st.success(st.session_state.pop("recovery_toast"))
    if "recovery_error" in st.session_state:
        st.error(st.session_state.pop("recovery_error"))

    actions: List[Dict[str, Any]] = st.session_state.get("recovery_actions", [])
    if not actions:
        st.info("No autonomous recovery actions in queue.")
        return

    action_labels = {
        f"{a['action_id']} · {a['target_service']} [{a['status']}] (Risk {a['risk_score']}/100)": a
        for a in actions
    }
    selected_key = st.selectbox("Select Remediation Workflow", options=list(action_labels.keys()), key="rec_selected")
    action = action_labels[selected_key]
    tier = classify_risk(action["risk_score"])
    st_color = status_color(action["status"])

    left_col, right_col = st.columns([1.65, 0.95])

    with left_col:
        header_html = (
            '<div class="sx-panel">'
            '<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:10px;">'
            f'<div><span class="sx-mono" style="color:#00E5FF;font-weight:700;font-size:0.9rem;">{safe_text(action["action_id"])}</span>'
            f' · <span style="color:#94A3B8;font-size:0.84rem;">Linked Incident: <b>{safe_text(action["incident_id"])}</b></span></div>'
            f'<div>{badge_html(action["status"], st_color)} {badge_html(f"RISK: {tier.label}", tier.color)}</div></div>'
            f'<div style="margin-bottom:8px;"><span style="color:#94A3B8;font-size:0.75rem;text-transform:uppercase;">Incident Description</span><br>'
            f'<span style="color:#F8FAFC;font-size:0.88rem;">{safe_text(action["incident_description"])}</span></div>'
            f'<div style="margin-bottom:8px;"><span style="color:#94A3B8;font-size:0.75rem;text-transform:uppercase;">Root-Cause Hypothesis</span><br>'
            f'<span style="color:#CBD5E1;font-size:0.86rem;">{rich_inline_html(action["root_cause_hypothesis"])}</span></div>'
            f'<div style="margin-bottom:8px;padding:10px;border-radius:10px;background:rgba(0,229,255,0.06);border:1px solid rgba(0,229,255,0.22);">'
            f'<span style="color:#00E5FF;font-size:0.75rem;font-weight:700;text-transform:uppercase;">Recommended Recovery Action</span><br>'
            f'<span style="color:#F8FAFC;font-size:0.88rem;">{rich_inline_html(action["recommended_action"])}</span></div>'
            f'<div style="font-size:0.82rem;color:#CBD5E1;margin-bottom:6px;"><b>Expected Impact:</b> {safe_text(action["expected_impact"])}</div>'
            f'<div style="font-size:0.80rem;color:#FCD34D;"><b>Approval Policy:</b> {safe_text(action["approval_requirement"])}</div>'
            f'<div style="font-size:0.80rem;color:#10B981;margin-top:4px;"><b>Rollback Availability:</b> '
            f'{"Available (" + safe_text(action["rollback_plan"]["estimated_duration"]) + ")" if action["rollback_available"] else "Unavailable"}</div>'
            '</div>'
        )
        st.markdown(header_html, unsafe_allow_html=True)

    with right_col:
        with st.container(border=True):
            st.markdown('<div class="sx-section-title">⚡ Risk Assessment & Controls</div>', unsafe_allow_html=True)
            st.plotly_chart(build_risk_gauge(action["risk_score"], tier.label, tier.color), width="stretch", config={"displayModeBar": False})

            can_approve = action["status"] in {"AWAITING APPROVAL", "PENDING"}
            can_rollback = action["rollback_available"]

            if st.button("✔ Approve and Execute", type="primary", disabled=not can_approve, key=f"btn_approve_{action['action_id']}", width="stretch"):
                st.session_state["confirm_modal_action_id"] = action["action_id"]
                st.session_state.pop("preview_rollback_action_id", None)

            c_rej, c_rb = st.columns(2)
            with c_rej:
                if st.button("✖ Reject", type="secondary", disabled=not can_approve, key=f"btn_reject_{action['action_id']}", width="stretch"):
                    st.session_state["reject_prompt_action_id"] = action["action_id"]
                    st.session_state.pop("confirm_modal_action_id", None)
            with c_rb:
                if st.button("↺ Preview Rollback", type="secondary", disabled=not can_rollback, key=f"btn_rb_{action['action_id']}", width="stretch"):
                    st.session_state["preview_rollback_action_id"] = action["action_id"]
                    st.session_state.pop("confirm_modal_action_id", None)

    if st.session_state.get("confirm_modal_action_id") == action["action_id"]:
        if hasattr(st, "dialog"):
            @st.dialog("Confirm Autonomous Recovery Execution")
            def _confirm_dialog() -> None:
                _show_execute_confirmation_body(client, action)

            _confirm_dialog()
        else:
            with st.container(border=True):
                st.subheader("Confirm Autonomous Recovery Execution")
                _show_execute_confirmation_body(client, action)

    if st.session_state.get("reject_prompt_action_id") == action["action_id"] and action["status"] in {"AWAITING APPROVAL", "PENDING"}:
        with st.container(border=True):
            st.markdown(f"**Reject Recommendation `{action['action_id']}`**")
            reason = st.text_input("Rejection Reason", value="Deferred pending manual DBA lock inspection.", key=f"rej_reason_{action['action_id']}")
            r1, r2 = st.columns(2)
            with r1:
                if st.button("Confirm Rejection", type="primary", key=f"rej_conf_{action['action_id']}", width="stretch"):
                    _reject_recovery_action(client, action, reason)
                    st.session_state.pop("reject_prompt_action_id", None)
                    st.rerun()
            with r2:
                if st.button("Dismiss", key=f"rej_dismiss_{action['action_id']}", width="stretch"):
                    st.session_state.pop("reject_prompt_action_id", None)
                    st.rerun()

    if st.session_state.get("preview_rollback_action_id") == action["action_id"]:
        rb = action["rollback_plan"]
        with st.container(border=True):
            st.markdown(f"### ↺ Rollback Preview · `{action['action_id']}`")
            st.markdown(f"**Summary:** {rb['summary']}  \n**Estimated Rollback Duration:** `{rb['estimated_duration']}`")
            for idx, step in enumerate(rb["steps"], start=1):
                st.markdown(f"{idx}. {step}")
            rb_c1, rb_c2 = st.columns(2)
            with rb_c1:
                if action["status"] in {"VERIFIED", "SUCCEEDED"}:
                    if st.button("Execute Rollback Now", type="primary", key=f"exec_rb_{action['action_id']}", width="stretch"):
                        _perform_rollback(client, action, "Operator initiated verified rollback.")
                        st.session_state.pop("preview_rollback_action_id", None)
                        st.rerun()
                else:
                    st.info("Rollback execution becomes active once this remediation has been executed.")
            with rb_c2:
                if st.button("Close Preview", key=f"close_rb_{action['action_id']}", width="stretch"):
                    st.session_state.pop("preview_rollback_action_id", None)
                    st.rerun()

    with st.container(border=True):
        st.markdown('<div class="sx-section-title">⏱ Autonomous Recovery Execution Pipeline & Risk Factors</div>', unsafe_allow_html=True)
        render_recovery_pipeline(action["timeline"])
        rb_col, audit_col = st.columns([1.0, 1.25])
        with rb_col:
            st.markdown("**5-Factor Risk Breakdown**")
            st.plotly_chart(build_risk_breakdown_chart(action.get("risk_breakdown", {})), width="stretch", config={"displayModeBar": False})
        with audit_col:
            st.markdown("**Persistent Governance & Security Audit Ledger**")
            audit_resp = client.get_audit_logs()
            logs = audit_resp.data.get("audit_logs", []) if audit_resp.ok else []
            if logs:
                st.dataframe(
                    pd.DataFrame(logs)[["actor", "event_type", "target", "status", "created_at"]].head(8),
                    width="stretch",
                    hide_index=True,
                    height=205,
                )
            else:
                st.info("Audit logs populate automatically when actions are approved, rejected, executed, or rolled back against the live backend.")
        with st.expander("Inspect Validated Backend Action Payload"):
            st.code(action["execution_payload"], language="bash")
