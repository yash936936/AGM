## DBG-035 — MCP config test assertion wording mismatch — 2026-12-30

**Evidence:** GitHub Actions run #1228 on head `b45aedb21e6eb5ad3a89bff0344a0b6ae13890a6`. Ubuntu/Python 3.11 ran 392 tests: 391 passed and one failed. The failure was `test_mcp_config_rejects_non_loopback_binding[None]`: implementation correctly rejected a missing host with `MCP host must be a non-empty loopback address.`, while the test incorrectly required the exact phrase `Non-loopback`.

**Fix:** Relaxed the assertion to match the shared `loopback` term. No runtime behavior changed.

**Verification:** Exact-head Python matrix rerun pending.

---

## DBG-034 — Fix tablet footer negative-margin overflow — 2026-12-30

**Evidence:** GitHub Actions run #1226 on head `2e371c4bb321e12872448057aa1d82f6583d0348`. Diagnostic output identified the only overflowing element as `.footer`: left 199px, right 784px, width 585px at a 768px viewport.

**Root cause:** The footer retained a 32px negative horizontal margin while the tablet content padding was 16px. The footer therefore extended 16px beyond the viewport on the right (and 16px left of its content container).

**Fix:** In the 761–900px tablet range, set the footer's negative side margins to match the 16px content gutter. The 760px-and-below mobile margins already match their 14px/12px content gutters.

**Verification:** Exact-head Chromium rerun pending. Do not mark responsive acceptance passed until it succeeds.

---

## DBG-033 — Tablet overflow persists after first responsive fix — 2026-12-30

**Evidence:** GitHub Actions run #1224 on head `e6076c09dc81e228e554c249dc74e95df1f8b77f`. The same 768px viewport test still failed; document scroll width increased to 784px against a 768px viewport. Three other Playwright tests passed. The attempted tablet padding/wrapping fix in `33e7bc0` did not resolve the overflow.

**Action:** Added diagnostic element geometry to the failing responsive assertion so the next run reports the exact elements extending beyond the viewport. No further layout suppression was applied because the overflowing element has not yet been identified.

**Verification:** New exact-head CI pending. Batch 1 responsive acceptance remains open.

---

## DBG-032 — NVIDIA theme exposed tablet-width horizontal overflow — 2026-12-30

**Task:** Apply the NVIDIA dashboard theme and run responsive Chromium validation.

**Evidence:** GitHub Actions run #1222 on head `3d7e624a4a7a80fc1ada0c31b595fe309759219b`. The responsive browser test at the 768px viewport measured `document.documentElement.scrollWidth = 776` and `clientWidth = 768`. The other three Playwright tests passed. Type-check/build and component tests passed in the same UI job.

**Finding:** A horizontal overflow of 8px is confirmed at the tablet breakpoint. The test output does not identify the overflowing element, so the exact source is not yet proven.

**Fix attempted:** Added a 761–900px layout rule to reduce content/topbar gutters, permit top-action wrapping, constrain the overview and connection panel, and allow the form footer/control row to wrap. This is a targeted layout correction, not yet verified.

**Verification:** Rerun pending after the fix commit. Do not mark the responsive loop passed until the exact-head Chromium test succeeds.

**Residual risk:** The precise overflow source remains unidentified until the rerun confirms the fix or produces a narrower failure.

---

## DBG-031 — Multiple fixture timestamps opened nested SQLite transactions in the evaluator — 2026-12-30

**Task:** Run the expanded D-072 synthetic corpus through the paired flat/graph benchmark.

**Inspected:** GitHub Actions run #1201 on the initial expanded-corpus head. Ubuntu/Python 3.14 completed the full test suite with 372 passed; the subsequent paired benchmark failed with `sqlite3.OperationalError: cannot start a transaction within a transaction`.

**Root cause:** `scripts/evaluate_real_history.py::evaluate_case` updated `events.created_at` directly after each `MemoryStore.write`, then continued writing the next memory before committing the direct SQL update. A case containing multiple explicit timestamps therefore left an open transaction when the next write called `BEGIN IMMEDIATE`.

