# Data Exam Engine

- **Date:** 2026-12-26
- **Domain:** `Data-Engineering`
- **Target Markets:** Global data engineering teams, Analytics consultancies

## Global Signal
Grab grades its analytics agent with an exam written by the analysts who own each topic

## Local Problem & Constraints
Data teams lack systematic, automated checks that verify warehouse tables against business expectations, causing silent data drifts and costly downstream errors.

## Monetization Model
Usage‑based pricing: $99/mo for up to 5 warehouses + $0.10 per 1k exam runs; enterprise tier $399/mo with SLA guarantees and SSO.

## Lean MVP Scope (1–2 Weeks)
- [ ] Connector to major warehouses (Snowflake, BigQuery, Redshift) to define exam specs (source table, filters, expected result).
- [ ] Scheduler that runs exams nightly, compares actual vs expected, and creates tickets in Slack/Email for owners.
- [ ] Owner‑registry UI where analysts claim responsibility for tables and view correctness trends.
- [ ] Dashboard showing pass/fail rates, recent failures, and SLA compliance.

## Recommended Stack
- React + Vite (frontend)
- FastAPI (backend)
- SQLAlchemy + async drivers for warehouse connections
- SQLite for lightweight state
- Slack webhook integration
- Docker Compose for local dev

## Reality Check & Risks
Must handle diverse SQL dialects and ensure exam definitions stay in sync with schema changes; initial onboarding may require analyst time to author exams, so provide template library to lower friction.
