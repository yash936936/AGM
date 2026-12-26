# State — AGM prototype

Last updated 2026-12-27. Entry point: [`context.md`](../context.md).

## Where we are

AGM remains a v0.7.x local-only prototype. Default branch baseline for this task: `main` at `2e59119909c05b4f4193c921df79ccf3f32847be`. Existing core CI evidence and open research/security gates are recorded below and in the dated status log.

The React + TypeScript dashboard from PR #68 is merged as `d1dbf58`. It remains a static frontend for a loopback-only API. Vercel hosting does not make the local API remotely reachable and does not pass G2.

## UI follow-up execution

Branch: `ui/phase-a-identity-reliability`.

- Phase A implementation added: private UI state clears when the API URL/key changes; API-backed modules remount; stale retrieval/history responses are ignored; explicit clear-key/sign-out; health status now means reachability only; global render error boundary; identity and stale-response regression tests.
- Phase A verification: **NOT RUN locally**. PR #70 is open; exact-head GitHub Actions checks remain queued with no completed jobs. The Vercel status check returned a build-rate-limit failure; no preview deployment is available from this run. The two-user backend isolation test and real-data browser test remain unverified.
- Phases B–E are not accepted. Phase B can use existing memory write/supersede/delete, session create/list/close and handoff save/resume/readback routes after Phase A passes; no handoff packet-list route exists, and active proposal execution remains library-only under D-044. Raw event/full graph inspection need API contracts; automatic model-turn integration needs an owner-approved architecture; real-history testing and independent security review require owner actions.

## Batch 1 and evidence gates

Batch 1 retrieval acceptance remains **NOT ACCEPTED**. The paired final-head benchmark artifact and the unanswerable-correctness threshold remain open. Synthetic results are diagnostic only.

Batch 2 / G1 is blocked until the owner freezes 20–40 de-identified, consented cases locally under private `eval/real/`. Raw histories must not be committed or uploaded.

G2 remains closed pending the threat model/data-flow review and independent security/privacy reviewer sign-off. Remote binding remains refused. Third-party host validation and production remote deployment are not verified.

## Open blockers

- R2.2–R2.4 / G1: owner-frozen private real-history cases and aggregate-only evaluation.
- R3.5 / G2: independent security/privacy reviewer and sign-off.
- R3.6 / R4: controlled deployment account, backup/restore and two real-host acceptance, only after G2.
- UI Phase A: PR #70 exact-head CI queued; browser regression evidence pending.
- UI Phases B–E: scoped implementation remains pending or blocked by frozen contracts and owner acceptance as detailed in `docs/BUILD-PLAN.md`.

---
**Next:** Return to [`context.md`](../context.md) before starting a new task.