**Fix:** Collect validated timestamp updates during seeding, apply them after all writes complete, then commit once. Add a paired-runner regression test with two timestamped memories in one case.

**Verification:** Exact-head CI run #1206 passed on code head `3ffb61c576de4ed0b23b9de73c1a42e1dee3075a`: 373 passed on Ubuntu/Python 3.14; the 64-case paired benchmark passed both flat and graph; all eight Python matrix jobs passed. Local pytest NOT RUN under `docs/script.md`.

**Scope:** Evaluation harness only. No production store behavior, REST/MCP contract, dependency, authorization or loopback boundary changed.
 
---

## DBG-030 — Comparative baselines were merged into an intermediate branch, not main — 2026-12-30

**Task:** Reconcile PR #84 after its CI completed.

**Inspected:** PR #84 metadata, merge commit `3ce965a`, PR #82 merge commit `32ce360`, and current main commit `d632bef`. Compared current main against PR #84's head.

**Found:** PR #84 was merged into `batch2/keyword-report-output-rebased` after PR #82 had already merged that base branch into main. The PR #84 merge commit is not an ancestor of main; its comparator source, runner integration and tests are absent from main.

**Action:** Opened PR #85 as an initial carry-forward attempt, then created a clean integration branch from current main to avoid the divergent base history. PR #86 carries only the comparator source, runner integration, tests and aligned documentation. PR #85 is redundant and will be closed after PR #86 is verified.

**Verification:** PR #84 exact-head run #1187 passed UI build and all eight Python matrix jobs. Retrieval benchmark skipped. Local pytest NOT RUN.

**Residual risk:** PR #86 exact-head CI is required before this integration is accepted. Baselines remain fixture comparators; no production retrieval behavior changes.

---

## DBG-029 — Synthetic security checks exposed revocation, URL-secret and temporal-input defects — 2026-12-30

**Found by:** PR #83's throwaway REST synthetic integration test. The latest failing Python matrix reported URL password redaction, restoration after writer revocation, preservation of owner-confirmed facts and rejection of malformed dates.

**Root causes:** URL user-info credentials were not covered by the existing labelled-secret/token patterns. Revocation deleted a superseding writer's node without restoring its predecessor, and deleted independently corroborated source nodes despite the confirmation event. `WriteItem.valid_from` was a plain optional string and write paths did not parse it before persistence.

**Fix:** Add URL user-info password redaction. Validate `valid_from` with the store's ISO-8601 parser on write and supersede. Record independently confirmed node IDs and eligible predecessor IDs in the immutable revoke event; apply these decisions both during the live mutation and view rebuild. Expand the dependent closure before preserving confirmed sources, and ignore corroboration event IDs withdrawn by an earlier revocation. Add direct regression tests for URL redaction, malformed dates, revocation restore, replay preservation and withdrawn confirmations.

**Verification:** Exact-head PR #83 run #1182 on `cbfbd36` passed the UI build, component tests, responsive Chromium tests and all eight Ubuntu/Windows Python 3.11–3.14 jobs. Security audit run #46 passed. The retrieval benchmark was skipped. Local pytest NOT RUN under `docs/script.md`.

---

## DBG-028 — Supersede endpoint allowed lower-trust writers to replace owner facts — 2026-12-30

**Found by:** New CI integration test for `tools/agm-synth` on PR #83. The untrusted supersede scenario failed consistently across Linux and Windows Python jobs.

**Root cause:** `MemoryStore._supersede_unguarded` checked tenant and active status but did not compare caller trust tier with the target node's tier. Any writer with `memory:write` could supersede a higher-trust fact. The synthetic agent key also had `memory:delete`, invalidating its intended negative deletion test.

**Fix:** Reject supersede when caller `tier_weight` is lower than the target node's tier. Map this policy denial to HTTP 403. Remove `memory:delete` from the synthetic agent key so its deletion attempt exercises scope enforcement. Add a direct store regression test.

