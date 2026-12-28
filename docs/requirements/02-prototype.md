# Quick prototype

## What it proves

You tell your agent a fact, start a new session, ask about it, and the agent gets it without being told to look. You can see the fact and fix it.

If this is not useful in a week of real work, the larger build should be reconsidered.

## Scope

One user, one machine, one project, Claude Code as the agent, graph retrieval (the default). A later 100-service synthetic run favoured it: 7 of 8 unrelated prompts got nothing against 0 of 8 for flat, and 16 of 20 one-hop questions passed against 0.

| ID | Item | From | Days |
|---|---|---|---|
| P1 | `supersede` follows the same trust and project rules as `write` | C1, C2 | 1 to 1.5 |
| P2 | Agent keys have no delete scope by default | H5 | 0.5 |
| P3 | Stop abstaining on guessed attribute slots | C4 | 1 to 2 |
| P4 | Reject invalid dates | H2 | 0.5 |
| P5 | Fix the printed agent instructions | H7 | 0.5 |
| P6 | Automatic retrieval hook | new | 1 |
| P7 | List entities: CLI command and endpoint | new | 1 |
| P8 | Backup: a documented safe copy of the database | new | 0.5 |
| P9 | Relevance gate: inject nothing unless a result shares a content word with the prompt | measured | 0.5 |
| P10 | Skip regex compilation for entity names not present in the query | measured | 0.5 |

About 7 to 9 days of focused work (rough).

Without P9 the hook adds memory to unrelated prompts: flat retrieval stayed silent on 0 of 8 unanswerable questions in a small measurement (see 09).

Left out: graph screens, sessions, connections, active memory, handoff changes, MCP, `agm up`. For the dashboard, use `npm run dev` as it works today.

## Automatic retrieval hook (P6)

Claude Code adds the plain-text output of a `UserPromptSubmit` hook to the model's context when the hook exits 0 ([hooks reference](https://code.claude.com/docs/en/hooks.md)). Exit code 2 would block your prompt, so this script always exits 0.

`.claude/hooks/agm_context.py`:

```python
import json
import subprocess
import sys


def main() -> None:
    prompt = json.load(sys.stdin).get("prompt", "").strip()
    if not prompt:
        return
    result = subprocess.run(
        [sys.executable, "-m", "agm", "mem", "retrieve", "--brief", "--", prompt[:2000]],
        capture_output=True, text=True, encoding="utf-8", timeout=10,
    )
    if result.returncode == 0 and result.stdout.strip():
        print("Stored project memory (may be out of date):")
        print(result.stdout.strip()[:8000])


try:
    main()
except Exception as exc:
    print(f"AGM hook skipped: {exc}", file=sys.stderr)
```

`.claude/settings.local.json`:

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python",
            "args": ["${CLAUDE_PROJECT_DIR}/.claude/hooks/agm_context.py"],
            "timeout": 15
          }
        ]
      }
    ]
  }
}
```

The `python` that runs the hook must be the one with AGM installed. Set `AGM_API_KEY` in the environment that starts Claude Code.

Writing stays explicit: the agent calls `agm mem write` following the printed instructions. Writing automatically would need something to extract facts from a conversation, which AGM deliberately does not do.

## Done when

Run these by hand. This is a smoke check, not the full testing that comes later.

1. Fresh setup: key, agent key, server, hook.
2. Ask the agent to record "the deploy deadline is Friday".
3. Start a new session and ask "when is the deploy deadline?". The answer is Friday.
4. Send an unrelated prompt. The hook adds nothing.
5. Change the deadline. Only the new value is current.
6. Try to override an owner fact with a lower-trust key. It is refused or contested.
7. List entities and find the fact without typing its name from memory.
8. Back up, delete the database, restore. The fact is there.
9. Run the existing test suite. It passes.

## After the prototype

Use it for a week. Write down every wrong, missing or irrelevant recall. Those notes become your frozen questions for T5 and decide what gets built first.
