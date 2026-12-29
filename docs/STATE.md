# State — AGM prototype

Last updated 2026-12-30. Entry point: context.md.

## Baseline and open PRs
- Default branch baseline: `main` at `b9e1c3dcb6824433a6eaaff255bf5a63514817c7` (PR #80).
- PR #82 (`70e698c`) carries keyword baseline report-output correction and paired agent A/B aggregate reporting. Exact-head run #1155 passed the UI build, eight Ubuntu/Windows Python 3.11–3.14 jobs, and retrieval benchmark. PR remains open/unmerged.
- PR #83 (`4b5f06c`) adds MCP host guide and synthetic graph export/security hardening. Exact-head run #1184 passed the UI build and eight Python matrix jobs. PR remains open/unmerged.
- PR #84 (`7fd7809`) is stacked on PR #82 and adds BM25, HashEmbedder vector-only and whole-log-in-context comparisons to the paired evaluation report. Exact-head CI is pending. Prior run #1185 was cancelled after the branch advanced; its partial results do not verify the current head.
- Local pytest NOT RUN, following `docs/script.md`.

## MCP adapter (D-069)
- Implemented as an optional STDIO adapter over `AgmClient`; five tools: `memory_recall`, `memory_remember`, `memory_history`, `handoff_save`, and `handoff_resume`.
- Storage, trust, redaction, quarantine, tenant/project scope and authorization remain in REST/core.
- Automated SDK tests cover discovery, writes, correction, recall/history, invalid input/key, handoff and STDIO startup.
- Independent third-party-host acceptance is NOT VERIFIED. Requires an actual named host session and sanitized evidence. Keep AGM loopback-only.

## Retrieval and Batch 2
- Synthetic paired flat/graph benchmark evidence from PR #79 remains diagnostic only under D-007. It does not establish real-history quality.
- Paired benchmark report includes a lexical keyword baseline. PR #84 adds three more aggregate comparators: in-memory BM25, cosine ranking using `HashEmbedder` (`hash-256-v1`), and whole-log-in-context upper-bound. BM25 is not SQLite FTS; HashEmbedder is not a semantic sentence model; lifecycle operations are independently simulated from fixture labels.
- Paired agent A/B report tool analyzes operator-run outcomes and token counts; it does not execute agents or judge task success.
- G1 real-history evaluation is blocked until the owner freezes 20–40 consented, de-identified cases locally under private `eval/real/`. Raw histories must not be uploaded or committed.
- Batch 3 scale/storage follows G1. Measure 10k/100k/1M only after the G1 decision.

## Security and deployment
- API-key scopes, tenant/project scoping, parameterized SQL, core redaction/quarantine and loopback-only binding remain invariants.
- Independent security/privacy review, complete route × tenant/project/ID-guessing matrix, key lifecycle remainder and G2 remain open.
- No remote binding or public backend deployment before independent review and owner approval.

## Next
1. Verify exact-head CI for PR #84 and resolve any failures.
2. Keep PRs #82, #83 and #84 open pending owner review; do not merge without explicit authorization.
3. Complete independent MCP host acceptance in an actual named host session.
4. After the owner freezes the private 20–40 case dataset, run Batch 2 and decide G1. Keep G2 closed pending independent security review.
