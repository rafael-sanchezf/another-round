// Home: the map. Each genre is a bubble; the bubbles sit around one color wheel, cool to warm.
// Inside a bubble, songs settle near the songs they are most related to: the same artist first,
// then a close release year, then a close BPM. Songs he drags stay where he put them.
// Lines are still here; they only move to the beat in play mode.
import { SONGS, LINKS, GENRES, song, versionsOf } from './data.js';
import { GENRE, rgba, clamp, approach, dot, esc } from './core.js';
import { coverUrl, coverHTML, avatarHTML } from './art.js';

const STORE = 'djmap.sketch.moved.v2';
const PILL_H = 34;

const hash = (s) => [...s].reduce((h, ch) => (h * 31 + ch.charCodeAt(0)) >>> 0, 7);

// Bubble anchors around a wheel, in spectrum order, starting at the left and going clockwise.
const CENTERS = {};
GENRES.forEach((g, i) => {
  const t = Math.PI + (i * 2 * Math.PI) / GENRES.length;
  CENTERS[g.id] = { x: 800 + 500 * Math.cos(t), y: 560 + 330 * Math.sin(t) };
});

// How related two songs are. Artist is the big lever, then year, then BPM.
function relatedness(a, b) {
  let r = 0;
  if (a.artists.some((x) => b.artists.includes(x))) r += a.genre === b.genre ? 1 : 0.6;
  if (a.genre === b.genre) {
    r += 0.45 * Math.exp(-Math.abs(a.year - b.year) / 2.5);
    r += 0.15 * Math.exp(-Math.abs(a.bpm - b.bpm) / 6);
  }
  return r;
}

// A small force layout: each song is pulled to its genre's anchor and to related songs, pushed
// off unrelated ones, and pills never overlap. Deterministic, so the map looks the same each load.
function autoLayout(widths) {
  const P = SONGS.map((s) => {
    const c = CENTERS[s.genre], h = hash(s.id);
    return { s, x: c.x + (h % 160) - 80, y: c.y + ((h >> 8) % 160) - 80, w: widths[s.id], fx: 0, fy: 0 };
  });
  const n = P.length;
  const R = P.map((a) => P.map((b) => (a === b ? 0 : relatedness(a.s, b.s))));
  const ITER = 420;
  for (let it = 0; it < ITER; it++) {
    const cool = 1 - it / ITER;
    for (const p of P) {
      const c = CENTERS[p.s.genre];
      p.fx = (c.x - p.x) * 0.014;
      p.fy = (c.y - p.y) * 0.014;
    }
    for (let i = 0; i < n; i++) {
      for (let j = i + 1; j < n; j++) {
        const a = P[i], b = P[j];
        const dx = b.x - a.x, dy = b.y - a.y;
        const d = Math.hypot(dx, dy) || 0.01;
        const ux = dx / d, uy = dy / d;
        let f = 0;
        const r = R[i][j];
        if (r > 0.05) f += 0.014 * r * (d - (70 + (1 - Math.min(1, r)) * 150));
        f -= (a.s.genre === b.s.genre ? 1600 : 7000) / (d * d + 400);
        a.fx += ux * f; a.fy += uy * f;
        b.fx -= ux * f; b.fy -= uy * f;
      }
    }
    for (const p of P) {
      p.x += clamp(-14, p.fx, 14) * (0.4 + cool);
      p.y += clamp(-14, p.fy, 14) * (0.4 + cool);
    }
    for (let i = 0; i < n; i++) {
      for (let j = i + 1; j < n; j++) {
        const a = P[i], b = P[j];
        const dx = b.x - a.x, dy = b.y - a.y;
        const ox = (a.w + b.w) / 2 + 14 - Math.abs(dx);
        const oy = PILL_H + 14 - Math.abs(dy);
        if (ox > 0 && oy > 0) {
          if (ox < oy * 1.6) {
            const m = (ox / 2) * (dx < 0 ? -1 : 1);
            a.x -= m; b.x += m;
          } else {
            const m = (oy / 2) * (dy < 0 ? -1 : 1);
            a.y -= m; b.y += m;
          }
        }
      }
    }
  }
  return Object.fromEntries(P.map((p) => [p.s.id, { x: p.x, y: p.y }]));
}

