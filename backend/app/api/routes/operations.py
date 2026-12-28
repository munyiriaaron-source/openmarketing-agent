"""Marketing operations endpoints: Strategies, Research, Content Studio, Campaigns,
Social Media Calendar, Lead Management, and Email Marketing Automation."""

from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.agents.orchestrator import check_spend_limits
from app.agents.specialized import get_agent
from app.core.audit import record_audit
from app.core.database import get_db
from app.core.security import get_client_ip, get_current_user, require_roles
from app.integrations.registry import get_adapter, get_integration_by_provider, resolve_credentials
from app.models.entities import (
    ApprovalRequest,
    CalendarItem,
    Campaign,
    ContentAsset,
    EmailSequence,
    Lead,
    MarketingStrategy,
    ResearchReport,
    User,
    WorkspaceSettings,
)
from app.schemas.schemas import (
    CalendarItemCreateRequest,
    CalendarItemResponse,
    CampaignBudgetUpdateRequest,
    CampaignCreateRequest,
    CampaignResponse,
    ContentGenerateRequest,
    ContentResponse,
    ContentUpdateRequest,
    EmailSequenceCreateRequest,
    EmailSequenceResponse,
    LeadCreateRequest,
    LeadResponse,
    LeadUpdateRequest,
    ResearchGenerateRequest,
    ResearchResponse,
    StrategyGenerateRequest,
    StrategyResponse,
)

router = APIRouter(tags=["Marketing Operations"])


