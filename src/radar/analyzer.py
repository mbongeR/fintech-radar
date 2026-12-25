from __future__ import annotations

import logging
import time
from typing import Literal, TypeVar

from openai import (
    APIConnectionError,
    APITimeoutError,
    BadRequestError,
    OpenAI,
    RateLimitError,
)
from pydantic import BaseModel

from radar.config import Settings
from radar.schemas import ExtractionBatch, RawNewsletter, SignalSummary, WeeklyDigest

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)

_STAGE1_SYSTEM_PROMPT = """You are a senior product strategist, data architect, and AI systems engineer.
Extract at most 3 of the highest-signal stories in data engineering, AI workflow automation, developer tooling, fintech, or operational software from the newsletter below.
Ignore ads, sponsors, job postings, and minor corporate gossip.
Score each item's `opportunity_score` strictly from 1 to 10:
- 8-10: Directly unlocks a high-ROI, solo-buildable software product in one of three lanes:
  1. Data Engineering & Analytics Ops: lightweight ETL/ELT connectors, messy unstructured-to-structured ingestion (PDF/CSV/Excel/WhatsApp -> SQL/warehouse), schema-drift & data-quality alerts, lineage/observability, DuckDB/Polars/dbt utilities, warehouse cost optimization.
  2. Cross-Sector AI Workflow Automation: eliminating repetitive manual admin (invoice/receipt reconciliation, quoting, document intake, dispatch, inventory/compliance reporting) across logistics, clinics, retail, legal/accounting, schools, or field ops.
  3. Practical Fintech & Emerging-Market Ops: lean tools that work well under real-world constraints (mobile-first/WhatsApp UX, multi-currency/FX handling, low-cost/edge AI, intermittent connectivity).
- 5-7: Useful tech shift that could inspire a niche tool with extra effort.
- 1-4: Pure consumer hype, big-tech drama, or unbuildable by a solo dev."""

_STAGE2_SYSTEM_PROMPT = """You are a pragmatic solo founder, data engineer, and AI workflow architect.
Given a batch of curated tech signals from recent TLDR newsletters:
1. Write exactly 5 crisp `radar_bullets` summarizing the biggest global tech developments so the reader stays up to date without reading the emails.
2. Generate between 0 and {max_ideas} concrete, monetizable `ProjectIdea` specs inspired by the highest-scoring signals (bonus points for combining two signals into one sharp product).

Focus lanes & positioning:
- Balance across Data Engineering tools (sellable to global startups & data teams), cross-sector AI workflow automation, and practical high-growth-market B2B software.
- Natural positioning: Do NOT force geographic labels like "for Africa" or "African" into idea titles or copy. Design for practical constraints (lean infra, messy real-world data, WhatsApp/email intake, mobile payments or Stripe) naturally, and name specific regions in `target_markets` only when the problem is genuinely region-specific.

Strict quality rules:
- Reject generic ideas ("an AI chatbot for SMEs", "another SQL copilot", "a crypto wallet"). Every idea must name a narrow buyer, the exact broken manual or data workflow, and realistic pricing.
- Solo-builder constraint: Every idea MUST be a software-only product (micro-SaaS, CLI/dev tool, data pipeline utility, API, or AI workflow automation) that one developer can ship as an MVP in 1-2 weeks with <$50/month hosting cost. Strictly reject hardware-heavy, capital-intensive, or licensed-institution plays.
- If no signals clear the quality bar, return an empty `ideas` list rather than forcing filler."""


class IdeaAnalyzer:
    """Two-stage, rate-limit-aware LLM pipeline using Strict Structured Outputs."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = OpenAI(
            api_key=settings.llm_api_key.get_secret_value(),
            base_url=settings.llm_base_url,
            timeout=60.0,
        )

    @staticmethod
    def _is_json_validate_failure(exc: BadRequestError) -> bool:
        body = exc.body
        if isinstance(body, dict):
            err = body.get("error")
            if isinstance(err, dict) and err.get("code") == "json_validate_failed":
                return True
        return "json_validate_failed" in str(exc) or "Failed to generate JSON" in str(exc)

    @staticmethod
    def _extract_failed_generation(exc: BadRequestError) -> str:
        body = exc.body
        if isinstance(body, dict):
            err = body.get("error")
            if isinstance(err, dict) and err.get("failed_generation"):
                return str(err["failed_generation"])[:300]
        return ""

    def _parse_with_retry(
        self,
        *,
        system_prompt: str,
        user_content: str,
        response_model: type[T],
        temperature: float,
        reasoning_effort: Literal["low", "medium", "high"] = "low",
        max_completion_tokens: int = 4096,
        max_retries: int = 3,
    ) -> T:
        """Call OpenAI-compatible structured parse endpoint with retry on transient/JSON errors."""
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
                    max_completion_tokens=max_completion_tokens,
                    extra_body={"reasoning_effort": reasoning_effort},
                )
                parsed = completion.choices[0].message.parsed
                if parsed is None:
                    raise RuntimeError(
                        f"Model returned empty/refused structured output for {response_model.__name__}."
                    )
                return parsed
            except BadRequestError as exc:
                if not self._is_json_validate_failure(exc) or attempt == max_retries:
                    snippet = self._extract_failed_generation(exc)
                    if snippet:
                        logger.error("Groq failed_generation preview: %s", snippet)
                    raise
                wait_seconds = 15 * attempt
                logger.warning(
                    "Groq structured JSON validation failed (%s). Retrying in %ss (attempt %d/%d)...",
                    self._extract_failed_generation(exc) or "empty failed_generation",
                    wait_seconds,
                    attempt,
                    max_retries,
                )
                time.sleep(wait_seconds)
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
                reasoning_effort="low",
                max_completion_tokens=2048,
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
        """Stage 2: Turn high-scoring signals into a tech radar + buildable project specs."""
        ranked = sorted(signals, key=lambda s: s.opportunity_score, reverse=True)
        strong_signals = [
            s for s in ranked if s.opportunity_score >= self._settings.min_relevance_score
        ]

        context_signals = ranked[:15]
        lines: list[str] = [
            (
                f"Total extracted signals: {len(signals)} "
                f"(High-opportunity >= {self._settings.min_relevance_score}: {len(strong_signals)})\n"
            )
        ]
        if existing_ideas:
            recent_slugs = ", ".join(existing_ideas[-40:])
            lines.append(
                f"Already published ideas (DO NOT repeat or pitch near-duplicates): {recent_slugs}\n"
            )
        for sig in context_signals:
            lines.append(
                f"- [Score {sig.opportunity_score}/10] {sig.headline} "
                f"(from {sig.newsletter_subject})\n"
                f"  Summary: {sig.summary}\n"
                f"  Builder angle: {sig.builder_angle}\n"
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
            reasoning_effort="low",
            max_completion_tokens=4096,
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