**Verification:** Exact-head PR #83 run #1182 on `cbfbd36` passed the UI build, component tests, responsive Chromium tests and all eight Ubuntu/Windows Python 3.11–3.14 jobs. Security audit run #46 passed. Local pytest NOT RUN.

---

## DBG-027 — Synthetic runner could wait forever for API startup and skip shutdown on failure — 2026-12-30

**Task:** Review synthetic runner process lifecycle.

**Found:** `start_server` waited without a deadline if Uvicorn never reported startup. The main evaluation path stopped the server only after all scenarios completed, so an exception could leave its daemon thread running while the temporary database was being removed.

**Fixed:** Bound startup wait to 10 seconds, detect an exited startup thread, and always request shutdown and join in a `finally` block. Fail explicitly if shutdown does not complete.

**Verification:** Exact-head PR #83 run #1182 on `cbfbd36` passed the UI build, component tests, responsive Chromium tests and all eight Ubuntu/Windows Python 3.11–3.14 jobs. Security audit run #46 passed. Local pytest NOT RUN.

---

## DBG-026 — Synthetic delete-scrub scenario could pass without storing its marker — 2026-12-30

**Task:** Review the execution scenarios in `tools/agm-synth/run.py`.

**Found:** The delete-scrub scenario first wrote a fact, then attempted to write the same value from a lower-trust writer with a marker in its text. The second write could be a no-op, making the marker-absence assertion pass without proving that marker-bearing content had ever been stored.

**Fixed:** Put the marker in the original fact, assert that it is present in the event log before deletion, then verify deletion removes it from event payloads, node text and FTS text.

**Verification:** Exact-head PR #83 run #1182 on `cbfbd36` passed the UI build, component tests, responsive Chromium tests and all eight Ubuntu/Windows Python 3.11–3.14 jobs. Security audit run #46 passed. Local pytest NOT RUN.

---

## DBG-025 — Synthetic graph report counted cross-tenant edges — 2026-12-30

**Task:** Review `tools/agm-synth` graph export behavior.

**Found:** `graph.py` counted edge types across the entire database, even though its node and entity export was tenant-filtered. It also opened the database with SQLite's default read/write-create behavior, so a misspelled database path could create an empty file.

**Fixed:** Open the source database in SQLite read-only URI mode. Scope edge counts to edges whose two endpoints belong to the requested tenant's node or entity IDs. Keep the rendered entity graph limited to that tenant's relation edges.

**Regression coverage:** `tests/test_agm_synth_graph.py` checks cross-tenant exclusion and that a missing database is not created.

**Verification:** GitHub Actions pending for the MCP dashboard branch. Local pytest NOT RUN.

**Residual risk:** The synthetic runner still uses an in-process HTTP server, so its latency is not representative of a separate host/network deployment. It does not test the MCP wrapper or independent agent hosts.

---

## DBG-024 — Connection audit metadata could retain secrets and failed deletes could remain pending — 2026-12-28

**Task:** Resolve two Codex P2 findings on PR #75.

**Found:** Connection names were copied verbatim into append-only audit metadata, allowing credential-like strings to persist. A failed audit insert after DELETE could leave an uncommitted deletion on the shared SQLite connection.

**Fixed:** Sanitize connection names with `agm.guard.sanitize_value` before storing or auditing them. Wrap delete, audit append and commit in try/except with rollback on every exception.

**Regression coverage:** Added direct-library tests proving a credential-like API key in a name is redacted from the returned, stored and audited values; added an injected SQLite audit-insert failure test proving the connection remains present and no transaction remains open.

**Verification:** Exact PR-head run #1110 passed all eight Ubuntu/Windows Python 3.11–3.14 jobs, UI build, component tests and responsive Chromium tests. Exact-head security audit run #20 passed pip-audit. Local pytest NOT RUN.

**Residual risk:** Independent security/privacy review, audit retention and broader admin audit coverage remain open. G2 remains closed.

---

## DBG-023 — Unhandled API 500 responses bypassed response security headers — 2026-12-28

**Task:** Resolve Codex P2 finding on PR #75.