# ==============================================================================
# 1. AI MARKETING STRATEGIST (Agent A)
# ==============================================================================
@router.get("/strategies", response_model=List[StrategyResponse])
def list_strategies(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(MarketingStrategy).order_by(MarketingStrategy.created_at.desc()).all()


@router.post("/strategies/generate", response_model=StrategyResponse, status_code=status.HTTP_201_CREATED)
def generate_strategy(
    payload: StrategyGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager", "analyst"])),
):
    task = get_agent("marketing_strategist").run(
        db,
        task_type="generate_strategy",
        payload=payload.model_dump(),
        actor_id=current_user.id,
        actor_email=current_user.email,
        ai_provider=payload.ai_provider,
    )
    if task.status != "completed":
        raise HTTPException(status_code=400, detail=task.error_message or "Strategy agent task failed.")

    data = task.output_payload_json or {}
    row = MarketingStrategy(
        title=data.get("title") or f"{payload.business_name} Marketing Strategy",
        objective=payload.objective,
        target_market=payload.target_market,
        positioning=data.get("positioning", ""),
        channels_json=data.get("channels", []),
        competitors_json=data.get("competitors", []),
        kpis_json=data.get("kpis", []),
        summary=data.get("summary", task.structured_summary),
        is_demo=False,
        created_by=current_user.id,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


# ==============================================================================
# 2. RESEARCH CENTRE (Agent B)
# ==============================================================================
@router.get("/research", response_model=List[ResearchResponse])
def list_research(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(ResearchReport).order_by(ResearchReport.created_at.desc()).all()


@router.post("/research/generate", response_model=ResearchResponse, status_code=status.HTTP_201_CREATED)
def generate_research(
    payload: ResearchGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager", "analyst"])),
):
    task = get_agent("research_analyst").run(
        db,
        task_type=f"research_{payload.research_type}",
        payload=payload.model_dump(exclude={"external_notes"}),
        actor_id=current_user.id,
        actor_email=current_user.email,
        ai_provider=payload.ai_provider,
        untrusted_text=payload.external_notes,
    )
    if task.status != "completed":
        raise HTTPException(status_code=400, detail=task.error_message or "Research analyst task failed.")

    data = task.output_payload_json or {}
    row = ResearchReport(
        research_type=payload.research_type,
        query=payload.query,
        sources_json=data.get("sources", []),
        findings_json=data.get("findings", []),
        segments_json=data.get("segments", []),
        keywords_json=data.get("keywords", []),
        summary=data.get("summary", task.structured_summary),
        is_demo=False,
        created_by=current_user.id,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


# ==============================================================================
# 3. CONTENT STUDIO (Agent C)
# ==============================================================================
@router.get("/content", response_model=List[ContentResponse])
def list_content_assets(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(ContentAsset).order_by(ContentAsset.created_at.desc()).all()


@router.post("/content/generate", response_model=ContentResponse, status_code=status.HTTP_201_CREATED)
def generate_content(
    payload: ContentGenerateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager", "analyst"])),
):
    task = get_agent("content_creator").run(
        db,
        task_type=f"create_{payload.asset_type}",
        payload=payload.model_dump(),
        actor_id=current_user.id,
        actor_email=current_user.email,
        ai_provider=payload.ai_provider,
    )
    if task.status != "completed":
        raise HTTPException(status_code=400, detail=task.error_message or "Content creator task failed.")

    data = task.output_payload_json or {}
    row = ContentAsset(
        asset_type=payload.asset_type,
        title=data.get("title") or f"{payload.asset_type}: {payload.topic[:60]}",
        platform=payload.platform,
        body=data.get("body", ""),
        metadata_json=data.get("metadata", {}),
        status="draft",
        campaign_id=payload.campaign_id,
        is_demo=False,
        created_by=current_user.id,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.patch("/content/{asset_id}", response_model=ContentResponse)
def update_content(
    asset_id: int,
    payload: ContentUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager"])),
):
    asset = db.query(ContentAsset).filter(ContentAsset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Content asset not found.")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(asset, field, value)
    db.commit()
    db.refresh(asset)
    return asset


# ==============================================================================
# 4. CAMPAIGN MANAGER (Agent D + Spend & Approval Guardrails)
# ==============================================================================
@router.get("/campaigns", response_model=List[CampaignResponse])
def list_campaigns(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Campaign).order_by(Campaign.created_at.desc()).all()


@router.post("/campaigns", response_model=CampaignResponse, status_code=status.HTTP_201_CREATED)
def create_campaign(
    payload: CampaignCreateRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager"])),
):
    limit_err = check_spend_limits(db, payload.budget_daily, payload.budget_total)
    if limit_err:
        raise HTTPException(status_code=400, detail=limit_err)

    targeting = {}
    structure = {}
    if payload.use_ai_plan:
        task = get_agent("campaign_manager").run(
            db,
            task_type="plan_campaign",
            payload=payload.model_dump(),
            actor_id=current_user.id,
            actor_email=current_user.email,
            ai_provider=payload.ai_provider,
        )
        if task.status == "completed":
            targeting = (task.output_payload_json or {}).get("targeting", {})
            structure = (task.output_payload_json or {}).get("structure", {})

    ws = db.query(WorkspaceSettings).filter(WorkspaceSettings.id == 1).first()
    needs_approval = bool(payload.budget_total > 0 and (ws is None or ws.require_approval_for_spend))

    campaign = Campaign(
        name=payload.name,
        objective=payload.objective,
        channel=payload.channel,
        status="pending_approval" if needs_approval else "active",
        budget_total=payload.budget_total,
        budget_daily=payload.budget_daily,
        start_date=payload.start_date,
        end_date=payload.end_date,
        targeting_json=targeting,
        structure_json=structure,
        strategy_id=payload.strategy_id,
        is_demo=False,
        created_by=current_user.id,
    )
    db.add(campaign)
    db.flush()

    if needs_approval:
        db.add(
            ApprovalRequest(
                action_type="ad_spend",
                title=f"Approve Ad Spend: {campaign.name} (${campaign.budget_total:,.2f})",
                description=(
                    f"Campaign '{campaign.name}' on {campaign.channel} requests "
                    f"${campaign.budget_total:,.2f} total (${campaign.budget_daily:,.2f}/day)."
                ),
                resource_type="campaign",
                resource_id=str(campaign.id),
                estimated_cost=campaign.budget_total,
                payload_json={"budget_total": campaign.budget_total, "budget_daily": campaign.budget_daily},
                status="pending",
                requested_by_agent="campaign_manager",
            )
        )

    record_audit(
        db,
        action="campaign.created",
        resource_type="campaign",
        resource_id=str(campaign.id),
        actor_id=current_user.id,
        actor_email=current_user.email,
        ip_address=get_client_ip(request),
        details={"budget_total": campaign.budget_total, "needs_approval": needs_approval},
    )
    db.commit()
    db.refresh(campaign)
    return campaign


@router.patch("/campaigns/{campaign_id}/budget")
def request_budget_change(
    campaign_id: int,
    payload: CampaignBudgetUpdateRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager"])),
):
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found.")

    limit_err = check_spend_limits(db, payload.budget_daily, payload.budget_total)
    if limit_err:
        raise HTTPException(status_code=400, detail=limit_err)

    ws = db.query(WorkspaceSettings).filter(WorkspaceSettings.id == 1).first()
    if ws is None or ws.require_approval_for_budget_change:
        approval = ApprovalRequest(
            action_type="budget_change",
            title=f"Approve Budget Change: {campaign.name} -> ${payload.budget_total:,.2f}",
            description=(
                f"Change budget from ${campaign.budget_total:,.2f} (${campaign.budget_daily:,.2f}/day) "
                f"to ${payload.budget_total:,.2f} (${payload.budget_daily:,.2f}/day). Reason: {payload.reason}"
            ),
            resource_type="campaign",
            resource_id=str(campaign.id),
            estimated_cost=payload.budget_total,
            payload_json={"budget_total": payload.budget_total, "budget_daily": payload.budget_daily},
            status="pending",
            requested_by_agent="campaign_manager",
        )
        db.add(approval)
        record_audit(
            db,
            action="campaign.budget_change_requested",
            resource_type="campaign",
            resource_id=str(campaign.id),
            actor_id=current_user.id,
            actor_email=current_user.email,
            ip_address=get_client_ip(request),
            details=payload.model_dump(),
        )
        db.commit()
        db.refresh(approval)
        return {
            "status": "pending_approval",
            "approval_id": approval.id,
            "message": "Budget change submitted to Approval Queue per governance policy.",
        }

    campaign.budget_total = payload.budget_total
    campaign.budget_daily = payload.budget_daily
    db.commit()
    db.refresh(campaign)
    return {"status": "updated", "campaign": CampaignResponse.model_validate(campaign)}


# ==============================================================================
# 5. SOCIAL MEDIA CALENDAR (Agent E + External Publishing Approval Gate)
# ==============================================================================
@router.get("/calendar", response_model=List[CalendarItemResponse])
def list_calendar_items(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(CalendarItem).order_by(CalendarItem.scheduled_for.asc()).all()


@router.post("/calendar", response_model=CalendarItemResponse, status_code=status.HTTP_201_CREATED)
def schedule_calendar_item(
    payload: CalendarItemCreateRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager"])),
):
    ws = db.query(WorkspaceSettings).filter(WorkspaceSettings.id == 1).first()
    if ws and ws.emergency_stop_active:
        raise HTTPException(status_code=400, detail=f"Emergency Stop active: {ws.emergency_stop_reason}")

    needs_approval = bool(ws is None or ws.require_approval_for_publishing)
    item = CalendarItem(
        title=payload.title,
        platform=payload.platform,
        scheduled_for=payload.scheduled_for,
        content_asset_id=payload.content_asset_id,
        content_preview=payload.content_preview,
        status="pending_approval" if needs_approval else "scheduled",
        is_demo=False,
        created_by=current_user.id,
    )
    db.add(item)
    db.flush()

    if needs_approval:
        db.add(
            ApprovalRequest(
                action_type="external_publish",
                title=f"Approve Social Publish ({item.platform}): {item.title}",
                description=f"Scheduled for {item.scheduled_for}. Preview: {item.content_preview[:240]}",
                resource_type="calendar_item",
                resource_id=str(item.id),
                estimated_cost=0.0,
                payload_json={"platform": item.platform, "scheduled_for": item.scheduled_for},
                status="pending",
                requested_by_agent="social_media_manager",
            )
        )

    record_audit(
        db,
        action="calendar.item_scheduled",
        resource_type="calendar_item",
        resource_id=str(item.id),
        actor_id=current_user.id,
        actor_email=current_user.email,
        ip_address=get_client_ip(request),
        details={"platform": item.platform, "needs_approval": needs_approval},
    )
    db.commit()
    db.refresh(item)
    return item


@router.post("/calendar/{item_id}/publish")
def publish_calendar_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager"])),
):
    item = db.query(CalendarItem).filter(CalendarItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Calendar item not found.")

    ws = db.query(WorkspaceSettings).filter(WorkspaceSettings.id == 1).first()
    if ws and ws.emergency_stop_active:
        raise HTTPException(status_code=400, detail=f"Emergency Stop active: {ws.emergency_stop_reason}")
    if (ws is None or ws.require_approval_for_publishing) and item.status not in ("approved", "scheduled"):
        raise HTTPException(
            status_code=400,
            detail="External publishing requires approval first. Approve the pending item in Approvals.",
        )

    integration = get_integration_by_provider(db, "social_publishing")
    adapter = get_adapter("social_publishing")
    try:
        res = adapter.execute_action(
            integration.mode,
            resolve_credentials(integration),
            "publish_post",
            {"title": item.title, "platform": item.platform, "content": item.content_preview},
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    item.status = "published"
    item.external_ref = res.get("external_ref")
    item.engagement_json = res.get("engagement_preview", {})
    db.commit()
    db.refresh(item)
    return {"item": CalendarItemResponse.model_validate(item), "delivery": res}


# ==============================================================================
# 6. LEAD MANAGEMENT & EMAIL MARKETING AUTOMATION (Agent F)
# ==============================================================================
@router.get("/leads", response_model=List[LeadResponse])
def list_leads(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(Lead).order_by(Lead.score.desc(), Lead.created_at.desc()).all()


@router.post("/leads", response_model=LeadResponse, status_code=status.HTTP_201_CREATED)
def create_lead(
    payload: LeadCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager", "analyst"])),
):
    lead = Lead(
        full_name=payload.full_name.strip(),
        email=payload.email.lower().strip(),
        company=payload.company.strip(),
        source=payload.source,
        status="new",
        notes=payload.notes,
        attributes_json=payload.attributes,
        consent_verified=payload.consent_verified,
        is_demo=False,
    )
    db.add(lead)
    db.flush()

    if payload.auto_qualify:
        task = get_agent("lead_generation").run(
            db,
            task_type="qualify_lead",
            payload={
                "full_name": lead.full_name,
                "email": lead.email,
                "company": lead.company,
                "source": lead.source,
                "notes": lead.notes,
                "consent_verified": lead.consent_verified,
            },
            actor_id=current_user.id,
            actor_email=current_user.email,
        )
        if task.status == "completed":
            out = task.output_payload_json or {}
            lead.score = int(out.get("score", 0))
            lead.qualification_tier = str(out.get("qualification_tier", "cold"))
            lead.status = "qualified" if lead.score >= 60 else "new"
            lead.attributes_json = {
                **(lead.attributes_json or {}),
                "qualification_reasons": out.get("reasons", []),
                "recommended_next_action": out.get("recommended_next_action", ""),
            }

    db.commit()
    db.refresh(lead)
    return lead


@router.post("/leads/{lead_id}/qualify", response_model=LeadResponse)
def qualify_existing_lead(
    lead_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager", "analyst"])),
):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found.")

    task = get_agent("lead_generation").run(
        db,
        task_type="requalify_lead",
        payload={
            "full_name": lead.full_name,
            "email": lead.email,
            "company": lead.company,
            "source": lead.source,
            "notes": lead.notes,
            "consent_verified": lead.consent_verified,
        },
        actor_id=current_user.id,
        actor_email=current_user.email,
    )
    if task.status != "completed":
        raise HTTPException(status_code=400, detail=task.error_message or "Lead qualification failed.")

    out = task.output_payload_json or {}
    lead.score = int(out.get("score", 0))
    lead.qualification_tier = str(out.get("qualification_tier", "cold"))
    if lead.score >= 60 and lead.status == "new":
        lead.status = "qualified"
    lead.attributes_json = {
        **(lead.attributes_json or {}),
        "qualification_reasons": out.get("reasons", []),
        "recommended_next_action": out.get("recommended_next_action", ""),
    }
    db.commit()
    db.refresh(lead)
    return lead


@router.patch("/leads/{lead_id}", response_model=LeadResponse)
def update_lead(
    lead_id: int,
    payload: LeadUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager"])),
):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found.")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(lead, field, value)
    db.commit()
    db.refresh(lead)
    return lead


@router.get("/email-sequences", response_model=List[EmailSequenceResponse])
def list_email_sequences(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(EmailSequence).order_by(EmailSequence.created_at.desc()).all()


@router.post("/email-sequences", response_model=EmailSequenceResponse, status_code=status.HTTP_201_CREATED)
def create_email_sequence(
    payload: EmailSequenceCreateRequest,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin", "manager"])),
):
    ws = db.query(WorkspaceSettings).filter(WorkspaceSettings.id == 1).first()
    if ws and ws.emergency_stop_active:
        raise HTTPException(status_code=400, detail=f"Emergency Stop active: {ws.emergency_stop_reason}")

    # Generate structured email steps using AI router directly via Content Creator
    from app.ai.router import get_ai_router

    ai_res = get_ai_router().generate(
        task_kind="email_sequence_plan",
        system_prompt="You are an email marketing automation architect. Return JSON with 'steps' array and 'summary'.",
        task_instruction=f"Design an automated email sequence named '{payload.name}' for segment '{payload.audience_segment}'.",
        context=payload.model_dump(),
        provider_override=payload.ai_provider or (ws.default_ai_provider if ws else "auto"),
    )
    needs_approval = bool(ws is None or ws.require_approval_for_bulk_comms)

    seq = EmailSequence(
        name=payload.name,
        audience_segment=payload.audience_segment,
        trigger_type=payload.trigger_type,
        steps_json=ai_res.data.get("steps", []),
        status="pending_approval" if needs_approval else "active",
        recipient_count=payload.recipient_count,
        is_demo=False,
        created_by=current_user.id,
    )
    db.add(seq)
    db.flush()

    if needs_approval:
        db.add(
            ApprovalRequest(
                action_type="bulk_comms",
                title=f"Approve Bulk Email Sequence: {seq.name} ({seq.recipient_count} recipients)",
                description=(
                    f"Bulk email automation '{seq.name}' targeting segment '{seq.audience_segment}' "
                    f"({seq.recipient_count} recipients) requires approval before activation."
                ),
                resource_type="email_sequence",
                resource_id=str(seq.id),
                estimated_cost=0.0,
                payload_json={"recipient_count": seq.recipient_count, "audience_segment": seq.audience_segment},
                status="pending",
                requested_by_agent="content_creator",
            )
        )

    record_audit(
        db,
        action="email_sequence.created",
        resource_type="email_sequence",
        resource_id=str(seq.id),
        actor_id=current_user.id,
        actor_email=current_user.email,
        ip_address=get_client_ip(request),
        details={"recipient_count": seq.recipient_count, "needs_approval": needs_approval},
    )
    db.commit()
    db.refresh(seq)
    return seq
