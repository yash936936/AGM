import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import MemoryEditor from "./MemoryEditor";
import type { MemoryHistoryItem } from "./api";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe("memory lifecycle editor", () => {
  it("writes, supersedes and hard-deletes through the existing scoped endpoints", async () => {
    const active: MemoryHistoryItem = {
      id: "memory-1",
      kind: "fact",
      text: "Atlas deadline is Thursday",
      entity: "atlas",
      attribute: "deadline",
      value: "Thursday",
      valid_from: "2026-12-01T00:00:00Z",
      valid_to: null,
      contested_with: null,
      confidence: 0.9,
      writer_id: "writer-a",
      trust_tier: "human_verified"
    };
    const fetchMock = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);
      const method = init?.method ?? "GET";
      let body: unknown = {};
      if (url.endsWith("/v1/memory") && method === "POST") body = { status: "added", item_id: "memory-2", redactions: 0, warnings: [] };
      else if (url.includes("/supersede")) body = { status: "superseded", item_id: "memory-3", superseded_id: "memory-1", redactions: 0, warnings: [] };
      else if (url.endsWith("/memory-1") && method === "DELETE") body = { deleted: true, removed: { nodes: 1 } };
      return { ok: true, status: 200, json: async () => body } as Response;
    });
    vi.stubGlobal("fetch", fetchMock);
    vi.stubGlobal("confirm", vi.fn(() => true));
    const onChanged = vi.fn(async () => undefined);

    render(<MemoryEditor baseUrl="http://127.0.0.1:8765" apiKey="writer-key" entity="Atlas" historyItems={[active]} onChanged={onChanged} />);

    fireEvent.change(screen.getByLabelText("New memory attribute"), { target: { value: "owner" } });
    fireEvent.change(screen.getByLabelText("New memory value"), { target: { value: "Mira" } });
    fireEvent.change(screen.getByLabelText("New memory text"), { target: { value: "Mira owns Atlas" } });
    fireEvent.click(screen.getByRole("button", { name: "Write fact" }));
    await waitFor(() => expect(screen.getByRole("status").textContent).toContain("Write result: added"));

    const writeCall = fetchMock.mock.calls.find(call => String(call[0]).endsWith("/v1/memory") && call[1]?.method === "POST");
    expect(JSON.parse(String(writeCall?.[1]?.body))).toMatchObject({
      kind: "fact", entity: "Atlas", attribute: "owner", value: "Mira", text: "Mira owns Atlas"
    });

    fireEvent.click(screen.getByRole("button", { name: "Correct / supersede" }));
    expect((screen.getByLabelText("New memory attribute") as HTMLInputElement).value).toBe("owner");
    expect((screen.getByLabelText("Replacement attribute") as HTMLInputElement).value).toBe("deadline");
    expect((screen.getByRole("button", { name: "Confirm correction" }) as HTMLButtonElement).disabled).toBe(true);
    fireEvent.change(screen.getByLabelText("Replacement value"), { target: { value: "Friday" } });
    fireEvent.change(screen.getByLabelText("Replacement fact text"), { target: { value: "Atlas deadline is Friday" } });
    fireEvent.change(screen.getByLabelText("Correction reason"), { target: { value: "Owner correction" } });
    expect((screen.getByRole("button", { name: "Confirm correction" }) as HTMLButtonElement).disabled).toBe(false);
    fireEvent.click(screen.getByRole("button", { name: "Confirm correction" }));
    await waitFor(() => expect(screen.getByRole("status").textContent).toContain("Correction result: superseded"));

    const supersedeCall = fetchMock.mock.calls.find(call => String(call[0]).includes("/v1/memory/memory-1/supersede"));
    expect(JSON.parse(String(supersedeCall?.[1]?.body))).toMatchObject({
      reason: "Owner correction",
      item: { kind: "fact", entity: "atlas", attribute: "deadline", value: "Friday", text: "Atlas deadline is Friday" }
    });

    fireEvent.click(screen.getByRole("button", { name: "Hard delete" }));
    await waitFor(() => expect(screen.getByRole("status").textContent).toContain("Deleted memory memory-1"));
    expect(fetchMock.mock.calls.some(call => String(call[0]).endsWith("/v1/memory/memory-1") && call[1]?.method === "DELETE")).toBe(true);
    expect(onChanged).toHaveBeenCalledTimes(3);
  });

  it("blocks an implicit replacement until the operator uses reason-required correction", () => {
    const active: MemoryHistoryItem = {
      id: "memory-owner", kind: "fact", text: "Atlas owner is Mira", entity: "atlas",
      attribute: "owner", value: "Mira", valid_from: "2026-12-01T00:00:00Z",
      valid_to: null, contested_with: null, confidence: 0.9,
      writer_id: "writer-a", trust_tier: "human_verified"
    };
    const fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);
    render(<MemoryEditor baseUrl="http://127.0.0.1:8765" apiKey="writer-key" entity="Atlas" historyItems={[active]} onChanged={vi.fn(async () => undefined)} />);
    fireEvent.change(screen.getByLabelText("New memory attribute"), { target: { value: "owner" } });
    fireEvent.change(screen.getByLabelText("New memory value"), { target: { value: "Nia" } });
    fireEvent.change(screen.getByLabelText("New memory text"), { target: { value: "Nia owns Atlas" } });
    expect((screen.getByRole("button", { name: "Write fact" }) as HTMLButtonElement).disabled).toBe(true);
    expect(screen.getByText(/Use Correct \/ supersede on that record and provide a reason/)).toBeTruthy();
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("shows permission failures without claiming a mutation succeeded", async () => {
    const fetchMock = vi.fn(async () => ({ ok: false, status: 403, json: async () => ({ detail: "forbidden" }) } as Response));
    vi.stubGlobal("fetch", fetchMock);
    const onChanged = vi.fn(async () => undefined);
    render(<MemoryEditor baseUrl="http://127.0.0.1:8765" apiKey="read-only-key" entity="Atlas" historyItems={[]} onChanged={onChanged} />);
    fireEvent.change(screen.getByLabelText("New memory attribute"), { target: { value: "owner" } });
    fireEvent.change(screen.getByLabelText("New memory value"), { target: { value: "Mira" } });
    fireEvent.change(screen.getByLabelText("New memory text"), { target: { value: "Mira owns Atlas" } });
    fireEvent.click(screen.getByRole("button", { name: "Write fact" }));
    await waitFor(() => expect(screen.getByRole("alert").textContent).toContain("does not have permission"));
    expect(screen.queryByRole("status")).toBeNull();
    expect(onChanged).not.toHaveBeenCalled();
  });

  it("does not send a hard-delete request when confirmation is declined", () => {
    const fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);
    vi.stubGlobal("confirm", vi.fn(() => false));
    const active: MemoryHistoryItem = {
      id: "memory-1", kind: "fact", text: "Atlas deadline is Thursday", entity: "atlas",
      attribute: "deadline", value: "Thursday", valid_from: "2026-12-01T00:00:00Z",
      valid_to: null, confidence: 0.9, writer_id: "writer-a", trust_tier: "human_verified"
    };
    render(<MemoryEditor baseUrl="http://127.0.0.1:8765" apiKey="writer-key" entity="Atlas" historyItems={[active]} onChanged={vi.fn(async () => undefined)} />);
    fireEvent.click(screen.getByRole("button", { name: "Hard delete" }));
    expect(fetchMock).not.toHaveBeenCalled();
  });


  it("does not offer supersede for contested history records", () => {
    const contested: MemoryHistoryItem = {
      id: "memory-contested", kind: "fact", text: "Atlas deadline may be Thursday", entity: "atlas",
      attribute: "deadline", value: "Thursday", valid_from: "2026-12-01T00:00:00Z",
      valid_to: null, contested_with: "memory-other", confidence: 0.5,
      writer_id: "writer-a", trust_tier: "untrusted"
    };
    render(<MemoryEditor baseUrl="http://127.0.0.1:8765" apiKey="writer-key" entity="Atlas" historyItems={[contested]} onChanged={vi.fn(async () => undefined)} />);
    expect(screen.queryByRole("button", { name: "Correct / supersede" })).toBeNull();
    expect((screen.getByRole("button", { name: "Hard delete" }) as HTMLButtonElement).disabled).toBe(false);
  });

  it("disables a selected correction when the current entity changes", () => {
    const active: MemoryHistoryItem = {
      id: "memory-1", kind: "fact", text: "Atlas deadline is Thursday", entity: "atlas",
      attribute: "deadline", value: "Thursday", valid_from: "2026-12-01T00:00:00Z",
      valid_to: null, contested_with: null, confidence: 0.9,
      writer_id: "writer-a", trust_tier: "human_verified"
    };
    const fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);
    const onChanged = vi.fn(async () => undefined);
    const view = render(<MemoryEditor baseUrl="http://127.0.0.1:8765" apiKey="writer-key" entity="Atlas" historyItems={[active]} onChanged={onChanged} />);
    fireEvent.click(screen.getByRole("button", { name: "Correct / supersede" }));
    view.rerender(<MemoryEditor baseUrl="http://127.0.0.1:8765" apiKey="writer-key" entity="Beta" historyItems={[active]} onChanged={onChanged} />);
    expect(screen.queryByRole("button", { name: "Correct / supersede" })).toBeNull();
    expect((screen.getByRole("button", { name: "Confirm correction" }) as HTMLButtonElement).disabled).toBe(true);
    fireEvent.click(screen.getByRole("button", { name: "Confirm correction" }));
    expect(fetchMock).not.toHaveBeenCalled();
  });

});
