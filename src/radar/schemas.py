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
    opportunity_score: int = Field(
        description=(
            "Integer from 1 to 10 scoring buildable, monetizable opportunity for a solo builder "
            "in data engineering, AI workflow automation, or practical B2B software."
        )
    )
    builder_angle: str = Field(
        description="1 sentence explaining the concrete product or automation opportunity."
    )


class ExtractionBatch(BaseModel):
    """Root wrapper required by Strict Structured Outputs (cannot return a bare list)."""

    signals: list[SignalSummary] = Field(
        description="Up to 3 strongest tech/business signals from this newsletter."
    )


class ProjectIdea(BaseModel):
    """Stage 2 output: a buildable, monetizable project spec."""

    slug: str = Field(description="Lowercase kebab-case filename slug, e.g. dbt-cost-guard.")
    title: str
    domain: Literal[
        "Data-Engineering",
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
        description="Concrete workflow friction or data pain point and why incumbents miss it."
    )
    target_markets: list[str] = Field(
        description="Primary buyer segment or regions, e.g. ['Global Data Teams', 'Emerging-Market SMEs']."
    )
    monetization_model: str = Field(
        description="Realistic B2B SaaS, usage-based, or micro-SaaS pricing path."
    )
    lean_mvp_scope: list[str] = Field(
        description="3 to 5 concrete features buildable in 1 to 2 weeks."
    )
    recommended_stack: list[str]
    reality_check: str = Field(
        description="Integration, data-quality, distribution, compliance, or adoption hurdles."
    )


class WeeklyDigest(BaseModel):
    """Complete structured output from a single scheduled run."""

    radar_bullets: list[str] = Field(
        description="5 concise bullets summarizing key tech news so the reader stays up to date."
    )
    ideas: list[ProjectIdea] = Field(
        description="0 to 2 high-conviction project specs. Return empty list if none clear the bar."
    )