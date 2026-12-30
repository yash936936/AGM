## DBG-032 — Memory and handoff API operations were absent from the metadata audit stream — 2026-12-30

**Finding:** The existing append-only `agm_admin_audit` table recorded connection create/test/delete only (D-067/D-068). Successful memory reads, writes, corrections, deletes, active-context assembly and handoff operations had no request-level metadata audit row.

**Fix:** D-074 adds a strict action and metadata allowlist. The API records generated item/packet identifiers or the literal `collection`, action, actor, tenant/project and minimal outcome metadata. Queries, entity/attribute names, memory values/text, task state, prompt context, request bodies, endpoints and credentials are excluded. Memory mutations and their audit append share one SQLite transaction; failed audit append rolls back the mutation. Read operations append before returning their data.

**Verification:** Added REST tests for the memory/handoff operation matrix, content-canary exclusion and write rollback when audit append fails. Exact-head CI pending; local pytest NOT RUN under docs/script.md. Audit retention remains an open operational requirement. G2 remains closed.

---

