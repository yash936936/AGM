# State — AGM prototype

Last updated 2026-12-31. Entry point: context.md.

## Baseline
- Default branch `main`: `3977ab2c305f9b042425ec32f754989ea923370a`.
- Main tests run #52767746005 passed. The retrieval-benchmark job was skipped, not passed.
- PR #89 (Batch 4 security), #90 (legacy real-history evaluator integration), and #91 (Batch 5–7 readiness) are open. PR #90 is incompatible with D-073 until revised to synthetic-only.
- PR #86 is merged; prior status text describing it as open is stale.
- Local pytest, package build and deployment commands were NOT RUN under docs/script.md.

## Accepted evaluation policy — D-073
- All evaluation uses synthetic data and synthetic conversations exclusively.
- Real chats, production memories, personal histories and de-identified real-chat samples are prohibited in local, CI, benchmark, MCP, security, performance, agent A/B and release evaluation.
- The former 20–40 real-history requirement and real-history G1 gate are retired.
- Protocol: docs/acceptance/synthetic_evaluation_protocol.md.
- D-072's 64-case corpus is a frozen regression baseline, not a held-out corpus and not evidence of real-world retrieval superiority.
- Seeded development/held-out generation, a three-corpus SHA-256 manifest builder and identity-disjoint split checks are implemented on PR #92; exact-head CI is pending. Independent generator-family validation, broader scenario diversity and aggregate held-out benchmarking remain.

## Current work ledger
| Priority | Loop | Status | Acceptance / blocker |
|---|---|---|---|
| P0 | D-073 synthetic-only policy and docs reconciliation | in progress | Policy, protocol and active docs implemented; legacy real-history CLI entry points fail closed; exact-head CI required |
| P0 | PR #90/#91 reconciliation | blocked | Comments posted. PR #90 requires branch/code revision; PR #91 requires state/docs reconciliation before either can merge |
| P1 | Expanded synthetic generator and held-out evaluation | in progress | Versioned scenarios, fixed seeds, lineage-safe split, schema/manifest tests, aggregate report |
| P1 | Batch 4 security review and isolation matrix | blocked | PR #89 CI is not independent review; qualified external reviewer and signed pinned-SHA disposition required |
| P2 | Retrieval/scale benchmark | pending | Synthetic scale workloads at 10k/100k/1M, baseline comparison and measured results |
| P2 | MCP host interoperability | blocked | Two actual independent hosts, named versions, disposable synthetic data and sanitized evidence |
| P2 | Credential lifecycle | blocked | Owner-approved design and independent review required; no credential architecture change authorized |
| P3 | G2 and controlled deployment | blocked | Independent review, owner topology/provider decisions and explicit G2 approval |
| P4 | v1.0 release | blocked | Release-commit CI, security sign-off, two-host evidence, package/artifact checks and explicit gate dispositions |

## Security and architecture
- Core redaction/quarantine, tenant/project scoping, parameterized SQL and loopback-only binding remain mandatory.
- D-070 remains binding for MCP transport; proposed Streamable HTTP and credential changes are not authorized.
- No remote listener, tunnel, public backend, credential manager, package publication or release tag before applicable gates pass.
- Independent security review is NOT PERFORMED. Two-host MCP acceptance is NOT VERIFIED.

## Verification evidence
- Main CI #52767746005: tests passed; retrieval-benchmark skipped.
- D-072 run #1206: 64/64 flat and graph on its defined synthetic regression corpus; comparators 48/64. Diagnostic only; do not present as held-out or production evidence.
- PR #89 exact-head tests #1281 and security audit #104 passed, but independent review remains outstanding.
- PR #90 exact-head tests #1284 passed, but benchmark skipped and its real-history workflow is superseded by D-073.
- PR #91 exact-head tests passed; documentation requires D-073 reconciliation.

## Next
1. Finish D-073 documentation and evaluator policy enforcement on this task branch.
2. Build a separate held-out synthetic suite and test all generated data lineage/schema constraints.
3. Continue safe Batch 4 code checks; obtain independent reviewer before G2.
4. Run two independent MCP hosts with synthetic data; do not expose remote services.
5. Reassess release gates only after the above evidence exists.
