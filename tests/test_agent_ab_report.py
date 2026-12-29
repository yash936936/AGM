from __future__ import annotations

import json

import pytest

from eval.agent_ab_report import load_runs, summarize


def _row(task_id: str, condition: str, *, success: bool, input_tokens: int, output_tokens: int):
    return {
        "task_id": task_id,
        "condition": condition,
        "success": success,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
    }


def test_agent_ab_report_aggregates_paired_success_and_token_cost(tmp_path):
    path = tmp_path / "runs.jsonl"
    rows = [
        _row("t1", "without_agm", success=False, input_tokens=10, output_tokens=5),
        _row("t1", "with_agm", success=True, input_tokens=12, output_tokens=8),
        _row("t2", "without_agm", success=True, input_tokens=20, output_tokens=10),
        _row("t2", "with_agm", success=True, input_tokens=18, output_tokens=9),
    ]
    path.write_text("\n".join(json.dumps(row) for row in rows), encoding="utf-8")

    report = summarize(load_runs(path))

    assert report["tasks"] == 2
    assert report["conditions"]["with_agm"]["success_rate"] == 1.0
    assert report["conditions"]["without_agm"]["success_rate"] == 0.5
    assert report["paired"]["success_outcome"] == {
        "with_agm": 1, "without_agm": 0, "tie": 1
    }
    assert report["paired"]["mean_token_delta_with_minus_without"] == -4.0


def test_agent_ab_report_rejects_unpaired_tasks(tmp_path):
    path = tmp_path / "runs.jsonl"
    path.write_text(
        json.dumps(_row("t1", "with_agm", success=True, input_tokens=1, output_tokens=1)),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="missing one condition"):
        load_runs(path)


def test_agent_ab_report_rejects_raw_content_fields(tmp_path):
    path = tmp_path / "runs.jsonl"
    row = _row("t1", "with_agm", success=True, input_tokens=1, output_tokens=1)
    row["prompt"] = "must not be included"
    path.write_text(json.dumps(row), encoding="utf-8")
    with pytest.raises(ValueError, match="exactly"):
        load_runs(path)


def test_agent_ab_report_rejects_duplicate_condition(tmp_path):
    path = tmp_path / "runs.jsonl"
    rows = [
        _row("t1", "with_agm", success=True, input_tokens=1, output_tokens=1),
        _row("t1", "with_agm", success=True, input_tokens=1, output_tokens=1),
    ]
    path.write_text("\n".join(json.dumps(row) for row in rows), encoding="utf-8")
    with pytest.raises(ValueError, match="duplicate"):
        load_runs(path)

def test_agent_ab_report_cli_writes_parseable_aggregate_json(tmp_path, monkeypatch):
    import sys

    from eval.agent_ab_report import main

    benchmark = tmp_path / "runs.jsonl"
    rows = [
        _row("t1", "without_agm", success=False, input_tokens=2, output_tokens=1),
        _row("t1", "with_agm", success=True, input_tokens=3, output_tokens=2),
    ]
    benchmark.write_text("\\n".join(json.dumps(row) for row in rows), encoding="utf-8")
    output = tmp_path / "report.json"
    monkeypatch.setattr(
        sys, "argv", ["agent_ab_report", str(benchmark), "--output", str(output)]
    )

    assert main() == 0
    report = json.loads(output.read_text(encoding="utf-8"))
    assert report["protocol"] == "agm_paired_agent_ab_metrics_v1"
    assert report["tasks"] == 1
    assert "task_id" not in output.read_text(encoding="utf-8")
