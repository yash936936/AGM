# State — AGM prototype

Last updated 2026-12-28. Entry point: context.md.

## Where we are

AGM remains a v0.7.x local-only prototype. Main includes PR #70, #71, #72 and #73. PR #71 merged as e56100a; PR #72 as 221f2d9; PR #73 as 4b41bac. Vercel hosts only the static UI and cannot reach the loopback-only API.

## Dashboard

- PR #74 is open. It reduces Overview to one AGM memory subject, the real local API connection form and its live reachability result. Existing routes, responsive navigation and local-first privacy copy remain.
- Codex's P1 finding on hard-coded Overview typography/spacing is fixed in commit b5b9c5a: the Overview now uses exported --text-*, --leading-*, --font-weight-* and --spacing-* tokens. Its review thread is resolved.
- Exact-head run #1083 passed ui-build, component tests, responsive Chromium tests and all eight Ubuntu/Windows Python 3.11–3.14 jobs on the previous head. The token correction is a new commit; its exact-head CI is pending and must pass before merge.
- Vercel check failed because the account reached its deployment build-rate limit. No successful deployment or production response-header inspection is claimed.
- Static UI response headers and CSP are configured in ui/vercel.json; they apply only if the Vercel project root is ui/. Vite production source maps are explicitly disabled.

## Retrieval optimization

PR #73 merged as 4b41bac:
- Scope-first SQLite indexes cover tenant/project/status, fact/attribute, event, alias and typed-edge access.
- Alias reads are restricted to eligible tenant/project candidate entity IDs and batched for SQLite bind-variable limits.
- D-059 and DBG-015/016 record the rationale and cross-tenant alias regression.
- Exact-head run #1077 passed the retrieval benchmark, all eight Ubuntu/Windows Python jobs and ui-build.
- Synthetic diagnostics: graph p50 34.70 → 23.91 ms (no-hint) and 25.07 → 14.32 ms (hint); pooled strict pass 0.773 → 0.953 (no-hint) and 1.000 → 0.961 (hint); unanswerable correctness 0.507 (no-hint) and 1.000 (hint); unflagged leaks 0%. These are synthetic results only, not real-history acceptance or proof of a general accuracy gain.
- Query-plan selection, index write/storage overhead and 10k/100k/1M scale profiles remain unmeasured. ANN is deferred until scale evidence justifies it.

## Security review

- Business data/admin routes use API-key scope dependencies; /healthz is intentionally public. Tenant/project scoping, parameterized SQL, core redaction/quarantine and loopback-only connection validation are present in source. Connection probes disable proxy use.
- API rate limiting and API response security headers are not implemented. Static UI headers do not secure the API.
- API keys are held in React memory, not localStorage, sessionStorage or cookies. The key registry supports SHA-256 hashes; legacy plaintext records remain accepted for migration.
- Tenant isolation is application-level, not native SQLite RLS. Admin revocation is event-logged; connection administration does not yet have a complete audit trail.
- Password/MFA/JWT/reset, uploads/storage buckets, webhooks, payments, CAPTCHA and public forms do not exist in this local dashboard.
- Dependency vulnerability audit, production header inspection and independent security review remain unverified. G2 stays closed.

## Acceptance gates

- Batch 1 retrieval acceptance remains NOT ACCEPTED. Paired benchmark evidence and the unanswerable-correctness threshold remain open.
- G1 / real-history evaluation is blocked until the owner freezes 20–40 de-identified, consented cases locally under private eval/real/. Raw histories must not be committed or uploaded.
- G2 remains closed pending threat-model/data-flow review and independent security/privacy reviewer sign-off. Remote binding remains refused.
- No real-host, penetration-test or full WCAG acceptance is claimed.

## Next

Wait for exact-head CI on the token correction, then merge PR #74 only if all required jobs pass. Continue executable API security work in separate reviewed loops; keep G1/G2 and deployment limits explicit.
# State — AGM prototype

Last updated 2026-12-28. Entry point: context.md.

