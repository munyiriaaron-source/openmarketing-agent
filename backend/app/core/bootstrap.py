"""Bootstrap initialization and clearly labeled demonstration dataset management."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.core.audit import record_audit
from app.core.config import get_settings
from app.core.security import hash_password
from app.models.entities import (
    AnalyticsSnapshot,
    CalendarItem,
    Campaign,
    ContentAsset,
    EmailSequence,
    Integration,
    Lead,
    MarketingStrategy,
    ResearchReport,
    User,
    WorkspaceSettings,
)

DEFAULT_INTEGRATIONS = [
    ("meta_ads", "Meta Marketing API", "advertising"),
    ("google_ads", "Google Ads API", "advertising"),
    ("ga4", "Google Analytics 4", "analytics"),
    ("gsc", "Google Search Console", "seo"),
    ("social_publishing", "Social Publishing APIs", "social"),
    ("email_provider", "Email Service Provider", "email"),
    ("crm", "CRM Platform", "crm"),
]


def ensure_bootstrap_data(db: Session) -> None:
    """Idempotently create workspace settings, default simulated integrations, and bootstrap admin."""
    settings = get_settings()

    ws = db.query(WorkspaceSettings).filter(WorkspaceSettings.id == 1).first()
    if not ws:
        ws = WorkspaceSettings(
            id=1,
            org_name="OpenMarketing Workspace",
            default_ai_provider=settings.default_ai_provider,
        )
        db.add(ws)

    for provider, display_name, category in DEFAULT_INTEGRATIONS:
        existing = db.query(Integration).filter(Integration.provider == provider).first()
        if not existing:
            db.add(
                Integration(
                    provider=provider,
                    display_name=display_name,
                    category=category,
                    mode="simulated",
                    status="connected",
                    config_json={
                        "sandbox_note": "Running in Simulated Mode. Switch to Live Mode and add official credentials to connect external accounts."
                    },
                )
            )

    admin_exists = db.query(User).filter(User.email == settings.bootstrap_admin_email).first()
    if not admin_exists and settings.app_env != "production":
        admin_user = User(
            email=settings.bootstrap_admin_email,
            full_name=settings.bootstrap_admin_name,
            hashed_password=hash_password(settings.bootstrap_admin_password),
            role="admin",
            is_active=True,
        )
        db.add(admin_user)

    db.commit()


def seed_demo_data(db: Session, actor_user: User) -> dict:
    """Insert a clearly labeled demonstration dataset (`is_demo=True`) for evaluation."""
    existing_demo = db.query(Campaign).filter(Campaign.is_demo.is_(True)).count()
    if existing_demo > 0:
        return {"seeded": False, "message": "Demonstration dataset is already loaded."}

    strategy = MarketingStrategy(
        title="[DEMO] Q1 SaaS Demand Generation Blueprint",
        objective="Increase qualified inbound product demos by 35% while maintaining blended CPA under $85.",
        target_market="Mid-market SaaS marketing teams (20-250 employees) in North America and Europe.",
        positioning="Transparent, self-hostable AI marketing operations with human-in-the-loop budget governance.",
        channels_json=[
            {"channel": "Google Ads", "allocation_pct": 40, "role": "High-intent search capture"},
            {"channel": "Meta Ads", "allocation_pct": 30, "role": "Retargeting and lookalike demand"},
            {"channel": "LinkedIn Organic", "allocation_pct": 20, "role": "Thought leadership & B2B trust"},
            {"channel": "Email Nurture", "allocation_pct": 10, "role": "Lead qualification & activation"},
        ],
        competitors_json=[
            {"name": "Legacy Marketing Suite A", "gap": "Expensive seat-based pricing and opaque AI automation"},
            {"name": "Point Tool B", "gap": "Content generation without campaign analytics or spend controls"},
        ],
        kpis_json=[
            {"metric": "Blended CPA", "target": "< $85"},
            {"metric": "Paid ROAS", "target": ">= 3.2x"},
            {"metric": "MQL-to-SQL Rate", "target": ">= 28%"},
        ],
        summary="Sample demonstration strategy generated for walkthrough purposes. All metrics are illustrative.",
        is_demo=True,
        created_by=actor_user.id,
    )
    db.add(strategy)
    db.flush()

    research = ResearchReport(
        research_type="market",
        query="[DEMO] AI marketing automation adoption trends for SMBs",
        sources_json=[
            "Simulated Market Benchmark Registry (Demonstration Data)",
            "Permitted Public Industry Taxonomy",
        ],
        findings_json=[
            {"title": "Governance-first automation demand", "impact": "high", "detail": "Teams prioritize approval gates before granting AI budget control."},
            {"title": "Multi-channel attribution clarity", "impact": "medium", "detail": "Buyers consolidate reporting across paid search, paid social, and CRM."},
        ],
        segments_json=[
            {"name": "Growth Agencies", "size_est": "High density", "pain_point": "Manual weekly reporting across client accounts"},
            {"name": "In-House Lean Teams", "size_est": "Fastest growing", "pain_point": "Coordinating content, ads, and lead follow-up"},
        ],
        keywords_json=[
            {"keyword": "open source marketing automation", "intent": "commercial", "difficulty": "medium", "est_volume": "2,400/mo (demo)"},
            {"keyword": "ai campaign governance platform", "intent": "transactional", "difficulty": "low", "est_volume": "880/mo (demo)"},
        ],
        summary="Demonstration market analysis highlighting demand for transparent, approval-gated marketing automation.",
        is_demo=True,
        created_by=actor_user.id,
    )
    db.add(research)

    c1 = Campaign(
        name="[DEMO] High-Intent Search — Marketing Automation",
        objective="Capture bottom-of-funnel searchers evaluating marketing automation platforms.",
        channel="Google Ads",
        status="active",
        budget_total=3000.0,
        budget_daily=120.0,
        spent_amount=1420.0,
        start_date="2026-12-01",
        end_date="2026-12-31",
        targeting_json={"geos": ["US", "UK", "CA"], "match_types": ["Exact", "Phrase"]},
        structure_json={"ad_groups": ["Core Platform", "Agency Multi-Client", "Compliance & Approvals"]},
        strategy_id=strategy.id,
        is_demo=True,
        created_by=actor_user.id,
    )
    c2 = Campaign(
        name="[DEMO] Retargeting & Case Study Distribution",
        objective="Re-engage site visitors with open-source transparency and ROI proof points.",
        channel="Meta Ads",
        status="active",
        budget_total=2000.0,
        budget_daily=80.0,
        spent_amount=980.0,
        start_date="2026-12-01",
        end_date="2026-12-31",
        targeting_json={"audiences": ["Website Visitors 30d", "Engaged Video Viewers"]},
        structure_json={"ad_sets": ["Carousel Proof", "Short Demo Video"]},
        strategy_id=strategy.id,
        is_demo=True,
        created_by=actor_user.id,
    )
    db.add_all([c1, c2])
    db.flush()

    asset = ContentAsset(
        asset_type="social_post",
        title="[DEMO] Why Marketing AI Needs Approval Gates",
        platform="LinkedIn",
        body="Autonomous marketing shouldn't mean unchecked ad spend. With human-in-the-loop approvals, spending limits, and full audit logs, teams get AI speed with enterprise safety.",
        metadata_json={"hashtags": ["#MarketingOps", "#OpenSource", "#AIMarketing"], "cta": "Explore the open-source repository"},
        status="approved",
        campaign_id=c1.id,
        is_demo=True,
        created_by=actor_user.id,
    )
    db.add(asset)
    db.flush()

    now = datetime.now(timezone.utc)
    db.add(
        CalendarItem(
            title="[DEMO] LinkedIn Launch Thread",
            platform="LinkedIn",
            scheduled_for=(now + timedelta(days=2)).strftime("%Y-%m-%dT10:00:00Z"),
            content_asset_id=asset.id,
            content_preview=asset.body,
            status="approved",
            engagement_json={"impressions": 4120, "clicks": 198, "reactions": 84, "label": "Demo Data"},
            is_demo=True,
            created_by=actor_user.id,
        )
    )

    demo_leads = [
        Lead(
            full_name="Amina Ochieng (Demo)",
            email="amina.demo@northstar-agency.dev",
            company="Northstar Digital Agency",
            source="google_ads",
            status="qualified",
            score=88,
            qualification_tier="hot",
            notes="Requested multi-client workspace demo; manages 14 accounts.",
            attributes_json={"company_size": "50-200", "monthly_ad_spend": "$25,000+"},
            consent_verified=True,
            is_demo=True,
        ),
        Lead(
            full_name="Marcus Lindqvist (Demo)",
            email="marcus.demo@nordiccloud.dev",
            company="NordicCloud SaaS",
            source="linkedin_organic",
            status="nurturing",
            score=67,
            qualification_tier="warm",
            notes="Downloaded attribution checklist; evaluating Q1 stack.",
            attributes_json={"company_size": "20-50", "monthly_ad_spend": "$5,000-$15,000"},
            consent_verified=True,
            is_demo=True,
        ),
        Lead(
            full_name="Priya Nair (Demo)",
            email="priya.demo@brightretail.dev",
            company="BrightRetail Commerce",
            source="meta_ads",
            status="new",
            score=42,
            qualification_tier="cold",
            notes="Signed up for newsletter updates.",
            attributes_json={"company_size": "1-10"},
            consent_verified=True,
            is_demo=True,
        ),
    ]
    db.add_all(demo_leads)

    db.add(
        EmailSequence(
            name="[DEMO] Qualified Lead Onboarding Sequence",
            audience_segment="Hot & Warm B2B Leads",
            trigger_type="lead_qualified",
            steps_json=[
                {"day": 0, "subject": "Your custom marketing automation readiness checklist", "goal": "Deliver immediate value"},
                {"day": 3, "subject": "How agencies enforce spend limits on AI campaigns", "goal": "Build trust"},
                {"day": 7, "subject": "Ready for a 15-minute live walkthrough?", "goal": "Book discovery call"},
            ],
            status="active",
            recipient_count=120,
            sent_count=120,
            open_rate=44.2,
            click_rate=9.8,
            is_demo=True,
            created_by=actor_user.id,
        )
    )

    # 7 days of clearly labeled demo analytics snapshots
    base_day = now.date() - timedelta(days=6)
    for idx in range(7):
        day_str = (base_day + timedelta(days=idx)).isoformat()
        db.add(
            AnalyticsSnapshot(
                campaign_id=c1.id,
                channel="Google Ads",
                metric_date=day_str,
                impressions=3800 + idx * 240,
                clicks=155 + idx * 14,
                conversions=11 + (idx % 4),
                leads_count=18 + (idx % 5),
                spend=185.0 + idx * 8.0,
                revenue=760.0 + idx * 45.0,
                attribution_model="last_touch",
                is_demo=True,
            )
        )
        db.add(
            AnalyticsSnapshot(
                campaign_id=c2.id,
                channel="Meta Ads",
                metric_date=day_str,
                impressions=6400 + idx * 310,
                clicks=122 + idx * 9,
                conversions=6 + (idx % 3),
                leads_count=11 + (idx % 4),
                spend=130.0 + idx * 5.0,
                revenue=420.0 + idx * 30.0,
                attribution_model="last_touch",
                is_demo=True,
            )
        )

    record_audit(
        db,
        action="demo_data.seeded",
        resource_type="workspace",
        actor_id=actor_user.id,
        actor_email=actor_user.email,
        details={"note": "Loaded clearly labeled demonstration dataset (is_demo=True)."},
    )
    db.commit()
    return {"seeded": True, "message": "Demonstration dataset loaded (clearly labeled as Demo Data)."}


def clear_demo_data(db: Session, actor_user: User) -> dict:
    """Remove all demonstration records (`is_demo=True`) while keeping real user records intact."""
    deleted_counts = {}
    for model in (
        AnalyticsSnapshot,
        CalendarItem,
        ContentAsset,
        EmailSequence,
        Lead,
        Campaign,
        ResearchReport,
        MarketingStrategy,
    ):
        count = db.query(model).filter(model.is_demo.is_(True)).delete(synchronize_session=False)
        deleted_counts[model.__tablename__] = count

    record_audit(
        db,
        action="demo_data.cleared",
        resource_type="workspace",
        actor_id=actor_user.id,
        actor_email=actor_user.email,
        details={"deleted_counts": deleted_counts},
    )
    db.commit()
    return {"cleared": True, "deleted_counts": deleted_counts}
