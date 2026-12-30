# Synthetic-only evaluation protocol

Status: **Owner policy accepted; implementation and expanded acceptance suite in progress.**

## 1. Absolute data boundary

AGM evaluation uses synthetic data and synthetic conversations exclusively. Do not collect, import, upload, commit, freeze, or evaluate real chats, personal conversation histories, production memory records, or de-identified real-chat samples. This restriction applies to local runs, CI, benchmarks, demos, agent A/B tests, MCP host tests, security tests, performance tests, and release evidence.

Existing real-history scripts and documents are legacy compatibility artifacts only. They are not an approved evaluation path. Do not run them against real or de-identified data. Do not ask the owner to provide real cases. Replace their active workflows with synthetic fixtures and synthetic generators.

## 2. Dataset layers

Maintain three distinct synthetic dataset classes:
1. **Development corpus:** mutable generated conversations for implementation and tuning.
2. **Frozen regression corpus:** versioned fixtures with deterministic seeds and fixed ground truth for CI.
3. **Held-out synthetic corpus:** independently generated scenarios/seeds that are not available to implementation tuning before evaluation.

Do not derive held-out cases by merely renaming or shuffling development cases. Keep generator configuration, generation seed, dataset version, schema version, and SHA-256 manifest. Keep expected/forbidden labels separate from evaluator inputs where practical. Record the code SHA and environment for every reported run.

## 3. Required scenario coverage

Generate fictional users, agents, tenants, projects, entities, facts, sessions and time sequences. Cover:
- cross-session and cross-agent recall;
- multi-hop relationships and ambiguous entities;
- paraphrases and vocabulary variation;
- corrections, contradictory facts and stale-value suppression;
- deletion, revocation, expiry, pinning and replay/rebuild;
- tenant, project, writer and session isolation;
- missing facts, unknown entities and justified abstention;
- malicious instruction-like text inside retrieved memories;
- synthetic secrets and redaction, malformed/oversized input and error handling;
- concurrency, interruption, restart, backup/restore and scale.

All identities and values must be invented. Do not seed generators from real records or reproduce recognizable private conversation text.

## 4. Baselines and metrics

Compare the same generated cases across applicable AGM flat/graph modes, keyword, BM25, vector-only, whole-context and other documented baselines. State clearly when a comparator is a fixture approximation rather than a production implementation. Report cases where simple baselines win.

Report expected-value recall, case pass rate, forbidden-value leakage, stale-value selection, abstention accuracy, cross-scope leakage, deletion/revocation resurfacing, latency percentiles, throughput, errors, memory and storage. Separate synthetic correctness evidence from production workload claims. Never imply synthetic results establish real-world superiority.

## 5. Holdout and acceptance

Freeze scenario families, split rules, labels, metrics, decision margins and security stop conditions before running the held-out synthetic corpus. Split by generated fictional identity and conversation lineage to prevent near-duplicate leakage. Track generator versions and seeds. Any tuning informed by held-out results requires a new holdout version.

A synthetic benchmark can establish reproducible behavior on its defined generated distribution. It cannot establish real-world retrieval quality, user benefit, customer workload performance, or close a claim that depends on real-world evidence. AGM will make no such claims from synthetic data.

## 6. Reporting and privacy

Reports should be aggregate by default. Do not include prompts, full synthetic conversations, memory payloads, credentials, or unnecessary case-level details. Synthetic data is not a reason to weaken secret-handling, tenant isolation, or redaction requirements.

## 7. Gate changes

The previous real-history G1 gate is retired. Replace it with a synthetic evidence gate that requires:
- frozen development, regression and held-out synthetic corpus versions;
- reproducible generation manifests and label/schema validation;
- baseline comparisons and transparent uncertainty/limitations;
- zero tolerance for forbidden-value, cross-scope, and deleted/revoked-content leaks;
- exact-head CI and reviewed aggregate reports;
- an explicit owner decision on the product role of graph retrieval based only on the stated synthetic evidence and acknowledged limits.

G2 remains separate and unchanged: remote exposure requires an independent security/privacy review, owner decisions, and written approval. Synthetic data does not waive security review.

## 8. Current status

- D-072 64-case corpus: existing synthetic regression baseline, not a held-out corpus.
- Seeded development/held-out generation and three-corpus manifest builder: implemented in PR #92, exact-head CI pending. The held-out set uses the same generator family and is not independent-generator evidence.
- Real-history evaluation protocol and real-history builder: retired from active use.
- PR #90's real-history integration: must be revised to synthetic-only before merge.
- G2, external security review, live MCP host validation, remote deployment and release gates remain independently required.
