# State — AGM prototype

Last updated 2026-12-26. Entry point: [`context.md`](../context.md).

## Where we are

AGM is a v0.7.x local-only prototype. PR #66 merged as `9622a53`, adding isolated before/after synthetic benchmark environments. Follow-up retrieval fixes are on `main`:
- `b5b6e73`: correct exact-entity boundary matching.
- `77ec098`: separate the flat `location` answer slot from `region` and preserve direct entity facts for relationally worded queries.
- `d7816d9`: apply the same `location`/`region` answer-slot distinction in graph retrieval.

Exact-head GitHub Actions run [#781](https://github.com/yash936936/AGM/actions/runs/44638717065), commit `d7816d9`, passed all eight Ubuntu/Windows Python 3.11–3.14 jobs. Those jobs include pytest, repository hygiene, REST smoke client and package inspection. Run #780 on `77ec098` failed two historical-location tests; #781 passed after the graph slot-mapping fix.

The task execution procedure is documented in [`docs/script.md`](script.md) and indexed from [`context.md`](../context.md). It is invoked when the user says "run script.md". It requires a task ledger, bounded implementation loops, evidence-backed verification, synchronized documentation, and a final PR audit. PR #69 merged as `6cc5cd8`. Its exact-head CI run #841 passed all eight Python matrix jobs; the retrieval benchmark was skipped.

## Batch 1 acceptance

**NOT ACCEPTED.** The paired benchmark job was skipped on push runs #780 and #781. The last available paired synthetic result was on `c6e9eb7`, not the final merged head. It showed 50.7% unanswerable correctness, below the roadmap requirement of at least 80%; synthetic results are diagnostic only. A final-head paired artifact and resolution of the unanswerable threshold are still required. No real-history evidence exists.

## Next work

1. Run the paired base/head synthetic benchmark against the final retrieval code and inspect its artifact. Do not treat it as real-history evidence.
2. Address the Batch 1 unanswerable-correctness gap without reducing single-fact recall by more than 0.02; rerun tests and benchmark.
3. Batch 2 is **BLOCKED** on the owner freezing 20–40 de-identified, consented cases locally under the private `eval/real/` path. The repository already has the local authoring script, evaluator, keyword baseline, protocol and runbook. Do not create/run the real-history harness or evaluation before the cases are frozen. Raw cases must not be committed or uploaded; share aggregate reports only.
4. After the cases are frozen, build the aggregate-only multi-baseline runner and agent A/B harness described in `docs/BUILD-PLAN.md`.

## Evidence and external gates

Synthetic benchmark evidence is diagnostic only. G1 (whether graph retrieval should remain on by default) is OPEN. Held-out real-history evaluation is NOT RUN. Independent security/privacy review is NOT PERFORMED. Third-party host validation is NOT VERIFIED. Remote access remains loopback-only; the project is not production-ready.

## UI implementation status

The owner-prioritized standalone React + TypeScript dashboard is on branch `ui/dashboard-foundation`, PR #68. D-054 keeps the frontend separate from the Python core and frozen REST contracts. D-055 adds component and browser-test tooling.

- Implemented: responsive dashboard shell, API health and in-memory key entry, Memory Explorer, Retrieval Lab, Active Memory context/review, Sessions/Handoff, entity-history Timeline, Connections/permissions, and retrieval-derived Graph Explorer.
- The timeline uses the existing entity-history projection, not raw event payloads. The graph view groups retrieved records by entity and seed/expanded status; the REST API does not expose a full edge list.
- Frontend tests use Vitest and Playwright. The UI CI workflow runs build, component tests and Chromium browser tests.
- Earlier exact-head run #827 failed because literal escaped newline characters corrupted `ui/src/App.tsx`. That source was corrected. The exact-head GitHub Actions run for the current PR head is queued, so the latest build, component tests and browser tests remain unverified.
- PR #68 is one commit behind `main` after PR #69 merged. Synchronize, inspect the merge result and require green exact-head CI before merging.

## Safety and deployment boundary

The frontend uses existing authenticated REST routes. API keys remain in React memory only. The frontend rejects non-loopback API origins before attaching keys, and the backend continues to enforce tenant scope, permissions and loopback-only access. Connections accept only literal loopback HTTP endpoints. Active-memory review is advisory and never writes.

The Vercel project `agm-dashboard` is linked to `ui/`. Preview deployments have built successfully, including a READY deployment for branch commit `6d87450d`. This is an earlier branch commit, not the latest PR head. A static Vercel deployment cannot reach an AGM API running on the user's loopback interface. Do not present it as an operational remote service. Public API deployment, CORS expansion and non-loopback binding remain blocked by G2 until the threat model and independent security review pass.

## Open defects and blockers

- DBG-007 / DBG-010: Batch 1 answer-slot, abstention and sibling-entity behavior is implemented, but acceptance is pending final benchmark evidence and the ≥0.80 unanswerable target.
- R0.5: old local working-folder retirement cannot be verified from GitHub.
- R0.4: changelog and local release procedure exist; v0.7.0 tagging remains gated on Batch 1 acceptance and package checks.
- R2.2–R2.4 / G1: blocked on the frozen private 20–40-case real-history set.
- R3.5: independent security reviewer not yet supplied.
- R3.6: deploy account and tested controlled deployment remain outstanding.

---
**Next:** Return to [`context.md`](../context.md) before starting a new task.
