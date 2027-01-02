from __future__ import annotations

import json
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app.bootstrap_status import bootstrap_status
from app.event_envelope import build_snackbar_envelope
from app.export_store import save_export_file
from app.exports import build_midi_export, build_midi_file, build_mml_export, build_musicxml_export, build_notation_export, build_wav_file
from app.pattern_library import get_pattern, load_library, save_pattern_document
from app.patterns import build_pattern_document, compile_pattern_document, compile_pattern_from_document, slugify
from app.playback import build_playback_preview
from app.session_store import list_sessions, save_session
from app.songscribe import songscribe_status
from app.songscribe_docker import (
    docker_cli_available,
    docker_control_enabled,
    docker_status_payload,
    loopback_client_ok,
    songscribe_compose_file,
    songscribe_docker_start,
    songscribe_docker_stop,
)
from app.songscribe_runtime import songscribe_runtime_start, songscribe_runtime_status, songscribe_runtime_stop
from app.spec_parser import parse_markdown_spec
from app.spool_writer import read_spool_events
from app.workspaces import list_tree, load_workspace_config, read_file, write_file


REPO_ROOT = Path(__file__).resolve().parents[1]
STATIC_ROOT = REPO_ROOT / "app" / "static"
INTERCHANGE_ROOT = REPO_ROOT / "interchange"


def _read_app_version() -> str:
    vpath = REPO_ROOT / "VERSION"
    if vpath.is_file():
        line = vpath.read_text(encoding="utf-8").strip().splitlines()
        if line:
            return line[0].strip()
    return "1.0.0"


APP_VERSION = _read_app_version()


def _load_interchange_json(name: str) -> dict[str, object]:
    path = INTERCHANGE_ROOT / name
    if not path.is_file():
        raise HTTPException(status_code=404, detail=f"Missing interchange/{name}")
    return json.loads(path.read_text(encoding="utf-8"))


app = FastAPI(title="Groovebox", version=APP_VERSION)
app.mount("/static", StaticFiles(directory=STATIC_ROOT), name="static")
# Vite emits /assets/* from the hosted index. Serve that folder so the
# FastAPI page can load the built UI.
if (STATIC_ROOT / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=STATIC_ROOT / "assets"), name="assets")


class MarkdownPayload(BaseModel):
    markdown: str


class WorkspaceWritePayload(BaseModel):
    root_id: str
    path: str
    content: str


class SessionSavePayload(BaseModel):
    name: str
    markdown: str


class PatternSavePayload(BaseModel):
    name: str
    markdown: str


# ── Health & Bootstrap ────────────────────────────────────────────


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "groovebox", "version": APP_VERSION}


@app.get("/api/bootstrap/status")
def bootstrap() -> dict[str, object]:
    """Songscribe + Docker hints from startup (env set by run-groovebox-ui.sh) and live status."""
    return bootstrap_status(REPO_ROOT)


# ── Songscribe Docker Control ─────────────────────────────────────


@app.get("/api/songscribe/docker")
def songscribe_docker_info(request: Request) -> dict[str, object]:
    """Whether this browser session may start/stop Songscribe via docker compose (loopback only)."""
    host = request.client.host if request.client else None
    base = docker_status_payload(REPO_ROOT)
    can = (
        docker_control_enabled()
        and loopback_client_ok(host)
        and docker_cli_available()
        and bool(base.get("compose_exists"))
    )
    return {**base, "loopback_client": host, "loopback_ok": loopback_client_ok(host), "can_control": can}


def _assert_can_control_songscribe_docker(request: Request) -> None:
    if not docker_control_enabled():
        raise HTTPException(status_code=403, detail="Docker control disabled (GROOVEBOX_DOCKER_CONTROL=0)")
    host = request.client.host if request.client else None
    if not loopback_client_ok(host):
        raise HTTPException(
            status_code=403,
            detail="Docker control only allowed from loopback; bind Groovebox to 127.0.0.1",
        )
    if not docker_cli_available():
        raise HTTPException(status_code=503, detail="docker CLI not found on PATH")
    if not songscribe_compose_file(REPO_ROOT).is_file():
        raise HTTPException(status_code=404, detail="containers/songscribe/docker-compose.yml not found")


