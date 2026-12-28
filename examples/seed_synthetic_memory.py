#!/usr/bin/env python3
"""Seed AGM with the versioned, fully synthetic training-memory corpus.

Use a disposable database. This script writes only to the selected SQLite file and
uses deterministic idempotency keys so reruns do not duplicate the same samples.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from agm import Ctx, MemoryStore, WriteItem  # noqa: E402

DEFAULT_INPUT = Path(__file__).resolve().parent / "synthetic_memory_v1" / "training.memories.jsonl"


def read_samples(path: Path) -> list[dict[str, Any]]:
    samples: list[dict[str, Any]] = []
    seen: set[str] = set()
    with path.open("r", encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            row = json.loads(line)
            sample_id = row.get("sample_id")
            if not isinstance(sample_id, str) or not sample_id.strip():
                raise ValueError(f"line {line_number}: sample_id must be a non-empty string")
            if sample_id in seen:
                raise ValueError(f"line {line_number}: duplicate sample_id {sample_id}")
            seen.add(sample_id)
            if row.get("split") != "train":
                raise ValueError(f"line {line_number}: only split='train' can be seeded")
            Ctx.model_validate(row["context"])
            WriteItem.model_validate(row["item"])
            samples.append(row)
    if not samples:
        raise ValueError("training corpus contains no samples")
    return samples


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True, help="destination SQLite database (use a disposable path)")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="training JSONL path")
    args = parser.parse_args()
    try:
        samples = read_samples(args.input)
        args.db.parent.mkdir(parents=True, exist_ok=True)
        outcomes: Counter[str] = Counter()
        with MemoryStore(str(args.db)) as store:
            for row in samples:
                context = Ctx.model_validate(row["context"])
                item = WriteItem.model_validate(row["item"])
                result = store.write(context, item)
                outcomes[result.status] += 1
                if result.status == "quarantined" or not result.item_id:
                    raise RuntimeError(f"sample {row['sample_id']} was not stored: {result.status}")
        print(f"Seeded {len(samples)} synthetic memory sample(s) into {args.db}")
        print("Write outcomes: " + ", ".join(f"{key}={outcomes[key]}" for key in sorted(outcomes)))
    except (OSError, ValueError, KeyError, TypeError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
