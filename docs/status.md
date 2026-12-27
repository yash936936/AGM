## 2026-12-28 — Fix PR #74 design-token review finding

**Did:** addressed Codex's P1 finding on the Overview styles. The Overview heading/body now use exported type, leading and weight tokens; spacing uses exported spacing tokens. No new design token or dependency was added. Added D-066 and DBG-021.

**Review:** resolved the only inline review thread on PR #74. Previous exact-head run #1083 passed ui-build, component tests, responsive Chromium tests and all eight Ubuntu/Windows Python 3.11–3.14 jobs. The correction commit is b5b9c5a; those checks predate it, so the corrected head remains unverified until its own CI run passes. Local npm, Vitest and Playwright commands are NOT RUN.

**Security scope:** this commit changes CSS only. API rate limiting, API response security headers, full connection-administration audit coverage, dependency vulnerability audit and independent security review remain open. G2 stays closed.

**Next:** verify exact-head CI for b5b9c5a before merging PR #74. Continue the remaining executable security controls in separate scoped changes.

---

## 2026-12-28 — Merge retrieval optimization and simplify the Overview

**PR #73 merged:** squash commit 4b41bac. Exact-head run #1077 passed the retrieval benchmark, all eight Ubuntu/Windows Python 3.11–3.14 jobs and ui-build. Codex reviewed exact head f85dc8d and reported no major issues. The change adds scope-first SQLite indexes and restricts alias reads to eligible tenant/project candidates. No REST, ranking, persistence or ANN contract changed.

**Synthetic benchmark diagnostic from #1077:** graph p50 34.70 → 23.91 ms (no-hint) and 25.07 → 14.32 ms (hint). Pooled strict pass 0.773 → 0.953 (no-hint), 1.000 → 0.961 (hint). Unanswerable correctness 0.507 (no-hint), 1.000 (hint); unflagged leaks 0%. The hint/no-hint results differ, and this is synthetic corpus evidence only. It does not close Batch 1 or G1. [Paired artifact](https://github.com/yash936936/AGM/actions/runs/52168664924/artifacts/17998924144).

**PR #74 opened:** the current Overview still had a decorative graph hero, four static status cards, duplicate status heading, duplicate quick links, decorative nav glyphs, a placeholder workspace switch and a fake profile initial. PR #74 replaces that with one memory subject, a real local API connection form and actual reachability. Adds a 320px Playwright check. Exact-head run #1081 is pending. An earlier component-test failure on #1078 was due stale expected labels; the test was corrected and that run was superseded. Local commands remain NOT RUN.

**Security boundaries:** API routes use scope dependencies except public /healthz. API rate limiting and API response security headers remain absent. Static UI headers do not protect the API. Password/MFA, uploads, webhooks, payments, public forms and cookie consent are not part of the local dashboard. G2 remains open.

**Next:** validate PR #74 exact-head CI and review, then merge only when all checks pass. Keep query-plan/index-cost and independent security/real-history gates open.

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
