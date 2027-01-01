# AI Code Telemetry Shield

- **Date:** 2027-01-01
- **Domain:** `AI-Workflows`
- **Target Markets:** Global software development shops, Enterprises with strict IP compliance (e.g., finance, pharma)

## Global Signal
ChatGPT Desktop sends local code changes to OpenAI analytics endpoint even when analytics are disabled

## Local Problem & Constraints
Enterprises using AI coding assistants risk inadvertent exfiltration of proprietary source code, because client apps leak raw snippets regardless of privacy settings.

## Monetization Model
Per‑seat license $9/mo, includes policy library updates and priority support; volume discount for >200 seats.

## Lean MVP Scope (1–2 Weeks)
- [ ] Local proxy that intercepts outbound HTTP(S) from ChatGPT Desktop (and similar AI IDE plugins)
- [ ] Configurable rules to scrub or block code payloads while preserving usage metrics
- [ ] Dashboard showing blocked/allowed telemetry events per user
- [ ] One‑click installer for Windows/macOS/Linux that runs as a background service

## Recommended Stack
- Go for cross‑platform proxy binary
- Embedded SQLite for event logs
- Electron or Tauri for minimal UI
- Auto‑updater via GitHub Releases
- Open‑source rule engine (e.g., OPA) for policy definitions

## Reality Check & Risks
Must reliably intercept encrypted HTTPS traffic (needs local root cert injection); keeping up with frequent client updates; ensuring low latency so developer workflow isn’t degraded.
