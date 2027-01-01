# SPDX-License-Identifier: Apache-2.0
"""The double-click app: first-run setup, local server, one-click agent connection."""

import json
import os
import secrets
import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path

PORT = int(os.environ.get("AGM_PORT", "8765"))
URL = f"http://127.0.0.1:{PORT}"
TOKEN_HOURS = 24 * 90


def data_dir_candidates() -> list[Path]:
    if sys.platform == "win32":
        standard = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local") / "AGM"
    elif sys.platform == "darwin":
        standard = Path.home() / "Library" / "Application Support" / "AGM"
    else:
        standard = Path.home() / ".local" / "share" / "agm"
    beside = Path(sys.executable).resolve().parent / "agm-data"
    return [standard, Path.home() / ".agm"] + ([beside] if getattr(sys, "frozen", False) else [])


def _writable(folder: Path) -> bool:
    try:
        folder.mkdir(parents=True, exist_ok=True)
        probe = folder / f".probe-{os.getpid()}"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink()
        return True
    except OSError:
        return False


def data_dir() -> Path:
    """Some PCs deny writes to AppData, so fall back instead of failing to start."""
    if os.environ.get("AGM_HOME"):
        return Path(os.environ["AGM_HOME"])
    candidates = data_dir_candidates()
    for folder in candidates:  # keep using wherever memories already live
        try:
            if (folder / "owner.key").exists():
                return folder
        except OSError:
            continue
    for folder in candidates:
        if _writable(folder):
            return folder
    raise PermissionError("AGM cannot write to any of: " + "; ".join(map(str, candidates)))


def mcp_launch() -> dict[str, object]:
    args = ["serve-mcp"] if getattr(sys, "frozen", False) else ["-m", "agm", "serve-mcp"]
    return {"command": sys.executable, "args": args}


def agent_configs() -> dict[str, tuple[str, Path]]:
    home = Path.home()
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA", home))
    elif sys.platform == "darwin":
        base = home / "Library" / "Application Support"
    else:
        base = home / ".config"
    return {"claude": ("Claude Desktop", base / "Claude" / "claude_desktop_config.json"),
            "cursor": ("Cursor", home / ".cursor" / "mcp.json")}


def write_agent_config(path: Path, token: str) -> None:
    """Add only the agm entry; keep everything else, and back up what was there."""
    config = {}
    if path.exists() and path.read_text(encoding="utf-8-sig").strip():
        text = path.read_text(encoding="utf-8-sig")
        config = json.loads(text)  # an unreadable file is left untouched
        if not isinstance(config, dict) or not isinstance(config.get("mcpServers", {}), dict):
            raise ValueError("unexpected configuration layout")
        path.with_name(path.name + ".agm-backup").write_text(text, encoding="utf-8")
    config.setdefault("mcpServers", {})["agm"] = {
        **mcp_launch(), "env": {"AGM_BASE_URL": URL, "AGM_API_KEY": token, "AGM_HOME": str(data_dir())}}
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".agm-tmp")
    temporary.write_text(json.dumps(config, indent=2), encoding="utf-8")
    os.replace(temporary, path)


