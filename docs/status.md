## 2026-12-31 — Final exact-head CI queued for synthetic-only work

**Task ledger:**
- P0 D-073 policy and CLI fail-closed implementation: **implemented; CI pending**.
- P0 PR #90/#91 reconciliation: **blocked**. PR #90 and #91 remain open; D-073 blocker comments are recorded on both. Do not merge either stale branch until revised.
- P1 synthetic suite: **implemented in PR #92; CI pending**. Seeded generator, development/regression/held-out outputs, SHA-256 manifest, pairwise identity split checks, and held-out benchmark CI step are committed. Held-out generation shares the same generator family and must not be treated as independent-generator evidence.
- P1 independent security review: **blocked** pending qualified independent reviewer and signed pinned-SHA disposition.
- P2 scale measurements, two-host MCP acceptance and credential lifecycle: **pending/blocked**. No 10k/100k/1M scale report or live independent-host evidence is available. Credential changes remain gated by owner architecture decision and security review.
- P3 G2/deployment: **blocked**. No remote binding or deployment.
- P4 v1.0 release: **blocked** on release gates.

**Verification:** Exact-head GitHub Actions run #52844933355 on `53a6e48b8ee2c84fc0e64a8f4a67a4e49018e726` was queued at last check; all Python matrix and UI jobs were queued, and the separate retrieval-benchmark job was skipped. Earlier branch runs were cancelled by newer commits. Local pytest/package build NOT RUN under docs/script.md.

**Safety:** No real or de-identified conversation data used. No public API, REST/MCP contract, credentials, listener, deployment or release artifacts changed.

---

## 2026-12-31 — Add seeded synthetic evaluation suite and retire legacy real-data CLIs

**Task ledger:**
- P0-1 D-073 policy: **implemented in PR #92; CI pending**. Synthetic-only policy and protocol are committed.
- P0-2 real-history CLI retirement: **implemented in PR #92; CI pending**. Both legacy command-line entry points now fail closed; direct regression tests were added. The old evaluator's internal functions remain shared by synthetic fixtures and are not an approved real-data CLI.
- P1-1 synthetic corpus suite: **in progress**. Generator accepts deterministic seed and isolated identity namespace while preserving the default D-072 fixture. New suite builder writes development, regression and held-out corpora plus a SHA-256 manifest and checks pairwise case/tenant/writer identity separation. Tests added; not yet CI-verified.
- Held-out limitation: development and held-out corpora use the same generator family with different seeds/namespaces. This is a reproducible seeded holdout, not independent-generator generalization.
- PR #90 and #91: comments added; #90 must be revised to synthetic-only and #91 must reconcile stale G1 requirements. Neither was merged.
- P1 security review, P2 live host acceptance, P3 G2/deployment and P4 release remain blocked on external review/owner actions or missing evidence.

**Files changed:** `scripts/build_synthetic_eval_cases.py`, new `scripts/build_synthetic_eval_suite.py`, `tests/test_synthetic_eval_cases.py`, new `tests/test_synthetic_eval_suite.py`, legacy real-history CLI entry points and related tests, D-073 protocol and project documentation.

**Verification:** GitHub Actions runs #52844531693 and #52844513388 were queued at last inspection; earlier runs were cancelled when newer commits superseded them. Local pytest/package commands NOT RUN under docs/script.md.

**Safety:** No real or de-identified data used. No runtime retrieval policy, dependency, REST/MCP contract, credentials, listener or deployment changes.

**Next:** await exact-head CI; fix any failures; expand independent synthetic scenario generation and held-out reporting.

---

## 2026-12-31 — Execute P0–P4 priorities under D-073 synthetic-only policy

**Task ledger (run docs/script.md):**
- P0-1 synthetic-only owner policy: **in progress**. D-073 and authoritative synthetic-only protocol drafted; active documentation and legacy evaluator entry points require exact-head review and CI.
- P0-2 PR reconciliation: **in progress**. PR #90's real-history framing is incompatible and must be revised before merge; PR #91's state/build-plan text needs D-073 reconciliation. No PR merged.
- P1-1 expanded synthetic generator and held-out corpus: **pending**. D-072's 64 cases remain regression-only. Need generated scenario families, lineage-safe split, manifests, fixed seeds, label/schema validation and aggregate reporting.
- P1-2 Batch 4 security: **blocked** for independent review. PR #89 automated tests/security audit passed; qualified independent reviewer and signed pinned-SHA disposition are unavailable in this session.
- P2-1 scale/retrieval benchmark: **pending**. Synthetic 10k/100k/1M workloads and reproducible baseline measurements not yet run.
- P2-2 MCP interoperability: **blocked** pending two independent host sessions, host versions and sanitized evidence. Use synthetic data only.
- P2-3 credential lifecycle: **blocked** pending owner-approved architecture and independent review; no runtime credential/transport change made.
- P3 G2/deployment: **blocked** pending signed independent security review, owner topology/provider decisions and explicit G2 approval. No remote binding/deployment performed.
- P4 v1.0: **blocked**. Release-commit CI, release artifacts, security sign-off and two-host acceptance not complete.

**Files changed in this policy loop:** `context.md`, `docs/STATE.md`, `docs/BUILD-PLAN.md`, `docs/ROADMAP.md`, `docs/decisions.md`, `docs/core_benchmarking.md`, `docs/components/evaluation.md`, `docs/acceptance/agent_ab_evaluation.md`, `docs/acceptance/real_history_evaluation_protocol.md`, new `docs/acceptance/synthetic_evaluation_protocol.md`.

**Verification:** Main run #52767746005 passed the main test workflow; retrieval-benchmark job was skipped. This run predates the current branch changes. Local pytest/package build NOT RUN under docs/script.md. Exact-head CI for this branch is pending.

**Safety:** Documentation/policy loop only. No runtime code, dependencies, REST/MCP contracts, credentials, listeners, network binding, deployment or release artifacts changed. No real or de-identified conversation data used.

**Next:** finish active docs and evaluator-entrypoint policy enforcement, then run exact-head CI. Keep P1 security review, P2 host validation, G2 and release gates blocked until their independent evidence exists.

---

## 2026-12-30 — Tighten MCP-A scope and SDK compatibility design

**Task ledger:**
- MCP-A scope matrix: **updated**. Recorded the exact mapping for all five existing MCP tools to their REST operations and required scopes: read for recall/history/resume; write for remember/save.
- SDK compatibility: **gap recorded**. The repository currently declares `mcp>=2.4,<3` and uses `MCPServer.run("stdio")`. Streamable HTTP support and protocol version must be verified against the exact pinned SDK before implementation; no SDK upgrade is assumed.
- PR #86 exact-head CI: **pending** on head `6feec7edbfc8a73e5522c2e49e2fd2fc8197bed6`, run #1213. The Vercel Preview Comments check passed and reported zero unresolved feedback; this is not the Python/UI test suite.
- Independent review and owner merge authorization: **blocked**. No merge attempted.
- Runtime, credentials and dashboard: **not started / not authorized**. D-070 remains binding; G2 remains closed.

**Files changed:** `docs/acceptance/mcp_transport_design_proposal.md`.

**Verification:** Source-level scope mapping checked against `src/agm/mcp_server.py`, `src/agm/client.py`, `src/agm/api.py` and `src/agm/config.py`. Local pytest NOT RUN. Exact-head CI run #1213 is pending.

