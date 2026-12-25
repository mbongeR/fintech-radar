# CleanBench‑Lite: Human‑in‑the‑Loop Data Cleaning Service

- **Date:** 2026-12-25
- **Domain:** `Data-Engineering`
- **Target Markets:** Global SMBs with ETL pipelines, Marketing analytics teams, E‑commerce product ops

## Global Signal
CleanBench benchmark reveals LLM cleaners still mis‑classify rare valid values, exposing a gap for reliable, low‑cost data‑quality tools.

## Local Problem & Constraints
SMBs and mid‑size data teams spend hours manually fixing spreadsheet errors; existing LLM cleaners are noisy and lack confidence reporting, leading to mistrust.

## Monetization Model
Pay‑as‑you‑go: $0.02 per 1k rows cleaned, with volume discounts; optional $29/mo subscription for unlimited monthly cleaning and API priority.

## Lean MVP Scope (1–2 Weeks)
- [ ] REST API that accepts CSV/JSON payloads and returns suggested fixes with confidence scores.
- [ ] Simple web UI to review, accept, or reject each suggestion (one‑click batch actions).
- [ ] Integration webhook for popular ELT tools (Airbyte, Meltano) to auto‑apply approved fixes.
- [ ] Usage dashboard showing error types, reduction percentages, and cost per 1k rows.

## Recommended Stack
- Python FastAPI backend
- DuckDB for in‑process data handling
- OpenAI gpt‑4o‑mini for cleaning prompts
- Vercel serverless deployment (~$20/mo)
- Tailwind CSS for the UI

## Reality Check & Risks
LLM hallucinations on rare domain‑specific values; need a fallback rule‑based validator and easy human override to maintain data integrity.