@app.post("/api/songscribe/docker/start")
def songscribe_docker_start_route(request: Request) -> dict[str, object]:
    _assert_can_control_songscribe_docker(request)
    result = songscribe_docker_start(REPO_ROOT)
    ok = bool(result.get("ok"))
    return {
        **result,
        "snackbar": build_snackbar_envelope(
            "Songscribe Docker started" if ok else "Songscribe Docker failed to start",
            source="skill:groovebox_songscribe_docker_start",
            module="songscribe.docker",
            level="info" if ok else "error",
            type="success" if ok else "error",
            tags=["songscribe", "docker", "start"],
        ),
    }


@app.post("/api/songscribe/docker/stop")
def songscribe_docker_stop_route(request: Request) -> dict[str, object]:
    _assert_can_control_songscribe_docker(request)
    result = songscribe_docker_stop(REPO_ROOT)
    ok = bool(result.get("ok"))
    return {
        **result,
        "snackbar": build_snackbar_envelope(
            "Songscribe Docker stopped" if ok else "Songscribe Docker failed to stop",
            source="skill:groovebox_songscribe_docker_stop",
            module="songscribe.docker",
            level="info" if ok else "error",
            type="success" if ok else "error",
            tags=["songscribe", "docker", "stop"],
        ),
    }


@app.get("/api/songscribe/runtime")
def songscribe_runtime_info() -> dict[str, object]:
    return songscribe_runtime_status(REPO_ROOT)


def _runtime_snackbar(result: dict[str, object], action: str, mode: str) -> dict[str, object]:
    """SnackMachine envelope for a runtime start/stop result (ok-driven type)."""
    ok = result.get("ok")
    mode_label = str(result.get("runtime_mode") or mode)
    if ok:
        return build_snackbar_envelope(
            f"Songscribe runtime {action} ({mode_label})",
            source=f"skill:groovebox_songscribe_runtime_{action}",
            module="songscribe.runtime",
            level="info",
            type="success" if action == "started" else "info",
            tags=["songscribe", "runtime", action, mode_label],
        )
    if ok is False:
        return build_snackbar_envelope(
            f"Songscribe runtime {action} failed ({mode_label}): {result.get('detail') or result.get('status') or 'unknown error'}",
            source=f"skill:groovebox_songscribe_runtime_{action}",
            module="songscribe.runtime",
            level="error",
            type="error",
            tags=["songscribe", "runtime", action, mode_label],
        )
    return build_snackbar_envelope(
        f"Songscribe runtime {action} ({mode_label})",
        source=f"skill:groovebox_songscribe_runtime_{action}",
        module="songscribe.runtime",
        level="info",
        type="info",
        tags=["songscribe", "runtime", action, mode_label],
    )


@app.post("/api/songscribe/runtime/start")
def songscribe_runtime_start_route(request: Request, mode: str = "local") -> dict[str, object]:
    if mode.lower() in ("docker", "auto"):
        _assert_can_control_songscribe_docker(request)
    result = songscribe_runtime_start(REPO_ROOT, mode=mode)
    return {**result, "snackbar": _runtime_snackbar(result, "started", mode)}


@app.post("/api/songscribe/runtime/stop")
def songscribe_runtime_stop_route(request: Request, mode: str = "local") -> dict[str, object]:
    if mode.lower() in ("docker", "auto"):
        _assert_can_control_songscribe_docker(request)
    result = songscribe_runtime_stop(REPO_ROOT, mode=mode)
    return {**result, "snackbar": _runtime_snackbar(result, "stopped", mode)}


# ── Workspaces ────────────────────────────────────────────────────


@app.get("/api/workspaces")
def workspaces() -> dict[str, object]:
    return {"roots": load_workspace_config()}


