from __future__ import annotations

import re
from datetime import UTC, datetime
from pathlib import Path

from radar.schemas import ProjectIdea, WeeklyDigest

_NON_SLUG_RE = re.compile(r"[^a-z0-9]+")

RADAR_START = "<!-- RADAR_NEWS_START -->"
RADAR_END = "<!-- RADAR_NEWS_END -->"
TABLE_START = "<!-- IDEAS_TABLE_START -->"
TABLE_END = "<!-- IDEAS_TABLE_END -->"

_DEFAULT_README = f"""# Signal-to-Build Radar

Automated, open-source pipeline that distills daily tech, data, and AI newsletters into buildable, monetizable specs across data engineering, AI workflow automation, and practical B2B software.

## Latest Tech Radar
{RADAR_START}
_No runs published yet._
{RADAR_END}

## Project Idea Bank
{TABLE_START}
| Date | Domain | Idea | Target Markets |
| :--- | :--- | :--- | :--- |
{TABLE_END}
"""


def sanitize_slug(raw_slug: str) -> str:
    """Prevent path traversal or invalid Windows/Linux filename characters."""
    cleaned = _NON_SLUG_RE.sub("-", raw_slug.lower()).strip("-")
    return cleaned[:60] or "project-idea"


def _escape_cell(text: str) -> str:
    """Escape pipe characters and newlines so Markdown table rows never break."""
    return text.replace("|", r"\|").replace("\n", " ").strip()


def render_idea_markdown(idea: ProjectIdea, date_str: str) -> str:
    """Deterministically render a validated ProjectIdea into clean Markdown."""
    markets = ", ".join(idea.target_markets)
    mvp_items = "\n".join(f"- [ ] {item}" for item in idea.lean_mvp_scope)
    stack_items = "\n".join(f"- {tech}" for tech in idea.recommended_stack)

    return (
        f"# {idea.title}\n\n"
        f"- **Date:** {date_str}\n"
        f"- **Domain:** `{idea.domain}`\n"
        f"- **Target Markets:** {markets}\n\n"
        f"## Global Signal\n{idea.global_signal}\n\n"
        f"## Local Problem & Constraints\n{idea.local_problem}\n\n"
        f"## Monetization Model\n{idea.monetization_model}\n\n"
        f"## Lean MVP Scope (1–2 Weeks)\n{mvp_items}\n\n"
        f"## Recommended Stack\n{stack_items}\n\n"
        f"## Reality Check & Risks\n{idea.reality_check}\n"
    )


class RepoPublisher:
    """Writes idea spec files and safely updates README.md markers."""

    def __init__(self, repo_root: Path) -> None:
        self._root = repo_root
        self._ideas_dir = repo_root / "ideas"
        self._readme_path = repo_root / "README.md"

    def _unique_idea_path(self, date_str: str, slug: str) -> Path:
        self._ideas_dir.mkdir(parents=True, exist_ok=True)
        base_name = f"{date_str}-{sanitize_slug(slug)}"
        candidate = self._ideas_dir / f"{base_name}.md"
        counter = 2
        while candidate.exists():
            candidate = self._ideas_dir / f"{base_name}-{counter}.md"
            counter += 1
        return candidate

    def _replace_marker_block(self, content: str, start: str, end: str, new_body: str) -> str:
        pattern = re.compile(
            rf"({re.escape(start)}\n).*?(\n{re.escape(end)})",
            re.DOTALL,
        )
        if not pattern.search(content):
            raise ValueError(f"Missing README markers: {start} ... {end}")
        return pattern.sub(rf"\g<1>{new_body}\g<2>", content, count=1)

    def publish(self, digest: WeeklyDigest, run_date: datetime | None = None) -> list[Path]:
        """Write Markdown specs for all ideas and update README.md."""
        now = run_date or datetime.now(UTC)
        date_str = now.strftime("%Y-%m-%d")

        written_files: list[tuple[ProjectIdea, Path]] = []
        for idea in digest.ideas:
            file_path = self._unique_idea_path(date_str, idea.slug)
            file_path.write_text(render_idea_markdown(idea, date_str), encoding="utf-8")
            written_files.append((idea, file_path))

        readme = (
            self._readme_path.read_text(encoding="utf-8")
            if self._readme_path.exists() and self._readme_path.read_text(encoding="utf-8").strip()
            else _DEFAULT_README
        )
        if RADAR_START not in readme or TABLE_START not in readme:
            readme = _DEFAULT_README

        # 1. Update Latest Tech Radar block
        bullets_md = f"_Updated {date_str}_\n\n" + "\n".join(
            f"- {bullet}" for bullet in digest.radar_bullets
        )
        readme = self._replace_marker_block(readme, RADAR_START, RADAR_END, bullets_md)

        # 2. Prepend new rows to Project Idea Bank table (preserving history)
        if written_files:
            table_match = re.search(
                rf"{re.escape(TABLE_START)}\n(.*?)\n{re.escape(TABLE_END)}",
                readme,
                re.DOTALL,
            )
            existing_lines = (
                [line for line in table_match.group(1).splitlines() if line.strip()]
                if table_match
                else []
            )
            header = (
                existing_lines[:2]
                if len(existing_lines) >= 2
                else [
                    "| Date | Domain | Idea | Target Markets |",
                    "| :--- | :--- | :--- | :--- |",
                ]
            )
            old_rows = existing_lines[2:]

            new_rows: list[str] = []
            for idea, path in written_files:
                rel_link = path.relative_to(self._root).as_posix()
                if any(rel_link in row for row in old_rows):
                    continue
                markets = _escape_cell(", ".join(idea.target_markets))
                title = _escape_cell(idea.title)
                new_rows.append(
                    f"| {date_str} | `{idea.domain}` | [{title}]({rel_link}) | {markets} |"
                )

            updated_table = "\n".join([*header, *new_rows, *old_rows])
            readme = self._replace_marker_block(readme, TABLE_START, TABLE_END, updated_table)

        self._readme_path.write_text(readme, encoding="utf-8")
        return [path for _, path in written_files]