import { useEffect, useRef, useState } from "react";
import { ApiError, checkHealth, fetchMemoryHistory, retrieveMemories, type ApiHealth, type MemoryHistoryItem, type RetrieveResponse } from "./api";
import DashboardModules from "./DashboardModules";
import MemoryEditor from "./MemoryEditor";
import McpPanel from "./McpPanel";
import SetupPanel from "./SetupPanel";
import GetPanel from "./GetPanel";
import { isHosted } from "./demo";
import { request } from "./api";

type Page = "Overview" | "Memory explorer" | "Retrieval lab" | "Event timeline" | "Active memory" | "Sessions" | "Connections" | "Graph explorer" | "MCP" | "Setup" | "Get AGM";

const navigation: { label: Page; group: string }[] = [
  { label: "Get AGM", group: "Workspace" },
  { label: "Setup", group: "Workspace" },
  { label: "Overview", group: "Workspace" },
  { label: "Memory explorer", group: "Workspace" },
  { label: "Retrieval lab", group: "Workspace" },
  { label: "Graph explorer", group: "Workspace" },
  { label: "Event timeline", group: "Workspace" },
  { label: "Active memory", group: "Operations" },
  { label: "Sessions", group: "Operations" },
  { label: "Connections", group: "Administration" },
  { label: "MCP", group: "Administration" }
];

