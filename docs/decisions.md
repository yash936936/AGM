## D-075 — Enforce project isolation for handoff packets with a fail-closed migration — 2026-12-30

**Decision:** Add a nullable `project` column to `packets` and an index on `(tenant, project, id)`. The migration must be additive and idempotent for existing SQLite files. New `handoff_save` source events record the caller's project, and replay materializes it into the packet row. Both handoff resume and readback must filter by packet ID, tenant and project in the core store.

Legacy packet rows and historical `handoff_save` events without a project remain `NULL`. Do not infer or backfill their project from the current key, the default project, or other mutable configuration. Such packets remain stored but are inaccessible through resume/readback; callers must recreate the handoff in their current project if they still need it. This is the fail-closed policy.

**Why:** The old packet schema and source event stored tenant but not project, so a caller in another project of the same tenant could resume or read back a guessed packet ID. The project predicate cannot be added safely without a schema migration. A nullable field preserves legacy data without assigning it an unverified owner.

**Limits:** This changes availability of legacy handoff packets: they are preserved on disk but no project can access them after migration. No REST route, request/response schema, or MCP tool schema changes. Event replay must preserve project identity for new packets and keep old packets inaccessible. No credential, transport or remote-binding behavior changes. G2 remains closed.

**Affects:** `src/agm/db.py`, `src/agm/store.py`, handoff and REST isolation tests, architecture/security documentation. No new dependency.

---

## D-074 — Audit memory and handoff API operations with metadata only — 2026-12-30

**Decision:** Extend the existing append-only, tenant/project-scoped `agm_admin_audit` stream with authorized memory and handoff API operations that reach their handler, including explicit no-op or missing-target outcomes. Record only a fixed action name, server-generated memory/packet ID (or the literal `collection` for collection reads), actor writer ID, tenant/project, timestamp, and a strict allowlist of non-content metadata: operation status, result count, abstention flag, removed count, and readback pass flag. Do not record queries, entity/attribute names, memory text or values, task state, readback content, prompt context, request bodies, endpoint URLs, credentials, or exception payloads. Keep the existing admin-scoped `GET /v1/admin/audit` route and response contract.

For memory mutations, wrap the core operation and audit append in one outer SQLite transaction; the core store's existing mutation savepoints must remain nested within it. After the outer commit, hard-delete and writer-revocation paths must retain their existing WAL checkpoint behavior. If the audit append fails, roll back the mutation and return the existing generic server error. For read operations, append the audit row before returning data; an audit append failure must fail the request rather than silently return unaudited data. The audit table remains append-only and tenant/project scoped.

**Why:** Connection administration already has a metadata-only audit stream (D-067/D-068), but memory and handoff access was not represented there. A narrow allowlist makes access traceable without copying sensitive memory content into a second store.

**Limits:** This is API-operation audit, not a complete OS/process audit or an independent security review. The existing table has no retention policy; retention and storage-growth controls remain open operator requirements. This does not add a route, change response schemas, or authorize remote exposure. G2 remains closed and the service remains loopback-only.

**Affects:** `src/agm/api.py`, `src/agm/hub_state.py`, REST audit tests, architecture/security documentation. No new dependency.

---
## D-073 — Retain STDIO and gate remote MCP behind OAuth 2.1 and G2 — 2026-12-30

**Decision:** Owner approves the MCP transport direction: STDIO remains the default and compatibility transport for local hosts. Streamable HTTP is the only planned optional remote transport. OAuth 2.1 is the preferred authentication design for Streamable HTTP; a static bearer/API-key fallback is not approved by this decision. All five existing tools continue to delegate through AgmClient and the REST authorization path. Transport selection and endpoint settings must be transport-neutral, with STDIO as the default. Non-loopback binding remains denied until the independent G2 security/privacy review passes and the owner separately approves a production deployment.

**Why:** Keep the working local integration stable while defining one standards-based remote path without introducing a second policy or storage implementation. The current SDK contract and key registry do not yet support the proposed HTTP and credential lifecycle safely.

**Limits:** This approves the architecture direction and transport-neutral configuration only. It does not approve an OAuth issuer/provider, token schema or issuer, token lifecycle API, new REST routes, Streamable HTTP listener, static bearer mode, dashboard credential manager, or remote deployment. Those require a detailed follow-up design and verification. The current implementation remains STDIO-only; selecting Streamable HTTP must fail closed. G2 remains closed. D-070's read-only browser boundary remains binding. No dependency range is changed.

**Affects:** `src/agm/mcp_config.py`, `src/agm/mcp_server.py`, MCP acceptance documentation and future transport/authentication work. Existing STDIO tools, scopes, REST contracts and loopback-only service boundary remain unchanged.

---
## D-072 — Keep an expanded deterministic synthetic regression corpus separate from G1 — 2026-12-30

**Decision:** Add a deterministic, generated 64-case JSONL regression corpus with eight cases each for cross-session recall, relevance, abstention, correction/stale suppression, deletion, writer revocation, expiry/pinned retention, and tenant/project isolation. Keep the generator and frozen output in the repository. Run it through the existing paired flat/graph runner and fixture-only keyword, BM25, hash-vector and whole-log comparators. Reports remain aggregate-only by default.

**Why:** The existing ten-case suite is useful as a smoke test but provides little coverage across repeated entities, lifecycle operations and isolation boundaries. A deterministic fixture gives CI a larger repeatable regression workload without using private conversation histories.

**Limits:** All cases are invented synthetic fixtures. This corpus is not a held-out set, does not establish real-world retrieval quality, does not support H1–H7, and cannot close G1. Comparator implementations remain fixture-level and do not represent production SQLite FTS or semantic embeddings. The generator's labels and fixed patterns must not be tuned to imply generalization.

**Affects:** `scripts/build_synthetic_eval_cases.py`, `examples/benchmark_acceptance.synthetic.v2.jsonl`, synthetic evaluation tests and benchmark documentation. No production retrieval, REST/MCP contract, dependencies, authorization, or network boundary changes.

---

## D-071 — Make writer revocation restore fact history and honor independent confirmation — 2026-12-30

**Decision:** Revoking a writer removes that writer's unconfirmed materialized memories and derived dependents. If the revoked writer's active single-valued fact replaced a prior value, restore the nearest surviving predecessor. Preserve a node when an independent writer of equal or higher trust explicitly corroborated that exact node with active evidence; preserve its derived dependents too. A corroboration already withdrawn by a prior revocation is not active evidence. Persist the preserve/restore IDs in the revocation event so replay has the same outcome.

**Why:** Revocation must withdraw one writer's contribution without erasing an independently confirmed fact or leaving a superseded predecessor hidden after its replacement is revoked.

**Limits:** Original source events remain in the audit log. Corroboration withdrawal remains separate: revoking the corroborating writer withdraws that evidence. No REST route or model schema changes. URL user-info passwords are redacted by the core guard; malformed `valid_from` timestamps are rejected by core writes and supersedes.

**Affects:** `src/agm/store.py`, `src/agm/guard.py`, trust/store regression tests and acceptance documentation. G2 remains closed.

---

## D-070 — Add a local MCP host guide to the dashboard — 2026-12-30

**Decision:** Add a read-only MCP setup page to the dashboard. It documents the existing D-069 STDIO adapter, host configuration, five tools and acceptance boundaries. It must not start local processes, store API keys, proxy MCP traffic or claim host acceptance.

**Why:** The dashboard is a browser application and may be deployed as a static site. It cannot safely launch a local STDIO server. A local host guide provides useful setup without adding a second control or credential path.

**Affects:** `ui/src/McpPanel.tsx`, navigation, styles, UI tests and MCP component documentation. REST/MCP contracts, storage, scopes and loopback restrictions remain unchanged.

---

## D-069 — Re-add MCP as a thin wrapper over REST (supersedes D-042) — 2026-12-28

**Decision:** Owner overrides D-042. Add `src/agm/mcp_server.py` (stdio) and `agm serve-mcp`, behind the optional `mcp` extra. It calls only `AgmClient`; storage, scopes, trust and guard stay in the REST server. Tools: `memory_recall`, `memory_remember`, `memory_history`, `handoff_save`, `handoff_resume`. No delete tool and no supersede tool.

**Why:** Agents get native tool calls without a second core adapter, which was D-042's cost. Corrections go through the write path because `supersede` currently skips the trust-gap check.

**Limits:** stdio only, loopback REST by default. Not yet accepted in a real MCP host. REST and library contracts are unchanged.

**Affects:** `mcp_server.py`, `cli.py`, `pyproject.toml`, `tests/test_mcp_server.py`, docs.

---

## D-068 — Sanitize connection labels and make audited deletion atomic — 2026-12-28

**Decision:** Run connection names through the core `sanitize_value` guard before storage or audit metadata. Wrap the scoped connection delete, its audit append and commit in one rollback-on-error transaction.

