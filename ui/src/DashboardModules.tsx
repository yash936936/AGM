import { useEffect, useMemo, useState } from "react";
import { useLive } from "./useLive";
import {
  ApiError,
  buildActiveContext,
  closeSession,
  createConnection,
  createSession,
  deleteConnection,
  fetchMemoryHistory,
  listConnections,
  listSessions,
  resumeHandoff,
  reviewMemoryProposals,
  retrieveMemories,
  saveHandoff,
  submitHandoffReadback,
  testConnection,
  type ActiveContextResponse,
  type ActiveReviewResponse,
  type ConnectionRecord,
  type ConnectionTestResult,
  type HandoffPacket,
  type HandoffResume,
  type MemoryHistoryItem,
  type ReadbackReport,
  type RetrievedMemory,
  type NewSession,
  type SessionRecord,
  type TaskState
} from "./api";

type ModulePage = "Active memory" | "Sessions" | "Event timeline" | "Connections" | "Graph explorer";

type Props = {
  page: ModulePage;
  baseUrl: string;
  apiKey: string;
};

function messageOf(error: unknown): string {
  return error instanceof ApiError || error instanceof Error ? error.message : "AGM request failed.";
}

function lines(value: string): string[] {
  return value.split("\n").map(item => item.trim()).filter(Boolean);
}

function mcpConfig(baseUrl: string, session: NewSession) {
  const launch = session.mcp ?? { command: "agm", args: ["serve-mcp"] };
  return JSON.stringify({ mcpServers: { agm: { ...launch, env: { AGM_BASE_URL: baseUrl.replace(/\/$/, ""), AGM_API_KEY: session.token } } } }, null, 2);
}

function ErrorText({ children }: { children: string }) {
  return children ? <div className="inline-error" role="alert">{children}</div> : null;
}

function NeedKey() {
  return <section className="panel module-card"><h2>Connect an API key</h2><p>Enter an AGM API key in the Overview connection panel. The dashboard keeps it in memory only.</p></section>;
}

export default function DashboardModules({ page, baseUrl, apiKey }: Props) {
  if (!apiKey.trim()) return <NeedKey />;
  if (page === "Active memory") return <ActiveMemory baseUrl={baseUrl} apiKey={apiKey} />;
  if (page === "Sessions") return <Sessions baseUrl={baseUrl} apiKey={apiKey} />;
  if (page === "Event timeline") return <EventTimeline baseUrl={baseUrl} apiKey={apiKey} />;
  if (page === "Connections") return <Connections baseUrl={baseUrl} apiKey={apiKey} />;
  return <GraphExplorer baseUrl={baseUrl} apiKey={apiKey} />;
}

