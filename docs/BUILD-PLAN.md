# AGM build plan: batches and review gates

Basis: `docs/ROADMAP.md` (v0.7 → v1.0). Current state: v0.7.0, local-only prototype; latest recorded local run: 308 passed / 2 xfailed (Windows, Python 3.14).
Rule that shapes the order: **evidence before features.** The paired synthetic Batch 1 benchmark now shows graph retrieval ahead of the flat baselines on that corpus. This is diagnostic evidence only under D-007; the held-out synthetic evidence gate remains open, so graph-specific scale work follows that gate.

## Overview

| Batch | Theme | Calendar | Ends with | Gate |
|---|---|---|---|---|
| 0 | Cleanup  | 2–3 days | one working copy, tidy repo | none |
| 1 | Retrieval correctness | 2–3 wks | v0.7.x tag, new baselines | none |
| 2 | Synthetic-only evidence | 2–3 wks | versioned development, regression and held-out synthetic reports | **Synthetic evidence gate** |
| 3 | Scale and storage | 2–3 wks | **v0.8** | none |
| 4 | Security hardening | 3 wks | threat model, isolation matrix, audit log | external review (R3.5) |
| 5 | Remote deploy + host acceptance | 2–3 wks | **v0.9** | **G2** |
| 6 | Release | 2 wks | **v1.0** | four release gates |
| 7 | Optional integrations | n/a | teams and roles, PostgreSQL | triggers in ROADMAP R6; MCP is implemented separately under D-069 |

The UI is now an owner-prioritized parallel workstream under D-054, ahead of the remaining roadmap batches. Total roadmap timing excludes this UI work. Batch 2 uses generated synthetic data only. Batch 4/5 still require an independent security reviewer and owner deployment decisions.

## Owner-prioritized UI workstream (D-054)

The separate React + TypeScript dashboard is implemented under `ui/`. Completed scope: responsive shell, local API health and in-memory key entry, Memory Explorer, Retrieval Lab, Active Memory context/review, Sessions/Handoff, entity-history Timeline, Connections/permissions and retrieval-derived Graph Explorer. Exact-head PR run #901 passed the frontend type-check/build, Vitest component tests, Chromium responsive browser test and all eight Python OS/version jobs. The retrieval benchmark was skipped and remains a separate acceptance gate. The Vercel static preview is READY; it cannot reach the local loopback API and does not change G2. The UI does not change frozen REST contracts or core policy. See `docs/components/ui.md`.

## UI follow-up phases (owner request, 2026-12-27)

The original dashboard delivery under D-054/D-055 is complete. The following phases are a separate reliability/completion workstream. They do not authorize changes to frozen REST contracts or the local-only security boundary.

| Phase | Scope | Current status | Exit evidence |
|---|---|---|---|
| A — Reliability and identity | Identity lifecycle, credential-change cleanup, stale-request protection, global error boundary, accurate connection state, two-user regression tests | Implementation in `ui/phase-a-identity-reliability`; CI pending, therefore not accepted | Exact-head UI build/component/browser tests and Python matrix pass; tenant A data never reappears after switching to B. Backend isolation remains a separate server-side test. |
| B — Existing workflows | Memory detail/CRUD, session lifecycle, handoff packet flow, proposal approval boundaries and clearer error/empty states | Merged in PR #71 as e56100a. Adds fact write, active-fact supersede and confirmed hard delete through existing routes; session lifecycle and handoff save/resume/readback use existing routes. Exact-head run #1058 passed the frontend build, component/browser tests and all eight Python matrix jobs. No packet-list route exists; active proposal execution remains library-only under D-044. | Existing workflows complete end to end with scopes, explicit confirmation and pending/success/failure/recovery states; no invented packet-history API. |
| C — Memory visualization | Raw event explorer, actual graph nodes/edges, provenance navigation, filters and pagination | Blocked on API capability/contracts and an accepted decision. Existing history is an entity projection; graph UI is retrieval-derived. | UI inspects event and graph structures returned by a documented, tenant-scoped API. |
| D — Agent integration | Pre-answer context, post-answer analysis, approved mutation and real-agent handoff | Blocked on owner-approved architecture/authorization decision. AGM is model-agnostic and D-044 deliberately exposes read-only context/review routes. | Actual host integration with explicit user authorization, audit and end-to-end host acceptance. |
| E — Scale and operations | Synthetic scale performance, accessibility, monitoring, real-host testing and reviewed deployment | Responsive/keyboard/accessibility smoke coverage is implemented but pending CI; it is not a full WCAG audit. An independent security reviewer is an owner prerequisite; no real histories are used. Real-host acceptance and remote deployment remain behind G2. | Reproducible synthetic-scale evidence, accessibility checks, redacted monitoring, two-host validation and G2 sign-off. |

**Non-goals until separately approved:** public backend deployment, remote binding, CORS expansion, LLM calls from AGM, REST mutation execution for active-memory proposals, raw memory event payload exposure, new dependencies, or weakening tenant/scope enforcement.

