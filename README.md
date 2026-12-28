# OpenMarketing Agent

An open-source, self-hostable **Autonomous AI Marketing Operating System** built with Python (FastAPI), React (TypeScript + Tailwind CSS), SQLite/PostgreSQL, and a provider-independent multi-agent architecture.

OpenMarketing Agent helps individuals, marketing agencies, and businesses coordinate strategy, research, content creation, campaign planning, social calendars, lead qualification, email automation, multi-touch attribution analytics, and human-approved autonomous execution — **with strict spend caps, approval gates, audit logs, and an emergency stop kill-switch built in by default.**

---

## Key Capabilities

### 8 Specialised Autonomous AI Agents
| Code | Agent | Responsibility |
| :--- | :--- | :--- |
| **Agent A** | Marketing Strategist | Analyses objectives, target markets, competitors, channel budget splits, and KPI targets. |
| **Agent B** | Research Analyst | Conducts market, competitor, audience, and keyword research from permitted inputs with prompt-injection sanitization. |
| **Agent C** | Content Creator | Produces social posts, ad headlines/copy, landing pages, email sequences, SEO blog outlines, and video scripts. |
| **Agent D** | Campaign Manager | Builds multi-channel campaign plans, ad-set structures, targeting, and spend-limit checks. |
| **Agent E** | Social Media Manager | Organises publishing calendars and enforces external publishing approvals. |
| **Agent F** | Lead Generation Agent | Captures authorized leads with consent flags, scores qualification (0–100), and classifies Hot/Warm/Cold tiers. |
| **Agent G** | Analytics Agent | Computes ROAS, CPA, CPL, CTR, conversion rates, lead quality, and executive reports. |
| **Agent H** | Optimisation Agent | Evaluates recorded channel performance and proposes prioritized budget and creative improvements. |

### Governance-First 11-Step Autonomous Execution Loop
1. Receive marketing objective
2. Analyse objective (Agent B)
3. Develop strategy (Agent A)
4. Create campaign assets (Agent C)
5. Generate execution plan & social schedule (Agents D & E)
6. **Pause for explicit human approval** (ad spend, budget changes, external publishing, bulk communications)
7. Execute permitted actions via integration adapters
8. Monitor results & sync telemetry
9. Evaluate performance (Agent G)
10. Recommend improvements (Agent H)
11. Generate executive performance report

### 7 Modular Integration Adapters (Honest Simulated + Live Modes)
- Meta Marketing API
- Google Ads API
- Google Analytics 4 (GA4)
- Google Search Console (GSC)
- Approved Social Publishing APIs
- Email Service Provider (ESP)
- CRM Platform

All adapters default to **Simulated Sandbox Mode** so you can install, run, and test every workflow locally with **zero paid API keys**. Switching an adapter to **Live Mode** without official credentials transparently reports `unconfigured` and blocks execution rather than faking results.

### Provider-Independent AI Engine
- **Simulated Offline Engine** (default when no keys are configured — free, deterministic, clearly labeled)
- **Anthropic Messages API** (`ANTHROPIC_API_KEY`)
- **OpenAI-Compatible API** (`OPENAI_API_KEY`, `OPENAI_BASE_URL` — supports OpenAI, OpenRouter, Together, vLLM)
- **Local LLM Adapter** (`LOCAL_LLM_BASE_URL` — Ollama / LM Studio)

---

## Beginner-Friendly Quick Start (Local Development)

### Prerequisites
- Python 3.12+
- Node.js 20+ (Node 22 recommended)
- Git

### 1. Clone and configure environment
```bash
git clone https://github.com/munyiriaaron-source/openmarketing-agent.git
cd openmarketing-agent
cp .env.example .env
```
*(No API keys are required to run locally — the built-in SQLite database, Simulated AI Engine, and Simulated Integrations work out of the box.)*

### 2. Start the Backend (FastAPI)
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
- Interactive OpenAPI documentation: `http://localhost:8000/docs`
- Health endpoint: `http://localhost:8000/health`

### 3. Start the Frontend (React + Vite)
Open a second terminal:
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser.

### 4. Sign In (Local Development Bootstrap Account)
- **Email:** `admin@openmarketing.dev`
- **Password:** `ChangeMe123!`

*(Change `BOOTSTRAP_ADMIN_PASSWORD`, `SECRET_KEY`, and `APP_ENCRYPTION_KEY` in `.env` before any shared or production deployment.)*

---

## Production Quick Start with Docker Compose (PostgreSQL)

```bash
cp .env.example .env
# Edit .env to set strong random SECRET_KEY, APP_ENCRYPTION_KEY, and POSTGRES_PASSWORD
docker compose up --build -d
```
The production stack runs PostgreSQL 16 + a non-root multi-stage container serving both the FastAPI REST API and compiled React dashboard on port `8000`.

---

## Running Automated Tests & Linting

```bash
# Backend tests & lint
cd backend
.venv/bin/pytest -v
.venv/bin/ruff check app tests

# Frontend typecheck & production build
cd frontend
npm run typecheck
npm run build
```

---

## Free Local Features vs. External Credentials

| Capability | Works Free Locally? | Optional External Credentials |
| :--- | :--- | :--- |
| Full 12-module SaaS dashboard, Auth & RBAC | Yes | None |
| 8 AI Agents + 11-step Autonomous Loop | Yes (Simulated AI or local Ollama) | `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` |
| Approval Queue, Spend Caps, Emergency Stop, Audit Logs | Yes | None |
| Attribution Analytics & Automated Reports | Yes (recorded + labeled demo data) | Live GA4 / GSC / Ad API tokens |
| Meta Ads, Google Ads, Social, Email, CRM Adapters | Yes (Simulated Sandbox Mode) | Official OAuth 2.0 / API keys |

---

## Documentation
- [Architecture Overview](docs/ARCHITECTURE.md)
- [REST API Reference](docs/API.md)
- [Contributing Guidelines](CONTRIBUTING.md)
- [Security Policy](SECURITY.md)
- [Roadmap](ROADMAP.md)
- [Changelog](CHANGELOG.md)

## License
Licensed under the **Apache License 2.0** — see [LICENSE](LICENSE).
