# AI‑Generated Data Source Connectors

- **Date:** 2026-12-27
- **Domain:** `Data-Engineering`
- **Target Markets:** Growth‑stage SaaS startups, Consultancies building one‑off data pipelines

## Global Signal
AI agents now autonomously build and run DLT pipelines, and the connector market has ballooned to ~28 k custom sources.

## Local Problem & Constraints
Data teams spend weeks writing custom adapters for ad‑hoc CSV, Excel, WhatsApp chat exports or niche JSON APIs; existing catalogues cover only a fraction, leading to brittle pipelines and schema‑drift failures.

## Monetization Model
Pay‑per‑run pricing plus a 10 % revenue share for community contributors; optional monthly “Pro” plan $49/mo for unlimited private connectors and priority support.

## Lean MVP Scope (1–2 Weeks)
- [ ] CLI tool that takes a sample file (CSV/Excel/JSON) and generates a DuckDB‑compatible connector script using an LLM (e.g., Inkling 2 Mini)
- [ ] Auto‑generated schema‑drift detection logic that emits alerts on column changes
- [ ] Simple HTTP endpoint to register the generated connector with a central marketplace
- [ ] Usage‑based billing per connector execution (e.g., $0.001 per 1 k rows processed)
- [ ] Web UI to browse, rate, and purchase community‑shared connectors

## Recommended Stack
- Python (CLI & connector generation)
- FastAPI for marketplace API
- DuckDB for in‑process querying
- Inkling 2 Mini (or Gemini 4 Neon) for LLM code generation
- Supabase (PostgreSQL + Auth) for storage & auth
- Render or Fly.io (≈ $15/mo) for hosting

## Reality Check & Risks
LLM‑generated code must be sandboxed; need robust validation to avoid malicious queries; handling diverse file encodings and large files may require streaming support; community moderation needed to maintain connector quality.
