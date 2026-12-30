from __future__ import annotations

import json
import sqlite3

import pytest

from agm import Ctx, MemoryStore
from agm.hub_state import (
    append_memory_audit, close_session, create_connection, create_session, delete_connection,
    ensure_hub_schema, list_admin_audit, list_connections, list_sessions, test_connection as probe_connection,
)


def _ctx(tenant="tenant-a", project="project-a", writer="writer-a"):
    return Ctx(tenant_id=tenant, writer_id=writer, tier="human_verified", project=project)


def test_session_lifecycle_is_persistent_and_scoped(tmp_path):
    path = str(tmp_path / "hub-sessions.db")
    owner = _ctx()
    foreign = _ctx(tenant="tenant-b")
    with MemoryStore(path) as store:
        created = create_session(store.conn, owner, "work session")
        assert created["status"] == "active"
        assert len(list_sessions(store.conn, owner)) == 1
        assert list_sessions(store.conn, foreign) == []
        assert close_session(store.conn, foreign, created["id"]) is False
        assert close_session(store.conn, owner, created["id"]) is True
        assert close_session(store.conn, owner, created["id"]) is False
        row = list_sessions(store.conn, owner)[0]
        assert row["status"] == "closed"
        assert row["closed_at"] is not None
    with MemoryStore(path) as reopened:
        assert list_sessions(reopened.conn, owner)[0]["id"] == created["id"]


def test_session_limit_and_label_are_validated(tmp_path):
    with MemoryStore(str(tmp_path / "hub-session-validation.db")) as store:
        with pytest.raises(ValueError, match="label"):
            create_session(store.conn, _ctx(), "x" * 121)
        for invalid in (0, -1, 201, True, 1.5, "2"):
            with pytest.raises(ValueError, match="limit"):
                list_sessions(store.conn, _ctx(), limit=invalid)


def test_connection_registry_is_scoped_and_stores_metadata_only(tmp_path):
    with MemoryStore(str(tmp_path / "hub-connections.db")) as store:
        ctx = _ctx()
        foreign = _ctx(tenant="tenant-b")
        created = create_connection(
            store.conn, ctx, name="local-agent", endpoint="http://127.0.0.1:8765",
            scopes=["memory:read", "memory:write"],
        )
        assert created["transport"] == "rest"
        assert created["scopes"] == ["memory:read", "memory:write"]
        assert list_connections(store.conn, ctx)[0]["id"] == created["id"]
        assert list_connections(store.conn, foreign) == []
        serialized = json.dumps(list_connections(store.conn, ctx))
        assert "token" not in serialized.lower()
        assert "password" not in serialized.lower()
        assert delete_connection(store.conn, foreign, created["id"]) is False
        assert delete_connection(store.conn, ctx, created["id"]) is True


@pytest.mark.parametrize("endpoint", [
    "https://127.0.0.1:8765",
    "http://example.com",
    "http://127.0.0.1:8765/admin",
    "http://user:password@127.0.0.1:8765",
    "http://127.0.0.1:8765?token=secret",
])
def test_connection_endpoint_rejects_non_loopback_or_ambiguous_urls(tmp_path, endpoint):
    with MemoryStore(str(tmp_path / "hub-connection-invalid.db")) as store:
        with pytest.raises(ValueError):
            create_connection(store.conn, _ctx(), name="unsafe", endpoint=endpoint)


def test_connection_scopes_are_least_privilege_and_validated(tmp_path):
    with MemoryStore(str(tmp_path / "hub-connection-scopes.db")) as store:
        with pytest.raises(ValueError, match="scopes"):
            create_connection(
                store.conn, _ctx(), name="too-powerful",
                endpoint="http://127.0.0.1:8765", scopes=["admin"],
            )


