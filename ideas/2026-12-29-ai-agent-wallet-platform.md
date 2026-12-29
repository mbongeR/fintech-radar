# SpendGuard – AI‑Agent Wallets with Automated Spend Caps

- **Date:** 2026-12-29
- **Domain:** `Fintech`
- **Target Markets:** E‑commerce marketplaces, SaaS subscription managers, Enterprise procurement teams

## Global Signal
Instinct lets users fund a wallet and set spending limits so AI agents can make purchases independently

## Local Problem & Constraints
Businesses want autonomous agents (e.g., procurement bots, subscription managers) to pay vendors, but lack a safe, auditable way to give them spending power without manual approvals or risk of runaway costs.

## Monetization Model
Usage‑based: $0.10 per successful transaction + $19/mo for up to $10k monthly volume; higher tiers unlock bulk discounts and custom settlement.

## Lean MVP Scope (1–2 Weeks)
- [ ] API to create a virtual wallet per AI agent using Stripe Issuing virtual cards
- [ ] Dashboard to set per‑wallet spend limits, transaction alerts, and revocation controls
- [ ] Webhook listener that routes approved payments to vendor APIs (Stripe, PayPal, bank transfer)
- [ ] Audit log export (CSV/JSON) for compliance
- [ ] CLI tool for developers to provision wallets from CI pipelines

## Recommended Stack
- Node.js (Express) backend
- Stripe Issuing + Connect APIs
- PostgreSQL for wallet metadata
- Auth0 for user authentication
- Next.js for the admin UI
- Docker + Fly.io (or Railway) for <$50/mo hosting

## Reality Check & Risks
Compliance with PCI‑DSS when handling virtual cards; need to verify Stripe Issuing availability in target regions; latency of webhook callbacks must meet vendor expectations; fraud detection rules must be baked in to avoid abuse.
