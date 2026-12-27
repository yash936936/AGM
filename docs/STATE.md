# State — AGM prototype

Last updated 2026-12-28. Entry point: context.md.

## Where we are

AGM remains a v0.7.x local-only prototype. Main now includes PR #70, #71 and #72. PR #71 merged as e56100a; PR #72 merged as 221f2d9. Vercel hosts only the static UI and cannot reach the loopback-only API.

## Dashboard

- The Overview is reduced to the real memory product and live API connection controls; decorative artwork, static status tiles and duplicate quick links are removed.
- The xAI-inspired token/theme layer, accessible mobile menu, clickable Overview mark, page-specific titles, favicon, meta description, noindex metadata, dynamic copyright year and reduced-motion support are merged.
- Exact-head run #1074 passed the frontend build, component tests, all three Chromium browser tests and all eight Ubuntu/Windows Python jobs. The three 320px navigation routes and no-horizontal-overflow checks passed.
- Vercel check failed because the account reached its deployment build-rate limit. No successful deployment or production response-header inspection is claimed.
- Static UI response headers and CSP are configured in ui/vercel.json; they apply only if the Vercel project root is ui/. Vite production source maps are explicitly disabled.

## Retrieval optimization

PR #73 branch retrieval/latency-accuracy-persistence has been rebased onto the post-UI main commit and its changes re-applied:
- RET-A1: scope-first SQLite indexes for tenant/project/status, fact/attribute, event, alias and typed-edge access.
- RET-A2: restrict alias reads to eligible tenant/project candidate entity IDs and batch IDs to stay within SQLite bind-variable limits.
- D-059 and DBG-015/016 record the rationale and cross-tenant alias regression.
- Exact-head CI and the retrieval benchmark on the rebased branch are pending. Earlier run #1032 passed on the prior head; it is not acceptance evidence for the rebased head.
- No latency or accuracy improvement is claimed. Query-plan selection and index write/storage overhead remain unmeasured.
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

Validate the rebased PR #73 exact-head Python matrix and retrieval benchmark, review the query plan and index write/storage cost, then merge only if the checks pass. Keep the security and real-history gates open.