def test_connection_diagnostics_fail_closed_for_unreachable_loopback(tmp_path):
    with MemoryStore(str(tmp_path / "hub-connection-test.db")) as store:
        created = create_connection(
            store.conn, _ctx(), name="offline", endpoint="http://127.0.0.1:1",
        )
        result = probe_connection(store.conn, _ctx(), str(created["id"]), timeout=0.1)
        assert result["ok"] is False
        assert result["error"] == "could not reach loopback health endpoint"
        assert isinstance(result["latency_ms"], float)
        with pytest.raises(KeyError, match="connection not found"):
            probe_connection(store.conn, _ctx(tenant="foreign"), str(created["id"]))


def test_session_and_connection_records_are_isolated_by_project_and_writer(tmp_path):
    with MemoryStore(str(tmp_path / "hub-full-scope.db")) as store:
        owner = _ctx()
        other_project = _ctx(project="project-b")
        other_writer = _ctx(writer="writer-b")
        session = create_session(store.conn, owner, "private session")
        connection = create_connection(
            store.conn, owner, name="private agent", endpoint="http://127.0.0.1:8765",
        )

        assert list_sessions(store.conn, other_project) == []
        assert list_sessions(store.conn, other_writer) == []
        assert close_session(store.conn, other_project, session["id"]) is False
        assert close_session(store.conn, other_writer, session["id"]) is False
        assert list_connections(store.conn, other_project) == []
        assert list_connections(store.conn, other_writer) == []
        assert delete_connection(store.conn, other_project, connection["id"]) is False
        assert delete_connection(store.conn, other_writer, connection["id"]) is False
        assert list_sessions(store.conn, owner)[0]["status"] == "active"
        assert list_connections(store.conn, owner)[0]["id"] == connection["id"]


def test_connection_scopes_reject_string_instead_of_iterating_characters(tmp_path):
    with MemoryStore(str(tmp_path / "hub-connection-scope-type.db")) as store:
        with pytest.raises(ValueError, match="scopes"):
            create_connection(
                store.conn, _ctx(), name="invalid-scope-type",
                endpoint="http://127.0.0.1:8765", scopes="memory:read",
            )


@pytest.mark.parametrize("scopes", [
    [],
    "",
    "memory:read",
    3,
    ["memory:read", None],
    [["memory:read"]],
])
def test_connection_scopes_reject_empty_or_malformed_values(tmp_path, scopes):
    with MemoryStore(str(tmp_path / "hub-connection-scope-invalid.db")) as store:
        with pytest.raises(ValueError, match="scopes"):
            create_connection(
                store.conn, _ctx(), name="invalid-scopes",
                endpoint="http://127.0.0.1:8765", scopes=scopes,
            )


@pytest.mark.parametrize("timeout", [0, -1, True, float("inf"), float("nan"), "1"])
def test_connection_diagnostic_timeout_must_be_finite_and_positive(tmp_path, timeout):
    with MemoryStore(str(tmp_path / "hub-connection-timeout.db")) as store:
        created = create_connection(
            store.conn, _ctx(), name="timeout-validation",
            endpoint="http://127.0.0.1:1",
        )
        with pytest.raises(ValueError, match="timeout"):
            probe_connection(
                store.conn, _ctx(), str(created["id"]), timeout=timeout,
            )



