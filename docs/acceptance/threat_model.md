# AGM security threat model and data-flow inventory

**Status:** Builder-prepared draft, 2026-12-30. This is not an independent security review or a certification.
**Scope baseline:** main at d632bef4c7ce3d50c8903cbc9c109b36258863e2. Open PR #86 and PR #87 are not included in this baseline.
**Owners:** AGM repository owner/operator owns deployment, credentials, retention and risk acceptance. The implementation maintainer owns code fixes and regression tests. An independent reviewer, not the implementation maintainer, must own G2 disposition.

## 1. Assets

| Asset | Security property | Current location / boundary |
|---|---|---|
| Memory text, facts, handoffs and provenance | Confidentiality, tenant/project isolation, integrity, lifecycle correctness | SQLite event log and rebuildable views |
| API credentials | Confidentiality, revocation, least privilege | Local JSON key file; hashed records are supported |
| Tenant/project identity and scopes | Integrity, authorization | Key registry loaded by the REST process |
| Event and audit records | Integrity, minimization, replayability | SQLite; memory events and admin connection audit are distinct |
| Embeddings and retrieval indexes | Confidentiality, tenant isolation, consistency | SQLite derived views |
| Dashboard API key and returned memory | Confidentiality, identity-switch cleanup | Browser process memory; API requests target loopback |
| Backups, exports, logs and diagnostics | Confidentiality, retention and deletion consistency | Operator-controlled filesystem and CI artifacts |

## 2. Actors and trust boundaries

- **Local owner/operator:** bootstraps the owner credential, controls the key file and local database, and decides which agents receive credentials.
- **Local agent process:** holds a scoped API key and can call the REST API. It is untrusted relative to the owner and may be compromised.
- **Dashboard browser:** presentation client. It is not an authorization boundary; the API must enforce every scope and tenant/project constraint.
- **REST service:** authenticates API keys, maps them to a server-side context, enforces scopes and delegates to the core store.
- **MemoryStore:** applies core redaction/quarantine, event-first mutation and tenant-scoped storage/retrieval.
- **Filesystem / SQLite:** stores credentials, event data, derived views, WAL and backup material. Local OS permissions are part of the security boundary.
- **Independent reviewer:** must inspect a pinned release candidate and sanitized evidence. Builder-generated tests do not satisfy this role.

The service is loopback-only. The health route is intentionally public. A static dashboard deployment does not make the backend remotely reachable and must not be treated as an authentication proxy.

## 3. Data flows

1. Operator bootstraps a local key file. Key records may contain a legacy plaintext key or a SHA-256 key hash. The key-generation helper writes through a temporary file, attempts mode 0600, then atomically replaces the target.
2. Agent sends X-API-Key or a Bearer credential to the loopback REST service. The API hashes the candidate and compares against configured key hashes. The resulting key identity supplies tenant, writer, trust tier, project and scopes.
3. Authenticated request reaches a route-specific scope dependency. Route handlers delegate to MemoryStore or scoped session/connection helpers.
4. Memory writes are sanitized/quarantined in the core before persistence. Mutations append source events and update derived views. Reads use tenant/project identity from the authenticated key, not caller-supplied tenant identifiers.
5. Dashboard requests use the same REST API. The dashboard holds the key in component memory and clears API-backed state when its configured API identity changes.
6. Admin connection operations and successful memory/handoff API operations append metadata-only audit rows. Memory/handoff audit excludes content and user queries; mutation plus audit append share a SQLite transaction. Audit retention is not yet defined.
7. Operator backups and local diagnostics are outside the request authorization layer and require filesystem access controls and documented retention.

## 4. Threat scenarios and current controls

