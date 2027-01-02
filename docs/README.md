---
title: "Groovebox Docs (Groovebox)"
status: draft
last_updated: 2026-07-08T12:00:00+10:00
category: readme
tags: [groovebox]
description: "`/docs` is the **stable reference** lane for the groovebox product (repo **Groovebox**). It is **public**, **free ..."
---

# Groovebox Docs (Groovebox)

`/docs` is the **stable reference** lane for the groovebox product (repo **Groovebox**). It is **public**, **free to read**, and aimed at operators and contributors as well as beginners who outgrow the wiki units.

## Learning intake (beginner-first, Sonic-style)

Use this order if you are new:

| Step | Doc                                                                                             |
| ---- | ----------------------------------------------------------------------------------------------- |
| 0    | [`QUICKSTART.md`](../QUICKSTART.md) — run the UI fast                                           |
| 2    | [`PUBLIC.md`](PUBLIC.md) — OSS posture, audience, privacy                                       |
| 3    | [`GROOVEBOX_GETTING_STARTED.md`](GROOVEBOX_GETTING_STARTED.md) — Songscribe clone, Docker                           |

## Sonic / library alignment

- [`DISTRIBUTION.md`](DISTRIBUTION.md) — clone layout next to Sonic/Ventoy, venv, USB bundle convention
- [`GROOVEBOX_SONIC_SOUND_CATALOG.md`](GROOVEBOX_SONIC_SOUND_CATALOG.md) — kits ↔ Sonic device-db style; `~/.udos/` paths
- [`sound-library.md`](sound-library.md) — full artifact map, audio drivers, retrieval

## Reference (stable)

- `GROOVEBOX_GETTING_STARTED.md`
- `GROOVEBOX_ACTIVATION.md`
- `GROOVEBOX_DEV_PLAN.md`
- `product-checklist.md`
- `sound-library.md`
- `songscribe-contract.md`
- `groovebox-songscribe-convergence.md` (shared UI / library / rights roadmap)
- `groovebox-service-contracts.md` (frozen spool/feed contracts)
- `groovebox-skills-catalog.md` (skill inventory + MCP naming map)
- `docker-posture.md`
- `GROOVEBOX_ARCHITECTURE.md`
- `GROOVEBOX_BOUNDARY.md`
- `examples.md`

## Core references

- `reference-notes.md`

## Developer workflow

- [`.tasker.dev-flow.yaml`](../.tasker.dev-flow.yaml) — historical completed sprint (12/12) lane tracker
- [`groovebox-service-contracts.md`](groovebox-service-contracts.md) — frozen spool/feed event contracts
- [`groovebox-skills-catalog.md`](groovebox-skills-catalog.md) — skill inventory + MCP naming map
- [`../scripts/run-groovebox-checks.sh`](../scripts/run-groovebox-checks.sh) — validation entrypoint (pytest + spool schema + Vue build)
- [`../QUICKSTART.md`](../QUICKSTART.md) — five-minute start

## Zones

- **`/docs`** — normative reference (this folder)

Keep stable reference here. Sprint/lane state lives in
[`.tasker.dev-flow.yaml`](../.tasker.dev-flow.yaml); forward-looking
planning lives in uEngineering.

## Docs layout (2026-12-28)

- General/user docs: this folder.
- Specs/contracts: indexed here / `specs/` where present, separated from notes.
- Developer notes (handovers, sprints, audits): `developer-notes/`.
- Vision: `~/Code/MarkSmith/docs/VISION.md`.
