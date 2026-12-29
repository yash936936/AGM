from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from eval.benchmark_runner import run_benchmark
from scripts.build_synthetic_eval_cases import SCENARIOS, build_cases, encode_cases
from scripts.evaluate_real_history import load_cases


FIXTURE = Path("examples/benchmark_acceptance.synthetic.v2.jsonl")


def test_generated_synthetic_corpus_is_deterministic_and_matches_frozen_fixture():
    generated = build_cases()
    assert len(generated) == 64
    assert encode_cases(generated) == FIXTURE.read_text(encoding="utf-8")
    loaded = load_cases(FIXTURE)
    assert len(loaded) == 64
    assert len({case["case_id"] for case in loaded}) == 64
    counts = Counter(case["scenario"] for case in loaded)
    assert set(counts) == set(SCENARIOS)
    assert set(counts.values()) == {8}


def test_synthetic_corpus_rejects_invalid_generator_sizes():
    import pytest

    for value in (0, -1, 101, True, 1.5):
        with pytest.raises(ValueError):
            build_cases(value)


def test_expanded_synthetic_corpus_runs_against_agm_and_all_fixture_baselines():
    report = run_benchmark(FIXTURE)
    assert report["cases"] == 64
    for mode in ("flat", "graph"):
        metrics = report["modes"][mode]
        assert metrics["forbidden_value_leaks"] == 0
        assert metrics["release_gate_pass"] is True
    assert report["keyword_baseline"]["cases"] == 64
    assert set(report["comparative_baselines"]) == {
        "bm25", "vector_only", "whole_log_in_context"
    }
    encoded = json.dumps(report, sort_keys=True)
    assert "synthetic-v2-" not in encoded
    assert "team-current-" not in encoded
    assert "tenant-private-" not in encoded
