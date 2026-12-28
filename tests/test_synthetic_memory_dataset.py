from __future__ import annotations

import json
from pathlib import Path

from agm import Ctx, WriteItem
from scripts.evaluate_real_history import VALID_SCENARIOS, load_cases

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "examples" / "synthetic_memory_v1"
CONTEXT_FIELDS = ("tenant_id", "writer_id", "tier", "project", "agent")


def _context(row: dict[str, object]) -> Ctx:
    return Ctx.model_validate({key: row[key] for key in CONTEXT_FIELDS if key in row})


def test_training_memory_samples_match_core_contracts() -> None:
    path = DATA / "training.memories.jsonl"
    samples = [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    assert len(samples) == 30
    sample_ids = [row["sample_id"] for row in samples]
    assert len(sample_ids) == len(set(sample_ids))
    for row in samples:
        assert row["split"] == "train"
        _context(row["context"])
        WriteItem.model_validate(row["item"])


def test_validation_and_test_splits_match_evaluator_schema() -> None:
    validation = load_cases(DATA / "validation.cases.jsonl")
    test = load_cases(DATA / "test.cases.jsonl")

    assert len(validation) == 8
    assert len(test) == 16
    validation_ids = {case["case_id"] for case in validation}
    test_ids = {case["case_id"] for case in test}
    assert validation_ids.isdisjoint(test_ids)
    assert {case.get("scenario", "cross_session_recall") for case in validation} == VALID_SCENARIOS
    assert {case.get("scenario", "cross_session_recall") for case in test} == VALID_SCENARIOS

    for case in validation + test:
        for memory in case["memories"]:
            _context(memory)
            WriteItem.model_validate(memory["item"])
        _context(case["query"])
        for operation in case.get("operations", []):
            _context(operation["context"])
            if operation["type"] == "correction":
                WriteItem.model_validate(operation["item"])
