# State — AGM prototype

Last updated 2026-12-31. Entry point: context.md.

## Baseline and PRs
- Default branch `main`: `3977ab2c305f9b042425ec32f754989ea923370a`.
- PR #89 (Batch 4 security hardening) is open and unmerged at `b73389d5b820252af76153a5354b28a31a0fa79e`. Exact-head tests run #1281 passed; security audit #104 passed. No independent review is recorded.
- PR #90 (Batch 2 evaluator integration) is open and unmerged at `17edf5f48fa0194da0f62aed5720fe6ac49a44cf`. Exact-head tests run #1284 passed.
- Both exact-head test runs passed UI build, component/browser tests, repository hygiene, REST smoke, package inspection and all eight Ubuntu/Windows Python 3.11–3.14 jobs. The separate retrieval-benchmark workflow was skipped. Local pytest NOT RUN under docs/script.md.

## Retrieval evidence
- D-072 synthetic 64-case fixture is diagnostic only. It does not establish H1–H7 or close G1.
- G1 remains blocked until 20–40 de-identified, consented real-history cases are owner-frozen locally under private `eval/real/`. No raw histories may be uploaded or committed.
- Batch 3 scale/storage work remains blocked on G1 evidence.

## Security and MCP
- PR #89 contains Batch 4 hardening, D-074 metadata-only memory/handoff audit and D-075 handoff project isolation. It also contains a design-only local API key lifecycle proposal.
- R3.5 independent security/privacy review has NOT been performed. The reviewer checklist is unsigned; G2 remains closed.
- Key expiry/rotation and managed credential decisions remain pending. Audit retention policy remains open.
- STDIO MCP under D-069 remains implemented; independent real-host acceptance is NOT VERIFIED. The MCP transport/credential proposal is not accepted.
- No remote binding, public backend deployment, Streamable HTTP transport or dashboard credential manager is authorized.

## Batch 5–7
- Batch 5 R3.6/R4 is blocked by G2, reviewer sign-off, owner deployment decisions and real-host availability. No remote deployment or host acceptance has been performed.
- Batch 6 R7 is blocked: release gates 2–4 are not satisfied. No v1.0.0 tag, GitHub release, PyPI publication or Docker artifact exists.
- Batch 7 R6 optional teams/roles and PostgreSQL work is deferred; no documented team-customer or multi-instance scale trigger exists.

## Next
1. Obtain an independent security/privacy reviewer and signed R3.5 disposition.
2. Resolve key lifecycle and audit-retention owner decisions.
3. After G2 passes, select deployment provider/topology and execute R3.6 backup/restore and rotation drills.
4. Validate two named independent hosts with disposable synthetic data.
5. Reassess release gates before any v1.0.0 tag or publication.
