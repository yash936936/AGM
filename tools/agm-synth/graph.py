"""Draw the entity graph stored in an AGM database as one offline HTML file.
    python graph.py path/to/agm.db TENANT graph.html
"""
import json
import sqlite3
import sys
from pathlib import Path
from collections import Counter

PAGE = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AGM entity graph</title><style>:root{color-scheme:light dark}body{margin:0;font:14px system-ui}
input{position:fixed;top:8px;left:8px;padding:6px}canvas{display:block}</style>
<input id="q" placeholder="filter by name"><canvas id="c"></canvas><script>
const G=__DATA__,c=document.getElementById('c'),x=c.getContext('2d'),q=document.getElementById('q');
const W=c.width=innerWidth,H=c.height=innerHeight;
const N=G.nodes.map((n,i)=>({name:n,x:W/2+Math.cos(i*2.4)*Math.sqrt(i)*18,y:H/2+Math.sin(i*2.4)*Math.sqrt(i)*18}));
for(let it=0;it<250;it++){const cool=1-it/250;
 for(const a of N){a.dx=(W/2-a.x)*.01;a.dy=(H/2-a.y)*.01;
  for(const b of N){if(a===b)continue;const X=a.x-b.x,Y=a.y-b.y,d=X*X+Y*Y+.1;a.dx+=X/d*500;a.dy+=Y/d*500}}
 for(const [s,t] of G.edges){const a=N[s],b=N[t],X=b.x-a.x,Y=b.y-a.y;a.dx+=X*.02;a.dy+=Y*.02;b.dx-=X*.02;b.dy-=Y*.02}
 for(const a of N){a.x+=Math.max(-20,Math.min(20,a.dx))*cool;a.y+=Math.max(-20,Math.min(20,a.dy))*cool}}
function draw(){const f=q.value.toLowerCase(),dark=matchMedia('(prefers-color-scheme: dark)').matches;
 x.clearRect(0,0,W,H);x.strokeStyle='#8886';
 for(const [s,t] of G.edges){x.beginPath();x.moveTo(N[s].x,N[s].y);x.lineTo(N[t].x,N[t].y);x.stroke()}
 for(const n of N){const hit=f&&n.name.includes(f);x.fillStyle=hit?'#e5484d':'#3b82f6';
  x.beginPath();x.arc(n.x,n.y,hit?7:4,0,7);x.fill();
  if(hit||N.length<=60){x.fillStyle=dark?'#eee':'#222';x.fillText(n.name,n.x+7,n.y+4)}}}
q.oninput=draw;draw();</script>"""


def write_graph(db, tenant, out):
    db_uri = Path(db).resolve().as_uri() + "?mode=ro"
    con = sqlite3.connect(db_uri, uri=True)
    try:
        names = dict(con.execute("select id, canonical from entities where tenant=?", (tenant,)))
        node_ids = {r[0] for r in con.execute("select id from nodes where tenant=?", (tenant,))}
        tenant_ids = node_ids | set(names)
        tenant_edges = [
            (src, dst, edge_type)
            for src, dst, edge_type in con.execute("select src, dst, type from edges")
            if src in tenant_ids and dst in tenant_ids
        ]
        types = Counter(edge_type for _, _, edge_type in tenant_edges)
        pairs = sorted({(src, dst) for src, dst, edge_type in tenant_edges
                        if edge_type == "relates" and src in names and dst in names})
        exportable = Counter(
            edge_type for src, dst, edge_type in tenant_edges
            if edge_type == "relates" and src in names and dst in names
        )
    finally:
        con.close()
    index = {e: i for i, e in enumerate(sorted(names, key=names.get))}
    data = {"nodes": [names[e] for e in index], "edges": [[index[s], index[d]] for s, d in pairs]}
    payload = json.dumps(data).replace("<", "\\u003c")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(PAGE.replace("__DATA__", payload))
    return {"entities": len(names), "entity_links": len(pairs), "edges_stored": dict(types),
            "edge_types_graph_snapshot_would_return": dict(exportable)}


if __name__ == "__main__":
    print(write_graph(*sys.argv[1:4]))
