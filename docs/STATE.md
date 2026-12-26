# State — AGM prototype

Last updated 2026-12-27. Entry point: [`context.md`](../context.md).

## Where we are

AGM remains a v0.7.x local-only prototype. Default branch baseline for the retrieval optimization task: `9ddc443a617577291dee0c636cd27e97e9259c6d`. The UI Phase A reliability/identity work was merged on this baseline; it does not alter the backend security boundary.

The React + TypeScript dashboard from PR #68 is merged as `d1dbf58`. Vercel hosting remains a static frontend and cannot reach the local loopback AGM API.

## Retrieval optimization work

Branch: `retrieval/latency-accuracy-persistence`.

- RET-A1: added scope-first SQLite indexes for tenant/project/status node retrieval, fact/attribute lookups, tenant/type event scans, reverse alias lookup and directional typed-edge traversal.
- RET-A2: retrieval alias scans now load only aliases for entity IDs in the already eligible candidate rows.
- D-059 and DBG-015 record the rationale and source finding. Schema bootstrap tests and a cross-tenant alias regression test (covering mention detection and lexical relevance) are now present; exact-head CI remains pending.
- Exact-head CI: queued in run #1022 on `d585fdc6a194b0bff87111df0e25f38f4ca1e210`; all eight Python matrix jobs, UI build and retrieval benchmark remained queued at last inspection. No job has completed. Earlier runs #1010 and #1012 target older heads and are not acceptance evidence. No latency or accuracy improvement is claimed. Index storage/write overhead and query-plan selection remain unmeasured.
- Exact vector search still scans eligible tenant/project embeddings. ANN is deferred until a reproducible 10k/100k/1M baseline establishes the need and a dependency/architecture decision is accepted.
- Ranking/abstention calibration is deferred until the frozen paired benchmark and held-out evaluation are available. Do not tune against held-out cases.
- Importance scoring, consolidation and adaptive feedback are not implemented by this loop. Existing decay and read-only lifecycle-candidate logic must be evaluated before adding new persistence semantics. Any new mutation must be event-first, replayable and preserve delete/revocation distinctions.

## Acceptance and external gates

- Batch 1 retrieval acceptance remains **NOT ACCEPTED**. Final-head paired benchmark evidence and the unanswerable-correctness threshold remain open.
- G1 / real-history evaluation is blocked until the owner freezes 20–40 de-identified, consented cases locally under private `eval/real/`. Raw histories must not be committed or uploaded.
- G2 remains closed pending threat-model/data-flow review and independent security/privacy reviewer sign-off. Remote binding remains refused.
- Third-party host validation and production remote deployment remain unverified.

## Next

PR #73 is open against `main` at `d585fdc6a194b0bff87111df0e25f38f4ca1e210`. Inspect run #1022, repair any failures, then capture query-plan, paired performance and scale measurements. Continue ranking, ANN, persistence and feedback loops only when their evidence and accepted design gates are met.