**Why:** User-controlled labels are persisted and exposed in admin audit views, so credential-like text must be redacted before either copy is written. A failed audit append must never leave a pending deletion that a later SQLite operation could commit without its event.

**Limits:** This applies the existing secret-redaction rules; it does not expand the audit stream to every admin action or define retention. The regression tests exercise the library directly. G2 remains closed.

**Affects:** `src/agm/hub_state.py`, `tests/test_hub_state.py`.

---

## D-067 — Harden the local REST API and audit connection administration — 2026-12-28

**Decision:** Apply an in-process fixed-window limit of 120 requests per client address per 60 seconds to all routes except public `/healthz`. Add no-store, nosniff, frame-denial, no-referrer, restrictive Permissions-Policy and same-origin opener headers to API responses; send HSTS only when the ASGI request itself is HTTPS. Append tenant/project-scoped audit rows for connection create, test and delete actions. Expose the audit stream only through an admin-scoped route. Add a weekly and PR-triggered `pip-audit` workflow for installed runtime and development dependencies.

**Why:** The local API lacked basic request throttling, browser response protections and an operator-readable record of connection administration. Dependency vulnerability checks were manual and not scheduled.

**Limits:** The limiter is process-local and is not shared across workers or restarts. The CLI defaults to 120 requests per 60 seconds and permits an explicit `AGM_API_RATE_LIMIT_REQUESTS` override; the synthetic REST benchmark sets a high cap in its isolated subprocess so it measures endpoint capacity rather than throttling. It is a local prototype safeguard, not a substitute for a reverse proxy/WAF or remote deployment design. Health remains public and rate-limit exempt. SQLite triggers reject updates and deletes of audit rows; audit rows omit endpoints and credentials, cover connection actions rather than every admin action, and have no retention policy yet. HSTS is never inferred from forwarded headers. The dependency scan covers the installed default/dev environment, not the optional sentence-transformer evaluation extra. G2 remains closed.

**Affects:** `src/agm/api.py`, `src/agm/cli.py`, `src/agm/hub_state.py`, `eval/rest_concurrent_benchmark.py`, REST and hub-state tests, `ui/package.json` (Vitest/jsdom security updates), `.github/workflows/security-audit.yml`, API documentation.

---

## D-064 — Use an accessible mobile menu and page-specific titles — 2026-12-28

**Decision:** At mobile widths, replace the fixed icon rail with an accessible menu button that reveals the existing navigation and closes after selection. Make the AGM mark a button to return to Overview, expose the navigation with an accessible name and expanded state, and set the document title to the current page name followed by AGM.

**Why:** The compact icon rail hid page labels and did not provide a discoverable menu. A page-specific title improves orientation in browser tabs and assistive technology.

**Limits:** Keep the same routes and server-side authorization. The menu is presentation only; it does not hide or grant admin scopes. Do not add browser persistence, cookies, analytics or remote navigation.

**Affects:** ui/src/App.tsx, ui/src/xai-theme.css and ui/e2e/dashboard.spec.ts.

---

## D-063 — Apply restrictive response headers to the static dashboard — 2026-12-28

**Decision:** Configure the static dashboard host to send CSP, X-Content-Type-Options, X-Frame-Options, Referrer-Policy, Permissions-Policy, Cross-Origin-Opener-Policy and HSTS. Restrict scripts and resources to the dashboard origin; allow API connections only to same-origin or loopback HTTP hosts. Keep HSTS on the hosted HTTPS frontend only. Disable production source maps explicitly in Vite.

**Why:** The dashboard handles an API key in page memory and displays private memory data. Browser policy should reduce script injection, framing, referrer leakage and accidental access to device capabilities.

**Limits:** The Vercel configuration is effective only if the project root is ui/ and the deployment uses this file. It does not add CORS, make the loopback API public, add HTTPS to the local API or replace API authentication. Production response headers and CSP compatibility remain unverified until a deployment is inspected.

**Affects:** ui/vercel.json, static dashboard deployment and security acceptance records.

---

---

## D-062 — Reduce dashboard decoration and motion — 2026-12-28

**Decision:** Keep the dashboard focused on its working memory product. Remove decorative hero artwork, static status tiles, duplicate quick links and nonessential icons from the default surface. Retain the real navigation and live API connection controls. Use short hover feedback only and honor prefers-reduced-motion.

**Why:** Static metrics and decorative cards made the Overview look like a generic dashboard and repeated information already available in the actual feature pages. The requested design is a single clear product surface, not simulated system telemetry.

**Limits:** Do not remove working routes, API calls, status/error feedback or accessibility labels. This is a presentation change; it does not claim that all views have passed responsive browser validation. No continuous animation or telemetry is added.

**Affects:** ui/src/xai-theme.css, Overview presentation and UI browser validation.

---

---

## D-061 — Keep xAI theme overlays tokenized and responsive offsets aligned — 2026-12-27

**Decision:** Define translucent white overlay variants in the design specification and exported CSS token sheet. Theme surfaces, outlines and focus states must reference those tokens instead of hard-coded alpha colors. At tablet widths from 761px through 1100px, the fixed sidebar width and main-content left offset must remain equal; keep a browser regression assertion at 768px.

**Why:** Hard-coded alpha colors bypass the design token source of truth, and the 248px theme sidebar overlaid content whose base responsive offset was 215px.

**Limits:** Visual-only. This does not change dashboard information architecture, API behavior, memory policy, credential handling, or loopback-only boundaries.

**Affects:** `DESIGN.md`, `ui/src/design-tokens.css`, `ui/src/xai-theme.css`, `ui/e2e/dashboard.spec.ts`.

---

---

## D-060 — Prevent dashboard writes from silently replacing an existing fact — 2026-12-27

**Decision:** Before enabling a new fact write, the dashboard must have loaded the current entity history. If a non-contested, current fact exists for the same canonical entity and attribute with a different value, block the direct write and require the operator to select the existing record, use the dedicated supersede operation, and enter a reason. Keep the backend API and event model unchanged.

**Why:** The core write route can automatically supersede a single-valued fact using a generic reason. That bypasses D-057's requirement for an operator-provided correction reason when the dashboard is used to replace an existing value.

**Limits:** This is a dashboard workflow guard, not a replacement for server-side scopes, tenant checks, sanitization, event-first persistence or replay. The UI must fail closed when current entity history has not loaded. Existing direct API callers retain the documented backend semantics.

**Affects:** `ui/src/MemoryEditor.tsx`, `ui/src/MemoryEditor.test.tsx` and the UI guide.

---

## D-059 — Add scope-first indexes and restrict alias reads to eligible retrieval entities — 2026-12-27

**Decision:** Add SQLite indexes for tenant/project/status/event retrieval, scoped entity/attribute and fact/writer lookups, tenant/type event scans, reverse entity-alias lookup, and directional typed-edge traversal. During retrieval feature extraction and entity mention resolution, load aliases only for entity IDs present in the already tenant/project/lifecycle-filtered candidate rows.

**Why:** The previous retrieval path loaded every alias belonging to a tenant twice per request, even when the current project/candidate set contained only a small subset of those entities. The schema also lacked composite indexes matching several repeated scope-first predicates. These changes reduce unrelated alias reads and give SQLite indexes aligned with existing filters without changing ranking or candidate eligibility.

**Limits:** Indexes are rebuildable derived-view structures created by the existing schema bootstrap; the event log remains authoritative. No ANN dependency or new vector store is introduced. Index write/storage overhead and query-plan benefit still require measurement at the prescribed 10k/100k/1M scales. Exact vector search remains unchanged. No retention, consolidation, scoring or public-contract behavior changes are authorized by this decision.

**Affects:** `src/agm/db.py`, `src/agm/retrieve.py`, retrieval tests and component documentation.

---

## D-058 — Adopt the xAI-inspired visual system for the AGM dashboard — 2026-12-27

**Decision:** Restyle the existing React dashboard using the xAI design system retrieved from GetDesign. Store the reference as repository-root `DESIGN.md`, export CSS variables to `ui/src/design-tokens.css`, and apply them through a dedicated `ui/src/xai-theme.css` imported after the existing dashboard stylesheet. Use a near-black canvas, white and muted body text, restrained accent colors, Geist Mono/system-monospace uppercase labels, hairline borders, flat charcoal cards, 8 px card/input corners and pill-shaped controls.

**Why:** The current dashboard uses a purple/blue SaaS visual language that does not match the requested xAI reference. A separate theme layer preserves the existing layout and behavior while making the visual change easy to review or revert.

**Limits:** This is a visual-only change. Preserve existing navigation, product copy, API calls, React state, identity clearing, loopback-only key handling, accessibility labels and backend contracts. Universal Sans and Geist Mono are not bundled; use Inter and the system monospace stack as documented substitutes. No remote font loading, new dependency, API route, persistence, telemetry, CORS or remote binding is added.

