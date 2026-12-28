"""Deterministic, offline Simulated AI Engine for zero-cost development, testing, and evaluation.

Produces structured, input-aware marketing plans, research, content assets, campaign structures,
lead scores, analytics insights, and optimization recommendations. Always flags `is_simulated=True`
so users know whether output came from the offline engine or a live LLM provider.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from app.ai.base import AIProvider, AIResult, build_safe_prompt_envelope


class SimulatedAIProvider(AIProvider):
    name = "simulated"
    model = "openmarketing-deterministic-v1"

    def is_configured(self) -> bool:
        return True

    def generate_structured(
        self,
        *,
        task_kind: str,
        system_prompt: str,
        task_instruction: str,
        context: Dict[str, Any],
        untrusted_text: Optional[str] = None,
    ) -> AIResult:
        _, warnings = build_safe_prompt_envelope(task_instruction, context, untrusted_text)

        handler_map = {
            "marketing_strategy": self._build_strategy,
            "market_research": self._build_research,
            "content_creation": self._build_content,
            "campaign_plan": self._build_campaign,
            "social_calendar": self._build_social_plan,
            "lead_qualification": self._build_lead_score,
            "analytics_evaluation": self._build_analytics_summary,
            "optimization_recommendations": self._build_optimizations,
            "email_sequence_plan": self._build_email_sequence,
        }
        handler = handler_map.get(task_kind, self._build_generic)
        data = handler(context)
        return AIResult(
            data=data,
            summary=str(data.get("summary") or f"Simulated structured output for {task_kind}"),
            provider=self.name,
            model=self.model,
            is_simulated=True,
            security_warnings=warnings,
        )

    def _build_strategy(self, ctx: Dict[str, Any]) -> Dict[str, Any]:
        business = ctx.get("business_name") or "Your Organization"
        objective = ctx.get("objective") or "Grow qualified demand profitably"
        target = ctx.get("target_market") or "Digital-first SMB and mid-market buyers"
        budget = float(ctx.get("monthly_budget") or 2500.0)
        competitors = ctx.get("competitors") or ["Incumbent Suite", "Legacy Agency Model"]

        channels = [
            {
                "channel": "Google Ads (High-Intent Search)",
                "allocation_pct": 40,
                "monthly_budget": round(budget * 0.40, 2),
                "role": "Capture active bottom-of-funnel solution seekers",
            },
            {
                "channel": "Meta Ads (Retargeting & Lookalikes)",
                "allocation_pct": 25,
                "monthly_budget": round(budget * 0.25, 2),
                "role": "Re-engage site visitors and scale top-performing creatives",
            },
            {
                "channel": "Organic Social & Thought Leadership",
                "allocation_pct": 20,
                "monthly_budget": round(budget * 0.20, 2),
                "role": "Build category authority and lower blended CAC",
            },
            {
                "channel": "Email Nurture & Lead Activation",
                "allocation_pct": 15,
                "monthly_budget": round(budget * 0.15, 2),
                "role": "Convert warm leads through education and case studies",
            },
        ]
        comp_analysis = [
            {
                "name": str(c),
                "strength": "Established brand awareness",
                "opportunity_gap": f"{business} can differentiate with faster onboarding, clearer ROI attribution, and transparent pricing.",
            }
            for c in competitors[:5]
        ]
        return {
            "title": f"{business} — Growth & Acquisition Strategy",
            "positioning": (
                f"Position {business} for {target} as the clearest, most measurable path to achieve: {objective}"
            ),
            "channels": channels,
            "competitors": comp_analysis,
            "kpis": [
                {"metric": "Target Blended ROAS", "target": "3.0x - 4.0x"},
                {"metric": "Lead-to-Opportunity Conversion", "target": ">= 22%"},
                {"metric": "Landing Page Conversion Rate", "target": ">= 4.5%"},
                {"metric": "Monthly Spend Cap Governance", "target": f"${budget:,.2f}"},
            ],
            "execution_phases": [
                "Weeks 1-2: Tracking verification, high-intent landing page, and keyword clusters",
                "Weeks 3-4: Launch approval-gated search & retargeting campaigns with A/B ad copy",
                "Weeks 5-8: Reallocate budget toward top ROAS segments and deploy lead nurture sequences",
            ],
            "summary": (
                f"Developed a 4-channel strategy for {business} targeting {target} "
                f"with a ${budget:,.2f}/mo budget framework."
            ),
        }

    def _build_research(self, ctx: Dict[str, Any]) -> Dict[str, Any]:
        rtype = ctx.get("research_type") or "market"
        query = ctx.get("query") or "Digital marketing automation"
        industry = ctx.get("industry") or "B2B SaaS"
        region = ctx.get("region") or "Global"

        return {
            "sources": [
                "Authorized Workspace Knowledge Base (Simulated Offline Mode)",
                f"Structured Industry Benchmark Heuristic ({industry} / {region})",
                "Connect Google Search Console or live AI keys for real-time external market intelligence",
            ],
            "findings": [
                {
                    "title": f"Primary demand signal for '{query}'",
                    "impact": "high",
                    "detail": f"Buyers in {industry} ({region}) strongly favor measurable ROI proofs, short time-to-value, and transparent pricing before booking demos.",
                },
                {
                    "title": "Messaging differentiation opportunity",
                    "impact": "high",
                    "detail": "Competitor messaging frequently over-indexes on generic features instead of concrete workflow outcomes and conversion metrics.",
                },
                {
                    "title": "Channel friction insight",
                    "impact": "medium",
                    "detail": "Pairing educational organic content with tight retargeting audiences consistently lowers blended acquisition costs.",
                },
            ],
            "segments": [
                {
                    "name": f"Decision Makers in {industry}",
                    "profile": "Heads of Marketing, Founders, Revenue Leads",
                    "pain_point": "Disconnected tools and unclear campaign ROI",
                    "recommended_hook": "Unified attribution and approval-safe campaign execution",
                },
                {
                    "name": f"Hands-on Operators ({region})",
                    "profile": "Performance Marketers, Content & Demand Managers",
                    "pain_point": "Repetitive reporting and slow creative iteration",
                    "recommended_hook": "Automated content calendars and weekly performance diagnostics",
                },
            ],
            "keywords": [
                {"keyword": f"{query.lower()} platform", "intent": "commercial", "difficulty": "medium", "priority": "high"},
                {"keyword": f"best {query.lower()} for {industry.lower()}", "intent": "transactional", "difficulty": "low", "priority": "high"},
                {"keyword": f"{query.lower()} roi calculator", "intent": "informational", "difficulty": "low", "priority": "medium"},
                {"keyword": f"{query.lower()} vs manual workflows", "intent": "comparison", "difficulty": "low", "priority": "medium"},
            ],
            "summary": f"Completed {rtype} research analysis for '{query}' in {industry} ({region}) with 3 core findings, 2 buyer segments, and 4 keyword clusters.",
        }

    def _build_content(self, ctx: Dict[str, Any]) -> Dict[str, Any]:
        asset_type = ctx.get("asset_type") or "social_post"
        topic = ctx.get("topic") or "Autonomous Marketing Workflows"
        platform = ctx.get("platform") or "LinkedIn"
        audience = ctx.get("audience") or "Marketing teams"
        tone = ctx.get("tone") or "Clear and practical"
        cta = ctx.get("call_to_action") or "Try it today"

        templates = {
            "social_post": {
                "title": f"{platform} Post: {topic}",
                "body": (
                    f"Most {audience.lower()} don't struggle with ideas — they struggle with consistent execution.\n\n"
                    f"Here is how we approach {topic}:\n"
                    f"1. Start from verified audience intent, not guesswork.\n"
                    f"2. Pair fast AI drafting with human approval gates before anything goes live.\n"
                    f"3. Measure real conversion impact every week and double down on what works.\n\n"
                    f"Ready to streamline your stack? {cta}."
                ),
                "metadata": {
                    "platform": platform,
                    "tone": tone,
                    "hashtags": ["#DigitalMarketing", "#GrowthOps", "#MarketingAutomation"],
                    "cta": cta,
                },
            },
            "ad_copy": {
                "title": f"{platform} Ad Pack: {topic}",
                "body": (
                    f"HEADLINES (A/B Variants):\n"
                    f"- Scale {topic} Without Losing Control\n"
                    f"- Smarter {topic} Built for {audience}\n"
                    f"- Cut Wasted Spend With Data-Backed {topic}\n\n"
                    f"PRIMARY COPY:\n"
                    f"Stop juggling disconnected spreadsheets and manual campaign checks. "
                    f"Automate planning, creative testing, and ROI tracking with built-in spend limits and approval workflows.\n\n"
                    f"CALL TO ACTION: {cta}"
                ),
                "metadata": {
                    "platform": platform,
                    "headlines": [
                        f"Scale {topic} Without Losing Control",
                        f"Smarter {topic} Built for {audience}",
                        f"Cut Wasted Spend With Data-Backed {topic}",
                    ],
                    "cta": cta,
                },
            },
            "landing_page": {
                "title": f"Landing Page Copy: {topic}",
                "body": (
                    f"# HERO SECTION\n"
                    f"Headline: Turn {topic} Into a Predictable Growth Engine\n"
                    f"Subheadline: Designed for {audience} who want faster execution, crystal-clear attribution, and strict budget safety.\n"
                    f"Primary CTA: {cta}\n\n"
                    f"# PROBLEM -> SOLUTION\n"
                    f"Manual campaign ops slow down testing and hide wasted ad spend. Bring research, creative, execution, and analytics into one auditable workflow.\n\n"
                    f"# KEY BENEFITS\n"
                    f"- Launch multi-channel campaigns in hours instead of weeks\n"
                    f"- Require explicit human approval before spending budget or publishing\n"
                    f"- Track ROAS, CPA, and lead quality in one transparent view\n\n"
                    f"# FINAL CTA\n"
                    f"{cta}"
                ),
                "metadata": {"sections": ["Hero", "Problem/Solution", "Benefits", "Social Proof", "Final CTA"], "cta": cta},
            },
            "email_sequence": {
                "title": f"3-Part Email Sequence: {topic}",
                "body": (
                    f"EMAIL 1 (Day 0) — Subject: A simpler framework for {topic}\n"
                    f"Hi {{first_name}}, we put together a practical playbook for {audience} looking to improve {topic} without adding headcount. {cta}.\n\n"
                    f"EMAIL 2 (Day 3) — Subject: Where most teams lose ROI on {topic}\n"
                    f"Hi {{first_name}}, the biggest bottleneck we see isn't creative volume—it's delayed feedback loops between spend and conversion data.\n\n"
                    f"EMAIL 3 (Day 7) — Subject: Ready to test this on your next campaign?\n"
                    f"Hi {{first_name}}, if {topic} is a priority this quarter, let's walk through a safe pilot setup. {cta}."
                ),
                "metadata": {"emails_count": 3, "cadence_days": [0, 3, 7], "cta": cta},
            },
            "blog_outline": {
                "title": f"SEO Blog Outline: Complete Guide to {topic}",
                "body": (
                    f"H1: The Practical Guide to {topic} for {audience}\n"
                    f"H2: Why Traditional Approaches to {topic} Stall Out\n"
                    f"H2: Step-by-Step Framework (Research -> Creative -> Execution -> Attribution)\n"
                    f"H2: Setting Guardrails: Approval Policies, Spend Limits, and Compliance\n"
                    f"H2: Key Metrics to Track (CPA, ROAS, Lead Quality)\n"
                    f"H2: Quick-Start Checklist & Next Steps ({cta})"
                ),
                "metadata": {"target_word_count": 1600, "seo_intent": "informational/commercial"},
            },
            "video_script": {
                "title": f"60-Second Video Script: {topic}",
                "body": (
                    f"[0:00-0:08 HOOK] Still managing {topic} across five tabs and messy spreadsheets?\n"
                    f"[0:08-0:25 PROBLEM] For {audience}, slow iteration means higher acquisition costs and missed leads.\n"
                    f"[0:25-0:48 SOLUTION] Show the unified workflow: research insights -> generated assets -> approval queue -> live attribution dashboard.\n"
                    f"[0:48-1:00 CTA] Keep full control with spend caps and human approvals. {cta}."
                ),
                "metadata": {"duration_seconds": 60, "format": "Short-form / Product Demo", "cta": cta},
            },
        }
        chosen = templates.get(asset_type, templates["social_post"])
        return {
            "title": chosen["title"],
            "body": chosen["body"],
            "metadata": chosen["metadata"],
            "summary": f"Generated {asset_type.replace('_', ' ')} asset '{chosen['title']}' for {platform}.",
        }

    def _build_campaign(self, ctx: Dict[str, Any]) -> Dict[str, Any]:
        name = ctx.get("name") or "Growth Campaign"
        channel = ctx.get("channel") or "Meta Ads"
        objective = ctx.get("objective") or "Generate qualified leads"
        budget_total = float(ctx.get("budget_total") or 1500.0)
        budget_daily = float(ctx.get("budget_daily") or max(25.0, round(budget_total / 30, 2)))

        return {
            "targeting": {
                "primary_channel": channel,
                "audiences": [
                    "High-intent solution researchers",
                    "Website visitors (30-day retargeting window)",
                    "Lookalike / similar audience from qualified CRM leads",
                ],
                "exclusions": ["Existing paying customers", "Unqualified job-seeker traffic"],
                "geographies": ["Primary target regions configured in workspace"],
            },
            "structure": {
                "campaign_name": name,
                "bidding_strategy": "Target CPA with daily spend cap guardrail",
                "ad_sets": [
                    {"name": "Prospecting — Core Value Prop", "budget_share_pct": 55, "creative_variants": 3},
                    {"name": "Retargeting — Proof & Case Studies", "budget_share_pct": 30, "creative_variants": 2},
                    {"name": "Experimentation — New Angle Test", "budget_share_pct": 15, "creative_variants": 2},
                ],
                "budget_total": budget_total,
                "budget_daily": budget_daily,
                "measurement_events": ["LeadSubmitted", "DemoBooked", "QualifiedOpportunity"],
            },
            "summary": (
                f"Structured '{name}' on {channel} for objective '{objective[:90]}' "
                f"with ${budget_total:,.2f} total (${budget_daily:,.2f}/day) split across 3 ad sets."
            ),
        }

    def _build_social_plan(self, ctx: Dict[str, Any]) -> Dict[str, Any]:
        topic = ctx.get("topic") or ctx.get("objective") or "Product growth launch"
        return {
            "recommended_posts": [
                {
                    "platform": "LinkedIn",
                    "offset_days": 1,
                    "title": f"Launch Announcement: {topic[:70]}",
                    "preview": f"We're rolling out a fresh initiative focused on {topic[:140]}. Here are the 3 key takeaways for modern marketing teams.",
                },
                {
                    "platform": "X",
                    "offset_days": 3,
                    "title": f"Quick Insight Thread: {topic[:70]}",
                    "preview": f"3 lessons from structuring campaigns around {topic[:120]} — transparent metrics + human approvals beat guesswork.",
                },
            ],
            "summary": f"Prepared 2 approval-gated social calendar posts for '{topic[:80]}'.",
        }

    def _build_lead_score(self, ctx: Dict[str, Any]) -> Dict[str, Any]:
        email = str(ctx.get("email") or "").lower()
        company = str(ctx.get("company") or "").strip()
        source = str(ctx.get("source") or "").lower()
        notes = str(ctx.get("notes") or "").lower()
        consent = bool(ctx.get("consent_verified", True))

        score = 35
        reasons: List[str] = []
        free_domains = ("gmail.com", "yahoo.com", "hotmail.com", "outlook.com")
        if email and not any(email.endswith(f"@{d}") for d in free_domains):
            score += 18
            reasons.append("Business email domain (+18)")
        if company:
            score += 12
            reasons.append("Company provided (+12)")
        if source in ("google_ads", "demo_request", "partner_referral", "inbound_sales"):
            score += 15
            reasons.append(f"High-intent acquisition source '{source}' (+15)")
        elif source in ("linkedin_organic", "website_form", "webinar"):
            score += 8
            reasons.append(f"Engaged acquisition source '{source}' (+8)")
        intent_words = ("demo", "pricing", "agency", "budget", "enterprise", "team", "migrate", "q1", "q2")
        matched_words = [w for w in intent_words if w in notes]
        if matched_words:
            bonus = min(20, len(matched_words) * 7)
            score += bonus
            reasons.append(f"Commercial intent signals ({', '.join(matched_words)}) (+{bonus})")
        if not consent:
            score = min(score, 20)
            reasons.append("Consent unverified — capped score and restricted outreach")

        score = max(0, min(100, score))
        if score >= 75:
            tier = "hot"
            next_action = "Route to sales/account lead within 2 hours and trigger qualified onboarding sequence."
        elif score >= 50:
            tier = "warm"
            next_action = "Enroll in educational nurture sequence and monitor engagement signals."
        else:
            tier = "cold"
            next_action = "Keep in low-frequency newsletter list until stronger intent is observed."

        return {
            "score": score,
            "qualification_tier": tier,
            "reasons": reasons,
            "recommended_next_action": next_action,
            "summary": f"Qualified lead as {tier.upper()} ({score}/100): {next_action}",
        }

    def _build_analytics_summary(self, ctx: Dict[str, Any]) -> Dict[str, Any]:
        kpis = ctx.get("kpis") or {}
        spend = float(kpis.get("total_spend") or 0.0)
        revenue = float(kpis.get("total_revenue") or 0.0)
        roas = float(kpis.get("roas") or 0.0)
        cpa = float(kpis.get("cpa") or 0.0)
        conversions = int(kpis.get("total_conversions") or 0)
        has_demo = bool(kpis.get("includes_demo_data", False))

        data_label = "Includes clearly labeled demonstration data." if has_demo else "Based strictly on recorded workspace data."
        return {
            "executive_summary": (
                f"Across tracked channels, total spend is ${spend:,.2f} generating ${revenue:,.2f} "
                f"in attributed revenue ({roas:.2f}x ROAS) and {conversions} conversions (CPA ${cpa:,.2f}). {data_label}"
            ),
            "highlights": [
                f"Blended ROAS: {roas:.2f}x",
                f"Blended CPA: ${cpa:,.2f}",
                f"Total Conversions: {conversions}",
            ],
            "data_integrity_note": data_label,
            "summary": f"Analytics evaluation complete: {roas:.2f}x ROAS, ${cpa:,.2f} CPA across {conversions} conversions.",
        }

    def _build_optimizations(self, ctx: Dict[str, Any]) -> Dict[str, Any]:
        channels = ctx.get("channels") or []
        kpis = ctx.get("kpis") or {}
        recommendations: List[Dict[str, Any]] = []

        if channels:
            sorted_by_roas = sorted(channels, key=lambda c: float(c.get("roas", 0)), reverse=True)
            best = sorted_by_roas[0]
            worst = sorted_by_roas[-1]
            if best["channel"] != worst["channel"] and float(best.get("roas", 0)) > float(worst.get("roas", 0)):
                recommendations.append(
                    {
                        "priority": "high",
                        "category": "budget_reallocation",
                        "title": f"Shift 15% budget from {worst['channel']} to {best['channel']}",
                        "rationale": (
                            f"{best['channel']} is delivering {best['roas']:.2f}x ROAS vs "
                            f"{worst['roas']:.2f}x on {worst['channel']}."
                        ),
                        "expected_impact": "+12% to +18% blended ROAS (requires budget-change approval)",
                        "requires_approval": True,
                    }
                )
            for ch in channels:
                ctr = float(ch.get("ctr", 0))
                if ctr < 2.0:
                    recommendations.append(
                        {
                            "priority": "medium",
                            "category": "creative_refresh",
                            "title": f"Refresh ad creatives on {ch['channel']} (CTR {ctr:.2f}%)",
                            "rationale": "Click-through rate is below the 2.0% benchmark, signaling creative fatigue or broad targeting.",
                            "expected_impact": "+0.5% to +1.2% CTR improvement via new headline variants",
                            "requires_approval": False,
                        }
                    )

        if not recommendations:
            recommendations.append(
                {
                    "priority": "medium",
                    "category": "measurement",
                    "title": "Collect 7+ days of campaign conversion snapshots before automated reallocation",
                    "rationale": "Insufficient live performance data to recommend aggressive budget shifts safely.",
                    "expected_impact": "Prevents premature optimization on statistically small samples",
                    "requires_approval": False,
                }
            )

        lead_quality = float(kpis.get("avg_lead_score") or 0)
        if 0 < lead_quality < 65:
            recommendations.append(
                {
                    "priority": "high",
                    "category": "lead_quality",
                    "title": "Tighten audience exclusions and add qualifying field to lead forms",
                    "rationale": f"Average lead qualification score is {lead_quality:.1f}/100 (below 65 target).",
                    "expected_impact": "Higher SQL conversion rate and reduced sales follow-up waste",
                    "requires_approval": False,
                }
            )

        return {
            "recommendations": recommendations,
            "summary": f"Generated {len(recommendations)} data-backed optimization recommendation(s).",
        }

    def _build_email_sequence(self, ctx: Dict[str, Any]) -> Dict[str, Any]:
        name = ctx.get("name") or "Lead Nurture Sequence"
        segment = ctx.get("audience_segment") or "Qualified Leads"
        goal = ctx.get("goal") or "Convert leads to booked demos"
        steps = [
            {
                "step": 1,
                "delay_days": 0,
                "subject": f"Welcome — practical resources for {segment}",
                "preview_text": "Start with our 3-minute setup checklist.",
                "body": f"Hi {{{{first_name}}}}, thank you for connecting. Here is how teams achieve: {goal}.",
            },
            {
                "step": 2,
                "delay_days": 3,
                "subject": "How high-performing teams eliminate wasted marketing spend",
                "preview_text": "Real attribution + human approval guardrails.",
                "body": "Hi {{first_name}}, see how consolidating campaign reporting and approval gates saves hours every week.",
            },
            {
                "step": 3,
                "delay_days": 7,
                "subject": "Quick question about your Q1 marketing goals",
                "preview_text": "Would a 15-minute tailored walkthrough help?",
                "body": f"Hi {{{{first_name}}}}, reply with your top channel priority and we'll share a tailored plan for {goal}.",
            },
        ]
        return {
            "steps": steps,
            "summary": f"Created 3-step email sequence '{name}' targeting {segment}.",
        }

    def _build_generic(self, ctx: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "result": ctx,
            "summary": "Completed structured task using OpenMarketing Simulated AI Engine.",
        }
