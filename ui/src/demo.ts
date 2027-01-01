// In-browser stand-in for the AGM API, used only when the dashboard is hosted on a public site.
type Row = { id: string; kind: string; text: string; entity: string; attribute: string; value: string; valid_from: string; valid_to: string | null; confidence: number; writer_id: string; trust_tier: string; contested_with: null; score: number };

export const isHosted = () => !["localhost", "127.0.0.1", "[::1]", ""].includes(window.location.hostname);

let next = 0;
const id = (p: string) => `${p}_demo${++next}`;
const now = () => new Date().toISOString();
const row = (entity: string, attribute: string, value: string): Row => ({ id: id("n"), kind: "fact", text: `${entity} ${attribute} is ${value}`, entity, attribute, value, valid_from: now(), valid_to: null, confidence: 1, writer_id: "demo", trust_tier: "trusted_agent", contested_with: null, score: 1 });
const rows: Row[] = [row("Atlas", "owner", "Priya"), row("Atlas", "deadline", "Friday"), row("Atlas", "database", "PostgreSQL")];
const sessions: any[] = [];
const connections: any[] = [];
const packets = new Map<string, any>();

const words = (t: string): string[] => Array.from(t.toLowerCase().match(/[\p{L}\p{N}]+/gu) ?? []);
function search(query: string) {
  const q = words(query);
  return rows.filter(r => !r.valid_to && words(r.entity).every(w => q.includes(w))
    && (words(r.attribute).some(w => q.includes(w)) || q.length === words(r.entity).length));
}
const add = (body: any) => {
  const old = rows.find(r => !r.valid_to && r.entity === body.entity && r.attribute === body.attribute);
  if (old && body.attribute) old.valid_to = now();
  const made = { ...row(body.entity ?? "", body.attribute ?? "", body.value ?? ""), text: body.text, kind: body.kind ?? "fact" };
  rows.push(made);
  return { status: old && body.attribute ? "superseded" : "added", item_id: made.id, redactions: 0, warnings: [] };
};

export function demoRequest(path: string, init: RequestInit = {}): unknown {
  const url = new URL(path, "http://demo");
  const p = url.pathname;
  const method = init.method ?? "GET";
  const body = init.body ? JSON.parse(String(init.body)) : {};
  const part = p.split("/");
  if (p === "/healthz") return { status: "ok", service: "agm-demo" };
  if (p === "/v1/memory" && method === "POST") return add(body);
  if (p === "/v1/memory/retrieve") {
    const items = search(body.query);
    return { items, route: { seed_n: items.length, expanded_n: 0, widened: false, expand_used: body.expand === true }, abstain: !items.length, abstain_reason: items.length ? null : "No stored memory clearly answers this.", notice: "Demo data." };
  }
  if (p === "/v1/memory/graph") {
    const live = rows.filter(r => !r.valid_to);
    return { entities: [...new Set(live.map(r => r.entity))].map(e => ({ id: e, name: e })), edges: [], facts: live.map(r => ({ ...r, entity_id: r.entity, status: "active" })), truncated: false };
  }
  if (p === "/v1/memory/history") return rows.filter(r => r.entity.toLowerCase() === url.searchParams.get("entity")?.toLowerCase() && (!url.searchParams.get("attribute") || r.attribute === url.searchParams.get("attribute")));
  if (part[2] === "memory" && part[4] === "supersede") return add(body.item);
  if (part[2] === "memory" && method === "DELETE") {
    const at = rows.findIndex(r => r.id === part[3]);
    if (at >= 0) rows.splice(at, 1);
    return { deleted: at >= 0, removed: {} };
  }
  if (p === "/v1/sessions" && method === "POST") {
    const made = { id: id("s"), label: body.label, status: "active", created_at: now(), updated_at: now() };
    sessions.unshift(made);
    return { ...made, token: "demo-token-not-real", scopes: body.scopes ?? ["memory:read", "memory:write"], expires_at: now() };
  }
  if (p === "/v1/sessions") return [...sessions];
  if (part[2] === "sessions") { const s = sessions.find(x => x.id === part[3]); if (s) s.status = "closed"; return { closed: Boolean(s) }; }
  if (p === "/v1/connections" && method === "POST") { const c = { ...body, id: id("c"), transport: "rest", created_at: now(), updated_at: now() }; connections.push(c); return c; }
  if (p === "/v1/connections") return [...connections];
  if (part[2] === "connections" && method === "DELETE") { const at = connections.findIndex(c => c.id === part[3]); if (at >= 0) connections.splice(at, 1); return { deleted: at >= 0 }; }
  if (part[2] === "connections") return { connection_id: part[3], ok: true, status_code: 200, latency_ms: 1, error: null };
  if (p === "/v1/active/context") { const items = search(body.query); return { prompt_context: items.map(i => i.text).join("\n"), estimated_tokens: items.length * 8, token_budget: body.token_budget ?? 1000, notice: "Demo data.", items, sections: [], conflicts: [] }; }
  if (p === "/v1/active/review") return { decisions: body.proposals.map((proposal: any) => ({ proposal, eligible: false, reason: "Review needs the installed app." })), note: "Demo data." };
  if (p === "/v1/handoff") { const packet = { id: id("h"), tenant_id: "demo", session_id: body.session_id }; packets.set(packet.id, body.task_state); return packet; }
  if (part[2] === "handoff" && part[4] === "resume") { const s = packets.get(part[3]); return { packet_id: part[3], goal: s?.goal ?? "", context: JSON.stringify(s ?? {}, null, 2), readback_prompt: "Restate the goal.", target_model: body.target_model, token_budget: body.token_budget, estimated_tokens: 20 }; }
  if (part[2] === "handoff") return { passed: true, mismatches: [] };
  throw new Error("This needs the installed AGM app.");
}