**Affects:** `DESIGN.md`, `AGENTS.md`, `ui/src/design-tokens.css`, `ui/src/xai-theme.css`, `ui/src/main.tsx`, dashboard UI documentation and status.

---

---

## D-057 — Expose existing memory lifecycle routes in the dashboard — 2026-12-27

**Decision:** The Memory Explorer may call the existing authenticated POST /v1/memory, POST /v1/memory/{id}/supersede, and DELETE /v1/memory/{id} routes for explicit fact write, correction and hard deletion. Keep API keys in memory only. Let the server enforce memory:write, memory:delete, tenant ownership, core sanitization, event-first persistence and replay semantics. Require a reason typed by the operator for superseding and explicit browser confirmation before hard deletion.

**Why:** The backend already implements these lifecycle operations and scopes. The dashboard previously exposed history but did not provide a direct UI for the supported write/correct/delete workflows.

**Limits:** The history response omits status, so the UI must never infer that a fact is active from valid_to alone. It may offer correction only for current-entity fact records with no contested_with link and no valid_to. It must hide stale-entity actions and bind the replacement to the selected row's entity. Draft write attributes and correction attributes must remain separate, and correction reasons must start blank. This decision adds no REST route, model/schema, scope, backend policy, automatic mutation, or proposal executor. POST /v1/active/review remains advisory; an eligible proposal is not authorization. No handoff packet-list route exists, so the UI must not imply that it can browse all historical packets.

**Affects:** ui/src/api.ts, ui/src/App.tsx, ui/src/MemoryEditor.tsx, UI tests and docs/components/ui.md.

---

## D-056 — Clear dashboard-private state when the local API identity changes — 2026-12-27

**Decision:** Treat the configured loopback API URL and in-memory API key as the dashboard data identity. When either changes, immediately clear all displayed tenant-scoped retrieval/history data and remount API-backed modules so their local state is discarded. Ignore responses started under an earlier identity or superseded by a newer request. Provide an explicit clear-key/sign-out action. Keep API keys in component memory only. Label `/healthz` as API reachability, never as credential authentication. Add a top-level React error boundary whose fallback does not log or display retrieved memory content.

**Why:** A browser can retain already-rendered tenant A data after the operator changes the key to tenant B, even when the backend correctly scopes every request. Older asynchronous responses can also finish after a newer request and overwrite current results. The public health route cannot validate credentials.

**Limits:** This is client-side privacy hygiene, not a substitute for server-side tenant isolation or authentication. It does not add persistence, remote access, CORS, API routes, mutation authority, telemetry or dependencies. The UI remains loopback-only. Protected requests remain the only way to discover whether a key has the required scope.

**Affects:** `ui/src/App.tsx`, `ui/src/main.tsx`, `ui/src/ErrorBoundary.tsx`, UI tests and UI documentation.

---

## D-055 — Add automated UI component and browser tests

**Decision:** Add Vitest with jsdom and React Testing Library for component/API-client tests, plus Playwright with Chromium for browser-level navigation and responsive-layout checks. Run the frontend build, component tests and browser tests in the UI GitHub Actions job. Keep browser tests on mocked REST responses; they must not require real user data, credentials or a live AGM service.

**Why:** The dashboard now has multiple interactive REST-backed modules. Type-checking and a production build do not verify request payloads, advisory-only policy presentation, navigation or mobile overflow.

**Limits:** Tests must preserve the existing REST contracts and local-only API boundary. Do not add real credentials, persistent browser storage, CORS changes, remote binding or a live backend dependency. Browser tests prove the frontend against mocked responses only, not real-host acceptance.

**Affects:** `ui/package.json`, UI test/config files, `.github/workflows/tests.yml`, and UI status documentation. No Python runtime dependency or backend API change.

---

## D-054 — Start a separate React dashboard before the remaining roadmap UI trigger

**Decision:** Build the AGM operator UI as a standalone React + TypeScript application under `ui/`, using Vite for development and static production builds. The frontend calls the existing authenticated REST API and does not access SQLite directly or duplicate core memory policy. The first slice includes the navigation shell, local API health/connection panel and a real retrieval playground. API keys remain in in-memory component state and are not persisted by the UI. Built assets are not mounted by FastAPI in this decision.

**Why:** The owner has reprioritized the UI to precede further roadmap implementation. A separate frontend keeps the Python memory core and frozen REST contracts independent, supports a faster UI iteration loop, and makes the eventual deployment choice explicit.

**Limits:** This is a local prototype UI, not a production-ready administration console. The dashboard must not imply that placeholder modules are implemented. The health endpoint is public and does not authenticate a key; only protected API requests verify scopes. Development proxy is loopback-only. No remote binding, CORS expansion, static serving, browser persistence, telemetry or new backend endpoint is authorized here.

**Dependencies:** React, React DOM, Vite, TypeScript and the Vite React plugin are isolated to `ui/package.json`; no Python runtime dependency is added.

**Affects:** `ui/`, `docs/components/ui.md`, `docs/components/README.md`, `docs/STATE.md`, `docs/status.md`, `docs/BUILD-PLAN.md`.

---

## D-053 — Use a longer duration window for the Windows REST benchmark smoke test — 2026-11-19

**Decision:** Increase the duration-mode REST benchmark test window from 0.5 seconds to 2.0 seconds. Keep the separate test that simulates an RSS probe slower than the original window and asserts that request workers still progress.

**Why:** CI run #641 failed only on Windows Python 3.13 because the 0.5-second window completed with zero successful requests. The other five jobs passed and run #642 later passed. This is a test stability issue, not a measured service regression.

**Limits:** The change is not accepted until the exact Batch 1 CI head passes on Windows Python 3.13 and the complete matrix. The benchmark remains synthetic and loopback-only.

**Affects:** `tests/test_rest_concurrent_benchmark.py`, `docs/debug.md`, and CI status records.

## D-052 — Require exact entity and answer-slot evidence for scoped retrieval — 2026-11-19

**Decision:** When a query names an entity, flat and graph candidate pools are scoped to exact canonical names/aliases using hyphen-aware boundaries. For explicit attribute questions about a named entity, retrieval abstains if that entity has no eligible fact for the requested attribute. For relation questions, graph retrieval may pass the answer-slot evidence gate only when an eligible reached entity has the requested attribute, respecting an explicitly requested hop depth. Expand the answer-slot phrase map to common owner and on-call paraphrases.

**Why:** The v3 benchmark exposed sibling-entity leakage, missed owner paraphrases and an abstention gate that rejected low-lexical-similarity relation answers before graph expansion could provide structured evidence. A named entity and matching structured answer slot are stronger evidence than generic token overlap; a sibling or an unrelated anchor attribute is not.

**Limits:** This decision does not add general-purpose NER. Unknown arbitrary names without a known structured identifier still depend on the retrieval evidence threshold. All changes require the Batch 1 before/after benchmark, no-leak tests and exact-head CI before acceptance.

**Affects:** `src/agm/retrieve.py`, `src/agm/store.py`, retrieval tests and the v3 evaluation runner. No public API or schema change.

## D-051 — Archive superseded synthetic benchmark snapshots and test Python 3.14 in CI — 2026-11-19

**Decision:** Move the initial v3 synthetic benchmark JSON snapshots and their post-D-046/D-047 snapshots into `docs/benchmarks/history/`; keep the current benchmark interpretation in `docs/benchmarks/r2_labelled_v3.md`. Extend the repository CI Python matrix to 3.14 on both Ubuntu and Windows. Add local-only patch, diff, backup, report and real-history paths to `.gitignore`.

**Why:** The root benchmark folder should contain current benchmark protocols and reports, while superseded raw snapshots remain available for audit. Python 3.14 is already used in the recorded local report and needs the same automated coverage as supported CI versions.

**Limits:** The 3.14 matrix change is implemented but not verified until all eight matrix jobs pass on the exact PR head. The real-history directory remains ignored because user histories must stay local.

**Affects:** `.gitignore`, `.github/workflows/tests.yml`, `docs/benchmarks/`, and repository status documentation.

## D-050 — Documentation convention: source-of-truth table, STATE.md, components/ — 2026-11-17

**Decision:** `context.md` is a short router with a source-of-truth table and reading order. Current state lives in `docs/STATE.md` (rewritten in place); `docs/status.md` becomes an append-only dated log. Component guides live in `docs/components/`. `docs/readme.md` states verified capabilities by evidence level (implemented, tests, real evidence, accepted). `docs/phases.md` is historical; the current plan is `ROADMAP.md` plus `BUILD-PLAN.md` (renamed from `BUILD_PLAN.md`, which D-049 mentions). Debug findings go to `docs/debug.md` (`DBG-0NN`).

