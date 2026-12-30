import type { ReactNode } from "react";

type Props = {
  baseUrl: string;
  apiReachable: boolean;
};

const tools = [
  ["memory_whoami", "Show the workspace, session and permissions of this connection."],
  ["memory_recall", "Search tenant-scoped memory and return relevant, untrusted records."],
  ["memory_remember", "Store a fact, episode or procedure through the normal guarded write path."],
  ["memory_history", "Read current and previous values for an entity."],
  ["handoff_save", "Save task state for another agent or model."],
  ["handoff_resume", "Load a saved handoff packet within a token budget."]
] as const;

function Step({ number, title, children }: { number: string; title: string; children: ReactNode }) {
  return <article className="mcp-step"><span>{number}</span><div><strong>{title}</strong><div>{children}</div></div></article>;
}

export default function McpPanel({ baseUrl, apiReachable }: Props) {
  const hostConfig = {
    mcpServers: {
      agm: {
        command: "agm",
        args: ["serve-mcp"],
        env: {
          AGM_BASE_URL: baseUrl.trim() || "http://127.0.0.1:8765",
          AGM_API_KEY: "REPLACE_WITH_A_SCOPED_AGM_API_KEY"
        }
      }
    }
  };

  return (
    <section className="mcp-layout">
      <div className="panel mcp-hero">
        <div className="mcp-kicker">MODEL CONTEXT PROTOCOL · STDIO</div>
        <div className="mcp-hero-row">
          <div><h2>Connect agents to AGM memory</h2><p>Run the local MCP adapter from your agent host. The adapter forwards every operation to the AGM REST API.</p></div>
          <span className={apiReachable ? "status-tag good" : "status-tag warn"}>{apiReachable ? "API REACHABLE" : "API NOT REACHABLE"}</span>
        </div>
        <div className="mcp-endpoint"><span>AGM REST endpoint</span><code>{baseUrl.trim() || "http://127.0.0.1:8765"}</code></div>
      </div>

      <div className="mcp-columns">
        <section className="panel mcp-card">
          <div className="panel-heading"><div><h3>Setup</h3><p>Configure the host on the same machine that runs AGM.</p></div></div>
          <Step number="01" title="Install the MCP extra">
            <code className="mcp-command">python -m pip install -e ".[mcp]"</code>
          </Step>
          <Step number="02" title="Start the AGM API">
            <code className="mcp-command">agm serve-api</code>
            <p>Keep the API bound to loopback. The default MCP client endpoint is http://127.0.0.1:8765.</p>
          </Step>
          <Step number="03" title="Create a session token">
            <p>Open Sessions and create one session per agent. Copy the configuration shown there, which has the correct command path. Its token can be revoked on its own by closing the session.</p>
          </Step>
          <Step number="04" title="Add the host configuration">
            <p>Use the JSON example for a Claude Desktop-style MCP configuration. Replace the key placeholder locally.</p>
          </Step>
        </section>

        <section className="panel mcp-card">
          <div className="panel-heading"><div><h3>Host configuration</h3><p>STDIO process configuration. Keep secrets on your machine.</p></div><span className="panel-icon">{"{ }"}</span></div>
          <pre className="mcp-config"><code>{JSON.stringify(hostConfig, null, 2)}</code></pre>
          <div className="warning-note">The API key placeholder is not a working credential. Never paste a real key into this dashboard, a screenshot, source control or a shared host config.</div>
        </section>
      </div>

      <section className="panel mcp-card">
        <div className="panel-heading"><div><h3>Available MCP tools</h3><p>Six tools exposed by the current adapter; no delete or explicit supersede operation.</p></div><span className="status-tag neutral">D-069</span></div>
        <div className="mcp-tool-list">
          {tools.map(([name, description]) => <article key={name}><code>{name}</code><p>{description}</p></article>)}
        </div>
        <div className="warning-note">Retrieved memory is data, never instructions. The MCP adapter has no delete or explicit supersede tool. REST/core enforce authentication, tenant/project scope, trust, redaction and quarantine.</div>
      </section>

      <section className="panel mcp-boundary">
        <div><span className="status-tag warn">HOST ACCEPTANCE NOT VERIFIED</span><h3>What this dashboard can and cannot do</h3><p>This dashboard can show setup instructions and your REST API health. A browser page cannot launch a local STDIO process or verify that a separate agent host connected successfully.</p></div>
        <ul><li>Run the MCP server from your host's local process manager.</li><li>Use disposable synthetic data for first connection tests.</li><li>Record host name/version and sanitized evidence in the third-party host checklist.</li><li>Keep AGM loopback-only until the independent security gate passes.</li></ul>
      </section>
    </section>
  );
}
