---
title: "Groovebox activation"
status: draft
last_updated: 2026-04-13T00:21:46+10:00
category: documentation
tags: [groovebox]
description: "Groovebox is active as the family sequencing and composition lane. **New users:** start with [`QUICKSTART.md`](../QUI..."
---
# Groovebox activation

Groovebox is active as the family sequencing and composition lane. **New users:** start with [`QUICKSTART.md`](../QUICKSTART.md) and [`learning/README.md`](learning/README.md).

## Activated Surfaces

- `src/` as the checked-in pattern and bridge definition lane
- `examples/` as the smallest public pattern examples
- `scripts/run-groovebox-checks.sh` as the repo validation entrypoint
- `tests/` as the JSON and boundary validation lane
- `config/` as the checked-in non-secret config example lane

## Validation Contract

Run:

```bash
bash scripts/run-groovebox-checks.sh
```

This path verifies the required repo surfaces, checks source and example
pattern records, and validates the seeded Songscribe bridge lane.

## Operational requirements

- **Runtime:** Python 3 with dependencies used by `app/` and `tests/` (FastAPI,
  uvicorn, etc.).
- **Network:** Default UI binds **127.0.0.1** (see `scripts/run-groovebox-ui.sh`,
  overridable `PORT`). Optional Songscribe uses **127.0.0.1:3000** when Docker is
  running.
- **Filesystem:** For workspace browsing, keep `uDOS-groovebox` next to sibling
  repos if using `${family_root}` paths in `config/workspaces.json` (see
  [sound-library.md](sound-library.md)).
- **Validation:** `bash scripts/run-groovebox-checks.sh` before merge or release.

Full operator checklist: [product-checklist.md](developer-notes/product-checklist.md).

## GitHub Actions

The family reusable workflows in `fredporter/uDOS-dev` were retired when that
repository was deleted. The `family-policy-check.yml` caller then failed to load
and reported nothing, so the suite looked quiet instead of failed. The remaining
workflows are self-contained:

| Workflow | Triggers | Entrypoint |
| --- | --- | --- |
| `validate.yml` | push `main`; pull request `main`; dispatch | `scripts/run-groovebox-checks.sh` |
| `family-policy-check.yml` | push `main`; pull request `main`; dispatch | `scripts/check-family-policy.py` |

`promote.yml` and `release.yml` were pure calls into that retired repository and
were removed with it: Groovebox has no `develop` train and no publishing target
(`package.json` is private). Reinstate them as local jobs that call repository
scripts once a promotion branch or a distribution target exists.

## Boundary Rule

Groovebox does not own shell command dispatch, provider registration, network
API ownership, generic music transcription orchestration, or canonical runtime
contracts.
