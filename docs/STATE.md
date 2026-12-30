# State — AGM prototype

Last updated 2026-12-30. Entry point: context.md.

## Baseline
- Default branch `main`: `d632bef4c7ce3d50c8903cbc9c109b36258863e2`.
- PR #86 targets main from `integration/comparative-baselines-main`; open, mergeable and unmerged. `feature/nvidia-mcp-integration` is based on its current head and carries the NVIDIA dashboard theme plus D-073/MCP Batch 1 work.
- Exact code-head run #1206 on `3ffb61c576de4ed0b23b9de73c1a42e1dee3075a` passed UI build, frontend component/browser tests, repository hygiene, all eight Ubuntu/Windows Python 3.11–3.14 jobs, REST smoke and package inspection. Retrieval benchmark workflow skipped.
- No independent PR review exists. The `@codex review` request failed because review usage limits were reached. Explicit owner authorization is still required before merge.
- Local pytest and host development commands are NOT RUN under `docs/script.md`.

## Comparative retrieval baselines
- PR #86 integrates fixture-only in-memory BM25, AGM HashEmbedder cosine (`hash-256-v1`) and whole-log-in-context upper bound into the paired runner.
- These are not production SQLite FTS, semantic sentence embeddings or production retrieval. Lifecycle labels are replayed independently from fixture data.

## Synthetic regression corpus
- D-072 defines a deterministic 64-case corpus, eight cases each for cross-session recall, relevance, abstention, correction, deletion, revocation, expiry/pinned retention and tenant/project isolation.
- Generator: `scripts/build_synthetic_eval_cases.py`; frozen fixture: `examples/benchmark_acceptance.synthetic.v2.jsonl`.
- Exact-head CI run #1206 passed. On Ubuntu/Python 3.14, flat and graph each passed 64/64 cases with 1.000 expected-value recall, 1.000 abstention accuracy and zero forbidden-value leaks. Flat retrieval p95 was 1.2268 ms; graph p95 was 2.1120 ms. Synthetic diagnostic only.
- Keyword, BM25, HashEmbedder vector-only and whole-log fixture baselines each passed 48/64, with 1.000 recall, 0.75 abstention accuracy and zero forbidden-value leaks. The report is aggregate-only.
- Aggregate report artifact ID `18193228413` from run #1206; expires 2027-01-12.
- DBG-031 fixed evaluator timestamp updates for multiple timestamped memories; regression coverage and exact-head CI passed.

## Retrieval and evidence gates
- Prior paired synthetic Batch 1 result on PR #79 and D-072 remain synthetic-only evidence under D-007; they do not establish H1–H7 or close G1.
- G1 real-history evaluation is blocked until the owner freezes 20–40 de-identified, consented cases locally under private `eval/real/`. Raw histories must not be uploaded or committed.
- Independent MCP host acceptance remains NOT VERIFIED. Use a named host, disposable synthetic data and sanitized evidence.

## Security and deployment
- API-key scopes, tenant/project scoping, parameterized SQL, core redaction/quarantine and loopback-only binding remain invariants.
- Independent security/privacy review, complete route × tenant/project/ID-guessing matrix, remaining key lifecycle work and G2 remain open.
- No remote binding or public backend deployment before independent review and owner approval.


## Dashboard design
- Applied the uploaded NVIDIA design reference to `DESIGN.md`, exported tokens and a dedicated `nvidia-theme.css` loaded by the React entry point. The existing page/navigation/API workflows and product copy are preserved. NVIDIA-EMEA is proprietary; Inter/Arial/system sans-serif are the documented fallback.
- Exact-head run #1228 passed UI type-check/build, component tests and all four Playwright tests after fixing the 768px footer overflow (DBG-034). Python 3.11 reported 391 passed and one assertion-only failure (DBG-035); the assertion was corrected and the full matrix rerun is pending.

## MCP integration (D-069, D-070, D-073)
- D-073 approves STDIO as the default, Streamable HTTP as the only planned optional remote transport, and OAuth 2.1 as the preferred remote authentication design. Static bearer fallback is not approved.
- Added transport-neutral `MCPConfig`: STDIO default; loopback-only host validation; HTTPS issuer validation for future Streamable HTTP. The CLI remains STDIO-only and fails closed if HTTP is selected.
- Existing five MCP tools remain thin AgmClient/REST wrappers. Existing STDIO behavior is intended to remain compatible; exact-head tests are pending.
- Detailed OAuth issuer/claims mapping, token lifecycle, credential metadata and deployment policy require a follow-up numbered decision. No HTTP listener, token issuer/API or dashboard credential manager exists.
- Dashboard MCP guide remains read-only under D-070. Independent host acceptance NOT VERIFIED.
- G2 remains closed; non-loopback binding and remote deployment are prohibited.

## Next
1. Obtain an independent review of PR #86 and explicit owner merge authorization.
2. Complete independent MCP host acceptance using disposable synthetic data; keep AGM loopback-only.
3. Obtain 20–40 owner-frozen real-history cases for Batch 2 and decide G1. Keep G2 closed until independent security review passes.
