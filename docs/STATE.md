# State — AGM prototype

Last updated 2026-12-30. Entry point: context.md.

## Baseline

- Default branch: `main`, latest merge `7eaac29f3814e476456576d32162a2134fcfe913` (PR #79).
- Main CI run #1126 passed the UI build, responsive Chromium tests and all eight Ubuntu/Windows Python 3.11–3.14 jobs.
- Security audit run #30 passed `pip-audit`.
- PR #79 merged the MCP documentation reconciliation and Batch 1 paired benchmark evidence. The benchmark thresholds passed on the PR head; no post-merge CI run has yet been recorded.
- The local test suite was NOT RUN in this review; evidence above is from GitHub Actions.

## MCP adapter (D-069)

- Implemented and merged in PR #77 as an optional STDIO adapter over `AgmClient`.
- Five tools: `memory_recall`, `memory_remember`, `memory_history`, `handoff_save`, `handoff_resume`.
- MCP does not own storage or policy. REST/core enforce credentials, scopes, tenant/project boundaries, trust, redaction and quarantine.
- Automated coverage includes tool discovery, fact correction/recall/history, invalid fact input, handoff round-trip, invalid-key rejection and STDIO startup.
- Real third-party-host acceptance remains NOT VERIFIED. Use disposable synthetic data and the checklist in `docs/acceptance/third_party_host_validation.md`. ChatGPT Free cannot connect a custom MCP server.
- Documentation reconciliation merged in PR #79 (`7eaac29`); D-069 is now reflected in the project entry point, build plan and component docs.

## Retrieval and evidence gates

- Batch 1 paired synthetic benchmark passed on PR #79 head `f1a9e8d` (run #1129; five seeds, 1,200 distractors). No-hint graph: unanswerable correctness 1.000, single-fact recall 0.997 vs baseline 0.820, forbidden-value leaks 0.000; hint regime: unanswerable and single-fact 1.000, leaks 0.000. No-hint pooled strict pass 0.773 → 0.992; graph p50 53.75 → 37.95 ms. Hint pooled strict pass 1.000; graph p50 37.50 → 22.38 ms. Artifact ID `18180764106`, SHA-256 `48b8569ffa441b548549eec39eede734f8b690185d3579e0d9ebf82c74c02137`. Synthetic evidence only under D-007; Batch 1 criteria pass, real-history G1 remains open.
- G1 real-history evaluation is blocked until the owner freezes 20–40 de-identified, consented cases locally under private `eval/real/`. Raw histories must not be uploaded or committed.
- Do not start Batch 2 evaluation before those cases are frozen. The harness can then compare flat, graph, keyword, BM25, vector-only and whole-log baselines and produce aggregate-only reports.
- Batch 3 scale/storage work follows G1. Measure 10k/100k/1M before selecting vector-search changes.

## Security and deployment

- API-key scopes, tenant/project scoping, parameterized SQL, core redaction/quarantine and loopback-only binding remain in force.
- Rate limiting, common security headers and connection-administration audit are implemented; rate limiting is process-local and audit coverage/retention remain limited.
- Independent security/privacy review, complete route × tenant/project/ID-guessing matrix, key lifecycle remainder, production header inspection and G2 remain open.
- No remote binding, public backend deployment or real-user data in host acceptance until the required security and owner gates pass.

## Next

1. Validate post-merge main CI for PR #79 documentation changes.
2. Complete independent MCP host acceptance with a named host and sanitized evidence; keep AGM loopback-only.
3. Wait for owner-frozen 20–40 de-identified, consented cases, then execute Batch 2 and decide G1.
4. Continue Batch 3 and Batch 4 in roadmap order only after G1; keep G2 closed until independent review passes.
