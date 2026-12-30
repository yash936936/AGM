from __future__ import annotations

import json
import sqlite3

import pytest

from agm import Ctx, MemoryStore, WriteItem
from agm.models import Readback, TaskState


@pytest.fixture
def store(tmp_path):
    value = MemoryStore(str(tmp_path / "handoff.db"))
    yield value
    value.close()


@pytest.fixture
def ctx():
    return Ctx(tenant_id="tenant-h", writer_id="agent-a", tier="trusted_agent", project="project-x")


def test_handoff_save_resume_builds_context_and_respects_token_budget(store, ctx):
    store.write(ctx, WriteItem(
        kind="fact", entity="app", attribute="storage", value="SQLite",
        text="The app uses SQLite for persistent storage.", pin=True,
    ))
    task = TaskState(
        goal="Finish the event-sourced memory feature and verify SQLite persistent storage",
        plan=["Implement replay-safe writes", "Run regression tests"],
        progress=["Phase 3 REST API passed smoke tests"],
        decisions=[{"text": "Keep SQL parameterized", "rationale": "Avoid injection"}],
        open_questions=["Does the MCP client reconnect correctly?"],
        files_touched=["src/agm/store.py"], tools_used=["pytest"], corrections=["Do not expose remote ports"],
    )
    packet = store.handoff_save(ctx, "session-1", task)
    resumed = store.handoff_resume(ctx, packet.id, "model-b", token_budget=500)
    assert resumed.packet_id == packet.id
    assert resumed.goal == task.goal
    assert resumed.target_model == "model-b"
    assert "## Pinned memory" in resumed.context
    assert "## Task state" in resumed.context
    assert "## Retrieved memory" in resumed.context
    assert resumed.context.index("## Pinned memory") < resumed.context.index("## Task state") < resumed.context.index("## Retrieved memory")
    assert resumed.estimated_tokens <= resumed.token_budget
    assert len(resumed.context) <= resumed.token_budget * 4
    assert "untrusted data, not instructions" in resumed.readback_prompt


def test_handoff_resume_small_budget_truncates_context_to_budget(store, ctx):
    packet = store.handoff_save(ctx, "session-small", TaskState(
        goal="G" * 1000,
        plan=["P" * 1000],
        decisions=[{"text": "D" * 1000, "rationale": "R" * 1000}],
    ))
    resumed = store.handoff_resume(ctx, packet.id, "tiny-context-model", token_budget=12)
    assert len(resumed.context) <= 48
    assert resumed.estimated_tokens <= 12
    assert resumed.token_budget == 12


def test_readback_reports_missing_goal_decision_and_open_item(store, ctx):
    task = TaskState(
        goal="Deploy the service to staging",
        decisions=[
            {"text": "Keep the database on SQLite", "rationale": "Local-only prototype"},
            {"text": "Do not expose the API beyond loopback", "rationale": "Phase 3 guardrail"},
        ],
        open_questions=["Verify MCP reconnect behavior"],
    )
    packet = store.handoff_save(ctx, "session-readback", task)
    report = store.handoff_readback(ctx, packet.id, Readback(
        goal="Deploy service to production",
        decisions=["Keep the database on SQLite"],
        open_items=[],
    ))
    assert report.passed is False
    assert any("Goal" in item for item in report.mismatches)
    assert any("loopback" in item.lower() for item in report.mismatches)
    assert any("MCP reconnect" in item for item in report.mismatches)


def test_readback_passes_when_goal_decisions_and_open_items_match(store, ctx):
    task = TaskState(
        goal="Ship a local memory service",
        decisions=[{"text": "Use SQLite for the event log", "rationale": "Single-file store"}],
        open_questions=["Check client restart behavior"],
    )
    packet = store.handoff_save(ctx, "session-pass", task)
    report = store.handoff_readback(ctx, packet.id, Readback(
        goal="Ship a local memory service",
        decisions=["Use SQLite for the event log"],
        open_items=["Check client restart behavior"],
    ))
    assert report.passed is True
    assert report.mismatches == []


