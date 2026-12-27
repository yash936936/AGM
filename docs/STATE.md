# State — AGM prototype

Last updated 2026-12-28. Entry point: context.md.

## Where we are

AGM remains a v0.7.x local-only prototype. Main includes PR #70, #71, #72, #73 and #74. PR #71 merged as e56100a; PR #72 as 221f2d9; PR #73 as 4b41bac; PR #74 as bd373cf. Vercel hosts only the static UI and cannot reach the loopback-only API.

## Dashboard

- PR #74 merged as bd373cf. It reduces Overview to one AGM memory subject, the real local API connection form and its live reachability result. Existing routes, responsive navigation and local-first privacy copy remain.
- Codex's P1 finding on hard-coded Overview typography/spacing is fixed in commit b5b9c5a using exported design tokens. Its review thread is resolved.
- Exact-head run #1097 passed ui-build, npm audit, component tests, responsive Chromium tests and all eight Ubuntu/Windows Python 3.11–3.14 jobs on head f8f0b53.
- Vercel check failed because the account reached its deployment build-rate limit. No successful deployment or production response-header inspection is claimed.
- Static UI response headers and CSP are configured in ui/vercel.json; they apply only if the Vercel project root is ui/. Vite production source maps are explicitly disabled.

## API security work in progress

- Branch security/api-guardrails-audit adds an in-process per-client fixed-window limit of 120 requests per 60 seconds by default; /healthz is exempt. CLI supports an explicit AGM_API_RATE_LIMIT_REQUESTS override. The synthetic REST benchmark sets a high cap in its isolated subprocess to measure endpoint capacity rather than the limiter. The service remains loopback-only. Limits are per process and do not coordinate across multiple workers.
- API responses add nosniff, frame denial, no-referrer, restrictive Permissions-Policy, same-origin opener policy and no-store cache headers. HSTS is emitted only when the ASGI request is HTTPS. Unhandled exceptions are converted to a generic 500 inside the header middleware so they receive the same protections.
- Connection create/test/delete actions append tenant/project-scoped admin audit rows. SQLite triggers reject audit-row UPDATE/DELETE. Records contain actor, action, target ID and minimal result metadata, not endpoints or credentials. GET /v1/admin/audit requires admin scope and returns the tenant/project audit stream.
- UI dev dependencies now pin compatible major ranges at Vitest 5.1.2 and jsdom 31.3.0 to clear the npm audit findings discovered by PR #74's frontend audit.
- A weekly and PR-triggered pip-audit workflow scans installed runtime and development dependencies. It passed on the latest security-branch head eaddb9e.
- New API, hub-state and regression tests are added. An earlier Python 3.12 run exposed the benchmark/limiter interaction; the CLI override and benchmark isolation fix are committed. Codex also identified a 500-response header bypass, now fixed with a regression test. Full exact-head matrix remains pending.

## Retrieval optimization

PR #73 merged as 4b41bac. It adds scope-first SQLite indexes and restricts alias reads to eligible tenant/project candidates. Exact-head run #1077 passed the retrieval benchmark, all eight Ubuntu/Windows Python jobs and ui-build.
- Synthetic diagnostics: graph p50 34.70 → 23.91 ms (no-hint) and 25.07 → 14.32 ms (hint); pooled strict pass 0.773 → 0.953 (no-hint) and 1.000 → 0.961 (hint); unanswerable correctness 0.507 (no-hint) and 1.000 (hint); unflagged leaks 0%. Synthetic results only, not real-history acceptance.
- Query-plan selection, index write/storage overhead and 10k/100k/1M scale profiles remain unmeasured. ANN is deferred until scale evidence justifies it.

## Security review

- Business data/admin routes use API-key scope dependencies; /healthz is intentionally public. Tenant/project scoping, parameterized SQL, core redaction/quarantine and loopback-only connection validation are present in source.
- Rate limiting and API response security headers are implemented on the security branch, pending CI and merge. Static UI headers do not secure the API.
- API keys are held in React memory, not localStorage, sessionStorage or cookies. The key registry supports SHA-256 hashes; legacy plaintext records remain accepted for migration.
- Tenant isolation is application-level, not native SQLite RLS. Writer revocation is event-logged; connection create/test/delete are audited on the security branch. Broader admin audit coverage remains.
- No permissive CORS middleware or cookie-based authentication is configured. Password/MFA/JWT/reset, uploads/storage buckets, webhooks, payments, CAPTCHA and public forms do not exist in this local dashboard.
- Dependency vulnerability audit is newly automated but not yet passed. Production header inspection and independent security review remain unverified. G2 stays closed.

## Acceptance gates

- Batch 1 retrieval acceptance remains NOT ACCEPTED. Paired benchmark evidence and the unanswerable-correctness threshold remain open.
- G1 / real-history evaluation is blocked until the owner freezes 20–40 de-identified, consented cases locally under private eval/real/. Raw histories must not be committed or uploaded.
- G2 remains closed pending threat-model/data-flow review and independent security/privacy reviewer sign-off. Remote binding remains refused.
- No real-host, penetration-test or full WCAG acceptance is claimed.

## Next

Validate PR #74's latest exact head and merge when all required checks pass. Validate security/api-guardrails-audit with the full Python matrix, REST tests and pip-audit; fix every finding before merging. Keep G1/G2 and deployment limits explicit.
