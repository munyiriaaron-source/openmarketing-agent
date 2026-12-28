# REST API Reference — OpenMarketing Agent

All endpoints (except `/health`, `/api/v1/auth/login`, and `/api/v1/auth/register`) require an `Authorization: Bearer <token>` header. Interactive OpenAPI Swagger docs are served live at `/docs`.

## Authentication & RBAC
- `POST /api/v1/auth/register` — Register a new user account and receive a JWT access token.
- `POST /api/v1/auth/login` — Authenticate with email and password.
- `GET /api/v1/auth/me` — Return the authenticated user profile and role.
- `GET /api/v1/auth/users` *(admin)* — List workspace users.
- `PATCH /api/v1/auth/users/{user_id}` *(admin)* — Update user role (`admin`, `manager`, `analyst`, `viewer`) or active status.

## Marketing Operations
- `GET /api/v1/overview` — Workspace summary KPIs, counts, emergency stop status, and recent agent tasks.
- `GET /api/v1/strategies` / `POST /api/v1/strategies/generate` — List or generate marketing strategies (Agent A).
- `GET /api/v1/research` / `POST /api/v1/research/generate` — List or run market/competitor/audience/keyword research (Agent B).
- `GET /api/v1/content` / `POST /api/v1/content/generate` / `PATCH /api/v1/content/{id}` — Content Studio CRUD & AI generation (Agent C).
- `GET /api/v1/campaigns` / `POST /api/v1/campaigns` / `PATCH /api/v1/campaigns/{id}/budget` — Campaign Manager with spend caps & approval gates (Agent D).
- `GET /api/v1/calendar` / `POST /api/v1/calendar` / `POST /api/v1/calendar/{id}/publish` — Social Media Calendar & approval-gated publishing (Agent E).
- `GET /api/v1/leads` / `POST /api/v1/leads` / `POST /api/v1/leads/{id}/qualify` / `PATCH /api/v1/leads/{id}` — Authorized lead capture and AI qualification (Agent F).
- `GET /api/v1/email-sequences` / `POST /api/v1/email-sequences` — Bulk email automation with approval gate.

## Autonomous Agents, Workflows & Governance
- `GET /api/v1/agents/catalog` — List all 8 agents and AI provider configuration status.
- `GET /api/v1/agents/tasks` / `POST /api/v1/agents/run` / `POST /api/v1/agents/tasks/{id}/retry` — Persistent agent task execution & retry.
- `GET /api/v1/workflows` / `POST /api/v1/workflows/launch` / `POST /api/v1/workflows/{id}/stop` — 11-step Autonomous Execution Engine.
- `GET /api/v1/approvals` / `POST /api/v1/approvals/{id}/decide` — Approval Governance Queue (approve triggers downstream execution).
- `GET /api/v1/integrations` / `PUT /api/v1/integrations/{provider}` / `POST /api/v1/integrations/{provider}/test` / `POST /api/v1/integrations/{provider}/sync` — Modular adapters & encrypted credential configuration.
- `GET /api/v1/analytics/overview` / `POST /api/v1/analytics/optimize` / `POST /api/v1/analytics/report` — Attribution analytics (`last_touch`, `first_touch`, `linear`), Agent H optimisations, and automated executive reports.
- `GET /api/v1/settings` / `PUT /api/v1/settings` / `POST /api/v1/settings/emergency-stop` — Spend limits, approval policies, and Emergency Stop kill-switch.
- `POST /api/v1/settings/demo-data/load` / `POST /api/v1/settings/demo-data/clear` — Manage clearly labeled demonstration dataset.
- `GET /api/v1/audit-logs` — Immutable security and autonomous action audit trail.
