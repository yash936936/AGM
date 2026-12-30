# State — AGM prototype

Last updated 2026-12-30. Entry point: context.md.

## Baseline and current branches

- Default branch: main at `d632bef4c7ce3d50c8903cbc9c109b36258863e2` (PR #83 merge).
- Main push CI run #1190 passed; security audit run #50 passed. The local test suite was NOT RUN in this task.
- PR #82 (Batch 2 A/B metrics analyzer) and PR #83 (MCP guide/synthetic graph security) are merged.
- PR #86 (comparative retrieval baselines, D-072 synthetic 64-case suite and MCP planning) remains open. Exact-head run #1215 passed its UI, Python 3.11–3.14 Ubuntu/Windows matrix, hygiene, REST smoke and package checks; no real-history evidence or G1 verdict.
- PR #87 (NVIDIA dashboard and D-073 MCP transport config) remains open and depends on PR #86. Exact-head run #1229 on `dcd6f61b8cf6196be230441e1750787ce3cceeb1` passed the UI build/component/responsive tests and all eight Ubuntu/Windows Python 3.11–3.14 jobs. Security audit #64 passed. Vercel preview is stale/rate-limited; no current deployment is claimed.
- Neither PR #86 nor #87 is merged. Do not merge without explicit owner authorization.

## Batch 2 — real-data evidence / G1

- PR #82's paired agent A/B metrics analyzer is merged. It analyzes operator-run same-task outcomes; it does not execute agents or judge task success.
- PR #86 adds fixture-level BM25, HashEmbedder-vector and whole-log comparators plus a deterministic synthetic 64-case regression corpus. These are not real-history evidence.
- The real-history case builder and evaluator exist, but required baselines are not all integrated into that workflow. No real-data run or live agent A/B run has been performed.
- Blocked until the owner freezes 20–40 de-identified, consented cases locally under private `eval/real/`. Raw histories must not be uploaded or committed. No G1 decision may be inferred from synthetic results.

## Batch 3 — scale and storage

- Blocked on G1 by the build plan. No 10k/100k/1M scale measurements, embedder migration, event-log versioning or R5 implementation is started.
- Do not begin graph-specific scale work until G1 decides graph ON/OFF.

## Batch 4 — security hardening / G2 preparation

- Existing controls include SHA-256 key hashes, hot-reloading key registry, loopback-only binding, per-process rate limiting, generic unhandled 500 responses, common API security headers, and append-only metadata-only audit for connection administration plus memory/handoff API operations (D-074).
- Remaining R3.1: key expiry, rotation, and managed credential store are not implemented. A credential-store/lifecycle contract is required before changing the existing key-file compatibility.
- R3.2: D-074 adds metadata-only audit rows for memory write/retrieve/history/supersede/delete, active context, writer revocation and handoff save/resume/readback. Memory mutations and audit appends share one transaction. New API tests cover content exclusion and rollback when audit append fails; exact-head CI pending. Audit retention and independent review of all exception/log paths remain open.
- R3.3: new tests exercise insufficient-scope denial on every authenticated route, cross-tenant/project guessed IDs for memory/session/connection resources, and cross-tenant handoff IDs. Memory delete/supersede now include project predicates. Handoff packets lack project identity in both schema and source events; cross-project isolation requires a numbered migration decision and legacy-packet policy. Exact-head CI is pending.
- R3.4: builder-prepared draft at `docs/acceptance/threat_model.md`; checklist records source-inspected controls and gaps. This is not an independent review and does not close R3.4.
- Current work branch: `batch4/security-threat-model`. `src/agm/store.py` now enforces project scope on memory delete and supersede. Handoff runtime behavior is unchanged pending a schema/migration decision. REST request/response schemas are unchanged. Local pytest NOT RUN. Exact-head CI must verify the regressions before R3.3 coverage is accepted.

## MCP and deployment

- MCP remains optional STDIO over AgmClient with five tools. Independent real-host acceptance is NOT VERIFIED.
- D-070 remains binding: dashboard MCP page is read-only; it must not start processes, store credentials, proxy MCP or claim host acceptance.
- D-073 exists on open PR #87: STDIO default; optional Streamable HTTP design is separately gated; OAuth 2.1 preferred; no static bearer fallback approved. No HTTP listener or token lifecycle is implemented.
- G2 remains CLOSED. No non-loopback bind, public backend, remote MCP transport or production deployment.

## Next

1. Finish R3.3 by deciding and implementing fail-closed project identity for new handoff packets and legacy packets; keep exact-head CI green for D-074.
2. Approve the local credential-store, expiry, rotation and migration design before R3.1 implementation; define audit retention and review exception/log paths.
3. Owner freezes 20–40 private real-history cases; then finish E1 comparators, run Batch 2 and decide G1.
4. Only after G1, start Batch 3 measurements. Keep G2 closed until independent R3.5 sign-off.
