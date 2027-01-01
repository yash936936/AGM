import { useState } from "react";
import {
  deleteMemory,
  supersedeMemory,
  writeMemory,
  type MemoryHistoryItem,
  type MemoryWriteItem
} from "./api";

type Props = {
  baseUrl: string;
  apiKey: string;
  entity: string;
  historyItems: MemoryHistoryItem[] | null;
  onChanged: () => Promise<void>;
};

function canonicalEntity(value: string): string {
  return value.trim().toLowerCase().replace(/\s+/g, " ");
}

// The winning fact also carries contested_with, so the status decides when the server sends it.
function isContested(item: MemoryHistoryItem): boolean {
  return item.status ? item.status === "contested" : Boolean(item.contested_with);
}

function errorMessage(error: unknown): string {
  return error instanceof Error ? error.message : "The memory operation failed.";
}

export default function MemoryEditor({ baseUrl, apiKey, entity, historyItems, onChanged }: Props) {
  const [attribute, setAttribute] = useState("");
  const [value, setValue] = useState("");
  const [text, setText] = useState("");
  const [selectedId, setSelectedId] = useState("");
  const [selectedEntity, setSelectedEntity] = useState("");
  const [replacementAttribute, setReplacementAttribute] = useState("");
  const [replacementValue, setReplacementValue] = useState("");
  const [replacementText, setReplacementText] = useState("");
  const [reason, setReason] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const writeConflict = (historyItems ?? []).some(item =>
    item.kind === "fact" && !item.valid_to && !isContested(item) &&
    canonicalEntity(item.entity ?? "") === canonicalEntity(entity) &&
    canonicalEntity(item.attribute ?? "") === canonicalEntity(attribute) &&
    (item.value ?? "").trim() !== value.trim()
  );

  const write = async () => {
    if (!apiKey.trim() || !entity.trim() || !attribute.trim() || !value.trim() || !text.trim()) return;
    if (historyItems === null) {
      setError("Load the current entity history before writing, so an existing fact cannot be replaced without a reason.");
      return;
    }
    if (writeConflict) {
      setError("An active fact already uses this entity and attribute. Select it under Current fact records and use Correct / supersede with an operator-provided reason.");
      return;
    }
    setBusy(true);
    setError("");
    setNotice("");
    try {
      const item: MemoryWriteItem = {
        kind: "fact",
        entity: entity.trim(),
        attribute: attribute.trim(),
        value: value.trim(),
        text: text.trim()
      };
      const result = await writeMemory(baseUrl, apiKey, item);
      setNotice(`Write result: ${result.status}${result.item_id ? ` · ${result.item_id}` : ""}`);
      setAttribute("");
      setValue("");
      setText("");
      await onChanged();
    } catch (reason) {
      setError(errorMessage(reason));
    } finally {
      setBusy(false);
    }
  };

  const selectForCorrection = (item: MemoryHistoryItem) => {
    if (canonicalEntity(item.entity ?? "") !== canonicalEntity(entity) || item.valid_to || isContested(item)) return;
    setSelectedId(item.id);
    setSelectedEntity(item.entity ?? "");
    setReplacementAttribute(item.attribute ?? "");
    setReplacementValue(item.value ?? "");
    setReplacementText(item.text);
    setReason("");
    setError("");
    setNotice("");
  };

  const supersede = async () => {
    if (!selectedId || !selectedEntity || canonicalEntity(selectedEntity) !== canonicalEntity(entity) || !replacementAttribute.trim() || !replacementValue.trim() || !replacementText.trim() || !reason.trim()) return;
    setBusy(true);
    setError("");
    setNotice("");
    try {
      const item: MemoryWriteItem = {
        kind: "fact",
        entity: selectedEntity,
        attribute: replacementAttribute.trim(),
        value: replacementValue.trim(),
        text: replacementText.trim()
      };
      const result = await supersedeMemory(baseUrl, apiKey, selectedId, item, reason.trim());
      setNotice(`Correction result: ${result.status}${result.item_id ? ` · ${result.item_id}` : ""}`);
      setSelectedId("");
      setSelectedEntity("");
      await onChanged();
    } catch (reason) {
      setError(errorMessage(reason));
    } finally {
      setBusy(false);
    }
  };

  const remove = async (item: MemoryHistoryItem) => {
    if (!window.confirm("Permanently delete this memory record? This hard-purges its content and derived data and cannot be undone.")) return;
    setBusy(true);
    setError("");
    setNotice("");
    try {
      await deleteMemory(baseUrl, apiKey, item.id);
      setNotice(`Deleted memory ${item.id}.`);
      if (selectedId === item.id) { setSelectedId(""); setSelectedEntity(""); }
      await onChanged();
    } catch (reason) {
      setError(errorMessage(reason));
    } finally {
      setBusy(false);
    }
  };

  return (
    <section className="panel module-card memory-editor">
      <div className="panel-heading">
        <div><h2>Memory lifecycle</h2><p>Write, correct and hard-delete facts through the existing scoped REST operations.</p></div>
        <span className="panel-icon">✎</span>
      </div>
      {!apiKey.trim() && <div className="warning-note">Enter an API key with memory:write and/or memory:delete scope before using these actions.</div>}
      {historyItems === null && <div className="warning-note">Load the current entity history before writing a fact. This prevents an implicit replacement without an operator-provided reason.</div>}
      {writeConflict && <div className="warning-note">An active fact already uses this entity and attribute. Use Correct / supersede on that record and provide a reason.</div>}
      <div className="module-fields">
        <label>ENTITY<input aria-label="New memory entity" value={entity} readOnly /></label>
        <label>ATTRIBUTE<input aria-label="New memory attribute" value={attribute} onChange={event => setAttribute(event.target.value)} placeholder="e.g. deadline" /></label>
        <label>VALUE<input aria-label="New memory value" value={value} onChange={event => setValue(event.target.value)} placeholder="e.g. Friday" /></label>
        <label className="wide">FACT TEXT<textarea aria-label="New memory text" rows={2} value={text} onChange={event => setText(event.target.value)} placeholder="Write the complete fact in plain language." /></label>
      </div>
      <button className="primary-button" onClick={() => void write()} disabled={busy || !apiKey.trim() || !entity.trim() || !attribute.trim() || !value.trim() || !text.trim() || historyItems === null || writeConflict}>
        {busy ? "Saving…" : "Write fact"}
      </button>

      {historyItems && historyItems.length > 0 && <div className="memory-actions-list">
        <h3>Current fact records</h3>
        {historyItems.filter(item => !item.valid_to && item.kind === "fact" && canonicalEntity(item.entity ?? "") === canonicalEntity(entity)).map(item => (
          <article className="memory-action-row" key={item.id}>
            <div><strong>{item.entity} · {item.attribute}{isContested(item) ? " (contested)" : ""}</strong><p>{item.text}</p><code>{item.id}</code></div>
            <div className="connection-actions">
              {!isContested(item) && <button className="secondary-button" onClick={() => selectForCorrection(item)} disabled={busy || !apiKey.trim()}>Correct / supersede</button>}
              <button className="secondary-button danger-button" onClick={() => void remove(item)} disabled={busy || !apiKey.trim()}>Hard delete</button>
            </div>
          </article>
        ))}
      </div>}

      {selectedId && <div className="correction-editor">
        <h3>Supersede selected fact</h3>
        <p className="module-note">The old version remains in history. Correction is enabled only for current-entity facts without a contested link. Changing the selected entity disables this correction. The API enforces memory:write scope and tenant ownership.</p>
        <div className="module-fields">
          <label>REPLACEMENT ATTRIBUTE<input aria-label="Replacement attribute" value={replacementAttribute} onChange={event => setReplacementAttribute(event.target.value)} /></label>
          <label>REPLACEMENT VALUE<input aria-label="Replacement value" value={replacementValue} onChange={event => setReplacementValue(event.target.value)} /></label>
          <label className="wide">REPLACEMENT FACT TEXT<textarea aria-label="Replacement fact text" rows={2} value={replacementText} onChange={event => setReplacementText(event.target.value)} /></label>
          <label className="wide">REASON<input aria-label="Correction reason" value={reason} onChange={event => setReason(event.target.value)} /></label>
        </div>
        <div className="connection-actions">
          <button className="primary-button" onClick={() => void supersede()} disabled={busy || !apiKey.trim() || canonicalEntity(selectedEntity) !== canonicalEntity(entity) || !replacementAttribute.trim() || !replacementValue.trim() || !replacementText.trim() || !reason.trim()}>Confirm correction</button>
          <button className="secondary-button" onClick={() => setSelectedId("")} disabled={busy}>Cancel</button>
        </div>
      </div>}
      {error && <div className="inline-error" role="alert">{error}</div>}
      {notice && <div className="success-note" role="status">{notice}</div>}
      <p className="module-note">Delete is a permanent hard purge, not a reversible hide. Corrections use the dedicated supersede operation so prior versions remain auditable.</p>
    </section>
  );
}