## Where we are

AGM remains a v0.7.x local-only prototype. Main includes PR #70, #71, #72 and #73. PR #71 merged as e56100a; PR #72 as 221f2d9; PR #73 as 4b41bac. Vercel hosts only the static UI and cannot reach the loopback-only API.

## Dashboard

- PR #74 is open to reduce the Overview to one subject and the local API connection. The current main still contains the decorative hero, static status tiles and duplicate quick links until #74 merges.
- The xAI-inspired token/theme layer, accessible mobile menu, clickable Overview mark, page-specific titles, favicon, meta description, noindex metadata, dynamic copyright year and reduced-motion support are merged.
- Exact-head run #1074 passed the frontend build, component tests, all three Chromium browser tests and all eight Ubuntu/Windows Python jobs. The three 320px navigation routes and no-horizontal-overflow checks passed.
- Vercel check failed because the account reached its deployment build-rate limit. No successful deployment or production response-header inspection is claimed.
- Static UI response headers and CSP are configured in ui/vercel.json; they apply only if the Vercel project root is ui/. Vite production source maps are explicitly disabled.

## Retrieval optimization

PR #73 branch retrieval/latency-accuracy-persistence has been rebased onto the post-UI main commit and its changes re-applied:
- RET-A1: scope-first SQLite indexes for tenant/project/status, fact/attribute, event, alias and typed-edge access.
- RET-A2: restrict alias reads to eligible tenant/project candidate entity IDs and batch IDs to stay within SQLite bind-variable limits.
- D-059 and DBG-015/016 record the rationale and cross-tenant alias regression.
- Exact-head run #1077 passed the retrieval benchmark, all eight Ubuntu/Windows Python jobs and ui-build before PR #73 merged as 4b41bac.
- Synthetic diagnostic: graph p50 was 34.70 → 23.91 ms (no-hint) and 25.07 → 14.32 ms (hint). Pooled strict pass was 0.773 → 0.953 (no-hint) and 1.000 → 0.961 (hint). Unanswerable correctness was 0.507 (no-hint) and 1.000 (hint); unflagged leaks were 0%. These are synthetic corpus results only, not real-history acceptance or proof of a general accuracy gain.
- Query-plan selection, index write/storage overhead and 10k/100k/1M scale profiles remain unmeasured.
- Exact vector retrieval still scans eligible embeddings. ANN is deferred until 10k/100k/1M scale profiles justify it.

## Security review

- Business data/admin routes use API-key scope dependencies; /healthz is intentionally public.
- Tenant/project scoping, parameterized SQL, core redaction/quarantine and loopback-only connection validation are present in source. Connection probes disable proxy use.
- API rate limiting and API response security headers are not implemented. Static UI headers do not secure the API.
- API keys are held in React memory, not server-side; localStorage, sessionStorage and cookies are not used. The key registry supports SHA-256 hashes; legacy plaintext records remain accepted for migration.
- RLS is application-level tenant scoping, not native SQLite RLS. Admin revocation is event-logged; connection administration does not yet have a complete audit trail.
- Password/MFA/JWT/reset, uploads/storage buckets, webhooks, payments, CAPTCHA and public forms do not exist in this local dashboard.
- Dependency vulnerability audit, production header inspection and independent Claude/security review remain unverified. G2 stays closed.

## Acceptance gates

- Batch 1 retrieval acceptance remains NOT ACCEPTED. Paired benchmark evidence and the unanswerable-correctness threshold remain open.
- G1 / real-history evaluation is blocked until the owner freezes 20–40 de-identified, consented cases locally under private eval/real/. Raw histories must not be committed or uploaded.
- G2 remains closed pending threat-model/data-flow review and independent security/privacy reviewer sign-off. Remote binding remains refused.
- No real-host, penetration-test or full WCAG acceptance is claimed.

## Next

Validate PR #74's exact-head build, component tests and browser tests. Inspect query plans and index write/storage cost as separate scale work. Keep security and real-history gates open.
