from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from agm.api import create_app
from agm.config import registry_from_data
from agm.store import MemoryStore


def _registry():
    records = []
    for name, tenant, project, scopes in (
        ("owner", "tenant-a", "project-a", ["admin"]),
        ("other-project", "tenant-a", "project-b", ["admin"]),
        ("other-tenant", "tenant-b", "project-a", ["admin"]),
        ("no-scope", "tenant-a", "project-a", []),
    ):
        records.append({
            "api_key": f"isolation-{name}-key-0123456789",
            "tenant_id": tenant,
            "writer_id": "writer-owner",
            "trust_tier": "trusted_agent",
            "project": project,
            "scopes": scopes,
        })
    return registry_from_data({"keys": records})


def _headers(name="owner"):
    return {"X-API-Key": f"isolation-{name}-key-0123456789"}


@pytest.fixture()
def api(tmp_path: Path):
    db_path = tmp_path / "isolation-matrix.db"
    app = create_app(
        db_path=str(db_path),
        key_registry=_registry(),
        store_factory=lambda: MemoryStore(str(db_path)),
    )
    with TestClient(app) as client:
        yield client


def test_every_authenticated_route_rejects_an_identity_without_scope(api: TestClient):
    # The only intentionally public route is /healthz. Every other route must
    # fail at its scope dependency before looking up or mutating a resource.
    assert api.get("/healthz").status_code == 200
    requests = [
        ("post", "/v1/memory", {"kind": "episode", "text": "blocked"}),
        ("post", "/v1/memory/retrieve", {"query": "blocked"}),
        ("post", "/v1/memory/unknown/supersede", {
            "item": {"kind": "episode", "text": "blocked"}, "reason": "test",
        }),
        ("get", "/v1/memory/history?entity=blocked", None),
        ("delete", "/v1/memory/unknown", None),
        ("post", "/v1/active/context", {"query": "blocked"}),
        ("post", "/v1/active/review", {"current_user_message": "blocked", "proposals": []}),
        ("post", "/v1/handoff", {"session_id": "blocked", "task_state": {"goal": "blocked"}}),
        ("post", "/v1/handoff/unknown/resume", {"target_model": "test", "token_budget": 20}),
        ("post", "/v1/handoff/unknown/readback", {
            "readback": {"goal": "test", "decisions": [], "open_items": []},
        }),
        ("get", "/v1/admin/audit", None),
        ("post", "/v1/admin/revoke", {"writer_id": "blocked"}),
        ("post", "/v1/sessions", {"label": "blocked"}),
        ("get", "/v1/sessions", None),
        ("post", "/v1/sessions/unknown/close", None),
        ("post", "/v1/connections", {
            "name": "blocked", "endpoint": "http://127.0.0.1:8765", "scopes": ["memory:read"],
        }),
        ("get", "/v1/connections", None),
        ("post", "/v1/connections/unknown/test", None),
        ("delete", "/v1/connections/unknown", None),
    ]
    for method, path, payload in requests:
        kwargs = {"headers": _headers("no-scope")}
        if payload is not None:
            kwargs["json"] = payload
        response = getattr(api, method)(path, **kwargs)
        assert response.status_code == 403, (method.upper(), path, response.status_code, response.text)


@pytest.mark.parametrize("identity", ["other-project", "other-tenant"])
def test_guessed_resource_ids_do_not_cross_project_or_tenant(api: TestClient, identity: str):
    written = api.post("/v1/memory", headers=_headers(), json={
        "kind": "fact", "entity": "private-owner", "attribute": "marker", "value": "private owner memory marker",
        "text": "private owner memory marker",
    })
    assert written.status_code == 200, written.text
    memory_id = written.json()["item_id"]

    session = api.post("/v1/sessions", headers=_headers(), json={"label": "owner-only session"})
    assert session.status_code == 200, session.text
    session_id = session.json()["id"]

    connection = api.post("/v1/connections", headers=_headers(), json={
        "name": "owner-only connection",
        "endpoint": "http://127.0.0.1:8765",
        "scopes": ["memory:read"],
    })
    assert connection.status_code == 200, connection.text
    connection_id = connection.json()["id"]

    packet = api.post("/v1/handoff", headers=_headers(), json={
        "session_id": "owner-session",
        "task_state": {"goal": "owner-only handoff marker"},
    })
    assert packet.status_code == 200, packet.text
    packet_id = packet.json()["id"]

    foreign = _headers(identity)
    assert api.get("/v1/memory/history?entity=private-owner", headers=foreign).json() == []
    retrieved = api.post("/v1/memory/retrieve", headers=foreign, json={
        "query": "private owner memory marker", "k": 10,
    })
    assert retrieved.status_code == 200, retrieved.text
    assert "private owner memory marker" not in str(retrieved.json())

    context = api.post("/v1/active/context", headers=foreign, json={"query": "what did the owner record?"})
    assert context.status_code == 200, context.text
    assert "private owner memory marker" not in str(context.json())

    assert api.delete(f"/v1/memory/{memory_id}", headers=foreign).status_code == 404
    supersede = api.post(f"/v1/memory/{memory_id}/supersede", headers=foreign, json={
        "item": {"kind": "episode", "text": "attempted cross-scope replacement"},
        "reason": "isolation test",
    })
    assert supersede.status_code == 404

    assert api.get("/v1/sessions", headers=foreign).json() == []
    assert api.post(f"/v1/sessions/{session_id}/close", headers=foreign).json() == {"closed": False}

    assert api.get("/v1/connections", headers=foreign).json() == []
    assert api.post(f"/v1/connections/{connection_id}/test", headers=foreign).status_code == 404
    assert api.delete(f"/v1/connections/{connection_id}", headers=foreign).json() == {"deleted": False}

    if identity == "other-tenant":
        resume = api.post(f"/v1/handoff/{packet_id}/resume", headers=foreign, json={
            "target_model": "test-model", "token_budget": 50,
        })
        assert resume.status_code == 404
        readback = api.post(f"/v1/handoff/{packet_id}/readback", headers=foreign, json={
            "readback": {"goal": "owner-only handoff marker", "decisions": [], "open_items": []},
        })
        assert readback.status_code == 404
    # Cross-project handoff isolation is intentionally not asserted here:
    # the packets table currently has no project column. It needs a reviewed
    # additive migration and a fail-closed policy for legacy packets first.
    foreign_audit = api.get("/v1/admin/audit", headers=foreign)
    assert foreign_audit.status_code == 200, foreign_audit.text
    foreign_rows = foreign_audit.json()
    # The foreign caller sees its own collection-read/failed-delete audit rows,
    # but never the owner's generated memory, session, connection or packet IDs.
    assert all(row["target_id"] == "collection" for row in foreign_rows)
    assert not any(row["action"] in {"memory.written", "memory.superseded", "handoff.saved"}
                   for row in foreign_rows)