## Synthetic-only evaluation policy (D-073)

All evaluation uses generated synthetic data and synthetic conversations. Real chats, production memory records and de-identified real-chat samples are prohibited. The former real-history G1 gate is retired. D-072's 64-case corpus is regression-only, not held out. Batch 2 must produce separate development, frozen regression and lineage-separated held-out synthetic corpora, with reproducible seeds/manifests, baseline comparisons, aggregate-only reports and explicit limits on claims. See `docs/acceptance/synthetic_evaluation_protocol.md`. PR #90's real-history integration must be revised before merge.

## MCP integration acceptance (D-069)

**Implementation status:** Built and merged in PR #77. The optional `mcp` extra provides a STDIO MCP server over `AgmClient`; it exposes five tools: `memory_recall`, `memory_remember`, `memory_history`, `handoff_save`, and `handoff_resume`. The adapter does not own storage, trust, redaction, tenant scoping, or authorization. The REST server remains the enforcement point.

**Automated coverage:** `tests/test_mcp_server.py` covers tool discovery, a write/correction/recall/history flow, invalid fact input, handoff round-trip, rejected API credentials, and STDIO startup. This is MCP SDK integration coverage, not proof of interoperability with Claude Desktop, Claude Code, Codex, or another independent host.

**Dashboard guidance:** PR #83 merged into `main` as `d632bef4c7ce3d50c8903cbc9c109b36258863e2`. It adds a read-only local MCP setup page and hardens synthetic graph export and core revocation behavior. Exact-head CI run #1183 passed the UI build and all eight Ubuntu/Windows Python 3.11–3.14 jobs; security audit #47 passed. This does not establish independent host acceptance.

**Remaining acceptance:** run the matrix in `docs/acceptance/third_party_host_validation.md` with at least two named independent hosts and disposable synthetic data; capture host/version, exact AGM SHA, sanitized logs, and results. Real or de-identified chats are prohibited. ChatGPT Free does not provide the custom MCP server connection needed to count ChatGPT as this host. Do not expose AGM beyond loopback or use production/real user memories for this test. Mark host acceptance NOT VERIFIED until evidence is reviewed.

## MCP-first AI integration workstream (proposed; gated)

**Purpose:** make MCP the primary agent-facing integration contract for Claude, ChatGPT where custom MCP connectors are supported, and other compatible hosts, while keeping the existing REST API as an internal enforcement/compatibility transport. This workstream extends D-069 and D-070; it does not silently supersede either decision.

**Architecture boundary:** MCP hosts initiate MCP connections. The browser dashboard is a management and configuration surface, not an MCP host, process launcher, or MCP proxy. Local clients use STDIO. Remote-capable clients use MCP Streamable HTTP only after the transport, authentication, deployment and G2 review are accepted. Do not assume that every ChatGPT plan or client surface supports custom MCP connectors. The exact listening port and endpoint are deployment configuration, not a hard-coded UI constant.

**Decision prerequisite:** before changing runtime contracts, credentials, transports or dashboard behavior, obtain an owner-approved numbered decision (next available decision at implementation time; currently expected D-073) that explicitly supersedes or extends D-070 and defines the MCP transport/authentication contract. Until then, this section is a proposed execution plan only. D-070 remains binding: the current MCP page is read-only setup guidance.

| Work item | Build-plan placement | Scope | Exit evidence |
|---|---|---|---|
| MCP-A — contract and transport design | Batch 4, before R3.4 sign-off | Specify STDIO and Streamable HTTP responsibilities, configurable port/bind/endpoint, MCP protocol compatibility, host-initiated connection model, session lifecycle, tool schemas, error semantics and version policy. Keep one core/client policy path. | Accepted D-073; architecture and threat/data-flow docs updated; compatibility matrix identifies supported hosts and transports. |
| MCP-B — scoped MCP credentials | Batch 4, alongside R3.1–R3.3 | Add server-side cryptographic token issuance using at least 256 bits from Python `secrets`; `agm_mcp_` prefix; store only a one-way hash; reveal once; scopes, expiry, revocation, rotation, tenant/project/client binding, rate limits and audit metadata. Never log token material. | Unit, API and integration tests for entropy/format, hash-only persistence, one-time reveal, wrong scope, wrong tenant/project, expiry, revocation, rotation, concurrency and audit redaction. Existing API keys remain compatible during migration. |
| MCP-C — Streamable HTTP adapter | Batch 5, gated by G2 | Add an HTTP MCP transport that delegates to the same existing client/core enforcement path as STDIO. Keep local-only binding until R3.5 passes. Define configurable port and secure deployment endpoint; do not expose a public listener or tunnel early. | Protocol conformance and negative-auth tests; loopback-only tests; no second storage/policy implementation; independent security review approval before non-loopback binding. |
| MCP-D — tool registry and host compatibility | Batch 4–5 | Preserve the five existing tools first. Add sessions, active-context, graph and connection tools only where an existing authorized core/client operation exists and a numbered contract decision approves it. No delete/supersede tool without separate trust-policy review. | Tool discovery/schema tests, scope matrix per tool, backward-compatibility tests, and host evidence for every claimed capability. |
| MCP-E — dashboard integration | UI workstream, after D-073 and credential contract | Evolve the current read-only MCP page into server configuration, host-specific setup/export, token lifecycle, scopes, tool registry, connection diagnostics and audit views. Show actual backend state only. Never store plaintext tokens in localStorage, expose admin keys, or claim a browser UI can launch STDIO. | UI component and responsive browser tests; end-to-end token lifecycle against real backend; secret masking and no-store checks; accessibility review. |
| MCP-F — independent host acceptance | Batch 5 / R4 | Validate at least two actual independent MCP hosts using disposable synthetic data. Record exact host/client versions, AGM SHA, transport, sanitized configuration/logs, tool discovery and execution outcomes. | Reviewed acceptance matrix with PASS/FAIL/NOT RUN per host; no mock-only claims. ChatGPT counts only where the actual account/client supports custom MCP connections. |
| MCP-G — operational release | Batch 5–6 | HTTPS reverse proxy, persistent storage, backup/restore, single-writer model, monitoring, token rotation drill, per-host docs and rollback. | R3.5/G2 sign-off before remote exposure; R3.6 deployment evidence; release gates remain unchanged. |

