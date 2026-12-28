# Architecture Overview — OpenMarketing Agent

## High-Level Design

OpenMarketing Agent separates concerns into five modular layers so contributors can add new AI models, specialized agents, or marketing platform integrations without touching core governance logic.

```
┌──────────────────────────────────────────────────────────────┐
│            React 19 + TypeScript + Tailwind v4 SPA           │
│   (12 SaaS Views · Native <dialog> Modals · Recharts UI)     │
└───────────────────────────────┬──────────────────────────────┘
                                │ HTTPS / REST JSON (JWT Bearer)
┌───────────────────────────────▼──────────────────────────────┐
│                  FastAPI Application Layer                   │
│  Rate Limiter · Security Headers · RBAC · Audit Middleware   │
└───────┬───────────────────────┬──────────────────────┬───────┘
        │                       │                      │
┌───────▼────────┐   ┌──────────▼──────────┐   ┌───────▼───────┐
│  AI Router     │   │  8 Agents + 11-Step │   │ Integration   │
│  - Anthropic   │   │  Orchestrator       │   │ Adapters (7)  │
│  - OpenAI-comp │   │  - Approval Gates   │   │ - Simulated   │
│  - Local LLM   │   │  - Spend Limits     │   │ - Live OAuth  │
│  - Simulated   │   │  - Emergency Stop   │   │ - Fernet Enc  │
└────────────────┘   └──────────┬──────────┘   └───────────────┘
                                │
                 ┌──────────────▼──────────────┐
                 │  SQLAlchemy 2.0 ORM Layer   │
                 │  SQLite (dev) / Postgres    │
                 └─────────────────────────────┘
```

## Key Architectural Decisions

1. **FastAPI + SQLAlchemy 2.0 + Pydantic v2:** Provides automatic OpenAPI documentation, strict request validation, and clean portability between zero-setup SQLite for local development and PostgreSQL 16 for production.
2. **Direct `bcrypt` + `PyJWT` + `cryptography.Fernet`:** Avoids deprecated wrapper libraries and ensures modern password hashing, signed stateless JWT auth, and authenticated encryption at rest for OAuth tokens and API keys.
3. **Provider-Independent AI Router:** Agents never import vendor SDKs directly. Every agent requests structured JSON through `AIRouter`, allowing teams to switch between Anthropic, OpenAI-compatible endpoints, local Ollama models, or the zero-cost Simulated AI Engine.
4. **Prompt-Injection Isolation:** External text (`external_notes`) passes through `sanitize_untrusted_input()` and is enclosed in `<untrusted_content>` fences with explicit system-level instructions to treat it strictly as passive data.
5. **Governance-First Orchestration:** High-impact actions (`ad_spend`, `budget_change`, `external_publish`, `bulk_comms`) create `ApprovalRequest` records and pause autonomous execution at Step 6 until a `manager` or `admin` explicitly approves them.
6. **Honest Data & Integration Separation:** Every demonstration record carries `is_demo=True`, and integration adapters never fake live API responses when official credentials are absent.
