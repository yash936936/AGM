# State — AGM prototype

Last updated 2026-12-26. Entry point: [`context.md`](../context.md).

## Where we are

AGM remains a v0.7.x local-only prototype. Batch 1 is NOT ACCEPTED: final-head paired synthetic benchmark evidence and the unanswerable-correctness target remain unresolved. Batch 2 remains blocked until 20–40 de-identified, consented cases are frozen locally under `eval/real/`. Do not commit or upload raw histories.

PR #69 merged as `6cc5cd8`, adding the repository task workflow at [`docs/script.md`](script.md) and the expanded project context. Its exact-head CI run #841 passed all eight Python matrix jobs; the retrieval benchmark was skipped.

## UI implementation status

The owner-prioritized standalone React + TypeScript dashboard is on branch `ui/dashboard-foundation`, PR #68. D-054 keeps the frontend separate from the Python core and frozen REST contracts. D-055 adds component and browser-test tooling.

- Implemented: responsive dashboard shell, API health and in-memory key entry, Memory Explorer, Retrieval Lab, Active Memory context/review, Sessions/Handoff, entity-history Timeline, Connections/permissions, and retrieval-derived Graph Explorer.
- The timeline uses the existing entity-history projection, not raw event payloads. The graph view groups retrieved records by entity and seed/expanded status; the REST API does not expose a full edge list.
- Frontend tests are added with Vitest and Playwright. The UI CI workflow now runs build, component tests and Chromium browser tests.
- Earlier exact-head run #827 failed because literal escaped newline characters corrupted `ui/src/App.tsx`. The source was corrected. The latest run on the current UI head is pending; do not claim the fix is accepted until it passes.
- PR #68 needs its base updated after PR #69 merged. Review and merge only after the branch is synchronized and exact-head checks pass.

## Safety and deployment boundary

The frontend uses existing authenticated REST routes. API keys remain in React memory only. The backend continues to enforce tenant scope, permissions and loopback-only access. Connections accept only literal loopback HTTP endpoints. Active-memory review is advisory and never writes.

A Vercel project named `agm-dashboard` is linked to this repository with root directory `ui/`; no deployment has been created. A static Vercel preview can validate the UI, but it cannot reach an AGM API running on the user's loopback interface. Do not present it as an operational remote service. Public API deployment, CORS expansion and non-loopback binding remain blocked by G2 until the threat model and independent security review pass.

## Next work

1. Inspect the latest PR #68 UI CI run, fix any build/test/browser failures and rerun on the exact head.
2. Synchronize PR #68 with the merged main branch, review the complete diff and merge only when checks pass.
3. Create a Vercel preview for the static UI after frontend CI is green; verify the deployed page and state clearly that API features need a local AGM instance.
4. Keep Batch 1/2 and G1/G2 blockers unchanged.

---
**Next:** Follow [`AGENTS.md`](../AGENTS.md).
