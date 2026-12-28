# Groovebox

**Free, open-source (MIT)** pattern groovebox for the **uDos** (Universal Device Operating Surface) family: local **FastAPI** + static UI, optional **Songscribe** bridge, pattern library, exports, and **USXD** interchange JSON.

|                     |                                                                                                               |
| ------------------- | ------------------------------------------------------------------------------------------------------------- |
| **Version**         | **2.2.1** — see `VERSION` · `package.json`                                                                    |
| **License**         | [MIT](LICENSE)                                                                                                |
| **Repository**      | [github.com/fredporter/Groovebox](https://github.com/fredporter/Groovebox)                              |
| **Quick start**     | **[`QUICKSTART.md`](QUICKSTART.md)** (about five minutes)                                                     |
| **Docs index** | **[`docs/README.md`](docs/README.md)** (reference map: contracts, catalog, activation) |

**Family context:** this repo **versions independently** as a
standalone companion in the MarkSmith family. On Fred's family hosts
it is installed alongside the family (see QUICKSTART); it does not
require MarkSmith to run.

**Public posture:** [`docs/PUBLIC.md`](docs/PUBLIC.md)

---

## Product identity

**Groovebox** is the repository and user-facing product name. Interchange
and validation scripts still use the stable wire id **`uDOS-groovebox`** on JSON
`owner` fields and related checks — do not rename those without a coordinated
schema bump.

## Purpose

Pattern-first music sequencing, transport bridges, and portable composition
artifacts for uDos.

## Ownership

- groovebox pattern structures and library shape
- transport bridge surfaces between Songscribe and pattern data
- portable sequencing examples, exports, and music-oriented config
- local-first composition workflows that do not require a network runtime

## Non-Goals

- canonical shell command ownership
- Wizard API or provider ownership
- DAW-grade audio workstation UI ownership
- canonical runtime semantics that belong in `uDOS-core`

## Spine

- `app/`
- `containers/`
- `src/`
- `docs/`
- `tests/`
- `scripts/`
- `config/`
- `examples/`

## Local Development

Keep musical artifacts text-first, deterministic, and portable across shell,
Wizard, and local export tooling.

## Family Relation

Groovebox should own composition and pattern artifacts that Shell and Wizard
can consume without inheriting sequencing ownership. Songscribe bridges may live
here, while shell command routing remains outside this repo.

The current MVP includes:

- a local web UI for workspace browsing, pattern-library import/save, and
  markdown-driven sequencing, including multi-bar step patterns and automation
  lanes
- visual composer editing for section-local phrase cells, automation lanes,
  arrangement repeats, transition tags, and timeline-aware section switching,
  with markdown kept in sync through a dedicated `groovebox-sections` fence
- backend-generated transport events, phrase semantics, song-mode arrangement,
  and Web Audio playback preview
- MIDI JSON inspection plus file-producing `.mid` and `.wav` exports under
  `sessions/exports/`
- stereo WAV rendering with instrument-aware panning and transition-shaped dynamics
- plain-text notation export for phrase review and diffable arrangement output
- MusicXML export for structured notation interchange
- MML export for text-first sequence interchange
- a Songscribe container lane under `containers/songscribe/`
- binder and vault workspace browsing through checked-in config

## Node workspace (optional)

Root `package.json` defines **`packages/*`** for future shared UI tokens with
Songscribe. The Groovebox app stays Python/FastAPI; run **`npm install`** only
when developing those packages. See **`docs/groovebox-songscribe-convergence.md`**.

## Product docs

- `docs/product-checklist.md` — release and operator checklist
- `docs/sound-library.md` — pattern library, samples, presets, exports
- `docs/songscribe-contract.md` — Songscribe API and operations
- `docs/docker-posture.md` — when Docker is optional vs required

## Maintainer workflow

- [`.tasker.dev-flow.yaml`](.tasker.dev-flow.yaml) — dev-flow lanes/sprint tracker · [`docs/groovebox-service-contracts.md`](docs/groovebox-service-contracts.md) — spool/feed contracts · [`docs/groovebox-skills-catalog.md`](docs/groovebox-skills-catalog.md) — skill inventory + MCP naming map · [`scripts/run-groovebox-checks.sh`](scripts/run-groovebox-checks.sh) — validation entrypoint · [`QUICKSTART.md`](QUICKSTART.md) — five-minute start

## Activation

The repo activation path is documented in `docs/GROOVEBOX_ACTIVATION.md`.

Run the current repo validation entrypoint with:

```bash
bash scripts/run-groovebox-checks.sh
```

Run the local UI with (canonical venv on family hosts — see
QUICKSTART for the current dependency gap on dell-mint):

```bash
PYTHONPATH=. ~/Code/MarkSmith/backend/.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8766
```

## Vision (2026-12-28)

Groovebox is a product: the pattern groovebox, kept and developed as its own thing, standalone without MarkSmith.

Part of the Swiss-army library: Skills, Snacks and markdown (memory) that
users arrange their way; break-off modules that just work standalone,
including cut-down installs on older machines; offline-first with the
user and home network at the centre; Sonic Screwdriver for Terminal
ops, CmMint for Desktop, Macs first-class; Depot-pinned third-party
software so outsourced pieces are no maintenance; rid proprietary where
a lean open replacement does the job. Canonical statement:
`~/Code/MarkSmith/docs/VISION.md` (github.com/fredporter/MarkSmith,
`docs/VISION.md`). Developer notes live in `docs/developer-notes/`,
separated from general docs and specs — see the docs index.