function ActiveMemory({ baseUrl, apiKey }: Omit<Props, "page">) {
  const [query, setQuery] = useState("");
  const [profileQueries, setProfileQueries] = useState("user preferences");
  const [goalQueries, setGoalQueries] = useState("active goals");
  const [entity, setEntity] = useState("");
  const [tokenBudget, setTokenBudget] = useState(2000);
  const [expand, setExpand] = useState(true);
  const [highStakes, setHighStakes] = useState(false);
  const [includeContested, setIncludeContested] = useState(false);
  const [context, setContext] = useState<ActiveContextResponse | null>(null);
  const [contextError, setContextError] = useState("");
  const [contextLoading, setContextLoading] = useState(false);
  const [currentMessage, setCurrentMessage] = useState("");
  const [action, setAction] = useState<"write" | "correct" | "history" | "delete">("write");
  const [evidenceQuote, setEvidenceQuote] = useState("");
  const [proposalEntity, setProposalEntity] = useState("");
  const [attribute, setAttribute] = useState("");
  const [value, setValue] = useState("");
  const [targetId, setTargetId] = useState("");
  const [reason, setReason] = useState("");
  const [review, setReview] = useState<ActiveReviewResponse | null>(null);
  const [reviewError, setReviewError] = useState("");
  const [reviewLoading, setReviewLoading] = useState(false);

  const runContext = async () => {
    if (!query.trim()) return;
    setContextLoading(true);
    setContextError("");
    setContext(null);
    try {
      setContext(await buildActiveContext(baseUrl, apiKey, {
        query: query.trim(),
        profile_queries: lines(profileQueries),
        goal_queries: lines(goalQueries),
        entity: entity.trim() || undefined,
        token_budget: tokenBudget,
        expand,
        high_stakes: highStakes,
        include_contested: includeContested
      }));
    } catch (error) {
      setContextError(messageOf(error));
    } finally {
      setContextLoading(false);
    }
  };

  const runReview = async () => {
    if (!currentMessage.trim()) return;
    setReviewLoading(true);
    setReviewError("");
    setReview(null);
    try {
      setReview(await reviewMemoryProposals(baseUrl, apiKey, currentMessage, [{
        action,
        evidence_quote: evidenceQuote,
        entity: proposalEntity || undefined,
        attribute: attribute || undefined,
        value: value || undefined,
        target_memory_id: targetId || undefined,
        reason
      }]));
    } catch (error) {
      setReviewError(messageOf(error));
    } finally {
      setReviewLoading(false);
    }
  };

  return (
    <div className="module-stack">
      <section className="panel module-card">
        <div className="panel-heading"><div><h2>Before the model answers</h2><p>Build a bounded, conflict-aware context pack from the current query, profile and goals.</p></div><span className="panel-icon">✳</span></div>
        <div className="module-fields">
          <label className="wide">CURRENT QUERY<textarea rows={2} value={query} onChange={event => setQuery(event.target.value)} placeholder="What should I work on next?" /></label>
          <label>PROFILE / PREFERENCE QUERIES<textarea rows={2} value={profileQueries} onChange={event => setProfileQueries(event.target.value)} placeholder="One search per line" /></label>
          <label>ACTIVE GOAL QUERIES<textarea rows={2} value={goalQueries} onChange={event => setGoalQueries(event.target.value)} placeholder="One search per line" /></label>
          <label>ENTITY FILTER <span className="optional">OPTIONAL</span><input value={entity} onChange={event => setEntity(event.target.value)} placeholder="Exact entity" /></label>
          <label>TOKEN BUDGET<input type="number" min={1} max={100000} value={tokenBudget} onChange={event => setTokenBudget(Math.max(1, Math.min(100000, Number(event.target.value) || 1)))} /></label>
        </div>
        <div className="toggle-row">
          <label className="switch-label"><input type="checkbox" checked={expand} onChange={event => setExpand(event.target.checked)} /><span className="switch" />Graph expansion</label>
          <label className="switch-label"><input type="checkbox" checked={highStakes} onChange={event => setHighStakes(event.target.checked)} /><span className="switch" />High stakes</label>
          <label className="switch-label"><input type="checkbox" checked={includeContested} onChange={event => setIncludeContested(event.target.checked)} /><span className="switch" />Include contested</label>
        </div>
        <button className="primary-button" onClick={() => void runContext()} disabled={contextLoading || !query.trim()}>{contextLoading ? "Building context…" : "Build context pack"} <span>↗</span></button>
        <ErrorText>{contextError}</ErrorText>
      </section>

      {context && <section className="panel module-card">
        <div className="module-stats"><div><span>Estimated tokens</span><strong>{context.estimated_tokens.toLocaleString()}</strong></div><div><span>Token budget</span><strong>{context.token_budget.toLocaleString()}</strong></div><div><span>Selected records</span><strong>{context.items.length}</strong></div><div><span>Conflicts</span><strong>{context.conflicts.length}</strong></div></div>
        {context.conflicts.map((conflict, index) => <div className="contested-note" key={index}>Conflict: {conflict.entity} / {conflict.attribute}. Values: {conflict.values.join(", ")}</div>)}
        <div className="panel-heading module-subheading"><div><h3>Prompt context</h3><p>Untrusted retrieved data. Review before passing it to a model.</p></div><button className="secondary-button" onClick={() => void navigator.clipboard?.writeText(context.prompt_context)}>Copy context</button></div>
        <pre className="context-preview">{context.prompt_context}</pre>
        <div className="module-section-list">{context.sections.map((section, index) => <div key={index}><strong>{section.name}</strong><span>{section.query}</span><small>{section.item_ids.length} matching record(s)</small></div>)}</div>
        <p className="module-note">{context.notice}</p>
      </section>}

      <section className="panel module-card">
        <div className="panel-heading"><div><h2>After the model responds</h2><p>Check whether a proposed memory action is grounded in the current user message.</p></div><span className="panel-icon">✓</span></div>
        <label className="wide">CURRENT USER MESSAGE<textarea rows={3} value={currentMessage} onChange={event => setCurrentMessage(event.target.value)} placeholder="Paste the user's exact message here." /></label>
        <div className="module-fields">
          <label>ACTION<select value={action} onChange={event => setAction(event.target.value as typeof action)}><option value="write">Write</option><option value="correct">Correct</option><option value="history">History</option><option value="delete">Delete</option></select></label>
          <label>ENTITY<input value={proposalEntity} onChange={event => setProposalEntity(event.target.value)} /></label>
          <label>ATTRIBUTE<input value={attribute} onChange={event => setAttribute(event.target.value)} /></label>
          <label>VALUE<input value={value} onChange={event => setValue(event.target.value)} /></label>
          <label className="wide">EVIDENCE QUOTE <span className="optional">MUST MATCH VERBATIM FOR WRITES / CORRECTIONS</span><textarea rows={2} value={evidenceQuote} onChange={event => setEvidenceQuote(event.target.value)} /></label>
          <label>TARGET MEMORY ID <span className="optional">REQUIRED FOR CORRECT / DELETE</span><input value={targetId} onChange={event => setTargetId(event.target.value)} /></label>
          <label>REASON<input value={reason} onChange={event => setReason(event.target.value)} /></label>
        </div>
        <button className="secondary-button" onClick={() => void runReview()} disabled={reviewLoading || !currentMessage.trim()}>{reviewLoading ? "Reviewing…" : "Review proposal"}</button>
        <ErrorText>{reviewError}</ErrorText>
        {review && <div className="review-results">
          {review.decisions.map((decision, index) => <article className="review-decision" key={index}><span className={decision.eligible ? "status-tag good" : "status-tag warn"}>{decision.eligible ? "ELIGIBLE" : "REJECTED"}</span><strong>{decision.proposal.action} · {decision.proposal.entity || "no entity"}</strong><p>{decision.reason}</p></article>)}
          <p className="module-note">{review.note}</p>
        </div>}
        <div className="warning-note">This policy check is advisory only. It never writes memory or authorizes a mutation. Confirm with the user and use the existing scoped memory endpoints for any approved action.</div>
      </section>
    </div>
  );
}

