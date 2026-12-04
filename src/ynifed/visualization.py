"""Offline SVG and HTML rendering for Ynifed temporal graphs."""
from __future__ import annotations

import html
import json
from typing import Iterable

from .domain import Snapshot


def render_svg(snapshots: Iterable[Snapshot]) -> str:
    """Render a deterministic SVG graph with relation edges and snapshot nodes."""
    items = list(snapshots)
    if not items:
        return (
            '<svg xmlns="http://www.w3.org/2000/svg" width="640" height="160" '
            'viewBox="0 0 640 160"><text x="24" y="48">No snapshots</text></svg>'
        )

    width = max(720, 220 * len(items))
    height = 360
    positions = {item.snapshot_id: (110 + index * 210, 140) for index, item in enumerate(items)}
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="{}" height="{}" viewBox="0 0 {} {}">'.format(
            width, height, width, height
        ),
        '<rect width="100%" height="100%" fill="#ffffff"/>',
    ]
    relation_colors = {
        "extends": "#26734d",
        "depends_on": "#3569a8",
        "contradicts": "#b44747",
        "inspired_by": "#8a62a8",
        "replaces": "#9a6a28",
        "parallel": "#777777",
    }
    for source in items:
        sx, sy = positions[source.snapshot_id]
        for relation in source.relations:
            target_position = positions.get(relation.target_id)
            if target_position is None:
                continue
            tx, ty = target_position
            color = relation_colors.get(relation.relation_type, "#777777")
            parts.append(
                '<line x1="{}" y1="{}" x2="{}" y2="{}" stroke="{}" '
                'stroke-width="2" marker-end="url(#arrow)"/>'.format(
                    sx, sy, tx, ty, color
                )
            )
            parts.append(
                '<text x="{}" y="{}" fill="{}" font-size="10">{}</text>'.format(
                    (sx + tx) / 2, (sy + ty) / 2 - 10, color,
                    html.escape(relation.relation_type)
                )
            )
    parts.insert(2, '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0,0 L0,6 L6,3 z" fill="#777"/></marker></defs>')
    emotion_colors = {
        "breakthrough": "#dff3e8",
        "frustration": "#f8e1e1",
        "uncertainty": "#fff3d5",
        "confidence": "#e2edfb",
    }
    for item in items:
        x, y = positions[item.snapshot_id]
        emotion = sorted(item.emotional_markers)[0] if item.emotional_markers else ""
        fill = emotion_colors.get(emotion, "#eeeeee")
        label = html.escape(item.content[:38])
        identifier = html.escape(item.snapshot_id[:10])
        parts.append('<rect x="{}" y="{}" width="160" height="100" rx="10" fill="{}" stroke="#777"/>'.format(x - 80, y - 45, fill))
        parts.append('<text x="{}" y="{}" text-anchor="middle" font-size="11">{}</text>'.format(x, y - 8, label))
        parts.append('<text x="{}" y="{}" text-anchor="middle" font-size="10" fill="#555">{}</text>'.format(x, y + 14, identifier))
        parts.append('<text x="{}" y="{}" text-anchor="middle" font-size="9" fill="#555">v{}</text>'.format(x, y + 32, item.version))
    parts.append("</svg>")
    return "".join(parts)


def render_html(snapshots: Iterable[Snapshot], title: str = "Ynifed — Thought Graph") -> str:
    """Render a self-contained searchable HTML viewer without external dependencies."""
    items = list(snapshots)
    document = [
        {
            "id": item.snapshot_id,
            "content": item.content,
            "author": item.author,
            "project": item.project_context,
            "created": item.timestamp_created,
            "modified": item.timestamp_modified,
            "version": item.version,
            "emotions": sorted(item.emotional_markers),
            "branches": [branch.to_dict() for branch in item.branches],
            "relations": [relation.to_dict() for relation in item.relations],
            "metadata": item.metadata,
        }
        for item in items
    ]
    payload = json.dumps(document, ensure_ascii=False).replace("</", "<\\/")
    safe_title = html.escape(title)
    graph = render_svg(items)
    return """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><style>
:root{{color-scheme:light dark;font:15px/1.5 system-ui,sans-serif}}
body{{margin:0;padding:24px;background:Canvas;color:CanvasText}}
header{{display:flex;gap:16px;align-items:center;flex-wrap:wrap}}
input{{padding:10px;min-width:260px;max-width:100%}}
main{{display:grid;grid-template-columns:minmax(0,1fr);gap:20px}}
#graph{{overflow:auto;border:1px solid #8886;border-radius:12px;padding:12px;background:#fff}}
#graph svg{{max-width:none}}
#items{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px}}
article{{border:1px solid #8886;border-radius:10px;padding:14px;overflow-wrap:anywhere}}
article button{{margin-top:8px}}
small{{opacity:.72}}
</style></head><body>
<header><div><h1>{title}</h1><small>{count} snapshots · offline viewer</small></div>
<input id="search" type="search" placeholder="Search ideas, authors, project, emotions" aria-label="Search snapshots"></header>
<main><section id="graph" aria-label="Snapshot relation graph">{graph}</section>
<section id="items" aria-live="polite"></section></main>
<script type="application/json" id="data">{payload}</script>
<script>
const data=JSON.parse(document.getElementById('data').textContent);
const root=document.getElementById('items');
const input=document.getElementById('search');
function draw(){{
 const q=input.value.toLocaleLowerCase();
 root.replaceChildren();
 for(const item of data){{
  const searchable=[item.content,item.author,item.project,...item.emotions].join(' ').toLocaleLowerCase();
  if(q && !searchable.includes(q)) continue;
  const card=document.createElement('article');
  const title=document.createElement('h3'); title.textContent=item.content; card.append(title);
  const meta=document.createElement('small'); meta.textContent=item.project+' · '+item.author+' · v'+item.version; card.append(meta);
  const tags=document.createElement('p'); tags.textContent=item.emotions.join(', ')||'No emotion markers'; card.append(tags);
  const id=document.createElement('small'); id.textContent=item.id; card.append(id);
  const branches=document.createElement('p'); branches.textContent='Rejected alternatives: '+item.branches.length; card.append(branches);
  root.append(card);
 }}
}}
input.addEventListener('input',draw); draw();
</script></body></html>""".format(
        title=safe_title, count=len(items), graph=graph, payload=payload
    )


