# Instant DB‑Branch Sandbox Service

- **Date:** 2026-12-28
- **Domain:** `Data-Engineering`
- **Target Markets:** Global SaaS startups, CI/CD pipeline providers, AI‑agent developers

## Global Signal
db-branch: instant isolated copies of MySQL/PostgreSQL for testing

## Local Problem & Constraints
Developers and AI‑generated query tools need safe, disposable copies of production databases for schema migrations, LLM‑generated query validation, and CI testing, but provisioning full clones is slow and costly.

## Monetization Model
Pay‑as‑you‑go usage: $0.01 per branch‑hour + $0.001 per GB of storage; volume discount for >10 k branch‑hours/mo.

## Lean MVP Scope (1–2 Weeks)
- [ ] Managed service that integrates with existing MySQL/PostgreSQL clusters and creates instant branch copies using copy‑on‑write storage.
- [ ] CLI and GitHub Action that spins up a branch DB, runs tests, and auto‑destroys after CI run.
- [ ] Dashboard to list active branches, set TTL, and view resource usage.
- [ ] Simple billing per‑branch‑hour (e.g., $0.01 per branch‑hour).
- [ ] Webhook integration to notify CI pipelines on branch ready/failure.

## Recommended Stack
- Go for the core branch engine (leveraging db-branch code)
- PostgreSQL/MySQL native storage
- Docker Compose for local dev
- Supabase Auth for user management
- Vercel or Fly.io for API layer (under $50/mo)

## Reality Check & Risks
Requires access to customers’ storage backends (must support copy‑on‑write); ensuring data isolation and automatic cleanup to avoid orphaned branches; compliance with data residency for regulated customers.