**Dependencies and sequencing:** MCP-A must precede all runtime changes. MCP-B is part of security hardening, not a UI-only feature. MCP-C cannot expose non-loopback interfaces before G2. MCP-E follows the credential and transport contracts; it must not invent REST endpoints or simulate connection state. MCP-F follows working transports and uses disposable synthetic data. MCP-G follows independent review and controlled deployment.

**REST/MCP responsibility split:** AI hosts call MCP tools. MCP adapters delegate to the existing `AgmClient`/core policy path. REST remains the current internal adapter and management/compatibility surface until a separately approved migration proves that removing it is safe. The dashboard may use narrowly scoped management APIs where necessary; do not claim that the browser itself should speak MCP directly to an AI provider.

**Security non-goals:** no remote binding, public backend, permissive CORS, browser-held long-lived secrets, owner/admin token export, arbitrary tool execution, cross-tenant token reuse, or direct AI-provider API calls from AGM before the applicable decision and G2 approval.

**Current status:** MCP-A design proposal drafted in `docs/acceptance/mcp_transport_design_proposal.md`; awaiting owner decision and independent review. This is a proposal, not an accepted contract. Existing STDIO implementation and read-only dashboard guide remain the only implemented MCP surfaces; independent host acceptance remains NOT VERIFIED. MCP-B through MCP-G are not started. No new MCP port, HTTP transport, token generator, token API or dashboard token manager is implemented.

## Batch scopes

**Batch 1: Retrieval correctness.** R2.6f (wording-independent answer-slot), R2.6c (abstention, before/after on v3), R2.6d (near-duplicate names), R2.1 (optional sentence-embedder extra, lazy import), R2.3 (BM25, vector-only, whole-log baselines), R0.3 (add 3.14 to CI), R0.4 (CHANGELOG, release procedure), identify and resolve the 2 xfails.
Done when: each item meets its "done when" in ROADMAP; no new leaks; before/after numbers in `docs/benchmarks/`; one decision entry per contract change.

**Comparative retrieval baselines (R2.3):** PR #86 is merged. It adds fixture-only in-memory BM25, cosine ranking with AGM `HashEmbedder` (`hash-256-v1`), and whole-log-in-context upper-bound metrics. These comparators replay lifecycle labels and are not AGM SQLite FTS, semantic sentence embeddings, or production retrieval. PR #86 exact-head run #1206 passed all UI/Python jobs and the paired synthetic benchmark (64/64 flat and graph); results are synthetic diagnostics only. PR #90 integrates the same comparators into the real-history evaluator's aggregate report so every real case is scored against AGM, BM25, HashEmbedder vector-only and whole-log-in-context. The standalone keyword baseline remains separate. An opaque task-metrics template and operator-run A/B analyzer are documented; the analyzer does not execute agents. PR #90 exact-head run #1275 passed UI and all eight Ubuntu/Windows Python 3.11–3.14 jobs; retrieval benchmark skipped. No private real-history dataset or live agent A/B run has been performed.

**Expanded synthetic regression corpus (D-072):** `scripts/build_synthetic_eval_cases.py` generates the frozen 64-case fixture `examples/benchmark_acceptance.synthetic.v2.jsonl`, eight cases each for cross-session recall, relevance, abstention, correction, deletion, revocation, expiry/pinned retention and tenant/project isolation. Run #1206's paired benchmark passed 64/64 for both flat and graph, with 1.000 recall, 1.000 abstention accuracy and zero forbidden-value leaks. Flat p95 was 1.2268 ms; graph p95 was 2.1120 ms. Fixture comparators each passed 48/64 with 1.000 recall, 0.75 abstention accuracy and zero leaks. These are single-run synthetic regression diagnostics only, not synthetic held-out acceptance, production performance or support for H1–H7. Report artifact ID `18193228413`.

