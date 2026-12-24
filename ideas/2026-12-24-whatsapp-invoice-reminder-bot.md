# WhatsApp & USSD Invoice Reminder Bot for Informal SMEs

- **Date:** 2026-12-24
- **Domain:** `Fintech`
- **Target Markets:** Kenya, Nigeria, Uganda, Tanzania

## Global Signal
Claude Haiku 5.5 launches as fast, low‑cost LLM

## Local Problem & Constraints
Informal retailers in Kenya, Nigeria and surrounding markets still chase payments manually via phone calls or in‑person visits; they rely on mobile‑money receipts and lack credit‑card infrastructure, causing cash‑flow gaps and high collection costs.

## Monetization Model
Tiered subscription – $3 per month for up to 100 automated reminders, $0.02 per extra reminder; optional per‑transaction fee for mobile‑money integration.

## Lean MVP Scope (1–2 Weeks)
- [ ] WhatsApp Business (or USSD fallback) endpoint to receive invoice text or PDF.
- [ ] Lightweight OCR (Tesseract) + regex to extract amount and due date.
- [ ] Generate polite reminder messages via Claude Haiku 5.5 and send through WhatsApp/USSD.
- [ ] Webhook listener for M‑Pay (Safaricom) payment confirmations to auto‑close invoices.
- [ ] Simple web dashboard for SMEs to view pending reminders and payment status.

## Recommended Stack
- Node.js
- Express
- Twilio WhatsApp API
- Anthropic Claude Haiku 5.5
- Tesseract OCR
- MongoDB (free tier)
- Safaricom M‑Pay API
- Docker

## Reality Check & Risks
WhatsApp Business API requires approval (can start with Twilio sandbox); M‑Pay integration needs a partner agreement; must comply with Kenya Data Protection Act and local consumer‑protection rules; low‑bandwidth users need fallback to USSD which adds extra gateway cost.
