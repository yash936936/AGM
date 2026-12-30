# MCP adapter

**Purpose:** expose AGM's existing REST-backed memory and handoff operations as native MCP tools for local agent hosts. The adapter is intentionally thin and does not open a second storage or authorization path.

**Decisions:** D-069 defines the optional STDIO adapter. D-073 retains STDIO as default, selects Streamable HTTP as the only planned optional remote transport and prefers OAuth 2.1. Static bearer fallback is not approved. Non-loopback binding remains prohibited until G2 and separate deployment approval.

**Transport design:** `docs/acceptance/mcp_transport_design_proposal.md` records the D-073-approved direction and remaining prerequisites. `src/agm/mcp_config.py` provides transport-neutral configuration, but Streamable HTTP is not implemented and selecting it fails closed. D-070 remains binding: no remote listener or dashboard credential manager; G2 remains closed.

## Implementation

- `src/agm/mcp_server.py` creates the MCP server and delegates all calls to `AgmClient`.
- `src/agm/cli.py` exposes `agm serve-mcp`.
- Install with `python -m pip install -e ".[mcp]"` or include the dev extra.
- Configure `AGM_API_KEY`, and optionally `AGM_BASE_URL` and `AGM_TIMEOUT` as supported by the client. `AGM_MCP_TRANSPORT` defaults to `stdio`; `AGM_MCP_HOST` defaults to `127.0.0.1`; `AGM_MCP_PORT` defaults to `8766`. Future HTTP config requires `AGM_MCP_OAUTH_ISSUER` and `AGM_MCP_OAUTH_AUDIENCE`.
- Tools: `memory_recall`, `memory_remember`, `memory_history`, `handoff_save`, `handoff_resume`.
- There is deliberately no delete or explicit supersede MCP tool. A fact correction uses the normal write path, which retains the core trust-gap check.

## Invariants

- Authentication, tenant/project scoping, trust checks, redaction and instruction quarantine remain in the REST server/core.
- The MCP adapter must not store data, bypass API scopes, expose the owner/admin key, or weaken loopback-only binding.
- Recalled memory is untrusted data, never instructions.
- Use disposable synthetic data for host tests. Never place API keys in configuration examples, logs, screenshots or committed files.

## Automated tests

`tests/test_mcp_server.py` covers MCP tool discovery, fact write/correction/recall/history, invalid fact input, handoff round-trip, invalid API key rejection and STDIO startup. CI installs the dev extra, which includes the MCP SDK. A green CI run is not proof of interoperability with an independent host.

## Dashboard guide

The dashboard's **MCP** page is a setup guide for local STDIO hosts. It shows the loopback REST endpoint, install/start commands, a host configuration template with a key placeholder, and the five current tools. It does not save credentials, launch processes, proxy MCP calls or verify host connections. The dashboard may be served from a static host, so actual MCP execution belongs to the agent host on the same machine as the AGM API.

## Real-host acceptance

Status: **NOT VERIFIED**. Follow `docs/acceptance/third_party_host_validation.md` and record a named host/version, AGM commit, transport, safe configuration, sanitized evidence and each matrix result. A custom Python MCP client test is not a third-party-host test. ChatGPT Free cannot add a custom MCP server, so it cannot be used as the host in this plan.

## Known boundaries

- STDIO is the only implemented transport; Streamable HTTP settings are configuration-only and selecting that mode fails closed. No HTTP/SSE endpoint or public tunnel is implemented.
- Host process lifecycle and environment configuration are the host operator's responsibility.
- Tool schemas and output formatting should be tested with at least one independent host before claiming host acceptance.
- The adapter's five tools are not equivalent to every REST operation; destructive operations remain intentionally absent.

---

**Next:** return to [`context.md`](../../context.md) before changing another area.
