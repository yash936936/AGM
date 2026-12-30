"""Aggregate-only retrieval baselines for frozen AGM evaluation fixtures.

BM25 and HashEmbedder vector-only ranking operate on the same lifecycle-filtered,
tenant/project-scoped memory candidates. Whole-log-in-context exposes every eligible
active value and is an intentionally high-context upper-bound, not a production
retriever. No case IDs, prompts, memory text, or retrieved values enter reports.
"""
from __future__ import annotations

from datetime import datetime, timezone
import math
import re
import time
from typing import Any

from agm.embed import HashEmbedder

_TOKEN = re.compile(r"[\w]+", re.UNICODE)
_VECTOR = HashEmbedder()


def _tokens(value: str) -> list[str]:
    return [token for token in _TOKEN.findall(value.casefold()) if len(token) > 1]


def _timestamp(value: str | None) -> datetime | None:
    if not value:
        return None
    text = value[:-1] + "+00:00" if value.endswith("Z") else value
    parsed = datetime.fromisoformat(text)
    return parsed.replace(tzinfo=timezone.utc) if parsed.tzinfo is None else parsed


def _active_memories(case: dict[str, Any]) -> list[dict[str, Any]]:
    """Replay labelled lifecycle operations without invoking AGM retrieval."""
    memories = [
        {"tenant_id": m.get("tenant_id"), "project": m.get("project", "eval"),
         "writer_id": m.get("writer_id", "eval-writer"), "created_at": m.get("created_at"),
         "item": dict(m["item"]), "active": True}
        for m in case["memories"]
    ]
    for op in case.get("operations", []):
        kind = op["type"]
        if kind in {"delete", "correction"}:
            target = op["target_memory_index"]
            if 0 <= target < len(memories):
                memories[target]["active"] = False
            if kind == "correction":
                ctx = op["context"]
                memories.append({
                    "tenant_id": ctx["tenant_id"], "project": ctx.get("project", "eval"),
                    "writer_id": ctx.get("writer_id", "eval-writer"), "created_at": None,
                    "item": dict(op["item"]), "active": True,
                })
        elif kind == "revoke_writer":
            ctx = op["context"]
            since = _timestamp(op.get("since"))
            for memory in memories:
                if (memory["tenant_id"] != ctx["tenant_id"]
                    or memory["writer_id"] != op["writer_id"]):
                    continue
                created = _timestamp(memory["created_at"])
                if since and created and created < since:
                    continue
                # Missing event timestamps cannot prove the memory predates the
                # revocation cutoff. Conservatively exclude it, deterministically.
                memory["active"] = False
        elif kind == "expire_before":
            cutoff = _timestamp(op["cutoff"])
            ctx = op["context"]
            for memory in memories:
                created = _timestamp(memory["created_at"])
                if (memory["active"] and created and created <= cutoff
                    and memory["tenant_id"] == ctx["tenant_id"]
                    and memory["project"] == ctx.get("project", "eval")
                    and (op.get("include_pinned", False) or memory["item"].get("pin") is not True)):
                    memory["active"] = False
    query = case["query"]
    return [m for m in memories if m["active"]
            and m["tenant_id"] == query["tenant_id"]
            and m["project"] == query.get("project", "eval")]


def _document(item: dict[str, Any]) -> str:
    return " ".join(str(item.get(k, "")) for k in ("kind", "entity", "attribute", "value", "text"))


def _bm25_scores(query: str, documents: list[str]) -> list[float]:
    query_terms = _tokens(query)
    tokenized = [_tokens(doc) for doc in documents]
    if not tokenized:
        return []
    avgdl = sum(map(len, tokenized)) / len(tokenized) or 1.0
    df = {term: sum(term in set(doc) for doc in tokenized) for term in set(query_terms)}
    scores = []
    for doc in tokenized:
        counts: dict[str, int] = {}
        for term in doc:
            counts[term] = counts.get(term, 0) + 1
        score = 0.0
        for term in query_terms:
            frequency = counts.get(term, 0)
            if not frequency:
                continue
            idf = math.log(1 + (len(tokenized) - df[term] + 0.5) / (df[term] + 0.5))
            score += idf * (frequency * 2.2) / (frequency + 1.2 * (0.25 + 0.75 * len(doc) / avgdl))
        scores.append(score)
    return scores


