import { useEffect, useRef, useState } from "react";
import { ApiError, checkHealth, fetchMemoryHistory, retrieveMemories, type ApiHealth, type MemoryHistoryItem, type RetrieveResponse } from "./api";
import DashboardModules from "./DashboardModules";
import MemoryEditor from "./MemoryEditor";

type Page = "Overview" | "Memory explorer" | "Retrieval lab" | "Event timeline" | "Active memory" | "Sessions" | "Connections" | "Graph explorer";

const navigation: { label: Page; icon: string; group: string }[] = [
  { label: "Overview", icon: "◫", group: "Workspace" },
  { label: "Memory explorer", icon: "▤", group: "Workspace" },
  { label: "Retrieval lab", icon: "⌕", group: "Workspace" },
  { label: "Graph explorer", icon: "⌘", group: "Workspace" },
  { label: "Event timeline", icon: "◷", group: "Workspace" },
  { label: "Active memory", icon: "✳", group: "Operations" },
  { label: "Sessions", icon: "▣", group: "Operations" },
  { label: "Connections", icon: "⌘", group: "Administration" }
];

function App() {
  const [page, setPage] = useState<Page>("Overview");
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [baseUrl, setBaseUrl] = useState(() => window.location.origin);
  const [apiKey, setApiKey] = useState("");
  const [health, setHealth] = useState<ApiHealth | null>(null);
  const [connectionError, setConnectionError] = useState("");
  const [checking, setChecking] = useState(false);
  const [query, setQuery] = useState("");
  const [expand, setExpand] = useState(true);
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
        query: query.trim(), k: 8, expand, include_contested: includeContested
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
        <div className="workspace-switch"><span className="workspace-dot" /> Local workspace <span className="chevron">⌄</span></div>
        <nav id="primary-navigation" aria-label="Primary navigation">
          {groups.map(group => (
            <div className="nav-group" key={group}>
              <div className="nav-heading">{group}</div>
              {navigation.filter(item => item.group === group).map(item => (
                <button key={item.label} className={page === item.label ? "nav-item active" : "nav-item"} onClick={() => navigate(item.label)}>
                  <span className="nav-icon">{item.icon}</span>{item.label}
                  {item.label === "Retrieval lab" && <span className="nav-badge">LAB</span>}
                </button>
              ))}
            </div>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="privacy-note"><span className="privacy-icon">◇</span><div><strong>Local-first by design</strong><p>Memory stays in your AGM instance.</p></div></div>
          <div className="sidebar-version"><span>AGM dashboard</span><span>UI preview · 0.1</span></div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="breadcrumbs"><button className="breadcrumb-link" onClick={() => navigate("Overview")}>Workspace</button><b>/</b><strong>{page}</strong></div>
          <div className="top-actions">
            <div className={health ? "connection-pill online" : "connection-pill offline"}><span />{health ? "API reachable" : "API unavailable"}</div>
            <button className="icon-button" title="Refresh API status" onClick={() => void connect()}>↻</button>
            <div className="avatar">Y</div>
          </div>
        </header>

        <div className="content">
          <section className="page-heading">
            <div><div className="eyebrow">AGM CONTROL CENTER</div><h1>{page === "Overview" ? "Memory overview" : page}</h1><p>{page === "Overview" ? "A clear view of your local memory system." : pageDescription(page)}</p></div>
            <div className="heading-meta"><span className="live-dot" /> LOCAL INSTANCE</div>
          </section>

          {page === "Overview" ? (
            <>
              <section className="hero-card">
                <div className="hero-copy"><div className="hero-kicker"><span className="spark">✳</span> YOUR MEMORY LAYER</div><h2>Context that stays<br /><em>connected.</em></h2><p>AGM stores facts, links them through a graph, and retrieves relevant context for your agents. Explore the system from one place.</p><button className="primary-button" onClick={() => setPage("Retrieval lab")}>Try memory retrieval <span>↗</span></button></div>
                <div className="hero-visual" aria-hidden="true"><div className="orbit orbit-one" /><div className="orbit orbit-two" /><div className="orbit orbit-three" /><div className="core-node">AGM</div><div className="graph-node node-a">fact</div><div className="graph-node node-b">entity</div><div className="graph-node node-c">event</div><div className="graph-node node-d">link</div><div className="graph-line line-a" /><div className="graph-line line-b" /><div className="graph-line line-c" /><div className="graph-line line-d" /></div>
              </section>

              <div className="section-title-row"><div><h2>System status</h2><p>Live checks from your local AGM API</p></div><button className="text-button" onClick={() => void connect()}>Refresh status ↻</button></div>
              <section className="status-grid">
                <article className="status-card"><div className="card-top"><span className="metric-icon purple">⌘</span><span className={health ? "status-tag good" : "status-tag warn"}>{health ? "REACHABLE" : "NOT REACHABLE"}</span></div><div className="metric-label">REST API</div><div className="metric-value">{health ? "Reachable" : "Awaiting connection"}</div><div className="metric-foot">{health ? `${health.service} · ${baseUrl}` : "Start AGM with agm serve-api"}</div></article>
                <article className="status-card"><div className="card-top"><span className="metric-icon blue">▤</span><span className="status-tag neutral">API READY</span></div><div className="metric-label">Memory store</div><div className="metric-value">SQLite core</div><div className="metric-foot">Event log with rebuildable views</div></article>
                <article className="status-card"><div className="card-top"><span className="metric-icon amber">◇</span><span className="status-tag neutral">ENFORCED IN CORE</span></div><div className="metric-label">Privacy & trust</div><div className="metric-value">Scoped access</div><div className="metric-foot">Tenant isolation · trust tiers · quarantine</div></article>
                <article className="status-card"><div className="card-top"><span className="metric-icon green">⌕</span><span className="status-tag neutral">AVAILABLE</span></div><div className="metric-label">Retrieval</div><div className="metric-value">Hybrid search</div><div className="metric-foot">Keyword · vector · optional graph expansion</div></article>
              </section>

              <div className="lower-grid">
                <section className="panel connection-panel"><div className="panel-heading"><div><h3>Connect to AGM</h3><p>Use your local REST API endpoint.</p></div><span className="panel-icon">⌁</span></div><label htmlFor="api-base-url">API base URL</label><input id="api-base-url" value={baseUrl} onChange={event => updateBaseUrl(event.target.value)} placeholder="http://127.0.0.1:8765" /><label htmlFor="api-key">API key <span className="optional">OPTIONAL FOR HEALTH CHECK</span></label><input id="api-key" type="password" value={apiKey} onChange={event => updateApiKey(event.target.value)} placeholder="Paste your AGM API key" autoComplete="off" /><div className="form-foot"><span>{apiKey ? "Key entered · not verified. Protected requests verify access." : "No API key entered. Health checks are public."}</span><div className="connection-controls"><button className="secondary-button" onClick={() => void connect()} disabled={checking}>{checking ? "Checking…" : "Check API health"}</button>{apiKey && <button className="secondary-button danger-button" onClick={clearApiKey}>Clear key / sign out</button>}</div></div>{connectionError && <div className="inline-error">{connectionError}</div>}</section>
                <section className="panel quick-panel"><div className="panel-heading"><div><h3>Explore AGM</h3><p>Tools for inspecting memory behavior.</p></div></div>{navigation.slice(1, 5).map(item => <button className="quick-link" key={item.label} onClick={() => setPage(item.label)}><span className="quick-icon">{item.icon}</span><span>{item.label}</span><b>↗</b></button>)}</section>
              </div>
            </>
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
              <div className="panel query-panel"><div className="panel-heading"><div><h3>Query memory</h3><p>Send a real retrieval request to your AGM instance.</p></div><span className="panel-icon">⌕</span></div><label htmlFor="memory-query">YOUR QUESTION</label><textarea id="memory-query" rows={4} value={query} onChange={event => setQuery(event.target.value)} placeholder="What do I know about the Atlas project?" onKeyDown={event => { if (event.key === "Enter" && (event.metaKey || event.ctrlKey)) void runSearch(); }} /><div className="toggle-row"><label className="switch-label"><input type="checkbox" checked={expand} onChange={event => setExpand(event.target.checked)} /><span className="switch" />Graph expansion</label><label className="switch-label"><input type="checkbox" checked={includeContested} onChange={event => setIncludeContested(event.target.checked)} /><span className="switch" />Include contested</label></div><button className="primary-button full-button" onClick={() => void runSearch()} disabled={searching || !query.trim()}>{searching ? "Retrieving…" : "Run retrieval"} <span>↗</span></button>{searchError && <div className="inline-error">{searchError}</div>}<p className="query-hint">Uses POST /v1/memory/retrieve · Ctrl/⌘ + Enter to run</p></div>
              <div className="results-panel"><div className="results-heading"><div><h3>Retrieved context</h3><p>{result ? `${result.items.length} item(s) returned` : "Results will appear here"}</p></div>{result && <span className={result.abstain ? "status-tag warn" : "status-tag good"}>{result.abstain ? "ABSTAINED" : "ANSWERABLE"}</span>}</div>{result ? <><div className="route-summary"><span>Seeds <b>{result.route.seed_n}</b></span><span>Expanded <b>{result.route.expanded_n}</b></span><span>Graph <b>{result.route.expand_used ? "Used" : "Off"}</b></span></div>{result.abstain && <div className="abstain-note">AGM abstained{result.abstain_reason ? `: ${result.abstain_reason}` : "."}</div>}{result.items.map(item => <article className="memory-result" key={item.id}><div className="result-meta"><span>{item.kind}</span><span>{item.via ?? "seed"}</span>{item.trust_tier && <span>{item.trust_tier}</span>}</div><p>{item.text}</p><div className="result-footer"><span>{item.entity ? `${item.entity}${item.attribute ? ` · ${item.attribute}` : ""}` : "Unscoped memory"}</span><code>{item.id.slice(0, 12)}</code></div>{item.contested_with && <div className="contested-note">Conflict flagged: {item.contested_with}</div>}</article>)}<div className="untrusted-notice">◇ {result.notice}</div></> : <div className="empty-results"><div className="empty-symbol">⌕</div><strong>No retrieval run yet</strong><p>Enter a question to inspect the memories AGM selects and the route it takes.</p></div>}</div>
            </section>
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
    "Connections": "Review connected agents, scopes and access boundaries.",
    "Graph explorer": "Explore seed and expanded memory records grouped by entity."
  };
  return descriptions[page];
}

export default App;