**Found:** Starlette's outer server-error middleware generated unhandled 500 responses after the custom API middleware unwound. Those responses could miss no-store and the other API security headers.

**Fixed:** The API middleware now catches unhandled request exceptions, logs the exception server-side, and returns a generic 500 JSON response before applying the standard response headers. It does not expose exception details to the client. Added a regression test that triggers the duplicate scoped connection constraint and verifies the generic response and headers.

**Verification:** Exact PR-head run #1110 passed all eight Ubuntu/Windows Python 3.11–3.14 jobs, UI build, component tests and responsive Chromium tests. Exact-head security audit run #20 passed pip-audit. Local pytest NOT RUN.

**Residual risk:** The test exercises an actual database constraint error through the REST route. Independent security review and G2 remain open.

---

## DBG-022 — REST API lacked rate limiting, response headers and connection audit records — 2026-12-28

**Task:** Implement executable items from the security checklist.

**Inspected:** `src/agm/api.py`, `src/agm/hub_state.py`, `tests/test_e2e_rest.py`, `tests/test_hub_state.py`, `pyproject.toml` and `.github/workflows/tests.yml`.

**Found:** The REST adapter had body-size checks and API-key scopes but no request-rate guard or common API response security headers. Connection create/test/delete actions were not recorded in an admin-readable audit stream. The repository had no automated dependency vulnerability audit.

**Changed on `security/api-guardrails-audit`:** Add a 120-request/60-second per-client in-process fixed window (health exempt), configurable via `AGM_API_RATE_LIMIT_REQUESTS`; configure the isolated synthetic REST benchmark to raise that cap so its throughput tests measure the endpoint rather than the throttle; add nosniff, frame denial, no-referrer, Permissions-Policy, COOP, no-store and HTTPS-only HSTS headers; append tenant/project-scoped audit rows for connection create/test/delete without storing endpoint or credential values; add SQLite triggers that reject audit-row UPDATE/DELETE; add admin-scoped `GET /v1/admin/audit`; add rate/header/audit/isolation/immutability regression tests; add weekly and PR-triggered pip-audit workflow; upgrade vulnerable UI Vitest/jsdom dev dependencies to the fixed major versions.

**Verification:** NOT RUN locally. GitHub Actions has not yet produced exact-head results for this branch. Tests are written but not claimed as passed.

**Residual risk:** Rate limiting is per process and client IP, not distributed; all local callers share loopback source identity. SQLite triggers reject audit-row updates/deletes, but the table has no retention/compaction policy and does not yet cover every admin operation. The dependency scan excludes optional evaluation dependencies. G2 and independent security review remain open.

---

## DBG-019 — Minimal dashboard pass hid useful privacy and navigation cues — 2026-12-28

**Task:** Simplify the dashboard and apply the xAI-inspired visual system without removing useful navigation, privacy or accessibility information.

**Inspected:** DESIGN.md, ui/src/xai-theme.css, ui/src/App.tsx, ui/e2e/dashboard.spec.ts and Codex review findings on PR #72.

**Found:** Hiding the sidebar privacy note removed the only explicit local-memory privacy statement; hiding navigation icons left the compact mobile rail without visible route cues; hiding status cards left an empty System status heading. The original icon rail also lacked a discoverable mobile menu and the document title stayed generic across pages.

**Fixed in PR #72:** Keep the privacy statement visible in the footer, retain navigation cues until the accessible mobile menu is used, remove the empty status heading with its cards, add a mobile menu that closes after selection, make the AGM mark return to Overview, set page-specific titles and display the current year. Add a 320px route-by-route overflow/menu test. The static dashboard now has a favicon, noindex metadata and Vercel browser security headers.

**Verification:** Exact-head PR run #1070 is pending. Local npm, Vitest and Playwright commands are NOT RUN. Production response headers and CSP behavior remain unverified until a deployment is inspected.

**Residual risk:** API rate limiting and API response security headers are not implemented. The UI CSP does not secure the local API or enable remote access. Independent security/privacy review and G2 remain open.

