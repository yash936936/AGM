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

Implemented: dashboard shell, local API health check, in-memory API-key entry, Retrieval Lab, entity-scoped Memory Explorer, Active Memory context/review, Sessions and Handoff, entity-history Timeline, Connections and permissions, and retrieval-derived Graph Explorer. The UI calls existing tenant-scoped REST routes only.

## Tests

- `npm run build`: type-check and production build.
- `npm test`: mocked component/API tests.
- `npm run test:e2e`: Playwright Chromium browser test, including a mobile viewport.

## Deployment boundary

A Vercel static preview can validate the UI, but it cannot reach an AGM API running on a user's loopback interface. No public API, CORS expansion, remote binding or backend deployment is authorized by the current local-only security gate. The static preview is not an operational remote AGM service.
