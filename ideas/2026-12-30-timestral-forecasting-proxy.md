# Timestral Forecasting Proxy

- **Date:** 2026-12-30
- **Domain:** `AI-Workflows`
- **Target Markets:** E‑commerce inventory planners, Logistics & freight operators, SME finance teams

## Global Signal
Mistral introduces Timestral – a CPU‑only multi‑time‑series forecasting model that outperforms larger rivals while staying cheap.

## Local Problem & Constraints
SMEs and logistics teams need accurate, probabilistic forecasts for dozens of correlated demand series but lack ML expertise and cannot afford GPU‑heavy models; existing SaaS forecasts are black‑box and expensive.

## Monetization Model
Pay‑as‑you‑go: $0.001 per forecast request + a $19/mo flat‑rate plan for up to 5k requests, unlimited plan $99/mo.

## Lean MVP Scope (1–2 Weeks)
- [ ] REST API that accepts CSV/JSON of historical series + known future inputs (e.g., production schedule).
- [ ] Wrapper around Mistral Timestral model running on a single CPU‑optimized VM.
- [ ] Return point forecasts with confidence intervals and a simple HTML chart preview.
- [ ] Webhook integration to push forecasts into Airtable, Google Sheets, or a webhook URL.

## Recommended Stack
- FastAPI (Python) + Uvicorn
- Mistral Timestral model (CPU‑only)
- Pydantic for input validation
- Docker on a low‑cost VPS (e.g., Hetzner CX21) <$30/mo
- SQLite for request logging

## Reality Check & Risks
CPU latency must stay under 5 seconds per batch; need robust input validation to avoid malformed series, and provide clear SLA for forecast freshness.
