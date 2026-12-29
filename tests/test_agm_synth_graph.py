from __future__ import annotations

import importlib.util
import sqlite3
from pathlib import Path

GRAPH_PATH = Path(__file__).parents[1] / "tools" / "agm-synth" / "graph.py"
SPEC = importlib.util.spec_from_file_location("agm_synth_graph", GRAPH_PATH)
assert SPEC and SPEC.loader
GRAPH = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GRAPH)


def _database(path: Path) -> None:
    with sqlite3.connect(path) as con:
        con.executescript(
            """
            CREATE TABLE entities (id TEXT PRIMARY KEY, tenant TEXT, canonical TEXT);
            CREATE TABLE nodes (id TEXT PRIMARY KEY, tenant TEXT);
            CREATE TABLE edges (src TEXT, dst TEXT, type TEXT, event_id INTEGER);
            """
        )
        con.executemany(
            "INSERT INTO entities VALUES (?, ?, ?)",
            [
                ("ea", "tenant-a", "Alpha"),
                ("eb", "tenant-a", "Beta"),
                ("ec", "tenant-b", "Secret"),
                ("ed", "tenant-b", "Hidden"),
            ],
        )
        con.executemany(
            "INSERT INTO nodes VALUES (?, ?)",
            [("na", "tenant-a"), ("nb", "tenant-a"), ("nc", "tenant-b"), ("nd", "tenant-b")],
        )
        con.executemany(
            "INSERT INTO edges VALUES (?, ?, ?, ?)",
            [
                ("na", "ea", "mentions", 1),
                ("ea", "eb", "relates", 2),
                ("nc", "ec", "mentions", 3),
                ("ec", "ed", "relates", 4),
            ],
        )


def test_graph_export_counts_only_the_requested_tenant(tmp_path):
    db = tmp_path / "agm.db"
    output = tmp_path / "graph.html"
    _database(db)

    report = GRAPH.write_graph(db, "tenant-a", output)
    html = output.read_text(encoding="utf-8")

    assert report["entities"] == 2
    assert report["entity_links"] == 1
    assert report["edges_stored"] == {"mentions": 1, "relates": 1}
    assert report["edge_types_graph_snapshot_would_return"] == {"relates": 1}
    assert "Alpha" in html and "Beta" in html
    assert "Secret" not in html and "Hidden" not in html


def test_graph_export_does_not_create_a_missing_database(tmp_path):
    missing = tmp_path / "missing.db"
    try:
        GRAPH.write_graph(missing, "tenant-a", tmp_path / "graph.html")
    except sqlite3.OperationalError:
        pass
    else:
        raise AssertionError("missing database should fail in read-only mode")
    assert not missing.exists()