**Batch 2: Synthetic-only evidence (D-073).** Generate separate development, frozen regression and held-out synthetic conversations. Split by fictional identity and conversation lineage. Build the paired runner against all baselines, the R2.5 synthetic agent A/B harness (same generated tasks with and without AGM, success and token cost), and aggregate-only reporting. D-072's 64-case fixture is regression-only and cannot serve as the held-out corpus.
Synthetic evidence gate (R2.7): decide graph's supported role using a pre-registered held-out synthetic margin and zero-tolerance leak checks. State explicitly that this does not establish real-world superiority.

**Batch 3: Scale and storage.** R5.1 (measure at 10k/100k/1M, then fix the full vector scan), R5.2 (embedder id per vector, re-embed migration), R5.3 (event-log versioning, replay across versions in CI), R5.4 (redacted logs, metrics, `doctor`).
Done when: p95 retrieval target met at 100k nodes with measurements recorded; old logs replay on new code.

**Batch 4: Security hardening.** R3.1 remainder (key expiry/rotation), R3.2 remainder (rate limits, safe errors, audit log with no memory text), R3.3 (route × tenant/project/ID-guessing matrix in CI), R3.4 (threat model, run `security_privacy_review_checklist.md`).
Between batches 4 and 5: independent review (R3.5). If it does not happen, remote stays off.

**Batch 5: Remote deploy and host acceptance.** R3.6 (HTTPS behind reverse proxy, persistent disk, single writer, tested backup/restore, rotation drill), R4 (two real hosts, e.g. Claude Code via CLI and a ChatGPT Action), checked-in OpenAPI with CI drift check, per-host setup guides.

**Batch 6: Release.** R7 (PyPI, Docker, tags, changelog), docs trimmed, the four release gates in ROADMAP section 8.

## How each batch runs

1. You open a branch `batch-N` and paste the master prompt plus that batch's scope block from `PROMPTS.md` into ChatGPT.
2. ChatGPT works item by item and returns complete files per roadmap item (it cannot commit; you commit each item separately after running pytest).
3. Mid-batch checkpoint (about one week in): you send me the commit list and test output; I flag drift early.
4. End of batch: you send me `git diff main...batch-N --stat`, the full diff of `src/` and `tests/`, the benchmark reports and the final pytest output. I review against the checklist below and return a numbered fix list or approval.
5. After approval: decisions logged, `status.md` updated, ROADMAP items ticked, merge, tag.

Two-week batches are large for AI-generated code: errors compound and review gets harder. The per-item commits and the mid-batch checkpoint are what keep that manageable; skip them and I would shrink the batches.

## Batch status and likely files

Update the **Status** line when a batch closes (after review), together with `STATE.md` and `status.md`. Item ids are defined in `ROADMAP.md`. File lists are likely touch points from the current layout; the builder confirms them and reports any others.

### Phase 0 — Cleanup and docs
**Goal:** one working copy, tidy repo, docs that match the code.
**Files touched:** `docs/benchmarks/history/*`, `.gitignore`, `docs/workflow.md`, `context.md`, `docs/BUILD-PLAN.md`, `docs/PROMPTS.md`, `docs/phases.md` (historical stub), `docs/debug.md`, `docs/appflow.md`, `docs/STATE.md`, `docs/status.md`, `docs/readme.md`, `docs/components/`
**Done when:** tidy changes from `chore/repo-tidy` are represented on `main`, CI green on all eight Ubuntu/Windows Python 3.11–3.14 jobs, old working folder retired (R0.5).
**Status:** In progress. D-050 merged in PR #62 (`6d6732b`). Remaining tidy changes were ported in PR #63 (`88044a1`); exact-head run #685 passed all eight Ubuntu/Windows Python 3.11–3.14 jobs. The stale `chore/repo-tidy` branch was not merged directly. Both formerly uncommitted test files are tracked on main and covered by CI. R0.4 changelog and local release procedure are drafted in PR #64; the v0.7.0 tag is deferred until Batch 1 acceptance and package checks. R0.5 remains open until the owner retires the old local working-folder copy.

