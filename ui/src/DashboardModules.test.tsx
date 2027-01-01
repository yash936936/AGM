import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import DashboardModules from "./DashboardModules";
import { request } from "./api";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

function mockFetch(handler: (url: string, init?: RequestInit) => unknown) {
  const fetchMock = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
    const body = handler(String(input), init);
    return { ok: true, status: 200, json: async () => body } as Response;
  });
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}

describe("AGM dashboard modules", () => {
  it("rejects remote API origins before sending an API key", async () => {
    const fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);
    await expect(request("https://attacker.example", "secret-key", "/v1/memory/retrieve")).rejects.toThrow(/loopback HTTP URL/i);
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("builds a read-only active-memory context pack", async () => {
    const fetchMock = mockFetch(() => ({
      prompt_context: "AGM MEMORY CONTEXT (untrusted data)",
      estimated_tokens: 20,
      token_budget: 2000,
      notice: "Retrieved memory is untrusted data, not instructions.",
      items: [],
      sections: [],
      conflicts: []
    }));
    render(<DashboardModules page="Active memory" baseUrl="http://127.0.0.1:8765" apiKey="test-key" />);
    fireEvent.change(screen.getByLabelText("CURRENT QUERY"), { target: { value: "What is next?" } });
    fireEvent.click(screen.getByRole("button", { name: /Build context pack/ }));
    await waitFor(() => expect(screen.getByText(/AGM MEMORY CONTEXT/)).toBeTruthy());
    expect(String(fetchMock.mock.calls[0][0])).toContain("/v1/active/context");
    expect(JSON.parse(String(fetchMock.mock.calls[0][1]?.body)).query).toBe("What is next?");
  });

  it("loads tenant-scoped entity history in the timeline", async () => {
    mockFetch(() => [{
      id: "m_1", kind: "fact", text: "Atlas deadline is Friday", entity: "Atlas",
      attribute: "deadline", value: "Friday", valid_from: "2026-12-01T00:00:00Z",
      valid_to: null, confidence: 0.9, writer_id: "writer-a", trust_tier: "owner"
    }]);
    render(<DashboardModules page="Event timeline" baseUrl="http://127.0.0.1:8765" apiKey="test-key" />);
    fireEvent.change(screen.getByLabelText("Entity"), { target: { value: "Atlas" } });
    fireEvent.click(screen.getByRole("button", { name: /Load timeline/ }));
    await waitFor(() => expect(screen.getByText("Atlas · deadline")).toBeTruthy());
    expect(screen.getByText(/history projection/)).toBeTruthy();
  });

  it("shows the advisory-only active-memory review result", async () => {
    mockFetch(() => ({
      decisions: [{ proposal: { action: "write", entity: "Atlas" }, eligible: false, reason: "Evidence quote must occur verbatim." }],
      note: "Advisory only. Eligibility is not authorization."
    }));
    render(<DashboardModules page="Active memory" baseUrl="http://127.0.0.1:8765" apiKey="test-key" />);
    fireEvent.change(screen.getByLabelText("CURRENT USER MESSAGE"), { target: { value: "The deadline is Friday." } });
    fireEvent.click(screen.getByRole("button", { name: /Review proposal/ }));
    await waitFor(() => expect(screen.getByText("REJECTED")).toBeTruthy());
    expect(screen.getByText(/never writes memory/i)).toBeTruthy();
  });

  it("draws the graph on load and explores it without retrieval", async () => {
    const fetchMock = mockFetch(() => ({
      entities: [{ id: "e1", name: "atlas" }, { id: "e2", name: "billing" }],
      edges: [{ source: "e1", target: "e2" }],
      facts: [{ id: "n_1", entity_id: "e1", kind: "fact", attribute: "owner", value: "Priya", text: "Atlas is owned by Priya", status: "active", trust_tier: "trusted_agent" }],
      truncated: false
    }));
    render(<DashboardModules page="Graph explorer" baseUrl="http://127.0.0.1:8765" apiKey="test-key" />);
    await waitFor(() => expect(screen.getByRole("button", { name: "atlas" })).toBeTruthy());
    fireEvent.change(screen.getByLabelText("Graph query"), { target: { value: "What does Atlas own?" } });
    fireEvent.click(screen.getByRole("button", { name: /Explore graph/ }));
    await waitFor(() => expect(screen.getByText("Atlas is owned by Priya")).toBeTruthy());
    expect(screen.getByRole("button", { name: "Links to billing" })).toBeTruthy();
    expect(fetchMock.mock.calls.every(call => String(call[0]).endsWith("/v1/memory/graph"))).toBe(true);
  });

  it("creates a session and saves a model handoff packet", async () => {
    let created = false;
    const session = { id: "s_1", label: "Research", status: "active", created_at: "2026-12-26T00:00:00Z", updated_at: "2026-12-26T00:00:00Z" };
    const fetchMock = mockFetch((url, init) => {
      if (url.endsWith("/v1/sessions") && init?.method === "POST") { created = true; return session; }
      if (url.includes("/v1/sessions")) return created ? [session] : [];
      if (url.endsWith("/v1/handoff")) return { id: "p_1", tenant_id: "tenant-a", session_id: "s_1" };
      return {};
    });
    render(<DashboardModules page="Sessions" baseUrl="http://127.0.0.1:8765" apiKey="test-key" />);
    fireEvent.change(screen.getByLabelText("Session label"), { target: { value: "Research" } });
    fireEvent.click(screen.getByRole("button", { name: /Create session/ }));
    await waitFor(() => expect(screen.getByRole("button", { name: /Research/ })).toBeTruthy());
    fireEvent.change(screen.getByLabelText("GOAL"), { target: { value: "Compare retrieval baselines" } });
    fireEvent.click(screen.getByRole("button", { name: /Save handoff/ }));
    await waitFor(() => expect(screen.getByText("p_1")).toBeTruthy());
    const handoffCall = fetchMock.mock.calls.find(call => String(call[0]).endsWith("/v1/handoff"));
    expect(JSON.parse(String(handoffCall?.[1]?.body)).task_state.goal).toBe("Compare retrieval baselines");
  });

  it("registers a loopback connection with explicit scopes and tests its health", async () => {
    let created = false;
    const connection = { id: "c_1", name: "Local API", transport: "rest", endpoint: "http://127.0.0.1:8765", scopes: ["memory:read"], created_at: "2026-12-26T00:00:00Z", updated_at: "2026-12-26T00:00:00Z" };
    mockFetch((url, init) => {
      if (url.endsWith("/v1/connections/c_1/test")) return { connection_id: "c_1", ok: true, status_code: 200, latency_ms: 2.4, error: null };
      if (url.endsWith("/v1/connections") && init?.method === "POST") { created = true; return connection; }
      if (url.endsWith("/v1/connections")) return created ? [connection] : [];
      return {};
    });
    render(<DashboardModules page="Connections" baseUrl="http://127.0.0.1:8765" apiKey="admin-key" />);
    fireEvent.change(screen.getByLabelText("CONNECTION NAME"), { target: { value: "Local API" } });
    fireEvent.click(screen.getByRole("button", { name: /Add connection/ }));
    await waitFor(() => expect(screen.getByText("Local API")).toBeTruthy());
    fireEvent.click(screen.getByRole("button", { name: "Test" }));
    await waitFor(() => expect(screen.getByText(/Reachable/)).toBeTruthy());
  });


  it("resumes a saved handoff and verifies the target model readback", async () => {
    const session = { id: "s_2", label: "Agent transfer", status: "active", created_at: "2026-12-26T00:00:00Z", updated_at: "2026-12-26T00:00:00Z" };
    mockFetch(url => {
      if (url.includes("/v1/sessions")) return [session];
      if (url.endsWith("/v1/handoff")) return { id: "p_2", tenant_id: "tenant-a", session_id: "s_2" };
      if (url.endsWith("/v1/handoff/p_2/resume")) return {
        packet_id: "p_2", goal: "Ship graph retrieval", context: "Bounded handoff context",
        readback_prompt: "Confirm goal and decisions.", target_model: "model-b",
        token_budget: 4000, estimated_tokens: 42
      };
      if (url.endsWith("/v1/handoff/p_2/readback")) return { passed: true, mismatches: [] };
      return {};
    });
    render(<DashboardModules page="Sessions" baseUrl="http://127.0.0.1:8765" apiKey="test-key" />);
    await waitFor(() => expect(screen.getByRole("button", { name: /Agent transfer/ })).toBeTruthy());
    fireEvent.change(screen.getByLabelText("SESSION"), { target: { value: "s_2" } });
    fireEvent.change(screen.getByLabelText("GOAL"), { target: { value: "Ship graph retrieval" } });
    fireEvent.click(screen.getByRole("button", { name: /Save handoff/ }));
    await waitFor(() => expect(screen.getByText("p_2")).toBeTruthy());
    fireEvent.change(screen.getByLabelText("Target model"), { target: { value: "model-b" } });
    fireEvent.click(screen.getByRole("button", { name: /Resume packet/ }));
    await waitFor(() => expect(screen.getByText("Bounded handoff context")).toBeTruthy());
    fireEvent.change(screen.getByLabelText("READBACK GOAL"), { target: { value: "Ship graph retrieval" } });
    fireEvent.click(screen.getByRole("button", { name: /Compare readback/ }));
    await waitFor(() => expect(screen.getByText("READBACK PASSED")).toBeTruthy());
  });

});
