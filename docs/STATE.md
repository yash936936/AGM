# State — AGM prototype

Last updated 2026-12-28. Entry point: context.md.

## Where we are

AGM remains a v0.7.x local-only prototype. Main includes PRs #70–#75; PR #75 is squash commit `77ecba1`. Vercel hosts only the static UI and cannot reach the loopback-only API.

## Synthetic memory fixtures

- Added `examples/synthetic_memory_v1/`: 30 seed memories, 8 validation cases and 16 held-out synthetic test cases. The cases cover all eight scenarios accepted by the existing evaluator.
- `examples/seed_synthetic_memory.py` validates the seed rows against AGM's public models and writes them through `MemoryStore` to a caller-selected SQLite database.
- Added schema regression tests for the seed corpus and both evaluation splits. The original 10-case acceptance benchmark remains unchanged.
- These are development fixtures only. They do not train model weights, provide real-history evidence or close G1.

## Dashboard

- PR #74 merged. Overview is reduced to the AGM memory subject, real local API connection form and live reachability result; routes and responsive navigation remain.
- Exact-head run #1097 passed UI build, npm audit, component tests, responsive Chromium tests and all eight Ubuntu/Windows Python 3.11–3.14 jobs.
- Vercel deployment was blocked by the account daily deployment quota. No production deployment or production header inspection is claimed.
- Static UI headers/CSP are configured in ui/vercel.json; effective only if the Vercel project root is ui/.

## API security work

- PR #75 adds a 120 requests/60 seconds per-client in-process limit by default; /healthz is exempt. CLI override: AGM_API_RATE_LIMIT_REQUESTS. The synthetic benchmark sets a higher isolated cap. The limiter is not distributed across workers.
- API responses receive nosniff, frame denial, no-referrer, restrictive Permissions-Policy, same-origin opener policy and no-store. HSTS is emitted only for HTTPS requests. Unhandled exceptions return a generic 500 inside the header middleware.
- Connection create/test/delete append tenant/project-scoped admin audit records. Audit rows reject UPDATE/DELETE. Connection names pass through the core secret sanitizer before storage and audit. Failed delete/audit operations roll back atomically.
- GET /v1/admin/audit requires admin scope and returns only the tenant/project audit stream. Audit retention and coverage of every admin action remain open.
- UI dev dependencies were updated to Vitest 5.1.2 and jsdom 31.3.0. Weekly and PR-triggered pip-audit workflow added.
- PR #75 merged as `77ecba1`. Exact-head run #1110 passed UI build, component tests, responsive Chromium tests and all eight Ubuntu/Windows Python 3.11–3.14 jobs. Exact-head security audit run #20 passed `pip-audit`.
- The final PR head included fixes for all three Codex P2 findings: generic 500 responses retain security headers; connection names are secret-sanitized before storage/audit; failed delete/audit transactions roll back. Added REST and direct-library regression tests. All three review threads are resolved. Codex could not complete another review because the account reached its code-review usage limit. Local tests were NOT RUN.
- Post-merge main CI run #1111 and security audit run #21 were queued at the last check. Vercel preview status failed separately due to the account deployment quota; no production deployment or production header inspection is claimed.

## Retrieval optimization

PR #73 merged as 4b41bac. Scope-first SQLite indexes and eligible-entity alias reads landed. Exact-head run #1077 passed benchmark, all eight Python jobs and UI build.
- Synthetic diagnostics only: graph p50 34.70 → 23.91 ms (no-hint), 25.07 → 14.32 ms (hint); pooled strict pass 0.773 → 0.953 (no-hint), 1.000 → 0.961 (hint); unanswerable correctness 0.507 (no-hint), 1.000 (hint); unflagged leaks 0%.
- Query plans, index write/storage cost and 10k/100k/1M scale remain unmeasured. ANN deferred pending scale evidence.

## Security and acceptance gates

- API-key scope dependencies, parameterized SQL, tenant/project scoping, core redaction/quarantine and loopback-only connection validation remain in force.
- No permissive CORS middleware or cookie authentication. Password/MFA/JWT, uploads, webhooks, payments, CAPTCHA and public forms are absent.
- Independent security/privacy review, production header inspection and broader endpoint authorization matrix remain unverified. G2 stays closed; remote binding remains refused.
- Batch 1 retrieval acceptance remains NOT ACCEPTED. G1 real-history evaluation remains blocked on 20–40 de-identified, consented local cases. No real-host or full WCAG acceptance is claimed.

## Next

Verify post-merge main runs #1111 and #21. Keep G1/G2, independent security review, broader endpoint authorization, audit retention, and deployment limits explicit.