---

## DBG-018 — xAI theme used untracked alpha colors and mismatched tablet offsets — 2026-12-27

**Task:** Resolve the xAI design-system review findings on PR #72.

**Inspected:** `DESIGN.md`, `ui/src/design-tokens.css`, `ui/src/xai-theme.css`, `ui/src/styles.css` and the Playwright responsive smoke test.

**Found:** Theme alpha colors were hard-coded in component styles instead of the design token sheet. At 761–1100px, the theme restored the sidebar to 248px while the underlying layout kept a 215px main-content offset, covering part of the content.

**Fixed in PR #72:** Added named alpha tokens to the design specification and CSS export, replaced hard-coded alpha values in the theme with token references, and aligned the sidebar and content offset at 215px for tablet widths. Added a Playwright assertion that compares the sidebar edge and content start at tablet widths.

**Verification:** NOT RUN locally. The exact-head CI run is pending; no browser or build pass is claimed.

---

---

## DBG-017 — Dashboard writes could bypass the operator correction reason — 2026-12-27

**Task:** Resolve the final Phase B memory-editor review finding and canonical-entity correction issue.

**Inspected:** `ui/src/MemoryEditor.tsx`, `ui/src/MemoryEditor.test.tsx`, D-057 and the existing `POST /v1/memory` and supersede client methods.

**Found:** A direct write for an existing single-valued entity/attribute can cause the core write route to supersede the prior fact using a generic reason. The dashboard's explicit correction form required a typed reason, but the separate new-fact form did not guard this path. The correction button also compared a canonical history entity case-sensitively against the operator's display input.

**Fixed in PR #71:** Require loaded entity history before enabling writes. Block a direct write when a current, non-contested fact exists for the same canonical entity and attribute with a different value; direct the operator to the reason-required supersede flow. Use canonical entity matching for correction-button eligibility. Added a mocked regression test that verifies the conflicting write is not sent.

**Verification:** NOT RUN locally. Exact-head PR run #1033 is queued; no pass is claimed. The test uses mocked REST responses and does not prove server-side behavior.

**Residual risk:** This guard applies to the dashboard only. Other API callers retain the existing core write semantics; server scopes, tenant isolation, sanitization and event-first persistence remain authoritative.

---

## DBG-016 — Retrieval alias isolation lacked a cross-tenant regression test — 2026-12-27

**Task:** Address PR review finding on the eligible-entity alias lookup.

**Found:** The new batched alias lookup is tenant- and eligible-entity-scoped, but the added tests asserted only index bootstrap. There was no direct regression test proving aliases from another tenant cannot affect entity mention resolution or query-feature lexical relevance.

**Changed:** Added a library-level test that creates an alias in a second tenant, derives eligible rows for the first tenant, then exercises both `_mentioned_entity_ids()` and `_query_features()`. It asserts the other tenant's entity is absent and that lexical relevance is not increased by the foreign alias.

**Verification:** Exact-head GitHub Actions pending. The test has not yet been run; no pass is claimed.

**Residual risk:** The code still needs full Python matrix and retrieval benchmark verification. Query-plan and index write/storage measurements remain open.

---

## DBG-015 — Retrieval repeatedly scanned unrelated entity aliases — 2026-12-27

**Task:** First latency-optimization loop for the retrieval/persistence improvement request.

**Inspected:** `src/agm/retrieve.py` alias loading in `_query_features()` and `_mentioned_entity_ids()`; `src/agm/db.py` schema indexes; retrieval component guide. Source inspection only; no timing or query-plan measurements have been run.

**Found:** Both retrieval alias lookups selected every alias for the tenant, including entities outside the current project and outside the eligible candidate set. This repeated unrelated work on each query. Several recurring scope-first retrieval, event, alias and edge predicates also lacked matching composite indexes.

**Changed:** Restrict both alias reads to the distinct entity IDs already present in eligible rows. Add scope-first SQLite indexes as derived-view indexes during normal schema bootstrap. Add a schema regression test asserting all expected indexes exist.

