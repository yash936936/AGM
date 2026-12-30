from __future__ import annotations

from collections import Counter
from pathlib import Path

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


def test_synthetic_corpus_generator_scales_deterministically_and_rejects_invalid_sizes():
    import pytest

    smaller = build_cases(2)
    assert len(smaller) == 16
    assert encode_cases(smaller) == encode_cases(build_cases(2))
    for value in (0, -1, 101, True, 1.5):
        with pytest.raises(ValueError):
            build_cases(value)