| Threat | Existing control observed in source | Residual gap / required evidence | Owner |
|---|---|---|---|
| Stolen agent key | SHA-256 hashes, scope checks, hot reload, no key in repr | No expiry metadata or managed credential store; rotation is manual file editing; no expiry/rotation drill | Owner/operator + maintainer |
| Malformed key-file update | Reload retains last known-good registry on malformed content; missing file loads empty registry | A malformed replacement can leave previously loaded credentials active. Define operator-visible alert and emergency-revoke procedure | Maintainer |
| Cross-tenant or cross-project access | Identity-derived context and scoped store/helper calls | Full route × tenant/project/ID-guessing/wrong-scope matrix is not yet in CI | Maintainer |
| ID guessing | Scoped lookups and generic not-found behavior exist on several routes | Verify every resource route returns no cross-scope existence signal, including handoff, sessions, connections and admin endpoints | Maintainer |
| Over-privileged key | Route dependencies enforce read/write/delete/admin scopes | Complete route-to-scope inventory and negative tests are outstanding | Maintainer |
| Memory content in audit/logs | Connection audit omits endpoint and credentials; new memory/handoff audit uses a strict metadata allowlist | API tests assert memory canaries and task state never appear in audit rows; exception/log paths and retention still need independent review | Maintainer + reviewer |
| Secret written as memory | Core redaction and instruction quarantine | Redaction coverage and false-negative review remain reviewer tasks | Maintainer + reviewer |
| Instruction injection via retrieved memory | Retrieval notice marks memory as untrusted; quarantine in core | Verify all client surfaces preserve the untrusted-data boundary | Maintainer + reviewer |
| Request flooding | Per-process fixed-window limit, 120 requests / 60 seconds by default; health exempt | Not distributed across workers/restarts; client address is often shared on loopback; reverse-proxy controls not deployed | Maintainer |
| Oversized request | Content-Length cap and rejection of chunked POST/PUT/PATCH without Content-Length | Exercise malformed/chunked edge cases and resource exhaustion in review | Maintainer |
| Database/file theft | Loopback binding and local filesystem boundary | No repository-enforced encryption-at-rest or backup access policy; OS hardening and backup retention need operator review | Owner/operator |
| Deleted data reappears | Event replay and delete scrubbing controls; WAL checkpointing | Verify backups, exports, logs and all derived data under the full lifecycle matrix | Maintainer + reviewer |
| Compromised dashboard script | Static-host CSP/security headers, in-memory key, identity-change clearing | Verify deployed response headers and CSP on the actual deployment; deployment is not evidence of backend isolation | Owner/operator + reviewer |
| Remote exposure before review | Loopback host validation rejects non-loopback bind | G2 remains closed; no remote listener or tunnel is approved | Owner/operator + reviewer |

## 5. Security invariants

- All API data access is derived from the authenticated key identity; never trust tenant/project values supplied in request bodies.
- Core redaction and instruction quarantine remain inside MemoryStore.
- Event-first mutations and replay semantics must remain intact.
- Hard deletion and writer revocation remain distinct operations.
- SQL remains parameterized; FTS input remains tokenized/quoted.
- Retrieved memory is untrusted data, never instructions.
- Health is the only intentionally unauthenticated route.
- Services remain loopback-only. No CORS expansion, remote listener, public tunnel or remote MCP transport is enabled by this document.
- Logs and audit rows must not contain memory text, API keys, authorization headers or endpoint credentials.

## 6. Required work before independent review

1. **R3.1:** approve a credential-store and lifecycle design before implementation. It must define expiry semantics, rotation overlap, immediate revocation, atomic persistence, file/database permissions, backup behavior and migration from existing hashed JSON keys. Do not silently change key-file compatibility.
2. **R3.2:** add negative tests for safe errors and secret-free logs; define the minimum metadata and retention for memory read/write/delete audit events. Existing connection-admin audit is not equivalent.
3. **R3.3:** build a route inventory and parameterized isolation matrix covering cross-tenant, cross-project, guessed IDs and insufficient scopes for every route.
4. **R3.4:** complete the reviewer checklist with pinned-commit findings, remediation owners and evidence. This draft is the initial data-flow inventory only.
5. **R3.5:** independent reviewer signs the checklist. G2 stays closed until that happens.

## 7. Explicitly out of scope

No remote binding, OAuth issuer selection, MCP HTTP runtime, dashboard credential manager, production deployment, live user-data transfer or independent-review sign-off is authorized by this draft. D-070's read-only dashboard boundary and the loopback-only security invariant remain binding.

---
**Next:** complete the route isolation matrix and the approved local credential lifecycle design, then request independent review against a pinned commit.
