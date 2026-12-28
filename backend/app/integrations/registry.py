"""Central integration adapter registry and credential resolution."""

from __future__ import annotations

from typing import Any, Dict

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import decrypt_secret_payload, mask_secret_dict
from app.integrations.adapters import (
    CRMAdapter,
    EmailProviderAdapter,
    GA4Adapter,
    GSCAdapter,
    GoogleAdsAdapter,
    MetaAdsAdapter,
    SocialPublishingAdapter,
)
from app.integrations.base import IntegrationAdapter
from app.models.entities import Integration

ADAPTERS: Dict[str, IntegrationAdapter] = {
    "meta_ads": MetaAdsAdapter(),
    "google_ads": GoogleAdsAdapter(),
    "ga4": GA4Adapter(),
    "gsc": GSCAdapter(),
    "social_publishing": SocialPublishingAdapter(),
    "email_provider": EmailProviderAdapter(),
    "crm": CRMAdapter(),
}


def get_adapter(provider: str) -> IntegrationAdapter:
    adapter = ADAPTERS.get(provider)
    if not adapter:
        raise KeyError(f"Unknown integration provider: {provider}")
    return adapter


def env_credentials_for(provider: str) -> Dict[str, str]:
    """Read optional fallback credentials from environment variables."""
    s = get_settings()
    mapping = {
        "meta_ads": {
            "app_id": s.meta_app_id,
            "app_secret": s.meta_app_secret,
            "access_token": s.meta_access_token,
            "ad_account_id": s.meta_ad_account_id,
        },
        "google_ads": {
            "developer_token": s.google_ads_developer_token,
            "client_id": s.google_ads_client_id,
            "client_secret": s.google_ads_client_secret,
            "refresh_token": s.google_ads_refresh_token,
            "customer_id": s.google_ads_customer_id,
        },
        "ga4": {
            "property_id": s.ga4_property_id,
            "service_account_json": s.ga4_service_account_json,
        },
        "gsc": {
            "site_url": s.gsc_site_url,
            "oauth_token": s.gsc_oauth_token,
        },
        "email_provider": {
            "api_key": s.email_provider_api_key,
            "from_address": s.email_from_address,
        },
        "crm": {
            "api_key": s.crm_api_key,
            "base_url": s.crm_base_url,
        },
        "social_publishing": {},
    }
    return {k: v for k, v in mapping.get(provider, {}).items() if v}


def resolve_credentials(integration: Integration) -> Dict[str, Any]:
    """Merge environment credentials with encrypted database credentials (DB overrides env)."""
    creds = env_credentials_for(integration.provider)
    stored = decrypt_secret_payload(integration.encrypted_credentials)
    creds.update({k: v for k, v in stored.items() if v})
    return creds


def serialize_integration(integration: Integration) -> Dict[str, Any]:
    adapter = get_adapter(integration.provider)
    creds = resolve_credentials(integration)
    return {
        "id": integration.id,
        "provider": integration.provider,
        "display_name": integration.display_name,
        "category": integration.category,
        "mode": integration.mode,
        "status": integration.status,
        "masked_credentials": mask_secret_dict(creds),
        "required_fields": adapter.required_fields,
        "auth_method": adapter.auth_method,
        "config_json": integration.config_json or {},
        "last_sync_at": integration.last_sync_at,
        "last_error": integration.last_error,
    }


def get_integration_by_provider(db: Session, provider: str) -> Integration:
    row = db.query(Integration).filter(Integration.provider == provider).first()
    if not row:
        raise KeyError(f"Integration '{provider}' not found in workspace.")
    return row