**Why:** one home per fact; a cold-start agent reads a fixed path; the supervisor and builder prompts reference stable names; the same layout is used in other projects.

**Not adopted:** an event-log file and generated failure ledger with CI drift checks. `debug.md` and `decisions.md` cover repeated failures at this size; revisit if the same defect recurs across batches.

**Affects:** `context.md`, `AGENTS.md`, `docs/workflow.md`, `docs/BUILD-PLAN.md`, `docs/PROMPTS.md`, `docs/STATE.md`, `docs/status.md`, `docs/readme.md`, `docs/components/`.

## D-049 — Batch process and builder prompts live in docs/ — 2026-11-06

**Decision:** Remaining work to v1.0 is delivered in batches (`docs/BUILD_PLAN.md`, the original filename used when D-049 was recorded; renamed to `docs/BUILD-PLAN.md` by D-050). Prompts for the builder are in `docs/PROMPTS.md`; the `prompts/` folder named in D-0xx (AGENTS.md entry) was never committed and is not used. Standing rules stay only in `AGENTS.md`.

**Why:** one place per fact; the old builder prompt in `workflow.md` still referred to phases and MCP stdio, which no longer exist.

**Affects:** `docs/workflow.md`, `context.md`, `docs/BUILD_PLAN.md` (renamed to `docs/BUILD-PLAN.md` by D-050), `docs/PROMPTS.md`.

## D-048 — Graph retrieval follows outgoing relations regardless of query wording — 2026-11-05

**Decision:** In graph retrieval, when the query anchors on an entity (named in the query, or hinted), the facts of entities reachable through that entity's **outgoing** `relates` edges (up to the hop limit) are always added to the candidates, under the same tenant/project/time/trust/contested filters. Previously this happened only if the query contained one of `dependent`, `dependency`, `dependencies`, `downstream`, `reachable`. Wording now affects ranking only: answer-slot facts (`attribute` matching the query's attribute intent, for example `owner`) of entities reached this way rank immediately after the anchored entity's own matching fact, and before unrelated hits.

**Why:** The v3 benchmark and a frozen held-out check (`eval/relation_heldout.py`) showed relation-following depended on wording: "depends on", "relies on", "calls", "built on" scored 0.000-0.093 hit@5, while trigger wording scored 0.667-1.000. The keyword list is not a defensible interface.

**Evidence (synthetic, hash embedder, frozen criteria met):** plain 1-hop and 2-hop hit@5 0.000/0.027 → 1.000/1.000 without a hint (0.093/0.080 → 1.000/1.000 with a hint); trigger-word results unchanged (≤ 0.013 lower); non-relational control question still returns the entity's own answer first (top-1 1.000).

**Known limits:** (1) For relational questions without trigger words the linked entity's answer is in the top-k but not first (the system cannot tell "owner of X" from "owner of what X depends on" without understanding language); results carry `entity` and `via` so the caller can tell. (2) The answer-slot ranking still depends on attribute wording (`owner/owns/owned`); "who is in charge of…" gets no answer-slot priority (roadmap R2.6f). (3) Retrieval still abstains on low lexical similarity before expansion runs (R2.6c); one 2-hop wording is a strict expected-failure test for that.

**Affects:** `retrieve.py` (`graph_retrieve`), `tests/test_relation_wording.py`, `eval/relation_heldout.py`, docs.

## D-047 — An entity hint scopes graph seeds; expansion may reach linked entities — 2026-11-04

**Decision:** In graph retrieval (`expand=True`), `entity=` restricts the **seed** candidates to that entity, but graph neighbours are drawn from the full eligible set under the same tenant, project, time (`as_of`), trust (`high_stakes`), superseded and contested (D-046) filters. Linked entities' facts can therefore appear in the result with `via="expand"`. Flat retrieval (`expand=False`) is unchanged: `entity=` stays a hard filter on the result.

**Why:** The v3 benchmark showed multi-hop accuracy of 0.000 whenever a hint was supplied, because the hint removed every other entity from the row universe before expansion ran, so the graph could not follow its own edges. Agents and `agm mem retrieve --entity` naturally pass the entity they are asking about.

**Safety properties kept:** seeds from other entities never appear (an unrelated entity is not returned); other tenants and projects are never reachable; contested candidates and superseded rows stay withheld unless their flags are set; an unknown hinted entity still abstains.

**Trade-off accepted:** with `expand=True`, a hinted query may return facts about entities other than the hinted one. Callers that need a strict single-entity result should use `expand=False`.

**Affects:** `retrieve.py` (`graph_retrieve`), `tests/test_entity_hint_expansion.py`, `docs/code_logic.md`, QUICKSTART.

## D-046 — Contested candidates are withheld by default in every retrieval mode; the current fact carries the flag — 2026-11-03

**Decision:** `retrieve` (flat and graph), `/v1/memory/retrieve`, `/v1/active/context`, `agm mem retrieve` and `agm active context` take `include_contested` (default **false**). By default a `contested` candidate is not returned; the *current* fact it conflicts with is returned with `contested_with` set to the candidate's id, so an unresolved conflict is still visible. With `include_contested=true` both sides are returned, each flagged, in both modes.

**Why:** The labelled v3 benchmark (`docs/benchmarks/r2_labelled_v3.md`) showed flat retrieval silently omitted contested candidates (status filter `active`) while graph retrieval returned them (status filter `active, contested`), contradicting each other and the docs. A contested candidate is, by construction, a claim that did *not* win: either the writer's tier is two or more levels below the current fact (a possibly poisoned or unreliable claim) or its `base_version` was stale. Showing such content to an agent by default invites it to act on a rejected claim; the flag on the winner keeps the conflict visible without that.

**Supersedes in part:** `docs/code_logic.md` rule 3 ("both returned with a warning") and the acceptance test that asserted both items were returned; SPEC_v5 §"Return ... contested flags" and the PRD scenario ("shows as contested") are still met by the flag and by the write result's `contested` status. Opt-in preserves the old behaviour for hosts that want it (for example a conflict-resolution UI).

**Trade-off accepted:** an agent that never passes `include_contested` will not see the rejected candidate's text, only that a conflict exists. Hosts that must review conflicts need the flag.

**Affects:** `retrieve.py`, `store.py`, `active_memory.py`, `active_memory_turn.py`, `api.py`, `client.py`, `cli_client.py`, `tests/test_contested.py`, `tests/test_client.py`.

## D-045 — Key hardening, delete semantics, request limits — 2026-11-02

**Decisions:**
1. **Hashed keys at rest.** Key files store `api_key_hash` (`sha256:<hex>`); `bootstrap-owner` and `connect` print the key once and never store it. Plaintext `api_key` records still load (legacy). `agm hash-keys` converts a file irreversibly. SHA-256 is adequate because keys are 48 random bytes; a slow password hash is unnecessary. **Supersedes** the earlier rule that the CLI never prints the owner key: with hashing, printing once is the only way to hand it over (terminal scrollback is the accepted exposure).
2. **Hot reload.** `serve-api` uses `ReloadingKeyRegistry`: new keys work and removed keys stop working on the next request, without restart. Missing file fails closed (nothing authenticates); a malformed file keeps the last good keys and logs a warning.
3. **`DELETE /v1/memory/{id}` returns 404** when nothing was deleted (was 200 with `deleted: false`), matching the other memory routes. Retried deletes after a lost response now see 404. `/v1/connections/{id}` is unchanged.
4. **Request limits.** Bodies over 1,000,000 bytes get 413; chunked uploads without Content-Length get 411.

**Still open (roadmap R3):** rate limits, expiring keys, audit trail, TLS, tenancy review. The loopback bind guard is unchanged.

## D-044 — Read-only active-memory REST routes — 2026-11-02

**Decision:** Add `POST /v1/active/context` (bounded, conflict-aware context pack; scope `memory:read`) and `POST /v1/active/review` (pure policy check of proposed operations; scope `memory:read`). **Narrows D-037:** the *executor* (`execute_authorized_memory_proposal`) stays library-only and is not exposed over REST.

**Why:** Executing a proposal requires host-verified authorization and user confirmation, which a REST caller (the agent itself) can fabricate, so REST cannot enforce it. Context assembly and policy evaluation are side-effect free and safe to expose. `review` is advisory for cooperating agents, not a security boundary: an agent can still call `/v1/memory` directly, so all real protection stays in scopes, guard and trust tiers.

**Affects:** `api.py`, `client.py`, `cli_client.py` (`agm active context|review`), `docs/active_memory.md`, architecture map.

## D-043 — Add client, `agm mem|handoff|connect` CLI commands (roadmap R1) — 2026-11-02

**Decision:** Add `agm.client.AgmClient` (standard library only), `agm.agent_keys.add_agent_key`, and the CLI commands `agm mem write|retrieve|history|supersede|delete`, `agm handoff save|resume|readback`, `agm connect`. They call the existing REST routes; no route, model or store change. CLI output is JSON, or compact text with `retrieve --brief`.

