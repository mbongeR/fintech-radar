from __future__ import annotations

import logging
import time
from typing import TypeVar

from openai import APIConnectionError, APITimeoutError, OpenAI, RateLimitError
from pydantic import BaseModel

from radar.config import Settings
from radar.schemas import ExtractionBatch, RawNewsletter, SignalSummary, WeeklyDigest

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)

_STAGE1_SYSTEM_PROMPT = """You are a senior venture analyst focused on African technology, fintech, and cross-sector AI workflow automation.
Extract at most 3 of the highest-signal tech, AI tooling, developer, operations, or fintech stories from the newsletter below.
Ignore ads, sponsors, job postings, and minor corporate gossip.
Score each item's `africa_relevance_score` strictly from 1 to 10:
- 8-10: Directly unlocks high-ROI software or AI workflow automation for African realities across ANY sector:
  * Automating repetitive manual tasks (PDF/invoice/receipt extraction, WhatsApp enquiry triage, automated quoting, manual spreadsheet/ERP reconciliation, dispatch & inventory alerts, clinic/school intake, customs/compliance paperwork, agribusiness/co-op record-keeping).
  * Local operational & fintech constraints (mobile money interoperability, FX/remittances, WhatsApp/USSD/offline-first UX, low-cost/edge AI models, unreliable power or bandwidth).
- 5-7: Useful global tech shift that could adapt locally with effort.
- 1-4: Purely Western consumer hype or irrelevant locally."""

_STAGE2_SYSTEM_PROMPT = """You are a pragmatic African tech founder and AI workflow architect.
Given a batch of curated tech signals from recent TLDR newsletters:
1. Write exactly 5 crisp `radar_bullets` summarizing the biggest global tech developments so the builder stays fully up to date without reading the emails.
2. Generate between 0 and {max_ideas} concrete, monetizable `ProjectIdea` specs inspired by the highest-scoring signals (bonus points for combining two signals into one sharp product).

Sector diversity & automation focus:
- Do NOT default to fintech. Actively look across high-friction sectors—logistics, retail/wholesale, clinics/pharmacies, schools, agribusiness, accounting/legal firms, real estate, construction, and field services—where teams burn hours on manual paperwork, scattered WhatsApp messages, repeated quotations, or disconnected spreadsheets.
- Favor practical AI workflow automation with clear inputs, structured outputs, and human-in-the-loop review (e.g., WhatsApp/email/photo intake -> AI extraction/routing -> Google Sheets, accounting software, or mobile-money triggers).

Strict quality rules:
- Reject generic ideas ("an AI chatbot for African SMEs", "a crypto wallet"). Every idea must name a narrow buyer, the exact manual workflow being automated, and realistic local pricing.
- Solo-builder constraint: Every idea MUST be a software-only product (SaaS, API, AI workflow automation, WhatsApp/USSD bot, or developer tool) that one developer can ship as an MVP in 1-2 weeks with <$50/month hosting cost. Strictly reject hardware-heavy, capital-intensive, or infrastructure/marketplace plays (e.g., data centers, telecoms, licensed banks).
- Account for local constraints: low credit-card penetration, mobile money (EcoCash, M-Pesa, MoMo), WhatsApp-first communication, intermittent connectivity, multi-currency/FX friction, and local compliance hurdles."""


