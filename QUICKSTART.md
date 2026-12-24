# Groovebox — quick start (five minutes)

**Free, open-source** pattern groovebox for the MarkSmith family.
**Repository:** [github.com/fredporter/Groovebox](https://github.com/fredporter/Groovebox).

**Easy install (family hosts):** Sonic 0.1.0 one platform-detected
install link (GitHub Releases) — Linux `sonic_0.1.0_amd64.deb`
bootstrap, macOS interim `Sonic-0.1.0.command` launcher — then the
Setup Story and health proof. The 0.1.0 tag is pending gate 1, the
CmMint reference-USB boot test. Host roles: Dell = Linux host,
iMac = Apple host, MacBook = workstation. One canonical venv per
device (`~/Code/MarkSmith/backend/.venv`); family code runs from it
via `PYTHONPATH` — no per-repo venvs or alias symlinks.

## You need

- The canonical venv above (family hosts), or Python 3 with the
  packages in [`requirements.txt`](requirements.txt) for a standalone
  checkout. Do not create a per-repo venv on a family host.
- A modern **browser** (Chrome, Firefox, Safari, Edge).

> Known gap (2026-12-24): the dell-mint canonical venv does not yet
> carry `fastapi`/`uvicorn`, so the command below fails there with
> `ModuleNotFoundError` until those are added to the canonical venv
> (`uv add` in `MarkSmith/backend`). System Python on dell-mint does
> have them, but that is not the family route. The old
> `scripts/run-groovebox-ui.sh` launcher no longer exists in this
> repo; the uvicorn command below replaces it.

## Run the app

From the repo root:

```bash
PYTHONPATH=. ~/Code/MarkSmith/backend/.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8766
```

Open **http://127.0.0.1:8766/**.

Use the top nav: **Compose**, **Vault**, **Library**, **Status**.
Songscribe on port 3000 is optional; see
[`docs/GROOVEBOX_GETTING_STARTED.md`](docs/GROOVEBOX_GETTING_STARTED.md).

## Optional: validate the tree

```bash
bash scripts/run-groovebox-checks.sh
```

Note: that script calls `python3` and pip-installs from
`requirements.txt` if imports are missing, and runs `npm ci` if
`node_modules` is absent. On a family host, put the canonical venv
first so it does not mutate a system Python:
`PATH="$HOME/Code/MarkSmith/backend/.venv/bin:$PATH" bash scripts/run-groovebox-checks.sh`.

## Learn next

1. [`docs/GROOVEBOX_GETTING_STARTED.md`](docs/GROOVEBOX_GETTING_STARTED.md) — getting started
2. [`docs/README.md`](docs/README.md) — reference docs index
3. [`docs/DISTRIBUTION.md`](docs/DISTRIBUTION.md) — distribution / Sonic sibling-clone notes

Large **sample packs** belong under **`GROOVEBOX_AUDIO_ROOT`** or
**`$UDOS_LIBRARY_DIR/groovebox/`**, not in git.

## License

**MIT** — see [`LICENSE`](LICENSE).
