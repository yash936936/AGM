from __future__ import annotations

import json
import os

from eval.benchmark_runner import evaluate_keyword_baseline, run_benchmark, summarize_repeated_runs


def _case(case_id="case-1"):
    return {
        "case_id": case_id,
        "scenario": "cross_session_recall",
        "memories": [{
            "tenant_id": "tenant-a", "writer_id": "writer-a", "tier": "human_verified",
            "project": "eval", "item": {
                "kind": "fact", "entity": "service-a", "attribute": "owner",
                "value": "team-blue", "text": "service-a is owned by team-blue",
            },
        }],
        "query": {
            "tenant_id": "tenant-a", "writer_id": "reader-a", "tier": "human_verified",
            "project": "eval", "text": "Who owns service-a?", "entity": "service-a", "k": 5,
        },
        "expected_values": ["team-blue"], "forbidden_values": [],
    }


def test_paired_benchmark_reports_modes_metrics_and_omits_case_ids(tmp_path):
    path = tmp_path / "cases.jsonl"
    path.write_text(json.dumps(_case("private-case-id")) + "\n", encoding="utf-8")
    report = run_benchmark(path, include_case_details=True)
    assert report["protocol"] == "paired_flat_vs_graph_v3"
    assert report["process_peak_rss_bytes"] is None or report["process_peak_rss_bytes"] > 0
    if os.name == "nt":
        assert report["process_peak_rss_bytes"] is not None
    assert "benchmark_file" not in report
    assert report["cases"] == 1
    for mode in ("flat", "graph"):
        assert report["modes"][mode]["expected_value_recall"] == 1.0
        assert report["modes"][mode]["retrieval_latency_ms"]["p50"] is not None
        assert report["modes"][mode]["end_to_end_case_latency_ms"]["p95"] is not None
        assert report["modes"][mode]["operation_latency_ms"]["write"]["count"] == 1
        assert report["modes"][mode]["operation_latency_ms"]["rebuild_replay"]["p50"] is not None
        assert report["modes"][mode]["release_gate_pass"] is True
    assert "private-case-id" not in json.dumps(report)
    assert report["case_details"]["flat"][0]["case_index"] == 1
    assert report["keyword_baseline"]["method"] == "casefolded_token_overlap_v1"
    assert report["keyword_baseline"]["expected_value_recall"] == 1.0



def test_concurrent_retrieval_reports_latency_throughput_and_errors(tmp_path):
    path = tmp_path / "private-dataset-name.jsonl"
    path.write_text(json.dumps(_case()) + "\n", encoding="utf-8")
    report = run_benchmark(path, concurrency=2, concurrent_requests=3)
    assert "private-dataset-name" not in json.dumps(report)
    for mode in ("flat", "graph"):
        load = report["concurrent_retrieval"][mode]
        assert load["workers"] == 2
        assert load["requests"] == 3
        assert load["errors"] == 0
        assert load["latency_ms"]["p50"] is not None
        assert load["throughput_requests_per_second"] > 0



def test_keyword_baseline_simulates_delete_and_reports_forbidden_leak(tmp_path):
    case = _case("delete-case")
    case["scenario"] = "deletion"
    case["operations"] = [{
        "type": "delete",
        "context": {"tenant_id": "tenant-a", "writer_id": "writer-a", "tier": "human_verified", "project": "eval"},
        "target_memory_index": 0,
    }]
    case["expected_values"] = []
    case["forbidden_values"] = ["team-blue"]
    case["expect_abstain"] = True
    baseline = evaluate_keyword_baseline([case])
    assert baseline["forbidden_value_leaks"] == 0
    assert baseline["abstention_accuracy"] == 1.0


def test_repeated_run_summary_preserves_each_run_and_aggregates_percentiles():
    reports = [
        {"concurrent_retrieval": {
            "flat": {"errors": 0, "requests": 10, "latency_ms": {"p50": 2.0, "p95": 4.0, "p99": 5.0}, "throughput_requests_per_second": 20.0},
            "graph": {"errors": 1, "requests": 10, "latency_ms": {"p50": 3.0, "p95": 6.0, "p99": 7.0}, "throughput_requests_per_second": 15.0},
        }},
        {"concurrent_retrieval": {
            "flat": {"errors": 0, "requests": 10, "latency_ms": {"p50": 4.0, "p95": 8.0, "p99": 9.0}, "throughput_requests_per_second": 10.0},
            "graph": {"errors": 0, "requests": 10, "latency_ms": {"p50": 5.0, "p95": 7.0, "p99": 8.0}, "throughput_requests_per_second": 12.0},
        }},
    ]
    summary = summarize_repeated_runs(reports)
    assert summary["count"] == 2
    assert summary["summary"]["flat"]["errors_total"] == 0
    assert summary["summary"]["graph"]["errors_total"] == 1
    assert summary["summary"]["flat"]["latency_percentiles_across_runs_ms"]["p50"]["p50"] == 3.0
    assert len(summary["runs"]) == 2