### Phase 1 — Retrieval correctness (batch 1)
**Goal:** fix the three remaining core defects found by the v3 benchmark and widen the baselines.
**Items:** R2.6f, R2.6c, R2.6d, R2.1, R2.3, R0.3, R0.4, X1 (explain the 2 xfails).
**Files touched:** `src/agm/retrieve.py`, `src/agm/embed.py`, `eval/labelled_v3.py`, `eval/relation_heldout.py` (or a new held-out file), `eval/benchmark_runner.py`, `tests/test_retrieve.py`, `tests/test_labelled_v3.py`, `.github/workflows/tests.yml`, `pyproject.toml`, `CHANGELOG.md`, `docs/benchmarks/`, `docs/decisions.md`
**Done when:** each item meets its "done when" in `ROADMAP.md`; abstention raises unanswerable correctness to ≥ 0.8 with single-fact recall down by ≤ 0.02; no forbidden-value leaks; every xfail is fixed or has a decision entry; v0.7.x tagged.
**Status:** Implementation and paired synthetic acceptance thresholds passed on PR #79 head `f1a9e8d`, workflow run #1129. Five seeds and 1,200 distractors: graph no-hint unanswerable correctness 1.000 (target ≥0.80); single-fact recall 0.997 versus paired baseline 0.820 (no recall loss); forbidden-value leak rate 0.000. Hint regime unanswerable correctness and single-fact recall were both 1.000, with zero leaks. No-hint pooled strict pass rose 0.773 → 0.992; graph p50 latency fell 53.75 → 37.95 ms. Hint pooled strict pass remained 1.000; graph p50 fell 37.50 → 22.38 ms. Artifact: `retrieval-before-after`, ID `18180764106`, SHA-256 `48b8569ffa441b548549eec39eede734f8b690185d3579e0d9ebf82c74c02137`. All UI and eight Python 3.11–3.14 CI jobs passed. This closes the prior paired synthetic Batch 1 acceptance criteria only; D-007 caveat applies. The expanded D-072 64-case regression corpus is added on PR #86 and awaits exact-head CI. Held-out synthetic evidence remains open under D-073. Local tests were NOT RUN in this workflow.

### Phase 2 — Synthetic-only evidence (batch 2, D-073)
**Goal:** find out whether graph retrieval beats the best flat baseline on real usage, and decide.
**Items:** R2.2 (yours), R2.4, R2.5, R2.7. Builder writes the harness only; no retrieval changes.
**Files touched:** synthetic generator and manifests, synthetic evaluator, paired baseline runner, synthetic agent A/B harness, `tests/`, `docs/benchmarks/`.
**Done when:** development/regression/held-out synthetic corpora are versioned and reproducible; held-out split is lineage-safe; aggregate-only reports compare every baseline; synthetic agent A/B has a stated sample size; graph disposition records synthetic-only limitations.
**Status:** Not started. Blocked on your frozen cases.

### Phase 3 — Scale and storage (batch 3) → v0.8
**Goal:** usable on large stores, safe across upgrades.
**Items:** R5.1, R5.2, R5.3, R5.4. Graph-specific work only if G1 kept graph on.
**Files touched:** `src/agm/retrieve.py`, `src/agm/embed.py`, `src/agm/db.py`, `src/agm/events.py`, `src/agm/diagnostics.py`, `tests/test_replay.py`, `docs/architecture.md`
**Done when:** p95 retrieval target met at 100k nodes with the measurements recorded; switching embedders cannot mix vectors; old event logs replay on new code in CI.
**Status:** Blocked on G1. No 10k/100k/1M measurements, vector migration, event-log versioning or R5 implementation is started. Do not begin before the owner records the G1 decision.

### Phase 4 — Security hardening (batch 4)
**Goal:** everything needed for an independent review.
**Items:** R3.1 (remaining), R3.2 (remaining), R3.3, R3.4.
**Files touched:** `src/agm/agent_keys.py`, `src/agm/api.py`, `src/agm/trust.py`, `src/agm/guard.py`, `tests/` (isolation matrix), `docs/acceptance/security_privacy_review_checklist.md`, new threat model under `docs/acceptance/`
**Done when:** expired keys fail; rate limits and safe errors tested; audit log never records memory text; isolation matrix runs in CI; threat model written with owners.
**Status:** In progress on `batch4/security-hardening-current`. D-074 implements metadata-only memory/handoff API audit with strict allowlists and atomic mutation/audit transactions; tests are pending exact-head CI. R3.3 wrong-scope and selected cross-tenant/project tests are added, and memory delete/supersede now enforce project scope. D-075 implements an additive nullable project migration for handoff packets, records project in new source events and filters resume/readback by tenant+project. Legacy packets remain NULL and inaccessible; no unsafe default-project backfill. New cross-project/legacy tests passed exact-head run #1270 across UI and all eight Ubuntu/Windows Python 3.11–3.14 jobs; security audit #98 passed. R3.1 credential expiry/rotation/store remains blocked on a detailed design. R3.4 threat model is builder-prepared only. Audit retention and R3.5 independent review remain open; G2 stays closed.

### Gate G2 — independent review (R3.5, external)
Remote binding stays off until a reviewer other than the builder signs the checklist. Not a build phase.

### Phase 5 — Remote deploy and host acceptance (batch 5) → v0.9
**Goal:** two real hosts sharing one workspace over HTTPS.
**Items:** R3.6, R4.
**Files touched:** `docs/cloud-deployment.md`, deployment configuration, checked-in OpenAPI file plus CI drift check, per-host setup guides, `docs/acceptance/third_party_host_validation.md`, and `src/agm/api.py` only if a separately approved G2 decision permits a bind-guard change.
**Done when:** independent R3.5 review is signed; owner-approved topology and credential decisions exist; backup and restore are tested; key rotation drill is completed; two real-host validation matrices are reviewed.
**Status:** **blocked**. R3.5 is not signed, G2 remains closed, no deployment provider/topology is approved, and no independent host evidence exists. No R3.6 or R4 runtime/deployment work may start before the gate.