**Why:** After MCP removal (D-042), shell-capable agents (Claude Code, Codex) and Python agents need a zero-dependency way to reach the REST API. `connect` issues least-privilege agent keys (never `admin` or `*`) in the owner's tenant/project so agents do not share the owner key.

**Safety properties:** the client never follows redirects, refuses plain http to non-loopback hosts, and hides the key in `repr`; the guard and quarantine still run in the core. `connect` validates the whole key file before an atomic replace. Keys are printed once to the terminal and live in the key file; hashing at rest is R3.1.

**Not included (needs its own decision):** REST routes for the library-only active-memory executor (D-037); R1.4 therefore stays open.

**Affects:** `client.py`, `agent_keys.py`, `cli_client.py`, `cli.py`, `__init__.py` (version 0.7.0), `tests/test_client.py`, docs. No new dependency.

## D-042 — Remove MCP adapter; REST + library are the only integration surfaces — 2026-11-02

**Status:** Superseded by D-069.

**Decision:** Delete `src/agm/mcp_server.py`, the `serve-mcp` CLI command, `runtime_identity_from_env`, the `mcp` dependency, MCP tests/examples and the MCP CI step. REST (`api.py`) and the Python library are the supported surfaces. Agents that cannot call HTTP directly use the REST client / CLI wrappers on the roadmap.

**Why:** Speed. One adapter halves the contract and test surface and removes an SDK pin (D-015) and an env-var identity path that was unsuitable for remote use anyway. Supersedes D-004 (two adapters), D-015 (FastMCP pin) and the MCP halves of D-014, D-021 and the architecture parity table. The old code is recoverable from tag `archive/pre-cleanup-main`.

**Cost accepted:** Claude Code / Claude Desktop / Codex lose native tool-call integration until a thin client or an optional MCP shim is re-added (see `docs/ROADMAP.md`, R1 and R6).

**Affects:** `cli.py`, `config.py`, `pyproject.toml` (version 0.6.0), CI, docs. Frozen REST paths and the library API are unchanged. Also removed with this cleanup: Phase-8 LLM-agent harness and its optional `openai`/`gemini` extras, one-shot migration/packaging scripts, generated artifacts, and historical phase reports (all preserved in the tag).

## D-041 — Validate correction target before proposal eligibility

**Decision:** A correction proposal is ineligible unless it includes an exact target memory ID, matching the executor's `MemoryStore.supersede()` requirement. Reject it during policy review, before the host asks for confirmation or calls execution.

**Why:** Proposal eligibility should guarantee that the executor's required target fields exist. Otherwise an incomplete correction could be presented for confirmation and fail only after execution is attempted.

**Affects:** `src/agm/active_memory_policy.py` and `tests/test_active_memory_policy.py`; no store schema, REST contract, or dependency change.

---

## D-040 — M2 repository CI is not external release acceptance

**Decision:** Treat the M2 implementation as repository-CI-verified but NOT ACCEPTED until the acceptance review and required external evidence are complete. A green six-job CI matrix verifies repository tests and smoke clients only; it does not stand in for a held-out consented real-history evaluation, independent security/privacy review, or a real third-party host run.

**Why:** The reference host is an integration harness, not an authentication system or independently maintained host. The proposal executor is intentionally library-only under D-037, so REST smoke results must not be presented as executor surface parity.

**Affects:** M2 reports and release status only; no runtime behavior or frozen API contracts change.

---

## D-039 — Require executor-compatible targets during proposal policy review

**Decision:** History proposals must include an explicit entity; delete proposals must include an exact target memory ID. Entity-only deletion is rejected at policy review rather than being marked eligible and failing later in the executor.

**Why:** The executor's history path requires an entity and its delete path calls the hard-delete API with one exact ID. Policy eligibility must guarantee these required fields before the host reaches confirmation or execution.

**Affects:** `src/agm/active_memory_policy.py` and `tests/test_active_memory_policy.py`. No store schema, REST contract, or dependency change.

---

## D-038 — Add a reference host harness without claiming external-host closure

**Decision:** Add an additive Python reference-host harness that resolves an opaque authenticated-session handle to a trusted principal, derives the scoped `Ctx` and permissions from that principal, reviews proposals against the current user message, and requires a host confirmation verifier for mutations before invoking the library-only executor.

**Why:** The active-memory executor needs a concrete integration example that tests the host-owned identity and confirmation boundary without silently changing frozen REST contracts.

**Limits:** This is a harness, not production authentication. The resolver and confirmation verifier must be backed by the actual host's trusted session and UI/workflow state. The harness opens no network listener, uses no new dependency, and does not close the real third-party-host gate until an actual host is tested and reviewed.

**Affects:** `src/agm/reference_host.py`, `tests/test_reference_host.py`, and `REPORT_M2_REFERENCE_HOST.md`. No schema or adapter contract change.

---

## D-037 — Keep proposal executor library-only; adapters retain frozen contracts

**Decision:** Treat `execute_authorized_memory_proposal()` as an additive Python library API for M2. Do not silently route REST or MCP mutation tools through proposal review or change their request/response contracts. REST remain direct authenticated adapters over the existing scoped `MemoryStore` operations. Integrators using the new proposal lifecycle must call the executor with trusted host authorization, the real scoped `Ctx`, and explicit mutation confirmation.

**Why:** The active-turn seam has a current-message evidence/policy contract that existing REST calls do not receive. Retrofitting that contract into the existing adapters would change their semantics and require an explicit contract and compatibility review. A library-only boundary is safer than implying parity that is not implemented.

**Verification boundary:** Shared `MemoryStore` operations have adapter smoke coverage, but the new proposal-policy/confirmation flow is not exposed through REST and therefore does not have behavioral parity across those surfaces. Any future adapter integration requires a new numbered decision, request schemas, authentication-to-context mapping, explicit confirmation semantics, and cross-surface acceptance tests.

**Affects:** M2 implementation report and status. No code behavior, REST route, MCP tool name, schema, dependency, or persisted data change.

---

## D-036 — Explicitly authorized active-memory proposal execution

**Decision:** Extend the additive active-turn library seam with an explicit executor for write, correction, history, and delete proposals. The executor re-evaluates the current-message policy, checks action-specific scopes, requires a host authorization signal, requires confirmation for mutations, and delegates to existing tenant-scoped MemoryStore methods.

**Why:** Proposal review alone does not connect the lifecycle to an execution path. Keeping the executor explicit preserves the boundary between proposal eligibility and host authorization.

**Limits:** The authorization flag and scope set are trusted inputs from the host, not authentication by themselves. Callers must derive them from the actual authenticated identity and pass the matching scoped Ctx. REST contracts are unchanged; parity of this new library executor with adapter execution paths must be tested or intentionally documented. Current-head tests and CI remain pending.

**Affects:** src/agm/active_memory_turn.py, active-turn tests and M2 report. No new dependency or persisted schema change.

---

## D-035 — Keep active-turn orchestration read-only until host authorization

**Decision:** Add a small Python orchestration seam that combines pre-answer context preparation with during/after-turn proposal review, but does not execute writes, corrections, or deletion. Eligible proposals remain subject to host authorization and existing scoped core/API methods.

**Why:** Active memory needs a clear before/during/after-turn integration point without granting model-generated proposals direct mutation authority or changing frozen REST contracts.

**Affects:** New `src/agm/active_memory_turn.py` and focused tests. No new dependency, no schema change, and no public REST path or MCP tool-name change. This is an additive Python library API.

**Limits:** It does not call an LLM, persist proposals, or provide independent authorization. External release gates remain open.

---

## D-034 — Strict connection scope and diagnostic timeout validation — 2026-10-25

**Decision:** A missing (`None`) connection scope argument defaults to the least-privilege `memory:read` scope. An explicitly supplied empty list, non-list, or list containing non-string members is invalid; accepted scopes must be a non-empty subset of `memory:read`, `memory:write`, and `memory:delete`. Diagnostic timeouts must be finite positive numbers; booleans are rejected despite Python's boolean/integer relationship.

**Why:** Explicit invalid permission input must not silently grant a default scope, and timeout errors should fail at the helper boundary with a predictable validation exception.

**Affects:** `src/agm/hub_state.py`, `tests/test_hub_state.py`. No dependency or public route changes.

---

## D-032 — Frozen synthetic acceptance suite, repeatability, and lexical baseline — 2026-10-25

**Decision:** Keep a 10-case labelled synthetic JSONL suite for repeatable development checks across recall, relevance, abstention, temporal correction, deletion, revocation, expiry, and tenant isolation. Add an opt-in full-run repetition count to expose run-to-run load variance. Add a transparent casefolded token-overlap lexical baseline, available in the paired report and standalone CLI.

