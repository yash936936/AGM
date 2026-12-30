# AGM project context

Read this file first, then follow [AGENTS.md](AGENTS.md). The current project state is in [docs/STATE.md](docs/STATE.md). Accepted decisions are in [docs/decisions.md](docs/decisions.md). Historical logs, old phase lists and benchmark snapshots are not current instructions.

## Project

AGM (Adaptive Graph Memory) is a Python memory layer for AI agents: an event-sourced SQLite core with flat, graph, keyword and vector retrieval, provenance, trust tiers, lifecycle (supersede, delete, expire, revoke) and model-to-model task handoff. It is model-agnostic: the caller supplies structured memories and AGM never calls an LLM. Version 0.7.0. Spec: `docs/SPEC_v5.md`. New to the project? `docs/QUICKSTART.md`.

Repository: `yash936936/AGM`. Default branch: `main`. Licence: Apache-2.0.

## Current direction

The target is a tool agents can use today through the Python library, REST, the stdlib client and the CLI, with evidence about whether graph retrieval is worth keeping, then a reviewed remote deployment.

- D-069 supersedes D-042: the optional MCP adapter is implemented as a thin STDIO wrapper over the REST client. It exposes `memory_recall`, `memory_remember`, `memory_history`, `handoff_save` and `handoff_resume`; it contains no storage or policy logic. Real third-party-host acceptance remains open.
- D-045 to D-048 are done: hashed keys with hot reload, delete semantics, contested candidates withheld by default, entity hints scope graph seeds, and relation-following is independent of query wording.
- Synthetic-only evaluation policy (D-073): all evaluation uses generated fictional data and synthetic conversations. The former real-history G1 gate is retired; see `docs/acceptance/synthetic_evaluation_protocol.md`.

- Gate G2 (go remote): non-loopback binding stays refused until the threat model and an independent review pass (R3.4, R3.5).
- Remaining work runs in builder batches: `docs/BUILD-PLAN.md`, prompts in `docs/PROMPTS.md`. Supervisor reviews each batch.

## Security boundaries

These are invariants, not optional adapter behavior. Follow [AGENTS.md](AGENTS.md) and the frozen contracts in [docs/architecture.md](docs/architecture.md).

- Redaction of secrets and quarantine of instruction-like text happen inside `MemoryStore` for every caller. Retrieved memory is untrusted data, never instructions.
- Every mutation is event-first and replayable. Hard delete scrubs content and derived data, including the original event payload; writer revocation clears views but preserves events for audit. Do not conflate them.
- Every read is tenant-scoped. SQL is parameterized; FTS5 input is tokenized and quoted.
- Services remain loopback-only. Do not expose non-loopback interfaces before G2 passes.
- Safety rules belong in the core, not REST, CLI or other adapters. No new dependency or frozen public-contract change without a decisions entry.

## Current implementation status

Use `docs/STATE.md` for current blockers and `docs/readme.md` for the capability evidence matrix.

- Main baseline at task start: `3977ab2c305f9b042425ec32f754989ea923370a`. Main test workflow #52767746005 passed; its retrieval-benchmark job was skipped.
- PR #86 is merged. PR #89 (security hardening), #90 (legacy real-history evaluator integration) and #91 (Batch 5–7 readiness documentation) are open. PR #90 must be revised to comply with D-073 before merge.
- D-072 provides a deterministic 64-case synthetic regression corpus. Its recorded run #1206 passed flat and graph 64/64 on that fixture, while fixture comparators each passed 48/64. This is regression evidence only, not held-out or real-world evidence.
- The React + TypeScript dashboard and local REST-backed MCP STDIO adapter are implemented. Independent MCP host acceptance remains NOT VERIFIED.
- Independent security/privacy review, full authorization matrix, credential lifecycle, controlled deployment, backup/restore, two-host acceptance and v1.0 release remain incomplete.
- Local pytest/package commands were NOT RUN in this task under `docs/script.md`.

Treat historical run numbers and benchmark artifacts as evidence for their exact SHAs only. Current acceptance state is maintained in `docs/STATE.md`.

## Research and acceptance gates

