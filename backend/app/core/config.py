"""Application configuration loaded from environment variables."""

from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "OpenMarketing Agent"
    app_version: str = "0.1.0"
    app_env: str = "development"
    api_v1_prefix: str = "/api/v1"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000"

    # Database: SQLite for local dev, PostgreSQL for production
    database_url: str = "sqlite:///./openmarketing.db"

    # Auth & Security
    secret_key: str = "dev-only-change-me-in-production-use-long-random-string"
    app_encryption_key: str = "dev-only-change-me-for-oauth-token-encryption"
    access_token_expire_minutes: int = 120
    rate_limit_requests_per_minute: int = 180

    # Bootstrap admin user (for local dev / initial setup)
    bootstrap_admin_email: str = "admin@openmarketing.dev"
    bootstrap_admin_password: str = "ChangeMe123!"
    bootstrap_admin_name: str = "Platform Administrator"

    # AI Provider configuration (provider-independent)
    default_ai_provider: str = "auto"  # auto | simulated | anthropic | openai | local
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-sonnet-4-20250514"
    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-4o-mini"
    local_llm_base_url: str = "http://localhost:11434/v1"
    local_llm_model: str = "llama3.1"

    # Third-party integration credentials (optional; simulated mode by default)
    meta_app_id: str = ""
    meta_app_secret: str = ""
    meta_access_token: str = ""
    meta_ad_account_id: str = ""

    google_ads_developer_token: str = ""
    google_ads_client_id: str = ""
    google_ads_client_secret: str = ""
    google_ads_refresh_token: str = ""
    google_ads_customer_id: str = ""

    ga4_property_id: str = ""
    ga4_service_account_json: str = ""

    gsc_site_url: str = ""
    gsc_oauth_token: str = ""

    email_provider_api_key: str = ""
    email_from_address: str = "marketing@example.com"

    crm_api_key: str = ""
    crm_base_url: str = ""

    @property
    def cors_origin_list(self) -> List[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
