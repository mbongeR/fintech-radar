# AI‑Terraform OPA Gatekeeper

- **Date:** 2026-12-24
- **Domain:** `Infra-DevTools`
- **Target Markets:** Mid-size cloud‑first companies, DevOps teams using AI code assistants

## Global Signal
Spacelift Integrates with Cursor Origin to Enforce OPA Policies on AI‑Generated Terraform

## Local Problem & Constraints
Enterprises adopting AI-generated IaC lack an automated safety net, risking policy violations and insecure resources before human review.

## Monetization Model
Usage‑based pricing: $0.005 per checked Terraform plan, with a free tier of 100 plans/month.

## Lean MVP Scope (1–2 Weeks)
- [ ] Webhook endpoint that receives Terraform plan JSON from CI/CD or AI tool
- [ ] Runs user‑defined OPA policies against the plan
- [ ] Returns pass/fail with detailed violation report
- [ ] Simple UI to author and version OPA policies per organization
- [ ] Audit log export to Slack or email

## Recommended Stack
- Python FastAPI service
- OPA binary via subprocess
- SQLite for policy storage
- Docker for isolated execution
- Heroku or Fly.io for cheap hosting

## Reality Check & Risks
Need to convince AI code generators (e.g., Cursor, GitHub Copilot) to call the webhook; policy authoring UI must be intuitive for non-OPA experts.