def register_setup_routes(app, owner_key: str) -> None:
    from fastapi import HTTPException, Request
    from pydantic import BaseModel

    from .config import key_digest
    from .hub_state import close_session, create_session, list_sessions
    from .session_tokens import check_token_request, issue_token

    tickets: dict[str, float] = {}

    class Ticket(BaseModel):
        ticket: str

    def require_owner(request: Request):
        given = request.headers.get("x-api-key", "")
        if not secrets.compare_digest(given.encode(), owner_key.encode()):
            raise HTTPException(status_code=403, detail="Only the owner of this computer's AGM can do that.")
        identity = app.state.key_registry.authenticate(given)
        if identity is None:
            raise HTTPException(status_code=401, detail="Owner key is no longer valid.")
        return identity

    @app.post("/v1/setup/ticket")
    async def new_ticket(request: Request):
        require_owner(request)
        ticket = secrets.token_urlsafe(32)
        tickets[key_digest(ticket)] = time.monotonic() + 120
        return {"ticket": ticket}

    @app.post("/v1/setup/exchange")
    async def exchange(body: Ticket):
        if tickets.pop(key_digest(body.ticket), 0) < time.monotonic():
            raise HTTPException(status_code=403, detail="Sign-in link expired. Open AGM again.")
        return {"api_key": owner_key}

    @app.get("/v1/setup/apps")
    async def apps(request: Request):
        require_owner(request)
        out = []
        for app_id, (name, path) in agent_configs().items():
            try:
                connected = "agm" in json.loads(path.read_text(encoding="utf-8-sig")).get("mcpServers", {})
            except (OSError, ValueError, AttributeError):
                connected = False
            out.append({"id": app_id, "name": name, "found": path.parent.is_dir(), "connected": connected})
        return out

    @app.post("/v1/setup/apps/{app_id}/connect")
    async def connect(app_id: str, request: Request):
        identity = require_owner(request)
        if app_id not in agent_configs():
            raise HTTPException(status_code=404, detail="Unknown application.")
        name, path = agent_configs()[app_id]
        conn = app.state.store.conn
        for old in list_sessions(conn, identity.ctx, limit=100):
            if old["label"] == app_id and old["status"] == "active":
                close_session(conn, identity.ctx, old["id"])
        scopes = check_token_request(identity, None, TOKEN_HOURS)
        session = create_session(conn, identity.ctx, app_id)
        token = issue_token(conn, identity, session["id"], scopes, TOKEN_HOURS)["token"]
        try:
            write_agent_config(path, str(token))
        except (OSError, ValueError) as exc:
            close_session(conn, identity.ctx, session["id"])
            raise HTTPException(status_code=409, detail=f"Could not update {path}. It was not changed.") from exc
        return {"name": name, "path": str(path)}


def _healthy() -> bool:
    try:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(URL + "/healthz", timeout=1) as response:
            return b'"ok"' in response.read(200)
    except OSError:
        return False


def _owner_key(home: Path) -> str:
    from .bootstrap import bootstrap_owner

    secret = home / "owner.key"
    if not secret.exists():
        home.mkdir(parents=True, exist_ok=True)
        key = bootstrap_owner(home / "agm.keys.json", tenant_id="local", writer_id="owner", project="default")
        secret.write_text(key, encoding="utf-8")
        os.chmod(secret, 0o600)
    return secret.read_text(encoding="utf-8").strip()


def _open_dashboard(key: str) -> None:
    request = urllib.request.Request(URL + "/v1/setup/ticket", data=b"", method="POST", headers={"X-API-Key": key})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(request, timeout=5) as response:
        webbrowser.open(f"{URL}/#setup={json.load(response)['ticket']}")


def serve(open_browser: bool = True) -> int:
    import threading

    import uvicorn

    from .api import create_app
    from .config import ReloadingKeyRegistry

    home = data_dir()
    key = _owner_key(home)
    if _healthy():  # already running: just open a new signed-in tab
        if open_browser:
            _open_dashboard(key)
        return 0
    bundled = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[2] / "ui" / "dist"))
    ui = bundled / "ui" if getattr(sys, "frozen", False) else bundled
    app = create_app(db_path=str(home / "agm.db"), key_registry=ReloadingKeyRegistry(home / "agm.keys.json"),
                     ui_dir=ui, setup_owner_key=key)

    def when_ready() -> None:
        for _ in range(100):
            if _healthy():
                _open_dashboard(key)
                return
            time.sleep(0.1)

    if open_browser:
        threading.Thread(target=when_ready, daemon=True).start()
    print("AGM is running. Keep this window open; close it to stop AGM.", flush=True)
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="warning")
    return 0


def ensure_server() -> None:
    """Used by the MCP process, so agents work even if the app was not opened first."""
    if _healthy():
        return
    command = [sys.executable, "background"] if getattr(sys, "frozen", False) else [sys.executable, "-m", "agm", "app", "--no-browser"]
    flags = {"creationflags": 0x00000008 | 0x00000200} if sys.platform == "win32" else {"start_new_session": True}
    subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **flags)
    for _ in range(100):
        if _healthy():
            return
        time.sleep(0.2)
