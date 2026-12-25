# WhatsApp Multi‑Agent Workflow Builder

- **Date:** 2026-12-25
- **Domain:** `AI-Workflows`
- **Target Markets:** Global SMBs using WhatsApp for sales & support, Emerging‑market enterprises with low‑cost mobile workflows

## Global Signal
Meta launches Muse Network – personal AI agents can collaborate across users via WhatsApp; Earendil releases Pi Roam, an open source agentic operating system.

## Local Problem & Constraints
SMBs need to coordinate multi‑person tasks (order approvals, field‑service dispatch, inventory reconciliation) across WhatsApp, but current bots are single‑agent and require custom code for hand‑offs.

## Monetization Model
Tiered SaaS: $19/mo for up to 5 active workflows, $49/mo for unlimited, add $0.02 per WhatsApp message beyond 1k.

## Lean MVP Scope (1–2 Weeks)
- [ ] A web UI to compose a linear workflow of Pi Roam agents (e.g., intake → validation → approval).
- [ ] WhatsApp bridge that routes inbound messages to the first agent and forwards outputs to the next agent or human.
- [ ] Role‑based permission layer mapping WhatsApp contacts to agent identities.
- [ ] Simple billing dashboard with per‑workflow monthly subscription.
- [ ] Deployable on Fly.io or Railway <$50/mo.

## Recommended Stack
- Node.js + Express for API gateway
- Pi Roam SDK (open source) for agent orchestration
- Twilio WhatsApp sandbox for messaging
- PostgreSQL (managed free tier) for workflow definitions
- Docker on Fly.io

## Reality Check & Risks
Ensuring reliable WhatsApp delivery via Twilio, handling agent state persistence, and managing Pi Roam sandbox resource limits for multi‑agent chains.
