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
  .dot.near { stroke: #fff; stroke-width: 2.2px; stroke-dasharray: 2 1.5; }
  .faded { opacity: .12; }
  #tip { position: fixed; z-index: 3; pointer-events: none; background: rgba(20,20,28,.96);
    border: 1px solid rgba(255,255,255,.12); border-radius: 12px; padding: 10px 12px; max-width: 280px;
    display: none; box-shadow: 0 8px 30px rgba(0,0,0,.5); }
  #tip b { font-size: 14px; display: block; }
  #tip .row { color: var(--dim); }
  #tip .bar { display: flex; height: 6px; border-radius: 3px; overflow: hidden; margin: 6px 0 2px; }
  header button { background: rgba(255,255,255,.07); border: 1px solid rgba(255,255,255,.14); color: var(--ink);
    border-radius: 999px; padding: 5px 12px; font: inherit; cursor: pointer; }
  header button.off { opacity: .45; }
  .ver { stroke: rgba(7,7,11,.8); stroke-width: .5; cursor: pointer; }
  .tether { stroke: rgba(236,236,245,.18); stroke-width: .6; pointer-events: none; }
  .hide { display: none; }
  #focus { position: fixed; inset: 0; width: 100%; height: 100%; display: none; z-index: 4;
    background: rgba(7,7,11,.97); }
  #focus text { font-family: ui-rounded, -apple-system, system-ui, sans-serif; }
  footer { position: fixed; left: 16px; bottom: 10px; color: var(--dim); font-size: 12px; z-index: 2; }
</style>
</head>
<body>
<header>
  <h1>Map preview</h1>
  <span class="meta" id="meta"></span>
  <input id="q" type="search" placeholder="Find a song or artist" autocomplete="off">
  <span id="toggles"></span>
  <div class="legend" id="legend"></div>
</header>
<svg id="map" xmlns="http://www.w3.org/2000/svg"><defs id="defs"></defs><g id="world"></g></svg>
<div id="tip"></div>
<svg id="focus" xmlns="http://www.w3.org/2000/svg" viewBox="-560 -420 1120 840"></svg>
<footer>Scroll or pinch to zoom, drag to move. Hover a song: its artist's other songs light up, and its 5 nearest songs in the full song space get a dashed ring. Solid white ring: placed by Rafa.</footer>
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
  `${DATA.songs.length} songs · ${DATA.model} · ${DATA.scored} scored · ${DATA.kept} · ${DATA.made}`;
document.getElementById('legend').innerHTML = DATA.genres.map(g => {
  const b = DATA.bubbles[g.id];
  const sw = b.kind === 'river' ? `linear-gradient(90deg, ${col(b.old_hue)}, ${col(b.new_hue)})` : col(g.hue);
  return `<span><i style="background:${sw}"></i>${g.name} ${Math.round(b.songs)}</span>`;
}).join('');

// Bubbles, then songs, then labels.
const P = (b, rad, a) => [(b.x + rad * Math.cos(a)) * U, (b.y + rad * Math.sin(a)) * U];
function sector(b, a, a2, r0, r1) {
  const [x1, y1] = P(b, r1, a), [x2, y2] = P(b, r1, a2), [x3, y3] = P(b, r0, a2), [x4, y4] = P(b, r0, a);
  const big = a2 - a > Math.PI ? 1 : 0;
  return `M${x1} ${y1}A${r1 * U} ${r1 * U} 0 ${big} 1 ${x2} ${y2}L${x3} ${y3}A${r0 * U} ${r0 * U} 0 ${big} 0 ${x4} ${y4}Z`;
}
const riverHue = (b, t) => { const o = b.old_hue < b.new_hue ? b.old_hue + 360 : b.old_hue; return (o + (b.new_hue - o) * t) % 360; };
const interp = (x, xs, ys) => { if (x <= xs[0]) return ys[0]; for (let i = 1; i < xs.length; i++) if (x <= xs[i])
  return ys[i - 1] + (ys[i] - ys[i - 1]) * (x - xs[i - 1]) / (xs[i] - xs[i - 1]); return ys[ys.length - 1]; };
