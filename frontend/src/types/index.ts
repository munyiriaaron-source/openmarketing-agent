export interface User {
  id: number;
  email: string;
  full_name: string;
  role: 'admin' | 'manager' | 'analyst' | 'viewer';
  is_active: boolean;
  created_at: string;
}

export interface WorkspaceSettings {
  id: number;
  org_name: string;
  emergency_stop_active: boolean;
  emergency_stop_reason: string | null;
  daily_spend_limit: number;
  monthly_spend_limit: number;
  require_approval_for_spend: boolean;
  require_approval_for_budget_change: boolean;
  require_approval_for_publishing: boolean;
  require_approval_for_bulk_comms: boolean;
  default_ai_provider: string;
  updated_at: string;
}

export interface MarketingStrategy {
  id: number;
  title: string;
  objective: string;
  target_market: string;
  positioning: string;
  channels_json: Array<Record<string, unknown>>;
  competitors_json: Array<Record<string, unknown>>;
  kpis_json: Array<Record<string, unknown>>;
  summary: string;
  is_demo: boolean;
  created_at: string;
}

export interface ResearchReport {
  id: number;
  research_type: 'market' | 'competitor' | 'audience' | 'keywords';
  query: string;
  sources_json: string[];
  findings_json: Array<Record<string, unknown>>;
  segments_json: Array<Record<string, unknown>>;
  keywords_json: Array<Record<string, unknown>>;
  summary: string;
  is_demo: boolean;
  created_at: string;
}

export interface ContentAsset {
  id: number;
  asset_type: 'social_post' | 'ad_copy' | 'landing_page' | 'email_sequence' | 'blog_outline' | 'video_script';
  title: string;
  platform: string;
  body: string;
  metadata_json: Record<string, unknown>;
  status: string;
  campaign_id: number | null;
  is_demo: boolean;
  created_at: string;
  updated_at: string;
}

export interface Campaign {
  id: number;
  name: string;
  objective: string;
  channel: string;
  status: string;
  budget_total: number;
  budget_daily: number;
  spent_amount: number;
  start_date: string | null;
  end_date: string | null;
  targeting_json: Record<string, unknown>;
  structure_json: Record<string, unknown>;
  strategy_id: number | null;
  is_demo: boolean;
  created_at: string;
  updated_at: string;
}

export interface CalendarItem {
  id: number;
  title: string;
  platform: string;
  scheduled_for: string;
  content_asset_id: number | null;
  content_preview: string;
  status: string;
  external_ref: string | null;
  engagement_json: Record<string, unknown>;
  is_demo: boolean;
  created_at: string;
}

export interface Lead {
  id: number;
  full_name: string;
  email: string;
  company: string;
  source: string;
  status: string;
  score: number;
  qualification_tier: string;
  notes: string;
  attributes_json: Record<string, unknown>;
  consent_verified: boolean;
  is_demo: boolean;
  created_at: string;
  updated_at: string;
}

export interface EmailSequence {
  id: number;
  name: string;
  audience_segment: string;
  trigger_type: string;
  steps_json: Array<Record<string, unknown>>;
  status: string;
  recipient_count: number;
  sent_count: number;
  open_rate: number;
  click_rate: number;
  is_demo: boolean;
  created_at: string;
}

export interface IntegrationItem {
  id: number;
  provider: string;
  display_name: string;
  category: string;
  mode: 'simulated' | 'live';
  status: string;
  masked_credentials: Record<string, string>;
  required_fields: string[];
  auth_method: string;
  config_json: Record<string, unknown>;
  last_sync_at: string | null;
  last_error: string | null;
}

export interface AgentTask {
  id: number;
  agent_name: string;
  task_type: string;
  status: string;
  input_payload_json: Record<string, unknown>;
  output_payload_json: Record<string, unknown>;
  structured_summary: string;
  provider_used: string;
  model_used: string;
  retries: number;
  max_retries: number;
  error_message: string | null;
  parent_workflow_id: number | null;
  started_at: string | null;
  completed_at: string | null;
  created_at: string;
}

export interface WorkflowStep {
  step: number;
  name: string;
  status: string;
  detail: string;
  updated_at?: string;
}

export interface WorkflowRun {
  id: number;
  name: string;
  objective: string;
  status: string;
  current_step: number;
  steps_json: WorkflowStep[];
  strategy_id: number | null;
  campaign_id: number | null;
  result_summary: string | null;
  report_json: Record<string, unknown>;
  created_at: string;
  updated_at: string;
}

export interface ApprovalRequest {
  id: number;
  action_type: string;
  title: string;
  description: string;
  resource_type: string;
  resource_id: string | null;
  estimated_cost: number;
  payload_json: Record<string, unknown>;
  status: string;
  requested_by_agent: string;
  workflow_run_id: number | null;
  decided_by: number | null;
  decision_note: string | null;
  decided_at: string | null;
  created_at: string;
}

export interface AuditLog {
  id: number;
  actor_id: number | null;
  actor_email: string;
  actor_type: string;
  action: string;
  resource_type: string;
  resource_id: string | null;
  status: string;
  details_json: Record<string, unknown>;
  ip_address: string | null;
  created_at: string;
}

export interface AnalyticsOverview {
  kpis: {
    attribution_model: string;
    includes_demo_data: boolean;
    snapshot_count: number;
    active_campaigns: number;
    total_impressions: number;
    total_clicks: number;
    total_conversions: number;
    total_leads: number;
    total_spend: number;
    total_revenue: number;
    ctr: number;
    conversion_rate: number;
    cpc: number;
    cpa: number;
    cpl: number;
    roas: number;
    avg_lead_score: number;
    lead_tiers: { hot: number; warm: number; cold: number };
  };
  channels: Array<{
    channel: string;
    impressions: number;
    clicks: number;
    conversions: number;
    leads_count: number;
    spend: number;
    revenue: number;
    ctr: number;
    cvr: number;
    cpa: number;
    roas: number;
    includes_demo: boolean;
  }>;
  timeline: Array<{
    date: string;
    impressions: number;
    clicks: number;
    conversions: number;
    spend: number;
    revenue: number;
    roas: number;
  }>;
  data_notice: string;
}

export type NavSection =
  | 'overview'
  | 'strategist'
  | 'research'
  | 'content'
  | 'campaigns'
  | 'calendar'
  | 'leads'
  | 'analytics'
  | 'workflows'
  | 'integrations'
  | 'agents'
  | 'settings';
