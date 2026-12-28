# Synthetic memory samples v1

This directory contains deterministic, fictional fixtures for developing and testing AGM.

## Files

- `eval/synthetic_memory_test_v1.jsonl`: 12 labelled benchmark cases using the schema accepted by `scripts/evaluate_real_history.py` and `eval/benchmark_runner.py`.
- `examples/synthetic_memory_training_v1.jsonl`: 8 source-text to structured-memory examples for experiments with an external memory extraction or writing component.

## Important distinction

AGM is model-agnostic and does not train or call an LLM. The training examples are intended for a caller-side extractor, agent, or memory-writing policy. They are not an AGM model-training dataset. The evaluation cases test AGM's storage, retrieval, lifecycle, isolation and abstention behavior.

## Evaluation coverage

The v1 test set includes cross-session recall, relevance, abstention, temporal correction, hard deletion, writer revocation, expiry, tenant isolation, project isolation, relation-following, procedural-memory distractors and episodic-memory distractors.

Run the labelled test set with:

```bash
python scripts/evaluate_real_history.py eval/synthetic_memory_test_v1.jsonl
python -m eval.benchmark_runner eval/synthetic_memory_test_v1.jsonl --output synthetic-memory-report.json
```

The paired runner compares flat and graph retrieval against the same cases. Keep the report local unless it contains only approved aggregate data. Do not commit generated database files or reports containing case-level details.

## Dataset rules

- All people, teams, services, incidents and values are fictional.
- IDs are stable within this dataset version and are not real customer identifiers.
- Each case has a unique `case_id`, explicit expected values, forbidden values and an abstention label where applicable.
- Lifecycle cases use the evaluator's supported operations. Do not add new operation names without updating the evaluator and its tests.
- The benchmark labels are hand-authored. They are not independent ground truth and must be reviewed before use in a research claim.
- Keep training examples separate from evaluation cases. Do not tune extraction rules on the test set and then report the same test set as held out.
- Synthetic results are diagnostic regression evidence only. They do not establish H1–H7, real-world retrieval quality, production performance, or the G1/G2 acceptance gates.
- Do not mix these fixtures with consented real-history cases. Raw real histories must remain local and private under the existing acceptance protocol.

## Versioning

Treat v1 as immutable after it is used for a reported run. Add a new versioned file for changed cases, record its SHA-256 and the code commit used for evaluation, and document any label corrections. Do not silently edit a previously reported benchmark corpus.
