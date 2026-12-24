# WhatsApp‑Driven Analytics Bot for Small Retailers

- **Date:** 2026-12-24
- **Domain:** `SME-Tools`
- **Target Markets:** Zimbabwe, Kenya, Nigeria

## Global Signal
Leverages DuckDB 2.0 Agent Mode’s low‑cost, token‑efficient query engine to run analytics on edge devices.

## Local Problem & Constraints
Informal retailers in Zimbabwe, Kenya and Nigeria cannot afford BI tools; uploading sales spreadsheets via WhatsApp is their only digital habit, yet they lack a way to instantly get insights like trend forecasts or inventory alerts.

## Monetization Model
Subscription tier – $5/month for up to 100 queries, $15/month for unlimited; pay‑as‑you‑go overage at $0.01 per extra query.

## Lean MVP Scope (1–2 Weeks)
- [ ] WhatsApp bot that receives CSV/Excel files (max 5 MB).
- [ ] Spin up a DuckDB WASM instance in a Cloudflare Worker to execute predefined metric queries (sales growth, top SKUs, inventory turnover).
- [ ] Generate a concise text summary and a PNG chart using Chart.js.
- [ ] Send the summary and chart back to the user via WhatsApp.
- [ ] Admin dashboard for retailers to configure which metrics to run.

## Recommended Stack
- Cloudflare Workers (JavaScript) with DuckDB compiled to WebAssembly
- Twilio WhatsApp Business API
- Chart.js + canvas for image rendering
- Cloudflare KV for storing user settings and query logs

## Reality Check & Risks
WhatsApp Business API incurs per‑message costs; file size limits may require fallback to a cheap DigitalOcean MicroVM for larger datasets; need to ensure data privacy and obtain consent for storing sales data; pricing must be resilient to local currency devaluation.
