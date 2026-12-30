# Paired agent A/B evaluation

This protocol evaluates the same agent on the same task set with and without AGM. It is an analysis/reporting tool, not an agent runtime or an automatic success judge.

## Experimental controls

- Freeze the task set and success rubric before either condition is run.
- Keep the agent model/version, system instructions, tool permissions, temperature, output limits and task inputs identical between conditions. The only intended difference is AGM availability and the documented AGM context workflow.
- Pair runs by task. Randomize or counterbalance condition order to reduce order and warm-cache effects.
- Record success using the pre-written rubric, and record input/output token counts from the provider's usage metadata. Do not estimate token counts from character length.
- Repeat runs where agent stochasticity matters and report the repetition protocol. Do not select only favorable tasks or omit failed runs.
- Use synthetic task inputs only. Real chats, production records and de-identified real-chat samples are prohibited under D-073. Do not put prompts, completions, memory text, credentials or user history in the metrics file.

## Input format

Create a local JSONL file with exactly these fields per row:

```json
{"task_id":"task-001","condition":"without_agm","success":true,"input_tokens":120,"output_tokens":45}
{"task_id":"task-001","condition":"with_agm","success":true,"input_tokens":150,"output_tokens":39}
```

Each `task_id` must occur exactly twice, once per condition. `success` must be a boolean and token counts must be non-negative integers. The strict schema rejects extra fields so prompt or response text cannot accidentally enter the report.

## Run

```bash
python -m eval.agent_ab_report path/to/local-agent-runs.jsonl --output path/to/aggregate-report.json
```

The output contains task count, per-condition success rates and token totals, paired success outcomes, and mean token delta (with AGM minus without AGM). It omits task IDs and all prompt/response content. Keep the input and any detailed agent traces local; share aggregate reports only after checking them for disclosure risk.

## Interpretation limits

The report does not establish causality by itself. Small samples, order effects, model nondeterminism, scoring bias and token-accounting differences can dominate results. Report sample size and protocol alongside results. A token increase may be acceptable if the pre-registered success measure improves; decide trade-offs before inspecting outcomes. Do not use this report to claim real-world user benefit or retrieval superiority. Any product decision must state that evidence is synthetic-only and use the separate held-out synthetic protocol.
