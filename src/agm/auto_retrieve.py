# SPDX-License-Identifier: Apache-2.0
"""Adaptive retrieval: flat while a project is small, graph once it grows.

Relational questions always use the graph. Other answers must pass a relevance
check, so a question about something that was never stored returns nothing.
The synonym groups are a stop-gap for a real semantic embedder.
"""
from __future__ import annotations

import os
import re
from difflib import SequenceMatcher

from .retrieve import _ENTITY_SUMMARY_RE, _STOP_WORDS, _UNTRUSTED_NOTICE, _query_relation_intent
from .models import RetrieveResult, RetrieveRoute

DEFAULT_GRAPH_THRESHOLD = 500  # active memories; a starting guess, not a measured crossover
_GROUPS = [
    "owner own owns responsible lead maintain maintainer charge", "deadline due ship launch",
    "database db datastore", "language written coded programmed runtime stack",
    "region host hosted hosting deploy deployed deployment location", "oncall call page pager escalate contact",
    "editor ide", "timezone zone", "limit requests throughput quota", "version release releasing",
    "time schedule start", "budget cost spend price", "salary pay compensation", "repo repository code source",
]
_FILLER = _STOP_WORDS | set(
    "my much many long take takes use uses used get got say said does done know like current currently "
    "now daily about any some will should set need called name".split())
_GENERIC = {"service", "site", "team", "app", "project", "system", "server"}


def _concept(word: str) -> str:
    for index, group in enumerate(_GROUPS):
        words = group.split()
        if word in words or word.rstrip("s") in words:
            return f"g{index}"
    if len(word) > 4:  # typos and spelling variants of a known word
        for index, group in enumerate(_GROUPS):
            if any(len(w) > 4 and SequenceMatcher(None, word, w).ratio() >= 0.85 for w in group.split()):
                return f"g{index}"
    return word[:-1] if len(word) > 3 and word.endswith("s") else word


def _words(text: str) -> list[str]:
    text = text.casefold().replace("on-call", "oncall").replace("time zone", "timezone")
    return [w for w in re.findall(r"[a-z0-9]+", text) if len(w) > 1]


def _concepts(text: str) -> set[str]:
    return {_concept(w) for w in _words(text) if w not in _FILLER}


def _near(asked: set[str], stored: set[str]) -> set[str]:
    """Asked words that match stored ones exactly or by spelling (licence/license, typos)."""
    return {a for a in asked if a in stored or (len(a) > 4 and any(
        len(b) > 4 and SequenceMatcher(None, a, b).ratio() >= 0.83 for b in stored))}


def relevant(query: str, rows) -> list[tuple[float, object]]:
    """Score rows that actually address the question; an empty list means abstain."""
    asked = _concepts(query)
    text = " " + " ".join(_words(query)) + " "
    names = {r["canonical_entity"]: _words(r["canonical_entity"]) for r in rows if r["canonical_entity"]}
    mentioned = {n for n, w in names.items() if w and f" {' '.join(w)} " in text}
    if not mentioned:
        mentioned = {n for n, w in names.items() if (set(w) - _GENERIC) & set(_words(query))}
    scored = []
    for row in rows:
        body = _concepts(f"{row['text']} {row['attribute'] or ''} {row['value'] or ''}")
        if mentioned:
            if row["canonical_entity"] not in mentioned:
                continue
            rest = asked - {_concept(w) for w in names[row["canonical_entity"]]}
            if not rest or _ENTITY_SUMMARY_RE.search(query):
                scored.append((0.5, row))
                continue
            in_attribute = len(_near(rest, _concepts(row["attribute"] or ""))) / len(rest)
            in_body = len(_near(rest, body)) / len(rest)
            if in_attribute or in_body >= 0.5:
                scored.append((0.6 * in_attribute + 0.4 * in_body, row))
        elif asked:
            coverage = len(_near(asked, body | _concepts(row["canonical_entity"] or ""))) / len(asked)
            if coverage >= 0.6:
                scored.append((coverage, row))
    best = max((s for s, _ in scored), default=0.0)
    return sorted((p for p in scored if p[0] >= best * 0.7), key=lambda p: (-p[0], str(p[1]["id"])))


def auto_retrieve(store, ctx, query: str, **options) -> RetrieveResult:
    threshold = int(os.environ.get("AGM_GRAPH_THRESHOLD", DEFAULT_GRAPH_THRESHOLD))
    size = store.conn.execute(
        "SELECT COUNT(*) FROM nodes WHERE tenant = ? AND project = ? AND status = 'active'",
        (ctx.tenant_id, ctx.project)).fetchone()[0]
    special = any(options.get(key) for key in ("as_of", "include_superseded", "high_stakes", "include_contested"))
    if _query_relation_intent(query) or special:
        return store.retrieve(ctx, query, expand=True, **options)
    k = options.get("k", 8)
    sql = ("SELECT n.*, e.canonical AS canonical_entity FROM nodes n LEFT JOIN entities e ON e.id = n.entity_id "
           "WHERE n.tenant = ? AND n.project = ? AND n.status = 'active'")
    params: list[object] = [ctx.tenant_id, ctx.project]
    use_graph = size > threshold
    if use_graph or options.get("entity"):
        base = store.retrieve(ctx, query, expand=use_graph, entity=options.get("entity"), k=50)
        ids = [item.id for item in base.items]
        sql += f" AND n.id IN ({','.join('?' * len(ids)) or 'NULL'})"
        params += ids
    rows = store.conn.execute(sql, params).fetchall()
    ranked = relevant(query, rows)[:k]
    items = [store._row_node(row, score) for score, row in ranked]
    reason = None
    if not items:
        # Never return a guess. Name the stored fields (no values) so the caller can ask precisely.
        asked = _concepts(query)
        fields: dict[str, set[str]] = {}
        for row in rows:
            name = row["canonical_entity"]
            if name and row["attribute"] and asked & _concepts(name):
                fields.setdefault(name, set()).add(row["attribute"])
        hint = "; ".join(f"{n} has: {', '.join(sorted(a))}" for n, a in sorted(fields.items())[:3])
        reason = "No stored memory clearly answers this."
        if hint:
            reason += f" Stored fields: {hint}. If one is what you mean, ask again using that word."
    return RetrieveResult(
        items=items,
        route=RetrieveRoute(seed_n=len(items), expanded_n=0, widened=False, expand_used=use_graph),
        abstain=not items, abstain_reason=reason, notice=_UNTRUSTED_NOTICE)
