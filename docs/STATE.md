# State — AGM prototype

Last updated 2026-12-27. Entry point: [context.md](../context.md).

## Where we are

AGM remains a v0.7.x local-only prototype. PR #68 is merged as `d1dbf58`; PR #70 is merged as `9ddc443`. The dashboard is a static frontend for the loopback-only API. Vercel hosting does not make the local API remotely reachable and does not pass G2.

## UI visual design

The dashboard follows the xAI-inspired specification in repository-root `DESIGN.md`. Exported CSS variables live in `ui/src/design-tokens.css`; `ui/src/xai-theme.css` loads after the base stylesheet. Inter and system monospace are the documented local fallbacks. No remote font requests are made.

## UI follow-up PRs

| PR | Scope | Current head | CI |
|---|---|---|---|
| #71 | Phase B memory lifecycle workflows and CI trigger/concurrency correction | latest Phase B branch head | Exact-head CI queued; not verified |
| #72 | xAI-inspired dashboard design system, stacked on #71 | rebased on latest #71 head | Exact-head CI pending; not verified |
| #73 | Scoped retrieval reads and SQLite indexes | `21b08e09` | PR run #1032 and push run #1031 queued; benchmark pending |

- Phase A (#70): merged. Exact-head run #945 passed eight Python jobs and ui-build. Live two-user backend isolation remains unverified.
- Phase B (#71): implemented against existing REST contracts. Writes require loaded entity history and cannot silently replace a current same-entity/attribute fact with a different value. Corrections use the reason-required supersede operation. Session/handoff save, resume and readback exist; no packet-list route exists. D-044 keeps proposal review advisory.
- xAI design (#72): near-black/monochrome theme and token sheet implemented. Translucent colors use named tokens, tablet sidebar/content offsets align, and Playwright asserts their geometry. Exact-head CI and browser validation remain pending.
- Retrieval (#73): scope-first indexes and tenant-scoped alias reads are implemented. Cross-tenant alias regression coverage is added and review threads are resolved. No latency, recall or storage improvement is claimed until comparable measurements run.

## UI contracts and blockers

- Phase C raw events/full graph: blocked on accepted tenant-scoped REST contracts; the current API exposes entity history and retrieval-derived graph data only.
- Phase D automatic model-turn integration and proposal mutation: blocked by D-044 and the need for an owner-approved model-agnostic architecture and host authorization design.
- Phase E real-history, accessibility, monitoring and real-host acceptance: unverified or blocked by owner actions. Current Playwright checks are mocked smoke tests, not a full WCAG audit.
- Vercel deployment checks for the newer UI branches have been blocked by the account daily deployment quota; this is separate from app CI.

## Retrieval evidence gates

Batch 1 remains NOT ACCEPTED. Final-head paired benchmark evidence and the unanswerable-correctness threshold remain open. Synthetic results are diagnostic only.

Batch 2 / G1 is blocked until the owner freezes 20–40 de-identified, consented cases locally under private `eval/real/`. Raw histories must not be committed or uploaded.

G2 remains closed pending the threat model/data-flow review and independent security/privacy reviewer sign-off. Remote binding remains refused. Third-party host validation and production remote deployment are not verified.

## Current CI queue

The old duplicate runs #974, #966 and #965 have completed, and main run #986 has completed. PR #71 contains a push-to-main filter and workflow concurrency group, but this correction is not active on main until #71 merges. The latest #71 exact-head CI remains queued; #72 needs a rebase after #71 merges; #73's latest PR and push runs remain queued, including the retrieval benchmark. None is acceptance evidence yet.

## Next

Poll exact-head CI and fresh Codex reviews. Merge #71 only after checks/review pass, then retarget and validate #72, and rebase/validate #73 before merging. Keep Batch 1, G1 and G2 open until their separate evidence and owner gates pass.
