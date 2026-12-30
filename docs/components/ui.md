# Dashboard UI

## Files

- `ui/`: standalone React + TypeScript frontend built with Vite.
- `ui/src/api.ts`: typed REST calls for health, retrieval, entity history, active memory, sessions, handoff and connections.
- `ui/src/App.tsx`: dashboard shell, navigation, overview, Memory Explorer and Retrieval Lab; clears private results when the API URL/key changes and rejects stale responses.
- `ui/src/MemoryEditor.tsx`: explicit fact write, correction/supersede (only for current-entity facts without a contested link) and confirmed hard-delete controls using existing scoped endpoints. New writes require loaded history and are blocked when they would silently replace a current fact with a different value; use reason-required supersede instead.
- `ui/src/MemoryEditor.test.tsx`: mocked request tests for write, supersede and delete payloads and methods.
- `ui/src/ErrorBoundary.tsx`: top-level render failure fallback that avoids logging retrieved memory content.
- `ui/src/App.test.tsx`: identity-change, sign-out, stale-request and tenant-switch regression tests.
- `ui/src/DashboardModules.tsx`: active-memory context/review, sessions/handoff, entity-history timeline, connection administration and retrieval-derived graph explorer.
- `ui/src/styles.css`: dashboard layout and responsive styling.
- `ui/src/DashboardModules.test.tsx`: mocked API/component tests.
- `ui/e2e/dashboard.spec.ts`: Chromium responsive browser smoke tests for mobile navigation, viewport overflow, semantic landmarks, labelled controls and keyboard focus.

## Behaviour and contracts

The frontend is a client of the existing REST API. It must not reimplement memory policy, trust decisions, tenant scoping or lifecycle behavior. API errors remain visible to the user; retrieved memory text is displayed as untrusted content.

API keys are held in component memory only. Do not add localStorage, sessionStorage, cookies, analytics, remote telemetry or automatic key transmission to third-party origins. The default API URL is the page origin; Vite proxies API requests to the local server in development.

The health endpoint is public and proves reachability only, not that an API key is valid. The shell labels it as reachability. Protected calls use the caller-supplied key and the server's existing scopes. The Memory Explorer uses the existing `GET /v1/memory/history?entity=...` route, which requires an exact entity and remains tenant-scoped; quarantined records are hidden by the API.

## Implemented screens

- Overview, entity-scoped Memory Explorer and Retrieval Lab.
- Memory lifecycle: write a fact, supersede an active fact with a reason, and hard-delete an active fact after explicit confirmation. The server remains responsible for scopes, tenant checks, sanitization and event-first persistence.
- Active Memory: bounded pre-answer context pack and advisory-only proposal review.
- Sessions and Handoff: create/list/close sessions, save packets, resume for a target model and compare readback.
- Event Timeline: displays entity history in event order through the existing history endpoint. It is not a raw event-log viewer.
- Connections: register/test/delete loopback REST connection metadata and inspect allowed scopes. An admin-scoped key is required.
- Graph Explorer: groups retrieval results by entity and distinguishes seed from expanded records. It is not a full edge-list inspector because no raw edge-list endpoint exists.
- Handoff packet limitation: sessions can be listed and packets can be saved, resumed and read back by ID. There is no packet-list endpoint, so older packet browsing is not available.

## Behaviour and safety limits

- API keys stay in React memory only. Changing the API URL or key clears displayed private results and remounts API-backed modules. Older or superseded shell requests cannot update the current view. The API client rejects non-loopback HTTP origins before attaching a key and rejects cross-origin request paths/redirects. Never add localStorage, sessionStorage, cookies, telemetry or third-party key transmission.
- Core policy, tenant scope and authorization remain server-side. Retrieved text is untrusted data.
- Active-memory review is advisory only. It never writes or authorizes a mutation. Memory lifecycle controls are separate direct calls to existing authenticated endpoints, not proposal execution.
- Connection endpoints must be literal loopback HTTP URLs; the server enforces the restriction.
- The UI does not authorize CORS expansion, remote binding or a public backend.
- Vercel can host a static preview of the UI, but the current local-only AGM API is not reachable from that hosted origin. Do not describe a static deployment as an operational remote AGM service.