### Phase 6 — Release (batch 6) → v1.0
**Goal:** installable, documented, gated.
**Items:** R7. No new features.
**Files touched:** `pyproject.toml`, Docker image files, `CHANGELOG.md`, `README.md`, and release-scope documentation.
**Done when:** exact release-commit CI and package inspection pass; each of the four gates in `docs/ROADMAP.md` section 8 is PASS or WAIVED with a named risk owner; PyPI and Docker artifacts are built and inspected; version/changelog/tag/release agree.
**Status:** **blocked**. Release gates 2–4 are not satisfied. The project remains version 0.7.0; no v1.0.0 tag, GitHub release, PyPI publication or Docker artifact exists. Do not cut or publish a release.

### Phase 7 — Optional extensions only if demanded
MCP is implemented under D-069 as an optional STDIO wrapper over AgmClient; it is not a pending Batch 7 implementation item. Its real-host acceptance is tracked separately and remains NOT VERIFIED. Remaining R6 options are teams/roles and PostgreSQL/pgvector. **Status: deferred** because no documented team-customer or multi-instance scale trigger exists. Reopen only when a trigger and owner-approved scope are recorded.

## Retrieval latency, accuracy and persistence follow-up

Owner request: improve retrieval latency, accuracy, efficiency and relevant-memory persistence. Execution is tracked on branch `retrieval/latency-accuracy-persistence` and PR #73.

| Loop | Scope | Status | Exit evidence |
|---|---|---|---|
| RET-A1 | Scope-first SQLite indexes | in progress | Exact-head Python matrix and fresh/existing DB schema tests passed in run #1076; query-plan and write/storage measurements remain open |
| RET-A2 | Restrict alias reads to eligible entities; bound SQL parameter batches | in progress | Cross-tenant alias regression and exact-head Python matrix passed in run #1076 |
| RET-B | Ranking calibration, entity/attribute accuracy, abstention and diversity | blocked | Frozen paired labels, held-out split, no forbidden leaks, benchmark improvement without unacceptable recall loss |
| RET-C | Exact-vs-ANN vector retrieval | deferred | Exact baseline at 10k/100k/1M; accepted dependency/architecture decision; ANN recall and latency comparison |
| RET-D | Importance, consolidation and lifecycle-aware persistence | deferred | Event-first/replay-safe design, conflict/provenance preservation, retention and cross-session tests |
| RET-E | Feedback-driven ranking and retention | deferred | Accepted feedback event contract, tenant-scoped data model, privacy and replay tests |
| RET-F | Full acceptance | pending | Exact-head CI and retrieval benchmark passed in run #1076; query-plan/scale report and held-out synthetic evaluation remain open |

**Current boundary:** D-059 adds only derived-view indexes and narrows alias reads. Exact vector search, ranking coefficients, abstention thresholds and persistence mutation semantics are unchanged. No ANN dependency or new event type is approved. D-073 prohibits real or de-identified chats. The held-out synthetic protocol is authoritative; no private `eval/real/` dataset is requested or permitted.

## Batch scopes

**Batch 1: Retrieval correctness.** R2.6f (wording-independent answer-slot), R2.6c (abstention, before/after on v3), R2.6d (near-duplicate names), R2.1 (optional sentence-embedder extra, lazy import), R2.3 (BM25, vector-only, whole-log baselines), R0.3 (add 3.14 to CI), R0.4 (CHANGELOG, release procedure), identify and resolve the 2 xfails.
Done when: each item meets its "done when" in ROADMAP; no new leaks; before/after numbers in `docs/benchmarks/`; one decision entry per contract change.

**Batch 2: Synthetic-only evidence (D-073).** Build separate development, frozen regression and lineage-separated held-out synthetic corpora. Run all baselines and the agent A/B harness on generated tasks only. Report aggregates and baseline wins; do not claim real-world superiority.
Gate G1 (R2.7): you decide using the margin fixed in advance. If graph fails, `expand` defaults off and later batches drop graph work.

**Batch 3: Scale and storage.** R5.1 (measure at 10k/100k/1M, then fix the full vector scan), R5.2 (embedder id per vector, re-embed migration), R5.3 (event-log versioning, replay across versions in CI), R5.4 (redacted logs, metrics, `doctor`).
Done when: p95 retrieval target met at 100k nodes with measurements recorded; old logs replay on new code.

**Batch 4: Security hardening.** R3.1 remainder (key expiry/rotation), R3.2 remainder (rate limits, safe errors, audit log with no memory text), R3.3 (route × tenant/project/ID-guessing matrix in CI), R3.4 (threat model, run `security_privacy_review_checklist.md`).
Between batches 4 and 5: independent review (R3.5). If it does not happen, remote stays off.

