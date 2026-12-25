# State — AGM prototype

Last updated 2026-12-26. Entry point: [`context.md`](../context.md).

## Where we are

AGM remains a v0.7.x local-only prototype. Batch 1 is NOT ACCEPTED: final-head paired synthetic benchmark evidence and the unanswerable-correctness target remain unresolved. Batch 2 remains blocked until 20–40 de-identified, consented cases are frozen locally under `eval/real/`. See the preceding history and evidence details in this file's prior main revision and `docs/status.md`.

The owner has reprioritized the dashboard ahead of the remaining roadmap batches. Decision D-054 authorizes a separate React + TypeScript frontend under `ui/`, without changing the Python core or REST contracts.

## UI implementation status

- Dashboard foundation is on branch `ui/dashboard-foundation`.
- Implemented in this slice: responsive navigation shell, local API health check, in-memory API-key entry, retrieval playground using `POST /v1/memory/retrieve`, and entity-scoped Memory Explorer using `GET /v1/memory/history`.
- Event timeline, active-memory, sessions and connections screens remain placeholders, not implemented features.
- Frontend build and browser validation are NOT RUN in this environment. No merge or CI acceptance is claimed.
- Production hosting is unresolved. Vite dev proxy targets the loopback API; built assets are not served by FastAPI.

## Safety and deployment boundary

The frontend is a REST client. Core policy, trust, tenant isolation and authorization remain server-side. API keys must not be persisted in browser storage. AGM remains loopback-only; this UI does not authorize CORS expansion or remote access.

## Next work

1. Run `npm install && npm run build` in `ui/`, fix any TypeScript/build failures and add focused UI/API-client tests.
2. Review the dashboard visually in a browser at desktop and mobile widths.
3. Implement the Memory Explorer using existing tenant-scoped REST routes; do not add summary endpoints without a separate contract decision.
4. Implement the remaining UI modules before returning to the blocked roadmap batches, without running real-history evaluation before cases are frozen.

---
**Next:** Return to [`context.md`](../context.md) before starting a new task.