**Safety:** Documentation only. No runtime code, dependency, REST/MCP behavior, credentials, listener, network binding, or dashboard behavior changed.

**Next:** wait for exact-head CI; obtain owner approval of the proposed D-073 decisions before implementing MCP-B or MCP-C.

---

## 2026-12-30 — Draft MCP-A transport and credential design

**Task ledger:**
- MCP-A design proposal: **drafted, not accepted**. Added `docs/acceptance/mcp_transport_design_proposal.md` covering local STDIO, gated Streamable HTTP, the AgmClient/REST enforcement boundary, credential design, tool scope mapping, dashboard limits, operational controls, required tests and owner decisions.
- Credential review: **design gap confirmed**. Existing keys are hash-backed and scoped, but there is no first-class expiry/revoke/rotate/client metadata. Existing agent-key defaults include `memory:delete`, so that generator cannot be reused unchanged for MCP credentials.
- Runtime and UI implementation: **not started / not authorized**. D-070 remains binding; G2 remains closed.
- PR #86: remains open and unmerged. No merge was attempted. CI for the new documentation commits must be checked at the exact latest head.

**Files changed:** `docs/acceptance/mcp_transport_design_proposal.md`, `docs/BUILD-PLAN.md`, `docs/STATE.md`, `docs/status.md`, `docs/components/mcp.md`, `docs/architecture.md`.

**Verification:** documentation and current source contracts reviewed through GitHub. Local pytest NOT RUN. Exact-head CI for the new documentation commits is pending/not yet verified.

**Safety:** No runtime code, REST/MCP behavior, credentials, dependencies, listener, network binding, or dashboard behavior changed.

**Next:** obtain owner approval of the transport/authentication decisions as a numbered decision before implementing MCP-B or MCP-C. Keep G2 closed.

---

## 2026-12-30 — Complete synthetic retrieval regression suite and verify PR #86

