"""All 8 specialized autonomous marketing agents (Agents A through H)."""

from __future__ import annotations

from typing import Any, Dict, List

from app.agents.base import BaseMarketingAgent


class MarketingStrategistAgent(BaseMarketingAgent):
    agent_name = "marketing_strategist"
    role_code = "Agent A"
    display_name = "Marketing Strategist"
    description = "Analyses business objectives, target markets, competitors, channel allocation, and KPI frameworks."
    default_task_kind = "marketing_strategy"
    system_prompt = (
        "You are Agent A (Marketing Strategist). Analyze business objectives, target markets, competitors, "
        "and growth opportunities to produce a structured JSON marketing strategy with title, positioning, "
        "channels, competitors, kpis, execution_phases, and summary."
    )

    def build_instruction(self, payload: Dict[str, Any]) -> str:
        return (
            "Develop an actionable digital marketing strategy with channel budget splits, "
            "competitor opportunity gaps, measurable KPIs, and phased rollout."
        )


class ResearchAnalystAgent(BaseMarketingAgent):
    agent_name = "research_analyst"
    role_code = "Agent B"
    display_name = "Research Analyst"
    description = "Researches market trends, customer behaviour, competitors, audience segments, and keywords from permitted sources."
    default_task_kind = "market_research"
    system_prompt = (
        "You are Agent B (Research Analyst). Produce structured market, competitor, audience, and keyword research "
        "using only permitted workspace context and authorized API inputs. Return JSON with sources, findings, "
        "segments, keywords, and summary."
    )

    def build_instruction(self, payload: Dict[str, Any]) -> str:
        return (
            f"Conduct {payload.get('research_type', 'market')} research for query '{payload.get('query', '')}'. "
            "Never fabricate citations or scrape unauthorized private data."
        )


class ContentCreatorAgent(BaseMarketingAgent):
    agent_name = "content_creator"
    role_code = "Agent C"
    display_name = "Content Creator"
    description = "Creates social posts, advertising copy, landing pages, email sequences, blog outlines, and video scripts."
    default_task_kind = "content_creation"
    system_prompt = (
        "You are Agent C (Content Creator). Produce high-converting, brand-safe marketing copy tailored to the "
        "requested asset_type, platform, audience, and tone. Return JSON with title, body, metadata, and summary."
    )

    def build_instruction(self, payload: Dict[str, Any]) -> str:
        return (
            f"Create a {payload.get('asset_type', 'social_post')} for {payload.get('platform', 'LinkedIn')} "
            f"on topic '{payload.get('topic', '')}'."
        )


class CampaignManagerAgent(BaseMarketingAgent):
    agent_name = "campaign_manager"
    role_code = "Agent D"
    display_name = "Campaign Manager"
    description = "Builds campaign plans, ad set structures, daily/total budgets, and targeting recommendations."
    default_task_kind = "campaign_plan"
    system_prompt = (
        "You are Agent D (Campaign Manager). Design structured campaign architectures, ad groups/sets, "
        "audience targeting, exclusions, and measurement events respecting workspace spend caps. "
        "Return JSON with targeting, structure, and summary."
    )

    def build_instruction(self, payload: Dict[str, Any]) -> str:
        return (
            f"Create a structured campaign plan for '{payload.get('name', 'Campaign')}' on "
            f"{payload.get('channel', 'Meta Ads')} within budget ${payload.get('budget_total', 0)}."
        )


class SocialMediaManagerAgent(BaseMarketingAgent):
    agent_name = "social_media_manager"
    role_code = "Agent E"
    display_name = "Social Media Manager"
    description = "Organises content calendars, prepares platform posts, enforces publishing approvals, and monitors engagement."
    default_task_kind = "social_calendar"
    system_prompt = (
        "You are Agent E (Social Media Manager). Organize publishing calendars and platform-adapted posts. "
        "All external publishing must respect workspace approval policies. Return JSON with recommended_posts and summary."
    )


class LeadGenerationAgent(BaseMarketingAgent):
    agent_name = "lead_generation"
    role_code = "Agent F"
    display_name = "Lead Generation Agent"
    description = "Captures authorized leads, categorises them, verifies consent, and computes transparent qualification scores."
    default_task_kind = "lead_qualification"
    system_prompt = (
        "You are Agent F (Lead Generation Agent). Score and qualify authorized leads from 0-100 with transparent "
        "reasons, tier (hot/warm/cold), and recommended next action. Respect consent flags strictly."
    )


class AnalyticsAgent(BaseMarketingAgent):
    agent_name = "analytics_agent"
    role_code = "Agent G"
    display_name = "Analytics Agent"
    description = "Monitors campaign performance, conversion rates, CPA, ROAS, attribution models, and lead quality."
    default_task_kind = "analytics_evaluation"
    system_prompt = (
        "You are Agent G (Analytics Agent). Analyze actual recorded marketing KPIs, conversion rates, CPA, ROAS, "
        "and lead quality. Clearly note when demonstration data is included. Return JSON with executive_summary, "
        "highlights, data_integrity_note, and summary."
    )


class OptimizationAgent(BaseMarketingAgent):
    agent_name = "optimization_agent"
    role_code = "Agent H"
    display_name = "Optimisation Agent"
    description = "Analyses actual campaign results and proposes concrete, prioritized budget and creative improvements."
    default_task_kind = "optimization_recommendations"
    system_prompt = (
        "You are Agent H (Optimisation Agent). Review channel performance metrics and propose prioritized, "
        "evidence-backed optimizations flagging which actions require budget/publishing approval. "
        "Return JSON with recommendations and summary."
    )


AGENT_REGISTRY: Dict[str, BaseMarketingAgent] = {
    "marketing_strategist": MarketingStrategistAgent(),
    "research_analyst": ResearchAnalystAgent(),
    "content_creator": ContentCreatorAgent(),
    "campaign_manager": CampaignManagerAgent(),
    "social_media_manager": SocialMediaManagerAgent(),
    "lead_generation": LeadGenerationAgent(),
    "analytics_agent": AnalyticsAgent(),
    "optimization_agent": OptimizationAgent(),
}


def get_agent(agent_name: str) -> BaseMarketingAgent:
    agent = AGENT_REGISTRY.get(agent_name)
    if not agent:
        raise KeyError(f"Unknown agent '{agent_name}'.")
    return agent


def list_agent_catalog() -> List[Dict[str, str]]:
    return [
        {
            "agent_name": agent.agent_name,
            "role_code": agent.role_code,
            "display_name": agent.display_name,
            "description": agent.description,
        }
        for agent in AGENT_REGISTRY.values()
    ]
