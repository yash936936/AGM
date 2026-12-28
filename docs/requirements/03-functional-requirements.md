# Functional requirements

Priority: P0 needed for the local release, P1 should have, P2 optional or needs a decision.

## Safe writes and recovery (B1)

| ID | Requirement | Pri | Accepted when |
|---|---|---|---|
| FR-01 | One transition table governs memory status (B1.1) | P0 | `write` and `supersede` give the same outcome for the same trust, version, project, entity and attribute |
| FR-02 | Schema version and migrations (B1.2) | P0 | A database from the current release opens and replays on the new code |
| FR-03 | Backup, restore, export, import (B1.2) | P0 | Restore reproduces items, history and keys' tenant mapping; import rejects a bad file without partial writes |
| FR-04 | Permissions by scope, tier and project (B1.3) | P0 | A default agent cannot delete; a lower tier cannot delete higher-tier data; packets and aliases respect project |
| FR-05 | Recovery (B1.4) | P0 | Revoke restores the previous value; delete removes all copies of the text; retrying a deleted write gives a clear result |
| FR-06 | Input validation (B1.5) | P0 | Bad dates and session IDs are rejected; attribute case does not fork a fact; duplicate connection returns 409 |
| FR-34 | Conflicts between writers (B1.1) | P0 | A different writer at an equal or one-level lower tier cannot silently replace a value without the current version; it is held for review |
| FR-07 | Guard coverage (B1.5) | P0 | Handoff state is checked for injected instructions; the four missed secret formats are redacted |

## Retrieval (B2)

| ID | Requirement | Pri | Accepted when |
|---|---|---|---|
| FR-08 | Keyword search filters by tenant and project before the limit (B2.1) | P0 | Another tenant's data does not change your ranking |
| FR-35 | Library history hides quarantined text by default (B1.5) | P1 | Only an explicit review call returns it |
| FR-36 | Relevance gate for injected memory (B2) | P0 | An unrelated prompt gets nothing; recall on frozen questions is measured before and after |
| FR-09 | Abstain only for an exact stored attribute that is missing (B2.2) | P0 | The three phrasings from the audit return their facts; unanswerable rate is measured before and after |
| FR-10 | Browse and search entities (B2.3, B3.1) | P0 | Recent items and entity names are listed with paging |
| FR-11 | Aliases and near-match suggestions (B2.3) | P1 | A near name is suggested, never merged silently |
| FR-12 | Optional sentence embedder and re-embed (B2.4) | P1 | Vectors from two models are never compared |
| FR-13 | "Why this result" | P1 | Each result shows score parts and path; abstention shows its reason |
| FR-14 | Cached vectors and indexed delete (B2.5) | P1 | Meets the performance targets |

## Workflows (B3)

| ID | Requirement | Pri | Accepted when |
|---|---|---|---|
| FR-15 | Review inbox (B3.2) | P0 | Contested and quarantined items can be listed, accepted, rejected; each action is audited |
| FR-16 | Handoff list, open, delete, stored readback (B3.3) | P1 | A packet can be found again after a restart |
| FR-17 | Sessions linked to writes (B3.4) | P2 | A session shows what was written in it |
| FR-18 | Expiry and archiving in REST, CLI, UI (B3.5) | P1 | A preview precedes any change |
| FR-19 | Audit of write, delete, revoke (B3.6) | P0 | Entries say who and what ID, never the memory text |
| FR-20 | Revoke in CLI and UI (B3.7) | P1 | Shows the affected count and asks for confirmation |
| FR-21 | Event timeline (B3.8) | P1 | Shows events for the caller's scope without raw secret payloads |
| FR-22 | Graph edges and view (B3.8) | P2 | Built only if graph retrieval wins the comparison |
| FR-23 | Obsidian export (B3.9) | P2 | Available from CLI and REST, scoped to the project |
| FR-24 | Agent-key management replaces connection records (B3.10) | P1 | Create, list, rotate, revoke keys; or the screen is removed |

## Usability and integration (B4, B5)

| ID | Requirement | Pri | Accepted when |
|---|---|---|---|
| FR-25 | `agm up` serves API and dashboard from one local address (B4.1) | P0 | The dashboard works with no Node server and no CORS |
| FR-26 | Clear errors and states (B4.2) | P0 | Server detail and retry time are shown; contested and quarantined writes are not shown as success |
| FR-27 | Correct agent instructions (B4.3) | P0 | Every printed command runs |
| FR-28 | Automatic retrieval hook, installed by `agm connect` (B4.4) | P0 | A new session receives relevant memory; a stopped server never blocks the prompt |
| FR-29 | Assisted write hook (B4.4) | P2 | Only explicit, structured facts are written |
| FR-30 | Thin MCP wrapper over REST (B4.5), built, decision D-069 | P1 | Passes in a real MCP host; no delete or supersede tool |
| FR-31 | README and quickstart around one journey (B4.6) | P0 | A new user finishes T11 from them |
| FR-32 | Propose, confirm, execute over REST and UI (B5.1) | P2 | Needs a decision; nothing changes without explicit confirmation |

## Later (B6)

| ID | Requirement | Pri | Accepted when |
|---|---|---|---|
| FR-33 | Key expiry, HTTPS deployment, shared storage, multi-user | P2 | Threat model and independent review pass first |
