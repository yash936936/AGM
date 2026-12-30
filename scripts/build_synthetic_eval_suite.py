#!/usr/bin/env python3
"""Build separate reproducible synthetic development, regression and held-out corpora."""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
import sys
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.build_synthetic_eval_cases import build_cases, encode_cases
from scripts.evaluate_real_history import load_cases
REGRESSION_FIXTURE = ROOT / "examples" / "benchmark_acceptance.synthetic.v2.jsonl"
GENERATOR_VERSION = "agm-synthetic-suite-v1"
DEFAULT_OUTPUT_DIR = ROOT / "eval" / "generated-synthetic-suite"


def _write_dataset(path: Path, content: str) -> dict[str, Any]:
    path.write_text(content, encoding="utf-8")
    cases = load_cases(path)
    return {
        "file": path.name,
        "sha256": hashlib.sha256(content.encode("utf-8")).hexdigest(),
        "cases": len(cases),
        "scenario_counts": dict(sorted(Counter(c["scenario"] for c in cases).items())),
    }


def build_suite(output_dir: Path, repeats: int = 8) -> dict[str, Any]:
    if type(repeats) is not int or not 1 <= repeats <= 100:
        raise ValueError("repeats must be an integer from 1 to 100")
    output_dir.mkdir(parents=True, exist_ok=True)
    development = encode_cases(build_cases(repeats, seed=1701, namespace="development"))
    held_out = encode_cases(build_cases(repeats, seed=2903, namespace="heldout"))
    regression = REGRESSION_FIXTURE.read_text(encoding="utf-8")
    development_info = _write_dataset(output_dir / "development.jsonl", development)
    regression_info = _write_dataset(output_dir / "regression.jsonl", regression)
    held_out_info = _write_dataset(output_dir / "heldout.jsonl", held_out)
    dev_cases = load_cases(output_dir / "development.jsonl")
    hold_cases = load_cases(output_dir / "heldout.jsonl")
    regression_cases = load_cases(output_dir / "regression.jsonl")
    datasets = {"development": dev_cases, "regression": regression_cases, "held_out": hold_cases}
    identity_sets = {
        name: {
            "case_ids": {case["case_id"] for case in cases},
            "tenant_ids": {m["tenant_id"] for case in cases for m in case["memories"]},
            "writer_ids": {m["writer_id"] for case in cases for m in case["memories"]},
        }
        for name, cases in datasets.items()
    }
    for left_name, left in identity_sets.items():
        for right_name, right in identity_sets.items():
            if left_name >= right_name:
                continue
            for field in ("case_ids", "tenant_ids", "writer_ids"):
                if not left[field].isdisjoint(right[field]):
                    raise ValueError(f"{left_name} and {right_name} synthetic {field} overlap")
    manifest = {
        "protocol": "agm_synthetic_evaluation_suite_v1",
        "generator_version": GENERATOR_VERSION,
        "schema": "AGM evaluator JSONL case schema",
        "development": {"seed": 1701, "namespace": "development", **development_info},
        "regression": {"source": str(REGRESSION_FIXTURE.relative_to(ROOT)), **regression_info},
        "held_out": {"seed": 2903, "namespace": "heldout", **held_out_info},
        "split_checks": {
            "case_ids_disjoint": True,
            "tenant_ids_disjoint": True,
            "writer_ids_disjoint": True,
            "all_three_splits_disjoint": True,
            "split_strategy": "separate generated fictional identity namespaces and deterministic seeds",
        },
        "limitations": [
            "All datasets are synthetic and do not establish real-world retrieval quality.",
            "The regression corpus is frozen D-072 data and is not held out.",
            "The held-out corpus uses the same generator family; it tests seeded variation, not independent generator generalization.",
        ],
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--repeats", type=int, default=8)
    args = parser.parse_args()
    try:
        manifest = build_suite(args.output_dir, args.repeats)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"ERROR: {exc}\n")
    print(json.dumps(manifest, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