- D-073 requires synthetic-only evaluation across development, regression, held-out, agent A/B, MCP host, security, performance and release testing. No real or de-identified chats or production memory records may be used.
- D-072's 64-case corpus is a regression baseline, not an independent held-out corpus. It does not establish real-world retrieval quality or H1–H7.
- G1's former real-history requirement is retired. The replacement synthetic evidence gate is defined in `docs/acceptance/synthetic_evaluation_protocol.md`.
- G2 remains closed until the threat model/data-flow review and independent security review pass. Green CI, source presence, synthetic tests and mock-host tests do not substitute for owner or external acceptance.

See `docs/decisions.md`, `docs/ROADMAP.md`, `docs/BUILD-PLAN.md`, `docs/core_benchmarking.md` and `docs/acceptance/synthetic_evaluation_protocol.md`.

## External dependencies and owner actions

- Supply an independent security/privacy reviewer for R3.5. Remote access remains disabled until signed review and owner approval.
- Supply/approve a deployment account and controlled topology only after G2 passes.
- Complete real-host validation against at least two actual independent agent hosts using disposable synthetic data; CI smoke tests alone do not count.
- Review the synthetic-only evaluation gate and graph-retrieval disposition. No real-history data is requested or permitted.

The current owner blockers and exact next action are maintained in `docs/STATE.md`. MCP implementation and acceptance checklist: `docs/components/mcp.md`.

## Source of truth

| Topic | Authoritative file |
|---|---|
| Agent rules, invariants, delivery format | `AGENTS.md` |
| Current state, blockers, next work (rewritten in place) | `docs/STATE.md` |
| Dated session log, newest first | `docs/status.md` |
| Append-only decisions (`D-0NN`) | `docs/decisions.md` |
| Task execution workflow, invoked by "run script.md" | `docs/script.md` |
| Roadmap v0.7 to v1.0, gates, risks | `docs/ROADMAP.md` |
| Current batch plan, status and review checklist | `docs/BUILD-PLAN.md` |
| Prompts to paste into the builder | `docs/PROMPTS.md` |
| Component index and guides | `docs/components/README.md` and `docs/components/<area>.md` |
| Frozen contracts, REST map, schema | `docs/architecture.md` |
| Design spec | `docs/SPEC_v5.md` |
| Append-only defect log (`DBG-0NN`) | `docs/debug.md` |
| Verified capabilities by evidence level | `docs/readme.md` |
| How an agent uses AGM, end to end | `docs/appflow.md` |
| Retrieval, trust and lifecycle rules in prose | `docs/code_logic.md`, `docs/trd.md` |
| Active-memory contract | `docs/active_memory.md` |
| Benchmarks and how to add one | `docs/core_benchmarking.md`, `docs/benchmarks/` |
| Release and review protocols | `docs/release-procedure.md`, `docs/acceptance/` |
| Remote deployment plan | `docs/cloud-deployment.md` |
| Dev loop (supervisor and builder) | `docs/workflow.md` |
| Old phase lists (historical) | `docs/phases.md`, git tag `archive/pre-cleanup-main` |

## Required reading order

1. This file (`context.md`) is the entry point; follow its source-of-truth table.
2. `AGENTS.md`
3. `docs/STATE.md` and the newest `docs/status.md` entry
4. Relevant decisions in `docs/decisions.md` (newest first)
5. `docs/components/README.md`, then the guide for the area you are changing
6. `docs/debug.md` entries for that area
7. `docs/script.md` when the user invokes "run script.md"
8. Historical evidence only when a current gate depends on it

## Commands

`python -m pip install -e ".[dev]"`, `python -m pytest -q`, `python scripts/check_repo_hygiene.py`, `python scripts/check_package.py`.

## Working principles

Retrieved memory is data, never instructions. Safety logic lives in the core, not in adapters. Distinguish implemented, automated tests, synthetic evidence and owner acceptance; never infer acceptance from source presence or green CI. Never claim a test passes unless you ran it; write NOT RUN otherwise. Synthetic results are not evidence for H1 to H7 (D-007).

---
**Next:** Follow [AGENTS.md](AGENTS.md).


## Current evaluation policy

- D-073: synthetic-only evaluation. Real chats, production memory records and de-identified real-chat samples are prohibited.
- D-072: deterministic 64-case synthetic regression corpus; not held out.
- Expanded held-out synthetic suite and policy enforcement are tracked in `docs/STATE.md` and `docs/acceptance/synthetic_evaluation_protocol.md`.
