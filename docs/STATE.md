# State — AGM prototype

Last updated 2026-12-26. Entry point: [`context.md`](../context.md).

## Where we are

AGM is a v0.7.x local-only prototype. PR #66 merged as `9622a53`; the retrieval follow-up fixes are on `main` (`b5b6e73`, `77ec098`, `d7816d9`). Exact-head run [#781](https://github.com/yash936936/AGM/actions/runs/44638717065) passed all eight Ubuntu/Windows Python 3.11–3.14 jobs.

The task execution procedure is in [`docs/script.md`](script.md), indexed from [`context.md`](../context.md), and invoked by the user's instruction "run script.md". PR #69 merged as `6cc5cd8`; its exact-head CI run #841 passed all eight Python matrix jobs. The retrieval benchmark was skipped.

## UI implementation status

The owner-prioritized standalone React + TypeScript dashboard is implemented under `ui/` under D-054. PR #68 (`ui/dashboard-foundation`) is based on main commit `6cc5cd8`, is 68 commits ahead and zero behind, and is ready for merge after the documentation sync.

- Implemented: responsive shell, API health and in-memory key entry, Memory Explorer, Retrieval Lab, Active Memory context/review, Sessions/Handoff, entity-history Timeline, Connections/permissions, and retrieval-derived Graph Explorer.
- Timeline uses the existing tenant-scoped entity-history projection, not raw event payloads. Graph Explorer groups retrieved records by entity and seed/expanded status; the REST API does not expose a full edge list.
- D-055 tests use mocked REST responses. Exact-head PR run [#901](https://github.com/yash936936/AGM/actions/runs/51985027996), commit `65f41e7`, passed the UI build, Vitest component tests, Chromium responsive browser test, and all eight Ubuntu/Windows Python 3.11–3.14 jobs. Run #900 on the same head also passed. The retrieval benchmark was skipped because the PR lacks the `retrieval-benchmark` label; it is not accepted as passed.
- The latest Vercel preview for `65f41e7` is READY: [preview](https://agm-dashboard-u4jw16kmq-yashm15082005-gmailcoms-projects.vercel.app). Vercel SSO protection is enabled for non-custom domains.

## Batch 1 acceptance

**NOT ACCEPTED.** The paired benchmark job was skipped on push runs #780 and #781. The last available paired synthetic result was on `c6e9eb7`, not the final merged head. It showed 50.7% unanswerable correctness, below the roadmap requirement of at least 80%; synthetic results are diagnostic only. A final-head paired artifact and resolution of the unanswerable threshold are still required. No real-history evidence exists.

## Next work

1. Merge PR #68 after the documentation commit's exact-head checks pass, then verify the Vercel production deployment.
2. Run the paired base/head synthetic benchmark against the final retrieval code and inspect its artifact. Do not treat it as real-history evidence.
3. Address the Batch 1 unanswerable-correctness gap without reducing single-fact recall by more than 0.02; rerun tests and benchmark.
4. Batch 2 is **BLOCKED** until the owner freezes 20–40 de-identified, consented cases locally under private `eval/real/`. Raw cases must not be committed or uploaded; share aggregate reports only.

## Evidence and external gates

Synthetic benchmark evidence is diagnostic only. G1 (whether graph retrieval should remain on by default) is OPEN. Held-out real-history evaluation is NOT RUN. Independent security/privacy review is NOT PERFORMED. Third-party host validation is NOT VERIFIED. Remote access remains loopback-only; the project is not production-ready. A static Vercel frontend cannot reach a user's loopback-only AGM API and is not an operational remote service.

## Open defects and blockers

- DBG-007 / DBG-010: Batch 1 answer-slot, abstention and sibling-entity behavior is implemented, but acceptance awaits final benchmark evidence and the ≥0.80 unanswerable target.
- R0.5: old local working-folder retirement cannot be verified from GitHub.
- R0.4: v0.7.0 tagging remains gated on Batch 1 acceptance and package checks.
- R2.2–R2.4 / G1: blocked on the frozen private 20–40-case real-history set.
- R3.5: independent security reviewer not yet supplied.
- R3.6: controlled backend deployment and real-host validation remain outstanding.

---
**Next:** Return to [`context.md`](../context.md) before starting a new task.
