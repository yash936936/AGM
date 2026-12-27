# State — AGM prototype

Last updated 2026-12-28. Entry point: [context.md](../context.md).

## Where we are

AGM remains a v0.7.x local-only prototype. PR #68, #70 and #71 are merged. The React dashboard is a static frontend for the loopback-only API. Vercel hosting does not make the local API remotely reachable and does not pass G2.

## UI follow-up PRs

| PR | Scope | Current head | CI |
|---|---|---|---|
| #72 | xAI-inspired design, minimal Overview, mobile menu, page titles and static UI headers | ffe06a048797e2082f4693f5c7cc05f85680ca15 | Run #1070 pending |
| #73 | Scoped retrieval reads and SQLite indexes | 21b08e09f7e54d613ee4788616d684cae2231e7b | Prior exact-head run #1032 passed; branch must be rebased onto updated main and revalidated |

- Phase A (#70): merged. Exact-head run #945 passed eight Python jobs and ui-build. Live two-user backend isolation remains unverified.
- Phase B (#71): merged as e56100a. Exact-head run #1058 passed frontend build, Vitest, Chromium responsive tests and all eight Ubuntu/Windows Python jobs. Retrieval benchmark was skipped on this PR.
- xAI/minimal UI (#72): design tokens, theme, visible privacy copy, simplified Overview, mobile menu, page-specific titles, favicon, noindex metadata and Vercel response-header policy are implemented. Exact-head CI is pending. Production headers are not verified.
- Retrieval (#73): scoped reads, indexes and cross-tenant alias regression are implemented. Prior exact-head run #1032 passed including retrieval benchmark; no performance improvement is claimed without paired measurements.

## Security review

- Data/admin routes use API-key scope dependencies; /healthz is intentionally public.
- Tenant scoping, parameterized SQL, core redaction/quarantine and loopback-only connection validation are present in source.
- API rate limiting and API response security headers are not implemented. The Vercel headers apply only to the static UI if the project root is ui/.
- The UI API key stays in React memory, not server-side. No localStorage, sessionStorage or cookies are used.
- Password/MFA/JWT/reset, uploads/storage buckets, webhooks, payments, CAPTCHA and public forms do not exist in this local dashboard.
- Dependency vulnerability audit, production header inspection and independent Claude/security review remain unverified. G2 stays closed.

## UI contracts and blockers

- Phase C raw events/full graph: blocked on accepted tenant-scoped REST contracts; the current API exposes entity history and retrieval-derived graph data only.
- Phase D automatic model-turn integration and proposal mutation: blocked by D-044 and the need for an owner-approved authorization architecture.
- Phase E real-history, full accessibility audit, monitoring and real-host acceptance: unverified or blocked by owner actions. Playwright checks are mocked smoke tests, not WCAG or live-host acceptance.

## Retrieval evidence gates

Batch 1 remains NOT ACCEPTED. Final-head paired benchmark evidence and the unanswerable-correctness threshold remain open. Synthetic results are diagnostic only.
Batch 2 / G1 is blocked until the owner freezes 20–40 de-identified, consented cases locally under private eval/real/. Raw histories must not be committed or uploaded.
G2 remains closed pending threat-model/data-flow review and independent security/privacy reviewer sign-off. Remote binding remains refused.

## Next

Validate PR #72 exact-head CI and review, merge it, then rebase PR #73 onto the resulting main, rerun the retrieval benchmark and merge only after exact-head checks pass.
