"""Write data/layout/preview.html: one self-contained page (no server, no network) that draws every
song as a dot with its title, colored by genre on the wheel, so Rafa can judge the placement."""

from __future__ import annotations

import json
from pathlib import Path

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Map preview</title>
<style>
  :root { --bg: #07070b; --ink: rgba(236,236,245,.92); --dim: rgba(236,236,245,.5); }
  html, body { margin: 0; height: 100%; background: var(--bg); color: var(--ink);
    font: 13px/1.35 ui-rounded, -apple-system, system-ui, sans-serif; overflow: hidden; }
  header { position: fixed; inset: 0 0 auto 0; display: flex; gap: 14px; align-items: center;
    padding: 10px 16px; z-index: 2; background: linear-gradient(var(--bg) 60%, transparent); flex-wrap: wrap; }
  header h1 { font-size: 15px; margin: 0; font-weight: 650; }
  header .meta { color: var(--dim); }
  header input { background: rgba(255,255,255,.07); border: 1px solid rgba(255,255,255,.12);
    color: var(--ink); border-radius: 999px; padding: 6px 12px; font: inherit; width: 220px; }
  .legend { display: flex; gap: 10px; flex-wrap: wrap; }
  .legend span { display: inline-flex; gap: 5px; align-items: center; color: var(--dim); }
  .legend i { width: 9px; height: 9px; border-radius: 50%; display: inline-block; }
  svg { position: fixed; inset: 0; width: 100%; height: 100%; touch-action: none; cursor: grab; }
  text { font-family: ui-rounded, -apple-system, system-ui, sans-serif; }
  .lbl { fill: rgba(236,236,245,.82); pointer-events: none; }
  .glbl { font-weight: 700; letter-spacing: .02em; pointer-events: none;
    paint-order: stroke; stroke: rgba(7,7,11,.85); stroke-width: 4px; stroke-linejoin: round; }
  .lbl { paint-order: stroke; stroke: rgba(7,7,11,.7); stroke-width: 2.5px; stroke-linejoin: round; }
  .dot { stroke: rgba(7,7,11,.9); cursor: pointer; }
  .dot.pin { stroke: #fff; }
  .faded { opacity: .12; }
  #tip { position: fixed; z-index: 3; pointer-events: none; background: rgba(20,20,28,.96);
    border: 1px solid rgba(255,255,255,.12); border-radius: 12px; padding: 10px 12px; max-width: 280px;
    display: none; box-shadow: 0 8px 30px rgba(0,0,0,.5); }
  #tip b { font-size: 14px; display: block; }
  #tip .row { color: var(--dim); }
  #tip .bar { display: flex; height: 6px; border-radius: 3px; overflow: hidden; margin: 6px 0 2px; }
  footer { position: fixed; left: 16px; bottom: 10px; color: var(--dim); font-size: 12px; z-index: 2; }
</style>
</head>
<body>
<header>
  <h1>Map preview</h1>
  <span class="meta" id="meta"></span>
  <input id="q" type="search" placeholder="Find a song or artist" autocomplete="off">
  <div class="legend" id="legend"></div>
</header>
<svg id="map" xmlns="http://www.w3.org/2000/svg"><defs id="defs"></defs><g id="world"></g></svg>
<div id="tip"></div>
<footer>Scroll or pinch to zoom, drag to move. Hover a song to see its artist's other songs. White ring: placed by Rafa.</footer>
<script>
const DATA = __DATA__;
const NS = 'http://www.w3.org/2000/svg';
const U = 1000;  // map units on screen: the 0..1 map is drawn 1000 wide
const svg = document.getElementById('map'), world = document.getElementById('world');
const defs = document.getElementById('defs');
const col = (h, l = .78, c = .16, a = 1) => `oklch(${l} ${c} ${h} / ${a})`;
const G = Object.fromEntries(DATA.genres.map(g => [g.id, g]));
const fold = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const el = (tag, attrs, parent) => { const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]); (parent || world).append(e); return e; };

document.getElementById('meta').textContent =
  `${DATA.songs.length} songs · ${DATA.model} · ${DATA.scored} scored · ${DATA.made}`;
document.getElementById('legend').innerHTML = DATA.genres.map(g =>
  `<span><i style="background:${col(g.hue)}"></i>${g.name} ${Math.round(DATA.bubbles[g.id].songs)}</span>`).join('');

