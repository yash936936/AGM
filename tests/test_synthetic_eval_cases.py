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



def test_seeded_synthetic_corpora_are_reproducible_and_identity_disjoint():
    development = build_cases(3, seed=17, namespace="development")
    held_out = build_cases(3, seed=29, namespace="heldout")
    assert development == build_cases(3, seed=17, namespace="development")
    assert held_out == build_cases(3, seed=29, namespace="heldout")
    assert {row["case_id"] for row in development}.isdisjoint(
        {row["case_id"] for row in held_out}
    )
    development_tenants = {
        memory["tenant_id"] for case in development for memory in case["memories"]
    }
    held_out_tenants = {
        memory["tenant_id"] for case in held_out for memory in case["memories"]
    }
    assert development_tenants.isdisjoint(held_out_tenants)
    assert encode_cases(development) != encode_cases(held_out)


def test_seed_and_namespace_validation_is_strict():
    import pytest

    for seed in (-1, 2**32, True, 1.5):
        with pytest.raises(ValueError, match="seed"):
            build_cases(1, seed=seed)
    for namespace in ("x", "UPPER", "../unsafe", "has space", ""):
        with pytest.raises(ValueError, match="namespace"):
            build_cases(1, namespace=namespace)
