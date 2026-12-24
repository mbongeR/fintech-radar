from email.message import EmailMessage
from pathlib import Path

from radar.ingestion import clean_newsletter_body
from radar.publisher import RepoPublisher, sanitize_slug
from radar.schemas import ProjectIdea, WeeklyDigest


def test_clean_newsletter_strips_html_and_tldr_footer() -> None:
    msg = EmailMessage()
    msg.set_content("fallback")
    msg.add_alternative(
        """
        <html><body>
          <style>.hidden{display:none}</style>
          <h1>Instant Cross-Border Stablecoin Rails</h1>
          <p>Read more at https://tracking.tldrnewsletter.com/CL0/abc123</p>
          <p>Manage your subscriptions here or unsubscribe.</p>
        </body></html>
        """,
        subtype="html",
    )

    cleaned = clean_newsletter_body(msg)
    assert "Instant Cross-Border Stablecoin Rails" in cleaned
    assert "tracking.tldrnewsletter.com" not in cleaned
    assert "Manage your subscriptions" not in cleaned


def test_sanitize_slug_blocks_path_traversal() -> None:
    assert sanitize_slug("../../etc/passwd! Weird Slug") == "etc-passwd-weird-slug"


def test_publisher_creates_idea_and_updates_readme(tmp_path: Path) -> None:
    digest = WeeklyDigest(
        radar_bullets=["Open-weight reasoning models dropped inference costs by 60%."],
        ideas=[
            ProjectIdea(
                slug="whatsapp-supplier-recon",
                title="WhatsApp Supplier Invoice Reconciliation",
                domain="SME-Tools",
                global_signal="New vision-language OCR models run cheaply via API.",
                local_problem="Informal wholesalers track EcoCash and USD cash receipts in paper books.",
                target_markets=["Zimbabwe", "Zambia"],
                monetization_model="$15/month SaaS per shop via EcoCash/Visa.",
                lean_mvp_scope=["WhatsApp photo upload", "Auto-OCR line items", "Daily CSV ledger"],
                recommended_stack=["Python", "FastAPI", "WhatsApp Cloud API"],
                reality_check="Requires clean handling of multi-currency ZiG/USD receipts.",
            )
        ],
    )

    publisher = RepoPublisher(tmp_path)
    paths = publisher.publish(digest)

    assert len(paths) == 1
    assert paths[0].exists()
    readme_text = (tmp_path / "README.md").read_text(encoding="utf-8")
    assert "WhatsApp Supplier Invoice Reconciliation" in readme_text
    assert "Open-weight reasoning models" in readme_text