## Verification

- `npm run build`: TypeScript check and Vite production build.
- `npm test`: Vitest component tests with mocked API responses.
- `npm run test:e2e`: Playwright Chromium checks at 390, 768 and 1280 pixel widths, navigation, semantic landmarks, accessible labels and keyboard focus.
- Identity regression tests cover key replacement/sign-out, a stale response after a newer query, and a pending tenant-A response after switching to tenant B. Memory lifecycle tests assert the existing write/supersede/delete HTTP methods and payloads. These tests are not evidence of backend tenant isolation.
- These checks do not replace live backend or third-party host acceptance.

## NVIDIA-inspired design system

The visual reference is the repository-root `DESIGN.md`; exported CSS variables live in `ui/src/design-tokens.css`, and the implementation layer is `ui/src/nvidia-theme.css`. NVIDIA-EMEA is proprietary and not bundled, so the dashboard consistently falls back to Inter, Arial and system sans-serif. Use the exported color, typography, radius and spacing tokens. The palette uses NVIDIA Green `#76b900`, black navigation/hero surfaces, white content surfaces and gray hairlines. Cards are flat with 2px radius and no decorative shadow. This is a visual reference only; it does not imply NVIDIA affiliation.

## Minimal surface and hosted response policy

---

## Minimal surface and hosted response policy

The default Overview removes decorative hero artwork, static status tiles, duplicate quick links and nonessential icons. The real feature navigation and API connection controls remain available. Theme motion is limited to short hover feedback and respects prefers-reduced-motion.

The document title, description and inline SVG favicon are set in ui/index.html. Vite production source maps are explicitly disabled. The dashboard is marked noindex/nofollow because it is an operator interface, not a public marketing site.

ui/vercel.json configures CSP and browser security headers for the static dashboard. The CSP allows same-origin assets and loopback API calls only. This configuration applies only when Vercel uses ui/ as the project root. Production headers and CSP compatibility are NOT VERIFIED until a deployed response is inspected. The local API remains HTTP on loopback and is not made remotely reachable by this configuration.

## Security review boundaries

Source review found API-key scopes on every data and administration route; /healthz is the intentionally public reachability endpoint. The core uses tenant-scoped queries, parameterized SQL, secret redaction and instruction-like-text quarantine. Connection endpoints are restricted server-side to literal loopback IPs and probes disable proxy use.

Not implemented or not verified: API rate limiting, API response security headers, a production npm vulnerability audit, independent Claude/security review, remote HTTPS for the API and real-host penetration testing. The UI keeps the API key in React memory, not server-side; it does not use localStorage, sessionStorage or cookies. Password reset, MFA, JWT, CAPTCHA, payment, webhook, object-storage and upload controls are not applicable to the current local dashboard because those features and endpoints do not exist. Do not describe source inspection as a penetration test or G2 acceptance.
## Mobile navigation and page metadata

At widths up to 760px, the fixed sidebar becomes a compact header with a Menu button. The menu exposes the existing page routes, closes after selection and keeps the same server-side authorization rules. The AGM mark returns to Overview. Each page sets a distinct document title. The footer shows the current year and the local-memory privacy statement.

The Playwright suite exercises every navigation destination at 320px, checks menu close behavior and verifies that the document title changes. It also checks for horizontal overflow. These are browser smoke checks, not a full device matrix or WCAG audit.

## Overview content

The Overview is intentionally limited to one subject: AGM memory. It contains a short description, the local API address/key fields, a Connect action and the actual API reachability result. Decorative hero art, duplicate status cards and duplicate quick links are not part of the Overview. Route navigation and the local-first privacy note remain available. Marketing-only pages and claims are not added to this local API console.