**Batch 5: Remote deploy and host acceptance.** R3.6 (HTTPS behind reverse proxy, persistent disk, single writer, tested backup/restore, rotation drill), R4 (two real hosts, e.g. Claude Code via CLI and a ChatGPT Action), checked-in OpenAPI with CI drift check, per-host setup guides.

**Batch 6: Release.** R7 (PyPI, Docker, tags, changelog), docs trimmed, the four release gates in ROADMAP section 8.

## How each batch runs

1. You open a branch `batch-N` and paste the master prompt plus that batch's scope block from `PROMPTS.md` into ChatGPT.
2. ChatGPT works item by item and returns complete files per roadmap item (it cannot commit; you commit each item separately after running pytest).
3. Mid-batch checkpoint (about one week in): you send me the commit list and test output; I flag drift early.
4. End of batch: you send me `git diff main...batch-N --stat`, the full diff of `src/` and `tests/`, the benchmark reports and the final pytest output. I review against the checklist below and return a numbered fix list or approval.
5. After approval: decisions logged, `status.md` updated, ROADMAP items ticked, merge, tag.

Two-week batches are large for AI-generated code: errors compound and review gets harder. The per-item commits and the mid-batch checkpoint are what keep that manageable; skip them and I would shrink the batches.

## Batch status and likely files

Update the **Status** line when a batch closes (after review), together with `STATE.md` and `status.md`. Item ids are defined in `ROADMAP.md`. File lists are likely touch points from the current layout; the builder confirms them and reports any others.

### Phase 0 — Cleanup and docs
**Goal:** one working copy, tidy repo, docs that match the code.
**Files touched:** `docs/benchmarks/history/*`, `.gitignore`, `docs/workflow.md`, `context.md`, `docs/BUILD-PLAN.md`, `docs/PROMPTS.md`, `docs/phases.md` (historical stub), `docs/debug.md`, `docs/appflow.md`, `docs/STATE.md`, `docs/status.md`, `docs/readme.md`, `docs/components/`
**Done when:** tidy changes from `chore/repo-tidy` are represented on `main`, CI green on all eight Ubuntu/Windows Python 3.11–3.14 jobs, old working folder retired (R0.5).
**Status:** In progress. D-050 merged in PR #62 (`6d6732b`). Remaining tidy changes were ported in PR #63 (`88044a1`); exact-head run #685 passed all eight Ubuntu/Windows Python 3.11–3.14 jobs. The stale `chore/repo-tidy` branch was not merged directly. Both formerly uncommitted test files are tracked on main and covered by CI. R0.4 changelog and local release procedure are drafted in PR #64; the v0.7.0 tag is deferred until Batch 1 acceptance and package checks. R0.5 remains open until the owner retires the old local working-folder copy.

### Phase 1 — Retrieval correctness (batch 1)
**Goal:** fix the three remaining core defects found by the v3 benchmark and widen the baselines.
**Items:** R2.6f, R2.6c, R2.6d, R2.1, R2.3, R0.3, R0.4, X1 (explain the 2 xfails).
**Files touched:** `src/agm/retrieve.py`, `src/agm/embed.py`, `eval/labelled_v3.py`, `eval/relation_heldout.py` (or a new held-out file), `eval/benchmark_runner.py`, `tests/test_retrieve.py`, `tests/test_labelled_v3.py`, `.github/workflows/tests.yml`, `pyproject.toml`, `CHANGELOG.md`, `docs/benchmarks/`, `docs/decisions.md`
**Done when:** each item meets its "done when" in `ROADMAP.md`; abstention raises unanswerable correctness to ≥ 0.8 with single-fact recall down by ≤ 0.02; no forbidden-value leaks; every xfail is fixed or has a decision entry; v0.7.x tagged.
**Status:** In progress on `main`. PR #66's benchmark-workflow isolation change merged as `9622a53`; follow-up retrieval fixes are `b5b6e73` (entity-boundary regex), `77ec098` (flat location slot and direct-result behavior), and `d7816d9` (graph location/region slot parity). Exact-head run #781 on `d7816d9` passed all eight Ubuntu/Windows Python 3.11–3.14 jobs, including pytest, hygiene, REST smoke and package inspection. Run #780 on `77ec098` failed only the two historical-location tests (322 passed); graph answer-slot parity was fixed in `d7816d9`, and #781 passed. The paired benchmark was skipped on push runs #780/#781. A labelled PR rerun is being prepared to generate the final-head paired artifact. Batch 1 is NOT accepted: the previously reported synthetic run on `c6e9eb7` had 50.7% unanswerable correctness, below the roadmap's ≥0.80 target, and is not final-head evidence. No local test execution is claimed.

