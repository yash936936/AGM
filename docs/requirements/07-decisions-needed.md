# Decisions needed

| ID | Question | Conflicts with | Suggested |
|---|---|---|---|
| D1 | Add a Claude Code hook as a supported integration? | Roadmap phase D is blocked on approval | Yes, read-only retrieval |
| D2 | Add a thin MCP wrapper? | D-042 removed MCP | Decided by the owner: yes (D-069) |
| D3 | Execute approved proposals over REST? | D-044 keeps routes read-only | Defer to B5 |
| D4 | Change the error body shape? | Frozen REST contract | Yes, keep `detail` so old clients work |
| D5 | Serve the UI from the API process? | UI is separate under D-054/D-055 | Yes, it avoids CORS |
| D6 | Keep the Vercel deployment? | It cannot reach a local API | Remove it or make it a static product page |
| D7 | Keep the connections screen? | Scopes are recorded but not enforced | Turn into key management or remove |
| D8 | Is graph retrieval on by default? | Roadmap gate G1 is open | Decide from T5, or earlier from your prototype notes |

Record each answer in `docs/decisions.md` before building the item.
