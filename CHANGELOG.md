# Changelog

All notable changes to **OpenMarketing Agent** are documented in this file.

## [0.1.0] - 2026-12-28
### Added
- **Core Platform:** FastAPI REST backend with SQLAlchemy 2.0 (SQLite local dev / PostgreSQL production), Pydantic v2 validation, bcrypt password hashing, JWT authentication, RBAC (`admin`, `manager`, `analyst`, `viewer`), rate limiting, security headers, and immutable audit logs.
- **AI Infrastructure:** Provider-independent AI router with Anthropic Messages API adapter, OpenAI-compatible adapter, Local LLM (Ollama/LM Studio) adapter, deterministic Offline Simulated AI Engine, and prompt-injection defense envelope.
- **8 Specialised Agents (A–H):** Marketing Strategist, Research Analyst, Content Creator, Campaign Manager, Social Media Manager, Lead Generation Agent, Analytics Agent, and Optimisation Agent with persistent `AgentTask` history and retry mechanisms.
- **11-Step Autonomous Execution Engine:** End-to-end objective-to-report orchestration pausing at configurable approval gates before ad spend, budget changes, external publishing, or bulk email communications.
- **7 Modular Integration Adapters:** Meta Marketing API, Google Ads API, Google Analytics 4, Google Search Console, Social Publishing APIs, Email Service Provider, and CRM Platform — each with transparent Simulated Mode and honest Live Mode credential verification plus Fernet encrypted storage.
- **Analytics & Attribution:** Multi-channel performance metrics (ROAS, CPA, CPL, CTR, CVR, lead quality), attribution model switcher (`last_touch`, `first_touch`, `linear`), clearly labeled Demo Dataset load/clear, and JSON executive report exports.
- **12-Module React SaaS Dashboard:** Responsive TypeScript + Vite + Tailwind CSS v4 frontend covering Overview, AI Strategist, Research Centre, Content Studio, Campaign Manager, Social Calendar, Lead Management, Analytics, Automation Workflows, Integrations, Agent Activity, and Settings.
- **DevOps & Open-Source Release:** Multi-stage non-root `Dockerfile`, `docker-compose.yml` with PostgreSQL 16, GitHub Actions CI + security scanning workflow, Apache-2.0 `LICENSE`, issue/PR templates, and full documentation.
