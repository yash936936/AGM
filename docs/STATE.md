# State — AGM prototype

Last updated 2026-12-30. Entry point: context.md.

## Baseline

- Default branch: `main`, latest merge `b9e1c3dcb6824433a6eaaff255bf5a63514817c7` (PR #80).
- Main CI run #1138 on exact `main` SHA `b9e1c3d` passed the UI build and all eight Ubuntu/Windows Python 3.11–3.14 jobs. The retrieval benchmark was skipped.
- Security audit run #30 passed `pip-audit`.
- PR #79 merged the MCP documentation reconciliation and Batch 1 paired benchmark evidence. Post-merge main CI #1138 passed; its retrieval benchmark was skipped. Security audit #30 is the latest main-branch audit recorded; PR #83 security audit #47 passed on its exact head.
- The local test suite was NOT RUN in this review; evidence above is from GitHub Actions.

## MCP adapter (D-069)
- Implemented as an optional STDIO adapter over `AgmClient`; tools are `memory_recall`, `memory_remember`, `memory_history`, `handoff_save`, and `handoff_resume`.
- Storage, trust, redaction, quarantine, tenant/project scope and authorization remain in REST/core.
- Automated SDK tests cover discovery, write/correction/recall/history, invalid input/key, handoff and STDIO startup.
- Independent third-party-host acceptance is NOT VERIFIED. Use `docs/acceptance/third_party_host_validation.md` with a named host, disposable synthetic data and sanitized evidence. Do not expose AGM beyond loopback.

- Implemented and merged in PR #77 as an optional STDIO adapter over `AgmClient`.
- Five tools: `memory_recall`, `memory_remember`, `memory_history`, `handoff_save`, `handoff_resume`.
- MCP does not own storage or policy. REST/core enforce credentials, scopes, tenant/project boundaries, trust, redaction and quarantine.
- Automated coverage includes tool discovery, fact correction/recall/history, invalid fact input, handoff round-trip, invalid-key rejection and STDIO startup.
- Real third-party-host acceptance remains NOT VERIFIED. Use disposable synthetic data and the checklist in `docs/acceptance/third_party_host_validation.md`. ChatGPT Free cannot connect a custom MCP server.
- Documentation reconciliation merged in PR #79 (`7eaac29`); D-069 is now reflected in the project entry point, build plan and component docs.

## MCP dashboard and synthetic test kit

- A read-only MCP setup page is implemented on branch `feature/mcp-dashboard-guide`; PR #83 is open and unmerged. It does not launch STDIO processes, store credentials or claim independent host acceptance (D-070).
- `tools/agm-synth/graph.py` opens SQLite read-only and scopes graph edge counts to the selected tenant. PR #83's integration checks exposed and fixed lower-trust supersede authorization (DBG-028), URL user-info password leakage, malformed temporal input and writer-revocation rollback/preservation defects (DBG-029). Revocation restores predecessors, preserves only actively corroborated facts and their derived dependents, and records deterministic restore/preserve IDs (D-071). Latest exact-head run #1183 on `0f00246` passed the UI build and all eight Ubuntu/Windows Python 3.11–3.14 jobs. Security audit run #47 passed. Retrieval benchmark skipped; local tests NOT RUN.
- PR #82's expanded A/B report branch had one fixture newline regression on run #1154 (357 passed, 1 failed on the reported Ubuntu and Windows jobs). The fixture was corrected in commit `70e698c`; exact-head run #1155 passed the UI build, all eight Ubuntu/Windows Python 3.11–3.14 jobs and the retrieval benchmark. PR #82 remains open and unmerged.

## Retrieval and evidence gates

- Batch 1 paired synthetic benchmark passed on PR #79 head `f1a9e8d` (run #1129; five seeds, 1,200 distractors). No-hint graph: unanswerable correctness 1.000, single-fact recall 0.997 vs baseline 0.820, forbidden-value leaks 0.000; hint regime: unanswerable and single-fact 1.000, leaks 0.000. No-hint pooled strict pass 0.773 → 0.992; graph p50 53.75 → 37.95 ms. Hint pooled strict pass 1.000; graph p50 37.50 → 22.38 ms. Artifact ID `18180764106`, SHA-256 `48b8569ffa441b548549eec39eede734f8b690185d3579e0d9ebf82c74c02137`. Synthetic evidence only under D-007; Batch 1 criteria pass, real-history G1 remains open.
- G1 real-history evaluation is blocked until the owner freezes 20–40 de-identified, consented cases locally under private `eval/real/`. Raw histories must not be uploaded or committed.
- Existing scripts provide case validation/evaluation, paired flat/graph benchmarking and a lexical keyword baseline. BM25, vector-only and whole-log comparisons are not integrated into the real-history workflow. A new R2.5 paired agent A/B metrics/report tool and protocol are implemented; it analyzes operator-run paired outcomes but does not execute an agent or judge task success. No real-data evaluation or live agent A/B run has been performed.
- PR #82 fixes a malformed newline in keyword baseline report output and adds a CLI JSON-parse regression test. This does not complete Batch 2.
- Batch 3 scale/storage follows G1. Measure 10k/100k/1M only after the G1 decision.

## Security and deployment
- API-key scopes, tenant/project scoping, parameterized SQL, core redaction/quarantine and loopback-only binding remain invariants.
- Independent security/privacy review, complete route × tenant/project/ID-guessing matrix, key lifecycle remainder and G2 remain open.
- No remote binding or public backend deployment before independent review and owner approval.

## Next

1. Obtain owner review and explicit merge authorization for PR #83; exact-head run #1183 and security audit #47 pass. Independent MCP host acceptance remains unverified.
2. Obtain owner review and explicit merge authorization for PR #82; exact-head run #1155 and its retrieval benchmark pass.
3. Complete independent MCP host acceptance with a named host and sanitized evidence; keep AGM loopback-only.
4. Wait for owner-frozen 20–40 de-identified, consented cases, then execute Batch 2 and decide G1. Continue Batch 3/4 only after G1; keep G2 closed until independent review passes.