**Limits:** The lexical baseline simulates the lifecycle operations declared by each fixture and is not AGM's SQLite FTS implementation. Synthetic benchmark outputs do not establish real-history quality, production capacity, or H1–H7 evidence. RSS may remain unavailable on unsupported platforms and must be reported as unavailable, not zero. No new dependencies or frozen API changes.

**Affects:** `eval/benchmark_runner.py`, `eval/keyword_baseline.py`, `examples/benchmark_acceptance.synthetic.jsonl`, benchmark tests and docs.

## D-031 — Paired retrieval benchmark runner and privacy-minimized reports — 2026-10-25

**Decision:** Add a paired runner for flat (`expand=False`) and graph (`expand=True`) retrieval over the existing JSONL evaluation schema. Each mode uses a separate temporary database per case; mode order alternates by case. Report retrieval/end-to-end latency percentiles, expected-value recall, pass rate, abstention accuracy, forbidden-value leakage, cases/second and maximum SQLite file size. Default output omits case IDs and memory content.

**Why:** The lifecycle evaluator enforces correctness thresholds but did not provide a paired flat-vs-graph latency comparison.

**Limits:** Wall-clock results depend on the environment. This does not measure process RSS, concurrent-load throughput or an independent keyword baseline, and does not supply real user histories or independent security review. No new dependencies or frozen API changes.

**Affects:** `eval/benchmark_runner.py`, `scripts/evaluate_real_history.py`, `tests/test_benchmark_runner.py`, `docs/core_benchmarking.md`.

## D-030 — Add local hub read views and snapshot export
**Decision:** Add a dependency-free `agm.local_hub` module for a tenant/project-filtered event timeline that excludes raw payloads, deterministic read-only graph snapshots, and guarded Obsidian Markdown export. Snapshot exports are copies and are not automatically deleted when the source memory is deleted. Quarantined nodes are excluded from Obsidian export; exported user text/value/attribute fields pass through the existing core secret redactor.
**Why:** M1 needs local inspection and export surfaces without introducing a new web framework or changing frozen REST contracts.
**Limits:** These helpers receive an already-authenticated `Ctx`. They do not implement owner bootstrap/login, session lifecycle, connection registration or live connectivity checks; those remain separate M1 requirements. A snapshot is not authoritative state.
**Affects:** `src/agm/local_hub.py`, `tests/test_local_hub.py`, M0/M1 review notes. No new dependencies or frozen contract changes.

## D-029 — Retention sweep is atomic and scrubs aged revoked source payloads
**Decision:** Implement `MemoryStore.expire_before` as one outer SQLite mutation transaction using the existing `_atomic_mutation(checkpoint=True)` wrapper. Nested `delete()` calls run under savepoints, so a failed item purge rolls back the whole sweep. Select due materialized nodes from the requested tenant/project by source event `created_at`; purge older event IDs first; skip pinned items by default. After visible nodes are purged, scrub aged content-bearing source events from the same tenant/project that no longer have a materialized node (for example, source payloads retained by a prior writer revocation). Keep the compact revoke/delete events as non-content audit records. `include_pinned=True` explicitly opts pinned items into the sweep.
**Why:** A per-item retention sweep could leave a partial purge after failure; source payloads from revoked writers would otherwise remain outside the materialized node set and never be considered by retention. An atomic sweep gives predictable replay behavior and applies the retention cutoff to those no-longer-searchable payloads too.
**Affects:** `src/agm/store.py`, `src/agm/models.py`, `src/agm/__init__.py`, retention/replay tests and lifecycle docs. No additional dependency, REST path, MCP tool, or CLI command.

## D-028 — Add explicit tenant/project-scoped retention purge
**Decision:** Add `MemoryStore.expire_before(ctx, cutoff, *, include_pinned=False)` returning `ExpiryResult`. Select eligible memories by source event `created_at`, not `valid_from`; scope the sweep to the caller's tenant and project; skip pinned memories unless explicitly included. Use hard-delete semantics rather than writer revocation.
**Why:** The M1 lifecycle definition calls for a real expiry/retention operation. The existing decay lifecycle only reports candidates and does not mutate stored data.
**Affects:** `src/agm/models.py`, `src/agm/store.py`, `src/agm/__init__.py`, lifecycle tests and docs. No REST/CLI API or new dependency.


# Decisions — AGM prototype

> Append-only. Newest entries at top. Never edit or delete past entries — if a decision is reversed, log a new entry that supersedes it and reference the old ID.

## D-027 — Add optional Gemini provider for Phase 8 agent QA — 2026-10-24
**Decision:** Keep offline as the default provider. Add a lazily imported `gemini` provider to the Phase 8 agent demo using the official `google-genai` SDK, `GEMINI_API_KEY`, and optional `GEMINI_MODEL` (default `gemini-3.8-flash`). Preserve the existing OpenAI provider. Keep provider SDKs as optional extras rather than hard dependencies, record response/model/token/safety metadata when available, and never log API keys.
**Safety and test-data constraint:** Gemini Free Tier usage may be used to improve Google products; live-provider validation must use the synthetic Phase 8 database unless data-use approval is confirmed for another dataset. Do not compare provider latency or answer quality from a single query; pair flat/graph modes with identical prompt, corpus and model, and retain JSONL traces.
**Why:** Phase 8 has validated retrieval/diagnostics offline but has not yet tested a real model consuming the evidence. A second provider allows a lower-friction live test when an eligible free-tier key is available without binding AGM to one vendor.
**Affects:** `examples/phase8_agent_demo.py`, `pyproject.toml`, `tests/test_phase8_gemini.py`, README and Phase 8 diagnostic docs. Retrieval ranking, D-024's thresholds and benchmark generator are unchanged.

## D-026 — Phase 8 temporal/entity ranking, corpus matrix, and Memory Doctor — 2026-10-24
**Decision:** Improve query intent handling only when the query supplies a grounded entity or answer-slot clue: (1) entity-summary queries prioritize current facts belonging to the explicitly named entity so the top-k set preserves per-entity coverage; (2) explicit entity+attribute queries prioritize the matching fact (e.g., `Who owns billing-api?` → `billing-api.owner`); and (3) temporal queries with `as_of` may bypass the lexical similarity abstention gate only if the existing time-filtered eligible catalogue contains the exact named entity and requested attribute. Preserve the D-024 threshold of 0.25, bootstrap method, generator/fact histories, and verdict rule. The raw score remains the score; intent priority is an ordering feature and must be logged/documented rather than described as calibrated probability.
**Evaluation matrix fixed before interpretation:** sizes 12, 25, and 50 entities; `sparse` context = 0 free-text episodes/entity, `balanced` = 1, `dense` = 4; seeds 0, 1, 2; `k=8`; `hash-256-v1`; flat and graph modes; the shared 0.25 abstention threshold. Report each family and overall with stale-error, abstention correctness, p50/p95, item count, expansion count, ingest time, and per-query evidence/score trace. This matrix is exploratory and does not replace D-024's 200-entity / 2,000-episode / five-seed three-mode protocol.
**Memory Doctor:** Add read-only integrity checks for SQLite, FTS/embedding coverage, orphan records/edges, duplicate active entity-attribute facts, alias collisions, temporal interval overlap, and quarantined items. Per-retrieval JSONL traces record query hashes by default, route, returned IDs/ranks/scores, valid-time, trust, abstention reasons, SQL statement counts/normalized templates, latency and exceptions. Content snippets are opt-in via `--include-content` and pass through the existing guard redactor. The optional agent demo supports offline retrieval verification and explicitly selected OpenAI Responses API or Gemini API providers. Provider SDKs are optional extras and loaded lazily; credentials come from environment variables, are never logged, and model IDs/response IDs/token usage/finish or block status are logged where available. Gemini defaults to `gemini-3.8-flash`, with `GEMINI_MODEL` able to override it. Do not send real sensitive memory to a free-tier provider without reviewing that provider's data-use terms.
**Success criteria:** no temporal golden answer mismatch on the defined sample probes; entity-summary recall at least 90% on the matrix; all generated unanswerable cases abstain correctly in both modes; no stale-error regressions; report latency by size/context rather than making cross-machine claims. External/live-model integration and Windows revalidation remain separate gates.
**Why:** Phase 7 fixed multi-hop alignment and broad abstention, but Phase 7 still showed entity-centric and temporal errors. A repeatable sample corpus, structured query diagnostics, and a size/context matrix let the next fix be inspected instead of inferred from one headline score.
**Affects:** `src/agm/retrieve.py`, new `src/agm/diagnostics.py`, `src/agm/cli.py`, Phase 8 corpus/ingester/agent/benchmark/tests/docs. D-021 through D-025 remain unchanged; D-007 caveat remains active.