**Verification:** Exact-head run #1076 passed the retrieval benchmark, all eight Ubuntu/Windows Python jobs and ui-build. No performance improvement is claimed until paired measurements and query-plan inspection are captured. Index storage/write overhead is also unmeasured.

**Residual risk:** Exact vector retrieval still scans eligible embeddings; ANN remains unimplemented. Batch corroboration still reads tenant-level corroboration/revocation evidence. Large-store scale targets and real-history acceptance remain open.

---

---

## DBG-014 — Dashboard retained private UI state across API identity changes — 2026-12-27

**Task:** Execute the UI audit follow-up, Phase A reliability and identity.

**Inspected:** `ui/src/App.tsx`, `ui/src/DashboardModules.tsx`, `ui/src/api.ts`, UI component tests, browser smoke test and the D-054/D-055 UI contracts. Source inspection only; no live API or two-user browser session was available.

**Found:** The shell retained retrieval and entity-history results when the API key or base URL changed. Module-local state also survived credential changes while the same component instance remained mounted. Concurrent retrieval/history requests could complete out of order and replace newer results. The Overview status treated a successful public `/healthz` response as an authenticated/healthy connection even though that route does not validate the key. There was no top-level React error boundary.

**Fixed in branch `ui/phase-a-identity-reliability` (verification pending):** Clear private results and errors on API identity changes; increment an identity generation so old requests cannot write into the new identity; ignore superseded retrieval/history responses; remount API-backed modules on identity changes; add explicit clear-key/sign-out; describe health as reachability only; add a global error boundary with a non-sensitive fallback; add regression tests for sign-out, credential changes, stale requests and tenant switching.

**Verification:** NOT RUN locally. PR #70 exact-head GitHub Actions checks remain queued; no job has completed. Live two-user backend isolation, browser validation against real AGM data and cross-tab behavior remain unverified.

**Residual risk:** Backend tenant isolation remains authoritative. This UI fix prevents stale display in this page instance; it does not prove server-side isolation or erase browser screenshots/history outside the running page.

---

# Debug log — AGM prototype

## DBG-013 — Dashboard frontend CI failures fixed — 2026-12-26

**Task:** Complete and verify the D-054 dashboard and D-055 component/browser test workflow on PR #68.

**Tested:** Exact-head run #894 found a TypeScript `noUnusedParameters` failure from an unused mocked-fetch callback argument. Run #895 exposed Vitest's default discovery of the Playwright spec and brittle component assertions (URL object compared as text and duplicate session text selectors). Run #899 passed the frontend build and component tests but the Chromium test timed out because the Overview API-key input was not associated with its visible label. All fixes were verified on exact-head PR run [#901](https://github.com/yash936936/AGM/actions/runs/51985027996): frontend build, Vitest, Chromium responsive browser test and all eight Python OS/version jobs passed. Push run #900 on the same commit also passed.

**Found:** The failures were test configuration/assertion and accessible-label defects, not a backend/API regression.

**Fixed:** Removed the unused callback parameter; limited Vitest discovery to `src/**/*.test.{ts,tsx}`; converted URL arguments to strings in assertions; selected session controls by accessible button role; and associated the API base URL and API-key labels with their inputs using `htmlFor`/IDs.

**Limits:** The retrieval benchmark was skipped because the PR did not carry the `retrieval-benchmark` label. No benchmark acceptance is claimed. The browser test uses mocked REST responses and proves the frontend only, not live-host acceptance.

## DBG-012 — Graph location answer-slot mapping diverged from flat retrieval — 2026-11-20
**Task:** Resolve the two historical-location failures in CI run #780.
**Tested:** Run #780 on `77ec098`: all eight Ubuntu/Windows Python 3.11–3.14 jobs failed the same two tests, `test_as_of_filter_applies_to_graph_expansion` and `test_as_of_before_correction_returns_old_value`; each job reported 322 passed and 2 failed. The query's `location` intent was mapped to `region` in graph retrieval, so no matching answer-slot evidence was found. Changed `src/agm/retrieve.py` in `d7816d9` to separate `location` from `region`, matching flat retrieval. Exact-head run #781 passed all eight jobs. The paired benchmark was skipped on the push event and remains outstanding.
**Fixed:** graph/flat answer-slot mapping parity; CI #781 verified the two regression tests and full matrix. Batch 1 remains unaccepted pending final paired benchmark evidence and the unanswerable correctness target.

