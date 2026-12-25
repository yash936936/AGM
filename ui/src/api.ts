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
  const url = new URL(path, baseUrl.endsWith("/") ? baseUrl : baseUrl + "/");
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
      422: "AGM rejected the request. Check the query and try again."
    };
    throw new ApiError(messages[response.status] ?? `AGM returned HTTP ${response.status}.`, response.status);
  }
  return response.json() as Promise<T>;
}

export async function checkHealth(baseUrl: string): Promise<ApiHealth> {
  return request<ApiHealth>(baseUrl, "", "/healthz");
}

export async function retrieveMemories(
  baseUrl: string,
  apiKey: string,
  payload: { query: string; k: number; expand: boolean; include_contested: boolean }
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
};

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
