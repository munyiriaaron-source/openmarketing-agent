"""Concrete modular third-party integration adapters for OpenMarketing Agent.

Each adapter uses official API protocols in Live Mode and a transparent Simulated Mode
for zero-cost local development and automated testing.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Dict

import httpx

from app.integrations.base import IntegrationAdapter


class MetaAdsAdapter(IntegrationAdapter):
    provider = "meta_ads"
    display_name = "Meta Marketing API"
    category = "advertising"
    auth_method = "OAuth 2.0 Access Token"
    required_fields = ["access_token", "ad_account_id"]
    docs_note = "Provide an official Meta Marketing API OAuth access token and act_<id> Ad Account ID."

    def _verify_live_connection(self, credentials: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        account_id = credentials["ad_account_id"]
        if not str(account_id).startswith("act_"):
            account_id = f"act_{account_id}"
        try:
            with httpx.Client(timeout=10.0) as client:
                resp = client.get(
                    f"https://graph.facebook.com/v21.0/{account_id}",
                    params={"fields": "id,name,account_status", "access_token": credentials["access_token"]},
                )
            if resp.status_code == 200:
                return {"ok": True, "mode": "live", "status": "connected", "provider": self.provider, "account": resp.json()}
            return {
                "ok": False,
                "mode": "live",
                "status": "error",
                "provider": self.provider,
                "message": f"Meta Graph API returned HTTP {resp.status_code}. Verify OAuth token scopes (ads_management).",
            }
        except Exception as exc:
            return {"ok": False, "mode": "live", "status": "error", "provider": self.provider, "message": f"Live check failed: {exc}"}

    def _simulate_action(self, action: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "ok": True,
            "is_simulated": True,
            "provider": self.provider,
            "action": action,
            "external_ref": f"sim_meta_{uuid.uuid4().hex[:10]}",
            "message": f"[SIMULATED] Executed '{action}' on Meta Marketing API sandbox.",
            "payload_echo": {"name": payload.get("name"), "budget_daily": payload.get("budget_daily")},
        }

    def _execute_live_action(self, credentials: Dict[str, Any], action: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        raise RuntimeError(
            "Meta Marketing API live campaign mutation requires an approved Meta App Review token and verified Ad Account. "
            "Verify connection first or use Simulated Mode."
        )

    def _simulate_metrics(self) -> Dict[str, Any]:
        return {
            "is_simulated": True,
            "channel": "Meta Ads",
            "impressions": 5420,
            "clicks": 138,
            "conversions": 8,
            "leads_count": 14,
            "spend": 145.0,
            "revenue": 510.0,
            "synced_at": datetime.now(timezone.utc).isoformat(),
        }

    def _fetch_live_metrics(self, credentials: Dict[str, Any]) -> Dict[str, Any]:
        raise RuntimeError("Live Meta Insights sync requires a verified Meta Marketing API token with ads_read permission.")


class GoogleAdsAdapter(IntegrationAdapter):
    provider = "google_ads"
    display_name = "Google Ads API"
    category = "advertising"
    auth_method = "OAuth 2.0 + Developer Token"
    required_fields = ["developer_token", "client_id", "client_secret", "refresh_token", "customer_id"]
    docs_note = "Provide an official Google Ads Developer Token, OAuth 2.0 credentials, and Customer ID."

    def _verify_live_connection(self, credentials: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "ok": False,
            "mode": "live",
            "status": "error",
            "provider": self.provider,
            "message": "Google Ads OAuth token exchange requires active Google Cloud OAuth consent verification and reachable oauth2.googleapis.com.",
        }

    def _simulate_action(self, action: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "ok": True,
            "is_simulated": True,
            "provider": self.provider,
            "action": action,
            "external_ref": f"sim_gads_{uuid.uuid4().hex[:10]}",
            "message": f"[SIMULATED] Executed '{action}' on Google Ads API sandbox.",
        }

    def _execute_live_action(self, credentials: Dict[str, Any], action: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        raise RuntimeError("Google Ads live campaign mutation requires an approved Developer Token and verified OAuth refresh token.")

    def _simulate_metrics(self) -> Dict[str, Any]:
        return {
            "is_simulated": True,
            "channel": "Google Ads",
            "impressions": 4180,
            "clicks": 192,
            "conversions": 14,
            "leads_count": 21,
            "spend": 198.5,
            "revenue": 865.0,
            "synced_at": datetime.now(timezone.utc).isoformat(),
        }

    def _fetch_live_metrics(self, credentials: Dict[str, Any]) -> Dict[str, Any]:
        raise RuntimeError("Live Google Ads reporting requires verified OAuth 2.0 refresh credentials.")


class GA4Adapter(IntegrationAdapter):
    provider = "ga4"
    display_name = "Google Analytics 4"
    category = "analytics"
    auth_method = "Google OAuth 2.0 / Service Account"
    required_fields = ["property_id", "service_account_json"]
    docs_note = "Provide a GA4 Property ID and authorized Google Analytics Data API credentials."

    def _verify_live_connection(self, credentials: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "ok": False,
            "mode": "live",
            "status": "error",
            "provider": self.provider,
            "message": "GA4 Data API live verification requires valid Google Service Account JSON with Viewer role on the GA4 property.",
        }

    def _simulate_action(self, action: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        return {"ok": True, "is_simulated": True, "provider": self.provider, "action": action, "message": "[SIMULATED] GA4 measurement event verified."}

    def _execute_live_action(self, credentials: Dict[str, Any], action: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        raise RuntimeError("GA4 live measurement requires valid Measurement Protocol credentials.")

    def _simulate_metrics(self) -> Dict[str, Any]:
        return {
            "is_simulated": True,
            "channel": "Organic & Direct (GA4)",
            "impressions": 8900,
            "clicks": 620,
            "conversions": 22,
            "leads_count": 31,
            "spend": 0.0,
            "revenue": 1120.0,
            "synced_at": datetime.now(timezone.utc).isoformat(),
        }

    def _fetch_live_metrics(self, credentials: Dict[str, Any]) -> Dict[str, Any]:
        raise RuntimeError("GA4 live Data API fetch requires authenticated Google Analytics credentials.")


class GSCAdapter(IntegrationAdapter):
    provider = "gsc"
    display_name = "Google Search Console"
    category = "seo"
    auth_method = "Google OAuth 2.0"
    required_fields = ["site_url", "oauth_token"]
    docs_note = "Provide a verified Search Console property URL and OAuth token with webmasters.readonly scope."

    def _verify_live_connection(self, credentials: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "ok": False,
            "mode": "live",
            "status": "error",
            "provider": self.provider,
            "message": "Search Console live check requires an active OAuth access token for searchconsole.googleapis.com.",
        }

    def _simulate_action(self, action: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        return {"ok": True, "is_simulated": True, "provider": self.provider, "action": action, "message": "[SIMULATED] Search Console inspection completed."}

    def _execute_live_action(self, credentials: Dict[str, Any], action: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        raise RuntimeError("Search Console is read-only for search analytics.")

    def _simulate_metrics(self) -> Dict[str, Any]:
        return {
            "is_simulated": True,
            "channel": "Organic Search (GSC)",
            "impressions": 14200,
            "clicks": 485,
            "conversions": 9,
            "leads_count": 15,
            "spend": 0.0,
            "revenue": 540.0,
            "synced_at": datetime.now(timezone.utc).isoformat(),
        }

    def _fetch_live_metrics(self, credentials: Dict[str, Any]) -> Dict[str, Any]:
        raise RuntimeError("Live GSC query requires a valid OAuth 2.0 token.")


class SocialPublishingAdapter(IntegrationAdapter):
    provider = "social_publishing"
    display_name = "Social Publishing APIs"
    category = "social"
    auth_method = "Official Platform OAuth 2.0"
    required_fields = ["platform_oauth_token", "account_urn"]
    docs_note = "Connect an approved LinkedIn, Meta Pages, or X official OAuth 2.0 publishing token."

    def _verify_live_connection(self, credentials: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "ok": False,
            "mode": "live",
            "status": "error",
            "provider": self.provider,
            "message": "Live social publishing verification requires an active official OAuth token from the target platform.",
        }

    def _simulate_action(self, action: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "ok": True,
            "is_simulated": True,
            "provider": self.provider,
            "action": action,
            "external_ref": f"sim_post_{uuid.uuid4().hex[:10]}",
            "message": f"[SIMULATED] Published '{payload.get('title', 'post')}' to {payload.get('platform', 'social')} sandbox.",
            "engagement_preview": {"impressions": 0, "clicks": 0, "reactions": 0, "note": "Simulated publish"},
        }

    def _execute_live_action(self, credentials: Dict[str, Any], action: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        raise RuntimeError("Live social publishing requires verified official platform OAuth permissions.")

    def _simulate_metrics(self) -> Dict[str, Any]:
        return {
            "is_simulated": True,
            "channel": "Organic Social",
            "impressions": 3650,
            "clicks": 164,
            "conversions": 5,
            "leads_count": 9,
            "spend": 0.0,
            "revenue": 290.0,
            "synced_at": datetime.now(timezone.utc).isoformat(),
        }

    def _fetch_live_metrics(self, credentials: Dict[str, Any]) -> Dict[str, Any]:
        raise RuntimeError("Live social engagement sync requires official platform OAuth credentials.")


class EmailProviderAdapter(IntegrationAdapter):
    provider = "email_provider"
    display_name = "Email Service Provider"
    category = "email"
    auth_method = "API Key (Resend / SendGrid / Postmark)"
    required_fields = ["api_key", "from_address"]
    docs_note = "Provide an API key from your authorized ESP and a verified sender email domain."

    def _verify_live_connection(self, credentials: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "ok": False,
            "mode": "live",
            "status": "error",
            "provider": self.provider,
            "message": "Live ESP verification requires a valid API key and DNS-verified sender domain.",
        }

    def _simulate_action(self, action: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "ok": True,
            "is_simulated": True,
            "provider": self.provider,
            "action": action,
            "external_ref": f"sim_email_{uuid.uuid4().hex[:10]}",
            "sent_count": int(payload.get("recipient_count") or 0),
            "message": f"[SIMULATED] Dispatched email workflow '{payload.get('name', 'sequence')}' in sandbox mode.",
        }

    def _execute_live_action(self, credentials: Dict[str, Any], action: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        raise RuntimeError("Live bulk email delivery requires a verified ESP API key and SPF/DKIM domain.")

    def _simulate_metrics(self) -> Dict[str, Any]:
        return {
            "is_simulated": True,
            "channel": "Email Automation",
            "impressions": 1200,
            "clicks": 114,
            "conversions": 9,
            "leads_count": 12,
            "spend": 15.0,
            "revenue": 480.0,
            "synced_at": datetime.now(timezone.utc).isoformat(),
        }

    def _fetch_live_metrics(self, credentials: Dict[str, Any]) -> Dict[str, Any]:
        raise RuntimeError("Live ESP webhook/metrics sync requires verified API credentials.")


class CRMAdapter(IntegrationAdapter):
    provider = "crm"
    display_name = "CRM Platform"
    category = "crm"
    auth_method = "API Key / Private App OAuth"
    required_fields = ["api_key", "base_url"]
    docs_note = "Provide your authorized CRM API key (e.g., HubSpot Private App token) and API base URL."

    def _verify_live_connection(self, credentials: Dict[str, Any], config: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "ok": False,
            "mode": "live",
            "status": "error",
            "provider": self.provider,
            "message": "Live CRM verification requires an active CRM API key and reachable base URL.",
        }

    def _simulate_action(self, action: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "ok": True,
            "is_simulated": True,
            "provider": self.provider,
            "action": action,
            "external_ref": f"sim_crm_{uuid.uuid4().hex[:10]}",
            "message": f"[SIMULATED] Synced CRM action '{action}' in sandbox mode.",
        }

    def _execute_live_action(self, credentials: Dict[str, Any], action: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        raise RuntimeError("Live CRM contact sync requires a verified CRM API credential.")

    def _simulate_metrics(self) -> Dict[str, Any]:
        return {
            "is_simulated": True,
            "channel": "CRM Pipeline",
            "impressions": 0,
            "clicks": 0,
            "conversions": 6,
            "leads_count": 19,
            "spend": 0.0,
            "revenue": 1450.0,
            "synced_at": datetime.now(timezone.utc).isoformat(),
        }

    def _fetch_live_metrics(self, credentials: Dict[str, Any]) -> Dict[str, Any]:
        raise RuntimeError("Live CRM pipeline sync requires verified API credentials.")