## DBG-011 — Historical CI #641 failure was a Windows duration-test timing flake — 2026-11-19
**Task:** Resolve DBG-002 by reading the failed job log from workflow run #641.
**Tested:** Retrieved the Windows Python 3.13 job log (job 125237161904). Repository hygiene passed; pytest reported 287 passed and one failure in `tests/test_rest_concurrent_benchmark.py::test_rest_benchmark_supports_duration_mode_and_rss_metadata`. The benchmark process exited normally, but its 0.5-second duration window recorded zero successful requests. The other five matrix jobs passed; run #642 later passed all six jobs.
**Found:** This was a timing-sensitive test failure on the Windows runner, not a demonstrated retrieval or API correctness failure. It is distinct from the earlier synchronous PowerShell RSS sampling issue in DBG-003; RSS sampling was already moved to a worker thread and each duration-mode worker already attempts at least one request.
**Fixed (pending CI):** Increased the test's duration window from 0.5 to 2.0 seconds while retaining the separate slow-RSS-probe regression test. The new test must pass on Windows Python 3.13 and the full matrix before DBG-002 is closed.


> Append-only. Newest entries at top. Log every defect found or fixed, with what was tested. Add a new entry to correct an old one; never edit past entries. IDs run DBG-001 onward. Decisions made while fixing go in `decisions.md`.
> Entries DBG-001 to DBG-008 were reconstructed on 2026-11-17 from `status.md`, `ROADMAP.md`, `decisions.md` and the benchmark reports. Earlier history is in git tag `archive/pre-cleanup-main`.

## DBG-010 — Retrieval answer-slot and entity-scope fixes pending validation — 2026-11-19
**Task:** Batch 1 R2.6f, R2.6c and R2.6d.
**Tested:** Source review only. Regression tests were added for owner paraphrases, hyphenated sibling entities, missing attributes and the two former R2.6c xfail variants. Local test execution NOT RUN.
**Found:** Answer-slot recognition covered only a narrow set of owner words; exact entity matching treated hyphens as token separators; graph abstention used lexical similarity even when a named relation target had a matching answer slot. Flat retrieval also allowed a named sibling to enter through global lexical candidates and did not abstain when the named entity lacked the requested attribute.
**Fixed (implementation, not yet verified):** Added owner/on-call paraphrases, hyphen-aware exact entity boundaries, entity-scoped candidate pools in flat and graph retrieval, and answer-slot evidence checks for direct and relation-target questions. Added a paired base-vs-head synthetic benchmark job and BM25/vector/whole-log comparators. CI and benchmark results are pending; do not mark R2.6f/c/d accepted yet.

## DBG-009 — Identify the two xfail instances — 2026-11-19
**Task:** Investigate DBG-008 before Batch 1.
**Tested:** Source inspection of `tests/test_relation_wording.py`; tests were not executed in this session.
**Found:** The two reported xfails are not two independent defects. They are the two `hint` parameter variants (`None` and `"alpha"`) of `test_two_hop_reaches_the_second_dependency_owner`, both marked `xfail(strict=True)` with reason R2.6c because low lexical similarity triggers abstention before relation expansion.
**Fixed:** Not yet. Batch 1 must make both variants pass and remove the strict xfail marker; run the test on Windows and Linux.

## DBG-008 — Two tests report xfail — 2026-11-17
**Task:** Local full run after the D-048 patch and the docs tidy.
**Tested:** `python -m pytest -q` on Windows, Python 3.14: 308 passed, 2 xfailed.
**Found:** two expected-failure tests that were not present in the previous run (294 passed, 0 xfailed). Which tests and why: not recorded (open — confirm).
**Fixed:** nothing yet. Batch 1 item X1: fix each, or record why it is expected to fail and which roadmap item removes the marker.

