# AGM roadmap: build first, then test

Prepared by Claude · 28 December 2026 · based on the audit of commit `25d16b8` and the repo’s `docs/ROADMAP.md`

## How this plan works

Stages B1 to B5 build everything that is missing or half-built. Stages T1 to T11 then test it, one at a time. B6 (remote access) stays optional.

**My disagreement, once.** Testing only at the end is the riskier model. Many features sit on the same write path, so a mistake in B1 can surface months later inside five features. One cheap guard keeps your model intact: run the existing 340 tests after each item. It adds minutes and writes no new tests.

**Size.** S is up to 1 day, M is 2 to 4 days of focused work. Building comes to about 45 to 85 days, and testing with fixes perhaps 15 to 25 more. That is roughly 12 to 22 weeks full-time, or about double at 10 hours a week. These are rough estimates. Your current roadmap estimates 6 to 8 weeks full-time to v1.0, so building everything is a much bigger commitment.

## What I suggest adding

New ideas beyond the audit’s bug list, in order of value:

1. **Automatic agent integration.** Hooks that retrieve before each turn, for example in Claude Code. Today nothing makes an agent use AGM.
2. **One command, `agm up`,** that serves the API and the built dashboard from the same local address. It makes the dashboard work without opening CORS or binding remotely.
3. **A review inbox** for contested and quarantined memories.
4. **Browse and search entities,** with “did you mean” for near-matching names.
5. **Backup, restore, export and import,** plus a schema version number.
6. **“Why this result”:** show score parts, the path followed and the reason for abstaining.
7. **A thin MCP wrapper over the REST API.** You removed MCP (decision D-042), so this reverses a choice. Do it only if the hooks and CLI are not enough.

I would not add LLM extraction inside AGM, more ranking weights or PostgreSQL yet. None has evidence behind it.

## Before building: two things to do

- **Write 20 to 40 real questions from your own use, with expected answers, and freeze them** (your R2.2). If you write them after changing retrieval, you will tend to write questions it already answers.
- **Decide three scope changes** that your current roadmap blocks: REST execution of approved memory actions, a new host integration, and the MCP wrapper. Record each in `docs/decisions.md`.

## Build stages

### B1. Foundation: safe writes and recoverable data

Do this first, because later features call these paths.

| ID | Build | Size | Done when the code |
| --- | --- | --- | --- |
| B1.1 | One transition table for memory status; route `write` and `supersede` through it | M | Applies the same trust, project, entity and version rules on both paths |
| B1.2 | Schema version, migrations, backup and restore | M | Upgrades an old database and restores a backup |
| B1.3 | Permissions: no delete by default, project checks on packets, project-scoped aliases | M | Checks tier, project and scope on each action |
| B1.4 | Recovery: revoke restores the old value, delete scrubs all copies, idempotency survives delete | M | Leaves a current value after revoke and no deleted text |
| B1.5 | Input checks: dates, attribute case, session IDs, handoff guard, more secret patterns, 409 for duplicates | M | Rejects bad input with a clear message |

### B2. Retrieval

| ID | Build | Size | Done when the code |
| --- | --- | --- | --- |
| B2.1 | Filter by tenant and project inside keyword search | S | Ranks only the caller’s own rows |
| B2.2 | Replace guessed attribute slots: abstain only on an exact stored attribute, otherwise just boost | M | Answers ordinary phrasing |
| B2.3 | Entity listing, aliases management and near-match suggestions | M | Keeps `x` and `x-staging` apart |
| B2.4 | Optional sentence embedder with a re-embed command | M | Never mixes vectors from two models |
| B2.5 | Cached vectors; delete without reading the whole event log | M | Avoids a full reload on each query |

B2.2 has a real trade-off. Abstaining less will answer more ordinary questions and may also answer more unanswerable ones. T5 must measure both.

### B3. Finish the half-built features

| ID | Build | Size |
| --- | --- | --- |
| B3.1 | Endpoint and screen for recent memories and entities | S |
| B3.2 | Review inbox: accept, reject or release contested and quarantined items | M |
| B3.3 | Handoffs: list, open, delete, stored readback result | M |
| B3.4 | Sessions linked to the memories written in them | M |
| B3.5 | Expiry and archiving in REST, CLI and UI | M |
| B3.6 | Audit entries for write, delete and revoke | S |
| B3.7 | Revoke in CLI and UI | S |
| B3.8 | Real event timeline and graph edges endpoints, with screens | M |
| B3.9 | Obsidian export in CLI and REST | S |
| B3.10 | Connections: turn into real agent-key management, or remove the screen | M |

Your roadmap’s graph decision (G1) is still open. Run your frozen questions against flat and graph retrieval before starting B3.8. If graph does not win, skip the graph screen.

### B4. Usability and integration

| ID | Build | Size |
| --- | --- | --- |
| B4.1 | `agm up`: API and dashboard from one local address | M |
| B4.2 | Show server error messages, retry time, and correct states for quarantined and contested writes | M |
| B4.3 | Fix the printed agent instructions | S |
| B4.4 | Agent hooks for automatic retrieve and write | M |
| B4.5 | Thin MCP wrapper, only if approved | M |
| B4.6 | Rewrite README and quickstart around one user journey | S |

### B5. Active memory, end to end

| ID | Build | Size |
| --- | --- | --- |
| B5.1 | Propose, confirm and execute over REST and in the dashboard, using your reference host’s rules | M |

**Build freeze:** after B5, add no features until T1 to T11 are finished.

## Test stages, one at a time

Finish and fix each stage before starting the next. After any fix, rerun T1.

| Order | Test | Pass when |
| --- | --- | --- |
| T1 | Existing Python, UI and browser tests | All pass |
| T2 | Every state transition, allowed and refused | No path skips a rule |
| T3 | Isolation: each route across tenant, project, scope and tier | No read, change or delete crosses a boundary |
| T4 | The audit’s findings, C1 to C4 and H1 to H8 | None reproduces |
| T5 | Retrieval on your frozen questions, flat against graph | Meets a margin you set before running; unanswerable correctness at least 0.80 |
| T6 | Data safety: delete, revoke, replay, migration, backup and restore | Restored data matches; deleted text is gone from the database |
| T7 | Bad input, secrets and injected instructions | Rejected, redacted or quarantined; no 500 errors |
| T8 | Every error screen and empty state | Each says what failed and what to do |
| T9 | Two users and two agents at once | No lost writes, silent overwrites or lock errors |
| T10 | 1,000, 5,000 and 10,000 memories | 95th percentile under a target you set beforehand |
| T11 | Clean machine: the full journey with a real agent | Someone else completes it from the README alone |

**Release when** T1 to T11 pass on the same commit.

## B6. Remote access (optional, later)

This covers key expiry, HTTPS deployment, shared storage and multi-user hosting. Start it only after the local release, and keep your existing gate: a threat model and an independent security review before any non-local binding.

## If time runs short

Build B1, B2.1, B2.2, B3.1, B3.2, B4.1, B4.2, B4.3 and B4.4, then test those. That gives a safe, usable single-user product in about half the time or less. Cut graph screens, connections, Obsidian export, the MCP wrapper and active memory first.
