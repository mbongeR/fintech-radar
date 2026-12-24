# USSD Transaction Risk Scoring API for Micro‑Lenders

- **Date:** 2026-12-24
- **Domain:** `Payments-FX`
- **Target Markets:** Nigeria, Ghana, Kenya, South Africa

## Global Signal
Open d1: Edge decision models for text, vision, and audio

## Local Problem & Constraints
Micro‑lenders and mobile‑money aggregators in Africa face high fraud rates on USSD payments, but existing risk‑scoring services are expensive cloud solutions that require constant connectivity and large compute budgets.

## Monetization Model
Pay‑as‑you‑go – $0.001 per scored transaction, with volume discount to $0.0005 after 100k checks per month.

## Lean MVP Scope (1–2 Weeks)
- [ ] FastAPI endpoint that accepts transaction JSON (amount, phone, merchant, timestamp).
- [ ] Load the d1‑OMNI‑600M model locally (≈2 GB RAM) to output a 0‑1 risk score.
- [ ] Redis cache for recent phone numbers to speed up repeat checks.
- [ ] Demo integration with Africa’s Talking USSD gateway: receive USSD request, call scoring API, return “Approved” or “Blocked”.
- [ ] Minimal admin UI to view recent scores, adjust risk threshold, and export logs.

## Recommended Stack
- Python 3.11
- FastAPI
- HuggingFace Transformers
- d1‑OMNI‑600M model
- Redis
- Docker
- Fly.io or DigitalOcean droplet (2 GB RAM) 

## Reality Check & Risks
Running a 600M‑parameter model on a $10‑month VPS is tight but feasible; must verify model licensing permits commercial use; USSD gateway integration may require partnership with Africa’s Talking or similar provider; risk scores must be presented as advisory to avoid regulatory classification as a credit decision tool.
