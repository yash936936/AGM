# State — AGM prototype

Last updated 2026-12-30. Entry point: context.md.

## Baseline

- Default branch: `main`, current verified merge commit `d632bef4c7ce3d50c8903cbc9c109b36258863e2` (PR #83).
- PR #82 merged into main as `32ce360`; PR #83 merged as `d632bef`.
- Main CI run #1138 on its earlier exact SHA passed UI build and all eight Ubuntu/Windows Python 3.11–3.14 jobs; retrieval benchmark skipped. Security audit #30 is the latest main audit recorded before PR #83.
- PR #84 exact-head run #1187 on `112a64486c35d7cd885c8f3993213ca9e8898436` passed UI build and all eight Python matrix jobs. Retrieval benchmark skipped.
- PR #84 was merged into `batch2/keyword-report-output-rebased` after that branch had already merged into main via PR #82. Therefore PR #84's comparator changes are **not on main**. PR #86 carries those changes from a fresh main-based branch.
- Local pytest NOT RUN under `docs/script.md`.

## MCP adapter and dashboard

- Optional STDIO adapter over `AgmClient`; tools: `memory_recall`, `memory_remember`, `memory_history`, `handoff_save`, `handoff_resume`.
- Dashboard MCP page documents setup only; it does not launch or verify host processes, store credentials, or proxy MCP calls.
- PR #83 merged. Synthetic graph export is read-only and tenant-scoped; security/revocation fixes are included.
- Independent third-party-host acceptance remains NOT VERIFIED. Use `docs/acceptance/third_party_host_validation.md` with a named host/version, disposable synthetic data and sanitized evidence. Keep AGM loopback-only.

## Comparative baselines

- Existing keyword baseline is casefolded token overlap over fixture memories, not production SQLite FTS.
- PR #84 adds in-memory BM25, AGM `HashEmbedder` cosine ranking (`hash-256-v1`, not semantic embeddings), and whole-log-in-context as a high-context upper bound. Lifecycle operations are independently simulated from fixture labels, not production `MemoryStore`.
- Reports are aggregate-only and omit case IDs, prompts, memory text and retrieved values.
- PR #86 is open to bring these evaluation-only comparators to main. Latest exact-head run #52633226620 passed on `be72c95b5e3a5b96084397845a81a55bbe0139a9`: UI build and all eight Ubuntu/Windows Python 3.11–3.14 jobs. Retrieval benchmark skipped. Local pytest NOT RUN.

## Retrieval and evidence gates

- Batch 1 paired synthetic benchmark passed on PR #79 head `f1a9e8d`; synthetic evidence only under D-007.
- G1 real-history evaluation is blocked until the owner freezes 20–40 de-identified, consented cases locally under private `eval/real/`. Raw histories must not be uploaded or committed.
- No real-data evaluation or live agent A/B run has been performed. Batch 3 scale/storage follows the G1 decision.

## Security and deployment

- API-key scopes, tenant/project scoping, parameterized SQL, core redaction/quarantine and loopback-only binding remain invariants.
- Independent security/privacy review, complete route × tenant/project/ID-guessing matrix, remaining key lifecycle work and G2 remain open.
- No remote binding or public backend deployment before independent review and owner approval.

## Next

1. Owner review and explicit merge authorization for PR #86. Exact-head CI passed; retrieval benchmark skipped.
2. Complete independent MCP host acceptance with a named host and sanitized evidence; keep AGM loopback-only.
3. Obtain 20–40 owner-frozen, de-identified, consented real-history cases, then execute Batch 2 and decide G1.
4. Keep G2 closed until independent security/privacy review passes.
