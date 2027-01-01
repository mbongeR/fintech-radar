# Legacy Crypto Audit CI/CD Plugin

- **Date:** 2027-01-01
- **Domain:** `Data-Engineering`
- **Target Markets:** Global SaaS & Fintech engineering teams, Mid‑size security consultancies

## Global Signal
NSA confirms weaknesses in ECC, DSA, and Diffie‑Hellman cryptography

## Local Problem & Constraints
Enterprises still ship services and binaries that embed deprecated public‑key algorithms; existing security scans miss these legacy usages, exposing them to imminent post‑quantum attacks.

## Monetization Model
Tiered SaaS: Free tier scans up to 5 repos, Pro $49/mo per 50 repos, Enterprise $299/mo with SSO, on‑prem Docker image, and priority support.

## Lean MVP Scope (1–2 Weeks)
- [ ] CLI that scans codebases, Dockerfiles, and Terraform configs for vulnerable algorithms
- [ ] Auto‑generated migration suggestions to modern curves (e.g., X25519, post‑quantum Kyber) or RSA ≥4096
- [ ] GitHub Actions/GitLab CI integration with fail‑on‑detect policy
- [ ] Simple dashboard showing findings per repo and remediation status

## Recommended Stack
- Python + FastAPI for API layer
- Open‑source crypto‑analysis lib (cryptography, pyca/cryptography)
- GitHub Actions for CI integration
- SQLite (or tiny Postgres) for per‑org findings
- Docker for easy deployment

## Reality Check & Risks
Accurate detection across diverse build systems; need to keep migration mappings up‑to‑date as post‑quantum standards evolve; compliance auditors may demand audit‑ready reports, which must be generated automatically.
