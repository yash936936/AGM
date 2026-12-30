from __future__ import annotations

import hashlib
import json

from scripts.build_synthetic_eval_suite import build_suite


def test_synthetic_suite_writes_reproducible_manifest_and_disjoint_splits(tmp_path):
    manifest = build_suite(tmp_path, repeats=2)
    assert manifest["protocol"] == "agm_synthetic_evaluation_suite_v1"
    assert manifest["split_checks"]["case_ids_disjoint"] is True
    assert manifest["split_checks"]["tenant_ids_disjoint"] is True
    assert manifest["split_checks"]["writer_ids_disjoint"] is True
    assert manifest["split_checks"]["all_three_splits_disjoint"] is True
    assert manifest["development"]["cases"] == 16
    assert manifest["held_out"]["cases"] == 16
    assert manifest["regression"]["cases"] == 64
    for name in ("development", "regression", "heldout"):
        path = tmp_path / f"{name}.jsonl"
        assert hashlib.sha256(path.read_bytes()).hexdigest() == manifest[
            "held_out" if name == "heldout" else name
        ]["sha256"]
    saved = json.loads((tmp_path / "manifest.json").read_text(encoding="utf-8"))
    assert saved == manifest
    assert "do not establish real-world retrieval quality" in manifest["limitations"][0]


def test_synthetic_suite_rejects_invalid_repeat_count(tmp_path):
    import pytest

    with pytest.raises(ValueError, match="repeats"):
        build_suite(tmp_path, repeats=0)
