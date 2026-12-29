---
title: "Groovebox ↔ Songscribe convergence (UI, library, rights)"
status: draft
last_updated: 2026-07-08T12:00:00+10:00
category: documentation
tags: [audio, groovebox]
description: "This document frames **intended** integration work. It is a roadmap, not a"
---

# Groovebox ↔ Songscribe convergence (UI, library, rights)

This document frames **intended** integration work. It is a roadmap, not a
promise of current behaviour.

Execution planning for implementation order, milestones, and migration gates is
tracked in [GROOVEBOX_DEV_PLAN.md](developer-notes/GROOVEBOX_DEV_PLAN.md).
Task execution state and lane progress are tracked in
[`../.tasker.dev-flow.yaml`](../.tasker.dev-flow.yaml).

## Shared UI and Node in this repo

**Today:** Groovebox operator UI is **static HTML/CSS/JS** + **FastAPI**;
Songscribe is **Next.js + React** in `containers/songscribe/repo` (cloned,
gitignored).

**Direction:** Introduce a **small Node workspace** at the Groovebox repo root
(`package.json` + `packages/*`) so we can:

1. **Share design tokens** — CSS variables / Tailwind preset aligned with
   Songscribe’s stack (shadcn/Tailwind) without forking all of Songscribe.
2. **Embed or route** — Options (pick one per release):
   - **A.** Groovebox **iframe** or **new tab** only (current baseline).
   - **B.** Next.js **app route** in a forked or extended Songscribe tree that
     loads Groovebox static assets or calls Groovebox APIs.
   - **C.** New **`apps/groovebox-web`** (Next or Vite) that consumes FastAPI and
     reuses `packages/ui-*` components.

**Composer UX goal:** **Viewport-centred**, **above-the-fold** focus for
markdown / music code — fewer chrome distractions; align spacing, typography,
and panel rhythm with Songscribe’s centred layout patterns.

**Packages (scaffold):** see repo-root `package.json` and `packages/design-tokens/`.

## uCore shared services alignment

Use uCore shared services as the baseline for Groovebox operations telemetry,
runtime lifecycle posture, and feed-driven automation instead of introducing a
parallel service stack.

### Immediate service touchpoints

- **Spool logging contract:** `../../uCore/backend/app/services/spool_writer.py`
  and `../../uCore/docs/SPOOL_SPEC.md`.
- **Feed to spool bridge:**
  `../../uCore/backend/app/services/feed_consumer.py` and
  `../../uCore/docs/FEED_SYSTEM_SPEC.md`.
- **Lifecycle services model:**
  `../../uCore/backend/app/services/container_manager.py` and
  `../../uCore/backend/app/services/surface_manager.py`.

### Practical Groovebox integration targets

1. Mirror Groovebox operator events into uCore-compatible spool entries
   (`module`, `level`, `message`, `tags`) so family telemetry tools can read
   Groovebox events without adapters.
2. Expose Groovebox runtime controls with lifecycle semantics aligned to uCore
   service manager patterns (start, stop, health, and state transitions).
3. Keep ingest and library events feed-compatible so future binder/task routing
   can reuse the uCore feed pipeline.

### API compatibility lane (next)

- Keep current Groovebox runtime routes and add a compatibility mapping to the
  uCore spool/feed endpoint style when introducing new endpoints.
- Prioritize stable event shape over transport details so local-only and
  Docker-compat modes share one service contract.

### Landed adapter seam (Phase 2)

- **Spool adapter:** `app/service_adapters.py` (`SpoolAdapter` protocol,
  `LocalSpoolAdapter` default) fronts `app/spool_writer.py`. `export_store`,
  `songscribe_runtime`, and `songscribe_docker` emit through `emit_event()`;
  the spool dir is injectable for tests. Default behaviour is unchanged:
  same `sessions/spool/groovebox-events.jsonl` file and SPOOL_SPEC shape.
- **Feed adapter:** `FeedAdapter` protocol with `LocalFileFeedAdapter`
  (JSONL under `sessions/feed/`) as the local-only implementation. No network
  or uCore calls; `emit_event()` mirrors to a feed only when one is supplied.
- **Frozen contracts (Phase 1):** spool/feed event shapes are frozen in
  [`groovebox-service-contracts.md`](groovebox-service-contracts.md)
  (local-only feed v0, no transport).
- **SnackMachine envelopes:** runtime/docker and file-export responses carry an
  additive `snackbar` envelope (`app/event_envelope.py`) so the Vue surface
  can render server-correlated notifications alongside spool events.

## Sample library and uDOS feed / spool

Songscribe/Groovebox need an **offline-first sample and sound library** with:

- **Ingest** — mostly free, some paid, and open-source sources (user-configured
  allowlists / blocklists).
- **Control** — operator chooses what to fetch, retain, and delete; no silent
  “phone home” beyond configured sources.
- **Storage** — local paths under operator control (e.g. beside `~/.udos/` or
  repo `sessions/` / vault-adjacent dirs), compatible with **portable** Groovebox
  sessions.

**Alignment with family spool thinking:** see
`uDOS-dev/@dev/notes/candidates/logs-feeds-spool-family-candidate.md` and
`uDOS-core` docs on feeds/spool. A **music sample spool** is a specialised
instance of:

`ingest → classify → spool → transform → emit`

where **emit** might mean “register in `sample-bank.json`” or “expose to
Groovebox playback engine”.

**Not in scope yet:** a running crawler in this repo; first deliverable is
**contract + folder layout + policy hooks** (future: binder-tagged ingest jobs).

## Authoring and historical frontmatter (rights / provenance)

Rudimentary **YAML frontmatter** (or parallel `.meta.json`) for each collected
asset and for composed Groovebox specs:

| Field (example)      | Purpose                                                   |
| -------------------- | --------------------------------------------------------- |
| `source_url`         | Where the asset was obtained                              |
| `license`            | SPDX or short label (`CC0`, `CC-BY`, `proprietary`, …)    |
| `attribution`        | Human-readable credit line                                |
| `ingested_at`        | ISO timestamp                                             |
| `inspiration_note`   | Link to original work / idea (not necessarily a download) |
| `rights_restriction` | e.g. `no-redistribution`, `personal-only`                 |

Groovebox markdown specs already use frontmatter for tempo/bars; **extend** with
optional `sample_refs` / `provenance` blocks as the library lands.

## Immediate operator checklist

1. Stem isolation: see `containers/songscribe/overrides/utils/isolateAudio.ts`
2. Songscribe API: run **songscribe-api** + `.env.local`
3. After upstream pull: `bash scripts/apply-songscribe-groovebox-overrides.sh`
