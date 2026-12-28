# Product requirements

## Problem

A coding agent forgets decisions and facts between sessions and between models. AGM stores them locally, returns the current version, and lets the user see and correct what was stored. Today the agent has to remember to call AGM, ordinary questions can be refused, and a second writer can overwrite data.

## Users

- Primary: one developer using a coding agent on their own machine.
- Secondary: the same developer using two agents, or moving a task between models.
- Later: a small team. Not designed for until B6.

## User stories

1. As a developer, I want relevant memory added to my agent's context automatically, so I don't repeat myself.
2. As a developer, I want to see what was stored without knowing exact names.
3. As a developer, I want to correct or delete a wrong memory and have it stay corrected.
4. As a developer, I want conflicting claims held for review instead of overwriting each other.
5. As a developer, I want to back up and restore my memory.
6. As a developer, I want to hand a task to another model with the context it needs.

## Goals

1. A new user gets from clone to a memory used by their agent in under 15 minutes.
2. No lower-trust writer can replace or delete higher-trust data.
3. Deleted text is gone from the database.
4. Flat or graph retrieval meets a target on your own frozen questions, set before the run.
5. Every failure tells the user what happened and what to do next.

## Non-goals for the local release

- LLM extraction inside AGM. The agent supplies structured facts.
- More ranking weights or learned ranking without a measured failure.
- PostgreSQL or million-item scale.
- Public hosting, billing, teams. These wait for B6 and a security review.

## Success measures

| Measure | Target | Measured by |
|---|---|---|
| Time to first useful recall | Under 15 minutes | A clean-machine run (T11) |
| Answerable questions answered correctly | At least 0.80 | Your frozen questions (T5) |
| Unanswerable questions that abstain | At least 0.80 | Your frozen questions (T5) |
| Cross-boundary reads or writes | 0 | T3 |
| Retrieval time, 95th percentile at 5,000 items | Under 500 ms (proposed) | T10 |

The 0.80 retrieval target for answerable questions and the 500 ms limit are my proposals. Change them before you measure, not after.
