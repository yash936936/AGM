# State — AGM prototype

Last updated 2026-12-30. Entry point: context.md.

## Baseline and merged work
- Default branch: `main` at `3977ab2c305f9b042425ec32f754989ea923370a`.
- PR #86 comparative fixture baselines and D-072 synthetic 64-case suite are merged. Exact-head run #1206 passed UI, browser/component tests, hygiene, Ubuntu/Windows Python 3.11–3.14, REST smoke and package checks; paired synthetic flat/graph benchmark passed. These are synthetic diagnostics only.
- PR #87 NVIDIA dashboard design and D-073 MCP transport decision are merged. STDIO remains default; Streamable HTTP remains separately gated; no OAuth issuer, token lifecycle, HTTP listener or dashboard credential manager is implemented.
- PR #82 and PR #83 were merged earlier. Main remains loopback-only. No production remote backend is deployed.
- Current Batch 4 work is on `batch4/security-hardening-current`; PR #89 is pending exact-head CI. PR #88 was left on its obsolete pre-#86/#87 base and is superseded by #89; no PR was merged by this task.
- Local pytest and host development commands are NOT RUN under `docs/script.md`.

## Batch 2 — real-data evidence / G1
- PR #82's paired agent A/B metrics analyzer is merged. It consumes operator-run outcomes; it does not execute agents or judge task success.
- PR #86 adds fixture-level BM25, HashEmbedder-vector and whole-log comparators plus D-072's deterministic synthetic corpus. These do not constitute real-history evidence.
- The real-history workflow still does not integrate every required comparator. No real-data run or live agent A/B run has been performed.
- Blocked until the owner freezes 20–40 de-identified, consented cases locally under private `eval/real/`. Raw histories must not be uploaded or committed. No G1 decision may be inferred from synthetic results.

## Batch 3 — scale and storage
- Blocked on G1. No 10k/100k/1M measurements, embedder migration, event-log versioning or R5 implementation has started.
- Do not begin graph-specific scale work until the owner records G1 ON/OFF.

## Batch 4 — security hardening / G2 preparation
- R3.1: a local API key lifecycle proposal is drafted at `docs/acceptance/local_api_key_lifecycle_proposal.md`. Key expiry, rotation and managed credential store remain unimplemented pending owner decisions on TTL, legacy-key grace, rotation overlap, malformed-file policy and audit retention. D-073 does not approve static bearer fallback for remote MCP.
- R3.2: D-074 adds metadata-only audit for memory write/retrieve/history/supersede/delete, active context, writer revocation and handoff save/resume/readback. Actions, generated target IDs, status values and metadata keys are allowlisted. Queries, entity/attribute names, values, memory text, task state, prompt context, request bodies, endpoints and credentials are excluded.
- Memory mutations and their audit append share one SQLite transaction. Read operations append before returning data. Tests cover content-canary exclusion, allowlist rejection and rollback when audit append fails. Exact-head CI pending; audit retention and independent exception/log review remain open.
- R3.3: insufficient-scope tests cover every authenticated REST route. Cross-tenant/project guessed-ID tests cover memory, sessions, connections and handoff. Memory delete/supersede enforce project scope. D-075 adds project identity to new handoff events and packets; resume/readback filter by tenant+project. Legacy packets remain NULL and inaccessible, with no default-project backfill. Exact-head run #1270 passed UI and all eight Ubuntu/Windows Python 3.11–3.14 jobs; security audit #98 passed.
- R3.4: builder-prepared threat model at `docs/acceptance/threat_model.md`; checklist includes source-inspected evidence but remains NOT PERFORMED. This is not independent review.
- R3.5/G2: no independent reviewer sign-off. G2 remains CLOSED; no non-loopback bind or remote MCP listener.

## MCP and deployment
- MCP remains optional STDIO over AgmClient with five tools. Independent real-host acceptance is NOT VERIFIED.
- D-070 remains binding: dashboard MCP guide is read-only; it must not start processes, store credentials or proxy MCP.
- D-073 is merged: STDIO default; optional Streamable HTTP only after separate design/security gates; OAuth 2.1 preferred; no static bearer fallback approved. G2 and explicit production approval are required before non-loopback exposure.
- Vercel deployment is a static frontend. Do not treat it as a reachable local API or claim a fresh deployment for the Batch 4 branch.

## Next
1. Verify PR #89 at its exact head; fix any test or security-audit failures.
2. Verify D-075 handoff migration and legacy fail-closed tests at exact head; keep legacy packets inaccessible unless an owner-approved recovery process is designed.
3. Obtain approval for the local key expiry/rotation/store design; do not implement an unapproved credential format.
4. Owner freezes 20–40 private real-history cases; finish E1 comparator integration, run Batch 2 and record G1.
5. Obtain independent security/privacy review before G2 or any remote exposure.
