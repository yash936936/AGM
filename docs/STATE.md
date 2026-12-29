# State — AGM prototype

Last updated 2026-12-30. Entry point: context.md.

## Baseline
- Default branch: `main`, latest verified merge is PR #80 at `b9e1c3dcb6824433a6eaaff255bf5a63514817c7`.
- PR #80 exact-head CI passed UI build, all eight Ubuntu/Windows Python 3.11–3.14 jobs, and the paired retrieval benchmark. Batch 1 synthetic evidence is recorded below; G1 remains open.
- PR #82 carries the keyword baseline JSON-output fix and paired agent A/B reporting harness. An earlier keyword-only candidate passed the UI build and all eight Python matrix jobs; the expanded current head `13bac3c` is awaiting workflow #1153. Retrieval benchmark is not required for these non-retrieval changes. Local pytest NOT RUN. PR #82 remains open and unmerged.
- Security audit run #30 passed `pip-audit`; this is not an independent security review.

## MCP adapter (D-069)
- Implemented as an optional STDIO adapter over `AgmClient`; tools are `memory_recall`, `memory_remember`, `memory_history`, `handoff_save`, and `handoff_resume`.
- Storage, trust, redaction, quarantine, tenant/project scope and authorization remain in REST/core.
- Automated SDK tests cover discovery, write/correction/recall/history, invalid input/key, handoff and STDIO startup.
- Independent third-party-host acceptance is NOT VERIFIED. Use `docs/acceptance/third_party_host_validation.md` with a named host, disposable synthetic data and sanitized evidence. Do not expose AGM beyond loopback.

## Retrieval and Batch 2
- Paired synthetic benchmark on PR #79 head `f1a9e8d` (run #1129, five seeds, 1,200 distractors) passed its synthetic thresholds: no-hint unanswerable correctness 1.000, single-fact recall 0.997 vs 0.820 baseline, zero forbidden leaks; hint regime scored 1.000 on both. Synthetic only under D-007.
- G1 real-history evaluation is blocked until the owner freezes 20–40 de-identified, consented cases locally under private `eval/real/`. Raw histories must not be uploaded or committed.
- Existing scripts provide case validation/evaluation, paired flat/graph benchmarking and a lexical keyword baseline. BM25, vector-only and whole-log comparisons are not integrated into the real-history workflow. A new R2.5 paired agent A/B metrics/report tool and protocol are implemented; it analyzes operator-run paired outcomes but does not execute an agent or judge task success. No real-data evaluation or live agent A/B run has been performed.
- PR #82 fixes a malformed newline in keyword baseline report output and adds a CLI JSON-parse regression test. This does not complete Batch 2.
- Batch 3 scale/storage follows G1. Measure 10k/100k/1M only after the G1 decision.

## Security and deployment
- API-key scopes, tenant/project scoping, parameterized SQL, core redaction/quarantine and loopback-only binding remain invariants.
- Independent security/privacy review, complete route × tenant/project/ID-guessing matrix, key lifecycle remainder and G2 remain open.
- No remote binding or public backend deployment before independent review and owner approval.

## Next
1. Keep PR #82 open until the owner decides whether to merge; CI is green but the PR is not merged.
2. Implement and test the missing Batch 2 baseline comparisons and agent A/B harness without fabricating or ingesting real cases.
3. Run independent MCP host acceptance only in an actual named host session; record NOT VERIFIED until then.
4. After the owner freezes the private 20–40 case dataset, run Batch 2 and decide G1. Keep G2 closed pending independent security review.
