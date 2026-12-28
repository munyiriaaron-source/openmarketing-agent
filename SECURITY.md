# Security Policy

## Security Architecture Built Into OpenMarketing Agent
- **Password Storage:** Salted `bcrypt` hashing (cost factor 12). Plaintext passwords are never logged or stored.
- **API Authentication & RBAC:** Signed HS256 JWT bearer tokens with four roles (`admin`, `manager`, `analyst`, `viewer`).
- **OAuth & API Credential Encryption:** Stored integration credentials are encrypted at rest using Fernet authenticated symmetric encryption derived from `APP_ENCRYPTION_KEY` and returned to API clients in masked form only.
- **Prompt Injection Defense:** External notes and untrusted text passed to AI agents are scanned and sanitized (`sanitize_untrusted_input`) and wrapped in strict `<untrusted_content>` boundaries.
- **Autonomous Safety Guardrails:** Mandatory approval gates (spend, budget changes, external publishing, bulk communications), daily/monthly spending caps, sliding-window rate limiting, HTTP security headers, immutable audit logging, and an instant **Emergency Stop** kill-switch.

## Reporting a Vulnerability
Please **do not** open a public GitHub issue for suspected security vulnerabilities.

Instead, report vulnerabilities privately via GitHub Security Advisories on this repository (Security → Advisories → Report a vulnerability), including:
1. A clear description of the vulnerability and affected files/endpoints.
2. Reproduction steps or proof of concept.
3. Suggested mitigation if known.

We aim to acknowledge reports within 72 hours and coordinate a responsible disclosure timeline.
