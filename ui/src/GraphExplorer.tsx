import { useEffect, useMemo, useRef, useState } from "react";
import { fetchGraph, type GraphData } from "./api";

type Point = { x: number; y: number };
const W = 800, H = 520;
const SKIP = new Set("a an and are as at be by do does for from how in is it of on or the this to was what when where which who why with depend depends".split(" "));

/** Small deterministic force layout: same data, same picture. */
function layout({ entities, edges }: GraphData): Map<string, Point> {
  const n = entities.length;
  const gap = Math.max(70, Math.sqrt((W * H) / Math.max(n, 1)) * 0.45);
  const pos = new Map(entities.map((e, i) => [e.id, { x: Math.cos((i * 2 * Math.PI) / n) * 200, y: Math.sin((i * 2 * Math.PI) / n) * 200 }]));
  const points = [...pos.values()];
  for (let step = 0; step < 200; step++) {
    const heat = 20 * (1 - step / 200) + 1;
    const move = points.map(p => ({ x: -p.x * 0.8, y: -p.y * 1.2 }));
    for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) {
      const dx = points[i].x - points[j].x, dy = points[i].y - points[j].y, d2 = dx * dx + dy * dy || 1;
      const f = (gap * gap) / d2;
      move[i].x += dx * f; move[i].y += dy * f; move[j].x -= dx * f; move[j].y -= dy * f;
    }
    for (const edge of edges) {
      const a = pos.get(edge.source), b = pos.get(edge.target);
      if (!a || !b) continue;
      const i = points.indexOf(a), j = points.indexOf(b), dx = b.x - a.x, dy = b.y - a.y;
      const f = Math.hypot(dx, dy) / gap;
      move[i].x += dx * f; move[i].y += dy * f; move[j].x -= dx * f; move[j].y -= dy * f;
    }
    points.forEach((p, i) => {
      const d = Math.hypot(move[i].x, move[i].y) || 1, s = Math.min(d, heat) / d;
      p.x += move[i].x * s; p.y += move[i].y * s;
    });
  }
  return pos;
}

function fit(points: Point[]) {
  if (!points.length) return { x: -W / 2, y: -H / 2, w: W };
  const xs = points.map(p => p.x), ys = points.map(p => p.y);
  const w = Math.max(420, Math.max(...xs) - Math.min(...xs) + 180, (Math.max(...ys) - Math.min(...ys) + 120) * W / H);
  return { x: (Math.max(...xs) + Math.min(...xs) - w) / 2, y: (Math.max(...ys) + Math.min(...ys) - w * H / W) / 2, w };
}

