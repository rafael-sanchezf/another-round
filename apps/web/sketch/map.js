// Home: the map. Like a road map, it never names everything: at any zoom a few songs get their
// title, some more their cover, and the rest are small dots in their genre's color. Which ones is
// decided by how much each song matters to him (his lines, plays, files, mashups), then by room
// on screen, so names never overlap; zooming in makes room for more. Labels keep one size on
// screen whatever the zoom.
// Live, every song sits where the placement model put it, or where Rafa dragged it
// (saved on the Mac). Map v2 (2026-12-03): the server sends his genres and their bubbles, with
// reggaeton as a river from old school to new school; English songs are hidden until he turns
// English on, and keep their spots. With the sample, a small force layout places songs by artist,
// year and BPM, and each bubble is drawn around where its songs sit.
// He draws a line between two songs from the song card; mashup lines come from his files and are
// read only. Lines are still here; they only move to the beat in play mode.
import {
  SONGS, LINKS, GENRES, LIB, WORLD, PREFS, song, versionsOf, versionCount, loadVersions, savePlacement, addLink, deleteLink,
  hiddenOnMap, isEnglish, setEnglish,
} from './data.js';
import { tint, genreOf, riverAt, riverHue, oklch, rgba, clamp, approach, dot, esc } from './core.js';
import { coverUrl, coverHTML, avatarHTML } from './art.js';

const STORE = 'djmap.sketch.moved.v2';
const PILL_H = 34;
const MIN_S = 0.15; // the furthest out a pinch goes

const hash = (s) => [...s].reduce((h, ch) => (h * 31 + ch.charCodeAt(0)) >>> 0, 7);

// Bubble anchors. Map v2: the server's bubbles (on the river, the point at the song's era).
// Sample: around a wheel, in spectrum order, starting at the left and going clockwise.
const CENTERS = {};
function anchors() {
  for (const k of Object.keys(CENTERS)) delete CENTERS[k];
  GENRES.forEach((g, i) => {
    const t = Math.PI + (i * 2 * Math.PI) / GENRES.length;
    CENTERS[g.id] = { x: 800 + 500 * Math.cos(t), y: 560 + 330 * Math.sin(t) };
  });
}
function centerOf(s) {
  const b = LIB.map && LIB.map.bubbles[s.genre];
  if (b && b.kind === 'river') {
    const a = b.a_old + (b.a_new - b.a_old) * riverAt(b, s.era);
    return { x: (b.x + b.r * Math.cos(a)) * WORLD.w, y: (b.y + b.r * Math.sin(a)) * WORLD.h };
  }
  if (b) return { x: b.x * WORLD.w, y: b.y * WORLD.h };
  return CENTERS[s.genre] || { x: WORLD.w / 2, y: WORLD.h / 2 };
}

// How related two songs are. Artist is the big lever, then year, then BPM.
function relatedness(a, b) {
  let r = 0;
  if (a.artists.some((x) => b.artists.includes(x))) r += a.genre === b.genre ? 1 : 0.6;
  if (a.genre === b.genre) {
    if (a.year && b.year) r += 0.45 * Math.exp(-Math.abs(a.year - b.year) / 2.5);
    if (a.bpm && b.bpm) r += 0.15 * Math.exp(-Math.abs(a.bpm - b.bpm) / 6);
  }
  return r;
}

