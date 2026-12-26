# State — AGM prototype

Last updated 2026-12-26. Entry point: [`context.md`](../context.md).

## Where we are

AGM is a v0.7.x local-only prototype. PR #66 merged as `9622a53`; retrieval follow-up fixes are on `main` (`b5b6e73`, `77ec098`, `d7816d9`). Exact-head run [#781](https://github.com/yash936936/AGM/actions/runs/44638717065) passed all eight Ubuntu/Windows Python 3.11–3.14 jobs.

The task execution procedure is in [`docs/script.md`](script.md), indexed from [`context.md`](../context.md), and invoked when the user says "run script.md". PR #69 merged as `6cc5cd8`; its exact-head CI run #841 passed all eight Python matrix jobs. The retrieval benchmark was skipped.

## UI implementation and deployment

The owner-prioritized React + TypeScript dashboard is implemented under `ui/` under D-054 and D-055. PR #68 was squash-merged as [`d1dbf58`](https://github.com/yash936936/AGM/commit/d1dbf584ace8a8087ae675a370638a521b277508).

- Implemented: responsive shell, API health and in-memory key entry, Memory Explorer, Retrieval Lab, Active Memory context/review, Sessions/Handoff, tenant-scoped entity-history Timeline, Connections/permissions, and retrieval-derived Graph Explorer.
- Timeline uses the existing entity-history projection, not raw event payloads. Graph Explorer groups retrieved records by entity and seed/expanded status; the REST API does not expose a full edge list.
- Exact-head run [#902](https://github.com/yash936936/AGM/actions/runs/51986079383) on feature commit `74ee520` passed the UI type-check/build, Vitest component tests, Chromium responsive browser test, and all eight Ubuntu/Windows Python 3.11–3.14 jobs. The retrieval benchmark was skipped because the PR lacked the `retrieval-benchmark` label; it is not accepted as passed.
- Vercel production deployment [`dpl_HkFmvbNNpYCHvNg5fZnDAQP7QtW9`](https://vercel.com/yashm15082005-gmailcoms-projects/agm-dashboard/HkFmvbNNpYCHvNg5fZnDAQP7QtW9) is READY for merge commit `d1dbf58`: [production deployment](https://agm-dashboard-5mx56gi0m-yashm15082005-gmailcoms-projects.vercel.app). Vercel SSO protection remains enabled for non-custom domains.
- The deployment is static UI only. It cannot reach a user's loopback-only AGM API. No public API, CORS expansion, non-loopback binding or backend deployment was made.

## Batch 1 acceptance

**NOT ACCEPTED.** The paired benchmark job was skipped on push runs #780 and #781. The last available paired synthetic result was on `c6e9eb7`, not the final merged head. It showed 50.7% unanswerable correctness, below the roadmap requirement of at least 80%; synthetic results are diagnostic only. A final-head paired artifact and resolution of the unanswerable threshold are still required. No real-history evidence exists.

## Next work

1. Run the paired base/head synthetic benchmark against the final retrieval code and inspect its artifact. Do not treat it as real-history evidence.
2. Address the Batch 1 unanswerable-correctness gap without reducing single-fact recall by more than 0.02; rerun tests and benchmark.
3. Batch 2 is **BLOCKED** until the owner freezes 20–40 de-identified, consented cases locally under private `eval/real/`. Raw cases must not be committed or uploaded; share aggregate reports only.
4. After cases are frozen, build the aggregate-only multi-baseline runner and agent A/B harness described in `docs/BUILD-PLAN.md`.

## Evidence and external gates

Synthetic benchmark evidence is diagnostic only. G1 (whether graph retrieval should remain on by default) is OPEN. Held-out real-history evaluation is NOT RUN. Independent security/privacy review is NOT PERFORMED. Third-party host validation is NOT VERIFIED. Remote access remains loopback-only; the project is not production-ready.

## Open defects and blockers

- DBG-007 / DBG-010: Batch 1 answer-slot, abstention and sibling-entity behavior is implemented, but acceptance awaits final benchmark evidence and the ≥0.80 unanswerable target.
- R0.5: old local working-folder retirement cannot be verified from GitHub.
- R0.4: v0.7.0 tagging remains gated on Batch 1 acceptance and package checks.
- R2.2–R2.4 / G1: blocked on the frozen private 20–40-case real-history set.
- R3.5: independent security reviewer not yet supplied.
- R3.6: controlled backend deployment and real-host validation remain outstanding.

---
**Next:** Return to [`context.md`](../context.md) before starting a new task.