@app.get("/api/workspaces/roots")
def workspaces_roots() -> dict[str, object]:
    """Alias for /api/workspaces — returns workspace roots for the surface UI."""
    return {"roots": load_workspace_config()}


@app.get("/api/workspaces/tree")
def workspace_tree(root_id: str, path: str = "") -> dict[str, object]:
    try:
        return list_tree(root_id, path)
    except KeyError:
        raise HTTPException(status_code=404, detail="Unknown workspace root")
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Path not found")
    except NotADirectoryError:
        raise HTTPException(status_code=400, detail="Path is not a directory")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid path")


@app.get("/api/workspaces/file")
def workspace_file(root_id: str, path: str) -> dict[str, object]:
    try:
        return read_file(root_id, path)
    except KeyError:
        raise HTTPException(status_code=404, detail="Unknown workspace root")
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="File not found")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid path")


@app.put("/api/workspaces/file")
def workspace_file_write(payload: WorkspaceWritePayload) -> dict[str, object]:
    try:
        return write_file(payload.root_id, payload.path, payload.content)
    except KeyError:
        raise HTTPException(status_code=404, detail="Unknown workspace root")
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid path")


# ── Patterns ──────────────────────────────────────────────────────


@app.get("/api/patterns")
def patterns() -> dict[str, object]:
    return {"library": load_library()}


@app.get("/api/patterns/{pattern_id}")
def pattern_detail(pattern_id: str) -> dict[str, object]:
    try:
        payload = get_pattern(pattern_id)
        compiled = compile_pattern_from_document(payload["document"])
        return {
            **payload,
            "compiled": compiled,
            "playback": build_playback_preview(compiled),
        }
    except KeyError:
        raise HTTPException(status_code=404, detail="Unknown pattern")
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Pattern document not found")


@app.post("/api/patterns/save")
def pattern_save(payload: PatternSavePayload) -> dict[str, object]:
    parsed = parse_markdown_spec(payload.markdown)
    document = build_pattern_document(parsed)
    if payload.name.strip():
        document["name"] = payload.name.strip()
        document["pattern_id"] = slugify(payload.name.strip())
    saved = save_pattern_document(document)
    compiled = compile_pattern_from_document(document)
    return {
        **saved,
        "compiled": compiled,
        "playback": build_playback_preview(compiled),
    }


# ── Spec / Compile / Playback ─────────────────────────────────────


@app.post("/api/spec/parse")
def spec_parse(payload: MarkdownPayload) -> dict[str, object]:
    return parse_markdown_spec(payload.markdown)


@app.post("/api/playback/preview")
def playback_preview(payload: MarkdownPayload) -> dict[str, object]:
    parsed = parse_markdown_spec(payload.markdown)
    compiled = compile_pattern_document(parsed)
    return build_playback_preview(compiled)


@app.post("/api/spec/compile")
def spec_compile(payload: MarkdownPayload) -> dict[str, object]:
    parsed = parse_markdown_spec(payload.markdown)
    return compile_pattern_document(parsed)


# ── Exports ───────────────────────────────────────────────────────


def _export_file_snackbar(format_name: str, pattern_id: str, saved: dict[str, object]) -> dict[str, object]:
    """SnackMachine envelope for a completed file export."""
    return build_snackbar_envelope(
        f"{format_name.upper()} export complete: {saved.get('path')}",
        source=f"skill:groovebox_export_{format_name}",
        module="export",
        level="info",
        type="success",
        tags=["export", format_name, str(pattern_id)],
    )


@app.post("/api/exports/midi")
def midi_export(payload: MarkdownPayload) -> dict[str, object]:
    parsed = parse_markdown_spec(payload.markdown)
    compiled = compile_pattern_document(parsed)
    playback = build_playback_preview(compiled)
    return build_midi_export(compiled, playback)