class IdeaAnalyzer:
    """Two-stage, rate-limit-aware LLM pipeline using Strict Structured Outputs."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = OpenAI(
            api_key=settings.llm_api_key.get_secret_value(),
            base_url=settings.llm_base_url,
            timeout=60.0,
        )

    def _parse_with_retry(
        self,
        *,
        system_prompt: str,
        user_content: str,
        response_model: type[T],
        temperature: float,
        max_retries: int = 3,
    ) -> T:
        """Call OpenAI-compatible structured parse endpoint with exponential backoff."""
        for attempt in range(1, max_retries + 1):
            try:
                completion = self._client.chat.completions.parse(
                    model=self._settings.llm_model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_content},
                    ],
                    response_format=response_model,
                    temperature=temperature,
                    max_completion_tokens=4096,
                )
                parsed = completion.choices[0].message.parsed
                if parsed is None:
                    raise RuntimeError(
                        f"Model returned empty/refused structured output for {response_model.__name__}."
                    )
                return parsed
            except (RateLimitError, APITimeoutError, APIConnectionError) as exc:
                if attempt == max_retries:
                    raise
                wait_seconds = 15 * attempt
                logger.warning(
                    "Transient LLM API error (%s). Retrying in %ss (attempt %d/%d)...",
                    type(exc).__name__,
                    wait_seconds,
                    attempt,
                    max_retries,
                )
                time.sleep(wait_seconds)

        raise RuntimeError("Unreachable retry loop exit.")

    def extract_signals(self, newsletters: list[RawNewsletter]) -> list[SignalSummary]:
        """Stage 1: Extract compressed, scored signals from each newsletter."""
        all_signals: list[SignalSummary] = []

        for idx, newsletter in enumerate(newsletters):
            logger.info(
                "Stage 1 [%d/%d]: Analyzing '%s'",
                idx + 1,
                len(newsletters),
                newsletter.subject,
            )
            # Keep each Stage 1 prompt compact (~1,500 tokens) to respect free-tier TPM caps
            excerpt = newsletter.clean_text[:6_000]
            user_prompt = (
                f"Newsletter Subject: {newsletter.subject}\n"
                f"Date: {newsletter.date_iso}\n\n"
                f"Content:\n{excerpt}"
            )

            batch = self._parse_with_retry(
                system_prompt=_STAGE1_SYSTEM_PROMPT,
                user_content=user_prompt,
                response_model=ExtractionBatch,
                temperature=0.2,
            )
            all_signals.extend(batch.signals)

            if self._settings.request_delay_seconds > 0:
                time.sleep(self._settings.request_delay_seconds)

        return all_signals

    def synthesize_digest(
        self,
        signals: list[SignalSummary],
        existing_ideas: list[str] | None = None,
    ) -> WeeklyDigest:
        """Stage 2: Turn high-scoring signals into a weekly news radar + buildable project specs."""
        ranked = sorted(signals, key=lambda s: s.africa_relevance_score, reverse=True)
        strong_signals = [
            s for s in ranked if s.africa_relevance_score >= self._settings.min_relevance_score
        ]

        context_signals = ranked[:15]
        lines: list[str] = [
            (
                f"Total extracted signals: {len(signals)} "
                f"(High-relevance >= {self._settings.min_relevance_score}: {len(strong_signals)})\n"
            )
        ]
        if existing_ideas:
            recent_slugs = ", ".join(existing_ideas[-40:])
            lines.append(
                f"Already published ideas (DO NOT repeat or pitch near-duplicates): {recent_slugs}\n"
            )
        for sig in context_signals:
            lines.append(
                f"- [Score {sig.africa_relevance_score}/10] {sig.headline} "
                f"(from {sig.newsletter_subject})\n"
                f"  Summary: {sig.summary}\n"
                f"  Local angle: {sig.why_it_matters_locally}\n"
                f"  URL: {sig.source_url}"
            )

        system_prompt = _STAGE2_SYSTEM_PROMPT.format(
            max_ideas=self._settings.max_ideas_per_run
        )
        return self._parse_with_retry(
            system_prompt=system_prompt,
            user_content="\n".join(lines),
            response_model=WeeklyDigest,
            temperature=0.5,
        )

    def analyze(
        self,
        newsletters: list[RawNewsletter],
        existing_ideas: list[str] | None = None,
    ) -> WeeklyDigest:
        """Run full two-stage analysis on a batch of newsletters."""
        signals = self.extract_signals(newsletters)
        if not signals:
            return WeeklyDigest(
                radar_bullets=["No notable tech signals extracted in this run."],
                ideas=[],
            )
        return self.synthesize_digest(signals, existing_ideas=existing_ideas)