from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class RawNewsletter(BaseModel):
    uid: str
    subject: str
    sender: str
    date_iso: str
    clean_text: str


class SignalSummary(BaseModel):
    """Stage 1 output: one compressed high-signal item extracted from a newsletter."""

    newsletter_subject: str
    headline: str
    summary: str = Field(description="2-sentence factual summary of the tech or market trend.")
    source_url: str = Field(description="Primary source URL if present in the text, else 'N/A'.")
    africa_relevance_score: int = Field(
        description="Integer from 1 to 10 scoring relevance to real friction in African markets."
    )
    why_it_matters_locally: str = Field(
        description=(
            "1 sentence tying this trend to African businesses, manual workflow automation, "
            "fintech, operations, or infrastructure."
        )
    )


class ExtractionBatch(BaseModel):
    """Root wrapper required by Strict Structured Outputs (cannot return a bare list)."""

    signals: list[SignalSummary] = Field(
        description="Up to 3 strongest tech/business signals from this newsletter."
    )


class ProjectIdea(BaseModel):
    """Stage 2 output: a buildable, monetizable project spec grounded in African constraints."""

    slug: str = Field(description="Lowercase kebab-case filename slug, e.g. clinic-intake-bot.")
    title: str
    domain: Literal[
        "AI-Workflows",
        "SME-Tools",
        "Fintech",
        "Payments-FX",
        "Logistics-Ops",
        "AgriTech",
        "HealthTech",
        "EdTech",
        "Legal-Admin",
        "Infra-DevTools",
    ]
    global_signal: str = Field(description="The specific TLDR story or trend that inspired this.")
    local_problem: str = Field(
        description="Concrete pain point and why Western products fail in African markets."
    )
    target_markets: list[str] = Field(
        description="Relevant markets, e.g. ['Zimbabwe', 'Kenya', 'Nigeria', 'Pan-African']."
    )
    monetization_model: str = Field(
        description="Realistic B2B or B2C revenue path aligned with local purchasing power."
    )
    lean_mvp_scope: list[str] = Field(
        description="3 to 5 concrete features buildable in 1 to 2 weeks."
    )
    recommended_stack: list[str]
    reality_check: str = Field(
        description="Regulatory, integration, data-quality, change-management, or distribution hurdles."
    )


class WeeklyDigest(BaseModel):
    """Complete structured output from a single scheduled run."""

    radar_bullets: list[str] = Field(
        description="5 concise bullets summarizing key tech news so the reader stays up to date."
    )
    ideas: list[ProjectIdea] = Field(
        description="0 to 2 high-conviction project specs. Return empty list if none clear the bar."
    )