# MCP transport and credential design proposal

Status: **DIRECTION APPROVED under D-073; detailed authentication/deployment design remains gated**. D-073 retains STDIO as the default, selects Streamable HTTP as the only planned optional remote transport, and prefers OAuth 2.1. It does not authorize an HTTP listener, token issuer/lifecycle API, static bearer fallback, dashboard credential manager, or remote deployment. D-070 remains binding and G2 remains closed.

## 1. Goals and non-goals

The goal is one AGM authorization and policy path for MCP hosts, with local development supported today and remote-capable hosts supported only after the security gate. MCP is the agent-facing tool protocol. The REST API remains the internal transport used by the current thin adapter and the enforcement point for API-key scopes and tenant/project identity.

This proposal does not authorize a public endpoint, a new listener, a browser-side MCP client, a browser-held credential, OAuth provider integration, a second memory store, or any bypass of the REST/core guard.

## 2. Transport modes

| Mode | Intended use | Binding and process | Gate |
|---|---|---|---|
| STDIO | Local hosts on the same machine as AGM | Host launches agm serve-mcp; adapter calls the loopback REST API | Existing D-069 behavior; independent host acceptance still required |
| Streamable HTTP | Remote-capable hosts | Dedicated MCP HTTP adapter behind HTTPS reverse proxy; no public exposure from the application process by default | New owner decision plus G2 independent security/privacy sign-off |

Do not add legacy HTTP+SSE as a second remote transport unless a named host has a demonstrated compatibility need and the owner approves it. The HTTP transport must implement the current MCP Streamable HTTP protocol version supported by the selected SDK and document session, request, error, and reconnect behavior.

The MCP server must not bind 0.0.0.0 or another non-loopback interface merely because HTTP transport is enabled. The deployment topology, reverse proxy trust, forwarded-header handling, origin validation, DNS rebinding protection, TLS termination, and allowed origins must be specified and reviewed before any remote listener is enabled.

**SDK compatibility check:** the current project declares `mcp>=2.4,<3` and the existing adapter uses `MCPServer.run("stdio")`. Do not copy examples for a different SDK major or assume the current server object exposes Streamable HTTP. Before any transport implementation, pin the exact SDK version, verify its maintained Streamable HTTP server API and protocol version against the official SDK documentation, and add a small protocol conformance test. Any dependency-range change requires its own numbered owner decision under the repository's no-new-dependency/frozen-contract rules.

## 3. Authentication and authorization

### Proposed single credential model

Prefer using the existing AGM agent API-key identity and scope model rather than introducing an independent MCP identity database. A future MCP credential should be a scoped agent API key accepted by the existing REST API, and the MCP adapter should continue to call AgmClient. The REST key registry remains the authority for authentication, tenant/project context, and scopes.

Proposed token properties, subject to owner approval and security review:

- Generate at least 256 bits of cryptographically secure randomness with Python secrets.
- Use a recognizable agm_mcp_ prefix; never derive tokens from user names, IDs, timestamps, or other predictable data.
- Store only the existing SHA-256 key digest form in the protected key registry. The raw token is returned once at issuance and is never logged, audited, placed in URLs, committed, or stored by the dashboard.
- Create least-privilege credentials. The initial MCP profile should permit only the existing tool operations: memory:read for recall/history/resume as applicable and memory:write for remember/handoff-save. Do not grant admin, wildcard, or memory:delete scopes.
- Bind each credential to one tenant, project, writer/agent identity, and named client. A separate credential per host is preferred over sharing one token.
- Support explicit expiry, revocation, and rotation. Revocation must take effect on the next authenticated request; rotation issues a new credential and permits a bounded overlap only when explicitly configured.
- Audit issuance, revocation, rotation, and authentication failures using minimal metadata. Never record raw credentials, memory text, prompts, or tool arguments in credential lifecycle audit rows.

### Important implementation gaps

The current key registry supports hashed keys and scopes, and agent keys can be removed by editing the registry. It does not currently define expiry, first-class revoke/rotate commands, a named credential/client field, or a dedicated MCP token lifecycle. The existing add_agent_key generator uses an agm_ prefix and default scopes include memory:delete; it must not be reused unchanged as the proposed MCP issuer.