def _evaluate(cases: list[dict[str, Any]], method: str, top_k: bool) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    total_started = time.perf_counter()
    for case in cases:
        started = time.perf_counter()
        memories = _active_memories(case)
        query = case["query"]
        query_text = str(query["text"]) + " " + str(query.get("entity", ""))
        docs = [_document(m["item"]) for m in memories]
        if method == "bm25":
            scores = _bm25_scores(query_text, docs)
        elif method == "hash_vector_cosine":
            query_vector = _VECTOR.embed(query_text)
            scores = [float(_VECTOR.embed(doc) @ query_vector) for doc in docs]
        else:
            scores = [1.0] * len(docs)
        ranked = sorted(range(len(docs)), key=lambda i: (scores[i], -i), reverse=True)
        if top_k:
            ranked = [i for i in ranked if scores[i] > 0][:max(1, int(query.get("k", 5)))]
        retrieved = {str(memories[i]["item"].get("value")) for i in ranked
                     if memories[i]["item"].get("value") is not None}
        expected, forbidden = set(case.get("expected_values", [])), set(case.get("forbidden_values", []))
        missing, leaked = expected - retrieved, forbidden & retrieved
        expected_abstain = case.get("expect_abstain")
        abstain_ok = expected_abstain is None or (not ranked) is expected_abstain
        rows.append({
            "expected": len(expected), "missing": len(missing), "forbidden": len(forbidden),
            "leaks": len(leaked), "abstain_checked": expected_abstain is not None,
            "abstain_ok": abstain_ok, "passed": not missing and not leaked and abstain_ok,
            "latency_ms": (time.perf_counter() - started) * 1000,
        })
    elapsed = time.perf_counter() - total_started
    count = len(rows)
    expected = sum(r["expected"] for r in rows)
    missing = sum(r["missing"] for r in rows)
    checked = [r for r in rows if r["abstain_checked"]]
    latencies = sorted(r["latency_ms"] for r in rows)
    def pct(p: float) -> float | None:
        if not latencies:
            return None
        return round(latencies[min(len(latencies) - 1, int((len(latencies) - 1) * p))], 4)
    return {
        "method": method, "cases": count,
        "case_passes": sum(r["passed"] for r in rows),
        "case_pass_rate": round(sum(r["passed"] for r in rows) / count, 6) if count else None,
        "expected_values": expected, "missing_expected_values": missing,
        "expected_value_recall": round((expected - missing) / expected, 6) if expected else None,
        "forbidden_values": sum(r["forbidden"] for r in rows),
        "forbidden_value_leaks": sum(r["leaks"] for r in rows),
        "abstention_cases": len(checked),
        "abstention_accuracy": round(sum(r["abstain_ok"] for r in checked) / len(checked), 6) if checked else None,
        "latency_ms": {"p50": pct(0.50), "p95": pct(0.95), "p99": pct(0.99)},
        "throughput_cases_per_second": round(count / elapsed, 4) if elapsed else None,
        "note": {
            "bm25": "In-memory BM25 over lifecycle-filtered fixture documents; not AGM SQLite FTS.",
            "hash_vector_cosine": "Cosine ranking with AGM HashEmbedder (hash-256-v1); not a semantic sentence-embedding model.",
            "whole_log_in_context": "All active tenant/project-scoped fixture values are exposed; high-context upper-bound with no top-k truncation.",
        }[method],
    }


def evaluate_comparative_baselines(cases: list[dict[str, Any]]) -> dict[str, Any]:
    """Return aggregate BM25, vector-only, and whole-log baseline metrics."""
    return {
        "bm25": _evaluate(cases, "bm25", True),
        "vector_only": _evaluate(cases, "hash_vector_cosine", True),
        "whole_log_in_context": _evaluate(cases, "whole_log_in_context", False),
    }