export function createMap({ root, onPlay, onOpenSong }) {
  const world = root.querySelector('#world');
  const sheet = root.querySelector('#sheet');
  const view = { x: 0, y: 0, s: 1 };
  const goal = { x: 0, y: 0, s: 1, on: false };
  let W = 0, H = 0, ins = { t: 0, r: 0, b: 0, l: 0 };
  let sel = null;

  const labels = {};
  for (const g of GENRES) {
    const el = document.createElement('div');
    el.className = 'region-label';
    el.textContent = g.name;
    el.style.color = rgba(g.rgb);
    world.append(el);
    labels[g.id] = el;
  }

  const pills = {};
  const widths = {};
  for (const s of SONGS) {
    const g = GENRE[s.genre];
    const el = document.createElement('div');
    el.className = `pill${s.owned ? '' : ' ghost'}`;
    el.dataset.id = s.id;
    const cu = coverUrl(s.id);
    el.innerHTML = `<span class="pc"${cu ? ` style="background-image:url('${cu}')"` : ''}></span>${esc(s.title)}`;
    el.style.setProperty('--c', rgba(g.rgb));
    el.style.setProperty('--edge', rgba(g.rgb, 0.42));
    el.style.setProperty('--fill', rgba(g.fill));
    world.append(el);
    pills[s.id] = el;
  }
  for (const id in pills) widths[id] = pills[id].offsetWidth || 120;

  const pos = autoLayout(widths);
  const moved = {};
  try {
    Object.assign(moved, JSON.parse(localStorage.getItem(STORE) || '{}'));
  } catch { /* storage blocked: auto layout only */ }
  for (const id in moved) if (pos[id]) pos[id] = moved[id];
  const save = () => {
    try { localStorage.setItem(STORE, JSON.stringify(moved)); } catch { /* fine */ }
  };

  const placePill = (id) => {
    pills[id].style.left = `${pos[id].x}px`;
    pills[id].style.top = `${pos[id].y}px`;
  };
  Object.keys(pills).forEach(placePill);

  // Bubble shape from where its songs sit; recomputed when a song is dragged.
  let bubbles = {};
  function measureBubbles() {
    bubbles = {};
    for (const g of GENRES) {
      const ids = SONGS.filter((s) => s.genre === g.id).map((s) => s.id);
      const cx = ids.reduce((n, id) => n + pos[id].x, 0) / ids.length;
      const cy = ids.reduce((n, id) => n + pos[id].y, 0) / ids.length;
      let rx = 110, ry = 90;
      for (const id of ids) {
        rx = Math.max(rx, Math.abs(pos[id].x - cx) + widths[id] / 2 + 40);
        ry = Math.max(ry, Math.abs(pos[id].y - cy) + PILL_H / 2 + 44);
      }
      bubbles[g.id] = { cx, cy, rx, ry };
      labels[g.id].style.left = `${cx}px`;
      labels[g.id].style.top = `${cy - ry + 20}px`;
    }
  }
  measureBubbles();

  function bounds() {
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (const b of Object.values(bubbles)) {
      x0 = Math.min(x0, b.cx - b.rx); x1 = Math.max(x1, b.cx + b.rx);
      y0 = Math.min(y0, b.cy - b.ry); y1 = Math.max(y1, b.cy + b.ry);
    }
    return { x0, y0, x1, y1 };
  }

  const owned = SONGS.filter((s) => s.owned).length;
  root.querySelector('#map-count').textContent = `${owned} songs · ${LINKS.length} lines`;

  const apply = () => {
    world.style.transform = `translate(${view.x}px, ${view.y}px) scale(${view.s})`;
  };

  function fit() {
    const top = ins.t + 70;
    const b = bounds();
    const bw = b.x1 - b.x0, bh = b.y1 - b.y0;
    const s = Math.min((W - ins.l - ins.r - 24) / bw, (H - top - ins.b - 12) / bh);
    if (s >= 0.55) {
      view.s = s;
      view.x = ins.l + 12 + (W - ins.l - ins.r - 24 - bw * s) / 2 - b.x0 * s;
      view.y = top + (H - top - ins.b - 12 - bh * s) / 2 - b.y0 * s;
    } else {
      // Phone: readable size, centered on the selected song; drag to move around the wheel.
      view.s = 0.9;
      const c = pos[sel || 'merehuso'];
      view.x = W / 2 - c.x * view.s;
      view.y = top + (H - top) * 0.28 - c.y * view.s;
    }
    goal.on = false;
    apply();
  }

  // Glide the view so a song sits in the open part of the screen.
  function focus(id) {
    select(id);
    const c = pos[id];
    const s = Math.max(view.s, W < 600 ? 0.9 : view.s);
    goal.s = s;
    goal.x = (W < 900 ? W / 2 : W * 0.38) - c.x * s;
    goal.y = (W < 600 ? H * 0.3 : H * 0.45) - c.y * s;
    goal.on = true;
  }

  function select(id) {
    sel = id && pills[id] ? id : null;
    const near = new Set();
    if (sel) for (const l of LINKS) {
      if (l.a === sel) near.add(l.b);
      if (l.b === sel) near.add(l.a);
    }
    for (const id2 in pills) {
      const el = pills[id2];
      el.classList.toggle('sel', id2 === sel);
      el.classList.toggle('near', near.has(id2));
      el.classList.toggle('dim', !!sel && id2 !== sel && !near.has(id2));
    }
    renderSheet();
  }

  function renderSheet() {
    if (!sel) {
      sheet.hidden = true;
      return;
    }
    const s = song(sel);
    const g = GENRE[s.genre];
    const v = versionsOf(sel);
    const max = W < 600 ? 3 : 5; // keep the card short on a phone
    const shown = v.slice(0, max);
    sheet.style.setProperty('--c', rgba(g.rgb));
    sheet.innerHTML = `
      <div class="hd">${coverHTML(sel, 'sc')}<div class="hdt">
        <div class="chip">${esc(g.name)} · ${s.year}</div>
        <h2>${esc(s.title)}</h2>
        <p class="artist">${avatarHTML(sel)}${esc(s.artist)} · ${s.bpm} BPM</p>
      </div></div>
      <p class="vcount">${s.owned ? `${v.length || 1} version${(v.length || 1) === 1 ? '' : 's'} in your library` : 'Not in your library'}</p>
      ${shown.length ? `<ul class="versions">${shown.map((x) => `<li><span class="k">${esc(x.kind)}</span><span class="n">${esc(x.name)}</span>${x.by ? `<span class="by">${esc(x.by)}</span>` : ''}</li>`).join('')}</ul>` : ''}
      ${v.length > max ? `<p class="more">${v.length - max} more</p>` : ''}
      <div class="btns"><button class="song-btn">Song page</button><button class="play-btn">Play from here</button></div>`;
    sheet.querySelector('.play-btn').onclick = () => onPlay(sel);
    sheet.querySelector('.song-btn').onclick = () => onOpenSong(sel);
    sheet.hidden = false;
  }

  // ---------- touch: drag a pill, pan the map, pinch to zoom ----------
  const ptrs = new Map();
  let drag = null;
  let pinch = null;
  const two = () => [...ptrs.values()];

  root.addEventListener('pointerdown', (e) => {
    if (e.target.closest('#sheet, .topbar')) return;
    goal.on = false;
    root.setPointerCapture(e.pointerId);
    ptrs.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (ptrs.size === 1) {
      const p = e.target.closest('.pill');
      drag = { id: p ? p.dataset.id : null, x: e.clientX, y: e.clientY, dist: 0 };
    } else if (ptrs.size === 2) {
      const [a, b] = two();
      drag = null;
      pinch = { d: Math.hypot(a.x - b.x, a.y - b.y), mx: (a.x + b.x) / 2, my: (a.y + b.y) / 2, s: view.s, vx: view.x, vy: view.y };
    }
  });

  root.addEventListener('pointermove', (e) => {
    if (!ptrs.has(e.pointerId)) return;
    ptrs.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (pinch && ptrs.size >= 2) {
      const [a, b] = two();
      const s = clamp(0.3, (pinch.s * Math.hypot(a.x - b.x, a.y - b.y)) / pinch.d, 2.5);
      const wx = (pinch.mx - pinch.vx) / pinch.s;
      const wy = (pinch.my - pinch.vy) / pinch.s;
      view.s = s;
      view.x = (a.x + b.x) / 2 - wx * s;
      view.y = (a.y + b.y) / 2 - wy * s;
      apply();
      return;
    }
    if (!drag) return;
    const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    drag.x = e.clientX;
    drag.y = e.clientY;
    drag.dist += Math.hypot(dx, dy);
    if (drag.dist < 6) return;
    if (drag.id) {
      pos[drag.id].x += dx / view.s;
      pos[drag.id].y += dy / view.s;
      moved[drag.id] = pos[drag.id];
      placePill(drag.id);
      measureBubbles();
    } else {
      view.x += dx;
      view.y += dy;
      apply();
    }
  });

  const end = (e) => {
    if (!ptrs.has(e.pointerId)) return;
    ptrs.delete(e.pointerId);
    if (pinch) {
      if (ptrs.size < 2) pinch = null;
      drag = null;
      return;
    }
    if (drag) {
      if (drag.dist < 6) select(drag.id === sel ? sel : drag.id);
      else if (drag.id) save();
    }
    drag = null;
  };
  root.addEventListener('pointerup', end);
  root.addEventListener('pointercancel', end);

  root.addEventListener('wheel', (e) => {
    e.preventDefault();
    goal.on = false;
    if (e.ctrlKey) {
      const s = clamp(0.3, view.s * Math.exp(-e.deltaY * 0.01), 2.5);
      const wx = (e.clientX - view.x) / view.s, wy = (e.clientY - view.y) / view.s;
      view.s = s;
      view.x = e.clientX - wx * s;
      view.y = e.clientY - wy * s;
    } else {
      view.x -= e.deltaX;
      view.y -= e.deltaY;
    }
    apply();
  }, { passive: false });

  // ---------- drawing: genre bubbles, then the lines ----------
  const toScreen = (p) => ({ x: view.x + p.x * view.s, y: view.y + p.y * view.s });

  function draw(ctx, dt) {
    if (goal.on) {
      view.x = approach(view.x, goal.x, dt, 7);
      view.y = approach(view.y, goal.y, dt, 7);
      view.s = approach(view.s, goal.s, dt, 7);
      if (Math.abs(view.x - goal.x) + Math.abs(view.y - goal.y) < 0.5) goal.on = false;
      apply();
    }

    for (const g of GENRES) {
      const b = bubbles[g.id];
      const c = toScreen({ x: b.cx, y: b.cy });
      const rx = b.rx * view.s, ry = b.ry * view.s;
      ctx.save();
      ctx.translate(c.x, c.y);
      ctx.scale(rx / ry, 1);
      const gr = ctx.createRadialGradient(0, 0, 0, 0, 0, ry);
      gr.addColorStop(0, rgba(g.rgb, 0.17));
      gr.addColorStop(0.75, rgba(g.rgb, 0.08));
      gr.addColorStop(1, rgba(g.rgb, 0.02));
      ctx.fillStyle = gr;
      ctx.beginPath();
      ctx.arc(0, 0, ry, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
      ctx.strokeStyle = rgba(g.rgb, 0.22);
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.ellipse(c.x, c.y, rx, ry, 0, 0, Math.PI * 2);
      ctx.stroke();
    }

    ctx.lineCap = 'round';
    for (const l of LINKS) {
      const sa = song(l.a), sb = song(l.b);
      const A = toScreen(pos[l.a]), B = toScreen(pos[l.b]);
      const on = sel && (l.a === sel || l.b === sel);
      const alpha = sel ? (on ? 0.95 : 0.06) : 0.4;
      // A gentle arc: control point off to one side of the midpoint.
      const mx = (A.x + B.x) / 2, my = (A.y + B.y) / 2;
      const dx = B.x - A.x, dy = B.y - A.y;
      const C = { x: mx - dy * 0.18, y: my + dx * 0.18 };
      const ga = GENRE[sa.genre].rgb, gb = GENRE[sb.genre].rgb;
      const gr = ctx.createLinearGradient(A.x, A.y, B.x, B.y);
      gr.addColorStop(0, rgba(ga, alpha));
      gr.addColorStop(1, rgba(gb, alpha));
      ctx.strokeStyle = gr;
      ctx.lineWidth = on ? 2.6 : 1.5;
      ctx.setLineDash(sa.owned && sb.owned ? [] : [5, 6]);
      ctx.beginPath();
      ctx.moveTo(A.x, A.y);
      ctx.quadraticCurveTo(C.x, C.y, B.x, B.y);
      ctx.stroke();
      ctx.setLineDash([]);

      const mid = { x: (A.x + 2 * C.x + B.x) / 4, y: (A.y + 2 * C.y + B.y) / 4 };
      if (l.kind === 'mashup') {
        dot(ctx, mid.x, mid.y, (on ? 5 : 3.6) * Math.max(0.8, view.s), [7, 7, 11], Math.min(1, alpha * 1.6));
        dot(ctx, mid.x, mid.y, (on ? 3.4 : 2.4) * Math.max(0.8, view.s), [255, 255, 255], alpha);
      } else if (on) {
        ctx.font = '600 12px ui-rounded, system-ui, sans-serif';
        ctx.textAlign = 'center';
        ctx.fillStyle = 'rgba(235,235,245,0.75)';
        ctx.fillText(`${l.steps.length} steps`, mid.x, mid.y - 8);
      }
    }
  }

  return {
    layout(w, h, insets) {
      W = w; H = h; ins = insets;
      fit();
    },
    select,
    focus,
    draw,
  };
}
