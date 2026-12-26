# Gemini Mini Provisioner & Policy Hub

- **Date:** 2026-12-26
- **Domain:** `AI-Workflows`
- **Target Markets:** Global mid‑size enterprises, Data‑centric SaaS teams

## Global Signal
Google launches its Gemini Agent for Workspace with support for Anthropic, OpenAI, and new 'Minis' for individual employees

## Local Problem & Constraints
Enterprises struggle to centrally provision, monitor, and enforce usage policies for per‑user LLM agents across multiple model providers, leading to uncontrolled costs and compliance gaps.

## Monetization Model
Tiered SaaS: $199/mo for up to 50 users with token‑budget controls + $0.02 per 1k LLM tokens processed; add $49/mo add‑on for custom webhook plugins.

## Lean MVP Scope (1–2 Weeks)
- [ ] Admin portal to onboard users, assign a specific Gemini/Claude/OpenAI mini per user, and set token‑budget limits.
- [ ] Plugin system for custom workflow actions (e.g., document summarisation, invoice extraction) via simple webhook definitions.
- [ ] Real‑time usage dashboard with per‑user token consumption, cost alerts, and policy‑based throttling.
- [ ] Audit log export to a cheap DuckDB/SQLite store for compliance reporting.

## Recommended Stack
- Next.js (frontend)
- FastAPI (backend API)
- PostgreSQL (metadata)
- DuckDB (audit log store)
- Stripe for usage‑based billing
- Docker for easy deployment

## Reality Check & Risks
Need to handle multi‑provider auth (Google, Azure, OpenAI) and ensure token‑budget enforcement works across concurrent API calls; compliance audits may require data residency options for EU customers.