## DBG-007 — Answer-slot ranking, abstention and sibling-entity leaks still open — 2026-11-05
**Task:** Follow-up to the v3 benchmark (`benchmarks/r2_labelled_v3.md`).
**Tested:** v3 labelled benchmark, synthetic data, hash and spaCy embedders.
**Found:** (1) answer-slot priority depends on attribute wording (`owner/owns/owned`); "who is in charge of…" gets none (R2.6f). (2) abstention rarely fires for unknown entities or missing attributes (R2.6c). (3) near-duplicate names such as `x` and `x-staging` leak into each other's results without a hint (R2.6d).
**Fixed:** not yet. Scheduled for Phase 1.

## DBG-006 — Relation-following depended on query wording — 2026-11-05
**Task:** Multi-hop retrieval, v3 benchmark.
**Tested:** v3 plus a frozen held-out paraphrase check (`eval/relation_heldout.py`, `tests/test_relation_wording.py`).
**Found:** the graph followed outgoing relation edges only if the query contained one of five trigger words; "depends on", "relies on", "calls" scored hit@5 0.000–0.093.
**Fixed:** D-048. 1-hop and 2-hop hit@5 reach 1.000 on the held-out set; trigger-word results unchanged within 0.013.

## DBG-005 — An entity hint blocked graph expansion — 2026-11-04
**Task:** Multi-hop retrieval with `entity=` supplied.
**Tested:** v3 benchmark with and without hint; `tests/test_entity_hint_expansion.py`.
**Found:** multi-hop accuracy was 0.000 whenever a hint was passed, because the hint removed all other entities before expansion ran.
**Fixed:** D-047. The hint now scopes seeds only; neighbours come from the full eligible set under the same tenant, project, time, trust and contested filters.

## DBG-004 — Flat and graph retrieval disagreed on contested candidates — 2026-11-03
**Task:** v3 benchmark, poison family.
**Tested:** strict and unflagged-leak scoring across flat, graph and hinted modes.
**Found:** flat withheld contested candidates; graph returned them with `contested_with`. Strict scoring showed 26–40% graph leaks on poison.
**Fixed:** D-046. Both modes withhold contested candidates by default and flag the current fact; `include_contested` opts in.

## DBG-003 — Windows REST benchmark returned zero requests — 2026-11-04
**Task:** Local Windows run of `test_rest_benchmark_supports_duration_mode_and_rss_metadata`.
**Tested:** reproduced on Windows; fix verified with a regression test that simulates a slow probe; full suite 308 passed.
**Found:** RSS sampling spawned PowerShell synchronously inside the asyncio loop, freezing the load workers (0 requests in the 0.5 s window) and distorting the benchmark's own latencies.
**Fixed:** commit `90ccd23`. Sampling now runs in a thread and each worker makes at least one request. Not confirmed to be the same failure as DBG-002.

## DBG-002 — CI run #641 failed once on Windows, Python 3.13 — date not recorded
**Task:** CI after D-046.
**Tested:** next run (#642, commit `7e3f571`) passed on all six jobs.
**Found:** one failure whose log was never read; it did not recur.
**Fixed:** nothing. Treated as possibly flaky (roadmap R0.1). If a Windows job goes red again, capture the `FAILED` lines first.

## DBG-001 — Four core defects found by the v3 benchmark — 2026-11-03
**Task:** Pre-registered v3 labelled benchmark (R2).
**Tested:** hash and spaCy embedders, synthetic data, decision rule written before the run.
**Found:** graph is not justified on synthetic data (best other: iterative flat; graph wins only multi-hop). Four core issues came out of it: the contested mismatch (DBG-004), the hint blocking expansion (DBG-005), abstention rarely firing and sibling-entity leaks (DBG-007).
**Fixed:** see DBG-004 to DBG-006; the rest is open.

---
**Next:** Return to [`context.md`](../context.md) before starting a new task —
it routes you to the right file for what you are about to do.