// A small force layout: each song is pulled to its genre's anchor and to related songs, pushed
// off unrelated ones, and pills never overlap. Deterministic, so the map looks the same each load.
function autoLayout(widths) {
  const P = SONGS.map((s) => {
    const c = centerOf(s), h = hash(s.id);
    return { s, x: c.x + (h % 160) - 80, y: c.y + ((h >> 8) % 160) - 80, w: widths[s.id], fx: 0, fy: 0 };
  });
  const n = P.length;
  const R = P.map((a) => P.map((b) => (a === b ? 0 : relatedness(a.s, b.s))));
  const ITER = 420;
  for (let it = 0; it < ITER; it++) {
    const cool = 1 - it / ITER;
    for (const p of P) {
      const c = centerOf(p.s);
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
  let lodDirty = true, lodAt = 0; // who gets a name needs working out again
  anchors();
  const v2 = !!LIB.map; // the server's genres and bubbles
  world.classList.toggle('v2', v2);

  const labels = {};
  for (const g of GENRES) {
    const el = document.createElement('div');
    el.className = 'region-label';
    el.textContent = g.name;
    el.style.color = rgba(g.rgb);
    world.append(el);
    labels[g.id] = el;
  }
  // The river's two ends say which era they are (old school to new school is a timeline).
  const eraLabels = [];
  if (v2) {
    for (const g of GENRES) {
      const b = LIB.map.bubbles[g.id];
      if (!b || b.kind !== 'river') continue;
      const years = (b.timeline && b.timeline.year) || [];
      for (const end of ['old', 'new']) {
        const t = end === 'old' ? 0 : 1;
        const name = b[`${end}_label`] || (end === 'old' ? 'Old school' : 'New school');
        const year = years.length ? years[end === 'old' ? 0 : years.length - 1] : null;
        const a = end === 'old' ? b.a_old - 0.07 : b.a_new + 0.07;
        const rr = b.r + b.w + 0.034;
        const el = document.createElement('div');
        el.className = 'region-label era';
        el.innerHTML = `${esc(name)}${year ? `<small>${year}</small>` : ''}`;
        el.style.color = rgba(oklch(0.8, 0.15, riverHue(b, t)));
        el.style.left = `${(b.x + rr * Math.cos(a)) * WORLD.w}px`;
        el.style.top = `${(b.y + rr * Math.sin(a)) * WORLD.h}px`;
        world.append(el);
        eraLabels.push(el);
      }
    }
  }

  const pills = {};
  const widths = {};
  for (const s of SONGS) {
    const g = tint(s);
    const el = document.createElement('div');
    el.className = `pill${s.owned ? '' : ' ghost'}`;
    el.dataset.id = s.id;
    const cu = coverUrl(s.id);
    el.innerHTML = `<span class="pc"${cu ? ` style="background-image:url('${cu}')"` : ''}></span><span class="tx">${esc(s.title)}</span>`;
    el.style.setProperty('--c', rgba(g.rgb));
    el.style.setProperty('--edge', rgba(g.rgb, 0.42));
    el.style.setProperty('--fill', rgba(g.fill));
    world.append(el);
    pills[s.id] = el;
  }
  for (const id in pills) widths[id] = pills[id].offsetWidth || 120;

  // Live: the model's position or his own, from 0 to 1, scaled to the world. Sample: force layout.
  const live = LIB.mode === 'live';
  const pos = live ? {} : autoLayout(widths);
  if (live) {
    for (const s of SONGS) {
      const p = s.placement;
      if (p && p.x != null) pos[s.id] = { x: p.x * WORLD.w, y: p.y * WORLD.h };
      else {
        const c = centerOf(s), h = hash(s.id);
        pos[s.id] = { x: c.x + (h % 120) - 60, y: c.y + ((h >> 8) % 120) - 60 };
      }
    }
  }
  const moved = {};
  if (!live) {
    try {
      Object.assign(moved, JSON.parse(localStorage.getItem(STORE) || '{}'));
    } catch { /* storage blocked: auto layout only */ }
    for (const id in moved) if (pos[id]) pos[id] = moved[id];
  }
  // A drag is his: saved on the Mac (live) and never moved by a later import or layout run.
  const save = (id) => {
    if (live) {
      savePlacement(id, +(pos[id].x / WORLD.w).toFixed(5), +(pos[id].y / WORLD.h).toFixed(5))
        .catch(() => toast('Could not save that move. Is the library server running?'));
      return;
    }
    try { localStorage.setItem(STORE, JSON.stringify(moved)); } catch { /* fine */ }
  };
  const toastEl = document.createElement('div');
  toastEl.className = 'toast';
  toastEl.hidden = true;
  root.append(toastEl);
  let toastTimer = 0;
  function toast(text) {
    toastEl.textContent = text;
    toastEl.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { toastEl.hidden = true; }, 2600);
  }

  const placePill = (id) => {
    pills[id].style.left = `${pos[id].x}px`;
    pills[id].style.top = `${pos[id].y}px`;
  };
  Object.keys(pills).forEach(placePill);

  // Bubble shape. Map v2: the server's, fixed. Sample: from where its songs sit, recomputed when a
  // song is dragged.
  let bubbles = {};
  const hiddenGenre = (g) => g.english_only && !PREFS.english;
  function serverBubbles() {
    bubbles = {};
    for (const g of GENRES) {
      const b = LIB.map.bubbles[g.id];
      labels[g.id].hidden = !b || hiddenGenre(g);
      if (!b) continue;
      const cx = b.x * WORLD.w, cy = b.y * WORLD.h, r = b.r * WORLD.w;
      if (b.kind === 'river') {
        bubbles[g.id] = { river: b, cx, cy, r, w: b.w * WORLD.w, rx: r + b.w * WORLD.w, ry: r + b.w * WORLD.h };
        const a = (b.a_new + b.a_old) / 2, rr = r + b.w * WORLD.w + 46;
        labels[g.id].style.left = `${cx + rr * Math.cos(a)}px`;
        labels[g.id].style.top = `${cy + rr * Math.sin(a)}px`;
        labels[g.id].style.color = rgba(oklch(0.8, 0.15, riverHue(b, 0.5)));
      } else {
        bubbles[g.id] = { cx, cy, rx: r, ry: r };
        labels[g.id].style.left = `${cx}px`;
        labels[g.id].style.top = `${cy - r - 14}px`;
      }
    }
  }
  // Around where the songs sit: the middle of a genre's songs, and about 1.7 spreads out each way,
  // so one stray song does not blow the bubble up. A genre with no songs gets no bubble.
  function measureBubbles() {
    if (v2) return serverBubbles();
    bubbles = {};
    for (const g of GENRES) {
      const ids = SONGS.filter((s) => s.genre === g.id).map((s) => s.id);
      labels[g.id].hidden = !ids.length;
      if (!ids.length) continue;
      const cx = ids.reduce((n, id) => n + pos[id].x, 0) / ids.length;
      const cy = ids.reduce((n, id) => n + pos[id].y, 0) / ids.length;
      let rx, ry;
      if (ids.length > 6) {
        const sx = Math.sqrt(ids.reduce((n, id) => n + (pos[id].x - cx) ** 2, 0) / ids.length);
        const sy = Math.sqrt(ids.reduce((n, id) => n + (pos[id].y - cy) ** 2, 0) / ids.length);
        rx = Math.max(110, 1.7 * sx + 60);
        ry = Math.max(90, 1.7 * sy + 50);
      } else {
        rx = 110; ry = 90;
        for (const id of ids) {
          rx = Math.max(rx, Math.abs(pos[id].x - cx) + widths[id] / 2 + 40);
          ry = Math.max(ry, Math.abs(pos[id].y - cy) + PILL_H / 2 + 44);
        }
      }
      bubbles[g.id] = { cx, cy, rx, ry };
      labels[g.id].style.left = `${cx}px`;
      labels[g.id].style.top = `${cy - ry + 20}px`;
    }
  }
  measureBubbles();

  function bounds() {
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    for (const id in pos) {
      if (hiddenOnMap(song(id))) continue;
      x0 = Math.min(x0, pos[id].x - 70); x1 = Math.max(x1, pos[id].x + 70);
      y0 = Math.min(y0, pos[id].y - 40); y1 = Math.max(y1, pos[id].y + 40);
    }
    for (const g of GENRES) {
      const b = bubbles[g.id];
      if (!b || hiddenGenre(g)) continue;
      x0 = Math.min(x0, b.cx - b.rx); x1 = Math.max(x1, b.cx + b.rx);
      y0 = Math.min(y0, b.cy - b.ry); y1 = Math.max(y1, b.cy + b.ry);
    }
    return { x0, y0, x1, y1 };
  }

  const countEl = root.querySelector('#map-count');
  function refreshCount() {
    const lines = LINKS.filter((l) => l.kind === 'line' || l.kind === 'recipe').length;
    const mash = LINKS.filter((l) => l.kind === 'mashup').length;
    const hid = SONGS.filter(hiddenOnMap).length;
    const songs = hid ? `${SONGS.length - hid} songs · ${hid} English hidden` : `${SONGS.length} songs`;
    countEl.innerHTML = live
      ? `${songs} · ${lines} line${lines === 1 ? '' : 's'} you drew · ${mash} from mashups`
      : '<b>Sample songs</b>: the library server is not running';
  }
  refreshCount();

  // ---------- English: off by default, remembered on this device ----------
  // Off hides English songs, the English-only genre and lines touching them. A song found by search
  // still shows while it is selected.
  function applyEnglish() {
    for (const id in pills) pills[id].classList.toggle('gone', id !== sel && hiddenOnMap(song(id)));
    for (const g of GENRES) if (labels[g.id] && bubbles[g.id]) labels[g.id].hidden = hiddenGenre(g);
    lodDirty = true;
    enBtn.classList.toggle('on', PREFS.english);
    enBtn.setAttribute('aria-pressed', PREFS.english ? 'true' : 'false');
    refreshCount();
  }
  const controls = document.createElement('div');
  controls.className = 'map-controls';
  const enBtn = document.createElement('button');
  enBtn.className = 'en-tog';
  enBtn.innerHTML = '<i></i>English';
  controls.append(enBtn);
  controls.hidden = !SONGS.some(isEnglish);
  root.append(controls);
  enBtn.addEventListener('click', () => {
    setEnglish(!PREFS.english);
    applyEnglish();
    toast(PREFS.english ? 'English songs on the map' : 'English songs hidden. Search still finds them.');
  });
  applyEnglish();

  const apply = () => {
    world.style.transform = `translate(${view.x}px, ${view.y}px) scale(${view.s})`;
    world.style.setProperty('--inv', (1 / view.s).toFixed(4)); // labels keep their size on screen
    lodDirty = true;
  };

  // ---------- what shows: a few titles, some covers, dots for the rest ----------
  // How much a song matters to him. Today: his lines, plays, files and mashups. As he plays, the
  // songs he reaches for get their names on the map first.
  const weight = {};
  function weigh() {
    const lines = {}, mash = {};
    for (const l of LINKS) {
      const k = l.kind === 'mashup' ? mash : lines;
      k[l.a] = (k[l.a] || 0) + 1;
      k[l.b] = (k[l.b] || 0) + 1;
    }
    for (const s of SONGS) {
      weight[s.id] = 3 * (lines[s.id] || 0) + 2 * Math.log2(1 + (s.plays || 0))
        + 1.2 * Math.log2(1 + (versionCount(s.id) || 1)) + 0.5 * Math.log2(1 + (mash[s.id] || 0))
        + (hash(s.id) % 997) / 1e5; // a fixed tie-break, so the same songs win every time
    }
  }
  weigh();
  // On screen at once, at most: titles, then covers. A phone gets fewer; zoomed in, a few more,
  // up to two and a half times the whole-map number.
  let fitS = 1;
  const budget = () => {
    const more = clamp(1, 1 + Math.log2(view.s / fitS), 2.5);
    const titles = Math.round(clamp(5, (W * H) / 75000, 16) * more);
    return { titles, covers: Math.round(titles * 1.8) };
  };
  const hasCover = {};
  for (const s of SONGS) hasCover[s.id] = !!coverUrl(s.id);
  const tier = {};
  let nearSet = new Set();
  function lod() {
    lodAt = performance.now();
    lodDirty = false;
    const { titles, covers } = budget();
    const taken = [];
    const free = (b) => !taken.some((t) => t[0] < b[2] && b[0] < t[2] && t[1] < b[3] && b[1] < t[3]);
    // Room the map cannot use: the bar on top, the song card, genre and era names.
    taken.push([0, 0, W, ins.t + 64]);
    if (!sheet.hidden) {
      const r = sheet.getBoundingClientRect();
      taken.push([r.left - 6, r.top - 6, r.right + 6, r.bottom + 6]);
    }
    for (const el of world.querySelectorAll('.region-label:not([hidden])')) {
      const r = el.getBoundingClientRect();
      taken.push([r.left - 4, r.top - 2, r.right + 4, r.bottom + 2]);
    }
    const seen = [];
    for (const s of SONGS) {
      const id = s.id;
      if (pills[id].classList.contains('gone')) continue;
      const x = view.x + pos[id].x * view.s, y = view.y + pos[id].y * view.s;
      if (x < -60 || x > W + 60 || y < -40 || y > H + 40) { tier[id] = 'dot'; continue; }
      // What showed last time keeps a head start, so names do not flicker as he pans.
      const keep = tier[id] === 'lab' ? 1.5 : tier[id] === 'cov' ? 0.5 : 0;
      const rank = id === sel ? 1e6 : (nearSet.has(id) ? 100 : 0) + weight[id] + keep;
      seen.push({ id, x, y, rank });
    }
    seen.sort((a, b) => b.rank - a.rank);
    let nt = 0, nc = 0;
    for (const { id, x, y } of seen) {
      const hw = widths[id] / 2 + 5, hh = PILL_H / 2 + 3;
      const lb = [x - hw, y - hh, x + hw, y + hh];
      if (id === sel || (nt < titles && free(lb))) {
        tier[id] = 'lab';
        taken.push(lb);
        nt++;
        continue;
      }
      const cb = [x - 16, y - 16, x + 16, y + 16];
      if (hasCover[id] && nc < covers && free(cb)) { // only real covers: no blank disks
        tier[id] = 'cov';
        taken.push(cb);
        nc++;
        continue;
      }
      tier[id] = 'dot';
    }
    for (const id in pills) {
      const t = tier[id] || 'dot';
      const el = pills[id];
      if (el.dataset.tier !== t) el.dataset.tier = t;
    }
  }

  function fit() {
    const top = ins.t + 70;
    const b = bounds();
    const bw = b.x1 - b.x0, bh = b.y1 - b.y0;
    // The whole map where it fits at a useful size. A phone opens closer, on the selected song
    // (or the middle), in the part of the screen the song card leaves free; drag to move around.
    const s = Math.min((W - ins.l - ins.r - 24) / bw, (H - top - ins.b - 12) / bh);
    if (s >= 0.35) {
      view.s = s;
      view.x = ins.l + 12 + (W - ins.l - ins.r - 24 - bw * s) / 2 - b.x0 * s;
      view.y = top + (H - top - ins.b - 12 - bh * s) / 2 - b.y0 * s;
    } else {
      view.s = 0.45;
      const c = pos[sel] || { x: (b.x0 + b.x1) / 2, y: (b.y0 + b.y1) / 2 };
      view.x = W / 2 - c.x * view.s;
      view.y = top + (H - top) * 0.3 - c.y * view.s;
    }
    fitS = view.s;
    goal.on = false;
    apply();
  }

  // Glide the view so a song sits in the open part of the screen.
  function focus(id) {
    select(id);
    const c = pos[id];
    if (!c) return;
    const s = Math.max(view.s, W < 600 ? 0.9 : live ? 1.1 : view.s);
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
    nearSet = near;
    lodDirty = true;
    if (sel) loadVersions(sel).then(() => { if (sel === id) renderSheet(); }).catch(() => {});
    for (const id2 in pills) {
      const el = pills[id2];
      el.classList.toggle('sel', id2 === sel);
      el.classList.toggle('near', near.has(id2));
      el.classList.toggle('dim', !!sel && id2 !== sel && !near.has(id2));
    }
    applyEnglish();
    root.classList.toggle('has-sheet', !!sel);
    renderSheet();
  }

  function renderSheet() {
    if (!sel) {
      sheet.hidden = true;
      return;
    }
    const s = song(sel);
    const g = tint(s);
    const v = versionsOf(sel);
    // Map v2: a song between two genres names both. No release year: the era the model placed it
    // in, marked as a guess.
    const gname = s.between && s.between !== s.genre ? `${g.name} / ${genreOf(s.between).name}` : g.name;
    const when = s.year || (s.era ? `around ${s.era}` : null);
    const count = versionCount(sel);
    const max = W < 600 ? 2 : 4; // keep the card short
    const shown = v.slice(0, max);
    const mine = LINKS.filter((l) => l.kind === 'line' && (l.a === sel || l.b === sel));
    const mash = LINKS.filter((l) => l.kind === 'mashup' && (l.a === sel || l.b === sel)).length;
    const facts = [when, s.bpm ? `${s.bpm} BPM` : null].filter(Boolean).join(' · ');
    sheet.style.setProperty('--c', rgba(g.rgb));
    sheet.innerHTML = `
      <div class="hd">${coverHTML(sel, 'sc')}<div class="hdt">
        <div class="chip">${esc(gname)}${facts ? ` · ${esc(String(facts))}` : ''}</div>
        <h2>${esc(s.title)}</h2>
        <p class="artist">${avatarHTML(sel)}${esc(s.artist)}</p>
      </div></div>
      <p class="vcount">${s.owned ? `${count || 1} file${(count || 1) === 1 ? '' : 's'} in your library` : 'Not in your library'}${hiddenOnMap(s) ? ' · <b>English</b>, hidden on the map' : ''}</p>
      ${shown.length ? `<ul class="versions">${shown.map((x) => `<li><span class="k">${esc(x.kind)}</span><span class="n">${esc(x.name)}</span>${x.by ? `<span class="by">${esc(x.by)}</span>` : ''}</li>`).join('')}</ul>` : ''}
      ${count > shown.length && shown.length ? `<p class="more">${count - shown.length} more on the song page</p>` : ''}
      <div class="lines">
        <div class="lines-hd"><span>Your lines${mash ? ` · ${mash} from mashups` : ''}</span><button class="draw-btn">Draw a line</button></div>
        ${mine.map((l) => {
          const other = song(l.a === sel ? l.b : l.a);
          return `<div class="line-row"><span>${l.a === sel ? 'Into' : 'From'} <b>${esc(other ? other.title : '?')}</b></span><button data-del="${esc(l.id)}" aria-label="Delete this line">×</button></div>`;
        }).join('')}
      </div>
      <div class="btns"><button class="song-btn">Song page</button><button class="play-btn">Play from here</button></div>`;
    sheet.querySelector('.play-btn').onclick = () => onPlay(sel);
    sheet.querySelector('.song-btn').onclick = () => onOpenSong(sel);
    sheet.querySelector('.draw-btn').onclick = () => startLine(sel);
    sheet.querySelectorAll('[data-del]').forEach((b) => {
      b.onclick = async () => {
        const id = isNaN(+b.dataset.del) ? b.dataset.del : +b.dataset.del;
        try {
          await deleteLink(id);
          toast('Line deleted');
        } catch { toast('Could not delete that line. Is the library server running?'); }
        refreshCount();
        select(sel);
      };
    });
    sheet.hidden = false;
  }

  // Drawing a line: from the selected song, he taps the song it goes into.
  let linking = null;
  const banner = document.createElement('div');
  banner.className = 'link-banner';
  banner.hidden = true;
  root.append(banner);
  banner.addEventListener('click', (e) => { if (e.target.closest('button')) endLine(); });
  function startLine(from) {
    linking = from;
    banner.innerHTML = `<span>Tap the song <b>${esc(song(from).title)}</b> goes into</span><button>Cancel</button>`;
    banner.hidden = false;
    root.classList.add('linking');
    sheet.hidden = true;
  }
  function endLine() {
    linking = null;
    banner.hidden = true;
    root.classList.remove('linking');
    if (sel) sheet.hidden = false;
  }
  async function finishLine(to) {
    const from = linking;
    endLine();
    if (!to || to === from) return;
    try {
      await addLink(from, to);
      toast(`Line saved: ${song(from).title} into ${song(to).title}`);
    } catch { toast('Could not save that line. Is the library server running?'); }
    refreshCount();
    select(from);
  }

  // ---------- touch: drag a pill, pan the map, pinch to zoom ----------
  const ptrs = new Map();
  let drag = null;
  let pinch = null;
  const two = () => [...ptrs.values()];

  root.addEventListener('pointerdown', (e) => {
    if (e.target.closest('#sheet, .topbar, .map-controls')) return;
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
      const s = clamp(MIN_S, (pinch.s * Math.hypot(a.x - b.x, a.y - b.y)) / pinch.d, 2.5);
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
      if (drag.dist < 6 && linking) { if (drag.id) finishLine(drag.id); }
      else if (drag.dist < 6) select(drag.id === sel ? sel : drag.id);
      else if (drag.id) { save(drag.id); lodDirty = true; }
    }
    drag = null;
  };
  root.addEventListener('pointerup', end);
  root.addEventListener('pointercancel', end);

  root.addEventListener('wheel', (e) => {
    e.preventDefault();
    goal.on = false;
    if (e.ctrlKey) {
      const s = clamp(MIN_S, view.s * Math.exp(-e.deltaY * 0.01), 2.5);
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

  // The reggaeton river: a band around the wheel from old school to new school, its color
  // shifting along the way. Slices, so the hue can change; a faint edge around the whole band.
  const RIVER_SLICES = 48;
  const riverColors = {};
  function drawRiver(ctx, b) {
    const R = b.river, c = toScreen({ x: b.cx, y: b.cy });
    const r0 = (b.r - b.w) * view.s, r1 = (b.r + b.w) * view.s;
    const span = R.a_old - R.a_new;
    const cols = riverColors[R.a_old] || (riverColors[R.a_old] = Array.from({ length: RIVER_SLICES },
      (_, k) => oklch(0.77, 0.17, riverHue(R, 1 - (k + 0.5) / RIVER_SLICES))));
    for (let k = 0; k < RIVER_SLICES; k++) {
      const a = R.a_new + (span * k) / RIVER_SLICES, a2 = R.a_new + (span * (k + 1.04)) / RIVER_SLICES;
      const band = ctx.createRadialGradient(c.x, c.y, r0, c.x, c.y, r1);
      band.addColorStop(0, rgba(cols[k], 0.03));
      band.addColorStop(0.5, rgba(cols[k], 0.13));
      band.addColorStop(1, rgba(cols[k], 0.03));
      ctx.fillStyle = band;
      ctx.beginPath();
      ctx.arc(c.x, c.y, r1, a, a2);
      ctx.arc(c.x, c.y, r0, a2, a, true);
      ctx.closePath();
      ctx.fill();
    }
    ctx.strokeStyle = 'rgba(235, 235, 245, 0.09)';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.arc(c.x, c.y, r1, R.a_new, R.a_old);
    ctx.arc(c.x, c.y, r0, R.a_old, R.a_new, true);
    ctx.closePath();
    ctx.stroke();
  }

  function draw(ctx, dt) {
    if (goal.on) {
      view.x = approach(view.x, goal.x, dt, 7);
      view.y = approach(view.y, goal.y, dt, 7);
      view.s = approach(view.s, goal.s, dt, 7);
      if (Math.abs(view.x - goal.x) + Math.abs(view.y - goal.y) < 0.5) goal.on = false;
      apply();
    }
    // Who gets a name is worked out again a few times a second while the view moves, and once
    // more when it stops.
    if (lodDirty && performance.now() - lodAt > 120) lod();

    for (const g of GENRES) {
      const b = bubbles[g.id];
      if (!b || hiddenGenre(g)) continue;
      if (b.river) {
        drawRiver(ctx, b);
        continue;
      }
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
      if (!sa || !sb || !pos[l.a] || !pos[l.b]) continue;
      if ((l.a !== sel && hiddenOnMap(sa)) || (l.b !== sel && hiddenOnMap(sb))) continue;
      const A = toScreen(pos[l.a]), B = toScreen(pos[l.b]);
      const on = sel && (l.a === sel || l.b === sel);
      const his = l.kind === 'line' || l.kind === 'recipe';
      // His own lines stand out; with hundreds of mashup lines, those stay faint until selected.
      const alpha = sel ? (on ? 0.95 : 0.05) : his ? 0.75 : live ? 0.13 : 0.4;
      // A gentle arc: control point off to one side of the midpoint.
      const mx = (A.x + B.x) / 2, my = (A.y + B.y) / 2;
      const dx = B.x - A.x, dy = B.y - A.y;
      const C = { x: mx - dy * 0.18, y: my + dx * 0.18 };
      const ga = tint(sa).rgb, gb = tint(sb).rgb;
      const gr = ctx.createLinearGradient(A.x, A.y, B.x, B.y);
      gr.addColorStop(0, rgba(ga, alpha));
      gr.addColorStop(1, rgba(gb, alpha));
      ctx.strokeStyle = gr;
      ctx.lineWidth = on ? 2.6 : his ? 2 : 1.3;
      ctx.setLineDash(sa.owned && sb.owned ? [] : [5, 6]);
      ctx.beginPath();
      ctx.moveTo(A.x, A.y);
      ctx.quadraticCurveTo(C.x, C.y, B.x, B.y);
      ctx.stroke();
      ctx.setLineDash([]);

      const mid = { x: (A.x + 2 * C.x + B.x) / 4, y: (A.y + 2 * C.y + B.y) / 4 };
      if (l.kind === 'line') {
        // One way: a small arrowhead where it lands.
        const t = 0.82, u = 1 - t;
        const px = u * u * A.x + 2 * u * t * C.x + t * t * B.x, py = u * u * A.y + 2 * u * t * C.y + t * t * B.y;
        const ang = Math.atan2(B.y - py, B.x - px), r = on ? 8 : 6;
        ctx.fillStyle = rgba(gb, Math.min(1, alpha + 0.1));
        ctx.beginPath();
        ctx.moveTo(px + Math.cos(ang) * r, py + Math.sin(ang) * r);
        ctx.lineTo(px + Math.cos(ang + 2.5) * r, py + Math.sin(ang + 2.5) * r);
        ctx.lineTo(px + Math.cos(ang - 2.5) * r, py + Math.sin(ang - 2.5) * r);
        ctx.fill();
      } else if (l.kind === 'mashup' && (on || !live)) {
        dot(ctx, mid.x, mid.y, (on ? 5 : 3.6) * Math.max(0.8, view.s), [7, 7, 11], Math.min(1, alpha * 1.6));
        dot(ctx, mid.x, mid.y, (on ? 3.4 : 2.4) * Math.max(0.8, view.s), [255, 255, 255], alpha);
      } else if (on && l.steps && l.steps.length) {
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