// Bubbles, then songs, then labels.
for (const g of DATA.genres) {
  const b = DATA.bubbles[g.id];
  const gr = el('radialGradient', { id: 'b-' + g.id }, defs);
  el('stop', { offset: '0', 'stop-color': col(g.hue, .7, .16, .2) }, gr);
  el('stop', { offset: '.8', 'stop-color': col(g.hue, .7, .16, .08) }, gr);
  el('stop', { offset: '1', 'stop-color': col(g.hue, .7, .16, .03) }, gr);
  el('circle', { cx: b.x * U, cy: b.y * U, r: b.r * U, fill: `url(#b-${g.id})`, stroke: col(g.hue, .75, .14, .3), 'stroke-width': 1 });
}
const glabels = DATA.genres.map(g => {
  const b = DATA.bubbles[g.id];
  const t = el('text', { x: b.x * U, y: (b.y - b.r) * U + 18, 'text-anchor': 'middle', class: 'glbl', fill: col(g.hue, .82, .15) });
  t.textContent = g.name; return t;
});
const R = Math.max(2.2, DATA.gap * U * 0.42);
const byArtist = {};
const nodes = DATA.songs.map((s, i) => {
  for (const a of s.ak) (byArtist[a] = byArtist[a] || []).push(i);
  let fill = col(G[s.g] ? G[s.g].hue : 0, .8, G[s.g] ? .16 : 0);
  if (s.b) {
    const id = 'm-' + i, gr = el('linearGradient', { id }, defs);
    el('stop', { offset: '.5', 'stop-color': col(G[s.g].hue) }, gr);
    el('stop', { offset: '.5', 'stop-color': col(G[s.b].hue) }, gr);
    fill = `url(#${id})`;
  }
  const c = el('circle', { cx: s.x * U, cy: s.y * U, r: R, fill, class: 'dot' + (s.p ? ' pin' : ''), 'stroke-width': s.p ? 1.6 : .8 });
  c.dataset.i = i;
  const t = el('text', { x: s.x * U + R + 2.5, y: s.y * U + 3.2, class: 'lbl' });
  t.textContent = s.t;
  return { s, c, t, key: fold(s.t + ' ' + s.a) };
});
glabels.forEach(t => world.append(t));  // genre names on top of the dots

// View: viewBox pan and zoom.
let vb = { x: 0, y: 0, w: U, h: U };
function fitView() {
  const W = innerWidth, H = innerHeight - 50, s = Math.min(W / U, H / U) * 0.98;
  vb.w = W / s; vb.h = (H + 50) / s; vb.x = (U - vb.w) / 2; vb.y = (U - vb.h) / 2 - 25 / s;
  apply();
}
function apply() {
  svg.setAttribute('viewBox', `${vb.x} ${vb.y} ${vb.w} ${vb.h}`);
  clearTimeout(apply.t); apply.t = setTimeout(labels, 60);
}
// Greedy labels: biggest songs first, skip a label that would cover one already placed.
function labels() {
  const px = innerWidth / vb.w;  // screen pixels per map unit
  const fs = Math.max(6, Math.min(11, 10.5 / px * 1.0));
  const placed = [];
  const order = nodes.map((n, i) => i).sort((a, b) => nodes[b].s.v - nodes[a].s.v || (nodes[a].s.t < nodes[b].s.t ? -1 : 1));
  for (const i of order) {
    const n = nodes[i];
    n.t.setAttribute('font-size', fs);
    const w = n.s.t.length * fs * 0.52, h = fs * 1.1;
    const x0 = n.s.x * U + R + 2, y0 = n.s.y * U - h * 0.55;
    const box = [x0, y0, x0 + w, y0 + h];
    const inView = box[2] > vb.x && box[0] < vb.x + vb.w && box[3] > vb.y && box[1] < vb.y + vb.h;
    const hit = !inView || placed.some(b => b[0] < box[2] && box[0] < b[2] && b[1] < box[3] && box[1] < b[3]);
    n.t.style.display = hit && !n.force ? 'none' : '';
    if (!hit) placed.push(box);
  }
  const gfs = Math.max(11, 15 / px);
  glabels.forEach(t => t.setAttribute('font-size', gfs));
}
addEventListener('resize', fitView);
svg.addEventListener('wheel', e => {
  e.preventDefault();
  const pt = toMap(e.clientX, e.clientY);
  const k = Math.exp(e.deltaY * (e.ctrlKey ? 0.01 : 0.002));
  zoomAt(pt, k);
}, { passive: false });
function toMap(cx, cy) { return { x: vb.x + cx / innerWidth * vb.w, y: vb.y + cy / innerHeight * vb.h }; }
function zoomAt(pt, k) {
  const w = Math.min(U * 2, Math.max(40, vb.w * k)), kk = w / vb.w;
  vb.x = pt.x - (pt.x - vb.x) * kk; vb.y = pt.y - (pt.y - vb.y) * kk; vb.w *= kk; vb.h *= kk; apply();
}
const ptrs = new Map(); let pinch = null;
svg.addEventListener('pointerdown', e => { svg.setPointerCapture(e.pointerId); ptrs.set(e.pointerId, [e.clientX, e.clientY]);
  if (ptrs.size === 2) { const [a, b] = [...ptrs.values()]; pinch = Math.hypot(a[0] - b[0], a[1] - b[1]); } });
