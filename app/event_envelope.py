"""
event_envelope.py — SnackMachine event envelopes for Groovebox API responses.

Phase 2 integration seam: selected routes (Songscribe runtime/docker control
and file exports) attach an additive ``snackbar`` object to their existing
response payload so the Vue snackbar store can render server-originated
notifications with a server-correlated id. Every pre-existing response field
is untouched, and FastAPI ``{detail}`` error responses are unchanged.

Vocabulary bridge: the frontend snackbar uses ``type`` =
info|success|warning|error, while spool events use ``level`` =
debug|info|warn|error. The envelope carries both, mapped as:

    level debug -> type info
    level info  -> type info (or success when a caller passes type="success")
    level warn  -> type warning
    level error -> type error

    type success -> level info
    type warning -> level warn
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Mapping

SNACKBAR_SCHEMA = "udos-groovebox-snackbar/v0"

SNACKBAR_TYPES = ("info", "success", "warning", "error")
SPOOL_LEVELS = ("debug", "info", "warn", "error")

_LEVEL_TO_TYPE = {
    "debug": "info",
    "info": "info",
    "warn": "warning",
    "error": "error",
}

_TYPE_TO_LEVEL = {
    "info": "info",
    "success": "info",
    "warning": "warn",
    "error": "error",
}


def level_to_type(level: str) -> str:
    """Map a spool level to the frontend snackbar type (unknown -> info)."""
    return _LEVEL_TO_TYPE.get(str(level).lower(), "info")


def type_to_level(snackbar_type: str) -> str:
    """Map a frontend snackbar type to the spool level (unknown -> info)."""
    return _TYPE_TO_LEVEL.get(str(snackbar_type).lower(), "info")


def build_snackbar_envelope(
    message: str,
    *,
    source: str,
    module: str,
    level: str | None = None,
    type: str | None = None,
    tags: list[str] | None = None,
    status: str = "pending",
    envelope_id: str | None = None,
    timestamp: str | None = None,
) -> dict[str, object]:
    """
    Build a snackbar envelope dict.

    Pass ``level`` (spool vocabulary), ``type`` (frontend vocabulary), or
    both; the missing counterpart is derived via the mapping above.
    ``status`` starts as ``pending`` server-side; the frontend store marks
    envelopes ``delivered`` when it renders them.
    """
    if level is None and type is None:
        level = "info"
        type = "info"
    elif type is None:
        type = level_to_type(level or "info")
    elif level is None:
        level = type_to_level(type)

    return {
        "id": envelope_id or str(uuid.uuid4()),
        "schema": SNACKBAR_SCHEMA,
        "message": message,
        "type": type,
        "level": level,
        "source": source,
        "module": module,
        "tags": list(tags or []),
        "timestamp": timestamp or datetime.now(timezone.utc).isoformat(),
        "status": status,
    }


def with_snackbar(payload: Mapping[str, object], envelope: dict[str, object]) -> dict[str, object]:
    """Return a copy of ``payload`` with the envelope attached as ``snackbar``."""
    return {**payload, "snackbar": envelope}