def test_frozen_synthetic_acceptance_suite_covers_required_scenarios():
    from pathlib import Path
    from scripts.evaluate_real_history import load_cases

    path = Path("examples/benchmark_acceptance.synthetic.jsonl")
    cases = load_cases(path)
    assert len(cases) == 10
    assert {"abstention", "current_vs_stale", "deletion", "revocation", "expiry", "tenant_isolation"} <= {
        case["scenario"] for case in cases
    }
    assert len({case["case_id"] for case in cases}) == len(cases)



def test_frozen_acceptance_suite_runs_through_paired_benchmark():
    from pathlib import Path

    report = run_benchmark(Path("examples/benchmark_acceptance.synthetic.jsonl"))
    assert report["cases"] == 10
    for mode in ("flat", "graph"):
        assert report["modes"][mode]["forbidden_value_leaks"] == 0
        assert report["modes"][mode]["release_gate_pass"] is True
    assert report["keyword_baseline"]["cases"] == 10
    assert report["keyword_baseline"]["forbidden_value_leaks"] == 0
    assert set(report["comparative_baselines"]) == {"bm25", "vector_only", "whole_log_in_context"}


def test_comparative_baselines_are_aggregate_only_and_cover_three_methods():
    from eval.comparative_baselines import evaluate_comparative_baselines

    case = _case("must-not-appear-in-report")
    case["query"]["text"] = "service-a owner"
    report = evaluate_comparative_baselines([case])
    assert set(report) == {"bm25", "vector_only", "whole_log_in_context"}
    for baseline in report.values():
        assert baseline["cases"] == 1
        assert baseline["expected_values"] == 1
        assert 0.0 <= baseline["expected_value_recall"] <= 1.0
        assert baseline["forbidden_value_leaks"] == 0
        assert "must-not-appear-in-report" not in json.dumps(baseline)
        assert "team-blue" not in json.dumps(baseline)


def test_whole_log_baseline_exposes_forbidden_active_values():
    from eval.comparative_baselines import evaluate_comparative_baselines

    case = _case()
    case["expected_values"] = []
    case["forbidden_values"] = ["team-blue"]
    case["expect_abstain"] = True
    report = evaluate_comparative_baselines([case])
    assert report["whole_log_in_context"]["forbidden_value_leaks"] == 1
    assert report["whole_log_in_context"]["abstention_accuracy"] == 0.0



def test_revocation_with_missing_timestamp_is_deterministically_fail_closed():
    from eval.comparative_baselines import _active_memories

    case = _case()
    case["memories"][0]["writer_id"] = "writer-to-revoke"
    case["memories"][0].pop("created_at", None)
    case["operations"] = [{
        "type": "revoke_writer",
        "writer_id": "writer-to-revoke",
        "since": "2099-01-01T00:00:00Z",
        "context": {"tenant_id": "tenant-a", "writer_id": "admin", "project": "eval"},
    }]
    assert _active_memories(case) == []



def test_paired_benchmark_handles_multiple_seeded_memory_timestamps(tmp_path):
    case = _case("multiple-timestamp-case")
    case["memories"][0]["created_at"] = "2024-01-01T00:00:00Z"
    case["memories"].append({
        "tenant_id": "tenant-a",
        "writer_id": "writer-a",
        "tier": "human_verified",
        "project": "eval",
        "created_at": "2024-02-01T00:00:00Z",
        "item": {
            "kind": "fact",
            "entity": "service-a",
            "attribute": "region",
            "value": "eu-west",
            "text": "service-a region is eu-west",
        },
    })
    path = tmp_path / "multiple-timestamps.jsonl"
    path.write_text(json.dumps(case) + "\\n", encoding="utf-8")

    report = run_benchmark(path)
    assert report["cases"] == 1
    for mode in ("flat", "graph"):
        assert report["modes"][mode]["expected_value_recall"] == 1.0
        assert report["modes"][mode]["release_gate_pass"] is True