def render_png(snapshots: Iterable[Snapshot]) -> bytes:
    """Rasterize SVG to PNG using the optional CairoSVG visualization extra."""
    try:
        import cairosvg
    except ImportError as exc:
        raise RuntimeError(
            "PNG export requires the optional dependency: pip install 'ynifed[visualization]'"
        ) from exc
    return cairosvg.svg2png(bytestring=render_svg(snapshots).encode("utf-8"))


def render_d3_html(snapshots: Iterable[Snapshot], title: str = "Ynifed — D3 Graph") -> str:
    """Render a force-directed graph using D3 v7 from its CDN.

    Unlike render_html, this mode requires a network connection to load D3.
    """
    items = list(snapshots)
    nodes = [
        {
            "id": item.snapshot_id,
            "label": item.content[:80],
            "author": item.author,
            "project": item.project_context,
        }
        for item in items
    ]
    known_ids = {item.snapshot_id for item in items}
    edges = [
        {"source": item.snapshot_id, "target": relation.target_id, "type": relation.relation_type}
        for item in items
        for relation in item.relations
        if relation.target_id in known_ids
    ]
    payload = json.dumps(
        {"nodes": nodes, "edges": edges}, ensure_ascii=False
    ).replace("</", "<\\/")
    safe_title = html.escape(title)
    return """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><script src="https://cdn.jsdelivr.net/npm/d3@7"></script>
<style>body{{font:15px system-ui,sans-serif;margin:24px}}svg{{width:100%;height:75vh;border:1px solid #999;border-radius:12px}}
.link{{stroke:#888;stroke-opacity:.7}}.node circle{{stroke:#fff;stroke-width:1.5px}}.node text{{font-size:11px;pointer-events:none}}</style></head>
<body><h1>{title}</h1><p>{count} snapshots · D3 force-directed view</p>
<svg id="graph" role="img" aria-label="Force-directed snapshot graph"></svg>
<script type="application/json" id="data">{payload}</script>
<script>
const data=JSON.parse(document.getElementById('data').textContent);
const svg=d3.select('#graph');
const width=svg.node().clientWidth, height=svg.node().clientHeight;
const simulation=d3.forceSimulation(data.nodes)
 .force('link',d3.forceLink(data.edges).id(d=>d.id).distance(180))
 .force('charge',d3.forceManyBody().strength(-420))
 .force('center',d3.forceCenter(width/2,height/2))
 .force('collide',d3.forceCollide(45));
const links=svg.append('g').selectAll('line').data(data.edges).join('line').attr('class','link').attr('stroke-width',2);
const nodes=svg.append('g').selectAll('g').data(data.nodes).join('g').attr('class','node').call(
 d3.drag().on('start',(event,d)=>{{if(!event.active)simulation.alphaTarget(.3).restart();d.fx=d.x;d.fy=d.y;}})
 .on('drag',(event,d)=>{{d.fx=event.x;d.fy=event.y;}})
 .on('end',(event,d)=>{{if(!event.active)simulation.alphaTarget(0);d.fx=null;d.fy=null;}})
);
nodes.append('circle').attr('r',16).attr('fill','#4879a8');
nodes.append('title').text(d=>d.label);
nodes.append('text').attr('x',21).attr('y',4).text(d=>d.label.slice(0,32));
simulation.on('tick',()=>{{
 links.attr('x1',d=>d.source.x).attr('y1',d=>d.source.y).attr('x2',d=>d.target.x).attr('y2',d=>d.target.y);
 nodes.attr('transform',d=>'translate('+d.x+','+d.y+')');
}});
</script></body></html>""".format(
        title=safe_title, count=len(items), payload=payload
    )
