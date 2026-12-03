// Cloud view of play mode: many songs float around the playing song's line, cover and title only.
// The closer to the line, the better the fit. His own lines and mashups he owns sit closest and
// are drawn solid; every other song is a guess, drawn with a dashed ring so it is never mistaken
// for a fact. Live, the guesses are the placement model's nearest songs first, then rough rules
// (artist, era, BPM, neighboring genres). Tap songs to shortlist them, then
// Compare to see only those as lanes. Double-tap a song when it is playing.
import { SONGS, GENRES, LIB, song, linksFrom, hiddenOnMap } from './data.js';
import { tint, rgba, approach, clamp, esc } from './core.js';
import { coverHTML, blendHTML } from './art.js';

const hash = (s) => [...s].reduce((h, ch) => (h * 31 + ch.charCodeAt(0)) >>> 0, 7);
const wheel = (id) => GENRES.findIndex((g) => g.id === id);

// How well `id` fits after `nowId`. A line or a mashup is his; everything else is a guess.
// `facts` maps song id to his link; `near` maps song id to the model's distance (0 is the same).
export function fit(nowId, id, facts, near) {
  const link = facts.get(id);
  if (link) return { score: link.kind === 'mashup' ? 1 : 1.1, link };
  if (near.has(id)) return { score: 0.9 - near.get(id), link: null }; // the model's nearest
  const a = song(nowId), b = song(id);
  let r = 0;
  if (a.artists.some((x) => b.artists.includes(x))) r += 0.35;
  if (a.bpm && b.bpm) r += 0.25 * Math.exp(-Math.abs(a.bpm - b.bpm) / 8);
  if (a.year && b.year) r += 0.15 * Math.exp(-Math.abs(a.year - b.year) / 4);
  const d = Math.abs(wheel(a.genre) - wheel(b.genre));
  r += 0.2 * Math.max(0, 1 - Math.min(d, GENRES.length - d) / 3.5);
  return { score: Math.min(0.6, r * 0.66), link: null };
}

