#!/usr/bin/env python3
"""Aggregate paired agent A/B outcomes with and without AGM.

Input is JSONL containing only task_id, condition ("with_agm" or "without_agm"),
success (boolean), input_tokens (non-negative integer), and output_tokens
(non-negative integer). Do not include prompts, completions, memory text, or
other personal data. This analyzes already-run tasks; it does not call an agent.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

FIELDS = {"task_id", "condition", "success", "input_tokens", "output_tokens"}
CONDITIONS = ("without_agm", "with_agm")


def load_runs(path: Path) -> dict[str, dict[str, dict[str, Any]]]:
    paired: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
    with path.open("r", encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"line {line_number} is not valid JSON") from exc
            if not isinstance(row, dict) or set(row) != FIELDS:
                raise ValueError(f"line {line_number} must contain exactly: {', '.join(sorted(FIELDS))}")
            task_id = row["task_id"]
            condition = row["condition"]
            if not isinstance(task_id, str) or not task_id.strip():
                raise ValueError(f"line {line_number}.task_id must be a non-empty string")
            if condition not in CONDITIONS:
                raise ValueError(f"line {line_number}.condition is unsupported")
            if type(row["success"]) is not bool:
                raise ValueError(f"line {line_number}.success must be boolean")
            for field in ("input_tokens", "output_tokens"):
                if type(row[field]) is not int or row[field] < 0:
                    raise ValueError(f"line {line_number}.{field} must be a non-negative integer")
            if condition in paired[task_id]:
                raise ValueError(f"duplicate {condition} result for task_id on line {line_number}")
            paired[task_id][condition] = row
    if not paired:
        raise ValueError("input contains no paired task results")
    incomplete = [task_id for task_id, rows in paired.items() if set(rows) != set(CONDITIONS)]
    if incomplete:
        raise ValueError(f"{len(incomplete)} task(s) are missing one condition")
    return paired


def summarize(paired: dict[str, dict[str, dict[str, Any]]]) -> dict[str, Any]:
    count = len(paired)
    output: dict[str, Any] = {"tasks": count, "conditions": {}}
    for condition in CONDITIONS:
        rows = [pair[condition] for pair in paired.values()]
        input_tokens = sum(row["input_tokens"] for row in rows)
        output_tokens = sum(row["output_tokens"] for row in rows)
        successes = sum(row["success"] for row in rows)
        output["conditions"][condition] = {
            "successes": successes,
            "success_rate": round(successes / count, 6),
            "input_tokens_total": input_tokens,
            "output_tokens_total": output_tokens,
            "total_tokens": input_tokens + output_tokens,
            "mean_total_tokens_per_task": round((input_tokens + output_tokens) / count, 2),
        }
    wins = {"with_agm": 0, "without_agm": 0, "tie": 0}
    token_deltas: list[int] = []
    success_deltas: list[int] = []
    for pair in paired.values():
        baseline = pair["without_agm"]
        agm = pair["with_agm"]
        if agm["success"] == baseline["success"]:
            wins["tie"] += 1
        elif agm["success"]:
            wins["with_agm"] += 1
        else:
            wins["without_agm"] += 1
        token_deltas.append(
            agm["input_tokens"] + agm["output_tokens"]
            - baseline["input_tokens"] - baseline["output_tokens"]
        )
        success_deltas.append(int(agm["success"]) - int(baseline["success"]))
    output["paired"] = {
        "success_outcome": wins,
        "success_rate_delta_with_minus_without": round(
            sum(success_deltas) / count, 6
        ),
        "mean_token_delta_with_minus_without": round(sum(token_deltas) / count, 2),
        "tasks_with_token_increase": sum(delta > 0 for delta in token_deltas),
        "tasks_with_token_decrease": sum(delta < 0 for delta in token_deltas),
        "tasks_with_equal_tokens": sum(delta == 0 for delta in token_deltas),
    }
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", type=Path, help="paired, aggregate-safe JSONL run metrics")
    parser.add_argument("--output", type=Path, help="optional aggregate JSON report path")
    args = parser.parse_args()
    try:
        report = {
            "protocol": "agm_paired_agent_ab_metrics_v1",
            **summarize(load_runs(args.runs)),
        }
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    rendered = json.dumps(report, indent=2, sort_keys=True)
    print(rendered)
    if args.output:
        args.output.write_text(rendered + "\\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
