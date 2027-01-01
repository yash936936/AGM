import json

from fastapi.testclient import TestClient

from agm import desktop
from agm.api import create_app
from agm.config import ReloadingKeyRegistry


def test_ticket_is_single_use_and_connect_preserves_other_servers(tmp_path, monkeypatch):
    key = desktop._owner_key(tmp_path)
    target = tmp_path / "app" / "mcp.json"
    target.parent.mkdir()
    target.write_text(json.dumps({"mcpServers": {"other": {"command": "x"}}}), encoding="utf-8")
    monkeypatch.setattr(desktop, "agent_configs", lambda: {"cursor": ("Cursor", target)})
    app = create_app(db_path=str(tmp_path / "m.db"),
                     key_registry=ReloadingKeyRegistry(tmp_path / "agm.keys.json"), setup_owner_key=key)
    with TestClient(app) as client:
        owner = {"X-API-Key": key}
        ticket = client.post("/v1/setup/ticket", headers=owner).json()["ticket"]
        assert client.post("/v1/setup/exchange", json={"ticket": ticket}).json()["api_key"] == key
        assert client.post("/v1/setup/exchange", json={"ticket": ticket}).status_code == 403
        assert client.post("/v1/setup/ticket").status_code == 403
        assert client.post("/v1/setup/apps/cursor/connect", headers=owner).status_code == 200
        servers = json.loads(target.read_text(encoding="utf-8"))["mcpServers"]
        token = servers["agm"]["env"]["AGM_API_KEY"]
        assert servers["other"] == {"command": "x"} and token.startswith("agms_")
        assert client.post("/v1/setup/apps/cursor/connect", headers={"X-API-Key": token}).status_code == 403
        target.write_text("{broken", encoding="utf-8")
        assert client.post("/v1/setup/apps/cursor/connect", headers=owner).status_code == 409
        assert target.read_text(encoding="utf-8") == "{broken"


def test_unwritable_standard_folder_falls_back(tmp_path, monkeypatch):
    blocker = tmp_path / "blocked"
    blocker.write_text("a file, so no folder can be created under it", encoding="utf-8")
    monkeypatch.delenv("AGM_HOME", raising=False)
    monkeypatch.setattr(desktop, "data_dir_candidates", lambda: [blocker / "AGM", tmp_path / "fallback"])
    assert desktop.data_dir() == tmp_path / "fallback"
    (tmp_path / "fallback" / "owner.key").write_text("k", encoding="utf-8")
    monkeypatch.setattr(desktop, "data_dir_candidates", lambda: [tmp_path / "new", tmp_path / "fallback"])
    assert desktop.data_dir() == tmp_path / "fallback"
