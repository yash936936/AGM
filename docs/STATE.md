# State — AGM prototype

Last updated 2026-12-30. Entry point: context.md.

## Baseline

- Default branch: `main`, latest inspected commit `9a56d4f58342454d70580347b892f886d38fa1fb` (PR #78).
- Main CI run #1126 passed the UI build, responsive Chromium tests and all eight Ubuntu/Windows Python 3.11–3.14 jobs.
- Security audit run #30 passed `pip-audit`.
- The opt-in paired retrieval benchmark was skipped on the main push run. Batch 1 is still NOT ACCEPTED.
- The local test suite was NOT RUN in this review; evidence above is from GitHub Actions.

## MCP adapter (D-069)

- Implemented and merged in PR #77 as an optional STDIO adapter over `AgmClient`.
- Five tools: `memory_recall`, `memory_remember`, `memory_history`, `handoff_save`, `handoff_resume`.
- MCP does not own storage or policy. REST/core enforce credentials, scopes, tenant/project boundaries, trust, redaction and quarantine.
- Automated coverage includes tool discovery, fact correction/recall/history, invalid fact input, handoff round-trip, invalid-key rejection and STDIO startup.
- Real third-party-host acceptance remains NOT VERIFIED. Use disposable synthetic data and the checklist in `docs/acceptance/third_party_host_validation.md`. ChatGPT Free cannot connect a custom MCP server.
- Documentation reconciliation is in progress on `docs/mcp-and-build-plan-reconciliation`; this updates the stale D-042 references and moves MCP out of future Batch 7 work.

## Retrieval and evidence gates

- Batch 1 retrieval implementation and baseline additions are merged. Final paired five-seed / 1,200-distractor benchmark evidence is still required; review unanswerable correctness ≥0.80, single-fact recall loss ≤0.02 and leak constraints.
- G1 real-history evaluation is blocked until the owner freezes 20–40 de-identified, consented cases locally under private `eval/real/`. Raw histories must not be uploaded or committed.
- Do not start Batch 2 evaluation before those cases are frozen. The harness can then compare flat, graph, keyword, BM25, vector-only and whole-log baselines and produce aggregate-only reports.
- Batch 3 scale/storage work follows G1. Measure 10k/100k/1M before selecting vector-search changes.

## Security and deployment

- API-key scopes, tenant/project scoping, parameterized SQL, core redaction/quarantine and loopback-only binding remain in force.
- Rate limiting, common security headers and connection-administration audit are implemented; rate limiting is process-local and audit coverage/retention remain limited.
- Independent security/privacy review, complete route × tenant/project/ID-guessing matrix, key lifecycle remainder, production header inspection and G2 remain open.
- No remote binding, public backend deployment or real-user data in host acceptance until the required security and owner gates pass.

## Next

1. Merge the MCP documentation reconciliation after exact-head CI.
2. Run the labelled Batch 1 paired benchmark and review its artifact; fix evidence-backed failures before acceptance.
3. Wait for owner-frozen real cases, then execute Batch 2 and decide G1.
4. Continue Batch 3 and Batch 4 in roadmap order; keep G2 closed until independent review passes.