function App() {
  const [page, setPage] = useState<Page>(() => isHosted() ? "Get AGM" : "Overview");
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [baseUrl, setBaseUrl] = useState(() => window.location.origin);
  const [apiKey, setApiKey] = useState(() => isHosted() ? "demo" : "");
  const [health, setHealth] = useState<ApiHealth | null>(null);
  const [connectionError, setConnectionError] = useState("");
  const [checking, setChecking] = useState(false);
  const [query, setQuery] = useState("");
  const [mode, setMode] = useState<"auto" | "graph" | "flat">("auto");
  const [includeContested, setIncludeContested] = useState(false);
  const [result, setResult] = useState<RetrieveResponse | null>(null);
  const [searchError, setSearchError] = useState("");
  const [searching, setSearching] = useState(false);
  const [historyEntity, setHistoryEntity] = useState("");
  const [historyAttribute, setHistoryAttribute] = useState("");
  const [historyItems, setHistoryItems] = useState<MemoryHistoryItem[] | null>(null);
  const [historyError, setHistoryError] = useState("");
  const [historyLoading, setHistoryLoading] = useState(false);
  const [identityEpoch, setIdentityEpoch] = useState(0);
  const identityVersion = useRef(0);
  const connectRequest = useRef(0);
  const searchRequest = useRef(0);
  const historyRequest = useRef(0);

  const clearPrivateState = () => {
    identityVersion.current += 1;
    setIdentityEpoch(identityVersion.current);
    setResult(null);
    setQuery("");
    setHistoryEntity("");
    setHistoryAttribute("");
    setSearchError("");
    setSearching(false);
    setHistoryItems(null);
    setHistoryError("");
    setHistoryLoading(false);
    setChecking(false);
    setConnectionError("");
  };

  const updateBaseUrl = (value: string) => {
    if (value !== baseUrl) clearPrivateState();
    setBaseUrl(value);
    setHealth(null);
  };

  const updateApiKey = (value: string) => {
    if (value !== apiKey) clearPrivateState();
    setApiKey(value);
  };

  const clearApiKey = () => {
    clearPrivateState();
    setApiKey("");
    setPage("Overview");
  };

  const connect = async () => {
    const requestId = ++connectRequest.current;
    const identity = identityVersion.current;

    setChecking(true);
    setConnectionError("");
    try {
      const normalized = baseUrl.trim().replace(/\/$/, "");
      const value = await checkHealth(normalized);
      if (requestId !== connectRequest.current || identity !== identityVersion.current) return;
      if (normalized !== baseUrl) setBaseUrl(normalized);
      setHealth(value);
    } catch (error) {
      if (requestId !== connectRequest.current || identity !== identityVersion.current) return;
      setHealth(null);
      setConnectionError(error instanceof Error ? error.message : "Connection failed.");
    } finally {
      if (requestId === connectRequest.current && identity === identityVersion.current) setChecking(false);
    }
  };

  useEffect(() => {
    void connect();
    // Initial health check only. Credentials are never persisted by the dashboard.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // The desktop app opens us with a single-use ticket; remove it from the address bar at once.
  useEffect(() => {
    const ticket = new URLSearchParams(window.location.hash.slice(1)).get("setup");
    if (!ticket) return;
    window.history.replaceState(null, "", window.location.pathname);
    void request<{ api_key: string }>(window.location.origin, "", "/v1/setup/exchange", { method: "POST", body: JSON.stringify({ ticket }) })
      .then(value => { setApiKey(value.api_key); setPage("Setup"); }, (error: Error) => setConnectionError(error.message));
  }, []);

  const loadHistory = async () => {
    if (!historyEntity.trim()) return;
    if (!apiKey.trim()) {
      setHistoryError("Add an AGM API key in the connection panel before browsing memory history.");
      return;
    }
    const requestId = ++historyRequest.current;
    const identity = identityVersion.current;
    setHistoryLoading(true);
    setHistoryError("");
    setHistoryItems(null);
    try {
      const items = await fetchMemoryHistory(baseUrl, apiKey, historyEntity.trim());
      if (requestId === historyRequest.current && identity === identityVersion.current) setHistoryItems(items);
    } catch (error) {
      if (requestId === historyRequest.current && identity === identityVersion.current) setHistoryError(error instanceof ApiError ? error.message : "Could not load memory history.");
    } finally {
      if (requestId === historyRequest.current && identity === identityVersion.current) setHistoryLoading(false);
    }
  };

  const runSearch = async () => {
    if (!query.trim()) return;
    if (!apiKey.trim()) {
      setSearchError("Add an AGM API key in the connection panel before retrieving memories.");
      return;
    }
    const requestId = ++searchRequest.current;
    const identity = identityVersion.current;
    setSearching(true);
    setSearchError("");
    setResult(null);
    try {
      const response = await retrieveMemories(baseUrl, apiKey, {
        query: query.trim(), k: 8, ...(mode === "auto" ? {} : { expand: mode === "graph" }), include_contested: includeContested
      });
      if (requestId === searchRequest.current && identity === identityVersion.current) setResult(response);
    } catch (error) {
      if (requestId === searchRequest.current && identity === identityVersion.current) setSearchError(error instanceof ApiError ? error.message : "Retrieval failed.");
    } finally {
      if (requestId === searchRequest.current && identity === identityVersion.current) setSearching(false);
    }
  };

  useEffect(() => { document.title = `${page} | AGM`; }, [page]);

  const navigate = (nextPage: Page) => { setPage(nextPage); setMobileMenuOpen(false); };

  const groups = ["Workspace", "Operations", "Administration"];

  return (
    <div className="app-shell">
      <aside className={mobileMenuOpen ? "sidebar mobile-open" : "sidebar"}>
        <button className="brand" type="button" aria-label="AGM overview" onClick={() => navigate("Overview")}>
          <span className="brand-mark">A</span>
          <span className="brand-copy"><strong>AGM</strong><span>ADAPTIVE GRAPH MEMORY</span></span>
        </button>
        <button className="mobile-menu-toggle" type="button" aria-expanded={mobileMenuOpen} aria-controls="primary-navigation" onClick={() => setMobileMenuOpen(open => !open)}>{mobileMenuOpen ? "Close" : "Menu"}</button>
        <nav id="primary-navigation" aria-label="Primary navigation">
          {groups.map(group => (
            <div className="nav-group" key={group}>
              <div className="nav-heading">{group}</div>
              {navigation.filter(item => item.group === group).map(item => (
                <button key={item.label} className={page === item.label ? "nav-item active" : "nav-item"} onClick={() => navigate(item.label)}>
                  {item.label}
                </button>
              ))}
            </div>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="privacy-note"><div><strong>Local-first by design</strong><p>Memory stays in your AGM instance.</p></div></div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="breadcrumbs"><button className="breadcrumb-link" onClick={() => navigate("Overview")}>Workspace</button><b>/</b><strong>{page}</strong></div>
          <div className="top-actions">
            <div className={health ? "connection-pill online" : "connection-pill offline"}><span />{health ? "API reachable" : "API unavailable"}</div>
            <button className="text-button" onClick={() => void connect()} disabled={checking}>{checking ? "Checking…" : "Refresh"}</button>
            </div>
        </header>

        <div className="content">
          {isHosted() && <p className="demo-banner">Live demo: sample data that stays in this browser tab and resets on reload. Search here is simplified. <button type="button" onClick={() => setPage("Get AGM")}>Get the real app</button></p>}
          <section className="page-heading">
            <div><h1>{page === "Overview" ? "Memory" : page}</h1>{page !== "Overview" && <p>{pageDescription(page)}</p>}</div>
          </section>

          {page === "Overview" ? (
            <section className="overview-layout">
              <div className="overview-intro">
                <h2>AGM memory</h2>
                <p>Connect this dashboard to your local AGM API to inspect memory, retrieval and agent sessions.</p>
              </div>
              <section className="panel connection-panel">
                <div className="panel-heading">
                  <div><h3>Connect to your instance</h3><p>Enter the local API address and, when required, an API key.</p></div>
                </div>
                <label htmlFor="api-base-url">API base URL</label>
                <input id="api-base-url" value={baseUrl} onChange={event => updateBaseUrl(event.target.value)} placeholder="http://127.0.0.1:8765" />
                <label htmlFor="api-key">API key <span className="optional">OPTIONAL FOR HEALTH CHECK</span></label>
                <input id="api-key" type="password" value={apiKey} onChange={event => updateApiKey(event.target.value)} placeholder="Paste your AGM API key" autoComplete="off" />
                <div className="form-foot">
                  <span>{apiKey ? "Key entered · not verified. Protected requests verify access." : "Health checks are public. Protected requests require an API key."}</span>
                  <div className="connection-controls">
                    <button className="primary-button" onClick={() => void connect()} disabled={checking}>{checking ? "Checking…" : "Connect"}</button>
                    {apiKey && <button className="secondary-button danger-button" onClick={clearApiKey}>Clear key</button>}
                  </div>
                </div>
                {connectionError && <div className="inline-error">{connectionError}</div>}
              </section>
              <div className="overview-status">
                <span className={health ? "status-tag good" : "status-tag warn"}>{health ? "API reachable" : "API not reachable"}</span>
                {health && <span>{health.service} · {baseUrl}</span>}
                {!health && <span>Start AGM with agm serve-api, then connect.</span>}
              </div>
            </section>
          ) : page === "Memory explorer" ? (
            <section className="memory-explorer">
              <div className="panel history-query-panel"><div className="panel-heading"><div><h3>Inspect entity history</h3><p>History is scoped to the authenticated tenant and requires an exact entity name.</p></div><span className="panel-icon">▤</span></div><div className="history-fields"><div><label htmlFor="history-entity">ENTITY</label><input id="history-entity" value={historyEntity} onChange={event => { historyRequest.current += 1; setHistoryItems(null); setHistoryError(""); setHistoryLoading(false); setHistoryEntity(event.target.value); }} placeholder="e.g. Atlas" onKeyDown={event => { if (event.key === "Enter") void loadHistory(); }} /></div><div><label htmlFor="history-attribute">ATTRIBUTE <span className="optional">OPTIONAL</span></label><input id="history-attribute" value={historyAttribute} onChange={event => setHistoryAttribute(event.target.value)} placeholder="e.g. deadline" onKeyDown={event => { if (event.key === "Enter") void loadHistory(); }} /></div><button className="primary-button" onClick={() => void loadHistory()} disabled={historyLoading || !historyEntity.trim()}>{historyLoading ? "Loading…" : "Load history"} <span>↗</span></button></div>{historyError && <div className="inline-error">{historyError}</div>}</div>
              <div className="panel history-results"><div className="results-heading"><div><h3>Memory history</h3><p>{historyItems ? `${historyItems.length} visible record(s)` : "Search for an entity to inspect its current and prior facts"}</p></div>{historyItems && <span className="status-tag neutral">TENANT SCOPED</span>}</div>{historyItems ? historyItems.filter(item => !historyAttribute.trim() || (item.attribute ?? "").trim().toLowerCase() === historyAttribute.trim().toLowerCase()).length ? historyItems.filter(item => !historyAttribute.trim() || (item.attribute ?? "").trim().toLowerCase() === historyAttribute.trim().toLowerCase()).map(item => <article className="memory-result" key={item.id}><div className="result-meta"><span>{item.kind}</span><span>{item.trust_tier}</span>{item.valid_to && <span>SUPERSEDED</span>}</div><p>{item.text}</p><div className="result-footer"><span>{item.entity}{item.attribute ? ` · ${item.attribute}` : ""}{item.value ? ` = ${item.value}` : ""}</span><code>{item.id.slice(0, 12)}</code></div><div className="history-detail"><span>Valid from {item.valid_from}</span>{item.valid_to && <span>Valid to {item.valid_to}</span>}<span>Writer {item.writer_id}</span><span>Confidence {(item.confidence * 100).toFixed(0)}%</span></div>{item.contested_with && <div className="contested-note">Conflict flagged: {item.contested_with}</div>}</article>) : <div className="empty-results"><strong>No visible history found</strong><p>No matching, non-quarantined records were returned for this entity.</p></div> : <div className="empty-results"><strong>Entity history is ready</strong><p>Enter an entity name and load its memory history. Quarantined content is not shown by this endpoint.</p></div>}</div>
              <MemoryEditor
                key={identityEpoch}
                baseUrl={baseUrl}
                apiKey={apiKey}
                entity={historyEntity}
                historyItems={historyItems}
                onChanged={loadHistory}
              />
            </section>
          ) : page === "Retrieval lab" ? (
            <section className="retrieval-layout">
              <div className="panel query-panel"><div className="panel-heading"><div><h3>Query memory</h3><p>Send a real retrieval request to your AGM instance.</p></div><span className="panel-icon">⌕</span></div><label htmlFor="memory-query">YOUR QUESTION</label><textarea id="memory-query" rows={4} value={query} onChange={event => setQuery(event.target.value)} placeholder="What do I know about the Atlas project?" onKeyDown={event => { if (event.key === "Enter" && (event.metaKey || event.ctrlKey)) void runSearch(); }} /><div className="toggle-row"><label className="switch-label">Mode <select value={mode} onChange={event => setMode(event.target.value as "auto" | "graph" | "flat")}><option value="auto">Auto (same as agents)</option><option value="graph">Graph</option><option value="flat">Flat</option></select></label><label className="switch-label"><input type="checkbox" checked={includeContested} onChange={event => setIncludeContested(event.target.checked)} /><span className="switch" />Include contested</label></div><button className="primary-button full-button" onClick={() => void runSearch()} disabled={searching || !query.trim()}>{searching ? "Retrieving…" : "Run retrieval"} <span>↗</span></button>{searchError && <div className="inline-error">{searchError}</div>}<p className="query-hint">Uses POST /v1/memory/retrieve · Ctrl/⌘ + Enter to run</p></div>
              <div className="results-panel"><div className="results-heading"><div><h3>Retrieved context</h3><p>{result ? `${result.items.length} item(s) returned` : "Results will appear here"}</p></div>{result && <span className={result.abstain ? "status-tag warn" : "status-tag good"}>{result.abstain ? "ABSTAINED" : "ANSWERABLE"}</span>}</div>{result ? <><div className="route-summary"><span>Seeds <b>{result.route.seed_n}</b></span><span>Expanded <b>{result.route.expanded_n}</b></span><span>Graph <b>{result.route.expand_used ? "Used" : "Off"}</b></span></div>{result.abstain && <div className="abstain-note">AGM abstained{result.abstain_reason ? `: ${result.abstain_reason}` : "."}</div>}{result.items.map(item => <article className="memory-result" key={item.id}><div className="result-meta"><span>{item.kind}</span><span>{item.via ?? "seed"}</span>{item.trust_tier && <span>{item.trust_tier}</span>}</div><p>{item.text}</p><div className="result-footer"><span>{item.entity ? `${item.entity}${item.attribute ? ` · ${item.attribute}` : ""}` : "Unscoped memory"}</span><code>{item.id.slice(0, 12)}</code></div>{item.contested_with && <div className="contested-note">Conflict flagged: {item.contested_with}</div>}</article>)}<div className="untrusted-notice">◇ {result.notice}</div></> : <div className="empty-results"><div className="empty-symbol">⌕</div><strong>No retrieval run yet</strong><p>Enter a question to inspect the memories AGM selects and the route it takes.</p></div>}</div>
            </section>
          ) : page === "Get AGM" ? (
            <GetPanel />
          ) : page === "Setup" ? (
            <SetupPanel baseUrl={baseUrl} apiKey={apiKey} />
          ) : page === "MCP" ? (
            <McpPanel baseUrl={baseUrl} apiReachable={Boolean(health)} />
          ) : (
            <DashboardModules key={identityEpoch} page={page as "Active memory" | "Sessions" | "Event timeline" | "Connections" | "Graph explorer"} baseUrl={baseUrl} apiKey={apiKey} />
          )}
          <footer className="footer"><span>© {new Date().getFullYear()} AGM</span><span>Memory stays in your AGM instance.</span><span>Local-first · Loopback only</span></footer>
        </div>
      </main>
    </div>
  );
}

function pageDescription(page: Page): string {
  const descriptions: Record<Page, string> = {
    "Overview": "A clear view of your local memory system.",
    "Memory explorer": "Inspect tenant-scoped entity history, including superseded facts and provenance metadata.",
    "Retrieval lab": "Test queries and inspect seed, expansion and abstention behavior.",
    "Event timeline": "Review event metadata without exposing raw event payloads.",
    "Active memory": "Inspect context assembly and proposal review decisions.",
    "Sessions": "Manage local sessions and model handoff packets.",
    "Get AGM": "Download, install and get help.",
    "Setup": "Connect your AI apps to AGM.",
    "Connections": "Review connected agents, scopes and access boundaries.",
    "Graph explorer": "Explore seed and expanded memory records grouped by entity.",
    "MCP": "Configure the local STDIO adapter for independent agent hosts."
  };
  return descriptions[page];
}

export default App;
