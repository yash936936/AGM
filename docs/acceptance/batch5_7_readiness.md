# Batch 5–7 readiness record

Last checked: 2026-12-31. This is a gate-tracking record, not authorization to deploy or release.

## Batch 5 — Remote deploy and host acceptance

**Status: BLOCKED at G2.**

| Work item | Status | Evidence / blocker |
|---|---|---|
| R3.5 independent security/privacy review | blocked | `docs/acceptance/security_privacy_review_checklist.md` says review NOT performed. No reviewer, pinned reviewed SHA or signed disposition is recorded. |
| R3.6 controlled deployment | blocked | G2 is closed. No provider/topology decision, remote listener, persistent disk, backup/restore test or key-rotation drill is approved or evidenced. |
| R4 OpenAPI and CI drift check | pending | No checked-in OpenAPI file/drift workflow was confirmed in the current tracked tree. Must be implemented and verified after the prerequisite gate and contract review. |
| R4 host guides and two-host acceptance | blocked | `docs/acceptance/third_party_host_validation.md` remains NOT VERIFIED. No named independent host/version evidence exists. |

Required order:
1. Independent reviewer records a pinned SHA, scope, findings, retest evidence and signed disposition.
2. Resolve owner decisions for credential expiry/rotation, audit retention, deployment provider, topology, ingress trust and data retention.
3. Only after G2 passes, implement R3.6 for a single instance, HTTPS ingress, persistent storage and single-writer operation.
4. Test backup/restore and key rotation using disposable synthetic data.
5. Add OpenAPI drift checks and per-host setup guides.
6. Run and review two named independent host matrices. Keep all host evidence sanitized.

No non-loopback bind, tunnel, public listener or production data is permitted before G2.

## Batch 6 — Release

**Status: BLOCKED.** The repository currently declares version 0.7.0 in `pyproject.toml`. The changelog and local release procedure exist, but no v1.0.0 tag, GitHub release, PyPI publication or Docker artifact exists.

| Release gate | Status | Evidence |
|---|---|---|
| Exact release-commit CI and package inspection | pending | Existing PR CI is not release-commit evidence. Must run against the final accepted release SHA. |
| Held-out real-history evaluation or documented waiver | blocked | G1 remains blocked pending 20–40 owner-frozen, de-identified, consented cases. Any waiver must name the accountable risk owner. |
| Independent security/privacy review | blocked | R3.5/G2 is unsigned. |
| Real third-party-host integration | blocked | No reviewed evidence from two independent hosts. |

Do not change the package version, create a release tag, publish to PyPI, or claim v1.0 readiness until all gates have explicit PASS or owner-approved WAIVED dispositions. A waiver must identify the risk owner and residual risk.

## Batch 7 — Optional integrations

**Status: DEFERRED.** MCP STDIO already exists under D-069 and is tracked separately for real-host acceptance. Remaining R6 options are teams/roles and PostgreSQL/pgvector.

Reopen Batch 7 only when one of the documented triggers is evidenced:
- A team customer or committed team workflow requires workspace membership and role permissions.
- Measured multi-instance or storage scale requirements justify a PostgreSQL migration.

Before implementation, define scope, data migration, tenant/role semantics, parity and rollback tests, and record an owner-approved decision. Do not add integrations merely to fill the batch.

## Verification record

- PR #89 exact head `b73389d5b820252af76153a5354b28a31a0fa79e`: tests run #1281 passed; security audit #104 passed.
- PR #90 exact head `17edf5f48fa0194da0f62aed5720fe6ac49a44cf`: tests run #1284 passed.
- The separate retrieval-benchmark job was skipped in both test runs.
- Local pytest, local package build, deployment, backup/restore, key rotation and real-host tests: NOT RUN.
- No secrets, real histories or production data were used.
