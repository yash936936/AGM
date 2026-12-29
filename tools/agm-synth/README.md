# AGM synthetic test kit

Everything in the data is invented. The kit sits outside the repo and uses a temporary database and test keys, so your own memory is untouched.

## Run

With AGM installed (`pip install -e ".[dev]"` in the repo):

    python generate.py --services 100 --noise 500 --seed 1 --out data.json
    python run.py data.json

It writes `report.json` and `graph.html` (open it in a browser). The graph exporter opens its source database read-only and scopes graph counts and output to the requested tenant.

## What it checks

| Part | Measures |
|---|---|
| Retrieval, flat and graph | keyword, natural wording, updated facts, past dates, one-hop, unanswerable, unrelated |
| Latency | write and retrieve, p50 and p95, over local HTTP |
| Execution | trust, delete, revoke, isolation, idempotency, redaction, injection, bad dates, parallel writes |
| Graph | entities, links, and which edge types the built-in snapshot would return |

## How to use it

1. Run it now and keep `report.json` as the baseline.
2. After each change, rerun with the same seed and compare.
3. Add your own questions: `python run.py data.json --manual mine.json`, where `mine.json` is a list of `{"cat": "mine", "q": "...", "want": "value"}`. Use `null` for questions that should return nothing.
4. Grow it for latency: `--services 200 --noise 5000`, then `--noise 20000`.

## Limits

- The questions come from a few templates, so scores show regressions better than real-world quality. A different seed changes names, not phrasing.
- "Unrelated" and "unanswerable" pass only if nothing at all is returned. That is strict on purpose, because a hook would inject whatever comes back.
- The CI integration test executes the security scenarios against a throwaway loopback API. It does not test the dashboard, the hook or the MCP wrapper; check those separately.
- Server and client share one process, so latency is a little optimistic about network cost and pessimistic under CPU contention.
