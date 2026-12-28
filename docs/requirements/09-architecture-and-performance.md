# Accuracy, latency and architecture

## What was measured

Ten facts, two phrasings each (natural and keyword-like), eight unanswerable prompts, plus 1,000 filler facts for accuracy. Top 3 results. Hash embedder. One Linux container.

This set is small and was written by me, and I chose the fixes after seeing the failures. Treat the numbers as direction, not proof. Repeat on your own frozen questions.

| Flat retrieval variant | Natural | Keyword-like | Silent on unanswerable |
|---|---|---|---|
| Today | 6/10 | 8/10 | 0/8 |
| Word-overlap gate | 6/10 | 8/10 | 6/8 |
| No guessed-slot abstention | 8/10 | 10/10 | 0/8 |
| Both | 8/10 | 10/10 | 6/8 |

Graph retrieval today: 5/10, 8/10, 6/8. A gate needing two shared words dropped natural recall to 2/10 or worse, so don't do that.

| Median flat retrieval | 1,000 facts | 5,000 facts |
|---|---|---|
| Today | 74 ms | 385 ms |
| With substring check before the regex | 21 ms | 76 ms |

The slow part was compiling one regular expression per entity name on every query. More than 512 distinct names overflows Python's pattern cache, so they are rebuilt each time. The existing 340 tests pass with the one-line check (`label.casefold() in query.casefold() and re.search(...)` in `store.py`). The 76 ms run also had slot abstention switched off. Graph mode (99 ms and 501 ms today) was not re-measured after the fix.

This corrects my audit and your roadmap item R5.1: at these sizes the vector scan is not the main cost.

The hook takes about 0.41 s per prompt. A version using only the Python standard library took about 0.10 s here, so the cost is mostly process start and imports.

## Accuracy and retrieval, in order

1. Remove abstention on guessed slots (P3).
2. Add the relevance gate (P9). The word-overlap version fails for paraphrases and other languages, so replace it with a score threshold once you have a real embedder.
3. Return a structured fact directly when the query names an entity and a stored attribute.
4. Store attribute synonyms per fact type, supplied by the writing agent, instead of regex lists.
5. Try a small local sentence embedder (your roadmap R2.1). Not tested here, so the gain is unknown.
6. Combine keyword and vector ranks with reciprocal rank fusion, then compare against today's weighted score.
7. Only then consider a reranker. It adds latency to every turn.

## Latency, in order

1. The substring check (P10).
2. Load entity aliases only for candidate entities.
3. Let SQLite full-text search pick candidates with tenant and project filters, then score those, plus a vector top-N.
4. Cache the vector matrix and use NumPy when you pass about 10,000 items.
5. Rewrite the hook with only the standard library (about 0.1 s measured). An HTTP hook calling AGM directly may be faster still; not measured.
6. Move usage-count writes off the read path.

## Memory architecture

Keep the event log as the source of truth. Change what sits around it.

| Layer | Holds | Change from today |
|---|---|---|
| Event log | Every change | Versioned; scrubbing is the only edit |
| Policy | One state-transition module | Today the rules are spread across paths |
| Current facts | One row per tenant, project, entity, attribute | New: exact lookups become a single indexed read, and conflicts are detected in one place |
| Episodes and procedures | Free text | Kept apart from facts, searched by text and vector |
| Indexes | Full text, vectors, edges | Rebuildable from the log |
| Retrieval | Exact fact, then text and vector, then edges if asked | Graph expansion becomes a last step, not the default, unless your comparison shows it wins |
| Clients | REST, CLI, hook, MCP | All through REST |

Do the policy module first. The current-facts table comes next and needs a migration (FR-02). Don't build a tiered topic hierarchy into AGM until your questions show that flat plus exact lookup is not enough.
