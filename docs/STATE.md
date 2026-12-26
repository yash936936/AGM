# State — AGM prototype

Last updated 2026-12-27. Entry point: [context.md](../context.md).

## Where we are

AGM remains a v0.7.x local-only prototype. The current main baseline includes PR #70 squash merge `9ddc443`; see the latest main commit for the full SHA. The dashboard PR #68 is merged as d1dbf58. Static Vercel hosting does not make the loopback API remotely reachable and does not pass G2.

## UI follow-up execution

- Phase A: PR #70 merged as `9ddc443`. Exact-head run #945 passed all eight Python jobs and ui-build. Codex reviewed the exact head with no findings. Vercel preview failed due to the account daily deployment quota; this does not affect CI. Live two-user backend isolation remains unverified.
- Phase B: PR #71 is open and requires exact-head CI after four Codex findings were fixed. The editor prevents cross-entity supersede, excludes contested rows from correction, separates draft/replacement fields, and requires a manually entered reason. Session lifecycle and handoff save/resume/readback already exist. No packet-list endpoint exists. Active proposal execution remains advisory under D-044.
- Phase C: blocked. The current API exposes entity history and retrieval-derived graph results, not raw event records or a full graph edge list. New tenant-scoped contracts and an accepted decision are required before implementation.
- Phase D: blocked. Automatic model-turn integration and proposal mutation need an owner-approved model-agnostic architecture and host authorization design. D-044's advisory review remains non-authorizing.
- Phase E: responsive checks now cover phone/tablet/desktop widths, semantic landmarks, labels and keyboard focus; the responsive smoke tests are implemented; exact-head verification is pending. This is a smoke check, not a full WCAG audit. Real-history performance, redacted operational monitoring, real-host acceptance and remote deployment remain unverified or blocked by owner actions. G2 stays closed.

## Batch 1 and evidence gates

Batch 1 retrieval acceptance remains NOT ACCEPTED. Final-head paired benchmark evidence and the unanswerable-correctness threshold remain open. Synthetic results are diagnostic only.

Batch 2 / G1 is blocked until the owner freezes 20–40 de-identified, consented cases locally under private eval/real/. Raw histories must not be committed or uploaded.

G2 remains closed pending the threat model/data-flow review and independent security/privacy reviewer sign-off. Remote binding remains refused. Third-party host validation and production remote deployment are not verified.

## Open blockers

- UI Phase A: PR #70 merged as `9ddc443`; live backend two-user isolation is unverified.
- UI Phase B: PR #71 open; fix and revalidate four review findings, then run exact-head UI build, Vitest, Playwright and Python matrix.
- UI Phase C: accepted tenant-scoped event and graph-edge API contracts.
- UI Phase D: owner-approved agent integration and authorization decision.
- UI Phase E: owner-frozen real-history cases, independent security reviewer, accessibility/monitoring evidence and two real hosts.
- R2.2–R2.4 / G1: owner-frozen private real-history cases and aggregate-only evaluation.
- R3.5 / G2: independent security/privacy reviewer and sign-off.
- R3.6 / R4: controlled deployment account, backup/restore and two real-host acceptance, only after G2.

---
**Next:** Return to [context.md](../context.md) before starting a new task.
