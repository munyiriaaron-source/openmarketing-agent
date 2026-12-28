"""Pydantic v2 request and response validation schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# --- Auth & Users ---
class UserRegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=150)
    password: str = Field(..., min_length=8, max_length=128)


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    full_name: str
    role: str
    is_active: bool
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class UserRoleUpdateRequest(BaseModel):
    role: Literal["admin", "manager", "analyst", "viewer"]
    is_active: Optional[bool] = None


# --- Settings & Governance ---
class WorkspaceSettingsResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    org_name: str
    emergency_stop_active: bool
    emergency_stop_reason: Optional[str] = None
    daily_spend_limit: float
    monthly_spend_limit: float
    require_approval_for_spend: bool
    require_approval_for_budget_change: bool
    require_approval_for_publishing: bool
    require_approval_for_bulk_comms: bool
    default_ai_provider: str
    updated_at: datetime


class WorkspaceSettingsUpdate(BaseModel):
    org_name: Optional[str] = Field(None, min_length=2, max_length=180)
    daily_spend_limit: Optional[float] = Field(None, ge=0, le=1_000_000)
    monthly_spend_limit: Optional[float] = Field(None, ge=0, le=50_000_000)
    require_approval_for_spend: Optional[bool] = None
    require_approval_for_budget_change: Optional[bool] = None
    require_approval_for_publishing: Optional[bool] = None
    require_approval_for_bulk_comms: Optional[bool] = None
    default_ai_provider: Optional[Literal["auto", "simulated", "anthropic", "openai", "local"]] = None


class EmergencyStopRequest(BaseModel):
    active: bool
    reason: str = Field(default="Operator emergency stop triggered", max_length=500)


# --- Strategies ---
class StrategyGenerateRequest(BaseModel):
    business_name: str = Field(..., min_length=2, max_length=160)
    objective: str = Field(..., min_length=5, max_length=2000)
    target_market: str = Field(..., min_length=3, max_length=1000)
    monthly_budget: float = Field(default=2500.0, ge=0, le=10_000_000)
    competitors: List[str] = Field(default_factory=list, max_length=10)
    ai_provider: Optional[str] = None


class StrategyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    objective: str
    target_market: str
    positioning: str
    channels_json: List[Dict[str, Any]]
    competitors_json: List[Dict[str, Any]]
    kpis_json: List[Dict[str, Any]]
    summary: str
    is_demo: bool
    created_at: datetime


# --- Research ---
class ResearchGenerateRequest(BaseModel):
    research_type: Literal["market", "competitor", "audience", "keywords"]
    query: str = Field(..., min_length=3, max_length=400)
    industry: str = Field(default="B2B SaaS", max_length=120)
    region: str = Field(default="Global", max_length=120)
    external_notes: str = Field(default="", max_length=4000)
    ai_provider: Optional[str] = None


class ResearchResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    research_type: str
    query: str
    sources_json: List[str]
    findings_json: List[Dict[str, Any]]
    segments_json: List[Dict[str, Any]]
    keywords_json: List[Dict[str, Any]]
    summary: str
    is_demo: bool
    created_at: datetime


# --- Content Studio ---
class ContentGenerateRequest(BaseModel):
    asset_type: Literal[
        "social_post",
        "ad_copy",
        "landing_page",
        "email_sequence",
        "blog_outline",
        "video_script",
    ]
    topic: str = Field(..., min_length=3, max_length=500)
    platform: str = Field(default="LinkedIn", max_length=64)
    audience: str = Field(default="Growth-focused marketing leaders", max_length=300)
    tone: str = Field(default="Authoritative, clear, and practical", max_length=120)
    call_to_action: str = Field(default="Start a free workspace", max_length=160)
    campaign_id: Optional[int] = None
    ai_provider: Optional[str] = None


class ContentUpdateRequest(BaseModel):
    title: Optional[str] = Field(None, min_length=2, max_length=240)
    body: Optional[str] = Field(None, min_length=5)
    platform: Optional[str] = Field(None, max_length=64)
    status: Optional[Literal["draft", "pending_approval", "approved", "rejected"]] = None


class ContentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    asset_type: str
    title: str
    platform: str
    body: str
    metadata_json: Dict[str, Any]
    status: str
    campaign_id: Optional[int]
    is_demo: bool
    created_at: datetime
    updated_at: datetime


# --- Campaigns ---
class CampaignCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=220)
    objective: str = Field(..., min_length=5, max_length=1500)
    channel: str = Field(..., min_length=2, max_length=64)
    budget_total: float = Field(..., ge=0, le=10_000_000)
    budget_daily: float = Field(..., ge=0, le=1_000_000)
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    strategy_id: Optional[int] = None
    use_ai_plan: bool = True
    ai_provider: Optional[str] = None


class CampaignBudgetUpdateRequest(BaseModel):
    budget_total: float = Field(..., ge=0, le=10_000_000)
    budget_daily: float = Field(..., ge=0, le=1_000_000)
    reason: str = Field(default="Budget optimization adjustment", max_length=400)


class CampaignResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    objective: str
    channel: str
    status: str
    budget_total: float
    budget_daily: float
    spent_amount: float
    start_date: Optional[str]
    end_date: Optional[str]
    targeting_json: Dict[str, Any]
    structure_json: Dict[str, Any]
    strategy_id: Optional[int]
    is_demo: bool
    created_at: datetime
    updated_at: datetime


# --- Social Calendar ---
class CalendarItemCreateRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=220)
    platform: str = Field(..., min_length=2, max_length=64)
    scheduled_for: str = Field(..., min_length=8, max_length=40)
    content_preview: str = Field(..., min_length=5, max_length=4000)
    content_asset_id: Optional[int] = None


class CalendarItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    platform: str
    scheduled_for: str
    content_asset_id: Optional[int]
    content_preview: str
    status: str
    external_ref: Optional[str]
    engagement_json: Dict[str, Any]
    is_demo: bool
    created_at: datetime


# --- Leads & Email Automation ---
class LeadCreateRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=160)
    email: EmailStr
    company: str = Field(default="", max_length=160)
    source: str = Field(default="website_form", max_length=80)
    notes: str = Field(default="", max_length=2000)
    attributes: Dict[str, Any] = Field(default_factory=dict)
    consent_verified: bool = True
    auto_qualify: bool = True


class LeadUpdateRequest(BaseModel):
    status: Optional[Literal["new", "qualified", "nurturing", "converted", "disqualified"]] = None
    notes: Optional[str] = Field(None, max_length=2000)


class LeadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: EmailStr
    company: str
    source: str
    status: str
    score: int
    qualification_tier: str
    notes: str
    attributes_json: Dict[str, Any]
    consent_verified: bool
    is_demo: bool
    created_at: datetime
    updated_at: datetime


class EmailSequenceCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=200)
    audience_segment: str = Field(..., min_length=2, max_length=120)
    trigger_type: str = Field(default="lead_qualified", max_length=64)
    goal: str = Field(default="Convert qualified leads into product demos", max_length=500)
    recipient_count: int = Field(default=50, ge=1, le=500_000)
    ai_provider: Optional[str] = None


class EmailSequenceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    audience_segment: str
    trigger_type: str
    steps_json: List[Dict[str, Any]]
    status: str
    recipient_count: int
    sent_count: int
    open_rate: float
    click_rate: float
    is_demo: bool
    created_at: datetime


# --- Integrations ---
class IntegrationConfigureRequest(BaseModel):
    mode: Literal["simulated", "live"]
    credentials: Dict[str, Any] = Field(default_factory=dict)
    config: Dict[str, Any] = Field(default_factory=dict)


class IntegrationResponse(BaseModel):
    id: int
    provider: str
    display_name: str
    category: str
    mode: str
    status: str
    masked_credentials: Dict[str, str]
    required_fields: List[str]
    auth_method: str
    config_json: Dict[str, Any]
    last_sync_at: Optional[datetime]
    last_error: Optional[str]


# --- Agents, Workflows & Approvals ---
class AgentRunRequest(BaseModel):
    agent_name: Literal[
        "marketing_strategist",
        "research_analyst",
        "content_creator",
        "campaign_manager",
        "social_media_manager",
        "lead_generation",
        "analytics_agent",
        "optimization_agent",
    ]
    task_type: str = Field(default="ad_hoc_analysis", max_length=80)
    payload: Dict[str, Any] = Field(default_factory=dict)
    ai_provider: Optional[str] = None


class AgentTaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    agent_name: str
    task_type: str
    status: str
    input_payload_json: Dict[str, Any]
    output_payload_json: Dict[str, Any]
    structured_summary: str
    provider_used: str
    model_used: str
    retries: int
    max_retries: int
    error_message: Optional[str]
    parent_workflow_id: Optional[int]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime


class WorkflowLaunchRequest(BaseModel):
    name: str = Field(..., min_length=3, max_length=220)
    objective: str = Field(..., min_length=10, max_length=2000)
    business_name: str = Field(default="OpenMarketing User Brand", max_length=160)
    target_market: str = Field(default="Growth-stage B2B and e-commerce teams", max_length=500)
    proposed_budget: float = Field(default=1500.0, ge=0, le=1_000_000)
    primary_channel: str = Field(default="Meta Ads", max_length=64)
    ai_provider: Optional[str] = None


class WorkflowRunResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    objective: str
    status: str
    current_step: int
    steps_json: List[Dict[str, Any]]
    strategy_id: Optional[int]
    campaign_id: Optional[int]
    result_summary: Optional[str]
    report_json: Dict[str, Any]
    created_at: datetime
    updated_at: datetime


class ApprovalDecisionRequest(BaseModel):
    decision: Literal["approved", "rejected"]
    note: str = Field(default="", max_length=500)


class ApprovalResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    action_type: str
    title: str
    description: str
    resource_type: str
    resource_id: Optional[str]
    estimated_cost: float
    payload_json: Dict[str, Any]
    status: str
    requested_by_agent: str
    workflow_run_id: Optional[int]
    decided_by: Optional[int]
    decision_note: Optional[str]
    decided_at: Optional[datetime]
    created_at: datetime


class AuditLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    actor_id: Optional[int]
    actor_email: str
    actor_type: str
    action: str
    resource_type: str
    resource_id: Optional[str]
    status: str
    details_json: Dict[str, Any]
    ip_address: Optional[str]
    created_at: datetime