function Sessions({ baseUrl, apiKey }: Omit<Props, "page">) {
  const [sessions, setSessions] = useState<SessionRecord[]>([]);
  const [label, setLabel] = useState("");
  const [readOnly, setReadOnly] = useState(false);
  const [issued, setIssued] = useState<NewSession | null>(null);
  const [copied, setCopied] = useState("");
  const [selectedSession, setSelectedSession] = useState("");
  const [sessionError, setSessionError] = useState("");
  const [loading, setLoading] = useState(false);
  const [goal, setGoal] = useState("");
  const [plan, setPlan] = useState("");
  const [progress, setProgress] = useState("");
  const [decisions, setDecisions] = useState("");
  const [questions, setQuestions] = useState("");
  const [filesTouched, setFilesTouched] = useState("");
  const [toolsUsed, setToolsUsed] = useState("");
  const [corrections, setCorrections] = useState("");
  const [packet, setPacket] = useState<HandoffPacket | null>(null);
  const [targetModel, setTargetModel] = useState("target-model");
  const [tokenBudget, setTokenBudget] = useState(4000);
  const [resume, setResume] = useState<HandoffResume | null>(null);
  const [readbackGoal, setReadbackGoal] = useState("");
  const [readbackDecisions, setReadbackDecisions] = useState("");
  const [readbackQuestions, setReadbackQuestions] = useState("");
  const [readbackReport, setReadbackReport] = useState<ReadbackReport | null>(null);

  const refresh = async () => {
    setLoading(true);
    setSessionError("");
    try {
      const rows = await listSessions(baseUrl, apiKey);
      setSessions(rows);
      setSelectedSession(current => rows.some(row => row.id === current) ? current : rows.find(row => row.status === "active")?.id ?? rows[0]?.id ?? "");
    } catch (error) {
      setSessionError(messageOf(error));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { void refresh(); }, [baseUrl, apiKey]);
  // Quiet background refresh: no spinner, and a failed poll keeps the last good list.
  useLive(() => { void listSessions(baseUrl, apiKey).then(setSessions, () => undefined); }, Boolean(apiKey));

  const create = async () => {
    setSessionError("");
    try {
      setIssued(null);
      setCopied("");
      const row = await createSession(baseUrl, apiKey, label, readOnly);
      if (row.token) setIssued(row);
      setLabel("");
      await refresh();
      setSelectedSession(row.id);
    } catch (error) {
      setSessionError(messageOf(error));
    }
  };

  const close = async (id: string) => {
    setSessionError("");
    try {
      await closeSession(baseUrl, apiKey, id);
      await refresh();
    } catch (error) {
      setSessionError(messageOf(error));
    }
  };

  const save = async () => {
    if (!selectedSession || !goal.trim()) return;
    setSessionError("");
    setPacket(null);
    setResume(null);
    try {
      const taskState: TaskState = {
        goal: goal.trim(),
        plan: lines(plan),
        progress: lines(progress),
        decisions: lines(decisions).map(text => ({ text })),
        open_questions: lines(questions),
        files_touched: lines(filesTouched),
        tools_used: lines(toolsUsed),
        corrections: lines(corrections)
      };
      setPacket(await saveHandoff(baseUrl, apiKey, selectedSession, taskState));
    } catch (error) {
      setSessionError(messageOf(error));
    }
  };

  const resumePacket = async () => {
    if (!packet || !targetModel.trim()) return;
    setSessionError("");
    setResume(null);
    try {
      setResume(await resumeHandoff(baseUrl, apiKey, packet.id, targetModel.trim(), tokenBudget));
    } catch (error) {
      setSessionError(messageOf(error));
    }
  };

  const readback = async () => {
    if (!packet || !readbackGoal.trim()) return;
    setSessionError("");
    setReadbackReport(null);
    try {
      setReadbackReport(await submitHandoffReadback(baseUrl, apiKey, packet.id, {
        goal: readbackGoal.trim(),
        decisions: lines(readbackDecisions),
        open_items: lines(readbackQuestions)
      }));
    } catch (error) {
      setSessionError(messageOf(error));
    }
  };

  return (
    <div className="module-stack">
      <section className="panel module-card">
        <div className="panel-heading"><div><h2>Sessions</h2><p>Sessions are scoped to the authenticated tenant, project and writer.</p></div><button className="secondary-button" onClick={() => void refresh()} disabled={loading}>{loading ? "Refreshing…" : "Refresh"}</button></div>
        <div className="module-inline-form"><input aria-label="Session label" value={label} onChange={event => setLabel(event.target.value)} placeholder="New session label" /><button className="primary-button" onClick={() => void create()}>Create session <span>↗</span></button></div>
        <label className="check-row"><input type="checkbox" checked={readOnly} onChange={event => setReadOnly(event.target.checked)} /> Read-only token</label>
        {issued && <div className="token-card" role="status">
          <strong>Token for “{issued.label || issued.id}” is shown only now</strong>
          <p>Expires {issued.expires_at}. Add this to your MCP host configuration. Run the agent on the same machine as AGM.</p>
          <pre className="mcp-config"><code>{mcpConfig(baseUrl, issued)}</code></pre>
          <div className="connection-controls">
            <button className="primary-button" onClick={() => void navigator.clipboard.writeText(mcpConfig(baseUrl, issued)).then(() => setCopied("Copied."), () => setCopied("Copy failed. Select the text and copy it manually."))}>Copy configuration</button>
            <button className="secondary-button" onClick={() => setIssued(null)}>Dismiss</button>
            <span>{copied}</span>
          </div>
        </div>}
        <ErrorText>{sessionError}</ErrorText>
        <div className="session-list">{sessions.map(session => <article className={selectedSession === session.id ? "session-row selected" : "session-row"} key={session.id}>
          <button className="session-select" onClick={() => setSelectedSession(session.id)}><strong>{session.label || "Untitled session"}</strong><span>{session.id}</span><small>{session.status} · updated {session.updated_at}</small></button>
          <span className={session.status === "active" ? "status-tag good" : "status-tag neutral"}>{session.status.toUpperCase()}</span>
          {session.status === "active" && <button className="secondary-button" onClick={() => void close(session.id)}>Close</button>}
        </article>)}</div>
        {!sessions.length && !loading && <p className="module-note">No sessions found for this writer.</p>}
      </section>

      <section className="panel module-card">
        <div className="warning-note">Saved packets can be resumed and read back when their IDs are available. The current REST API has no packet-list endpoint, so this screen does not claim to browse older packets.</div>
        <div className="panel-heading"><div><h2>Save a handoff packet</h2><p>Capture the task state for another model. The packet is tenant-scoped.</p></div><span className="panel-icon">⇄</span></div>
        <label>SESSION<select value={selectedSession} onChange={event => setSelectedSession(event.target.value)}><option value="">Choose an active session</option>{sessions.filter(row => row.status === "active").map(row => <option key={row.id} value={row.id}>{row.label || row.id}</option>)}</select></label>
        <label>GOAL<input value={goal} onChange={event => setGoal(event.target.value)} placeholder="What is the task?" /></label>
        <div className="module-fields">
          <label>PLAN<textarea rows={3} value={plan} onChange={event => setPlan(event.target.value)} placeholder="One item per line" /></label>
          <label>PROGRESS<textarea rows={3} value={progress} onChange={event => setProgress(event.target.value)} placeholder="One item per line" /></label>
          <label>DECISIONS<textarea rows={3} value={decisions} onChange={event => setDecisions(event.target.value)} placeholder="One decision per line" /></label>
          <label>OPEN QUESTIONS<textarea rows={3} value={questions} onChange={event => setQuestions(event.target.value)} placeholder="One question per line" /></label>
          <label>FILES TOUCHED<textarea rows={2} value={filesTouched} onChange={event => setFilesTouched(event.target.value)} /></label>
          <label>TOOLS USED<textarea rows={2} value={toolsUsed} onChange={event => setToolsUsed(event.target.value)} /></label>
          <label className="wide">CORRECTIONS<textarea rows={2} value={corrections} onChange={event => setCorrections(event.target.value)} /></label>
        </div>
        <button className="primary-button" onClick={() => void save()} disabled={!selectedSession || !goal.trim()}>Save handoff <span>↗</span></button>
        {packet && <div className="success-note">Packet saved: <code>{packet.id}</code></div>}
      </section>

      {packet && <section className="panel module-card">
        <div className="panel-heading"><div><h2>Resume and verify</h2><p>Build a bounded context packet, then compare the target model's readback.</p></div></div>
        <div className="module-inline-form"><input aria-label="Target model" value={targetModel} onChange={event => setTargetModel(event.target.value)} placeholder="Target model name" /><input aria-label="Token budget" type="number" min={1} max={1000000} value={tokenBudget} onChange={event => setTokenBudget(Math.max(1, Math.min(1000000, Number(event.target.value) || 1)))} /><button className="primary-button" onClick={() => void resumePacket()}>Resume packet <span>↗</span></button></div>
        {resume && <><div className="module-stats"><div><span>Target model</span><strong>{resume.target_model}</strong></div><div><span>Estimated tokens</span><strong>{resume.estimated_tokens}</strong></div><div><span>Budget</span><strong>{resume.token_budget}</strong></div></div><pre className="context-preview">{resume.context}</pre><p className="module-note">{resume.readback_prompt}</p></>}
        <div className="module-fields">
          <label>READBACK GOAL<input value={readbackGoal} onChange={event => setReadbackGoal(event.target.value)} placeholder="Target model's understanding of the goal" /></label>
          <label>READBACK DECISIONS<textarea rows={2} value={readbackDecisions} onChange={event => setReadbackDecisions(event.target.value)} placeholder="One decision per line" /></label>
          <label className="wide">READBACK OPEN ITEMS<textarea rows={2} value={readbackQuestions} onChange={event => setReadbackQuestions(event.target.value)} placeholder="One open item per line" /></label>
        </div>
        <button className="secondary-button" onClick={() => void readback()} disabled={!readbackGoal.trim()}>Compare readback</button>
        {readbackReport && <div className="review-results"><span className={readbackReport.passed ? "status-tag good" : "status-tag warn"}>{readbackReport.passed ? "READBACK PASSED" : "READBACK MISMATCHES"}</span>{readbackReport.mismatches.map((item, index) => <p key={index}>{item}</p>)}</div>}
      </section>}
    </div>
  );
}

function EventTimeline({ baseUrl, apiKey }: Omit<Props, "page">) {
  const [entity, setEntity] = useState("");
  const [attribute, setAttribute] = useState("");
  const [items, setItems] = useState<MemoryHistoryItem[] | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const load = async () => {
    if (!entity.trim()) return;
    setLoading(true);
    setError("");
    setItems(null);
    try {
      setItems(await fetchMemoryHistory(baseUrl, apiKey, entity.trim(), attribute));
    } catch (reason) {
      setError(messageOf(reason));
    } finally {
      setLoading(false);
    }
  };

  useLive(() => {
    if (entity.trim()) void fetchMemoryHistory(baseUrl, apiKey, entity.trim(), attribute).then(setItems, () => undefined);
  }, items !== null);

  return (
    <div className="module-stack">
      <section className="panel module-card">
        <div className="panel-heading"><div><h2>Memory change timeline</h2><p>Browse an entity's recorded fact history in event order.</p></div><span className="panel-icon">◷</span></div>
        <div className="module-inline-form"><input aria-label="Entity" value={entity} onChange={event => setEntity(event.target.value)} placeholder="Exact entity name" /><input aria-label="Attribute" value={attribute} onChange={event => setAttribute(event.target.value)} placeholder="Attribute (optional)" /><button className="primary-button" onClick={() => void load()} disabled={loading || !entity.trim()}>{loading ? "Loading…" : "Load timeline"} <span>↗</span></button></div>
        <ErrorText>{error}</ErrorText>
      </section>
      {items && <section className="panel module-card">
        <div className="panel-heading"><div><h2>{entity} history</h2><p>{items.length} record(s), returned by the tenant-scoped history endpoint.</p></div><span className="status-tag neutral">EVENT ORDER</span></div>
        {items.length ? <div className="timeline-list">{items.map((item, index) => <article className="timeline-item" key={item.id}>
          <div className="timeline-marker">{index + 1}</div><div className="timeline-content">
            <div className="result-meta"><span>{item.kind}</span><span>{item.trust_tier}</span>{item.valid_to && <span>SUPERSEDED</span>}</div>
            <strong>{item.entity || entity}{item.attribute ? ` · ${item.attribute}` : ""}</strong><p>{item.text}</p>
            <div className="history-detail"><span>Valid from {item.valid_from}</span>{item.valid_to && <span>Valid to {item.valid_to}</span>}<span>Writer {item.writer_id}</span><span>Confidence {(item.confidence * 100).toFixed(0)}%</span></div>
            <code>{item.id}</code>
          </div>
        </article>)}</div> : <div className="empty-results"><strong>No visible history found</strong><p>No matching, non-quarantined records were returned.</p></div>}
      </section>}
      <p className="module-note">The current REST API exposes entity history, not the raw event-log feed. This timeline displays the history projection and does not reveal raw event payloads.</p>
    </div>
  );
}

function Connections({ baseUrl, apiKey }: Omit<Props, "page">) {
  const [connections, setConnections] = useState<ConnectionRecord[]>([]);
  const [name, setName] = useState("");
  const [endpoint, setEndpoint] = useState("http://127.0.0.1:8765");
  const [scopes, setScopes] = useState<string[]>(["memory:read"]);
  const [results, setResults] = useState<Record<string, ConnectionTestResult>>({});
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const refresh = async () => {
    setLoading(true);
    setError("");
    try {
      setConnections(await listConnections(baseUrl, apiKey));
    } catch (reason) {
      setError(messageOf(reason));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { void refresh(); }, [baseUrl, apiKey]);

  const toggleScope = (scope: string) => {
    setScopes(current => current.includes(scope) ? current.filter(item => item !== scope) : [...current, scope]);
  };

  const create = async () => {
    setError("");
    try {
      await createConnection(baseUrl, apiKey, { name: name.trim(), endpoint: endpoint.trim(), scopes });
      setName("");
      await refresh();
    } catch (reason) {
      setError(messageOf(reason));
    }
  };

  const test = async (id: string) => {
    setError("");
    try {
      const result = await testConnection(baseUrl, apiKey, id);
      setResults(current => ({ ...current, [id]: result }));
    } catch (reason) {
      setError(messageOf(reason));
    }
  };

  const remove = async (id: string) => {
    if (!window.confirm("Delete this connection record?")) return;
    setError("");
    try {
      await deleteConnection(baseUrl, apiKey, id);
      setResults(current => { const next = { ...current }; delete next[id]; return next; });
      await refresh();
    } catch (reason) {
      setError(messageOf(reason));
    }
  };

  return (
    <div className="module-stack">
      <section className="panel module-card">
        <div className="panel-heading"><div><h2>Register a local connection</h2><p>Connection metadata only. AGM does not store another agent's API key here.</p></div><span className="panel-icon">⌘</span></div>
        <div className="module-fields">
          <label>CONNECTION NAME<input value={name} onChange={event => setName(event.target.value)} placeholder="Local agent" /></label>
          <label>LOOPBACK API ENDPOINT<input value={endpoint} onChange={event => setEndpoint(event.target.value)} placeholder="http://127.0.0.1:8765" /></label>
        </div>
        <div className="scope-picker"><strong>Granted scopes</strong>{["memory:read", "memory:write", "memory:delete"].map(scope => <label key={scope}><input type="checkbox" checked={scopes.includes(scope)} onChange={() => toggleScope(scope)} />{scope}</label>)}</div>
        <button className="primary-button" onClick={() => void create()} disabled={!name.trim() || !endpoint.trim() || scopes.length === 0}>Add connection <span>↗</span></button>
        <p className="module-note">The API accepts only literal loopback HTTP endpoints (127.0.0.1 or ::1), with no credentials, path, query or fragment. The server enforces this boundary.</p>
        <ErrorText>{error}</ErrorText>
      </section>
      <section className="panel module-card">
        <div className="panel-heading"><div><h2>Connections and permissions</h2><p>Records are scoped to the authenticated tenant, project and writer. An admin-scoped key is required.</p></div><button className="secondary-button" onClick={() => void refresh()} disabled={loading}>{loading ? "Refreshing…" : "Refresh"}</button></div>
        {connections.map(connection => <article className="connection-row" key={connection.id}>
          <div><strong>{connection.name}</strong><span>{connection.endpoint}</span><small>{connection.transport} · added {connection.created_at}</small><div className="scope-list">{connection.scopes.map(scope => <span key={scope}>{scope}</span>)}</div>
            {results[connection.id] && <p className={results[connection.id].ok ? "connection-result ok" : "connection-result fail"}>{results[connection.id].ok ? "Reachable" : results[connection.id].error || "Health check failed"} · {results[connection.id].latency_ms ?? "—"} ms</p>}
          </div>
          <div className="connection-actions"><button className="secondary-button" onClick={() => void test(connection.id)}>Test</button><button className="secondary-button danger-button" onClick={() => void remove(connection.id)}>Delete</button></div>
        </article>)}
        {!connections.length && !loading && <p className="module-note">No connection records registered for this writer.</p>}
      </section>
    </div>
  );
}

function GraphExplorer({ baseUrl, apiKey }: Omit<Props, "page">) {
  const [query, setQuery] = useState("");
  const [items, setItems] = useState<RetrievedMemory[]>([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const entities = useMemo(() => [...new Set(items.map(item => item.entity || "Unscoped records"))], [items]);

  const explore = async () => {
    if (!query.trim()) return;
    setLoading(true);
    setError("");
    setItems([]);
    try {
      const result = await retrieveMemories(baseUrl, apiKey, { query: query.trim(), k: 20, expand: true, include_contested: true });
      setItems(result.items);
    } catch (reason) {
      setError(messageOf(reason));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="module-stack">
      <section className="panel module-card">
        <div className="panel-heading"><div><h2>Explore retrieved graph context</h2><p>Search a topic and inspect the records returned by graph-enabled retrieval.</p></div><span className="panel-icon">⌘</span></div>
        <div className="module-inline-form"><input aria-label="Graph query" value={query} onChange={event => setQuery(event.target.value)} placeholder="e.g. What depends on the Atlas project?" /><button className="primary-button" onClick={() => void explore()} disabled={loading || !query.trim()}>{loading ? "Exploring…" : "Explore graph"} <span>↗</span></button></div>
        <ErrorText>{error}</ErrorText>
      </section>
      {items.length > 0 && <section className="panel module-card">
        <div className="module-stats"><div><span>Records</span><strong>{items.length}</strong></div><div><span>Entities</span><strong>{entities.length}</strong></div><div><span>Expanded</span><strong>{items.filter(item => item.via === "expand").length}</strong></div></div>
        <div className="graph-board">
          <div className="graph-root">AGM retrieval</div>
          <div className="graph-clusters">{entities.map(entity => <section className="graph-cluster" key={entity}>
            <div className="graph-entity">{entity}</div>
            {items.filter(item => (item.entity || "Unscoped records") === entity).map(item => <article className="graph-fact" key={item.id}>
              <span className={item.via === "expand" ? "graph-link expanded" : "graph-link"} />
              <div><strong>{item.attribute || item.kind}</strong><p>{item.text}</p><small>{item.via || "seed"} · {item.trust_tier} · {item.id.slice(0, 12)}</small></div>
            </article>)}
          </section>)}</div>
        </div>
      </section>}
      <p className="module-note">This view groups retrieval results by entity and marks seed versus expanded records. The current REST API does not expose a raw edge-list endpoint, so this is a retrieval-derived graph view, not a complete database graph inspector.</p>
    </div>
  );
}
