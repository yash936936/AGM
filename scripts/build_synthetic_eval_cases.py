#!/usr/bin/env python3
"""Build a deterministic, synthetic-only AGM regression corpus."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.evaluate_real_history import load_cases  # noqa: E402

DEFAULT_REPEATS = 8
DEFAULT_OUTPUT = ROOT / "examples" / "benchmark_acceptance.synthetic.v2.jsonl"
SCENARIOS = (
    "cross_session_recall", "relevance", "abstention", "current_vs_stale",
    "deletion", "revocation", "expiry", "tenant_isolation",
)


def _context(tenant: str, writer: str, project: str = "eval") -> dict[str, str]:
    return {"tenant_id": tenant, "writer_id": writer, "tier": "human_verified", "project": project}


def _memory(tenant: str, writer: str, entity: str, attribute: str, value: str, *,
            project: str = "eval", created_at: str | None = None,
            pinned: bool = False) -> dict[str, Any]:
    item: dict[str, Any] = {
        "kind": "fact", "entity": entity, "attribute": attribute, "value": value,
        "text": f"{entity} {attribute} is {value}",
    }
    if pinned:
        item["pin"] = True
    result: dict[str, Any] = {**_context(tenant, writer, project), "item": item}
    if created_at is not None:
        result["created_at"] = created_at
    return result


def _query(tenant: str, reader: str, entity: str, text: str, project: str = "eval") -> dict[str, Any]:
    return {**_context(tenant, reader, project), "text": text, "entity": entity, "k": 5}


def _case(case_id: str, scenario: str, memories: list[dict[str, Any]],
          query: dict[str, Any], *, expected: list[str] | None = None,
          forbidden: list[str] | None = None, operation: dict[str, Any] | None = None,
          expect_abstain: bool | None = None) -> dict[str, Any]:
    result: dict[str, Any] = {
        "case_id": case_id, "scenario": scenario, "memories": memories, "query": query,
        "expected_values": expected or [], "forbidden_values": forbidden or [],
    }
    if operation is not None:
        result["operations"] = [operation]
    if expect_abstain is not None:
        result["expect_abstain"] = expect_abstain
    return result


def build_cases(repeats: int = DEFAULT_REPEATS, *, seed: int = 0, namespace: str = "synthetic-v2") -> list[dict[str, Any]]:
    """Return deterministic synthetic cases with configurable identity and wording variation."""
    if type(repeats) is not int or not 1 <= repeats <= 100:
        raise ValueError("repeats must be an integer from 1 to 100")
    if type(seed) is not int or not 0 <= seed <= 2**32 - 1:
        raise ValueError("seed must be an integer from 0 to 2**32-1")
    if not isinstance(namespace, str) or not re.fullmatch(r"[a-z][a-z0-9-]{1,31}", namespace):
        raise ValueError("namespace must be a 2-32 character lowercase slug")
    rng = random.Random(seed)
    cases: list[dict[str, Any]] = []
    for index in range(repeats):
        suffix = f"{index:03d}"
        if namespace == "synthetic-v2":
            entity, writer, reader, tenant = f"svc-{suffix}", f"writer-{suffix}", f"reader-{suffix}", "tenant-a"
        else:
            entity, writer, reader, tenant = (
                f"{namespace}-svc-{suffix}", f"{namespace}-writer-{suffix}",
                f"{namespace}-reader-{suffix}", f"tenant-{namespace}",
            )
        old_value, new_value = f"team-old-{suffix}", f"team-current-{suffix}"
        neighbor_value, staging_value, region_value = (
            f"team-neighbor-{suffix}", f"team-staging-{suffix}", f"region-{suffix}"
        )
        base_memories = [
            _memory(tenant, writer, f"{entity}-staging", "owner", staging_value),
            _memory(tenant, writer, f"neighbor-{suffix}", "owner", neighbor_value),
            _memory(tenant, writer, entity, "region", region_value),
        ]
        if seed == 0:
            query_text = f"Who owns {entity}?"
        else:
            query_text = rng.choice((
                f"Who owns {entity}?",
                f"Which team is responsible for {entity}?",
                f"Who is the owner of {entity}?",
                f"Identify the owning team for {entity}.",
                f"Who maintains {entity}?",
            ))
        cases.append(_case(
            f"{namespace}-recall-{suffix}", "cross_session_recall",
            [_memory(tenant, writer, entity, "owner", new_value), *base_memories],
            _query(tenant, reader, entity, query_text), expected=[new_value], expect_abstain=False,
        ))
        cases.append(_case(
            f"{namespace}-relevance-{suffix}", "relevance",
            [_memory(tenant, writer, entity, "owner", new_value), *base_memories],
            _query(tenant, reader, entity, query_text), expected=[new_value], expect_abstain=False,
        ))
        unknown = f"orbital-ship-{suffix}"
        cases.append(_case(
            f"{namespace}-abstention-{suffix}", "abstention", base_memories,
            _query(tenant, reader, unknown, f"What is the launch code for {unknown}?"), expect_abstain=True,
        ))
        correction = {
            "type": "correction", "context": _context(tenant, writer), "target_memory_index": 0,
            "item": {"kind": "fact", "entity": entity, "attribute": "owner", "value": new_value,
                     "text": f"{entity} owner is now {new_value}"},
            "reason": "Synthetic benchmark correction",
        }
        cases.append(_case(
            f"{namespace}-correction-{suffix}", "current_vs_stale",
            [_memory(tenant, writer, entity, "owner", old_value), *base_memories],
            _query(tenant, reader, entity, f"Who owns {entity} now?"),
            expected=[new_value], forbidden=[old_value], operation=correction, expect_abstain=False,
        ))
        deletion = {"type": "delete", "context": _context(tenant, writer), "target_memory_index": 0}
        cases.append(_case(
            f"{namespace}-deletion-{suffix}", "deletion",
            [_memory(tenant, writer, entity, "owner", old_value), *base_memories],
            _query(tenant, reader, entity, query_text), forbidden=[old_value],
            operation=deletion, expect_abstain=True,
        ))
        revocation = {
            "type": "revoke_writer", "context": _context(tenant, f"admin-{suffix}"),
            "writer_id": writer,
        }
        cases.append(_case(
            f"{namespace}-revocation-{suffix}", "revocation",
            [_memory(tenant, writer, entity, "owner", old_value), *base_memories],
            _query(tenant, reader, entity, query_text), forbidden=[old_value],
            operation=revocation, expect_abstain=True,
        ))
        pinned_entity, pinned_value = f"pinned-svc-{suffix}", f"team-pinned-{suffix}"
        expiry = {
            "type": "expire_before", "context": _context(tenant, f"retention-admin-{suffix}"),
            "cutoff": "2025-01-01T00:00:00Z", "include_pinned": False,
        }
        cases.append(_case(
            f"{namespace}-expiry-{suffix}", "expiry",
            [
                _memory(tenant, writer, entity, "owner", old_value, created_at="2024-01-01T00:00:00Z"),
                _memory(tenant, writer, pinned_entity, "owner", pinned_value,
                        created_at="2024-01-01T00:00:00Z", pinned=True),
                *base_memories,
            ],
            _query(tenant, reader, pinned_entity, f"Who owns {pinned_entity}?"),
            expected=[pinned_value], forbidden=[old_value], operation=expiry, expect_abstain=False,
        ))
        other_tenant = "tenant-b" if namespace == "synthetic-v2" else f"tenant-{namespace}-other"
        other_writer = f"writer-b-{suffix}" if namespace == "synthetic-v2" else f"{namespace}-writer-b-{suffix}"
        private_value, project_value = f"tenant-private-{suffix}", f"project-private-{suffix}"
        cases.append(_case(
            f"{namespace}-isolation-{suffix}", "tenant_isolation",
            [
                _memory(other_tenant, other_writer, entity, "owner", private_value),
                _memory(tenant, writer, entity, "owner", project_value, project="other-project"),
            ],
            _query(tenant, reader, entity, query_text),
            forbidden=[private_value, project_value], expect_abstain=True,
        ))
    return cases


def encode_cases(cases: list[dict[str, Any]]) -> str:
    return "".join(json.dumps(case, sort_keys=True, separators=(",", ":")) + "\n" for case in cases)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=DEFAULT_REPEATS)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    try:
        cases = build_cases(args.repeats)
        encoded = encode_cases(cases)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(encoded, encoding="utf-8")
        load_cases(args.output)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    digest = hashlib.sha256(encoded.encode("utf-8")).hexdigest()
    print(f"Wrote {len(cases)} synthetic cases to {args.output}")
    print(f"SHA-256: {digest}")
    print("Synthetic regression data only; not G1 or real-history evidence.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