svg.addEventListener('pointermove', e => {
  if (!ptrs.has(e.pointerId)) return;
  const prev = ptrs.get(e.pointerId); ptrs.set(e.pointerId, [e.clientX, e.clientY]);
  if (ptrs.size === 2) { const [a, b] = [...ptrs.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]);
    zoomAt(toMap((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), pinch / d); pinch = d; return; }
  vb.x -= (e.clientX - prev[0]) / innerWidth * vb.w; vb.y -= (e.clientY - prev[1]) / innerHeight * vb.h; apply();
});
const up = e => { ptrs.delete(e.pointerId); if (ptrs.size < 2) pinch = null; };
svg.addEventListener('pointerup', up); svg.addEventListener('pointercancel', up);

// Hover: the song's card, and its artists' other songs lit up.
const tip = document.getElementById('tip');
function focus(idx) {
  const lit = new Set();
  if (idx != null) for (const a of nodes[idx].s.ak) for (const j of byArtist[a]) lit.add(j);
  nodes.forEach((n, i) => { const on = idx == null || lit.has(i);
    n.c.classList.toggle('faded', !on); n.t.classList.toggle('faded', !on);
    n.force = idx != null && lit.has(i); });
  labels();
}
svg.addEventListener('pointerover', e => {
  const i = e.target.dataset && e.target.dataset.i; if (i == null) return;
  const s = nodes[+i].s;
  const mix = Object.entries(s.mix || {}).sort((a, b) => b[1] - a[1]);
  tip.innerHTML = `<b>${esc(s.t)}</b><div>${esc(s.a || 'artist unknown')}</div>
    <div class="row">${s.yr || 'year ?'}${s.bpm ? ' · ' + Math.round(s.bpm) + ' BPM' : ''}${s.sc ? ' · ' + esc(s.sc) : ''}${s.p ? ' · placed by Rafa' : ''}</div>
    <div class="bar">${mix.map(([g, w]) => `<span style="flex:${w};background:${col(G[g].hue)}"></span>`).join('')}</div>
    <div class="row">${mix.map(([g, w]) => `${G[g].name} ${Math.round(w * 100)}%`).join(' · ')}</div>
    ${s.e != null ? `<div class="row">energy ${s.e} · mood ${s.m}</div>` : ''}
    ${s.why ? `<div class="row">${esc(s.why)}</div>` : ''}`;
  tip.style.display = 'block';
  focus(+i);
});
svg.addEventListener('pointermove', e => { tip.style.left = Math.min(e.clientX + 14, innerWidth - 300) + 'px'; tip.style.top = (e.clientY + 14) + 'px'; });
svg.addEventListener('pointerout', e => { if (e.target.dataset && e.target.dataset.i != null) { tip.style.display = 'none'; focus(null); } });
function esc(s) { return String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])); }

document.getElementById('q').addEventListener('input', e => {
  const q = fold(e.target.value.trim());
  nodes.forEach(n => { const on = !q || n.key.includes(q);
    n.c.classList.toggle('faded', !on); n.t.classList.toggle('faded', !on); n.force = !!q && on; });
  labels();
});
fitView();
</script>
</body>
</html>
"""


def write_preview(path: Path, positions: dict, songs: list, feats, scores: dict, cfg: dict,
                  version_counts: dict[str, int], made: str) -> None:
    gids = [g["id"] for g in cfg["genres"]]
    rows = []
    for s in songs:
        p = positions["songs"].get(s.id)
        if not p:
            continue
        i = feats.index[s.id]
        sc = scores.get(s.id) or {}
        mix = {gids[g]: round(float(w), 2) for g, w in enumerate(feats.genre[i]) if w > 0.005}
        rows.append({
            "id": s.id, "t": s.title, "a": ", ".join(s.artists),
            "ak": sorted(feats.artists[i]),
            "x": p["x"], "y": p["y"], "p": p["pinned"],
            "g": p.get("genre"), "b": p.get("between"),
            "yr": int(feats.year[i]) if feats.year[i] == feats.year[i] else None,
            "bpm": float(feats.bpm[i]) if feats.bpm[i] == feats.bpm[i] else None,
            "mix": mix, "e": sc.get("energy"), "m": sc.get("mood"), "sc": sc.get("scene"),
            "why": sc.get("why"), "v": version_counts.get(s.id, 1),
        })
    data = {
        "model": positions["model"],
        "made": made,
        "scored": f"{int(feats.scored.sum())} of {len(songs)}",
        "gap": positions["gap"],
        "genres": cfg["genres"],
        "bubbles": positions["bubbles"],
        "songs": rows,
    }
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    path.write_text(PAGE.replace("__DATA__", blob), encoding="utf-8")