@app.post("/api/exports/midi/file")
def midi_export_file(payload: MarkdownPayload) -> dict[str, object]:
    parsed = parse_markdown_spec(payload.markdown)
    compiled = compile_pattern_document(parsed)
    playback = build_playback_preview(compiled)
    saved = save_export_file(f"{compiled['pattern_id']}.mid", build_midi_file(compiled, playback))
    return {
        "schema": "udos-groovebox-midi-file/v0",
        "format": "midi-file",
        "pattern_id": compiled["pattern_id"],
        "title": compiled["title"],
        "tempo": compiled["tempo"],
        **saved,
        "snackbar": _export_file_snackbar("midi", str(compiled["pattern_id"]), saved),
    }


@app.post("/api/exports/wav/file")
def wav_export_file(payload: MarkdownPayload) -> dict[str, object]:
    parsed = parse_markdown_spec(payload.markdown)
    compiled = compile_pattern_document(parsed)
    playback = build_playback_preview(compiled)
    saved = save_export_file(f"{compiled['pattern_id']}.wav", build_wav_file(compiled, playback))
    return {
        "schema": "udos-groovebox-wav-file/v0",
        "format": "wav-file",
        "pattern_id": compiled["pattern_id"],
        "title": compiled["title"],
        "tempo": compiled["tempo"],
        **saved,
        "snackbar": _export_file_snackbar("wav", str(compiled["pattern_id"]), saved),
    }


@app.post("/api/exports/notation/file")
def notation_export_file(payload: MarkdownPayload) -> dict[str, object]:
    parsed = parse_markdown_spec(payload.markdown)
    compiled = compile_pattern_document(parsed)
    notation = build_notation_export(compiled)
    saved = save_export_file(f"{compiled['pattern_id']}.notation.txt", notation["notation"].encode("utf-8"))
    return {
        "schema": "udos-groovebox-notation-file/v0",
        "format": "notation-file",
        "pattern_id": compiled["pattern_id"],
        "title": compiled["title"],
        **saved,
        "snackbar": _export_file_snackbar("notation", str(compiled["pattern_id"]), saved),
    }


@app.post("/api/exports/mml/file")
def mml_export_file(payload: MarkdownPayload) -> dict[str, object]:
    parsed = parse_markdown_spec(payload.markdown)
    compiled = compile_pattern_document(parsed)
    export = build_mml_export(compiled)
    saved = save_export_file(
        f"{compiled['pattern_id']}.mml.txt",
        ("\n".join(track["mml"] for track in export["tracks"]) + "\n").encode("utf-8"),
    )
    return {
        "schema": "udos-groovebox-mml-file/v0",
        "format": "mml-file",
        "pattern_id": compiled["pattern_id"],
        "title": compiled["title"],
        **saved,
        "snackbar": _export_file_snackbar("mml", str(compiled["pattern_id"]), saved),
    }


@app.post("/api/exports/musicxml/file")
def musicxml_export_file(payload: MarkdownPayload) -> dict[str, object]:
    parsed = parse_markdown_spec(payload.markdown)
    compiled = compile_pattern_document(parsed)
    export = build_musicxml_export(compiled)
    saved = save_export_file(
        f"{compiled['pattern_id']}.musicxml",
        (export["musicxml"] + "\n").encode("utf-8"),
    )
    return {
        "schema": "udos-groovebox-musicxml-file/v0",
        "format": "musicxml-file",
        "pattern_id": compiled["pattern_id"],
        "title": compiled["title"],
        **saved,
        "snackbar": _export_file_snackbar("musicxml", str(compiled["pattern_id"]), saved),
    }


# ── Songscribe Status & Bridge ────────────────────────────────────


@app.get("/api/songscribe/status")
def songscribe() -> dict[str, object]:
    return songscribe_status(REPO_ROOT)


@app.post("/api/songscribe/bridge")
def songscribe_bridge(payload: MarkdownPayload) -> dict[str, object]:
    parsed = parse_markdown_spec(payload.markdown)
    compiled = compile_pattern_document(parsed)
    return {
        "songscribe": songscribe_status(REPO_ROOT),
        "pattern": compiled,
        "playback": build_playback_preview(compiled),
    }


