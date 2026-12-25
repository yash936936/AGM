# Dashboard UI

## Files

- `ui/`: standalone React + TypeScript frontend built with Vite.
- `ui/src/api.ts`: typed REST calls for health, memory retrieval and entity history.
- `ui/src/App.tsx`: dashboard shell, connection panel and retrieval lab.
- `ui/src/styles.css`: dashboard layout and responsive styling.

## Behaviour and contracts

The frontend is a client of the existing REST API. It must not reimplement memory policy, trust decisions, tenant scoping or lifecycle behavior. API errors remain visible to the user; retrieved memory text is displayed as untrusted content.

API keys are held in component memory only. Do not add localStorage, sessionStorage, cookies, analytics, remote telemetry or automatic key transmission to third-party origins. The default API URL is the page origin; Vite proxies API requests to the local server in development.

The health endpoint is public and does not prove that an API key is valid. Protected calls use the caller-supplied key and the server's existing scopes. The Memory Explorer uses the existing `GET /v1/memory/history?entity=...` route, which requires an exact entity and remains tenant-scoped; quarantined records are hidden by the API.

## Tests and open work

- `npm run build`: TypeScript check and Vite production build.
- No UI test runner is included in this first slice.
- Implemented screens: overview, entity-scoped memory history and retrieval playground.\n- Event timeline, active-memory review, sessions/handoff and connection administration remain placeholders until their API contracts and tenant-scoped data requirements are mapped.
- The built assets are not yet served by FastAPI; production hosting is a separate decision.