## D-025 — Phase 7 evaluation-validity and retrieval diagnostics — 2026-10-23
**Pre-registered corrections and targets:** Preserve D-024's 0.25 threshold, bootstrap method, baseline modes, graph verdict rule, and generated facts/relation chains. Correct only the identified evaluation ambiguity: multi-hop questions must state the generated hop distance, and graph mode should use its supported depth of two for the `multi_hop` family while keeping the default depth of one for other families. Exact catalogue-backed numeric-ID namespaces must reject a near-miss or missing ID before fuzzy retrieval; no similarity threshold is changed. For directed downstream questions, anchor expansion to the explicitly named entity, follow only relation edges supported by eligible relation facts, and prioritize requested-attribute results reached at the requested path depth. Batch graph corroboration lookups only if equivalence tests show that their semantics match the existing row helper.
**Success criteria set before the full rerun:** (1) graph answers at least 90% of the seeded multi-hop cases, with a unit test proving exact path-depth alignment; (2) all three modes correctly abstain on every generated unknown numeric service ID; (3) graph median latency improves by at least 50% relative to the saved Phase 6 Windows result (1,370 ms) and graph p95 is below 1,000 ms on the same configuration. Report the actual outcome even if any criterion misses. These are diagnostic acceptance targets, not a replacement for D-024's `PROMISING` decision rule.
**Why:** Inspection showed that multi-hop queries did not name the one- versus two-edge gold distance, graph retrieval used one hop by default, relation seeds could be chosen from a preceding service, and the top-50 global seed pool reintroduced unrelated candidates. Unknown `svc-012`/future `svc-N` queries shared high-overlap terms (`runtime`, `owner`, `svc`) with existing records, so the rank score was not a reliable abstention signal. Profiling found repeated corroboration SQL to dominate query time.
**Affects:** `src/agm/store.py`, `src/agm/retrieve.py`, `src/agm/trust.py`, `eval/synthetic_v2.py`, retrieval/evaluation tests, Phase 7 report and results. D-021 through D-024 remain unchanged.

## D-024 — Phase 6 evaluation v2 and pre-declared decision rule — 2026-10-23
**Decision:** Add a seeded offline evaluation with six question families (`single_fact`, `stale`, `entity_centric`, `multi_hop`, `temporal`, `unanswerable`) and three modes over the same seeded store and embedder: `flat`, `flat_filter`, and `graph`. Use the same `k` and one common evaluation abstention rule for all modes: abstain in the harness if no result is returned or the top returned score is below 0.25; report the store's own abstain flag separately. Report accuracy@k (entity-centric recall of the gold set), stale-error rate, abstention correctness, p50/p95 latency, mean returned items and mean expanded count, aggregated over seeds with a deterministic 1,000-resample bootstrap 95% confidence interval.
**Pre-declared decision rule (must not change after results exist):** Smoke-test rule (not evidence for H1–H7, see D-007): on a question family, graph is `PROMISING` only if its mean accuracy exceeds BOTH `flat` and `flat_filter` by at least 5 percentage points, the bootstrap CI of each graph-minus-baseline accuracy difference excludes zero, AND its stale-error rate is not worse. Report `NOT SHOWN` otherwise and `FLAT BETTER` when either baseline has higher mean accuracy. If graph does not meet this on `multi_hop` and `stale`, record exactly: `graph not shown to help in this smoke test`. Report every outcome, including where flat wins. Never tune the generator after seeing results to make graph win.
**Why:** The 4-scenario Phase 5 smoke test saturated at 100% accuracy for flat and graph and mixed expansion with different abstention behavior. Evaluation v2 gives the baseline a metadata-filter comparison and a broader set of deterministic stress cases while preserving `eval/stale_facts.py` for compatibility.
**Affects:** `eval/synthetic_v2.py`, `tests/test_eval_v2.py`, `eval/results/`, README, Phase 6 report. `sentence-transformers` is an optional lazy import used only by eval, never a hard dependency.

## D-023 — Standing builder guidelines and an expanded review checklist — 2026-10-23
**Decision:** `AGENTS.md` (root) holds the standing rules for any builder agent (ChatGPT, Codex, Claude Code); `prompts/builder_system_prompt.md` is the general prompt to paste once into a ChatGPT project or custom GPT; `prompts/phase_brief_template.md` is the template for each phase brief. The supervisor review checklist in `docs/workflow.md` now includes direct-library parity, surface parity, on-disk delete checks and a mandatory run of both smoke clients.
**Why:** The guard drifted into the adapters unnoticed for three phases because no checklist item compared the library surface with REST. Standing rules in the repo mean each new builder session starts from the same invariants instead of relying on a pasted prompt.
**Affects:** `AGENTS.md`, `prompts/`, `docs/workflow.md`, `context.md`.

## D-022 — Flush the WAL after delete and revoke; enable secure_delete — 2026-10-23
**Decision:** `delete` and `revoke_writer` run `PRAGMA wal_checkpoint(TRUNCATE)` after committing, and every connection sets `PRAGMA secure_delete = ON`. Revocation still preserves source event payloads for audit (README, D-017); only `delete` purges content.
**Why:** A mutation test showed deleted text stayed readable in the `-wal` file until a checkpoint, so a long-running server could keep it on disk indefinitely. `secure_delete` is defence in depth: the test suite does not prove it is required, the checkpoint is what the tests depend on.
**Affects:** `db.py`, `store.py`, `tests/test_delete_ondisk.py`.

## D-021 — The guard runs inside MemoryStore, not only at the adapters — 2026-10-23
**Decision:** `MemoryStore.write` and `MemoryStore.supersede` always call `inspect_write_item` (redact, then quarantine if instruction-like) before any event is appended or text embedded. `supersede` also redacts its `reason`, and `handoff_save` redacts every string in `TaskState` and the `session_id`. `guarded_write` remains as a thin wrapper that calls `store.write`. `write_quarantined` re-sanitizes its input. REST no longer contain safety logic. This supersedes the placement chosen in D-014 (boundary guard); the behaviour of D-014 is unchanged for REST callers.
**Why:** Direct library calls bypassed the guard. A key-shaped string written through the library was stored unredacted in `events` and `nodes`. The architecture's write path places redaction in the core. The supersede `reason` and handoff task state were unguarded on every surface.
**Affects:** `guard.py`, `store.py`, `api.py`, `mcp_server.py`, `tests/test_guard_core.py`.

## D-020 — Phase 5 evaluation is a synthetic smoke test — 2026-10-23
**Decision:** `eval/stale_facts.py` runs hand-authored corrected-fact, entity-owner, related-database, and unanswerable scenarios against `retrieve(expand=False)` and `retrieve(expand=True)`. Accuracy means an expected answer appears in returned items; stale-fact error means the old value appears for the corrected-fact scenario; abstention rate is abstained scenarios divided by all scenarios.
**Why:** A small offline evaluation makes the main paths and reporting executable before a labelled, preregistered benchmark exists. D-007 remains in force: these results are not evidence for or against H1–H7.
**Affects:** `eval/stale_facts.py`, Phase 5, README.

## D-019 — Lazy decay weight and dry-run lifecycle threshold — 2026-10-23
**Decision:** Compute graph-rank decay lazily from idle time, retrieval count, incoming `derived_from` citations and independent corroborations. Idle weight is `1 / (1 + idle_days / 365)`; bounded bonuses are added for usage, citations and up to two independent corroborations, and the result is clipped to `[0,1]`. Pinned items receive `1.0`. `agm lifecycle --dry-run` lists active, unpinned items below default threshold `0.30` but never changes state.
**Why:** This introduces an inspectable lifecycle signal without silently archiving user memory. All coefficients and the threshold are provisional and must not be treated as calibrated.
**Affects:** `src/agm/trust.py`, `src/agm/retrieve.py`, `src/agm/cli.py`, lifecycle tests.


## D-018 — Corroborate non-fact items by exact independent text — 2026-10-23
**Decision:** For items without an entity/attribute/value fact key (episodes and some procedures), high-stakes probation can be lifted when a different writer independently stores the exact same text in the same tenant and project. Fact items continue to corroborate by the canonical entity/attribute/value tuple or a matching corroboration event.
**Why:** Episodes and procedures do not always have a fact tuple, so otherwise low-trust entries could never leave probation. Exact text is intentionally conservative and does not try to infer semantic equivalence.
**Affects:** `trust.py`, Phase 4 probation tests, contract addendum.

## D-017 — Make handoff and revocation replayable — 2026-10-23
**Decision:** `handoff_save` appends a `handoff_save` event before materializing the packet. `revoke_writer` appends a rollback marker containing the affected node IDs and corroboration event IDs, then removes those items and dependent `derived_from` descendants from views. Original write payloads remain in the event log for audit; unlike `delete`, revocation is not a content-scrubbing operation.
**Why:** replay must reconstruct packet state and keep revoked content out of searchable views. Retaining source events preserves the audit trail, but means a revoke is not equivalent to hard deletion.
**Affects:** `events.py`, `store.py`, `trust.py`, `handoff.py`, replay and trust tests.