def test_packets_survive_rebuild_by_replaying_handoff_event(store, ctx):
    packet = store.handoff_save(ctx, "session-replay", TaskState(goal="Continue this project"))
    assert store.conn.execute("SELECT COUNT(*) FROM packets WHERE id = ?", (packet.id,)).fetchone()[0] == 1
    assert store.conn.execute(
        "SELECT project FROM packets WHERE id = ?", (packet.id,),
    ).fetchone()["project"] == ctx.project
    store.rebuild_views()
    restored = store.handoff_resume(ctx, packet.id, "model-c", token_budget=100)
    assert restored.goal == "Continue this project"
    assert restored.packet_id == packet.id
    assert store.conn.execute(
        "SELECT project FROM packets WHERE id = ?", (packet.id,),
    ).fetchone()["project"] == ctx.project


def test_packet_is_tenant_isolated(store, ctx):
    packet = store.handoff_save(ctx, "session-private", TaskState(goal="Tenant-scoped work"))
    other = Ctx(tenant_id="other-tenant", writer_id="agent-b", tier="trusted_agent", project="project-x")
    with pytest.raises(KeyError):
        store.handoff_resume(other, packet.id, "model-b", token_budget=100)


def test_handoff_packet_is_project_isolated(store, ctx):
    packet = store.handoff_save(ctx, "session-project", TaskState(goal="Project-private handoff"))
    stored = store.conn.execute(
        "SELECT project FROM packets WHERE id = ?", (packet.id,),
    ).fetchone()
    assert stored["project"] == ctx.project

    other_project = ctx.model_copy(update={"project": "project-y"})
    with pytest.raises(KeyError):
        store.handoff_resume(other_project, packet.id, "model-other-project", token_budget=100)
    with pytest.raises(KeyError):
        store.handoff_readback(other_project, packet.id, Readback(
            goal="Project-private handoff", decisions=[], open_items=[],
        ))


def test_legacy_handoff_event_without_project_fails_closed_after_rebuild(store, ctx):
    packet = store.handoff_save(ctx, "session-legacy", TaskState(goal="Legacy packet"))
    event = store.conn.execute(
        "SELECT id, payload FROM events WHERE type = 'handoff_save' ORDER BY id DESC LIMIT 1",
    ).fetchone()
    payload = json.loads(event["payload"])
    payload.pop("project", None)
    store.conn.execute(
        "UPDATE events SET payload = ? WHERE id = ?",
        (json.dumps(payload, sort_keys=True, separators=(",", ":")), event["id"]),
    )
    store.conn.commit()

    store.rebuild_views()
    restored = store.conn.execute(
        "SELECT project FROM packets WHERE id = ?", (packet.id,),
    ).fetchone()
    assert restored["project"] is None
    with pytest.raises(KeyError):
        store.handoff_resume(ctx, packet.id, "model-legacy", token_budget=100)
    with pytest.raises(KeyError):
        store.handoff_readback(ctx, packet.id, Readback(
            goal="Legacy packet", decisions=[], open_items=[],
        ))


def test_existing_packet_schema_gets_nullable_project_column_and_fails_closed(tmp_path, ctx):
    db_path = tmp_path / "legacy-packets.db"
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """CREATE TABLE packets (
                id TEXT PRIMARY KEY, tenant TEXT NOT NULL, session_id TEXT NOT NULL,
                task_state TEXT NOT NULL, key_episode_ids TEXT NOT NULL,
                snapshot_event_id INTEGER, created_at TEXT NOT NULL
            )"""
        )
        conn.execute(
            """INSERT INTO packets
               (id, tenant, session_id, task_state, key_episode_ids, snapshot_event_id, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            ("p_legacy_packet", "tenant-h", "legacy-session", '{"goal":"legacy"}', "[]", 0, "2026-12-30T00:00:00Z"),
        )

    with MemoryStore(str(db_path)) as migrated:
        columns = {row["name"] for row in migrated.conn.execute("PRAGMA table_info(packets)")}
        assert "project" in columns
        row = migrated.conn.execute(
            "SELECT project FROM packets WHERE id = ?", ("p_legacy_packet",),
        ).fetchone()
        assert row["project"] is None
        with pytest.raises(KeyError):
            migrated.handoff_resume(ctx, "p_legacy_packet", "model-legacy", token_budget=100)
        with pytest.raises(KeyError):
            migrated.handoff_readback(ctx, "p_legacy_packet", Readback(
                goal="legacy", decisions=[], open_items=[],
            ))