Before implementation, decide whether expiry and client metadata belong in the key registry schema or a separate credential metadata store. Any schema must fail closed on malformed records, preserve atomic writes and hot reload, and have direct unit tests. Do not add a token-management REST endpoint merely to serve the dashboard unless that endpoint's admin authorization, CSRF/origin protections, audit coverage, and lifecycle are separately specified.

### HTTP authentication protocol

D-073 selects OAuth 2.1 as the preferred authentication design for remote Streamable HTTP. Static bearer/API-key authentication is not approved as a fallback. Before implementation, identify the authorization-server operator and issuer, supported grant/profile, protected-resource metadata, audience and scope mapping, client registration model, revocation/introspection behavior, and how verified principals map to the existing tenant/project/writer identity. Do not claim OAuth support when only a bearer header is implemented. No OAuth provider integration or listener is implemented by this design approval.

The proposed middleware sequence is:

1. Accept credentials only in the `Authorization: Bearer` header. Reject access tokens in query strings, cookies, URL paths, tool arguments and alternate headers.
2. Validate an OAuth 2.1 access token against the configured issuer and AGM MCP audience. For signed JWTs, verify an allowlisted algorithm and trusted issuer keys plus `iss`, `aud`, `exp`, `nbf` and client identity. For opaque tokens, use authenticated introspection. Fail closed on unknown issuer, invalid signature, expired/not-yet-valid token, missing scope or unavailable validation service; never fall back to static API-key bearer handling.
3. Map validated issuer/client/subject/scope claims through an explicit server-side allowlist to one tenant, project, writer/agent and trust tier. Never accept arbitrary tenant or project values from untrusted request fields. If the mapping is missing, ambiguous or revoked, deny.
4. Resolve the mapped identity to a server-managed least-privilege AGM credential and continue through the existing AgmClient/REST authorization path. Do not pass the external OAuth token to REST as if it were an AGM API key. No direct store access.
5. Enforce host/origin checks, request/body/concurrency/time limits and sanitized error responses before tool dispatch. Do not trust forwarded headers unless the exact reverse-proxy chain is configured and reviewed. CORS is not authentication.
6. Log only request ID, issuer/client/credential identifiers, tenant/project, outcome and coarse operational metadata. Redact authorization headers and never log token values, tool arguments, prompts or memory responses.

The exact claim names, mapping store, token validation mode, cache/revocation freshness and authorization-server operator remain unresolved and require the follow-up credential decision.

In either case, require HTTPS, reject credentials in query strings, validate request origin/host, prevent cross-origin browser access unless explicitly required, apply rate and body limits, and return generic authentication errors. Never rely on CORS as authentication.

## 4. Tool and policy boundary

Keep the five existing tools as the initial compatibility contract:

- memory_recall
- memory_remember
- memory_history
- handoff_save
- handoff_resume

Every operation continues through AgmClient and the authenticated REST API. The current route-level scope mapping is:

| MCP tool | Existing REST operation | Required scope |
|---|---|---|
| memory_recall | POST /v1/memory/retrieve | memory:read |
| memory_remember | POST /v1/memory | memory:write |
| memory_history | GET /v1/memory/history | memory:read |
| handoff_save | POST /v1/handoff | memory:write |
| handoff_resume | POST /v1/handoff/{packet_id}/resume | memory:read |

Do not duplicate storage, redaction, quarantine, trust, tenant/project checks, lifecycle, or audit policy in the MCP adapter. Do not add destructive tools. New tools require an existing authorized core/client operation, explicit schemas, least-privilege scope mapping, direct and REST parity tests, replay/isolation tests where relevant, and a numbered owner decision.

Treat all retrieved memory as untrusted data and preserve the existing notice in tool output. Validate tool inputs and bound output sizes. Do not expose raw exception strings, credentials, database paths, or memory content in transport errors.

## 5. Dashboard responsibility

The browser dashboard remains a management and documentation surface, not an MCP host, process launcher, or MCP traffic proxy. Until an approved backend credential lifecycle exists, the MCP page remains a read-only setup guide.

After approval and implementation, the page may display backend-confirmed credential metadata (client label, tenant/project, scopes, created/expiry/revoked state) and offer issue/revoke/rotate actions only through authenticated, audited backend operations. Show a newly issued token once only; never persist it in localStorage, sessionStorage, IndexedDB, cookies, URL state, analytics, or browser logs. Do not render a token again after navigation or refresh. Do not claim connected/healthy status without a real host-side or server-side probe.