def test_connection_admin_actions_are_audited_and_scoped(tmp_path):
    with MemoryStore(str(tmp_path / "hub-admin-audit.db")) as store:
        owner = _ctx()
        foreign_tenant = _ctx(tenant="tenant-b")
        foreign_project = _ctx(project="project-b")
        created = create_connection(
            store.conn, owner, name="audit-target", endpoint="http://127.0.0.1:1",
            scopes=["memory:read"],
        )
        tested = probe_connection(store.conn, owner, created["id"], timeout=0.1)
        assert tested["ok"] is False
        assert delete_connection(store.conn, owner, created["id"]) is True

        records = list_admin_audit(store.conn, owner)
        assert [row["action"] for row in records] == [
            "connection.deleted", "connection.tested", "connection.created",
        ]
        assert all(row["target_id"] == created["id"] for row in records)
        assert records[1]["metadata"]["ok"] is False
        assert records[2]["metadata"] == {"name": "audit-target", "scopes": ["memory:read"]}
        assert "endpoint" not in json.dumps(records).lower()
        with pytest.raises(sqlite3.IntegrityError, match="append-only"):
            store.conn.execute("UPDATE agm_admin_audit SET action = 'tampered' WHERE id = ?", (records[0]["id"],))
        with pytest.raises(sqlite3.IntegrityError, match="append-only"):
            store.conn.execute("DELETE FROM agm_admin_audit WHERE id = ?", (records[0]["id"],))
        assert list_admin_audit(store.conn, foreign_tenant) == []
        assert list_admin_audit(store.conn, foreign_project) == []
        for invalid in (0, -1, 201, True, 1.5, "2"):
            with pytest.raises(ValueError, match="limit"):
                list_admin_audit(store.conn, owner, limit=invalid)



def test_connection_names_are_sanitized_before_storage_and_audit(tmp_path):
    with MemoryStore(str(tmp_path / "hub-connection-name-redaction.db")) as store:
        created = create_connection(
            store.conn, _ctx(), name="agent api_key=supersecretvalue",
            endpoint="http://127.0.0.1:8765",
        )
        assert "supersecretvalue" not in created["name"]
        assert "[REDACTED]" in created["name"]
        stored = list_connections(store.conn, _ctx())[0]
        audit = list_admin_audit(store.conn, _ctx())[0]
        assert stored["name"] == created["name"]
        assert audit["metadata"]["name"] == created["name"]
        assert "supersecretvalue" not in json.dumps(audit)


def test_delete_rolls_back_when_audit_append_fails(tmp_path):
    with MemoryStore(str(tmp_path / "hub-connection-delete-rollback.db")) as store:
        created = create_connection(
            store.conn, _ctx(), name="rollback-agent",
            endpoint="http://127.0.0.1:8765",
        )
        store.conn.execute(
            """CREATE TRIGGER fail_deleted_audit
               BEFORE INSERT ON agm_admin_audit
               WHEN NEW.action = 'connection.deleted'
               BEGIN SELECT RAISE(ABORT, 'simulated audit write failure'); END"""
        )
        store.conn.commit()

        with pytest.raises(sqlite3.IntegrityError, match="simulated audit write failure"):
            delete_connection(store.conn, _ctx(), created["id"])

        assert store.conn.in_transaction is False
        assert list_connections(store.conn, _ctx())[0]["id"] == created["id"]
        records = list_admin_audit(store.conn, _ctx())
        assert [row["action"] for row in records] == ["connection.created"]


def test_memory_audit_accepts_only_generated_ids_and_allowlisted_metadata(tmp_path):
    with MemoryStore(str(tmp_path / "hub-memory-audit.db")) as store:
        ensure_hub_schema(store.conn)
        owner = _ctx()
        foreign = _ctx(project="project-b")
        append_memory_audit(
            store.conn, owner, action="memory.retrieved",
            metadata={"result_count": 2, "abstained": False},
        )
        store.conn.commit()

        rows = list_admin_audit(store.conn, owner)
        assert len(rows) == 1
        assert rows[0]["action"] == "memory.retrieved"
        assert rows[0]["target_id"] == "collection"
        assert rows[0]["metadata"] == {"abstained": False, "result_count": 2}
        assert list_admin_audit(store.conn, foreign) == []

        with pytest.raises(ValueError, match="metadata"):
            append_memory_audit(
                store.conn, owner, action="memory.retrieved",
                metadata={"query": "private query text"},
            )
        with pytest.raises(ValueError, match="target_id"):
            append_memory_audit(
                store.conn, owner, action="memory.deleted",
                target_id="PRIVATE_MEMORY_TEXT",
            )
        with pytest.raises(ValueError, match="status"):
            append_memory_audit(
                store.conn, owner, action="memory.written",
                metadata={"status": "private text"},
            )
