"""Autonomous 11-step Marketing Execution Engine with approval gates, spending limits,
emergency stop protection, and cross-agent orchestration."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from app.agents.specialized import get_agent
from app.core.audit import record_audit
from app.integrations.registry import get_adapter, get_integration_by_provider, resolve_credentials
from app.models.entities import (
    AnalyticsSnapshot,
    ApprovalRequest,
    CalendarItem,
    Campaign,
    ContentAsset,
    EmailSequence,
    MarketingStrategy,
    ResearchReport,
    User,
    WorkflowRun,
    WorkspaceSettings,
)
from app.services.analytics_service import compute_analytics_overview

WORKFLOW_STEP_NAMES = [
    "Receive Marketing Objective",
    "Analyse Objective (Agent B: Research Analyst)",
    "Develop Strategy (Agent A: Marketing Strategist)",
    "Create Campaign Assets (Agent C: Content Creator)",
    "Generate Execution Plan (Agent D & Agent E)",
    "Request Governance Approval",
    "Execute Permitted Actions",
    "Monitor Results & Sync Integrations",
    "Evaluate Performance (Agent G: Analytics Agent)",
    "Recommend Improvements (Agent H: Optimisation Agent)",
    "Generate Executive Performance Report",
]


def _init_steps() -> List[Dict[str, Any]]:
    return [
        {"step": idx + 1, "name": title, "status": "pending", "detail": ""}
        for idx, title in enumerate(WORKFLOW_STEP_NAMES)
    ]


def _update_step(steps: List[Dict[str, Any]], step_number: int, status: str, detail: str) -> List[Dict[str, Any]]:
    updated = [dict(item) for item in steps]
    updated[step_number - 1]["status"] = status
    updated[step_number - 1]["detail"] = detail
    updated[step_number - 1]["updated_at"] = datetime.now(timezone.utc).isoformat()
    return updated


def check_spend_limits(db: Session, proposed_daily: float, proposed_total: float) -> Optional[str]:
    """Verify proposed campaign budgets against workspace daily and monthly spending limits."""
    ws = db.query(WorkspaceSettings).filter(WorkspaceSettings.id == 1).first()
    if not ws:
        return None
    if ws.emergency_stop_active:
        return f"Emergency Stop is active: {ws.emergency_stop_reason or 'All automated actions halted.'}"
    if proposed_daily > ws.daily_spend_limit:
        return f"Daily budget (${proposed_daily:,.2f}) exceeds workspace daily spend limit (${ws.daily_spend_limit:,.2f})."
    if proposed_total > ws.monthly_spend_limit:
        return f"Total budget (${proposed_total:,.2f}) exceeds workspace monthly spend limit (${ws.monthly_spend_limit:,.2f})."
    return None


def launch_autonomous_workflow(
    db: Session,
    *,
    name: str,
    objective: str,
    business_name: str,
    target_market: str,
    proposed_budget: float,
    primary_channel: str,
    actor: User,
    ai_provider: Optional[str] = None,
) -> WorkflowRun:
    """Execute Steps 1-6 of the 11-step autonomous loop, then pause for approval if policy requires."""
    ws = db.query(WorkspaceSettings).filter(WorkspaceSettings.id == 1).first()
    if ws and ws.emergency_stop_active:
        raise RuntimeError(f"Cannot launch workflow while Emergency Stop is active: {ws.emergency_stop_reason}")

    proposed_daily = round(max(10.0, proposed_budget / 30.0), 2) if proposed_budget > 0 else 0.0
    limit_err = check_spend_limits(db, proposed_daily, proposed_budget)
    if limit_err:
        raise ValueError(limit_err)

    steps = _init_steps()
    steps = _update_step(steps, 1, "completed", f"Objective received: {objective[:140]}")

    wf = WorkflowRun(
        name=name,
        objective=objective,
        status="running",
        current_step=1,
        steps_json=steps,
        created_by=actor.id,
    )
    db.add(wf)
    db.commit()
    db.refresh(wf)

    try:
        # Step 2: Research Analyst (Agent B)
        research_task = get_agent("research_analyst").run(
            db,
            task_type="workflow_objective_analysis",
            payload={
                "research_type": "market",
                "query": objective[:200],
                "industry": target_market[:120],
                "region": "Global",
            },
            actor_id=actor.id,
            actor_email=actor.email,
            parent_workflow_id=wf.id,
            ai_provider=ai_provider,
        )
        r_data = research_task.output_payload_json or {}
        research_row = ResearchReport(
            research_type="market",
            query=f"Workflow: {name}",
            sources_json=r_data.get("sources", []),
            findings_json=r_data.get("findings", []),
            segments_json=r_data.get("segments", []),
            keywords_json=r_data.get("keywords", []),
            summary=r_data.get("summary", research_task.structured_summary),
            is_demo=False,
            created_by=actor.id,
        )
        db.add(research_row)
        db.flush()
        steps = _update_step(steps, 2, "completed", research_task.structured_summary)
        wf.current_step = 2

        # Step 3: Marketing Strategist (Agent A)
        strat_task = get_agent("marketing_strategist").run(
            db,
            task_type="workflow_strategy",
            payload={
                "business_name": business_name,
                "objective": objective,
                "target_market": target_market,
                "monthly_budget": proposed_budget,
                "research_summary": research_row.summary,
            },
            actor_id=actor.id,
            actor_email=actor.email,
            parent_workflow_id=wf.id,
            ai_provider=ai_provider,
        )
        s_data = strat_task.output_payload_json or {}
        strategy_row = MarketingStrategy(
            title=s_data.get("title") or f"{business_name} Strategy",
            objective=objective,
            target_market=target_market,
            positioning=s_data.get("positioning", ""),
            channels_json=s_data.get("channels", []),
            competitors_json=s_data.get("competitors", []),
            kpis_json=s_data.get("kpis", []),
            summary=s_data.get("summary", strat_task.structured_summary),
            is_demo=False,
            created_by=actor.id,
        )
        db.add(strategy_row)
        db.flush()
        wf.strategy_id = strategy_row.id
        steps = _update_step(steps, 3, "completed", strat_task.structured_summary)
        wf.current_step = 3

        # Step 4: Content Creator (Agent C) — create ad copy + social post
        ad_task = get_agent("content_creator").run(
            db,
            task_type="workflow_ad_copy",
            payload={
                "asset_type": "ad_copy",
                "topic": name,
                "platform": primary_channel,
                "audience": target_market,
                "call_to_action": "Get started today",
            },
            actor_id=actor.id,
            actor_email=actor.email,
            parent_workflow_id=wf.id,
            ai_provider=ai_provider,
        )
        ad_data = ad_task.output_payload_json or {}
        content_row = ContentAsset(
            asset_type="ad_copy",
            title=ad_data.get("title") or f"{name} — Ad Copy",
            platform=primary_channel,
            body=ad_data.get("body", ""),
            metadata_json=ad_data.get("metadata", {}),
            status="pending_approval",
            is_demo=False,
            created_by=actor.id,
        )
        db.add(content_row)
        db.flush()
        steps = _update_step(steps, 4, "completed", ad_task.structured_summary)
        wf.current_step = 4

        # Step 5: Campaign Manager (Agent D) + Social Media Manager (Agent E)
        camp_task = get_agent("campaign_manager").run(
            db,
            task_type="workflow_campaign_plan",
            payload={
                "name": name,
                "objective": objective,
                "channel": primary_channel,
                "budget_total": proposed_budget,
                "budget_daily": proposed_daily,
            },
            actor_id=actor.id,
            actor_email=actor.email,
            parent_workflow_id=wf.id,
            ai_provider=ai_provider,
        )
        c_data = camp_task.output_payload_json or {}
        campaign_row = Campaign(
            name=name,
            objective=objective,
            channel=primary_channel,
            status="pending_approval",
            budget_total=proposed_budget,
            budget_daily=proposed_daily,
            spent_amount=0.0,
            start_date=datetime.now(timezone.utc).date().isoformat(),
            end_date=(datetime.now(timezone.utc).date() + timedelta(days=30)).isoformat(),
            targeting_json=c_data.get("targeting", {}),
            structure_json=c_data.get("structure", {}),
            strategy_id=strategy_row.id,
            is_demo=False,
            created_by=actor.id,
        )
        db.add(campaign_row)
        db.flush()
        content_row.campaign_id = campaign_row.id
        wf.campaign_id = campaign_row.id

        social_task = get_agent("social_media_manager").run(
            db,
            task_type="workflow_social_calendar",
            payload={"topic": name, "objective": objective},
            actor_id=actor.id,
            actor_email=actor.email,
            parent_workflow_id=wf.id,
            ai_provider=ai_provider,
        )
        rec_posts = (social_task.output_payload_json or {}).get("recommended_posts", [])
        if rec_posts:
            first_post = rec_posts[0]
            cal_item = CalendarItem(
                title=first_post.get("title", f"{name} Social Post"),
                platform=first_post.get("platform", "LinkedIn"),
                scheduled_for=(datetime.now(timezone.utc) + timedelta(days=1)).strftime("%Y-%m-%dT10:00:00Z"),
                content_asset_id=content_row.id,
                content_preview=first_post.get("preview", content_row.body[:240]),
                status="pending_approval",
                is_demo=False,
                created_by=actor.id,
            )
            db.add(cal_item)

        steps = _update_step(steps, 5, "completed", f"Campaign '{name}' & social schedule prepared.")
        wf.current_step = 5

        # Step 6: Approval Gate Policy Check
        needs_approval = bool(
            (ws is None)
            or (proposed_budget > 0 and ws.require_approval_for_spend)
            or ws.require_approval_for_publishing
        )
        if needs_approval:
            approval = ApprovalRequest(
                action_type="ad_spend" if proposed_budget > 0 else "external_publish",
                title=f"Approve Workflow Launch: {name} (${proposed_budget:,.2f})",
                description=(
                    f"Autonomous workflow '{name}' prepared strategy #{strategy_row.id}, campaign #{campaign_row.id} "
                    f"on {primary_channel} (${proposed_budget:,.2f} total / ${proposed_daily:,.2f} daily), "
                    "and social publishing draft. Explicit approval is required before execution."
                ),
                resource_type="workflow_run",
                resource_id=str(wf.id),
                estimated_cost=proposed_budget,
                payload_json={
                    "workflow_run_id": wf.id,
                    "campaign_id": campaign_row.id,
                    "channel": primary_channel,
                    "budget_total": proposed_budget,
                    "budget_daily": proposed_daily,
                },
                status="pending",
                requested_by_agent="orchestrator",
                workflow_run_id=wf.id,
            )
            db.add(approval)
            steps = _update_step(
                steps,
                6,
                "awaiting_approval",
                "Paused at governance gate: awaiting operator approval for spend & publishing.",
            )
            wf.current_step = 6
            wf.status = "awaiting_approval"
            wf.steps_json = steps
            wf.result_summary = "Plan complete; waiting for human approval before executing external actions."
            record_audit(
                db,
                action="workflow.awaiting_approval",
                resource_type="workflow_run",
                resource_id=str(wf.id),
                actor_id=actor.id,
                actor_email=actor.email,
                details={"campaign_id": campaign_row.id, "estimated_cost": proposed_budget},
            )
            db.commit()
            db.refresh(wf)
            return wf

        # If workspace explicitly disabled approval gates, continue directly through Steps 7-11
        steps = _update_step(steps, 6, "completed", "Auto-approved per workspace policy.")
        wf.steps_json = steps
        db.commit()
        return complete_workflow_execution(db, wf, actor=actor, ai_provider=ai_provider)

    except Exception as exc:
        wf.status = "failed"
        wf.result_summary = f"Workflow failed at step {wf.current_step}: {exc}"
        wf.steps_json = _update_step(steps, max(1, wf.current_step), "failed", str(exc))
        db.commit()
        db.refresh(wf)
        raise


def complete_workflow_execution(
    db: Session,
    wf: WorkflowRun,
    *,
    actor: User,
    ai_provider: Optional[str] = None,
) -> WorkflowRun:
    """Execute Steps 7-11 after approval is granted (honoring Emergency Stop & limits)."""
    ws = db.query(WorkspaceSettings).filter(WorkspaceSettings.id == 1).first()
    if ws and ws.emergency_stop_active:
        wf.status = "stopped"
        wf.result_summary = f"Execution halted by Emergency Stop: {ws.emergency_stop_reason}"
        db.commit()
        db.refresh(wf)
        return wf

    steps = list(wf.steps_json or _init_steps())
    steps = _update_step(steps, 6, "completed", f"Approved by {actor.email}.")
    wf.status = "running"

    campaign = db.query(Campaign).filter(Campaign.id == wf.campaign_id).first() if wf.campaign_id else None
    provider_key = "google_ads" if (campaign and "google" in campaign.channel.lower()) else "meta_ads"

    # Step 7: Execute permitted actions via integration adapter
    integration = get_integration_by_provider(db, provider_key)
    adapter = get_adapter(provider_key)
    creds = resolve_credentials(integration)
    exec_result = adapter.execute_action(
        integration.mode,
        creds,
        "launch_campaign",
        {
            "name": campaign.name if campaign else wf.name,
            "budget_daily": campaign.budget_daily if campaign else 0.0,
        },
    )
    if campaign:
        campaign.status = "active"
    steps = _update_step(steps, 7, "completed", exec_result.get("message", "Campaign execution completed."))
    wf.current_step = 7

    # Step 8: Monitor results & sync metrics
    metrics = adapter.fetch_metrics(integration.mode, creds)
    integration.last_sync_at = datetime.now(timezone.utc)
    if campaign:
        snapshot = AnalyticsSnapshot(
            campaign_id=campaign.id,
            channel=campaign.channel,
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
        campaign.spent_amount = round(campaign.spent_amount + float(metrics.get("spend", 0.0)), 2)
        db.flush()
    steps = _update_step(
        steps,
        8,
        "completed",
        f"Synced telemetry from {integration.display_name} ({integration.mode} mode).",
    )
    wf.current_step = 8

    # Step 9: Evaluate performance (Agent G: Analytics Agent)
    overview = compute_analytics_overview(db, attribution_model="last_touch")
    analytics_task = get_agent("analytics_agent").run(
        db,
        task_type="workflow_performance_evaluation",
        payload={"kpis": overview["kpis"], "channels": overview["channels"]},
        actor_id=actor.id,
        actor_email=actor.email,
        parent_workflow_id=wf.id,
        ai_provider=ai_provider,
    )
    steps = _update_step(steps, 9, "completed", analytics_task.structured_summary)
    wf.current_step = 9

    # Step 10: Recommend improvements (Agent H: Optimisation Agent)
    opt_task = get_agent("optimization_agent").run(
        db,
        task_type="workflow_optimization",
        payload={"kpis": overview["kpis"], "channels": overview["channels"]},
        actor_id=actor.id,
        actor_email=actor.email,
        parent_workflow_id=wf.id,
        ai_provider=ai_provider,
    )
    steps = _update_step(steps, 10, "completed", opt_task.structured_summary)
    wf.current_step = 10

    # Step 11: Generate Executive Performance Report
    report = {
        "workflow_id": wf.id,
        "workflow_name": wf.name,
        "objective": wf.objective,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "execution_mode": integration.mode,
        "includes_simulated_or_demo_data": bool(overview["kpis"].get("includes_demo_data") or integration.mode == "simulated"),
        "execution_reference": exec_result.get("external_ref"),
        "kpis": overview["kpis"],
        "analytics_evaluation": analytics_task.output_payload_json,
        "optimization_recommendations": (opt_task.output_payload_json or {}).get("recommendations", []),
    }
    steps = _update_step(steps, 11, "completed", "Executive performance report generated and saved.")
    wf.current_step = 11
    wf.status = "completed"
    wf.steps_json = steps
    wf.report_json = report
    wf.result_summary = (
        f"Completed all 11 steps ({integration.mode} mode). "
        f"{analytics_task.structured_summary} {opt_task.structured_summary}"
    )
    record_audit(
        db,
        action="workflow.completed",
        resource_type="workflow_run",
        resource_id=str(wf.id),
        actor_id=actor.id,
        actor_email=actor.email,
        details={"mode": integration.mode, "campaign_id": wf.campaign_id},
    )
    db.commit()
    db.refresh(wf)
    return wf


def execute_approved_request(db: Session, approval: ApprovalRequest, actor: User) -> Dict[str, Any]:
    """Execute downstream action once an ApprovalRequest is approved."""
    ws = db.query(WorkspaceSettings).filter(WorkspaceSettings.id == 1).first()
    if ws and ws.emergency_stop_active:
        raise RuntimeError(f"Emergency Stop is active: {ws.emergency_stop_reason}")

    payload = approval.payload_json or {}

    if approval.resource_type == "workflow_run" and approval.workflow_run_id:
        wf = db.query(WorkflowRun).filter(WorkflowRun.id == approval.workflow_run_id).first()
        if wf and wf.status == "awaiting_approval":
            updated = complete_workflow_execution(db, wf, actor=actor)
            return {"executed": True, "workflow_status": updated.status, "workflow_id": updated.id}

    if approval.resource_type == "campaign" and approval.resource_id:
        camp = db.query(Campaign).filter(Campaign.id == int(approval.resource_id)).first()
        if camp:
            if approval.action_type == "budget_change":
                camp.budget_total = float(payload.get("budget_total", camp.budget_total))
                camp.budget_daily = float(payload.get("budget_daily", camp.budget_daily))
            else:
                camp.status = "active"
            db.commit()
            return {"executed": True, "campaign_id": camp.id, "status": camp.status}

    if approval.resource_type == "calendar_item" and approval.resource_id:
        item = db.query(CalendarItem).filter(CalendarItem.id == int(approval.resource_id)).first()
        if item:
            integration = get_integration_by_provider(db, "social_publishing")
            adapter = get_adapter("social_publishing")
            res = adapter.execute_action(
                integration.mode,
                resolve_credentials(integration),
                "publish_post",
                {"title": item.title, "platform": item.platform, "content": item.content_preview},
            )
            item.status = "published"
            item.external_ref = res.get("external_ref")
            item.engagement_json = res.get("engagement_preview", {})
            db.commit()
            return {"executed": True, "calendar_item_id": item.id, "external_ref": item.external_ref}

    if approval.resource_type == "email_sequence" and approval.resource_id:
        seq = db.query(EmailSequence).filter(EmailSequence.id == int(approval.resource_id)).first()
        if seq:
            integration = get_integration_by_provider(db, "email_provider")
            adapter = get_adapter("email_provider")
            res = adapter.execute_action(
                integration.mode,
                resolve_credentials(integration),
                "send_bulk_sequence",
                {"name": seq.name, "recipient_count": seq.recipient_count},
            )
            seq.status = "active"
            seq.sent_count = int(res.get("sent_count", seq.recipient_count))
            db.commit()
            return {"executed": True, "email_sequence_id": seq.id, "sent_count": seq.sent_count}

    return {"executed": True, "note": "Approval recorded."}
