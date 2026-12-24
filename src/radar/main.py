from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

from radar.analyzer import IdeaAnalyzer
from radar.config import Settings
from radar.ingestion import GmailClient
from radar.publisher import RepoPublisher

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("radar")


def _confirm_trash(settings: Settings) -> int:
    """Phase 2: Trash ONLY the exact UIDs saved by Phase 1 after Git push succeeds."""
    state_path: Path = settings.state_file
    if not state_path.exists():
        logger.info("No pending UIDs file found (%s). Nothing to trash.", state_path)
        return 0

    uids: list[str] = json.loads(state_path.read_text(encoding="utf-8"))
    if not uids:
        state_path.unlink(missing_ok=True)
        return 0

    with GmailClient(settings) as gmail:
        trashed = gmail.trash_newsletters(uids)

    state_path.unlink(missing_ok=True)
    logger.info("Moved %d processed newsletter(s) to Gmail Trash.", trashed)
    return 0


def _load_existing_ideas(repo_root: Path) -> list[str]:
    """Read previously published idea slugs from ideas/ so Stage 2 avoids duplicates."""
    ideas_dir = repo_root / "ideas"
    if not ideas_dir.exists():
        return []
    return sorted(p.stem for p in ideas_dir.glob("*.md"))


def _run_pipeline(settings: Settings, *, dry_run: bool, limit: int | None) -> int:
    """Phase 1: Fetch -> Analyze -> Publish -> Record processed UIDs."""
    fetch_limit = limit if limit is not None else settings.max_emails_per_run

    with GmailClient(settings) as gmail:
        newsletters = gmail.fetch_newsletters(limit=fetch_limit)

    if not newsletters:
        logger.info("No newsletters found in Gmail label '%s'. Exiting cleanly.", settings.gmail_label)
        return 0

    existing_ideas = _load_existing_ideas(settings.repo_root)
    logger.info(
        "Fetched %d newsletter(s) from '%s' (%d existing idea(s) loaded for deduplication).",
        len(newsletters),
        settings.gmail_label,
        len(existing_ideas),
    )

    digest = IdeaAnalyzer(settings).analyze(newsletters, existing_ideas=existing_ideas)

    if dry_run:
        print("\n=== DRY RUN: WEEKLY TECH RADAR ===")
        for bullet in digest.radar_bullets:
            print(f"- {bullet}")
        print(f"\n=== DRY RUN: GENERATED IDEAS ({len(digest.ideas)}) ===")
        for idea in digest.ideas:
            print(f"\n* [{idea.domain}] {idea.title} (slug: {idea.slug})")
            print(f"  Problem: {idea.local_problem}")
            print(f"  Monetization: {idea.monetization_model}")
        print("\nDry run complete. No files written and no emails trashed.")
        return 0

    written_paths = RepoPublisher(settings.repo_root).publish(digest)
    logger.info("Published %d new idea spec(s) and updated README.md.", len(written_paths))
    for path in written_paths:
        logger.info("  -> %s", path)

    processed_uids = [n.uid for n in newsletters]
    settings.state_file.write_text(json.dumps(processed_uids), encoding="utf-8")
    logger.info(
        "Recorded %d processed UID(s) in %s awaiting --confirm-trash.",
        len(processed_uids),
        settings.state_file,
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Africa Fintech & Tech Idea Radar")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run ingestion and LLM analysis without writing files or trashing emails.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Override max newsletters fetched in this run (great for testing).",
    )
    parser.add_argument(
        "--confirm-trash",
        action="store_true",
        help="Phase 2: Trash emails recorded in .processed_uids.json after Git push succeeds.",
    )
    args = parser.parse_args(argv)
    settings = Settings()

    if args.confirm_trash:
        return _confirm_trash(settings)
    return _run_pipeline(settings, dry_run=args.dry_run, limit=args.limit)


if __name__ == "__main__":
    sys.exit(main())