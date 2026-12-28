# Public Roadmap

## v0.1.0 (Initial Release — Complete)
- Modular FastAPI + React + TypeScript + PostgreSQL/SQLite platform.
- 8 specialized autonomous agents (A–H) with persistent task history and retries.
- Provider-independent AI engine (Anthropic, OpenAI-compatible, Local LLM, Simulated Offline).
- 11-step autonomous workflow engine with approval gates, spend caps, emergency stop, and audit logs.
- 7 integration adapters with honest Simulated vs. Live modes and encrypted credentials.

## v0.2.0 (Near-Term)
- Full interactive OAuth 2.0 callback flows for Meta Ads, Google Ads, GA4, Search Console, LinkedIn, and HubSpot.
- Distributed task queue option (Celery / Redis or Dramatiq) for high-volume scheduled syncs and background jobs.
- Alembic database migration scripts for zero-downtime PostgreSQL upgrades.
- Multi-workspace / agency client-switching mode with per-client budgets and isolated permissions.

## v0.3.0 (Mid-Term)
- Webhook ingestion endpoints for authorized lead forms (signed HMAC verification).
- Automated A/B creative testing loops with statistical significance guardrails.
- Scheduled PDF/email executive digests and Slack/Teams approval notifications.
- Expanded unit, integration, and Playwright end-to-end browser test coverage.
