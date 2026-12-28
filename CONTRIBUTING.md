# Contributing to OpenMarketing Agent

Thank you for your interest in contributing to **OpenMarketing Agent**! We welcome bug reports, documentation improvements, new AI provider adapters, official third-party integration adapters, tests, and UX enhancements.

## Development Workflow

1. Fork the repository and create a branch from `dev` (or `main` for urgent security fixes):
   ```bash
   git checkout -b feat/your-feature-name
   ```
2. Follow the local setup instructions in [README.md](README.md).
3. Keep changes modular, typed, and well-tested:
   - Backend: add or update tests in `backend/tests/` and run `pytest -v` + `ruff check app tests`.
   - Frontend: run `npm run typecheck` and `npm run build` in `frontend/`.
4. Commit using clear, descriptive messages (Conventional Commits style: `feat:`, `fix:`, `docs:`, `security:`, `test:`).
5. Open a Pull Request targeting `dev` (or `main` when instructed) using the PR template.

## Engineering & Safety Standards

- **No fake live integrations:** Never simulate success when an adapter is in `live` mode without valid official API credentials.
- **Official APIs only:** Do not submit scrapers that bypass access controls or collect unauthorized personal data.
- **Governance first:** Any feature capable of spending money, modifying budgets, publishing externally, or sending bulk messages must respect workspace approval policies, spend caps, audit logging, and the Emergency Stop kill-switch.
- **Prompt-injection safety:** Always sanitize and isolate untrusted external documents before passing them into AI provider prompts.
- **No secrets in git:** Never commit `.env` files, API keys, OAuth tokens, or personal customer data.