# ── Songscribe Proxy (for in-tab transcription) ───────────────────
#
# Registered only after every local /api/songscribe/* route. FastAPI matches in
# registration order, so a catch-all declared earlier swallows /status, /bridge
# and the Docker/runtime endpoints, then tries to proxy them and answers 502 when
# the optional backend is absent.


@app.api_route("/api/songscribe/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "HEAD"])
async def songscribe_proxy(request: Request, path: str):
    """Proxy requests to the Songscribe backend (127.0.0.1:3000)."""
    target_url = f"http://127.0.0.1:3000/{path}"
    query = str(request.query_params)
    if query:
        target_url += f"?{query}"

    body = await request.body()
    headers = dict(request.headers)
    # Remove hop-by-hop headers
    for hop in ("host", "connection", "content-length", "transfer-encoding"):
        headers.pop(hop, None)

    try:
        async with httpx.AsyncClient(timeout=180.0) as client:
            resp = await client.request(
                method=request.method,
                url=target_url,
                headers=headers,
                content=body,
            )
        return JSONResponse(
            content=resp.json() if resp.headers.get("content-type", "").startswith("application/json") else resp.text,
            status_code=resp.status_code,
            headers=dict(resp.headers),
        )
    except httpx.ConnectError:
        raise HTTPException(status_code=502, detail="Songscribe backend not reachable on 127.0.0.1:3000")
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Songscribe backend timed out")


# ── Sessions ──────────────────────────────────────────────────────


@app.get("/api/sessions")
def sessions() -> dict[str, object]:
    return {"sessions": list_sessions()}


@app.post("/api/sessions/save")
def session_save(payload: SessionSavePayload) -> dict[str, object]:
    parsed = parse_markdown_spec(payload.markdown)
    compiled = compile_pattern_document(parsed)
    return save_session(payload.name, compiled)


# ── MCP Tool Discovery ────────────────────────────────────────────


@app.get("/api/mcp/tools")
def mcp_tools() -> dict[str, object]:
    """MCP tool discovery endpoint — serves the static Groovebox manifest."""
    manifest_path = REPO_ROOT / "backend" / "mcp" / "mcp-groovebox-manifest.json"
    if not manifest_path.is_file():
        raise HTTPException(status_code=404, detail="MCP manifest not found")
    return json.loads(manifest_path.read_text(encoding="utf-8"))


# ── Interchange / USXD ────────────────────────────────────────────


@app.get("/api/interchange/surface-document")
def interchange_surface_document() -> dict[str, object]:
    """UniversalSurfaceXD-style surface-document JSON for lab composer handoff."""
    return _load_interchange_json("surface-groovebox-shell.json")


@app.get("/api/usxd/surface")
def usxd_surface() -> dict[str, object]:
    """Portable usxd/0.1 surface stub; validate in uDosGo or USXD tooling."""
    return _load_interchange_json("usxd-groovebox-panel.json")


# ── Diagnostics ────────────────────────────────────────────────────


@app.get("/api/diagnostics/events")
def diagnostics_events(limit: int = 50) -> dict[str, object]:
    return {"events": read_spool_events(limit)}


# ── Index / SPA ───────────────────────────────────────────────────


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC_ROOT / "index.html")


# ── Surface Registry ──────────────────────────────────────────────


@app.get("/api/surfaces")
def surfaces() -> dict[str, object]:
    """Surface registry for UI-Hub discovery — Groovebox now includes Songscribe as a tab."""
    ss = songscribe_status(REPO_ROOT)
    return {
        "surfaces": [
            {
                "id": "groovebox",
                "name": "Groovebox",
                "subtitle": "Music Production + Songscribe",
                "description": "Vault-driven music specs, Songscribe transcription tab, and backend-timed playback in one local surface.",
                "port": 8888,
                "color": "#d4a800",
                "icon": "bi-music-note-beamed",
                "status": "running",
                "features": ["composer", "vault", "library", "songscribe"],
            },
        ]
    }
