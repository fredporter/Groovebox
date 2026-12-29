---
title: "Groovebox Service Contracts (spool / feed)"
status: active
last_updated: 2026-12-14
category: contracts
tags: [groovebox, spool, feed, contracts]
---

# Groovebox Service Contracts

Phase 1 foundation lock-down: the spool/feed event shapes Groovebox
actually emits today. This is a written freeze of existing behaviour —
no new transport, endpoint, or runtime change. Source of truth in code:
`app/spool_writer.py`, `app/service_adapters.py`, and the emitters
`app/export_store.py`, `app/songscribe_runtime.py`,
`app/songscribe_docker.py`. Cross-linked from
[`groovebox-skills-catalog.md`](groovebox-skills-catalog.md) (Event
Taxonomy) and
[`groovebox-songscribe-convergence.md`](groovebox-songscribe-convergence.md).

## Spool event (v0)

One JSON object per line (JSONL) at
`sessions/spool/groovebox-events.jsonl`, appended by
`spool_writer.write_spool_event()`:

| Field | Type | Notes |
|---|---|---|
| `timestamp` | string | ISO 8601 UTC, `datetime.now(timezone.utc).isoformat()` (e.g. `2026-12-14T00:00:00+00:00`) |
| `module` | string | Emitter module — see registry below |
| `level` | string | Enum: `debug` \| `info` \| `warn` \| `error` |
| `message` | string | Human-readable event message |
| `tags` | string[] | Defaults to `[]` when omitted |

Reader tolerance: `read_spool_events()` returns newest-last up to
`limit`; malformed lines are skipped (`json.JSONDecodeError` →
continue) and a missing spool file reads as `[]`. The same tolerance
applies to the feed reader. `scripts/check-spool-schema.sh` validates
present events against these fields/levels (vacuously green when no
spool file exists).

### Module registry (exactly as emitted)

| Module | Emitted by | Level | Message / tags |
|---|---|---|---|
| `export` | `app/export_store.py:25` (`save_export_file`) | `info` | `Exported {name} ({n} bytes)`; tags `["export", <file extension or "file">]` |
| `songscribe.runtime` | `app/songscribe_runtime.py` (start/stop: local, docker, auto, docker-fallback) | `info` on success, `error` on failure (stop always `info`) | `Runtime start/stop (<mode>)…`; tags `["songscribe", "runtime", start\|stop, <mode>]` |
| `songscribe.docker` | `app/songscribe_docker.py` (compose up/stop) | `info` on success, `error` on failure | `Docker compose up/stop succeeded\|failed (rc={n})`; tags `["songscribe", "docker", start\|stop]` |

No other module is emitted in production code; test-only emitters
(`tests/test_spool_adapter.py`) may use any module string.

## Feed event (v0, local-only)

`FeedAdapter` / `LocalFileFeedAdapter` (`app/service_adapters.py`) is
a *seam*, not a transport. Default local file:
`sessions/feed/groovebox-feed.jsonl` (JSONL, one object per line).

- **Shape:** the same spool shape `{timestamp, module, level,
  message, tags}`. `publish_feed_event()` stamps a UTC `timestamp`
  only when the event lacks one; when `emit_event()` mirrors a spool
  event, the spool timestamp is preserved verbatim
  (`stored.update(event)` overrides the stamp).
- **Optional:** `emit_event(..., feed_adapter=None)` (the production
  default — no production caller supplies a feed adapter today) writes
  spool-only, exactly the pre-seam behaviour. Only tests supply one.
- **No transport:** no network, no uCore calls, no `feed_consumer`
  integration. Real feed transport waits on the external uCore feed
  contract and is Phase 2/ops scope, not Phase 1.

## Adapter seam

`app/service_adapters.py`: `SpoolAdapter` protocol +
`LocalSpoolAdapter` (delegates to `spool_writer`, optional
`sessions/spool` dir override for tests); `FeedAdapter` protocol +
`LocalFileFeedAdapter` (optional file override);
`emit_event(module, level, message, tags, *, spool_adapter=None,
feed_adapter=None)` writes via spool and mirrors to feed only when
supplied, returning the spool event. Diagnostics surface:
`GET /api/diagnostics/events` → `read_spool_events(limit)`.

## SnackMachine envelope (cross-reference only)

`udos-groovebox-snackbar/v0` (`app/event_envelope.py`) rides
runtime/docker/file-export responses additively; its `level` uses
spool vocabulary (`debug|info|warn|error`) and `type` the frontend
vocabulary — see the catalog's SnackMachine Envelopes section. Owned by
Phase 2 [03bf8]; frozen here only as a cross-reference, and there is
still no `POST /api/snacks` persistence.

## MCP discovery (cross-reference)

`GET /api/mcp/tools` serves
`backend/mcp/mcp-groovebox-manifest.json` statically. Catalog ↔
manifest parity (27 tools) is guarded by
`tests/test_foundation_contracts.py`; the Skill ID ↔ MCP tool ↔
endpoint ↔ uCore-compatible map lives in
[`groovebox-skills-catalog.md`](groovebox-skills-catalog.md).