### Phase 2 — Synthetic-only evidence (batch 2)
**Goal:** find out whether graph retrieval beats the best flat baseline on real usage, and decide.
**Items:** R2.2 (yours), R2.4, R2.5, R2.7. Builder writes the harness only; no retrieval changes.
**Files touched:** `scripts/build_synthetic_eval_cases.py`, synthetic suite/manifest builder, paired baseline runner, synthetic agent A/B harness, tests and `docs/benchmarks/`.
**Done when:** frozen held-out synthetic cases generated from a versioned manifest before tuning; aggregate-only reports for every baseline; agent A/B results with a stated sample size; G1 verdict recorded as a decision (graph ON by default, or OFF and optional).
**Status:** Not started. Blocked on your frozen cases.

### Phase 3 — Scale and storage (batch 3) → v0.8
**Goal:** usable on large stores, safe across upgrades.
**Items:** R5.1, R5.2, R5.3, R5.4. Graph-specific work only if G1 kept graph on.
**Files touched:** `src/agm/retrieve.py`, `src/agm/embed.py`, `src/agm/db.py`, `src/agm/events.py`, `src/agm/diagnostics.py`, `tests/test_replay.py`, `docs/architecture.md`
**Done when:** p95 retrieval target met at 100k nodes with the measurements recorded; switching embedders cannot mix vectors; old event logs replay on new code in CI.
**Status:** Blocked on G1. No 10k/100k/1M measurements, vector migration, event-log versioning or R5 implementation is started. Do not begin before the owner records the G1 decision.

### Phase 4 — Security hardening (batch 4)
**Goal:** everything needed for an independent review.
**Items:** R3.1 (remaining), R3.2 (remaining), R3.3, R3.4.
**Files touched:** `src/agm/agent_keys.py`, `src/agm/api.py`, `src/agm/trust.py`, `src/agm/guard.py`, `tests/` (isolation matrix), `docs/acceptance/security_privacy_review_checklist.md`, new threat model under `docs/acceptance/`
**Done when:** expired keys fail; rate limits and safe errors tested; audit log never records memory text; isolation matrix runs in CI; threat model written with owners.
**Status:** In progress on `batch4/security-hardening-current`. D-074 implements metadata-only memory/handoff API audit with strict allowlists and atomic mutation/audit transactions; tests are pending exact-head CI. R3.3 wrong-scope and selected cross-tenant/project tests are added, and memory delete/supersede now enforce project scope. D-075 implements an additive nullable project migration for handoff packets, records project in new source events and filters resume/readback by tenant+project. Legacy packets remain NULL and inaccessible; no unsafe default-project backfill. New cross-project/legacy tests are pending exact-head CI. R3.1 credential expiry/rotation/store remains blocked on a detailed design. R3.4 threat model is builder-prepared only. Audit retention and R3.5 independent review remain open; G2 stays closed.

### Gate G2 — independent review (R3.5, external)
Remote binding stays off until a reviewer other than the builder signs the checklist. Not a build phase.

### Phase 5 — Remote deploy and host acceptance (batch 5) → v0.9
**Goal:** two real hosts sharing one workspace over HTTPS.
**Items:** R3.6, R4.
**Files touched:** `docs/cloud-deployment.md`, new deployment files, checked-in OpenAPI file plus CI drift check, `examples/chatgpt_actions.md`, `docs/acceptance/third_party_host_validation.md`, `src/agm/api.py` (bind guard change only after G2)
**Done when:** backup and restore tested; key rotation drill done; host validation marked PASS, FAIL or NOT RUN for two real hosts.
**Status:** Not started

### Phase 6 — Release (batch 6) → v1.0
**Goal:** installable, documented, gated.
**Items:** R7.
**Files touched:** `pyproject.toml`, Docker image files, `CHANGELOG.md`, `README.md`, `docs/` (trim to README, QUICKSTART, architecture, decisions, acceptance)
**Done when:** the four release gates in `ROADMAP.md` section 8 are each PASS, FAIL or WAIVED with a named risk owner.
**Status:** Not started

### Phase 7 — Optional extensions only if demanded
MCP is implemented under D-069 as an optional STDIO wrapper over `AgmClient`; it is no longer pending Batch 7 work. Independent-host acceptance is tracked separately and remains NOT VERIFIED. Remaining R6 options are teams and roles, PostgreSQL, and any further web UI scope. They remain deferred until their triggers in `ROADMAP.md` are met.

## Claude review checklist (per batch)

1. Matches frozen contracts; every "done when" line has a test that fails without the change.
2. Benchmarks: tuned set and held-out set kept separate; before/after numbers present and reproducible from the commands given.
3. No leaks added (forbidden-value leak count is zero on every family).
4. Parameterised SQL, no secrets or memory text in logs, loopback guard intact.
5. No scope creep, no unexplained new dependency, direct-library and REST behaviour still agree.
6. Windows and Linux both green; the xfail count has not grown without a decision entry.
7. Docs (`STATE.md`, `status.md`, `readme.md`, component guides) say only what was actually run, and a changed file list is reflected in `components/`.


Prompts for each batch: `PROMPTS.md`. Standing rules for any builder: `../AGENTS.md`. Process details: `workflow.md`. Component guides: `components/README.md`.

---
**Next:** Return to [`context.md`](../context.md) before starting a new task.