const riverLabels = [];
for (const g of DATA.genres) {
  const b = DATA.bubbles[g.id];
  if (b.kind !== 'river') continue;
  const N = 90, span = b.a_old - b.a_new;
  for (let k = 0; k < N; k++) {  // slices from the new end (t = 1) to the old end (t = 0)
    const a = b.a_new + span * k / N, a2 = b.a_new + span * (k + 1.02) / N, t = 1 - (k + 0.5) / N;
    el('path', { d: sector(b, a, a2, b.r - b.w, b.r + b.w), fill: col(riverHue(b, t), .7, .16, .11) });
  }
  el('path', { d: sector(b, b.a_new, b.a_old, b.r - b.w, b.r + b.w), fill: 'none', stroke: 'rgba(236,236,245,.16)', 'stroke-width': 1 });
  for (const y of b.era_marks || []) {  // light era marks across the river
    const a = b.a_old + (b.a_new - b.a_old) * interp(y, b.timeline.year, b.timeline.t);
    const [x0, y0] = P(b, b.r - b.w, a), [x1, y1] = P(b, b.r + b.w, a);
    el('line', { x1: x0, y1: y0, x2: x1, y2: y1, stroke: 'rgba(236,236,245,.22)', 'stroke-width': 1, 'stroke-dasharray': '3 4' });
    const [lx, ly] = P(b, b.r + b.w + 0.022, a);
    const t = el('text', { x: lx, y: ly + 4, 'text-anchor': 'middle', class: 'glbl era', fill: 'rgba(236,236,245,.55)' });
    t.textContent = String(y); riverLabels.push(t);
  }
  if (b.old_label) {
    const [lx, ly] = P(b, b.r + b.w + 0.03, b.a_old - 0.04);
    const t = el('text', { x: lx, y: ly + 4, 'text-anchor': 'middle', class: 'glbl', fill: col(b.old_hue, .82, .15) });
    t.textContent = b.old_label; riverLabels.push(t);
  }
}
for (const g of DATA.genres) {
  const b = DATA.bubbles[g.id];
  if (b.kind === 'river') continue;
  const gr = el('radialGradient', { id: 'b-' + g.id }, defs);
  el('stop', { offset: '0', 'stop-color': col(g.hue, .7, .16, .2) }, gr);
  el('stop', { offset: '.8', 'stop-color': col(g.hue, .7, .16, .08) }, gr);
  el('stop', { offset: '1', 'stop-color': col(g.hue, .7, .16, .03) }, gr);
  el('circle', { cx: b.x * U, cy: b.y * U, r: b.r * U, fill: `url(#b-${g.id})`, stroke: col(g.hue, .75, .14, .3), 'stroke-width': 1, 'data-genre': g.id });
}
for (const g of DATA.genres) {  // a bubble with an era direction says which way is newer
  const b = DATA.bubbles[g.id];
  if (!b.era_direction) continue;
  const ang = Math.atan2(b.y - DATA.wheel.y, b.x - DATA.wheel.x), tx = -Math.sin(ang), ty = Math.cos(ang);
  for (const [word, k] of [['newer', 1], ['older', -1]]) {
    const t = el('text', { x: (b.x + k * tx * (b.r + 0.03)) * U, y: (b.y + k * ty * (b.r + 0.03)) * U + 4,
      'text-anchor': 'middle', class: 'glbl era', fill: 'rgba(236,236,245,.5)' });
    t.textContent = word; riverLabels.push(t);
  }
}
const glabels = DATA.genres.map(g => {
  const b = DATA.bubbles[g.id];
  let x = b.x * U, y = (b.y - b.r) * U + 18, fill = col(g.hue, .82, .15);
  if (b.kind === 'river') {
    const a = (b.a_new + b.a_old) / 2;
    [x, y] = P(b, b.r + b.w + 0.045, a);
    fill = col(riverHue(b, 0.5), .82, .15);
  }
  const t = el('text', { x, y, 'text-anchor': 'middle', class: 'glbl', fill, 'data-genre': g.id });
  t.textContent = g.name; return t;
}).concat(riverLabels);
const R = Math.max(2.2, DATA.gap * U * 0.42);
const byArtist = {};
const nodes = DATA.songs.map((s, i) => {
  for (const a of s.ak) (byArtist[a] = byArtist[a] || []).push(i);
  let fill = col(s.h1 != null ? s.h1 : 0, .8, s.h1 != null ? .16 : 0);
  if (s.h2 != null) {
    const id = 'm-' + i, gr = el('linearGradient', { id }, defs);
    el('stop', { offset: '.5', 'stop-color': col(s.h1) }, gr);
    el('stop', { offset: '.5', 'stop-color': col(s.h2) }, gr);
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
  labels();  // at once, not on the timer: the first picture is already thinned out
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
  glabels.forEach(t => t.setAttribute('font-size', t.classList.contains('era') ? gfs * 0.75 : gfs));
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
  // The song, its artists' other songs, and its 5 nearest songs in the full space (ringed).
  const lit = new Set(), near = new Set(idx != null ? nodes[idx].s.nn.slice(0, 5) : []);
  if (idx != null) { lit.add(idx); for (const a of nodes[idx].s.ak) for (const j of byArtist[a]) lit.add(j); }
  near.forEach(j => lit.add(j));
  nodes.forEach((n, i) => { const on = idx == null || lit.has(i);
    n.c.classList.toggle('faded', !on); n.t.classList.toggle('faded', !on);
    n.c.classList.toggle('near', near.has(i));
    n.force = idx != null && lit.has(i); });
  labels();
}
svg.addEventListener('pointerover', e => {
  const i = e.target.dataset && e.target.dataset.i; if (i == null) return;
  const s = nodes[+i].s;
  const mix = Object.entries(s.mix || {}).sort((a, b) => b[1] - a[1]);
  tip.innerHTML = `<b>${esc(s.t)}</b><div>${esc(s.a || 'artist unknown')}</div>
    <div class="row">${s.yr || 'year ?'}${s.era && s.era_from !== 'score' ? ' · on the river at ' + s.era + (s.era_from === 'neighbours' ? ' (from its nearest songs)' : ' (pulled toward its nearest songs)') : ''}${s.bpm ? ' · ' + Math.round(s.bpm) + ' BPM' : ''}${s.sc ? ' · ' + esc(s.sc) : ''}${s.p ? ' · placed by Rafa' : ''}</div>
    <div class="bar">${mix.map(([g, w]) => `<span style="flex:${w};background:${col(G[g].hue)}"></span>`).join('')}</div>
    <div class="row">${mix.map(([g, w]) => `${G[g].name} ${Math.round(w * 100)}%`).join(' · ')}</div>
    ${s.e != null ? `<div class="row">energy ${s.e} · mood ${s.m}</div>` : ''}
    ${s.why ? `<div class="row">${esc(s.why)}</div>` : ''}
    ${s.nn.length ? `<div class="row" style="margin-top:6px">Closest in the full song space: ${s.nn.slice(0, 5).map(j => esc(nodes[j].s.t)).join(' · ')}</div>` : ''}`;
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
// ---------- files (versions) as satellites, English toggle, focus view (map v2)
const VER = DATA.versions || [];
const verNodes = [];
if (VER.length) {
  const layer = document.createElementNS(NS, 'g');
  world.insertBefore(layer, world.querySelector('circle.dot'));
  for (const [k, v] of VER.entries()) {
    if (v.hide) { verNodes.push(null); continue; }
    const line = el('line', { x1: v.fx * U, y1: v.fy * U, x2: v.x * U, y2: v.y * U, class: 'tether' }, layer);
    const c = el('circle', { cx: v.x * U, cy: v.y * U, r: R * 0.55, fill: col(v.h, .8, .16, .85), class: 'ver' }, layer);
    c.dataset.v = k;
    verNodes.push({ v, line, c });
  }
}
const show = { files: true, english: true };
function applyToggles() {
  nodes.forEach(n => { const hid = !show.english && n.s.en >= DATA.cutoff;
    n.c.classList.toggle('hide', hid); n.t.classList.toggle('hide', hid); });
  verNodes.forEach(n => { if (!n) return; const hid = !show.files || (!show.english && n.v.en >= DATA.cutoff);
    n.c.classList.toggle('hide', hid); n.line.classList.toggle('hide', hid); });
  document.querySelectorAll('[data-english-only]').forEach(e => e.classList.toggle('hide', !show.english));
  labels();
}
const tog = document.getElementById('toggles');
const addToggle = (key, label) => { const b = document.createElement('button'); b.textContent = label;
  b.onclick = () => { show[key] = !show[key]; b.classList.toggle('off', !show[key]); applyToggles(); }; tog.append(b); };
if (VER.length) addToggle('files', `Files ${VER.filter(v => !v.hide).length}`);
if (DATA.has_english) addToggle('english', 'English');
// English-only bubbles get tagged so the toggle can hide them with their songs
for (const g of DATA.genres) if (g.english_only) world.querySelectorAll(`[data-genre="${g.id}"]`).forEach(e => e.setAttribute('data-english-only', ''));

// Focus view: the clicked song or file in the middle, its nearest songs and files around it at
// their true distance in the full space (exact for this one item); direction = their genre's side.
const ITEMS = DATA.songs.map(s => ({ t: s.t, h: s.h1, ga: s.ga, nn: s.fnn || [], ver: false }))
  .concat(VER.map(v => ({ t: v.t, h: v.h, ga: v.ga, nn: v.fnn || [], ver: true })));
const F = document.getElementById('focus');
function focusView(i) {
  if (!DATA.focus_scale) return;
  F.innerHTML = ''; F.style.display = 'block'; tip.style.display = 'none';
  const add = (tag, a) => { const e = document.createElementNS(NS, tag); for (const k in a) e.setAttribute(k, a[k]); F.append(e); return e; };
  const S = DATA.focus_scale;
  const rad = d => Math.sqrt(d) * S;  // rings are true distances; spacing grows as the square root so near ones spread out
  for (const d of [0.02, 0.05, 0.1, 0.2, 0.3]) {
    add('circle', { cx: 0, cy: 0, r: rad(d), fill: 'none', stroke: 'rgba(236,236,245,.12)', 'stroke-dasharray': '3 5' });
    const t = add('text', { x: 4, y: -rad(d) - 4, fill: 'rgba(236,236,245,.4)', 'font-size': 11 }); t.textContent = String(d);
  }
  const me = ITEMS[i];
  const used = [];
  for (const [j, d] of me.nn) {
    const it = ITEMS[j];
    let a = it.ga, tries = 0;  // nudge sideways until the label does not sit on one already drawn
    const at = a => [Math.cos(a) * rad(d), Math.sin(a) * rad(d)];
    while (tries < 40 && used.some(([x, y]) => Math.hypot(x - at(a)[0], y - at(a)[1]) < 28)) { tries++; a = it.ga + (tries % 2 ? 1 : -1) * Math.ceil(tries / 2) * 0.1; }
    const [x, y] = at(a); used.push([x, y]);
    add('line', { x1: 0, y1: 0, x2: x, y2: y, stroke: col(it.h, .7, .12, .25), 'stroke-width': 1 });
    add('circle', { cx: x, cy: y, r: it.ver ? 4 : 6.5, fill: col(it.h), stroke: '#07070b' });
    const t = add('text', { x: x + 9, y: y + 4, fill: 'rgba(236,236,245,.85)', 'font-size': it.ver ? 10 : 12 });
    const name = it.t.length > 42 ? it.t.slice(0, 40) + '…' : it.t;
    t.textContent = (it.ver ? '· ' : '') + name + `  ${d.toFixed(2)}`;
  }
  add('circle', { cx: 0, cy: 0, r: 11, fill: col(me.h), stroke: '#fff', 'stroke-width': 2 });
  const t = add('text', { x: 0, y: -18, 'text-anchor': 'middle', fill: '#fff', 'font-size': 17, 'font-weight': 700 }); t.textContent = me.t;
  const h = add('text', { x: 0, y: 400, 'text-anchor': 'middle', fill: 'rgba(236,236,245,.5)', 'font-size': 12 });
  h.textContent = 'Its 14 nearest songs and 8 nearest files in the full song space; rings mark the true distance, and each sits toward its genre. Click to go back.';
}
F.addEventListener('click', () => { F.style.display = 'none'; });
svg.addEventListener('click', e => {
  const t = e.target;
  if (t.dataset && t.dataset.i != null) focusView(+t.dataset.i);
  else if (t.dataset && t.dataset.v != null) focusView(DATA.songs.length + +t.dataset.v);
});
fitView();
// A link can open straight into a song's focus view: preview-v2.html#focus=me-rehuso--danny-ocean
const want = decodeURIComponent((location.hash.match(/focus=([^&]+)/) || [])[1] || '');
if (want) { const i = DATA.songs.findIndex(s => s.id === want); if (i >= 0) focusView(i); }
</script>
</body>
</html>
"""


def river_hue(b: dict, t: float) -> float:
    old = b["old_hue"] + 360 if b["old_hue"] < b["new_hue"] else b["old_hue"]
    return (old + (b["new_hue"] - old) * t) % 360


def dot_hues(p: dict, positions: dict, cfg: dict) -> tuple[float | None, float | None]:
    """A dot's color, and its second color when it sits between two genres. On a river the
    color is the river's at the song's year."""
    hue = {g["id"]: g["hue"] for g in cfg["genres"]}

    def one(gid):
        if gid is None:
            return None
        b = positions["bubbles"].get(gid, {})
        if b.get("kind") == "river" and p.get("on_river") is not None:
            return round(river_hue(b, p["on_river"]), 1)
        return hue[gid]

    return one(p.get("genre")), one(p.get("between"))


def angle_of(gid: str | None, t: float | None, positions: dict) -> float:
    """Which way a genre lies from the wheel's middle (for the river: at the song's year)."""
    import math

    if not gid or gid not in positions["bubbles"]:
        return 0.0
    b, w = positions["bubbles"][gid], positions["wheel"]
    if b.get("kind") == "river":
        tt = 0.5 if t is None else t
        return b["a_old"] + (b["a_new"] - b["a_old"]) * tt
    return math.atan2(b["y"] - w["y"], b["x"] - w["x"])


def v2_rows(rows: list, row_of: dict, positions: dict, feats, cfg: dict, extra: dict) -> list:
    """Song extras (English share, genre direction, nearest items for the focus view) and the
    file satellites, for map v2."""
    import numpy as np

    vf, vsc, D, allf = extra["vf"], extra["vscores"], extra["D_all"], extra["allf"]
    gids = [g["id"] for g in cfg["genres"]]
    for r in rows:
        p = positions["songs"][r["id"]]
        r["en"] = p.get("english")
        r["ga"] = round(angle_of(p.get("genre"), p.get("on_river"), positions), 4)
    vrows, vrow_of = [], {}
    gap = positions["gap"]
    hide_within = cfg.get("versions", {}).get("hide_within", 0.5)
    for k, path in enumerate(vf.ids):
        sat = positions["versions"][path]
        top = gids[int(np.argmax(vf.genre[k]))] if vf.genre[k].sum() > 0 else None
        ts = [positions["songs"][s].get("on_river") for s in sat["song_ids"] if s in positions["songs"]]
        ts = [t for t in ts if t is not None]
        t = sum(ts) / len(ts) if ts else None
        b = positions["bubbles"].get(top, {})
        h = river_hue(b, 0.5 if t is None else t) if b.get("kind") == "river" else b.get("hue", 0)
        vrow_of[path] = len(rows) + k
        name = vsc[path].get("name") or path.rsplit("/", 1)[-1]
        vrows.append({
            "t": name if len(name) <= 60 else name[:57] + "...", "x": sat["x"], "y": sat["y"],
            "fx": sat["from"][0], "fy": sat["from"][1], "h": round(h, 1), "en": vsc[path].get("english"),
            "ga": round(angle_of(top, t, positions), 4),
            "mix": {gids[g]: round(float(w), 2) for g, w in enumerate(vf.genre[k]) if w > 0.005},
            "hide": bool(sat["song_ids"]) and sat["moved"] < hide_within * gap,
        })
    item_of = {sid: row_of[sid] for sid in row_of}
    item_of.update(vrow_of)
    for i, x in enumerate(allf.ids):
        if x not in item_of:
            continue
        ranked = [j for j in np.argsort(D[i], kind="stable") if j != i and allf.ids[j] in item_of]
        ns = len(feats.ids)
        order = sorted([j for j in ranked if j < ns][:14] + [j for j in ranked if j >= ns][:8], key=lambda j: D[i, j])
        nn = [[item_of[allf.ids[j]], round(float(min(D[i, j], 0.36)), 3)] for j in order]
        target = rows[item_of[x]] if item_of[x] < len(rows) else vrows[item_of[x] - len(rows)]
        target["fnn"] = nn
    return vrows


def write_preview(path: Path, positions: dict, songs: list, feats, scores: dict, cfg: dict,
                  version_counts: dict[str, int], made: str,
                  near_ids: dict[str, list[str]] | None = None, extra: dict | None = None) -> None:
    gids = [g["id"] for g in cfg["genres"]]
    rows = []
    for s in songs:
        p = positions["songs"].get(s.id)
        if not p:
            continue
        i = feats.index[s.id]
        sc = scores.get(s.id) or {}
        mix = {gids[g]: round(float(w), 2) for g, w in enumerate(feats.genre[i]) if w > 0.005}
        h1, h2 = dot_hues(p, positions, cfg)
        rows.append({
            "id": s.id, "t": s.title, "a": ", ".join(s.artists or sc.get("artists_guess") or []),
            "h1": h1, "h2": h2, "era": p.get("era"), "era_from": p.get("era_from"),
            "ak": sorted(feats.artists[i]),
            "x": p["x"], "y": p["y"], "p": p["pinned"],
            "g": p.get("genre"), "b": p.get("between"),
            "yr": int(feats.year[i]) if feats.year[i] == feats.year[i] else None,
            "bpm": float(feats.bpm[i]) if feats.bpm[i] == feats.bpm[i] else None,
            "mix": mix, "e": sc.get("energy"), "m": sc.get("mood"), "sc": sc.get("scene"),
            "why": sc.get("why"), "v": version_counts.get(s.id, 1),
        })
    row_of = {r["id"]: k for k, r in enumerate(rows)}
    for r in rows:
        r["nn"] = [row_of[j] for j in (near_ids or {}).get(r["id"], []) if j in row_of]
    versions, cutoff, has_english = [], None, False
    if extra:
        versions, cutoff = v2_rows(rows, row_of, positions, feats, cfg, extra), extra["cutoff"]
        has_english = any((r.get("en") or 0) >= cutoff for r in rows) and extra["tag"] == "all"
    q = (positions.get("quality") or {}).get("true_10_in_screen_10")
    data = {
        "model": positions["model"],
        "kept": f"{q['kept']:.0%} of true neighbours kept on screen" if q else "",
        "made": made,
        "scored": f"{int(feats.scored.sum())} of {len(songs)}",
        "gap": positions["gap"],
        "genres": cfg["genres"],
        "bubbles": positions["bubbles"],
        "wheel": positions["wheel"],
        "songs": rows,
        "versions": versions,
        "cutoff": cutoff,
        "has_english": has_english,
        "focus_scale": 640 if extra else None,
    }
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    path.write_text(PAGE.replace("__DATA__", blob), encoding="utf-8")
