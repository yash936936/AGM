import { demoRequest, isHosted } from "./demo";
export type ApiHealth = { status: string; service: string };

export type RetrievedMemory = {
  id: string;
  kind: string;
  text: string;
  entity?: string | null;
  attribute?: string | null;
  value?: string | null;
  valid_from?: string | null;
  valid_to?: string | null;
  confidence?: number;
  trust_tier?: string;
  writer_id?: string;
  contested_with?: string | null;
  score?: number;
  via?: "seed" | "expand";
};

export type RetrieveResponse = {
  items: RetrievedMemory[];
  route: {
    seed_n: number;
    expanded_n: number;
    widened: boolean;
    expand_used: boolean;
  };
  abstain: boolean;
  abstain_reason?: string | null;
  notice: string;
};

export class ApiError extends Error {
  constructor(message: string, readonly status?: number) {
    super(message);
    this.name = "ApiError";
  }
}

export async function request<T>(
  baseUrl: string,
  apiKey: string,
  path: string,
  init: RequestInit = {}
): Promise<T> {
  if (isHosted()) {
    try {
      return demoRequest(path, init) as T;
    } catch (error) {
      throw new ApiError(error instanceof Error ? error.message : "Demo request failed.");
    }
  }
  let base: URL;
  try {
    base = new URL(baseUrl);
  } catch {
    throw new ApiError("AGM API address must be a local loopback HTTP URL.");
  }
  const host = base.hostname.toLowerCase();
  if (
    base.protocol !== "http:" ||
    !["localhost", "127.0.0.1", "[::1]"].includes(host) ||
    base.username ||
    base.password ||
    base.search ||
    base.hash
  ) {
    throw new ApiError("AGM API address must be a local loopback HTTP URL. API keys are never sent to remote hosts.");
  }
  const url = new URL(path, base.href.endsWith("/") ? base.href : base.href + "/");
  if (url.origin !== base.origin) {
    throw new ApiError("AGM API requests must stay on the configured loopback origin.");
  }
  const headers = new Headers(init.headers);
  headers.set("Accept", "application/json");
  if (apiKey) headers.set("X-API-Key", apiKey);
  if (init.body) headers.set("Content-Type", "application/json");

  let response: Response;
  try {
    response = await fetch(url, { ...init, headers, redirect: "error" });
  } catch {
    throw new ApiError("Could not reach AGM. Check that the local API is running.");
  }

  if (!response.ok) {
    const messages: Record<number, string> = {
      401: "API key is missing or invalid.",
      403: "This API key does not have permission for this operation.",
      404: "The requested AGM resource was not found.",
      422: "AGM rejected the request."
    };
    const body: unknown = await response.json().catch(() => null);
    const detail = body && typeof body === "object" && "detail" in body && typeof body.detail === "string" ? body.detail : "";
    const base = messages[response.status] ?? `AGM returned HTTP ${response.status}.`;
    throw new ApiError(detail ? `${base} ${detail}` : base, response.status);
  }
  return response.json() as Promise<T>;
}

export async function checkHealth(baseUrl: string): Promise<ApiHealth> {
  return request<ApiHealth>(baseUrl, "", "/healthz");
}

