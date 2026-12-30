# Real-history evaluation protocol retired

**Status: RETIRED by accepted owner decision D-073 (2026-12-31).**

This protocol must not be used. AGM evaluation uses synthetic data and synthetic conversations exclusively. Do not collect, import, upload, commit, freeze, or evaluate real chats, production memory records, personal histories, or de-identified real-chat samples.

The former 20–40 real-history dataset requirement and real-history G1 gate are retired. Use `docs/acceptance/synthetic_evaluation_protocol.md` for development, frozen regression and held-out synthetic evaluation.

This file is retained only as a historical pointer so old links do not silently imply approval. Any script or workflow still named "real history" is legacy and must not be run against real or de-identified data. The reusable evaluator implementation may be migrated to an explicitly synthetic-only interface with schema/policy enforcement and regression tests.

G2 remains independent: remote exposure still requires the threat model, qualified independent security/privacy review and owner approval.
