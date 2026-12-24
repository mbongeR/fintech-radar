# Multimodal Credit Scoring API for Mobile‑Money Lenders

- **Date:** 2026-12-24
- **Domain:** `Fintech`
- **Target Markets:** Kenya, Nigeria, Ghana, Tanzania

## Global Signal
Combines Cloudflare's Clef‑omni multimodal model (low‑cost AI) with Experian's cash‑flow underwriting data aggregation approach.

## Local Problem & Constraints
Micro‑finance institutions and digital lenders in Kenya, Nigeria and Ghana struggle to assess thin‑file borrowers because they lack cheap AI that can fuse mobile‑money transaction histories with visual ID verification, leading to high rejection rates or risky loans.

## Monetization Model
Tiered API pricing – $0.05 per 1,000 token‑processed multimodal request + $0.02 per verification, with volume discounts; optional monthly subscription for unlimited scoring up to a set cap.

## Lean MVP Scope (1–2 Weeks)
- [ ] REST endpoint that accepts a CSV of mobile‑money transactions and a selfie image (base64).
- [ ] Invoke Clef‑omni to extract behavioural and facial features.
- [ ] Apply a lightweight cash‑flow scoring algorithm inspired by Experian's model.
- [ ] Return a JSON credit‑score with risk band and confidence score.
- [ ] Webhook integration for lenders to receive results in real time.

## Recommended Stack
- Cloudflare Workers (TypeScript) for the API layer
- Clef‑omni API (pay‑as‑you‑go)
- Cloudflare KV for temporary data storage
- Twilio WhatsApp Business API for optional chat‑based query
- Node.js module for scoring logic

## Reality Check & Risks
Requires partnership with mobile‑money aggregators (e.g., M‑Pesa, EcoCash) to obtain transaction feeds under consent; must comply with data‑protection regulations and obtain a credit‑scoring licence from central banks; pricing must hedge against USD‑local FX volatility.
