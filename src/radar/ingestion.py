from __future__ import annotations

import email
import imaplib
import logging
import re
from datetime import UTC, datetime
from email import policy
from email.message import EmailMessage
from email.utils import parsedate_to_datetime
from types import TracebackType
from typing import Self

from bs4 import BeautifulSoup

from radar.config import Settings
from radar.schemas import RawNewsletter

logger = logging.getLogger(__name__)

# Patterns commonly found in TLDR footers/ads that add zero value to idea generation
_NOISE_PATTERNS = (
    re.compile(r"Manage your subscriptions.*", re.IGNORECASE | re.DOTALL),
    re.compile(r"Want to advertise in TLDR\?.*", re.IGNORECASE | re.DOTALL),
    re.compile(r"If you don't want to receive future editions.*", re.IGNORECASE | re.DOTALL),
    re.compile(r"https?://tracking\.tldrnewsletter\.com/\S+", re.IGNORECASE),
)
_MULTI_NEWLINE_RE = re.compile(r"\n{3,}")
_MULTI_SPACE_RE = re.compile(r"[ \t]{2,}")
_MAILBOX_NAME_RE = re.compile(r'\)\s+"[^"]+"\s+"?([^"]+)"?$')


def clean_newsletter_body(msg: EmailMessage, max_chars: int = 12_000) -> str:
    """Extract readable plain text from an email and strip HTML/tracking noise."""
    body_part = msg.get_body(preferencelist=("html", "plain"))
    if body_part is None:
        return ""

    try:
        raw_content = body_part.get_content()
    except (LookupError, UnicodeDecodeError):
        payload = body_part.get_payload(decode=True)
        raw_content = payload.decode("utf-8", errors="replace") if payload else ""

    if body_part.get_content_type() == "text/html":
        soup = BeautifulSoup(raw_content, "html.parser")
        for tag in soup(["script", "style", "head", "title", "meta", "img", "noscript"]):
            tag.decompose()
        text = soup.get_text(separator="\n")
    else:
        text = str(raw_content)

    # Strip footers, sponsor sign-offs, and bloated click-tracking URLs
    for pattern in _NOISE_PATTERNS:
        text = pattern.sub("", text)

    lines = [_MULTI_SPACE_RE.sub(" ", line).strip() for line in text.splitlines()]
    cleaned = "\n".join(line for line in lines if line)
    cleaned = _MULTI_NEWLINE_RE.sub("\n\n", cleaned).strip()

    if len(cleaned) > max_chars:
        cleaned = cleaned[:max_chars].rsplit(" ", 1)[0] + "\n[truncated]"

    return cleaned


def _parse_iso_date(raw_date: str | None) -> str:
    """Convert an RFC 2822 email Date header into a clean UTC ISO-8601 string."""
    if not raw_date:
        return datetime.now(UTC).isoformat()
    try:
        dt = parsedate_to_datetime(raw_date)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=UTC)
        return dt.astimezone(UTC).isoformat()
    except (TypeError, ValueError):
        return datetime.now(UTC).isoformat()


class GmailClient:
    """Context-managed Gmail IMAP client with safe read-only fetching and two-phase trashing."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._conn: imaplib.IMAP4_SSL | None = None

    def __enter__(self) -> Self:
        conn = imaplib.IMAP4_SSL(self._settings.imap_host, timeout=30)
        conn.login(
            self._settings.gmail_address,
            self._settings.gmail_app_password.get_secret_value(),
        )
        self._conn = conn
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        if self._conn is not None:
            try:
                self._conn.logout()
            except imaplib.IMAP4.error:
                pass
            finally:
                self._conn = None

    @property
    def _imap(self) -> imaplib.IMAP4_SSL:
        if self._conn is None:
            raise RuntimeError("GmailClient must be used inside a 'with' block.")
        return self._conn

    def _select_label(self, *, readonly: bool) -> None:
        mailbox = f'"{self._settings.gmail_label}"'
        status, _ = self._imap.select(mailbox, readonly=readonly)
        if status != "OK":
            raise RuntimeError(
                f"Could not open Gmail label {mailbox}. "
                "Verify the label exists and 'Show in IMAP' is enabled in Gmail settings."
            )

    def _find_trash_mailbox(self) -> str:
        """Auto-detect Trash folder name (handles both '[Gmail]/Trash' and UK '[Gmail]/Bin')."""
        status, mailboxes = self._imap.list()
        if status == "OK" and mailboxes:
            for entry in mailboxes:
                if not isinstance(entry, bytes):
                    continue
                decoded = entry.decode("utf-8", errors="replace")
                if r"\Trash" in decoded:
                    match = _MAILBOX_NAME_RE.search(decoded)
                    if match:
                        return match.group(1)
        return "[Gmail]/Trash"

    def fetch_newsletters(self, limit: int | None = None) -> list[RawNewsletter]:
        """Fetch emails from the configured Gmail label without marking them as read."""
        self._select_label(readonly=True)
        status, data = self._imap.uid("search", None, "ALL")
        if status != "OK" or not data or not data[0]:
            return []

        uids = sorted(data[0].decode().split(), key=int)
        if limit is not None:
            uids = uids[:limit]  # Oldest N emails first (FIFO) so backlog always drains
        if limit is not None:
            uids = uids[-limit:]  # Most recent N emails

        newsletters: list[RawNewsletter] = []
        for uid in uids:
            status, msg_data = self._imap.uid("fetch", uid, "(BODY.PEEK[])")
            if status != "OK" or not msg_data:
                logger.warning("Skipping UID %s: IMAP fetch failed.", uid)
                continue

            raw_bytes = next(
                (item[1] for item in msg_data if isinstance(item, tuple) and len(item) > 1),
                None,
            )
            if not raw_bytes:
                continue

            msg = email.message_from_bytes(raw_bytes, policy=policy.default)
            cleaned = clean_newsletter_body(msg)
            if not cleaned:
                continue

            newsletters.append(
                RawNewsletter(
                    uid=uid,
                    subject=str(msg.get("Subject", "(No Subject)")).strip(),
                    sender=str(msg.get("From", "Unknown")).strip(),
                    date_iso=_parse_iso_date(msg.get("Date")),
                    clean_text=cleaned,
                )
            )

        return newsletters

    def trash_newsletters(self, uids: list[str]) -> int:
        """Move processed emails to Gmail Trash (call ONLY after GitHub push succeeds)."""
        if not uids:
            return 0

        self._select_label(readonly=False)
        trash_mailbox = f'"{self._find_trash_mailbox()}"'
        uid_set = ",".join(uids)

        if b"MOVE" in self._imap.capabilities:
            status, _ = self._imap.uid("move", uid_set, trash_mailbox)
            if status != "OK":
                raise RuntimeError(f"IMAP MOVE to {trash_mailbox} failed for UIDs: {uid_set}")
        else:
            status, _ = self._imap.uid("copy", uid_set, trash_mailbox)
            if status != "OK":
                raise RuntimeError(f"IMAP COPY to {trash_mailbox} failed for UIDs: {uid_set}")
            self._imap.uid("store", uid_set, "+FLAGS", r"(\Deleted)")
            self._imap.expunge()

        return len(uids)