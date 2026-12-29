# State — AGM prototype

Last updated 2026-12-30. Entry point: context.md.

## Baseline
- Default branch `main`: `d632bef4c7ce3d50c8903cbc9c109b36258863e2`.
- PR #86 targets main from `integration/comparative-baselines-main`; it is open, mergeable and unmerged.
- Before this task, exact-head GitHub Actions run #1196 passed UI build, frontend component/browser tests, repository hygiene, REST smoke client, package inspection and all eight Ubuntu/Windows Python 3.11–3.14 jobs. Retrieval benchmark was skipped.
- PR #86 has no submitted review or inline review threads. Automated Codex review could not complete because its review usage limit was reached. Independent review remains outstanding.
- Local pytest and host development commands are NOT RUN under `docs/script.md`.

## Comparative retrieval baselines
- PR #86 integrates fixture-only in-memory BM25, AGM HashEmbedder cosine (`hash-256-v1`) and whole-log-in-context upper bound into the paired runner.
- These are not production SQLite FTS, semantic sentence embeddings or production retrieval. Lifecycle labels are replayed independently from fixture data.
- PR #86 remains unmerged pending independent review and explicit owner authorization.

## Synthetic regression corpus
- D-072 defines a deterministic 64-case corpus, eight cases each for cross-session recall, relevance, abstention, correction, deletion, revocation, expiry/pinned retention and tenant/project isolation.
- Generator: `scripts/build_synthetic_eval_cases.py`; frozen fixture: `examples/benchmark_acceptance.synthetic.v2.jsonl`.
- New tests cover deterministic fixture parity, schema validation, scenario balance and multiple timestamped memory writes. The CI workflow runs the 64-case paired flat/graph benchmark and uploads an aggregate-only report. First attempt exposed DBG-031 in evaluator timestamp updates; the fix is pushed and exact-head CI is pending.
- Synthetic fixtures are regression coverage only. They do not establish H1–H7, real-history quality or G1.

## Retrieval and evidence gates
- Prior paired synthetic Batch 1 result on PR #79 remains synthetic-only evidence under D-007.
- G1 real-history evaluation is blocked until the owner freezes 20–40 de-identified, consented cases locally under private `eval/real/`. Raw histories must not be uploaded or committed.
- Independent MCP host acceptance remains NOT VERIFIED. Use a named host, disposable synthetic data and sanitized evidence.

## Security and deployment
- API-key scopes, tenant/project scoping, parameterized SQL, core redaction/quarantine and loopback-only binding remain invariants.
- Independent security/privacy review, complete route × tenant/project/ID-guessing matrix, remaining key lifecycle work and G2 remain open.
- No remote binding or public backend deployment before independent review and owner approval.

## Next
1. Verify the new synthetic corpus generator, fixture parity and paired benchmark in exact-head CI; fix any failures.
2. Obtain independent review of PR #86 and explicit owner authorization before merging.
3. Complete independent MCP host acceptance using disposable synthetic data; keep AGM loopback-only.
4. Obtain 20–40 owner-frozen real-history cases for Batch 2 and decide G1. Keep G2 closed until independent security review passes.
