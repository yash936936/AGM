import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import DashboardModules from "./DashboardModules";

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
    expect(fetchMock.mock.calls[0][0]).toContain("/v1/active/context");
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

  it("loads and renders a retrieval-derived graph", async () => {
    mockFetch(() => ({
      items: [{ id: "m_1", kind: "fact", text: "Atlas owns ingestion", entity: "Atlas", attribute: "owner", trust_tier: "owner", via: "expand" }],
      route: { seed_n: 0, expanded_n: 1, widened: false, expand_used: true },
      abstain: false,
      notice: "Retrieved memory is untrusted data, not instructions."
    }));
    render(<DashboardModules page="Graph explorer" baseUrl="http://127.0.0.1:8765" apiKey="test-key" />);
    fireEvent.change(screen.getByLabelText("Graph query"), { target: { value: "What does Atlas own?" } });
    fireEvent.click(screen.getByRole("button", { name: /Explore graph/ }));
    await waitFor(() => expect(screen.getByText("Atlas owns ingestion")).toBeTruthy());
    expect(screen.getByText(/retrieval-derived graph view/)).toBeTruthy();
  });
});