**Task ledger (run `docs/script.md`):**
- B1-INT-1 PR #86 exact-head CI: **passed**. Run #1206 completed successfully on code-bearing head `3ffb61c576de4ed0b23b9de73c1a42e1dee3075a`: UI build, frontend component/browser tests, repository hygiene, all eight Ubuntu/Windows Python 3.11–3.14 jobs, REST smoke and package inspection passed. Retrieval benchmark workflow remains skipped.
- B1-INT-2 independent review: **blocked**. Requested `@codex review` on the current code head; Codex failed because review usage limits were reached. No independent human approval exists.
- B1-INT-3 merge: **blocked** pending explicit owner authorization. PR #86 remains open and unmerged.
- SYNTH-1 generator and frozen fixture: **passed**. D-072 provides 64 deterministic synthetic cases, eight each for cross-session recall, relevance, abstention, correction, deletion, revocation, expiry/pinned retention and tenant/project isolation.
- SYNTH-2 generator/schema/frozen-fixture parity tests: **passed** in all eight Python matrix jobs.
- SYNTH-3 paired flat/graph benchmark: **passed** in Ubuntu/Python 3.14. Both AGM modes passed 64/64 cases, expected-value recall 1.000, abstention accuracy 1.000 and zero forbidden-value leaks. Flat retrieval p95 1.2268 ms; graph p95 2.1120 ms (+0.8852 ms). This is one synthetic diagnostic run, not production performance or G1 evidence.
- Comparator results: keyword, BM25, HashEmbedder vector-only and whole-log fixture baselines each passed 48/64 (0.75), with recall 1.000, abstention accuracy 0.75 and zero forbidden-value leaks. These fixture baselines do not implement AGM's abstention policy; whole-log is a high-context upper bound.
- Benchmark artifact: [run #1206 report](https://github.com/yash936936/AGM/actions/runs/52637582565/artifacts/18193228413), artifact ID `18193228413`, retained until 2027-01-12.
- G1: **blocked** pending 20–40 owner-frozen, consented, de-identified real-history cases kept privately. Synthetic fixtures do not close G1.

**Evaluator defect found and fixed:** run #1201 exposed a nested SQLite transaction when multiple fixture memories carried explicit timestamps. DBG-031 records the cause and fix. Run #1206 verified the fix; Ubuntu/Python 3.14 full suite reported 373 passed.

**Files changed:** `scripts/build_synthetic_eval_cases.py`, `examples/benchmark_acceptance.synthetic.v2.jsonl`, `tests/test_synthetic_eval_cases.py`, `tests/test_benchmark_runner.py`, `scripts/evaluate_real_history.py`, `.github/workflows/tests.yml`, `docs/decisions.md` (D-072), `docs/debug.md` (DBG-031), `docs/BUILD-PLAN.md`, `docs/STATE.md`, `docs/core_benchmarking.md`, `context.md`, `docs/status.md`.

**Verification:** GitHub Actions run #1206 passed. Local pytest/development commands NOT RUN under `docs/script.md`.

**Safety:** Evaluation-harness and documentation changes only. No production retrieval, REST/MCP contract, dependencies, authorization or loopback boundary changed. No real/private conversation data used.

**Next:** obtain independent review and explicit owner merge authorization. Keep G1 and G2 open; do not merge PR #86 without authorization.
---

## 2026-12-30 — Verify latest PR #86 documentation head

**Task ledger:**
- PR-86 exact-head CI on `be72c95b5e3a5b96084397845a81a55bbe0139a9`: **passed**. Run #52633226620 completed successfully; UI build and all eight Ubuntu/Windows Python 3.11–3.14 jobs passed. Retrieval benchmark skipped.
- PR-86 review/merge: **blocked** pending owner review and explicit merge authorization. PR remains open and unmerged.
- Independent MCP host acceptance and real-history G1: **blocked/unverified** pending a named independent host session and 20–40 owner-frozen, de-identified, consented cases stored privately.

**Verification:** GitHub Actions exact-head evidence only. Local pytest NOT RUN under `docs/script.md`. No real-history or independent-host acceptance is claimed.

**Safety:** No production retrieval behavior, REST/MCP contract, dependency, auth or loopback boundary changed. No merge initiated.

---

## 2026-12-30 — Reconcile merged PRs and carry comparator implementation onto main

**Task ledger:**
- PR-86 exact-head CI: **passed**. Head `8d338cdf207679f563c76fcae622e5a69f526310`, run #52631507995 completed successfully: UI build and all eight Ubuntu/Windows Python 3.11–3.14 jobs passed. Retrieval benchmark skipped.
- PR-86 review/merge: **blocked** pending owner review and explicit merge authorization. PR remains open and unmerged.
- PR-82 merge reconciliation: **passed**. GitHub reports PR #82 merged into main as `32ce360`.
- PR-83 merge reconciliation: **passed**. GitHub reports PR #83 merged into main as `d632bef`.
- PR-84 CI: **passed**. Exact-head run #1187 on `112a64486c35d7cd885c8f3993213ca9e8898436` passed UI build and all eight Ubuntu/Windows Python 3.11–3.14 jobs. Retrieval benchmark skipped.
- PR-84 mainline integration: **in progress**. PR #84 was merged into `batch2/keyword-report-output-rebased` after PR #82 had already merged that base branch into main. Its 11 commits are not ancestors of current main. PR #86 carries the comparator code onto a branch created from main.
- MCP-REAL: **blocked/unverified** pending an independent named-host session and sanitized evidence.
- B2-REAL/G1: **blocked** pending 20–40 owner-frozen, de-identified, consented cases in private `eval/real/`.

**Verification:** GitHub Actions evidence only. Local pytest NOT RUN under `docs/script.md`. PR #84 retrieval benchmark skipped. No real-history or host acceptance is claimed.

**Safety:** No production retrieval behavior, REST/MCP contract, dependency, auth, or loopback boundary changed by the comparator work. No raw real histories used. No PR merge initiated in this session.

**Next:** owner review and explicit merge authorization for PR #86; continue independent MCP-host and real-history gates.

---

## 2026-12-30 — Reconcile post-merge main CI and latest PR #83 head

**Task ledger:**
- MAIN-CI-1 post-merge verification: **passed**. Exact main SHA `b9e1c3dcb6824433a6eaaff255bf5a63514817c7`, workflow run #1138 passed UI build and all eight Ubuntu/Windows Python 3.11–3.14 jobs. Retrieval benchmark skipped.
- PR-82-1: **passed**. Exact head `70e698c8f0eaf67605bdcaf9c4a625e51cfa515f`, run #1155 passed UI build, all eight Python jobs and retrieval benchmark.
- PR-83-1: **passed**. Latest exact head `0f00246f71fe8553bf3981965bc7194ca132b92f`, run #1183 passed UI build and all eight Python jobs. Security audit #47 passed. Retrieval benchmark skipped.
- PR review/merge: **blocked** pending owner review and explicit merge authorization. Both PRs remain open and unmerged; no submitted reviews or inline review threads are recorded.
- MCP-REAL: **blocked/unverified** pending a real independent MCP host session and sanitized evidence.
- B2-REAL/G1: **blocked** pending 20–40 owner-frozen, de-identified, consented cases stored locally. Raw histories must remain private.

**Scope:** Documentation reconciliation only. No runtime code or public contracts changed. Local pytest NOT RUN under `docs/script.md`.

**Next:** owner review and explicit merge authorization for PRs #82/#83. Independently complete MCP host validation and freeze the private real-history evaluation set. Keep G1/G2 closed until their required evidence passes.

---

## 2026-12-30 — Reconcile exact-head CI for PRs #82 and #83

**Task ledger (run `docs/script.md`):**
- CI-82 exact-head verification: **passed**. PR #82 head `70e698c8f0eaf67605bdcaf9c4a625e51cfa515f`, run #1155 passed UI build, all eight Ubuntu/Windows Python 3.11–3.14 jobs and retrieval benchmark.
- CI-83 exact-head verification: **passed**. PR #83 head `cbfbd363cef4b1a6fb1e7d821e9171f52e827e54`, run #1182 passed UI build and all eight Ubuntu/Windows Python 3.11–3.14 jobs. Retrieval benchmark was skipped.
- SEC-83 dependency audit: **passed**. Security audit run #46 passed `pip-audit` on the same PR #83 head.
- PR review/merge: **pending owner review and explicit authorization**. Both PRs remain open and unmerged.
- MCP-REAL: **blocked/unverified** pending a named independent MCP host session and sanitized evidence.
- B2-REAL/G1: **blocked** pending the owner's 20–40 de-identified, consented cases frozen locally. Raw histories must remain private.

**Scope:** Documentation reconciliation only. No runtime code or public contracts changed. Local pytest NOT RUN under `docs/script.md`; evidence is from exact-head GitHub Actions.

**Next:** owner review and explicit merge authorization for PRs #82/#83. Continue to keep G1 and G2 closed until their independent evidence gates pass.

---

## 2026-12-30 — Complete PR #83 exact-head verification

**Task ledger (run `docs/script.md`):**
- SYNTH-4 URL credential redaction: **passed** on exact-head CI.
- SYNTH-5 malformed `valid_from`: **passed** on exact-head CI.
- SYNTH-6 writer revocation restore/preservation and deterministic replay: **passed** on exact-head CI.
- SYNTH-7 withdrawn-corroboration and derived-dependent handling: **passed** on exact-head CI.
- MCP dashboard, graph export and delete-scrub coverage: **passed** on exact-head CI.
- MCP-REAL: **blocked/unverified** pending a named independent MCP host session and sanitized evidence.
- B2-REAL: **blocked** pending the owner's 20–40 de-identified, consented cases frozen locally.

**Exact-head evidence:** PR #83 head `f41331cb221a8bb670310767eee4b06a0488883a`, GitHub Actions run #1178 passed the UI build, component tests, responsive Chromium browser tests and all eight Ubuntu/Windows Python 3.11–3.14 jobs. Security audit run #42 passed. The retrieval benchmark was skipped and is not claimed. Local pytest NOT RUN under `docs/script.md`.

**Changed:** core guard/store, direct regression tests, D-071, DBG-029, current state, task history and PR description.

**Safety:** no REST/MCP schema, credential storage, scopes, loopback boundary or remote deployment behavior changed. No real histories were used. PR #83 remains open and unmerged pending owner review/authorization.

**Next:** review the full PR #83 diff, then wait for explicit merge authorization. Keep independent MCP host acceptance and real-history G1 open.

---

## 2026-12-30 — Fix PR #83 synthetic security regressions

**Task ledger (run `docs/script.md`):**
- SYNTH-4 URL credential redaction: **implemented**, with a direct core-store regression test.
- SYNTH-5 malformed `valid_from`: **implemented**, with ISO-8601 validation on write and supersede plus a direct regression test.
- SYNTH-6 writer revocation: **implemented**, with predecessor restoration and preservation of equal/higher-trust independent confirmations recorded in the revoke event for replay.
- SYNTH-7 regression coverage: **implemented**, including rebuild verification for an independently confirmed node.
- MCP-UI, graph-export and delete-scrub work: carried forward from the preceding entry; no scope or host-acceptance claims changed.

**Changed:** `src/agm/store.py`, `src/agm/guard.py`, `tests/test_trust.py`, `tests/test_store.py`, `docs/decisions.md` (D-071), `docs/debug.md` (DBG-029), `docs/STATE.md`, `docs/status.md`.

**Verification:** Local pytest NOT RUN under `docs/script.md`. PR #83 exact-head GitHub Actions is pending after the code and regression-test commits. No test pass is claimed yet.

**Safety:** URL secrets are redacted before persistence/embedding. Revocation source events remain audit-preserved. No REST/MCP schema, scopes, credentials, remote binding or loopback behavior changed. No real histories were used.

**Next:** inspect exact-head CI, fix any remaining failures, then review the full PR diff. Keep PR #83 open and unmerged pending explicit merge authorization.

---

## 2026-12-30 — Add MCP dashboard guide and harden synthetic graph export

**Task ledger (run `docs/script.md`):**
- MCP-UI-1 local host setup page: **implemented**, awaiting exact-head UI/component/responsive CI. The page documents the existing D-069 STDIO server and five tools, provides a config template with a placeholder key, and explicitly states it cannot launch or verify a host process.
- SYNTH-1 graph export tenant boundary: **implemented**, awaiting exact-head Python CI. SQLite opens read-only; graph edge counts and exported relations are scoped to the requested tenant's node/entity IDs.
- SYNTH-2 regression tests: **implemented**, awaiting CI. Tests cover cross-tenant exclusion and missing-database read-only behavior.
- SYNTH-3 delete-scrub scenario: **fixed**, awaiting CI. The marker is now confirmed in the event log before deletion, then checked against event, node and FTS views (DBG-026).
- B2-4 A/B JSONL fixture regression: **fixed on PR #82** in commit `70e698c`. Run #1154 exposed 1 failing test (357 passed) on Ubuntu Python 3.14 and Windows Python 3.12; exact-head run #1155 passed the UI build, all eight Python matrix jobs and the retrieval benchmark.
- MCP-REAL and B2-REAL: **blocked** on independent named-host evidence and owner-frozen 20–40 de-identified, consented cases respectively. No host acceptance or real-history results are claimed.

**Verification:** Local tests NOT RUN under `docs/script.md`. PR #82 exact-head run #1155 passed. PR #83 latest exact-head CI is pending; local pytest NOT RUN.

**Safety:** No REST/MCP schema, credential handling, storage, authorization or loopback behavior changed. No API key is embedded in the UI. No real histories or real user data were used.

**Next:** validate both exact heads, fix any failures, review the full diffs and keep PRs unmerged until checks pass and owner merge authorization is explicit.

---

## 2026-12-30 — Reconcile MCP implementation and roadmap

**Task ledger:**
- MCP-1 current-state review: **passed by source inspection**. Read the entry point, standing instructions, current state, build plan, roadmap, decisions, task workflow, MCP source, tests, CI workflow and host acceptance checklist.
- MCP-2 documentation alignment: **implemented on PR #79**. Updated context, build plan, state, architecture, interface index and MCP component guide to reflect D-069.
- MCP-3 real-host acceptance: **blocked** on an independent MCP host session and sanitized evidence. ChatGPT Free does not support adding a custom MCP server; no ChatGPT host acceptance is claimed.
- B1-1 paired synthetic benchmark: **thresholds passed** on PR #79 head `f1a9e8d`, run #1129. See paired benchmark evidence below. This does not close real-history G1.
- B2-1 real-history evaluation: **blocked** on the owner freezing 20–40 de-identified, consented cases locally. No raw history is requested or uploaded.

**Baseline evidence:** main `9a56d4f58342454d70580347b892f886d38fa1fb`; [CI #1126](https://github.com/yash936936/AGM/actions/runs/52489135758); [security audit #30](https://github.com/yash936936/AGM/actions/runs/52489135793). CI passed UI build, responsive Chromium tests and eight Ubuntu/Windows Python 3.11–3.14 jobs. Security audit passed. The paired retrieval benchmark was skipped. Local tests were NOT RUN.

**Scope:** No runtime code, REST/MCP schema, dependencies, authorization, or loopback boundary changed. D-069 remains the accepted MCP design. Documentation records MCP as implemented but not accepted in an independent host.

**Paired benchmark evidence (PR #79 head `f1a9e8d`, run #1129):** five seeds, 1,200 distractors. No-hint graph unanswerable correctness 1.000 (target ≥0.80), single-fact recall 0.997 vs baseline 0.820 (no loss), forbidden-value leaks 0.000. Hint regime unanswerable and single-fact 1.000, leaks 0.000. No-hint pooled strict pass 0.773 → 0.992; graph p50 53.75 → 37.95 ms. Hint pooled strict pass 1.000; graph p50 37.50 → 22.38 ms. Artifact `retrieval-before-after`, ID `18180764106`, SHA-256 `48b8569ffa441b548549eec39eede734f8b690185d3579e0d9ebf82c74c02137`. Synthetic-only evidence; not a real-history claim. UI build and all eight Ubuntu/Windows Python 3.11–3.14 jobs passed.

**Merge:** PR #79 merged into `main` as `7eaac29` on 2026-12-30. Its exact PR-head workflow #1129 passed the UI build, all eight Python matrix jobs and the paired synthetic benchmark. No post-merge main CI run is recorded yet.

**Next:** verify post-merge main CI; then complete independent MCP host acceptance. Batch 2 remains blocked on owner-frozen local cases.

---

## 2026-12-29 — Start Batch 0 cleanup reconciliation and Batch 1 final acceptance

**Task ledger (run `docs/script.md`):**
- B0-1 source-of-truth and repository baseline: **passed by inspection**. Read `context.md`, `AGENTS.md`, `docs/STATE.md`, `docs/status.md`, `docs/decisions.md`, `docs/ROADMAP.md`, `docs/BUILD-PLAN.md` and `docs/script.md`. Current main is `579a48662edbbe66ddb75c224b9096d5b9116411` (PR #77).
- B0-2 merged cleanup and CI reconciliation: **passed by GitHub evidence**. Phase 0 cleanup PRs #62/#63 are merged; main includes the Python 3.14 matrix and the two former uncommitted test files. Main CI #1118 and security audit #24 both passed on exact main SHA `579a486`.
- B0-3 old local working-copy retirement (R0.5): **blocked**. GitHub cannot verify or retire a local folder; owner must confirm the old copy is retired and contains no unique uncommitted work. Do not delete it based on remote inspection.
- B0-4 release tag (R0.4): **deferred** until Batch 1 acceptance and package checks; no v0.7.x tag created.
- B1-1 retrieval implementation and regression coverage: **passed by source/CI inspection**. R2.6f/c/d fixes, optional lazy sentence-transformer extra, BM25/vector/whole-log baselines and removal of the two xfail markers are present. Latest ordinary main CI #1118 is green, but this does not execute the opt-in paired benchmark.
- B1-2 final paired base/head benchmark: **in progress**. This PR is intentionally labelled `retrieval-benchmark` to run the five-seed, 1,200-distractor paired benchmark against the final main head. Inspect the artifact and verify unanswerable correctness >= 0.80, single-fact recall loss <= 0.02 and leak constraints before acceptance.
- B1-3 Batch 1 acceptance, v0.7.x tag and release checks: **pending** benchmark artifact and review. Do not infer acceptance from green ordinary CI.
- B1-4 real-data/G1: **blocked** on owner freezing 20–40 de-identified, consented cases locally under private `eval/real/`; raw histories must not be uploaded or committed.

**Baseline and verification:** main `579a486`; CI [#1118](https://github.com/yash936936/AGM/actions/runs/52374438879) passed; dependency audit [#24](https://github.com/yash936936/AGM/actions/runs/52374438955) passed. These runs are on the exact main SHA. Local tests are NOT RUN; this workflow uses GitHub Actions under `docs/script.md`.

**Safety and scope:** no retrieval thresholds, public API, frozen contract, dependency, tenant boundary or loopback-only restriction changed. Synthetic benchmark evidence is diagnostic only under D-007 and cannot close G1.

**Next:** inspect the labelled paired benchmark jobs and artifact; fix only evidence-backed in-scope defects, rerun exact-head CI/benchmark, then update current state and acceptance docs. R0.5 remains owner-blocked.
 
---

## 2026-12-28 — Merge API security guardrails (PR #75)

**Merged:** PR #75 squash-merged to main as `77ecba19a13bb9ad0eabfbd4690a9e145736ac47` (short `77ecba1`).

**Implemented:** Per-client in-process rate limiting (120 requests/60 seconds; health exempt), common API security headers and HTTPS-only HSTS, generic exception responses with headers, tenant/project-scoped append-only connection audit events and admin read endpoint, sanitized connection labels, rollback-safe deletion/audit transactions, UI dependency security upgrades and weekly/PR-triggered pip-audit.

**Review fixes:** All three Codex P2 threads are resolved. Regression coverage includes unhandled 500 response headers, secret redaction in connection metadata and rollback after injected audit-write failure. A fresh Codex review could not run because the account reached its code-review usage limit.

**Verification:** Exact PR-head run #1110 passed UI build, component tests, responsive Chromium tests and all eight Ubuntu/Windows Python 3.11–3.14 jobs. Exact PR-head security audit run #20 passed pip-audit. Local tests were NOT RUN. Post-merge main CI #1111 and security audit #21 were queued at the last check.

**Limits:** Vercel status failed due to the account deployment quota; this is separate from CI. No production deployment or production response-header inspection is claimed. Rate limiting remains process-local. Audit coverage is limited to connection create/test/delete and has no retention policy. Independent security/privacy review, broader endpoint authorization validation and G2 remain open. G1 real-history evaluation remains blocked.

**Next:** Verify post-merge main CI and security audit; keep the local-only boundary until G2 passes.

---

## 2026-12-28 — Fix connection audit redaction and deletion atomicity

**Review findings:** Codex identified that credential-like text in a connection name could be retained in audit metadata, and that a failed audit append after DELETE could leave a pending transaction that a later schema operation might commit.

**Fixed:** Apply `agm.guard.sanitize_value` to connection names before storage and audit. Make scoped deletion, audit append and commit atomic with rollback on exceptions. Added direct-library tests for redaction and simulated audit-write failure.

**Changed:** `src/agm/hub_state.py`, `tests/test_hub_state.py`, D-068, DBG-024, STATE and this log.

**Verification:** NOT RUN locally per repository workflow. Exact-head CI and pip-audit must rerun after these commits. Previous run #1100 passed all eight Python jobs, UI build, frontend tests and responsive browser tests, but it predates these fixes.

**Limits:** Rate limiting remains process-local. Audit coverage is limited to connection create/test/delete and has no retention policy. Independent security/privacy review and G2 remain open. Vercel preview was READY earlier, but production deployment remains blocked by the account daily deployment quota.

**Next:** validate the updated PR head, resolve review threads and merge only after all required checks pass.

---

## 2026-12-28 — Close API 500 response-header review finding

**Review finding:** Codex identified that unhandled exceptions could escape the response-header middleware and receive a server-generated 500 without the security headers.

**Fixed:** Catch unhandled request exceptions inside the API middleware, log server-side, return a generic 500 response and apply the common security headers. Added a regression test using a duplicate connection constraint. Recorded DBG-023.

**Verification:** Exact-head GitHub Actions pending. Local pytest NOT RUN.

---

## 2026-12-28 — Implement local REST security guardrails

**Did:** merged PR #74 as bd373cf after exact-head run #1097 passed ui-build, npm audit, component tests, responsive Chromium tests and all eight Ubuntu/Windows Python 3.11–3.14 jobs. Added per-client in-process API throttling (120 requests/60 seconds by default, excluding /healthz), with an explicit CLI environment override used by the isolated synthetic benchmark to avoid testing throttle behavior as endpoint throughput, common API response security headers and HTTPS-only HSTS. Added a tenant/project-scoped operational audit table for connection create/test/delete, SQLite triggers rejecting audit-row UPDATE/DELETE, and an admin-scoped `GET /v1/admin/audit` route. Audit metadata excludes endpoints and credentials. Upgraded vulnerable Vitest/jsdom development dependencies in the UI as well. Added REST/hub-state tests and a weekly/PR-triggered pip-audit workflow. Recorded D-067 and DBG-022.

**Verification:** NOT RUN locally. The branch `security/api-guardrails-audit` has a passing pip-audit run on exact head eaddb9e. Its full Python matrix previously exposed two benchmark failures because the new default limiter returned HTTP 429 during duration-mode throughput tests; the CLI override and benchmark isolation fix are committed. The current exact-head Python matrix is pending. Test coverage includes allowed/denied admin access, audit ordering and scope isolation, no-store/security headers, HTTPS-only HSTS and rate-limit responses. The dependency audit result is pending.

**Limits:** Rate limiting is process-local, not shared across multiple workers, and all local callers share the loopback address. Audit retention and complete coverage of all admin operations remain open. The pip-audit workflow scans installed base/dev dependencies, not the optional sentence-transformer evaluation extra. No remote binding, CORS expansion, cookie authentication or new runtime dependency was added.

**Next:** PR #75 is open. Complete the exact-head Python matrix against the updated main, resolve any failures and merge only when green. G2 remains closed pending independent security/privacy review.

---

## 2026-12-28 — Rebase retrieval optimization after UI merges

**Main:** PR #71 merged as e56100a and PR #72 merged as 221f2d9. The dashboard design now includes the minimal Overview, accessible mobile menu, page-specific titles, favicon, private metadata, reduced motion and Vercel response-header configuration. Exact-head run #1074 passed the frontend build, Vitest, all three Chromium browser tests and all eight Ubuntu/Windows Python jobs. Vercel preview failed separately on the account's deployment build-rate limit; production headers were not inspected.

**PR #73:** rebased onto the new main and re-applied only the retrieval/index changes and related tests/docs. D-059 records scope-first indexes and eligible-entity alias reads. Rebased exact-head run #1076 passed the retrieval benchmark, all eight Ubuntu/Windows Python jobs and ui-build. No latency/accuracy improvement is claimed; query-plan and index write/storage measurements remain open.

**Security review:** API scopes, tenant/project scoping, parameterized SQL, redaction/quarantine and loopback-only SSRF restrictions were confirmed by source review. Rate limiting, API response headers, dependency audit and independent Claude/security review remain open. G2 remains closed.

**Next:** review exact-head Codex feedback and inspect query plans and index write/storage cost before merge.

---

## 2026-12-28 — Merge Phase B and simplify the xAI dashboard

**Did:** merged PR #71 as e56100a after exact-head run #1058 passed the frontend build, Vitest, Chromium responsive tests and all eight Ubuntu/Windows Python jobs. Retrieval benchmark was skipped on #71. PR #72 now contains the xAI theme, reduced Overview, mobile menu, page-specific titles, favicon, noindex metadata and static Vercel security headers. PR #73 remains open; its prior exact-head run #1032 passed including the retrieval benchmark, but it must be rebased onto the updated main and revalidated.

**Security review:** source inspection confirms API-key scopes on data/admin routes (with public /healthz), tenant-scoped queries, parameterized SQL, core redaction/quarantine and loopback-only connection validation. Rate limiting, API response security headers, dependency audit, production header inspection and independent security review remain open. G2 remains closed.

**Verification:** PR #72 exact-head run #1070 is pending. Local npm, Python, Vitest and Playwright commands are NOT RUN. Vercel production headers have not been inspected. No real-host or penetration-test acceptance is claimed.

**Next:** inspect PR #72 exact-head CI/review; merge it only when green; rebase PR #73 onto main and rerun its retrieval benchmark.

---

## 2026-12-27 — Close Phase B review findings and refresh PR acceptance state

**Task ledger (run `docs/script.md`):**
- UI-B1 existing REST contract review: **passed by source inspection**. Existing write, supersede, hard-delete, session and handoff routes are used; no packet-list route is invented.
- UI-B2 memory lifecycle UI: **implemented; verification pending**. Direct writes require loaded history and are blocked when they would implicitly replace a current same-entity/attribute fact with a different value. Corrections use the dedicated supersede route with an operator-entered reason; entity comparisons are canonicalized.
- UI-B3 session and handoff workflows: **already implemented; mocked coverage exists**. Historical packet browsing remains blocked by the missing list endpoint.
- UI-B4 proposal review boundary: **preserved** under D-044; review remains advisory.
- UI-B5 exact-head CI and browser acceptance: **in progress**; PR #71 exact-head CI is queued. Local tests are NOT RUN.
- UI-C raw events/full graph and UI-D model-turn mutation: **blocked** on accepted contracts and owner-approved authorization architecture.
- UI-E real-history, independent security review and real-host acceptance: **blocked/unverified** behind owner prerequisites.

**Changed:** `ui/src/MemoryEditor.tsx`, `ui/src/MemoryEditor.test.tsx`, D-060, DBG-017 and the UI state/status records.

**PR queue:** #70 is merged. #71 is open with exact-head CI queued. #72 is stacked on #71 and must be rebased after #71 merges before fresh exact-head validation. #73 is open at `21b08e09`; PR run #1032 and push run #1031 are queued, including the retrieval benchmark in the PR run. Review requests have been refreshed for the latest heads.

**Verification:** No local Python, npm, Vitest or Playwright commands were run. Do not mark CI as passed while jobs are queued. Old duplicate runs #974, #966 and #965 have completed, and main run #986 has completed. The workflow trigger/concurrency correction is in PR #71 and is not active on main until that PR merges.

**Next:** inspect exact-head CI and fresh review results; merge #71 only after its required checks and review clear, then retarget and validate #72, and rebase/validate #73 before merging. Batch 1, G1 and G2 remain open.

---

## 2026-12-27 — Fix Phase B memory-editor review findings

**Did:** addressed all four Codex findings on PR #71. Correction actions are limited to current-entity fact rows without a contested link or valid_to, with case-insensitive canonical entity matching; stale entity selections hide actions and disable an already-open correction; supersede payloads use the selected row's entity; new-fact and replacement attributes now use separate state; correction reasons start blank and must be entered by the operator. Added regression tests for contested records, entity switching, draft isolation and the required reason.

**Architecture:** no API contract change. The history response omits status, so the UI uses the existing contested_with marker and valid_to only as conservative eligibility checks. No claim is made that a record is active based on valid_to alone. D-057 updated.

**Verification:** NOT RUN locally. PR #70 merged as `9ddc443` after exact-head run #945 passed all eight Python jobs and ui-build. PR #71 is rebased onto the merged main baseline; exact-head CI is pending. Vercel deployment checks are separately blocked by the account daily deployment quota.

---

# Status log — AGM prototype

## 2026-12-27 — Implement UI Phase B memory lifecycle controls

**Task ledger (run docs/script.md):**
- UI-B1 existing API contract review: **passed by source inspection**. Confirmed POST /v1/memory (memory:write), POST /v1/memory/{id}/supersede (memory:write), DELETE /v1/memory/{id} (memory:delete), GET /v1/memory/history (memory:read), plus existing session and handoff routes. No packet-list route exists.
- UI-B2 memory fact write: **implemented; verification pending**. Uses the existing WriteItem request and returns the server status/warnings.
- UI-B3 active fact correction: **implemented; verification pending**. Uses the dedicated supersede route and requires a reason; the prior version remains in history.
- UI-B4 hard delete: **implemented; verification pending**. Only active facts are offered from the history list; browser confirmation explains the irreversible hard purge.
- UI-B5 session lifecycle and handoff save/resume/readback: **already implemented** in the dashboard and covered by existing mocked component tests. Historical packet browsing is **blocked** because no list endpoint exists.
- UI-B6 proposal review boundary: **preserved**. Active review remains advisory; no REST proposal executor was added under D-044.
- UI-C raw events/full graph: **blocked** on accepted tenant-scoped API contracts.
- UI-D model-turn integration: **blocked** on owner-approved architecture and authorization.
- UI-E accessibility smoke: **implemented; verification pending**. Playwright now checks semantic landmarks, labels, keyboard focus and horizontal overflow at 390, 768 and 1280 pixel widths. This is not a full WCAG audit. Real-data performance, monitoring and real-host acceptance remain **unverified or blocked**.

**Changed:** ui/src/api.ts, ui/src/App.tsx, new ui/src/MemoryEditor.tsx, new ui/src/MemoryEditor.test.tsx, ui/src/DashboardModules.tsx, ui/src/styles.css, ui/e2e/dashboard.spec.ts, docs/decisions.md (D-057), docs/components/ui.md, docs/STATE.md.

**Verification:** NOT RUN locally. This session has GitHub repository access but no authorized repository command runner. New mocked tests cover write, supersede and delete request methods/payloads. They do not prove backend tenant isolation or live scope behavior. PR #71 is open on main. Its earlier exact-head runs were queued; the corrected/rebased head requires fresh CI. No build, Vitest, Playwright or Python matrix pass is claimed.

**Safety:** no backend route, REST contract, database schema, scope, CORS rule, non-loopback binding, persistent browser storage, telemetry or dependency was added. The UI calls existing loopback-only endpoints; server-side scopes and core guards remain authoritative.

**Next:** run exact-head UI build, Vitest, Chromium responsive tests and the Python matrix on PR #71. Merge only after those checks and review pass.

---

## 2026-12-27 — Execute UI audit follow-up, Phase A reliability and identity

**Task ledger (run `docs/script.md`):**
- UI-A1 identity lifecycle and explicit sign-out: **in progress**; implementation committed to `ui/phase-a-identity-reliability`.
- UI-A2 credential-change cleanup and module reset: **in progress**; implementation committed, exact-head CI pending.
- UI-A3 stale request protection: **in progress**; shell request generations and latest-request guards added; regression tests added.
- UI-A4 global error boundary: **in progress**; non-sensitive fallback added.
- UI-A5 connection-state accuracy: **in progress**; public health is labelled reachability only, credential validation is explicitly separate.
- UI-A6 two-user regression coverage: **in progress**; mocked tenant-switch test added. This does not prove backend tenant isolation.
- UI-B existing workflows: **deferred** until Phase A exact-head checks pass. Existing memory write/supersede/delete, session create/list/close and handoff save/resume/readback routes are available for UI integration. There is no packet-list route; D-044 keeps active proposal execution library-only.
- UI-C raw event and full graph explorer: **blocked** on new frozen REST contracts and a decision; current API exposes entity history and retrieval-derived graph data only.
- UI-D actual model-turn integration and memory mutation: **blocked** by D-044's read-only REST boundary and model-agnostic architecture; requires an owner-approved decision and host authorization design.
- UI-E real-data, accessibility, monitoring and deployment acceptance: **deferred/blocked**; real cases and independent security reviewer are owner prerequisites, while real-host deployment remains behind G2.

**Changed:** `ui/src/App.tsx`, `ui/src/main.tsx`, new `ui/src/ErrorBoundary.tsx`, new `ui/src/App.test.tsx`, `ui/src/styles.css`, `docs/decisions.md` (D-056), `docs/debug.md` (DBG-014), `docs/components/ui.md`, `docs/STATE.md`, `docs/BUILD-PLAN.md`, `docs/ROADMAP.md`.

**Verification:** NOT RUN locally because repository command execution is not available in this session. PR #70 is open; exact-head GitHub Actions checks remain queued with no completed jobs. The Vercel status check failed with a build-rate-limit response, so no preview deployment is available from this run. Do not treat source edits or mocked tests as passed evidence. Live backend/two-user isolation, real-history performance, accessibility audit and real-host testing remain unverified.

**Safety:** no backend route, REST contract, CORS rule, non-loopback binding, persistent browser storage, telemetry or dependency was added. D-044 remains intact. The health endpoint remains public and is not treated as authentication.

**Next:** inspect the latest PR #70 run when GitHub Actions starts; review the UI build, Vitest, Playwright and eight-job Python matrix. Disposition the external Vercel build-rate-limit separately. Fix any failures before considering Phase A passed.

---

## 2026-12-26 — Merge dashboard PR and deploy the static frontend

**Task ledger (run `docs/script.md`):**
- UI-01 Active Memory context assembly and advisory-only review: **passed**.
- UI-02 Sessions and Handoff create/list/close/save/resume/readback: **passed**.
- UI-03 tenant-scoped entity-history Timeline: **passed**.
- UI-04 Connections and permissions: **passed**.
- UI-05 retrieval-derived Graph Explorer: **passed**; a full edge list remains unavailable because the API has no edge-list endpoint.
- UI-06 Vitest component tests and Playwright Chromium responsive validation: **passed**.
- UI-07 full PR diff/security review and merge: **passed**; PR #68 merged as `d1dbf58`.
- UI-08 Vercel production deployment: **passed**; deployment is READY.

**Implementation:** PR [#68](https://github.com/yash936936/AGM/pull/68) squash-merged as [`d1dbf58`](https://github.com/yash936936/AGM/commit/d1dbf584ace8a8087ae675a370638a521b277508). The dashboard includes Active Memory, Sessions/Handoff, entity-history Timeline, Connections/permissions and retrieval-derived Graph Explorer, plus the shell, Memory Explorer and Retrieval Lab.

**Verification:** exact-head feature run [#902](https://github.com/yash936936/AGM/actions/runs/51986079383) passed the frontend type-check/build, Vitest, Chromium responsive browser test and all eight Ubuntu/Windows Python 3.11–3.14 jobs. The retrieval benchmark was skipped because the PR lacked the `retrieval-benchmark` label; it remains unverified. Main-branch CI was triggered on the squash merge and should be checked separately.

**Vercel:** production deployment [`dpl_HkFmvbNNpYCHvNg5fZnDAQP7QtW9`](https://vercel.com/yashm15082005-gmailcoms-projects/agm-dashboard/HkFmvbNNpYCHvNg5fZnDAQP7QtW9) is READY at https://agm-dashboard-5mx56gi0m-yashm15082005-gmailcoms-projects.vercel.app. SSO protection remains enabled. This is a static frontend; it cannot reach the local loopback AGM API. G2 remains closed.

**Next:** continue the open Batch 1 benchmark and real-history acceptance work. Do not treat this UI deployment as remote AGM service acceptance.

## 2026-12-26 — Complete dashboard implementation and validate PR #68

**Task ledger (run `docs/script.md`):**
- UI-01 Active Memory context assembly and advisory-only review: **passed**.
- UI-02 Sessions and Handoff create/list/close/save/resume/readback: **passed**.
- UI-03 tenant-scoped entity-history Timeline: **passed**.
- UI-04 Connections and permissions over the existing admin-scoped API: **passed**.
- UI-05 retrieval-derived Graph Explorer: **passed**; full edge-list display remains unavailable because the API has no edge-list endpoint.
- UI-06 Vitest component tests and Playwright Chromium responsive validation: **passed**.
- UI-07 full PR diff, security boundary and review-thread inspection: **passed**; no unresolved review threads. Merge is the remaining action.
- UI-08 Vercel preview deployment: **passed**; production deployment awaits PR merge.

**Implemented:** standalone React + TypeScript dashboard in `ui/`, including the responsive shell, Memory Explorer, Retrieval Lab, Active Memory, Sessions/Handoff, entity-history Timeline, Connections/permissions and Graph Explorer. API keys stay in React memory. Non-loopback API origins are rejected before key attachment. No backend route, frozen REST contract, CORS rule, non-loopback binding or Python runtime dependency was added.

**CI and debugging:** exact-head PR run [#901](https://github.com/yash936936/AGM/actions/runs/51985027996) on `65f41e78f4236cd818582fcefbfe56692aa2c11e` passed the frontend type-check/build, Vitest, Chromium responsive test and all eight Ubuntu/Windows Python 3.11–3.14 jobs. Push run #900 on the same head also passed. Earlier UI failures and their fixes are recorded in DBG-013. The retrieval benchmark was skipped because the PR did not have the `retrieval-benchmark` label; it remains unverified and is not claimed as passed.

**Vercel:** preview for `65f41e7` is READY at https://agm-dashboard-u4jw16kmq-yashm15082005-gmailcoms-projects.vercel.app. SSO protection remains enabled. This static frontend cannot reach the local loopback AGM API; G2 remains closed.

**PR:** [#68](https://github.com/yash936936/AGM/pull/68), current head `65f41e7`, ready to merge after this documentation commit passes exact-head CI. Production deployment will be checked after merge.

## 2026-12-26 — Start AGM dashboard foundation
**Did:** created branch `ui/dashboard-foundation` and added a standalone React + TypeScript/Vite frontend. Implemented the responsive dashboard shell, local API health check, in-memory API-key input and retrieval playground wired to the existing `POST /v1/memory/retrieve` contract. Added UI component guidance and decision D-054. Placeholder modules are labelled as planned.
**Tests:** NOT RUN. This environment did not provide a repository checkout or Node build execution. `npm install`, `npm run build`, browser checks and automated UI tests remain outstanding. No CI result or merge is claimed.
**Safety:** no Python dependency, REST route, CORS rule, remote bind or FastAPI static mount changed. API keys are held only in React state.
**Next:** run the frontend build, repair any compile issues, add tests, then implement Memory Explorer against existing scoped endpoints.

# Status log — AGM prototype

## 2026-11-20 — Fix historical location answer-slot CI failures
**Did:** inspected CI run #780. All eight OS/Python jobs failed the same two temporal-location tests (322 passed per job). The graph answer-slot detector still mapped the word `location` to `region`; this disagreed with stored `location` facts and caused historical queries to abstain. Commit `d7816d9` split the graph mapping to match the flat mapping.
**Tests:** exact-head run #781 on `d7816d9` passed all eight Ubuntu/Windows Python 3.11–3.14 jobs. The pytest job also completed repository hygiene, REST smoke and package inspection. The paired benchmark job was skipped because the event was a push, not a labelled pull request. No final-head paired benchmark artifact exists yet.
**Batch status:** Batch 1 remains NOT ACCEPTED. The last available synthetic paired result was from `c6e9eb7`, not final main, and unanswerable correctness was 50.7%, below the ≥0.80 Batch 1 criterion. Synthetic evidence is not real-history evidence.
**Batch 2:** NOT STARTED; blocked until the owner freezes 20–40 de-identified, consented cases locally under `eval/real/`. Existing local authoring script, evaluator, keyword baseline and runbook are present. Raw cases must stay local; aggregate reports only may be shared.
**Next:** generate and inspect the final-head paired benchmark; address the unanswerable gap while protecting single-fact recall. Start Batch 2 harness work only after the local cases are frozen.

## 2026-11-19 — Strengthen Batch 1 benchmark comparability
**Did:** expanded the paired synthetic v3 comparison to five seeds and 1,200 distractor episodes per seed; isolated the base and PR editable installs so each run uses its own AGM source; added BM25-only, normalized cosine-vector-only and whole-log context baselines; added p50/p95/p99 latency, retrieval-call and unanswerable/single-fact metrics. Set a 200,000-character whole-log budget and added an explicit fit/overflow test. Added an optional sentence-transformer revision argument and report identity; an immutable model revision is required before treating ST results as reproducible. Added the changelog and local prototype release procedure; the v0.7.0 tag remains deferred.
**Tests:** no local execution. PR #64 exact-head CI and full paired benchmark are queued; no performance or correctness result is claimed.
**Next:** inspect the exact-head CI matrix and benchmark artifact, then repair any failures before merging.


## 2026-11-19 — Draft release notes and local tagging procedure
**Did:** added `CHANGELOG.md` and `docs/release-procedure.md` for the v0.7.0 local prototype. The procedure requires exact-head eight-job CI, test/hygiene/package checks, accepted retrieval benchmarks and a clean main tree before tagging. It explicitly does not authorize PyPI publication or remote deployment.
**Tests:** documentation-only changes; not run locally. The release tag is NOT created because Batch 1 is not yet accepted.
**Next:** complete PR #64's exact-head CI and benchmark evidence, then finish release checks before tagging.


## 2026-11-19 — Batch 1 validation and CI #641 diagnosis
**Did:** inspected the historical failed Windows Python 3.13 job from CI run #641. The failure was the 0.5-second duration-mode REST benchmark test recording zero successful requests; the other five matrix jobs passed and run #642 later passed. Increased that test's duration to 2.0 seconds while keeping the slow RSS-probe regression. Removed the opt-in label condition from the paired before/after retrieval benchmark so the job runs on pull requests.
**Tests:** no local test run. The 2.0-second change is pending exact-head CI. Current PR CI has not yet completed; no benchmark result is claimed.
**Next:** review all eight matrix jobs and the paired benchmark artifact, fix any regressions, then update acceptance docs and merge only after the exact head is green.



> Append-only. Newest entry at top. One entry per work session or review; current state lives in `STATE.md`, defects in `debug.md`, decisions in `decisions.md`.


## 2026-11-19 — Batch 1 retrieval implementation started
**Did:** implemented exact hyphen-aware entity scoping in flat and graph retrieval; expanded owner and on-call answer-slot phrases; added direct and relation-target answer-slot evidence checks; removed the two strict xfail parameter marks; added regression tests for five owner phrasings, sibling entities, missing attributes, and vector/whole-log baseline behavior. Added an optional `eval-sentence-transformer` extra and paired base/head benchmark workflow with BM25, vector-only and whole-log modes.
**Tests:** NOT RUN locally. CI and paired benchmark are pending on the exact Batch 1 head. No before/after result is claimed yet.
**Next:** validate syntax and all tests on Ubuntu/Windows Python 3.11–3.14; inspect benchmark artifacts and repair any regressions before merging.

## 2026-11-19 — Phase 0 reconciliation started
**Did:** confirmed PR #62 merged at `6d6732b`; main CI run #667 passed all six Ubuntu/Windows Python 3.11–3.13 jobs. Reviewed `chore/repo-tidy`: D-049, the build plan and prompts are already represented on main; ported the remaining local-artifact ignore rules and prepared benchmark-history cleanup. Added Python 3.14 to the CI matrix. Identified DBG-008's two xfails as the two hint variants of one strict R2.6c test in `tests/test_relation_wording.py`. Confirmed `test_retrieve.py` and `test_privacy_edge_acceptance.py` are tracked in main; retiring the old local working-folder copy remains an owner-side check.
**Tests:** NOT RUN locally; no repository checkout is available in this execution environment. Existing main CI #667: 6/6 pass on Python 3.11–3.13. Expanded matrix CI pending.
**Next:** complete the reconciled Phase 0 port and verify CI; then fix R2.6f/c/d and add the Batch 1 baselines and optional sentence embedder.


## 2026-11-17 — PR #62 consistency review
**Did:** reconciled the contributor reading order with `context.md` as the repository entry point; clarified that `chore/repo-tidy` is separate from merged PR #61; aligned the roadmap's current status with D-047/D-048 and the current state report; labelled CI #642 as historical evidence.
**Tests:** documentation-only edits. Code tests and hygiene scan NOT RUN in this review. PR #62 CI must pass on its final head before merge.
**Next:** finish the PR review, then handle `chore/repo-tidy` as a separate branch/PR.

## 2026-11-17 — Docs convention adopted (D-050)
**Phase:** 0 (cleanup and docs), see `BUILD-PLAN.md`.
**Did:** moved benchmark snapshots to `docs/benchmarks/history/`; added build plan, prompts, `phases.md` (now historical), `debug.md`, rewritten `appflow.md`, `STATE.md`, `components/`, `readme.md`; context rewritten to the source-of-truth form; `status.md` changed from a rewritten summary to this log.
**Tests:** 308 passed, 2 xfailed (Windows, Python 3.14). Hygiene PASS.
**Last debug:** DBG-008. **Last decision:** D-050.
**Next up:** merge, then Batch 1.

## 2026-11-05 — D-048 and Apache-2.0 (reconstructed)
**Did:** relation-following no longer depends on query wording (held-out criteria met); licence added. Full detail: `decisions.md` D-048, `debug.md` DBG-006.
**Tests:** 308 passed, 2 xfailed after the patch.

Entries before this one are in `git log` and tag `archive/pre-cleanup-main`.

---
**Next:** Return to [`context.md`](../context.md) before starting a new task —
it routes you to the right file for what you are about to do.

## 2026-12-26 — Complete dashboard modules and add UI verification
**Did:** repaired the escaped-newline TypeScript parse failure identified in UI CI run #827. Implemented Active Memory context assembly and advisory proposal review; session create/list/close and handoff save/resume/readback; entity-history timeline; loopback-only connection registry with scope display, test and delete; and retrieval-derived graph exploration. Added Vitest component tests, including a regression test that rejects remote API origins before sending keys, and a Playwright Chromium responsive smoke test. Added D-055 for the test stack and expanded the UI GitHub Actions job. Confirmed the linked Vercel `agm-dashboard` project and READY preview deployments for earlier UI branch commits; the latest PR head is not yet deployed.
**Safety:** no Python backend, REST contract, CORS rule or remote bind changed. The frontend API client now refuses non-loopback origins before attaching API keys. Active review remains advisory; connection endpoints remain loopback-only. Vercel static hosting cannot reach the local-only API.
**Verification:** PR #69 merged as `6cc5cd8`; exact-head CI #841 passed 8/8 Python jobs (retrieval benchmark skipped). UI run #827 failed on the original escaped-newline parse errors. The correction and new UI tests are committed on `ui/dashboard-foundation`; the exact-head GitHub Actions run for the current branch is queued; no latest-head UI checks have started. Build, component tests and browser validation are NOT YET VERIFIED. The current UI run #873 remains queued.
**Next:** synchronize PR #68 with the merged main commit, wait for exact-head UI CI, fix any failures and review the complete diff before merging. Verify the latest Vercel preview after CI; do not claim remote API operation before G2.

## 2026-12-26 — Add tenant-scoped Memory Explorer
**Did:** added a typed client for the existing `GET /v1/memory/history` route and implemented the Memory Explorer with exact-entity and optional attribute filters. The view shows returned history metadata, valid-time bounds, trust tier, writer and conflict flags. The API continues to hide quarantined records and enforce the caller's tenant scope. No backend route or contract changed.
**Tests:** NOT RUN. UI build and browser validation remain pending the GitHub Actions workflow. No local npm environment was available.
**Next:** inspect the frontend CI run, then add timeline/session views against existing read-only routes.
