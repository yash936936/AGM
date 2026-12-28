# Technical requirements

## Memory state rules (FR-01)

| From | Event | Condition | To |
|---|---|---|---|
| new | write | fails instruction guard | quarantined |
| new | write | conflicts and trust gap too large | contested |
| new | write | equal or slightly lower tier, different writer, no current version | contested (FR-34, a change from today) |
| new | write | otherwise | active |
| active | replace | same project, entity, attribute; allowed tier; current version | superseded (new item active) |
| active | replace | lower trust beyond the gap | unchanged (new item contested) |
| contested | accept | reviewer with enough tier | active (old active superseded) |
| contested | reject | reviewer | deleted |
| quarantined | release | reviewer | active or contested, by the write rules |
| quarantined | reject | reviewer | deleted |
| superseded | successor deleted or revoked | nearest surviving predecessor | active |
| active | archive | lifecycle rule | archived (not built yet) |
| any | expire | retention cutoff | deleted, as `expire_before` does today |
| any | delete | scope and tier allow | deleted |

Anything not in the table is refused with a reason. `write`, `supersede`, review and revoke all call one function that applies it.

Other machines needing the same treatment: idempotency key, session, handoff packet, proposal, API key file, rate limit, UI connection.

## Data

- Add `schema_version`.
- Packets store project.
- Aliases are unique per tenant and project.
- Scrubbing covers `corroborate` and `idempotency_noop` events.
- Edits to past events happen only for scrubbing, and are recorded.
- Store the embedder ID with every vector.

## API

Existing routes keep their shapes. Additions (proposed names):

| Route | Purpose |
|---|---|
| GET /v1/memory/entities | List and search entities |
| GET /v1/memory/recent | Recent items, paged |
| GET /v1/review, POST /v1/review/{id} | Review inbox |
| GET /v1/handoff, GET and DELETE /v1/handoff/{id} | Packets |
| GET /v1/events | Scoped, redacted timeline |
| POST /v1/admin/backup | Owner only |

Errors use one shape: `{"code": "...", "detail": "...", "retry_after": null}`. This changes a frozen contract, so record a decision first.

## Integration

- The hook calls the REST API through the existing CLI, times out, and exits 0 on any failure.
- Retrieved memory is labelled as stored data, not instructions.
- Hook output stays under Claude Code's 10,000-character limit.
- `agm up` serves built UI files from the same origin and keeps loopback-only binding.

## Code structure

- Request handlers that call SQLite stop blocking the event loop, with one connection per thread.
- `store.py` is large. Move transition rules into their own module as part of B1.1 rather than as a separate refactor.
