# Evaluation, scripts, tests and examples

**Policy D-073:** All AGM evaluation uses synthetic data and synthetic conversations exclusively. Real chats, production memories, personal histories and de-identified real-chat samples must never be used in local evaluation, CI, benchmarks, agent A/B, MCP host tests, security tests, performance tests or release validation.

## Active synthetic evaluation
- `scripts/build_synthetic_eval_cases.py`: deterministic synthetic regression generator.
- `examples/benchmark_acceptance.synthetic.v2.jsonl`: D-072 64-case frozen regression fixture.
- `eval/benchmark_runner.py`, `eval/comparative_baselines.py`, `eval/keyword_baseline.py`: paired evaluation and baseline implementations.
- `tests/test_synthetic_eval_cases.py`, `tests/test_benchmark_runner.py`: schema, parity and benchmark regression tests.
- `docs/acceptance/synthetic_evaluation_protocol.md`: authoritative development/regression/held-out protocol.

## Legacy real-history artifacts
`scripts/build_real_history_cases.py`, `scripts/evaluate_real_history.py`, `tests/test_real_history_eval.py` and `docs/acceptance/real_history_evaluation_protocol.md` are legacy-named artifacts pending safe migration/removal. They are not an approved workflow. Do not run them against real or de-identified data. The evaluator's reusable core may be migrated to a clearly named synthetic-only interface with compatibility tests; any legacy path must fail closed or be explicitly restricted to checked-in synthetic fixtures before the migration is accepted.

## Required evidence
Maintain separate development, frozen regression and held-out synthetic corpora. Record generator/schema versions, seeds, dataset hashes, code SHA, environment and pre-registered metrics. Keep splits separated by generated identity and conversation lineage. Report baseline wins and aggregate results. Synthetic results are diagnostic for the declared generated distribution and do not establish real-world retrieval quality or user benefit.

---
**Next:** Return to `context.md` before starting a new task.
