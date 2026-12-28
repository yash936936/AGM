# AGM synthetic memory dataset v1

This directory contains a versioned, entirely fictional dataset for local development and regression testing. It contains no user histories, production identifiers, credentials or external personal data.

## Files

| File | Records | Purpose |
|---|---:|---|
| `training.memories.jsonl` | 30 | Seed corpus for exercising fact, episode and procedure writes with multiple trust tiers. |
| `validation.cases.jsonl` | 8 | One labelled development case for each evaluator scenario. |
| `test.cases.jsonl` | 16 | Held-out synthetic cases, two per evaluator scenario. |

The training file uses `sample_id`, `split`, `context`, `item` and `tags`. Its `context` and `item` objects follow AGM's frozen `Ctx` and `WriteItem` contracts. The validation and test files use the exact JSONL case schema accepted by `scripts/evaluate_real_history.py` and `eval.benchmark_runner`.

## Seed AGM with the training split

Use a disposable database. The seeder validates each row against AGM's public models and writes the records through `MemoryStore.write`. Each item has a deterministic idempotency key.

```bash
python examples/seed_synthetic_memory.py --db ./tmp/agm-synthetic-training.db
```

You can supply another JSONL file with `--input`. The script refuses rows whose split is not `train`.

## Run the labelled evaluation splits

```bash
python -m eval.benchmark_runner examples/synthetic_memory_v1/validation.cases.jsonl --output ./tmp/agm-synthetic-validation-report.json
python -m eval.benchmark_runner examples/synthetic_memory_v1/test.cases.jsonl --output ./tmp/agm-synthetic-test-report.json
```

The paired runner compares flat and graph retrieval and also reports its fixture-level keyword baseline. These are synthetic diagnostics. A failing case is useful feedback; do not tune against the held-out test split and then continue to describe it as held out.

## Coverage

The labelled cases cover cross-session recall, relevance among distractors, abstention, temporal correction, hard deletion, writer revocation, expiry (including a pinned-memory control) and tenant isolation. The training corpus includes facts, episodes, procedures, relations, confidence values, valid-time metadata, a pinned procedure and examples from the four supported trust tiers.

These files are not an ML training set and do not train model weights. They are structured inputs for seeding AGM and exercising its memory-store and retrieval behavior.

## Interpretation limits

- The existing `examples/benchmark_acceptance.synthetic.jsonl` remains unchanged.
- Synthetic case results are regression diagnostics, not real-history evidence and not evidence for or against hypotheses H1–H7 (D-007).
- The test split is held out from the validation split by case ID, tenant, entity and fixture values. Keep it unchanged when using validation results to adjust the system.
- Never add real or consented private histories here. The G1 acceptance protocol keeps those cases local and gitignored.
