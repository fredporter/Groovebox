"""
service_adapters.py — Shared service-adapter seam for spool/feed writes.

Phase 2 integration: Groovebox callers (export store, Songscribe runtime and
Docker control) previously imported the spool writer directly. They now
depend on the small ``SpoolAdapter`` protocol, with ``LocalSpoolAdapter`` as
the behaviour-preserving default (same ``sessions/spool/groovebox-events.jsonl``
file and uCore SPOOL_SPEC shape, via ``app.spool_writer``).

``FeedAdapter`` is the corresponding seam for feed writes.
``LocalFileFeedAdapter`` implements it locally as a JSONL file under
``sessions/feed/`` — no network and no uCore calls; real feed transport
remains out of scope until an external contract exists.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Protocol

from app.spool_writer import read_spool_events as _read_spool_events
from app.spool_writer import write_spool_event as _write_spool_event


class SpoolAdapter(Protocol):
    """Injectable spool write/read seam (uCore SPOOL_SPEC event shape)."""

    def write_spool_event(
        self,
        module: str,
        level: str,
        message: str,
        tags: list[str] | None = None,
    ) -> dict[str, object]:
        ...

    def read_spool_events(self, limit: int = 50) -> list[dict[str, object]]:
        ...


class FeedAdapter(Protocol):
    """Injectable feed publish/read seam (JSON-object events)."""

    def publish_feed_event(self, event: dict[str, object]) -> dict[str, object]:
        ...

    def read_feed_events(self, limit: int = 50) -> list[dict[str, object]]:
        ...


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


class LocalSpoolAdapter:
    """Default spool adapter — delegates to spool_writer, optionally redirected."""

    def __init__(self, spool_dir: Path | str | None = None) -> None:
        self.spool_dir = Path(spool_dir) if spool_dir is not None else None

    def write_spool_event(
        self,
        module: str,
        level: str,
        message: str,
        tags: list[str] | None = None,
    ) -> dict[str, object]:
        return _write_spool_event(module, level, message, tags, spool_dir=self.spool_dir)

    def read_spool_events(self, limit: int = 50) -> list[dict[str, object]]:
        return _read_spool_events(limit, spool_dir=self.spool_dir)


class LocalFileFeedAdapter:
    """Local JSONL feed adapter (``sessions/feed/groovebox-feed.jsonl`` by default)."""

    def __init__(self, feed_file: Path | str | None = None) -> None:
        self.feed_file = (
            Path(feed_file)
            if feed_file is not None
            else _repo_root() / "sessions" / "feed" / "groovebox-feed.jsonl"
        )

    def publish_feed_event(self, event: dict[str, object]) -> dict[str, object]:
        """Append ``event`` as one JSON line, stamping a timestamp if absent."""
        stored: dict[str, object] = {"timestamp": datetime.now(timezone.utc).isoformat()}
        stored.update(event)
        self.feed_file.parent.mkdir(parents=True, exist_ok=True)
        with self.feed_file.open("a", encoding="utf-8") as f:
            f.write(json.dumps(stored) + "\n")
        return stored

    def read_feed_events(self, limit: int = 50) -> list[dict[str, object]]:
        if not self.feed_file.is_file():
            return []
        lines = self.feed_file.read_text(encoding="utf-8").strip().splitlines()
        events = []
        for line in lines[-limit:]:
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        return events


_DEFAULT_SPOOL_ADAPTER: LocalSpoolAdapter | None = None
_DEFAULT_FEED_ADAPTER: LocalFileFeedAdapter | None = None


def default_spool_adapter() -> LocalSpoolAdapter:
    """Shared default spool adapter (instance cached for the process)."""
    global _DEFAULT_SPOOL_ADAPTER
    if _DEFAULT_SPOOL_ADAPTER is None:
        _DEFAULT_SPOOL_ADAPTER = LocalSpoolAdapter()
    return _DEFAULT_SPOOL_ADAPTER


def default_feed_adapter() -> LocalFileFeedAdapter:
    """Shared default feed adapter (instance cached for the process)."""
    global _DEFAULT_FEED_ADAPTER
    if _DEFAULT_FEED_ADAPTER is None:
        _DEFAULT_FEED_ADAPTER = LocalFileFeedAdapter()
    return _DEFAULT_FEED_ADAPTER


def emit_event(
    module: str,
    level: str,
    message: str,
    tags: list[str] | None = None,
    *,
    spool_adapter: SpoolAdapter | None = None,
    feed_adapter: FeedAdapter | None = None,
) -> dict[str, object]:
    """
    Write an event through the spool adapter and, when a feed adapter is
    supplied, mirror the stored event to the feed. Returns the spool event.
    Callers that pass no feed adapter see exactly the previous behaviour.
    """
    spool = spool_adapter or default_spool_adapter()
    event = spool.write_spool_event(module, level, message, tags)
    if feed_adapter is not None:
        feed_adapter.publish_feed_event(event)
    return event