export async function retrieveMemories(
  baseUrl: string,
  apiKey: string,
  payload: { query: string; k: number; expand?: boolean; include_contested: boolean }
): Promise<RetrieveResponse> {
  return request<RetrieveResponse>(baseUrl, apiKey, "/v1/memory/retrieve", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export type MemoryHistoryItem = {
  id: string;
  kind: string;
  text: string;
  entity?: string | null;
  attribute?: string | null;
  value?: string | null;
  valid_from: string;
  valid_to?: string | null;
  confidence: number;
  writer_id: string;
  trust_tier: string;
  contested_with?: string | null;
  status?: string;
};

export type GraphData = {
  entities: { id: string; name: string }[];
  edges: { source: string; target: string }[];
  facts: { id: string; entity_id: string; kind: string; attribute: string | null; value: string | null; text: string; status: string; trust_tier: string }[];
  truncated: boolean;
};

export const fetchGraph = (baseUrl: string, apiKey: string) => request<GraphData>(baseUrl, apiKey, "/v1/memory/graph");

export async function fetchMemoryHistory(
  baseUrl: string,
  apiKey: string,
  entity: string,
  attribute?: string
): Promise<MemoryHistoryItem[]> {
  const params = new URLSearchParams({ entity });
  if (attribute?.trim()) params.set("attribute", attribute.trim());
  return request<MemoryHistoryItem[]>(baseUrl, apiKey, `/v1/memory/history?${params.toString()}`);
}


export type ActiveContextRequest = {
  query: string;
  profile_queries?: string[];
  goal_queries?: string[];
  entity?: string;
  k?: number;
  token_budget?: number;
  expand?: boolean;
  high_stakes?: boolean;
  include_contested?: boolean;
};

export type ActiveContextResponse = {
  prompt_context: string;
  estimated_tokens: number;
  token_budget: number;
  notice: string;
  items: RetrievedMemory[];
  sections: { name: string; query: string; item_ids: string[] }[];
  conflicts: { entity: string; attribute: string; values: string[]; memory_ids: string[] }[];
};

export type MemoryProposal = {
  action: "write" | "correct" | "history" | "delete";
  evidence_quote?: string;
  entity?: string;
  attribute?: string;
  value?: string;
  target_memory_id?: string;
  reason?: string;
};

export type ActiveReviewResponse = {
  decisions: { proposal: MemoryProposal; eligible: boolean; reason: string }[];
  note: string;
};

export type SessionRecord = {
  id: string;
  label: string;
  status: "active" | "closed";
  created_at: string;
  updated_at: string;
  closed_at?: string | null;
};

export type TaskState = {
  goal: string;
  plan: string[];
  progress: string[];
  decisions: { text: string; rationale?: string }[];
  open_questions: string[];
  files_touched: string[];
  tools_used: string[];
  corrections: string[];
};

export type HandoffPacket = { id: string; tenant_id: string; session_id: string };

export type HandoffResume = {
  packet_id: string;
  goal: string;
  context: string;
  readback_prompt: string;
  target_model: string;
  token_budget: number;
  estimated_tokens: number;
};

export type ReadbackReport = { passed: boolean; mismatches: string[] };

export type ConnectionRecord = {
  id: string;
  name: string;
  transport: "rest";
  endpoint: string;
  scopes: string[];
  created_at: string;
  updated_at: string;
};

export type ConnectionTestResult = {
  connection_id: string;
  ok: boolean;
  status_code: number | null;
  latency_ms: number | null;
  error: string | null;
};

export async function buildActiveContext(
  baseUrl: string,
  apiKey: string,
  payload: ActiveContextRequest
): Promise<ActiveContextResponse> {
  return request<ActiveContextResponse>(baseUrl, apiKey, "/v1/active/context", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export async function reviewMemoryProposals(
  baseUrl: string,
  apiKey: string,
  current_user_message: string,
  proposals: MemoryProposal[]
): Promise<ActiveReviewResponse> {
  return request<ActiveReviewResponse>(baseUrl, apiKey, "/v1/active/review", {
    method: "POST",
    body: JSON.stringify({ current_user_message, proposals })
  });
}

export async function listSessions(baseUrl: string, apiKey: string): Promise<SessionRecord[]> {
  return request<SessionRecord[]>(baseUrl, apiKey, "/v1/sessions?limit=100");
}

export type NewSession = SessionRecord & { token: string; scopes: string[]; expires_at: string; mcp?: { command: string; args: string[] } };

export async function createSession(baseUrl: string, apiKey: string, label: string, readOnly = false): Promise<NewSession> {
  return request<NewSession>(baseUrl, apiKey, "/v1/sessions", {
    method: "POST",
    body: JSON.stringify(readOnly ? { label, scopes: ["memory:read"] } : { label })
  });
}

export async function closeSession(baseUrl: string, apiKey: string, sessionId: string): Promise<{ closed: boolean }> {
  return request<{ closed: boolean }>(baseUrl, apiKey, `/v1/sessions/${encodeURIComponent(sessionId)}/close`, {
    method: "POST",
    body: JSON.stringify({})
  });
}

export async function saveHandoff(
  baseUrl: string,
  apiKey: string,
  session_id: string,
  task_state: TaskState
): Promise<HandoffPacket> {
  return request<HandoffPacket>(baseUrl, apiKey, "/v1/handoff", {
    method: "POST",
    body: JSON.stringify({ session_id, task_state })
  });
}

export async function resumeHandoff(
  baseUrl: string,
  apiKey: string,
  packetId: string,
  target_model: string,
  token_budget: number
): Promise<HandoffResume> {
  return request<HandoffResume>(baseUrl, apiKey, `/v1/handoff/${encodeURIComponent(packetId)}/resume`, {
    method: "POST",
    body: JSON.stringify({ target_model, token_budget })
  });
}

export async function submitHandoffReadback(
  baseUrl: string,
  apiKey: string,
  packetId: string,
  readback: { goal: string; decisions: string[]; open_items: string[] }
): Promise<ReadbackReport> {
  return request<ReadbackReport>(baseUrl, apiKey, `/v1/handoff/${encodeURIComponent(packetId)}/readback`, {
    method: "POST",
    body: JSON.stringify({ readback })
  });
}

export async function listConnections(baseUrl: string, apiKey: string): Promise<ConnectionRecord[]> {
  return request<ConnectionRecord[]>(baseUrl, apiKey, "/v1/connections");
}

export async function createConnection(
  baseUrl: string,
  apiKey: string,
  payload: { name: string; endpoint: string; scopes: string[] }
): Promise<ConnectionRecord> {
  return request<ConnectionRecord>(baseUrl, apiKey, "/v1/connections", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export async function testConnection(
  baseUrl: string,
  apiKey: string,
  connectionId: string
): Promise<ConnectionTestResult> {
  return request<ConnectionTestResult>(baseUrl, apiKey, `/v1/connections/${encodeURIComponent(connectionId)}/test`, {
    method: "POST",
    body: JSON.stringify({})
  });
}

export async function deleteConnection(
  baseUrl: string,
  apiKey: string,
  connectionId: string
): Promise<{ deleted: boolean }> {
  return request<{ deleted: boolean }>(baseUrl, apiKey, `/v1/connections/${encodeURIComponent(connectionId)}`, {
    method: "DELETE"
  });
}


export type MemoryWriteItem = {
  kind: "episode" | "fact" | "procedure";
  text: string;
  entity?: string | null;
  attribute?: string | null;
  value?: string | null;
  valid_from?: string | null;
  confidence?: number;
  multi_valued?: boolean;
  pin?: boolean;
  idempotency_key?: string | null;
  base_version?: number | null;
};

export type MemoryWriteResult = {
  status: "added" | "superseded" | "noop" | "contested" | "quarantined";
  item_id?: string | null;
  superseded_id?: string | null;
  contested_with?: string | null;
  redactions: number;
  warnings: string[];
};

export async function writeMemory(
  baseUrl: string,
  apiKey: string,
  item: MemoryWriteItem
): Promise<MemoryWriteResult> {
  return request<MemoryWriteResult>(baseUrl, apiKey, "/v1/memory", {
    method: "POST",
    body: JSON.stringify(item)
  });
}

export async function supersedeMemory(
  baseUrl: string,
  apiKey: string,
  itemId: string,
  item: MemoryWriteItem,
  reason: string
): Promise<MemoryWriteResult> {
  return request<MemoryWriteResult>(baseUrl, apiKey, `/v1/memory/${encodeURIComponent(itemId)}/supersede`, {
    method: "POST",
    body: JSON.stringify({ item, reason })
  });
}

export async function deleteMemory(
  baseUrl: string,
  apiKey: string,
  itemId: string
): Promise<{ deleted: boolean; removed: Record<string, number> }> {
  return request<{ deleted: boolean; removed: Record<string, number> }>(
    baseUrl, apiKey, `/v1/memory/${encodeURIComponent(itemId)}`, { method: "DELETE" }
  );
}
