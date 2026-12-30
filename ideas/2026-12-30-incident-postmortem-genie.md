# Incident Postmortem Genie – Low‑Cost LLM Incident Summarizer

- **Date:** 2026-12-30
- **Domain:** `AI-Workflows`
- **Target Markets:** DevOps teams at Series‑A/B SaaS companies, Managed service providers

## Global Signal
Datadog Scout 1.0 low‑cost LLM for production incident investigation

## Local Problem & Constraints
Ops teams spend hours manually stitching logs, metrics, and alerts into post‑mortems; existing AI assistants are expensive or require heavy model hosting, limiting adoption for SMBs.

## Monetization Model
Usage‑based: $0.02 per generated incident report up to 500 reports/mo free; $49/mo for up to 2k reports, $199/mo for unlimited with priority support.

## Lean MVP Scope (1–2 Weeks)
- [ ] Connector to ingest logs/metrics from Prometheus, Loki, or CloudWatch via webhook
- [ ] Fine‑tuned lightweight LLM (open‑source MiniMax Flash or similar) to generate root‑cause hypotheses
- [ ] One‑click export of markdown post‑mortem with timeline, impact, and remediation steps
- [ ] Confidence scoring and flagging of uncertain statements for human review
- [ ] Basic dashboard to view recent incidents and edit generated reports

## Recommended Stack
- FastAPI backend hosting a MiniMax Flash model via vLLM
- SQLite for incident metadata (or cheap managed Postgres)
- React + Chakra UI for the dashboard
- Docker Compose on Fly.io (or Render) keeping monthly cost < $50
- GitHub Actions for CI/CD

## Reality Check & Risks
Maintaining model performance on diverse log formats; ensuring data privacy when ingesting proprietary logs; handling large log volumes within cheap compute limits.