## D-016 — Add an explicit high-stakes gate and usable handoff result — 2026-10-23
**Decision:** Add the optional `high_stakes=False` argument to `MemoryStore.retrieve`, and pass it through REST. In high-stakes mode, `trusted_agent` and `untrusted` memories are probationary until at least one different writer independently confirms the same active fact. Extend `ResumeResult` with `context`, `readback_prompt`, `target_model`, `token_budget`, and `estimated_tokens`. Estimate context tokens as `ceil(characters / 4)` and cap the returned context at four characters per budget token.
**Why:** the previous retrieval contract had no way to request the Phase 4 probation rule, and `ResumeResult(goal, packet_id)` could not return the assembled context needed to continue work. Existing default retrieval and the flat-baseline toggle remain unchanged.
**Affects:** the frozen contract addendum, `models.py`, `store.py`, `retrieve.py`, `trust.py`, `api.py`, `mcp_server.py`, handoff tests.

## D-015 — Pin Phase 3 to the official FastMCP 1.x API — 2026-10-23
**Decision:** Phase 3 declares `mcp>=1.26,<2` and uses `mcp.server.fastmcp.FastMCP` for the nine contract-defined tools.
**Why:** The frozen Phase 3 brief explicitly names FastMCP. The official SDK's 2.x line renamed that server API, so pinning the maintained 1.x line avoids an unreviewed breaking API shift while preserving a standards-based MCP server/client interface.
**Affects:** `pyproject.toml`, `src/agm/mcp_server.py`, MCP integration tests.

## D-014 — Guard inputs at the REST boundary — 2026-10-23
**Decision:** REST writes pass through the same guard before the event append. Recognized secret patterns are replaced with `[REDACTED]`; instruction-like writes are recorded with `status="quarantined"` and are excluded from default retrieval and history responses. Services bind to loopback only.
**Why:** Redaction after persistence is too late because the raw value would remain in the event log or embedding input. Local-only exposure is the safe prototype default until a separate review approves remote deployment.
**Affects:** `config.py`, `guard.py`, `api.py`, `mcp_server.py`, `store.py`, interface tests.

## D-013 — Provisional 10-year age-factor scale — 2026-10-23
**Decision:** Until calibration data exists, `age_factor = 1 / (1 + age_days / 3650)`; ranking recency uses the same scale.
**Why:** D-008 names `age_factor` but does not define its function. This transparent, monotonic scale lets the Phase 2 pipeline run without claiming calibrated confidence.
**Affects:** `src/agm/trust.py`, Phase 2 and Phase 5 evaluation.

## D-012 — Abstention uses absolute evidence similarity — 2026-10-23
**Decision:** The 0.25 sufficiency gate checks absolute evidence relevance (query-token overlap plus cosine similarity), and widens once before abstaining. The D-008 composite rank remains the ordering score.
**Why:** The composite rank includes trust, confidence, recency and decay floors. Applying 0.25 to the composite alone can allow irrelevant queries to pass simply because a memory has a strong trust tier. This operational interpretation is provisional and must be tested in Phase 5.
**Affects:** `src/agm/retrieve.py`, `tests/test_retrieve.py`.

## D-011 — Persist resolved entity identity in event payloads — 2026-10-23
**Decision:** New add, supersede and contested event payloads record the resolved canonical entity plus the resolved IDs/canonical names of relation targets.
**Why:** A source event can be scrubbed during hard deletion. A later event written through an alias still needs to replay against the same canonical entity and graph target, even after the alias-declaring event has been scrubbed.
**Affects:** `src/agm/store.py`, replay tests. Public Pydantic contracts and SQLite schema remain unchanged.

## D-010 — Hard delete scrubs the original event payload — 2026-10-22
**Decision:** `delete` removes the node and all derived data, replaces the originating event's payload with `{"scrubbed": true}`, and appends a content-free delete event. Replay skips scrubbed events.
**Why:** Draft v5 says the log is append-only but also that hard deletion removes content everywhere (P13). Content left in the log would defeat deletion. Cost: the log is no longer strictly immutable for deleted items; rollback cannot restore them.
**Affects:** `events.py`, `store.py`, replay tests.

## D-009 — Phase 1 includes packaging and a minimal CLI entry point — 2026-10-22
**Decision:** Phase 1 adds `pyproject.toml`, `__main__.py`, `cli.py` (`agm demo`, `agm rebuild`) and `scripts/pack.py`. Phase 3 extends `cli.py` with `serve-api` and `serve-mcp`.
**Why:** The builder must hand back a runnable, zippable project and the user needs a one-command smoke test. Dependencies stay pydantic and numpy only until Phase 3.
**Affects:** Phase 1, architecture file tree.

## D-008 — Confidence and ranking weights are uncalibrated placeholders — 2026-10-22
**Decision:** confidence = extraction_conf × tier_weight × (1 + 0.15 × min(independent_corroborations, 3)) × age_factor, clipped to [0,1]. Rank = 0.55 sim + 0.15 conf + 0.10 trust + 0.10 recency + 0.10 decay_weight. Abstain below 0.25 after one widening. All proposed, none calibrated.
**Why:** Draft v5 D3 and D7 are open and need labelled data. Placeholders let the pipeline run. Never report these scores as calibrated.
**Affects:** `trust.py`, `retrieve.py`, Phase 2 and Phase 5 evaluation.

## D-007 — Prototype results are not evidence for H1–H7 — 2026-10-22
**Decision:** The Phase 5 eval is a smoke test. No hypothesis is called supported or refuted from it.
**Why:** Draft v5 requires thresholds, tolerances and baselines fixed before measurement. The prototype has a weak embedder, synthetic data written by us, and no pre-registration. Speed is the priority now; rigor comes with the real step 0.
**Affects:** Phase 5, public README wording.

## D-006 — Keep the flat baseline as a runtime toggle — 2026-10-22
**Decision:** `retrieve(expand=False)` is exactly the seed step and stays in the product.
**Why:** Draft v5 says expansion must beat the flat step or be removed, and the kill criterion depends on being able to compare. Cheap to keep, costly to retrofit.
**Affects:** `retrieve.py`, evaluation.

## D-005 — Supervisor/builder protocol with frozen contracts — 2026-10-22
**Decision:** Claude writes docs, contracts and phase briefs and reviews code. A ChatGPT model writes code one phase at a time. Contracts in `architecture.md` are frozen; changes need a decision entry.
**Why:** Two different models drift apart without a shared spec. Contract-first keeps review mechanical.
**Affects:** workflow, all phases.

## D-004 — One core, two adapters (REST) — 2026-10-22
**Decision:** All logic in `MemoryStore`; `api.py` and `mcp_server.py` only authenticate and translate.
**Why:** REST covers local agents and ChatGPT Actions; MCP covers Claude Code, Codex and Desktop. One core means one set of tests.
**Affects:** architecture, Phase 3.

## D-003 — Default HashEmbedder, pluggable real embedder — 2026-10-22
**Decision:** Ship a dependency-free hashing embedder; allow sentence-transformers via an extra.
**Why:** Works offline without a model download. Cost: weak semantic matching, so keyword retrieval remains important. Evaluation must record the embedder used.
**Affects:** `embed.py`, evaluation.

## D-002 — Calling agent is the extractor — 2026-10-22
**Decision:** Clients send structured facts (entity, attribute, value, text, optional span). The server runs no LLM.
**Why:** Removes an API key and cost from the critical path. Cost: this skips Draft v5 extraction risk P2, so the prototype does not test it.
**Affects:** `WriteItem`, `appflow.md`.

## D-001 — Python and SQLite — 2026-10-22
**Decision:** Python 3.11+, single SQLite file with FTS5, brute-force cosine on numpy.
**Why:** Fastest path for the user's stack, zero services to run, enough for thousands of items. Revisit if Phase 5 shows latency trouble.
**Affects:** whole project.

---
**Next:** Return to [`context.md`](../context.md) before starting a new task — it routes you to the right file for what you are about to do.
## D-033 — Preserve pinned content in retention orphan scrubbing — 2026-10-25

**Decision:** The default `expire_before(..., include_pinned=False)` policy applies to content-bearing source events that no longer have materialized nodes as well as visible nodes. When an orphan source event records `item.pin == true`, retain its payload under the default policy even if the writer was revoked. Scrub it only when the caller explicitly opts into `include_pinned=True`.

**Why:** Writer revocation removes materialized nodes while retaining source events for audit. The retention scrub path must not accidentally bypass the pinned-memory policy merely because the node is no longer present.

**Affects:** `src/agm/store.py`, retention regression tests and lifecycle documentation. No new dependency or public API change.
