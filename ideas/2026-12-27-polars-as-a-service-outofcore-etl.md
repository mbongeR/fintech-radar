# Polars‑as‑a‑Service: Out‑of‑Core ETL for Lean Startups

- **Date:** 2026-12-27
- **Domain:** `Data-Engineering`
- **Target Markets:** Bootstrapped SaaS founders, Early‑stage data teams, Developer‑first B2B products

## Global Signal
Polars 2.2 adds out‑of‑core joins, SQL‑native Iceberg ops, and disk‑spilling for single‑node analytical workloads.

## Local Problem & Constraints
Early‑stage startups need to run heavy CSV/Excel or WhatsApp‑export pipelines without provisioning a data warehouse; existing cloud ETL tools are too pricey and force data movement.

## Monetization Model
Pay‑per‑run: $0.05 per million rows processed + $0.01 per GB of temporary disk usage; volume discount tiers up to $199/mo for unlimited runs.

## Lean MVP Scope (1–2 Weeks)
- [ ] Hosted Polars endpoint with file upload (CSV/Excel/JSON) and optional WhatsApp export ingestion.
- [ ] Support for Iceberg table writes with versioned snapshots.
- [ ] Out‑of‑core join UI that automatically spills to disk and shows cost‑aware alerts.
- [ ] One‑click job scheduling & webhook callback on completion.
- [ ] Basic usage dashboard with query runtime and storage cost estimates.

## Recommended Stack
- Python FastAPI
- Polars 2.2
- DuckDB for local catalog & Iceberg support
- Docker + Fly.io (free tier) for hosting
- Stripe for per‑run billing

## Reality Check & Risks
Ensuring reliable disk‑spilling on low‑cost Fly.io VMs; handling schema drift in user‑uploaded files; providing secure multi‑tenant isolation for uploaded data.