export function createCloud({ stage, controls, onAdvance, onCompare }) {
  const chips = new Map();
  let active = false;
  let picked = [];
  let fits = {};
  let last = { id: null, t: 0 };

  const bar = document.createElement('div');
  bar.className = 'cloud-bar';
  bar.hidden = true;
  controls.append(bar);
  bar.addEventListener('click', (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    if (b.dataset.act === 'compare' && picked.length) onCompare(picked.map((id) => ({ id, link: fits[id].link })));
    if (b.dataset.act === 'clear') {
      picked = [];
      refresh();
    }
  });

  function chipFor(id, nowId) {
    let c = chips.get(id);
    if (c) return c;
    const s = song(id);
    const g = tint(s);
    const el = document.createElement('div');
    el.className = 'cs';
    el.style.setProperty('--c', rgba(g.rgb));
    el.style.setProperty('--soft', rgba(g.soft));
    el.innerHTML = `<span class="cs-cv"></span><span class="cs-t">${esc(s.title)}</span><b class="cs-n"></b>`;
    el.addEventListener('click', () => tap(id));
    stage.append(el);
    c = { id, el, x: 0, y: 0, a: 0, s: 0.6, tx: 0, ty: 0, ta: 0, delay: 0, phase: (hash(id) % 628) / 100, nowKey: '' };
    chips.set(id, c);
    return c;
  }

  function tap(id) {
    const t = performance.now();
    if (last.id === id && t - last.t < 330) {
      last = { id: null, t: 0 };
      picked = picked.filter((p) => p !== id);
      onAdvance(id, fits[id] && fits[id].link);
      return;
    }
    last = { id, t };
    picked = picked.includes(id) ? picked.filter((p) => p !== id) : [...picked, id];
    refresh();
  }

  function refresh() {
    for (const c of chips.values()) {
      const n = picked.indexOf(c.id);
      c.el.classList.toggle('picked', n >= 0);
      c.el.querySelector('.cs-n').textContent = n >= 0 ? n + 1 : '';
    }
    bar.innerHTML = picked.length
      ? `<span>${picked.length} picked</span><button data-act="clear">Clear</button><button data-act="compare" class="primary">Compare</button>`
      : '<span>Closest to the line fit best. Dashed means a guess.<br>Tap to shortlist, double-tap when it\'s playing.</span>';
  }

  // Slots in rows above and below the line (wide) or below it (narrow), nearest rows first.
  function slots(area, lineY, both) {
    const rowH = 58;
    const colW = both ? 200 : 165; // two columns on a phone
    const stagger = both ? 0.3 : 0.08;
    const cols = Math.max(1, Math.floor((area.x1 - area.x0) / colW));
    const cw = (area.x1 - area.x0) / cols;
    const out = [];
    for (let k = 0; k < 30; k++) {
      const ys = both ? [lineY - (k + 0.55) * rowH, lineY + (k + 0.55) * rowH] : [area.y0 + k * rowH];
      for (const y of ys) {
        if (y - rowH / 2 < area.y0 || y + rowH / 2 > area.y1) continue;
        for (let c = 0; c < cols; c++) out.push({ x: area.x0 + c * cw + (k % 2) * cw * stagger, y, d: k * 100 + c, cw: cw * (1 - stagger) });
      }
    }
    return out.sort((p, q) => p.d - q.d);
  }

  function show({ nowId, played, geo, W, H, ins, narrow }) {
    active = true;
    const area = narrow
      ? { x0: ins.l + 18, x1: W - ins.r - 12, y0: geo.lineY + 96, y1: H - ins.b - 120 }
      : { x0: geo.splitX + 18, x1: W - ins.r - 20, y0: ins.t + 74, y1: H - ins.b - 84 };
    const free = slots(area, geo.lineY, !narrow);
    fits = {};
    const facts = new Map(linksFrom(nowId).map((x) => [x.id, x.link]));
    const near = new Map((LIB.neighbours[nowId] || []).map(([id, dist]) => [id, dist]));
    // English off: English guesses stay out; his own lines and mashups stay, as in the lanes.
    const ranked = SONGS.filter((s) => s.id !== nowId && (facts.has(s.id) || !hiddenOnMap(s)))
      .map((s) => ({ id: s.id, ...fit(nowId, s.id, facts, near) }))
      .sort((p, q) => q.score - p.score || (played.has(p.id) ? 1 : 0) - (played.has(q.id) ? 1 : 0))
      .slice(0, Math.min(free.length, narrow ? 16 : 28));
    const live = new Set();
    ranked.forEach((f, i) => {
      fits[f.id] = f;
      const c = chipFor(f.id, nowId);
      const key = `${nowId}:${f.link ? f.link.kind : 'guess'}`;
      if (c.nowKey !== key) {
        c.nowKey = key;
        c.el.querySelector('.cs-cv').outerHTML = f.link && f.link.kind === 'mashup' ? blendHTML(nowId, f.id, 'cs-cv') : coverHTML(f.id, 'cs-cv');
      }
      c.el.classList.toggle('guess', !f.link);
      c.el.classList.toggle('played', played.has(f.id));
      c.el.style.maxWidth = `${free[i].cw - 14}px`;
      const h = hash(f.id);
      c.tx = free[i].x + (h % 17) - 8;
      c.ty = free[i].y - 25 + ((h >> 5) % 11) - 5;
      c.ta = played.has(f.id) ? 0.4 : f.link ? 1 : 0.82;
      if (c.a < 0.02) {
        c.x = geo.splitX;
        c.y = geo.lineY - 25;
        c.delay = 0.03 * i;
      }
      live.add(f.id);
    });
    for (const c of chips.values()) if (!live.has(c.id)) c.ta = 0;
    picked = picked.filter((id) => live.has(id));
    bar.hidden = false;
    refresh();
  }

  function hide() {
    active = false;
    for (const c of chips.values()) c.ta = 0;
    bar.hidden = true;
  }

  function update(dt, now, pulse) {
    const t = now / 1000;
    for (const [id, c] of chips) {
      if (c.delay > 0) {
        c.delay -= dt;
        continue;
      }
      c.x = approach(c.x, c.tx, dt, 7);
      c.y = approach(c.y, c.ty, dt, 7);
      c.s = approach(c.s, 1, dt, 7);
      c.a = approach(c.a, c.ta, dt, c.ta > c.a ? 5 : 10);
      const bob = Math.sin(t * 1.1 + c.phase) * 2.5;
      const beat = c.ta === 1 ? 1 + 0.03 * pulse : 1; // his own lines nod on the beat
      c.el.style.transform = `translate3d(${c.x}px,${c.y + bob}px,0) scale(${(c.s * beat).toFixed(3)})`;
      c.el.style.opacity = c.a.toFixed(3);
      c.el.style.pointerEvents = c.ta > 0 ? 'auto' : 'none';
      if (!active && c.a < 0.02 && c.ta === 0) {
        c.el.remove();
        chips.delete(id);
      }
    }
  }

  // A thin thread from the line to each song he picked.
  function drawThreads(ctx, lineY, color) {
    for (const id of picked) {
      const c = chips.get(id);
      if (!c) continue;
      const cx = c.x + 24, cy = c.y + 25;
      ctx.strokeStyle = rgba(color, 0.5 * c.a);
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(cx, lineY);
      ctx.bezierCurveTo(cx, (lineY + cy) / 2, cx, (lineY + cy) / 2, cx, cy + (cy > lineY ? -22 : 22));
      ctx.stroke();
    }
  }

  return { show, hide, update, drawThreads, clear: () => { picked = []; refresh(); }, isActive: () => active };
}
