"""Overview, Agents, Autonomous Workflows, Approvals, Integrations, Analytics, Settings & Audit routes."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.orm import Session

from app.agents.orchestrator import execute_approved_request, launch_autonomous_workflow
from app.agents.specialized import get_agent, list_agent_catalog
from app.ai.router import get_ai_router
from app.core.audit import record_audit
from app.core.bootstrap import clear_demo_data, seed_demo_data
from app.core.database import get_db
from app.core.security import encrypt_secret_payload, get_client_ip, get_current_user, require_roles
from app.integrations.registry import (
    get_adapter,
    get_integration_by_provider,
    resolve_credentials,
    serialize_integration,
)
from app.models.entities import (
    AgentTask,
    AnalyticsSnapshot,
    ApprovalRequest,
    AuditLog,
    CalendarItem,
    Campaign,
    ContentAsset,
    Integration,
    Lead,
    MarketingStrategy,
    ResearchReport,
    User,
    WorkflowRun,
    WorkspaceSettings,
)
from app.schemas.schemas import (
    AgentRunRequest,
    AgentTaskResponse,
    ApprovalDecisionRequest,
    ApprovalResponse,
    AuditLogResponse,
    EmergencyStopRequest,
    IntegrationConfigureRequest,
    IntegrationResponse,
    WorkflowLaunchRequest,
    WorkflowRunResponse,
    WorkspaceSettingsResponse,
    WorkspaceSettingsUpdate,
)
from app.services.analytics_service import compute_analytics_overview

router = APIRouter(tags=["Governance, Agents, Workflows & Analytics"])


# ==============================================================================
# OVERVIEW
# ==============================================================================
@router.get("/overview")
def get_overview(
    include_demo: bool = Query(default=True),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ws = db.query(WorkspaceSettings).filter(WorkspaceSettings.id == 1).first()
    analytics = compute_analytics_overview(db, attribution_model="last_touch", include_demo=include_demo)
    pending_approvals = db.query(ApprovalRequest).filter(ApprovalRequest.status == "pending").count()
    active_workflows = (
        db.query(WorkflowRun).filter(WorkflowRun.status.in_(["running", "awaiting_approval"])).count()
    )
    recent_tasks = db.query(AgentTask).order_by(AgentTask.created_at.desc()).limit(6).all()
    integrations = db.query(Integration).all()

    counts = {
        "strategies": db.query(MarketingStrategy).count(),
        "research_reports": db.query(ResearchReport).count(),
        "content_assets": db.query(ContentAsset).count(),
        "campaigns": db.query(Campaign).count(),
        "calendar_items": db.query(CalendarItem).count(),
        "leads": db.query(Lead).count(),
        "pending_approvals": pending_approvals,
        "active_workflows": active_workflows,
    }
    return {
        "workspace": {
            "org_name": ws.org_name if ws else "OpenMarketing Workspace",
            "emergency_stop_active": ws.emergency_stop_active if ws else False,
            "emergency_stop_reason": ws.emergency_stop_reason if ws else None,
            "daily_spend_limit": ws.daily_spend_limit if ws else 500.0,
            "monthly_spend_limit": ws.monthly_spend_limit if ws else 10000.0,
        },
        "counts": counts,
        "kpis": analytics["kpis"],
        "channels": analytics["channels"],
        "timeline": analytics["timeline"],
        "data_notice": analytics["data_notice"],
        "recent_tasks": [AgentTaskResponse.model_validate(t) for t in recent_tasks],
        "integrations_summary": {
            "total": len(integrations),
            "simulated": sum(1 for i in integrations if i.mode == "simulated"),
            "live_connected": sum(1 for i in integrations if i.mode == "live" and i.status == "connected"),
        },
    }


# ==============================================================================
# AI AGENTS & TASK HISTORY
# ==============================================================================
@router.get("/agents/catalog")
def get_agents_catalog(current_user: User = Depends(get_current_user)):
    return {
        "agents": list_agent_catalog(),
        "ai_providers": get_ai_router().status(),
    }


@router.get("/agents/tasks", response_model=List[AgentTaskResponse])
def list_agent_tasks(
    agent_name: Optional[str] = None,
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(AgentTask)
    if agent_name:
        q = q.filter(AgentTask.agent_name == agent_name)
    return q.order_by(AgentTask.created_at.desc()).limit(limit).all()


@router.post("/agents/run", response_model=AgentTaskResponse, status_code=status.HTTP_201_CREATED)
def run_agent_task(
    payload: AgentRunRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager", "analyst"])),
):
    agent = get_agent(payload.agent_name)
    task = agent.run(
        db,
        task_type=payload.task_type,
        payload=payload.payload,
        actor_id=current_user.id,
        actor_email=current_user.email,
        ai_provider=payload.ai_provider,
        untrusted_text=str(payload.payload.get("external_notes") or ""),
    )
    return task


@router.post("/agents/tasks/{task_id}/retry", response_model=AgentTaskResponse)
def retry_agent_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager"])),
):
    task = db.query(AgentTask).filter(AgentTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Agent task not found.")
    agent = get_agent(task.agent_name)
    # Remove any test simulation flag when retrying manually
    clean_payload = dict(task.input_payload_json or {})
    clean_payload.pop("_simulate_failure", None)
    task.input_payload_json = clean_payload
    return agent.retry_task(db, task, actor_id=current_user.id, actor_email=current_user.email)


# ==============================================================================
# AUTONOMOUS EXECUTION WORKFLOWS
# ==============================================================================
@router.get("/workflows", response_model=List[WorkflowRunResponse])
def list_workflows(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(WorkflowRun).order_by(WorkflowRun.created_at.desc()).all()


@router.post("/workflows/launch", response_model=WorkflowRunResponse, status_code=status.HTTP_201_CREATED)
def launch_workflow(
    payload: WorkflowLaunchRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager"])),
):
    try:
        wf = launch_autonomous_workflow(
            db,
            name=payload.name,
            objective=payload.objective,
            business_name=payload.business_name,
            target_market=payload.target_market,
            proposed_budget=payload.proposed_budget,
            primary_channel=payload.primary_channel,
            actor=current_user,
            ai_provider=payload.ai_provider,
        )
        return wf
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/workflows/{workflow_id}/stop", response_model=WorkflowRunResponse)
def stop_workflow(
    workflow_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager"])),
):
    wf = db.query(WorkflowRun).filter(WorkflowRun.id == workflow_id).first()
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow run not found.")
    wf.status = "stopped"
    wf.result_summary = f"Stopped manually by {current_user.email}."
    record_audit(
        db,
        action="workflow.stopped",
        resource_type="workflow_run",
        resource_id=str(wf.id),
        actor_id=current_user.id,
        actor_email=current_user.email,
    )
    db.commit()
    db.refresh(wf)
    return wf


# ==============================================================================
# APPROVAL GOVERNANCE QUEUE
# ==============================================================================
@router.get("/approvals", response_model=List[ApprovalResponse])
def list_approvals(
    status_filter: Optional[str] = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(ApprovalRequest)
    if status_filter:
        q = q.filter(ApprovalRequest.status == status_filter)
    return q.order_by(ApprovalRequest.created_at.desc()).all()


@router.post("/approvals/{approval_id}/decide")
def decide_approval(
    approval_id: int,
    payload: ApprovalDecisionRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager"])),
):
    approval = db.query(ApprovalRequest).filter(ApprovalRequest.id == approval_id).first()
    if not approval:
        raise HTTPException(status_code=404, detail="Approval request not found.")
    if approval.status != "pending":
        raise HTTPException(status_code=400, detail=f"Approval request is already '{approval.status}'.")

    approval.status = payload.decision
    approval.decided_by = current_user.id
    approval.decision_note = payload.note
    approval.decided_at = datetime.now(timezone.utc)

    execution_result = None
    if payload.decision == "approved":
        try:
            execution_result = execute_approved_request(db, approval, current_user)
        except RuntimeError as exc:
            approval.status = "pending"
            approval.decided_by = None
            approval.decided_at = None
            db.commit()
            raise HTTPException(status_code=400, detail=str(exc)) from exc
    else:
        if approval.workflow_run_id:
            wf = db.query(WorkflowRun).filter(WorkflowRun.id == approval.workflow_run_id).first()
            if wf:
                wf.status = "stopped"
                wf.result_summary = f"Approval rejected by {current_user.email}: {payload.note or 'No reason provided.'}"

    record_audit(
        db,
        action=f"approval.{payload.decision}",
        resource_type=approval.resource_type,
        resource_id=approval.resource_id,
        actor_id=current_user.id,
        actor_email=current_user.email,
        ip_address=get_client_ip(request),
        details={"approval_id": approval.id, "action_type": approval.action_type, "note": payload.note},
    )
    db.commit()
    db.refresh(approval)
    return {
        "approval": ApprovalResponse.model_validate(approval),
        "execution": execution_result,
    }


# ==============================================================================
# INTEGRATIONS (Modular Adapters + Honest Simulated vs Live Mode)
# ==============================================================================
@router.get("/integrations", response_model=List[IntegrationResponse])
def list_integrations(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    rows = db.query(Integration).order_by(Integration.id.asc()).all()
    return [serialize_integration(row) for row in rows]


@router.put("/integrations/{provider}", response_model=IntegrationResponse)
def configure_integration(
    provider: str,
    payload: IntegrationConfigureRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager"])),
):
    try:
        row = get_integration_by_provider(db, provider)
        adapter = get_adapter(provider)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    row.mode = payload.mode
    if payload.credentials:
        existing_creds = resolve_credentials(row)
        existing_creds.update({k: v for k, v in payload.credentials.items() if str(v).strip()})
        row.encrypted_credentials = encrypt_secret_payload(existing_creds)
    if payload.config:
        row.config_json = {**(row.config_json or {}), **payload.config}

    check = adapter.test_connection(row.mode, resolve_credentials(row), row.config_json or {})
    row.status = check.get("status", "unconfigured")
    row.last_error = None if check.get("ok") else check.get("message")

    record_audit(
        db,
        action="integration.configured",
        resource_type="integration",
        resource_id=provider,
        actor_id=current_user.id,
        actor_email=current_user.email,
        ip_address=get_client_ip(request),
        details={"mode": row.mode, "status": row.status},
    )
    db.commit()
    db.refresh(row)
    return serialize_integration(row)


@router.post("/integrations/{provider}/test")
def test_integration(
    provider: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager", "analyst"])),
):
    try:
        row = get_integration_by_provider(db, provider)
        adapter = get_adapter(provider)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    result = adapter.test_connection(row.mode, resolve_credentials(row), row.config_json or {})
    row.status = result.get("status", row.status)
    row.last_error = None if result.get("ok") else result.get("message")
    db.commit()
    return result


@router.post("/integrations/{provider}/sync")
def sync_integration(
    provider: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager", "analyst"])),
):
    try:
        row = get_integration_by_provider(db, provider)
        adapter = get_adapter(provider)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    try:
        metrics = adapter.fetch_metrics(row.mode, resolve_credentials(row))
    except Exception as exc:
        row.last_error = str(exc)
        row.status = "unconfigured" if "missing credentials" in str(exc).lower() else "error"
        db.commit()
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    snapshot = AnalyticsSnapshot(
        channel=metrics["channel"],
        metric_date=datetime.now(timezone.utc).date().isoformat(),
        impressions=int(metrics.get("impressions", 0)),
        clicks=int(metrics.get("clicks", 0)),
        conversions=int(metrics.get("conversions", 0)),
        leads_count=int(metrics.get("leads_count", 0)),
        spend=float(metrics.get("spend", 0.0)),
        revenue=float(metrics.get("revenue", 0.0)),
        attribution_model="last_touch",
        is_demo=bool(metrics.get("is_simulated", True)),
    )
    db.add(snapshot)
    row.last_sync_at = datetime.now(timezone.utc)
    row.last_error = None
    row.status = "connected"
    db.commit()
    return {"synced": True, "mode": row.mode, "metrics": metrics}


# ==============================================================================
# ANALYTICS, ATTRIBUTION, OPTIMISATION & AUTOMATED REPORTING
# ==============================================================================
@router.get("/analytics/overview")
def analytics_overview(
    attribution_model: str = Query(default="last_touch"),
    include_demo: bool = Query(default=True),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return compute_analytics_overview(db, attribution_model=attribution_model, include_demo=include_demo)


@router.post("/analytics/optimize")
def generate_optimization_recommendations(
    attribution_model: str = Query(default="last_touch"),
    include_demo: bool = Query(default=True),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager", "analyst"])),
):
    overview = compute_analytics_overview(db, attribution_model=attribution_model, include_demo=include_demo)
    task = get_agent("optimization_agent").run(
        db,
        task_type="generate_optimizations",
        payload={"kpis": overview["kpis"], "channels": overview["channels"]},
        actor_id=current_user.id,
        actor_email=current_user.email,
    )
    if task.status != "completed":
        raise HTTPException(status_code=400, detail=task.error_message or "Optimization agent failed.")
    return {
        "task_id": task.id,
        "provider_used": task.provider_used,
        "includes_demo_data": overview["kpis"]["includes_demo_data"],
        "recommendations": (task.output_payload_json or {}).get("recommendations", []),
        "summary": task.structured_summary,
    }


@router.post("/analytics/report")
def generate_automated_report(
    attribution_model: str = Query(default="last_touch"),
    include_demo: bool = Query(default=True),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager", "analyst"])),
):
    overview = compute_analytics_overview(db, attribution_model=attribution_model, include_demo=include_demo)
    eval_task = get_agent("analytics_agent").run(
        db,
        task_type="executive_report",
        payload={"kpis": overview["kpis"], "channels": overview["channels"]},
        actor_id=current_user.id,
        actor_email=current_user.email,
    )
    opt_task = get_agent("optimization_agent").run(
        db,
        task_type="executive_report_optimizations",
        payload={"kpis": overview["kpis"], "channels": overview["channels"]},
        actor_id=current_user.id,
        actor_email=current_user.email,
    )
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "attribution_model": attribution_model,
        "data_notice": overview["data_notice"],
        "kpis": overview["kpis"],
        "channels": overview["channels"],
        "analytics_evaluation": eval_task.output_payload_json,
        "optimization_recommendations": (opt_task.output_payload_json or {}).get("recommendations", []),
    }


# ==============================================================================
# SETTINGS, EMERGENCY STOP, DEMO DATA & AUDIT LOGS
# ==============================================================================
@router.get("/settings", response_model=WorkspaceSettingsResponse)
def get_workspace_settings(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    ws = db.query(WorkspaceSettings).filter(WorkspaceSettings.id == 1).first()
    if not ws:
        raise HTTPException(status_code=404, detail="Workspace settings not initialized.")
    return ws


@router.put("/settings", response_model=WorkspaceSettingsResponse)
def update_workspace_settings(
    payload: WorkspaceSettingsUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"])),
):
    ws = db.query(WorkspaceSettings).filter(WorkspaceSettings.id == 1).first()
    if not ws:
        raise HTTPException(status_code=404, detail="Workspace settings not initialized.")
    changes = payload.model_dump(exclude_unset=True)
    for field, value in changes.items():
        setattr(ws, field, value)

    record_audit(
        db,
        action="settings.updated",
        resource_type="workspace_settings",
        resource_id="1",
        actor_id=current_user.id,
        actor_email=current_user.email,
        ip_address=get_client_ip(request),
        details=changes,
    )
    db.commit()
    db.refresh(ws)
    return ws


@router.post("/settings/emergency-stop", response_model=WorkspaceSettingsResponse)
def toggle_emergency_stop(
    payload: EmergencyStopRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager"])),
):
    ws = db.query(WorkspaceSettings).filter(WorkspaceSettings.id == 1).first()
    if not ws:
        raise HTTPException(status_code=404, detail="Workspace settings not initialized.")
    ws.emergency_stop_active = payload.active
    ws.emergency_stop_reason = payload.reason if payload.active else None

    if payload.active:
        # Halt any running workflows immediately
        running_wfs = db.query(WorkflowRun).filter(WorkflowRun.status.in_(["running", "awaiting_approval"])).all()
        for wf in running_wfs:
            wf.status = "stopped"
            wf.result_summary = f"Halted by Emergency Stop ({current_user.email}): {payload.reason}"

    record_audit(
        db,
        action="governance.emergency_stop_enabled" if payload.active else "governance.emergency_stop_released",
        resource_type="workspace_settings",
        resource_id="1",
        actor_id=current_user.id,
        actor_email=current_user.email,
        ip_address=get_client_ip(request),
        details={"active": payload.active, "reason": payload.reason},
    )
    db.commit()
    db.refresh(ws)
    return ws


@router.post("/settings/demo-data/load")
def load_demo_dataset(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager"])),
):
    return seed_demo_data(db, current_user)


@router.post("/settings/demo-data/clear")
def remove_demo_dataset(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager"])),
):
    return clear_demo_data(db, current_user)


@router.get("/audit-logs", response_model=List[AuditLogResponse])
def list_audit_logs(
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager", "analyst"])),
):
    return db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(limit).all()
