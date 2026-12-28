"""Analytics, multi-touch attribution, lead quality, and reporting service."""

from __future__ import annotations

from collections import defaultdict
from typing import Any, Dict, List

from sqlalchemy.orm import Session

from app.models.entities import AnalyticsSnapshot, Campaign, Lead

ATTRIBUTION_WEIGHTS = {
    # Illustrative channel credit multipliers for first-touch, last-touch, and linear views
    "last_touch": {"Google Ads": 1.0, "Meta Ads": 1.0, "Organic Search (GSC)": 1.0, "Email Automation": 1.0},
    "first_touch": {"Google Ads": 0.9, "Meta Ads": 1.15, "Organic Search (GSC)": 1.2, "Email Automation": 0.75},
    "linear": {"Google Ads": 0.95, "Meta Ads": 1.05, "Organic Search (GSC)": 1.08, "Email Automation": 0.92},
}


def compute_analytics_overview(
    db: Session,
    *,
    attribution_model: str = "last_touch",
    include_demo: bool = True,
) -> Dict[str, Any]:
    """Compute campaign performance KPIs, channel breakdown, time series, and lead quality metrics."""
    model = attribution_model if attribution_model in ATTRIBUTION_WEIGHTS else "last_touch"
    weights = ATTRIBUTION_WEIGHTS[model]

    snap_query = db.query(AnalyticsSnapshot)
    if not include_demo:
        snap_query = snap_query.filter(AnalyticsSnapshot.is_demo.is_(False))
    snapshots = snap_query.order_by(AnalyticsSnapshot.metric_date.asc()).all()

    lead_query = db.query(Lead)
    if not include_demo:
        lead_query = lead_query.filter(Lead.is_demo.is_(False))
    leads = lead_query.all()

    includes_demo_data = any(s.is_demo for s in snapshots) or any(lead.is_demo for lead in leads)

    channel_buckets: Dict[str, Dict[str, Any]] = defaultdict(
        lambda: {
            "channel": "",
            "impressions": 0,
            "clicks": 0,
            "conversions": 0,
            "leads_count": 0,
            "spend": 0.0,
            "revenue": 0.0,
            "includes_demo": False,
        }
    )
    daily_buckets: Dict[str, Dict[str, Any]] = defaultdict(
        lambda: {
            "date": "",
            "impressions": 0,
            "clicks": 0,
            "conversions": 0,
            "spend": 0.0,
            "revenue": 0.0,
        }
    )

    total_impressions = 0
    total_clicks = 0
    total_conversions = 0
    total_leads_tracked = 0
    total_spend = 0.0
    total_revenue = 0.0

    for s in snapshots:
        mult = weights.get(s.channel, 1.0)
        adj_revenue = round(s.revenue * mult, 2)
        adj_conversions = max(0, int(round(s.conversions * mult)))

        total_impressions += s.impressions
        total_clicks += s.clicks
        total_conversions += adj_conversions
        total_leads_tracked += s.leads_count
        total_spend += s.spend
        total_revenue += adj_revenue

        cb = channel_buckets[s.channel]
        cb["channel"] = s.channel
        cb["impressions"] += s.impressions
        cb["clicks"] += s.clicks
        cb["conversions"] += adj_conversions
        cb["leads_count"] += s.leads_count
        cb["spend"] += s.spend
        cb["revenue"] += adj_revenue
        cb["includes_demo"] = cb["includes_demo"] or s.is_demo

        dbucket = daily_buckets[s.metric_date]
        dbucket["date"] = s.metric_date
        dbucket["impressions"] += s.impressions
        dbucket["clicks"] += s.clicks
        dbucket["conversions"] += adj_conversions
        dbucket["spend"] += s.spend
        dbucket["revenue"] += adj_revenue

    channels_out: List[Dict[str, Any]] = []
    for ch, vals in channel_buckets.items():
        imp = vals["impressions"]
        clk = vals["clicks"]
        conv = vals["conversions"]
        sp = round(vals["spend"], 2)
        rev = round(vals["revenue"], 2)
        channels_out.append(
            {
                "channel": ch,
                "impressions": imp,
                "clicks": clk,
                "conversions": conv,
                "leads_count": vals["leads_count"],
                "spend": sp,
                "revenue": rev,
                "ctr": round((clk / imp * 100.0) if imp else 0.0, 2),
                "cvr": round((conv / clk * 100.0) if clk else 0.0, 2),
                "cpa": round((sp / conv) if conv else 0.0, 2),
                "roas": round((rev / sp) if sp else 0.0, 2),
                "includes_demo": vals["includes_demo"],
            }
        )
    channels_out.sort(key=lambda x: x["revenue"], reverse=True)

    timeline = [
        {
            "date": k,
            "impressions": v["impressions"],
            "clicks": v["clicks"],
            "conversions": v["conversions"],
            "spend": round(v["spend"], 2),
            "revenue": round(v["revenue"], 2),
            "roas": round((v["revenue"] / v["spend"]) if v["spend"] else 0.0, 2),
        }
        for k, v in sorted(daily_buckets.items())
    ]

    avg_lead_score = round(sum(lead.score for lead in leads) / len(leads), 1) if leads else 0.0
    hot_leads = sum(1 for lead in leads if lead.qualification_tier == "hot")
    warm_leads = sum(1 for lead in leads if lead.qualification_tier == "warm")
    cold_leads = sum(1 for lead in leads if lead.qualification_tier == "cold")

    active_campaigns = db.query(Campaign).filter(Campaign.status == "active").count()

    kpis = {
        "attribution_model": model,
        "includes_demo_data": includes_demo_data,
        "snapshot_count": len(snapshots),
        "active_campaigns": active_campaigns,
        "total_impressions": total_impressions,
        "total_clicks": total_clicks,
        "total_conversions": total_conversions,
        "total_leads": len(leads) or total_leads_tracked,
        "total_spend": round(total_spend, 2),
        "total_revenue": round(total_revenue, 2),
        "ctr": round((total_clicks / total_impressions * 100.0) if total_impressions else 0.0, 2),
        "conversion_rate": round((total_conversions / total_clicks * 100.0) if total_clicks else 0.0, 2),
        "cpc": round((total_spend / total_clicks) if total_clicks else 0.0, 2),
        "cpa": round((total_spend / total_conversions) if total_conversions else 0.0, 2),
        "cpl": round((total_spend / (len(leads) or total_leads_tracked)) if (len(leads) or total_leads_tracked) else 0.0, 2),
        "roas": round((total_revenue / total_spend) if total_spend else 0.0, 2),
        "avg_lead_score": avg_lead_score,
        "lead_tiers": {"hot": hot_leads, "warm": warm_leads, "cold": cold_leads},
    }

    return {
        "kpis": kpis,
        "channels": channels_out,
        "timeline": timeline,
        "data_notice": (
            "Demonstration data is currently included and clearly tagged. Clear Demo Data in Settings when connecting live accounts."
            if includes_demo_data
            else "Showing recorded workspace data only (no demonstration records)."
        ),
    }
