# AGM dashboard

A standalone React + TypeScript frontend for the local AGM REST API.

## Requirements

- Node.js 20.19 or newer
- AGM API running on `127.0.0.1:8765`

## Development

From the repository root:

```bash
cd ui
npm install
npm run dev
```

Open http://127.0.0.1:5173. The Vite development server proxies `/healthz` and `/v1` to the local API at http://127.0.0.1:8765.

Start AGM separately:

```bash
python -m agm serve-api --keys agm.keys.json --db agm.db
```

The dashboard's health check does not require a key. Retrieval requires a key with `memory:read` scope. The key remains in React component state and is not written to local storage, cookies or browser preferences.

## Build

```bash
npm run build
```

The output is written to `ui/dist/`. This first UI slice is a standalone frontend; serving the built assets from FastAPI is intentionally not part of this change. Production hosting and same-origin integration need a separate deployment decision.

## Current scope

Implemented: dashboard shell, local API health check, connection settings held in memory, a retrieval playground backed by `POST /v1/memory/retrieve`, and an entity-scoped Memory Explorer backed by `GET /v1/memory/history`. The history screen requires an exact entity name and uses the API's existing tenant scope.

Planned modules: memory browsing/history, event timeline, active-memory review, sessions/handoff and connection administration. Those navigation entries are placeholders and do not imply those screens are implemented.