Provide host-specific setup instructions and copyable configuration with a placeholder when no secret is being issued. Distinguish local STDIO setup from remote HTTP setup and clearly show the relevant gate/status.

## 6. Rate limits, observability, and privacy

Reuse existing REST limits as a baseline, but independently specify transport-level connection, request, body, concurrency, timeout, and per-credential limits. Current REST throttling is process-local and per client address; it is not sufficient evidence for a multi-worker remote service.

Audit only credential lifecycle and operational metadata needed for security: event type, credential identifier (not token), tenant/project, actor, timestamp, outcome, and minimal client metadata. Avoid raw IP retention unless the threat model and retention policy justify it. Do not log tool arguments, memory text, prompts, authorization headers, or response bodies.

Specify retention, access, export, deletion, backup and incident-response handling for credential metadata and audit records. Confirm that revocation is effective across workers and restarts before remote acceptance.

## 7. Required tests and acceptance evidence

Before a remote transport can be considered:

1. Unit tests for secure token entropy/format, hash-only persistence, one-time reveal, malformed registry fail-closed behavior, scope denial, tenant/project/client binding, expiry, revocation, rotation, and hot reload.
2. Direct REST tests proving each MCP tool uses the expected least-privilege scope and cannot cross tenant/project boundaries.
3. Protocol tests for initialization, tool discovery/call, invalid requests, origin/host checks, session lifecycle, reconnect behavior, body limits, concurrency, rate limits, timeouts, and sanitized errors.
4. Security tests for query-string token rejection, header/log redaction, browser-origin abuse, DNS rebinding, proxy-header spoofing, replay, brute-force, and credential leakage in diagnostics.
5. A reviewed deployment diagram and data-flow/threat model covering host, reverse proxy, MCP adapter, REST API, key registry, SQLite, backups, and dashboard.
6. Independent G2 review and written sign-off against docs/acceptance/security_privacy_review_checklist.md.
7. Two independent real-host acceptance runs with named host/version, pinned AGM SHA, transport, synthetic data, sanitized logs, tool discovery/call results, and explicit PASS/FAIL/NOT RUN per test.

STDIO host acceptance and remote HTTP acceptance must be reported separately. CI and mock clients do not count as independent host acceptance.

## 8. Decisions and remaining implementation prerequisites

D-073 resolves the transport direction: STDIO remains default; Streamable HTTP is the only planned optional remote transport; OAuth 2.1 is preferred; static bearer fallback is not approved; non-loopback binding remains blocked by G2. The following details remain open and must be approved before credential or HTTP runtime implementation:

1. Authorization-server operator, issuer, audience, client registration and supported OAuth 2.1 profile.
2. Verified-claim to AGM tenant/project/writer/tier/scope mapping and least-privilege policy.
3. Credential metadata schema, expiry defaults and maximum lifetime, rotation overlap, emergency revocation and cross-worker propagation.
4. Deployment topology, TLS termination, allowed origins/hosts, reverse-proxy trust, rate/body/concurrency limits and audit retention.
5. Named host/client versions and any additional tools/scopes.
6. Dashboard operator roles, re-authentication and CSRF/origin controls before any credential workflow is considered.

These details require a follow-up numbered decision. Until they are approved and G2 passes, implement no remote listener, OAuth issuer, token issuer/API, new key schema, or dashboard credential manager.

## 9. Transport-neutral configuration and current status

`src/agm/mcp_config.py` defines `AGM_MCP_TRANSPORT` (default `stdio`), `AGM_MCP_HOST` (default `127.0.0.1`), `AGM_MCP_PORT` (default `8766`), `AGM_MCP_OAUTH_ISSUER`, and `AGM_MCP_OAUTH_AUDIENCE` (default `agm-mcp`). It validates loopback binding and requires an HTTPS issuer when Streamable HTTP is selected. The CLI still starts only STDIO; selecting Streamable HTTP fails closed because the transport is not implemented. No environment flag can override the non-loopback guard.

- Existing STDIO adapter: implemented; independent host acceptance NOT VERIFIED.
- Transport-neutral configuration: implemented; CI verification pending.
- Streamable HTTP adapter and OAuth integration: not implemented.
- Dedicated MCP credential lifecycle and dashboard credential manager: not implemented.
- G2: closed; remote access prohibited.