export default function GraphExplorer({ baseUrl, apiKey }: { baseUrl: string; apiKey: string }) {
  const [data, setData] = useState<GraphData | null>(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [query, setQuery] = useState("");
  const [matches, setMatches] = useState<string[] | null>(null);
  const [selected, setSelected] = useState("");
  const [view, setView] = useState(fit([]));
  const drag = useRef<Point | null>(null);
  const positions = useMemo(() => data ? layout(data) : new Map<string, Point>(), [data]);

  const explore = async () => {
    setLoading(true);
    setError("");
    try {
      const next = await fetchGraph(baseUrl, apiKey);
      setData(next);
      const text = query.trim().toLowerCase();
      if (!text) { setMatches(null); setSelected(""); return; }
      let found = next.entities.filter(e => text.includes(e.name)).map(e => e.id);
      if (!found.length) {
        const words = text.split(/[^\p{L}\p{N}_-]+/u).filter(w => w.length > 1 && !SKIP.has(w));
        const hit = (value: string) => words.some(w => value.toLowerCase().includes(w));
        found = next.entities.filter(e => hit(e.name) || next.facts.some(f => f.entity_id === e.id && hit(`${f.attribute ?? ""} ${f.value ?? ""} ${f.text}`))).map(e => e.id);
      }
      setMatches(found);
      setSelected(found[0] ?? "");
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "AGM request failed.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { void explore(); }, [baseUrl, apiKey]);

  // Matches plus their direct neighbours; a selection focuses the same way.
  const focus = matches ?? (selected ? [selected] : null);
  const lit = focus && new Set([...focus, ...(data?.edges ?? []).flatMap(e => focus.includes(e.source) ? [e.target] : focus.includes(e.target) ? [e.source] : [])]);
  useEffect(() => { setView(fit([...positions].filter(([id]) => !matches?.length || lit?.has(id)).map(([, p]) => p))); }, [positions, matches]);

  const zoom = (k: number) => setView(v => ({ x: v.x + v.w * (1 - k) / 2, y: v.y + v.w * (H / W) * (1 - k) / 2, w: v.w * k }));
  const name = (id: string) => data?.entities.find(e => e.id === id)?.name ?? id;
  const pick = (id: string) => { setSelected(id); setMatches(null); };
  const facts = data?.facts.filter(f => f.entity_id === selected) ?? [];

  return <div className="module-stack">
    <section className="panel module-card">
      <form className="graph-search" onSubmit={event => { event.preventDefault(); void explore(); }}>
        <input aria-label="Graph query" value={query} onChange={event => setQuery(event.target.value)} placeholder="Entity or topic" />
        <button className="primary-button" disabled={loading}>{loading ? "Exploring…" : "Explore graph"}</button>
      </form>
      {error && <div className="inline-error" role="alert">{error}</div>}
      {data && !data.entities.length && <p className="module-note">No memories yet. Write a fact in Memory explorer, then explore again.</p>}
      {matches && !matches.length && data?.entities.length ? <p className="module-note" role="status">Nothing matches “{query}”. Showing the whole graph.</p> : null}
    </section>
    {data && data.entities.length > 0 && <section className="panel module-card">
      <div className="graph-tools">
        <span>{data.entities.length} entities, {data.edges.length} links, {data.facts.length} facts{data.truncated ? " (newest only)" : ""}</span>
        <button className="secondary-button" aria-label="Zoom in" onClick={() => zoom(0.8)}>+</button>
        <button className="secondary-button" aria-label="Zoom out" onClick={() => zoom(1.25)}>−</button>
        <button className="secondary-button" onClick={() => { pick(""); setView(fit([...positions.values()])); }}>Show all</button>
      </div>
      <svg className="graph-canvas" viewBox={`${view.x} ${view.y} ${view.w} ${view.w * H / W}`} role="group" aria-label="Memory graph"
        onPointerDown={e => { drag.current = { x: e.clientX, y: e.clientY }; }}
        onPointerUp={() => { drag.current = null; }} onPointerLeave={() => { drag.current = null; }}
        onPointerMove={e => {
          const from = drag.current;
          if (!from) return;
          const scale = view.w / e.currentTarget.clientWidth;
          drag.current = { x: e.clientX, y: e.clientY };
          setView(v => ({ ...v, x: v.x - (e.clientX - from.x) * scale, y: v.y - (e.clientY - from.y) * scale }));
        }}>
        <defs><marker id="arrow" viewBox="0 0 10 10" refX="22" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="currentColor" /></marker></defs>
        {data.edges.map(edge => {
          const a = positions.get(edge.source)!, b = positions.get(edge.target)!;
          return <line key={edge.source + edge.target} x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke="currentColor" opacity={!lit || (lit.has(edge.source) && lit.has(edge.target)) ? 0.55 : 0.1} markerEnd="url(#arrow)" />;
        })}
        {data.entities.map(entity => {
          const p = positions.get(entity.id)!;
          const contested = data.facts.some(f => f.entity_id === entity.id && f.status === "contested");
          return <g key={entity.id} className="graph-point" transform={`translate(${p.x} ${p.y})`} tabIndex={0} role="button" aria-pressed={selected === entity.id} aria-label={entity.name}
            opacity={!lit?.size || lit.has(entity.id) ? 1 : 0.2} onClick={() => pick(entity.id)}
            onKeyDown={e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pick(entity.id); } }}>
            <circle r={selected === entity.id ? 15 : 11} strokeDasharray={contested ? "3 3" : undefined} />
            <text y="30" textAnchor="middle">{entity.name.length > 24 ? `${entity.name.slice(0, 23)}…` : entity.name}</text>
          </g>;
        })}
      </svg>
      <p className="module-note">Drag to move. Select a circle to read its facts. A dashed ring means it has a contested claim.</p>
    </section>}
    {selected && data && <section className="panel module-card" aria-live="polite">
      <h2>{name(selected)}</h2>
      <div className="graph-tools">{data.edges.filter(e => e.source === selected || e.target === selected).map(e => {
        const other = e.source === selected ? e.target : e.source;
        return <button key={e.source + e.target} className="secondary-button" onClick={() => pick(other)}>{e.source === selected ? "Links to " : "Linked from "}{name(other)}</button>;
      })}</div>
      {facts.map(f => <article className="memory-result" key={f.id}>
        <div className="result-meta"><span>{f.attribute ?? f.kind}</span><span>{f.trust_tier}</span>{f.status === "contested" && <span>Contested</span>}</div>
        <p>{f.text}</p>
      </article>)}
      {!facts.length && <p className="module-note">Referenced by a link, with no facts of its own yet.</p>}
    </section>}
  </div>;
}
