// Play mode: the playing song sits on a horizontal line. Played songs trail off to the left on
// the same line. To the right the line splits into one lane per song that can come next; each
// title sits on its own lane, artist and BPM under it. On every beat a wave leaves the playing
// song and travels down the line and into the lanes.
import { SONGS, LIB, START, song, linksFrom, versionCount, loadVersions } from './data.js';
import { tint, rgba, beat, approach, clamp, esc } from './core.js';
import { coverHTML, avatarHTML, blendHTML, setBlend } from './art.js';
import { detailHTML } from './detail.js';
import { createCloud } from './cloud.js';
import { playLog } from './log.js';

const smooth = (a, b, x) => {
  const t = clamp(0, (x - a) / (b - a), 1);
  return t * t * (3 - 2 * t);
};

export function createPlay({ root, onOpenSong }) {
  const stage = root.querySelector('#stage');
  // view: 'lanes' (a few options as lanes) or 'cloud' (many songs around the line).
  // shortlist: songs he picked in the cloud and compares as lanes.
  const state = { ...liveStart(), options: [], sel: null, view: 'lanes', shortlist: null };

  // Live: tonight's real plays (the last 12 hours) set the trail and the song playing; with none,
  // it starts on Me Rehúso, or the first song, with an empty trail. Sample: the sample set.
  function liveStart() {
    if (LIB.mode !== 'live') return { trail: [...START.trail], now: START.now };
    const tonight = playLog.recent().filter((e) => Date.now() - e.at < 12 * 3600e3 && song(e.to));
    if (tonight.length) {
      const ids = tonight.map((e) => e.to);
      return { trail: ids.slice(0, -1).filter((id) => id !== ids[ids.length - 1]).slice(-3), now: ids[ids.length - 1] };
    }
    return { trail: [], now: song('me-rehuso--danny-ocean') ? 'me-rehuso--danny-ocean' : SONGS[0].id };
  }
  const nodes = new Map();
  let W = 0, H = 0, ins = { t: 0, r: 0, b: 0, l: 0 };
  let narrow = false, base = 54, first = true, lastBeat = -1;
  // Focus: one next song picked to look at closely. Only "It's playing" moves the set on.
  let focus = false;
  // Where the line runs and where it splits; animated so a new layout glides into place.
  const geo = { lineY: 0, nowX: 0, splitX: 0, laneX: 0, right: 0, trunkEnd: 0 };
  const goal = { ...geo };

  const box = (cls, html) => {
    const el = document.createElement('div');
    el.className = cls;
    el.innerHTML = html;
    stage.append(el);
    return { el, x: 0, y: 0, a: 0, tx: 0, ty: 0, ta: 0, key: '' };
  };
  const steps = box('steps', '');
  const beats = box('beats', '<div class="row"><i></i><i></i><i></i><i></i></div><span>tap on the 1</span>');
  const beatDots = [...beats.el.querySelectorAll('i')];

  const controls = document.createElement('div');
  controls.className = 'pv-controls';
  controls.innerHTML = `<div class="pv-short" hidden></div><div class="pv-switch"><button data-view="lanes">Lanes</button><button data-view="cloud">Cloud</button></div>`;
  root.append(controls);
  const shortChip = controls.querySelector('.pv-short');
  controls.addEventListener('click', (e) => {
    const v = e.target.closest('[data-view]');
    if (v) setView(v.dataset.view);
    if (e.target.closest('[data-act=all]')) {
      state.shortlist = null;
      computeOptions();
      place();
    }
  });
  const cloud = createCloud({
    stage,
    controls,
    onAdvance: (id, link) => advance({ id, link }),
    onCompare: (list) => {
      state.shortlist = list;
      setView('lanes');
    },
  });
  controls.querySelector('[data-view="lanes"]').classList.add('on');
  function setView(v) {
    state.view = v;
    focus = false;
    controls.querySelectorAll('[data-view]').forEach((b) => b.classList.toggle('on', b.dataset.view === v));
    computeOptions();
    place();
  }
  steps.el.addEventListener('click', (e) => {
    const t = e.target.closest('[data-act], [data-blend]');
    const sel = state.options.find((o) => o.key === state.sel);
    if (!t) {
      if (!focus) { focus = true; place(); } // the short steps open the full view
      return;
    }
    if (t.dataset.blend) {
      setBlend(t.dataset.blend);
      steps.el.querySelectorAll('[data-blend]').forEach((b) => b.classList.toggle('on', b === t));
    } else if (t.dataset.act === 'back') {
      focus = false;
      place();
    } else if (t.dataset.act === 'play' && sel) {
      advance(sel);
    }
  });
  beats.el.addEventListener('pointerdown', (e) => {
    e.stopPropagation();
    beat.tap(performance.now());
    refreshMeta();
  });

  beat.setBpm(song(state.now).bpm || 100, performance.now());
  playLog.seedIfEmpty([...state.trail, state.now]);

  // ---------- what can come next ----------
  function computeOptions() {
    const played = new Set([...state.trail, state.now]);
    const list = [];
    if (state.shortlist) {
      for (const x of state.shortlist) list.push({ id: x.id, link: x.link || { kind: 'none' } });
    } else {
      list.push(...linksFrom(state.now)); // his lines one way, mashups both ways
    }
    for (const o of list) {
      o.played = played.has(o.id);
      o.key = o.played ? `again:${o.id}` : o.id;
    }
    // Lines he drew first, then mashups he owns, songs already played last.
    const rank = (o) => (o.played ? 2 : o.link.kind === 'mashup' ? 1 : 0);
    if (!state.shortlist) list.sort((p, q) => rank(p) - rank(q));
    state.options = list.slice(0, 8);
    const pick = state.options.find((o) => !o.played) || state.options[0];
    state.sel = pick ? pick.key : null;
  }

  // ---------- one element per song on screen, moved by springs ----------
  function nodeFor(key, id) {
    let r = nodes.get(key);
    if (r) {
      r.dead = false;
      return r;
    }
    const s = song(id);
    const g = tint(s);
    const el = document.createElement('div');
    el.className = 'node';
    el.innerHTML = `<div class="row">${coverHTML(id)}<div class="t">${esc(s.title)}</div></div><div class="sub"></div>`;
    el.style.setProperty('--c', rgba(g.rgb));
    el.style.setProperty('--soft', rgba(g.soft));
    el.addEventListener('click', () => onTap(key));
    stage.append(el);
    r = {
      key, id, el, sub: el.children[1],
      x: geo.splitX, y: geo.lineY, s: 0.2, a: 0, tx: 0, ty: 0, ts: 0.2, ta: 0,
      w: 0, h: 0, gap: 0.42, grow: 0, delay: 0, role: null, opt: null,
    };
    nodes.set(key, r);
    return r;
  }

  const setCover = (r, key, html) => {
    if (r.coverKey === key) return;
    r.coverKey = key;
    r.el.querySelector('.cv').outerHTML = html;
  };
  const ownCover = (r) => setCover(r, 'own', coverHTML(r.id));

  const setRole = (r, role, extra = '') => {
    r.role = role;
    r.gap = role === 'now' || role === 'trail' ? 0.22 : 0.42; // title-to-line gap, in units of base
    r.el.className = `node ${role}${extra}`;
  };
  const measure = (r, maxw) => {
    r.el.style.setProperty('--maxw', `${maxw}px`);
    r.w = r.el.offsetWidth;
    r.h = r.el.offsetHeight;
  };
  // The y of the line a node's title sits on.
  const lineOf = (r, y = r.y, s = r.s) => y + (r.h + base * r.gap) * s;

  function nowMeta() {
    const s = song(state.now);
    const v = versionCount(state.now) || 1;
    const bpm = s.bpm || beat.tapped ? `${Math.round(beat.bpm)} BPM${beat.tapped ? ' tapped' : ''}` : 'BPM unknown';
    return `${avatarHTML(state.now)}<span class="a">${esc(s.artist)}</span> · ${bpm} · ${v} file${v === 1 ? '' : 's'}`;
  }
  function refreshMeta() {
    const r = nodes.get(state.now);
    if (r) r.sub.innerHTML = nowMeta();
  }

  function fillSteps(o, refresh = false) {
    const key = `${focus ? 'F' : 'S'}:${state.now}:${o.key}`;
    if (steps.key === key) return;
    steps.key = key;
    steps.el.classList.toggle('detail', focus);
    steps.el.style.setProperty('--c', rgba(tint(song(o.id)).rgb));
    const l = o.link;
    const body = l.kind === 'recipe'
      ? `<ol>${l.steps.map((s) => `<li>${esc(s)}</li>`).join('')}</ol>`
      : `<p class="mash"><b>Mashup</b>${l.by && l.by !== 'unknown' ? ` by ${esc(l.by)}` : ''}${l.note ? ` · ${esc(l.note)}` : ''}. Play the file.</p>`;
    steps.el.innerHTML = focus
      ? detailHTML(state.now, o)
      : `${body}<p class="hint">Tap for how to mix in, mashups and alternatives</p>`;
    // Live: the files are fetched once per song; redraw the detail when they arrive.
    if (focus && LIB.mode === 'live' && !refresh) {
      Promise.all([loadVersions(o.id), loadVersions(state.now)]).then(() => {
        if (steps.key === key) {
          steps.key = '';
          fillSteps(o, true);
        }
      }).catch(() => {});
    }
    if (refresh) return; // same song, more detail: no fade, keep the scroll
    steps.el.scrollTop = 0;
    steps.a = 0;
    steps.jump = true;
  }

  // ---------- layout ----------
  function place() {
    if (!W) return;
    const live = new Set();
    const nowR = nodeFor(state.now, state.now);
    live.add(state.now);
    setRole(nowR, 'now');
    ownCover(nowR);
    nowR.sub.innerHTML = nowMeta();
    beats.el.style.setProperty('--c', rgba(tint(song(state.now)).rgb));

    const trail = state.trail.slice(-3).reverse().map((id, k) => {
      const r = nodeFor(id, id);
      setRole(r, 'trail');
      ownCover(r);
      r.k = k;
      live.add(id);
      return r;
    });

    const opts = state.options.map((o, i) => {
      const r = nodeFor(o.key, o.id);
      setRole(r, o.key === state.sel ? 'sel' : 'opt', o.played ? ' played' : '');
      if (r.opt !== o && r.grow < 0.01) r.delay = 0.05 * i + (first ? 0.35 : 0.15);
      r.opt = o;
      if (o.link.kind === 'mashup') setCover(r, `blend:${state.now}`, blendHTML(state.now, o.id));
      else ownCover(r);
      const s = song(o.id);
      r.sub.innerHTML = `<span class="a">${esc(s.artist)}</span> · ${o.played ? 'Played' : s.bpm ? `${s.bpm} BPM` : 'BPM unknown'}`;
      live.add(o.key);
      return r;
    });
    const selR = opts.find((r) => r.role === 'sel');
    if (selR && focus) fillSteps(selR.opt); // how to mix in shows only once he taps into a song
    steps.ta = selR && focus ? 1 : 0;
    shortChip.hidden = !state.shortlist || state.view !== 'lanes';
    shortChip.innerHTML = `Shortlist of ${state.shortlist ? state.shortlist.length : 0}<button data-act="all">Show all</button>`;
    beats.ta = 1;

    if (!narrow) {
      const L = ins.l + 28, R = W - ins.r - 28;
      const T = ins.t + 80, B = H - ins.b - 24;
      const span = R - L;
      goal.lineY = T + (B - T) * (focus ? 0.2 : 0.46); // focus lifts the line to make room for the detail
      goal.nowX = L + span * 0.15;
      goal.right = W - ins.r - 6;

      measure(nowR, span * 0.36);
      nowR.ts = 1;
      nowR.ta = 1;
      nowR.tx = goal.nowX;
      nowR.ty = goal.lineY - (nowR.h + base * nowR.gap);
      goal.splitX = clamp(L + span * 0.42, goal.nowX + nowR.w + 30, L + span * 0.6);
      goal.laneX = goal.splitX + span * 0.09;
      goal.trunkEnd = state.view === 'cloud' ? goal.right : goal.splitX;

      let edge = goal.nowX - 34;
      trail.forEach((r) => {
        measure(r, 4000);
        r.ts = 0.34;
        r.tx = edge - r.w * r.ts;
        r.ty = goal.lineY - (r.h + base * r.gap) * r.ts;
        r.ta = [0.62, 0.34, 0.16][r.k];
        edge = r.tx - 30;
      });

      beats.tx = goal.nowX;
      beats.ty = nowR.ty + nowR.h + nowR.sub.offsetHeight + 6;
      stackLanes(opts, goal.laneX + 4, goal.right - goal.laneX - 24, T, B, true);
    } else {
      const L = ins.l + 30, R = W - ins.r - 18;
      const T = ins.t + 80, B = H - ins.b - 20;
      let y = T;
      [...trail].reverse().forEach((r) => {
        measure(r, (R - L) / 0.4);
        r.ts = 0.4;
        r.tx = L;
        r.ty = r.k > 1 ? T - 30 : y;
        r.ta = r.k === 0 ? 0.6 : r.k === 1 ? 0.32 : 0;
        if (r.k <= 1) y += r.h * r.ts + 4;
      });
      if (trail.length) y += 8;

      measure(nowR, R - L);
      nowR.ts = 1;
      nowR.ta = 1;
      nowR.tx = L;
      nowR.ty = y;
      goal.lineY = y + nowR.h + base * nowR.gap;
      goal.nowX = L;
      goal.splitX = ins.l + 12;
      goal.laneX = ins.l + 36;
      goal.right = W - ins.r - 6;
      goal.trunkEnd = goal.right;

      beats.tx = L;
      beats.ty = y + nowR.h + nowR.sub.offsetHeight + 4;
      stackLanes(opts, goal.laneX + 4, R - goal.laneX - 4, beats.ty + 52, B, false);
    }

    if (state.view === 'cloud') {
      for (const r of opts) {
        r.hidden = true;
        r.ta = 0;
      }
      steps.ta = 0;
      cloud.show({ nowId: state.now, played: new Set([...state.trail, state.now]), geo: goal, W, H, ins, narrow });
    } else if (cloud.isActive()) {
      cloud.hide();
    }

    for (const [key, r] of nodes) {
      if (!live.has(key)) {
        r.dead = true;
        r.ta = 0;
        r.ts = r.s * 0.85;
      }
    }

    if (first) {
      Object.assign(geo, goal);
      for (const r of nodes.values()) {
        r.x = r.tx;
        r.y = r.ty;
        r.s = r.ts;
      }
      for (const b of [steps, beats]) {
        b.x = b.tx;
        b.y = b.ty;
      }
      first = false;
    }
    if (steps.jump) {
      steps.x = steps.tx;
      steps.y = steps.ty;
      steps.jump = false;
    }
  }

  // Stack the lanes top to bottom: centered on the line when wide, under it when narrow.
  function stackLanes(opts, x, avail, top, bottom, center) {
    steps.el.style.maxWidth = `${avail}px`;
    const selR = opts.find((r) => r.role === 'sel');
    if (focus && selR) {
      for (const r of opts) {
        r.hidden = r !== selR;
        if (r.hidden) r.ta = 0;
      }
      selR.ts = 0.72;
      measure(selR, avail / selR.ts);
      selR.tx = x;
      selR.ty = center ? goal.lineY - (selR.h + base * selR.gap) * selR.ts : top;
      selR.ta = 1;
      steps.tx = x;
      steps.ty = selR.ty + (selR.h + selR.sub.offsetHeight) * selR.ts + base * 0.14;
      steps.el.style.maxHeight = `${Math.max(180, bottom - steps.ty)}px`;
      return;
    }
    for (const r of opts) r.hidden = false;
    steps.el.style.maxHeight = '';
    const gap = base * 0.3;
    for (const r of opts) {
      r.ts = r.role === 'sel' ? 0.6 : 0.46;
      measure(r, avail / r.ts);
      r.block = (r.h + r.sub.offsetHeight) * r.ts;
    }
    const total = opts.reduce((n, r) => n + r.block, 0) + gap * Math.max(0, opts.length - 1);
    let y = center ? clamp(top, goal.lineY - total / 2, Math.max(top, bottom - total)) : top;
    for (const r of opts) {
      r.tx = x;
      r.ty = y;
      r.ta = y + r.block > bottom + 6 ? 0 : r.opt.played ? 0.42 : 1;
      if (r.role === 'sel') {
        steps.tx = x;
        steps.ty = y + (r.h + r.sub.offsetHeight) * r.ts + base * 0.08;
      }
      y += r.block + gap;
    }
  }

  // ---------- taps ----------
  // One tap opens a song's focus view (or closes it); a double tap says it is playing now.
  // The single tap waits a moment so a double tap is never mistaken for two singles.
  let lastTap = { key: null, t: 0 };
  let tapTimer = 0;
  function onTap(key) {
    const r = nodes.get(key);
    if (!r || r.dead) return;
    if (r.role === 'now') {
      if (onOpenSong) onOpenSong(r.id); // the playing song's page: versions, stats, where it goes
      return;
    }
    if (r.role !== 'opt' && r.role !== 'sel') return;
    const t = performance.now();
    clearTimeout(tapTimer);
    if (lastTap.key === key && t - lastTap.t < 330) {
      lastTap = { key: null, t: 0 };
      advance(r.opt);
      return;
    }
    lastTap = { key, t };
    tapTimer = setTimeout(() => {
      if (!nodes.has(key)) return;
      if (r.role === 'sel' && focus) focus = false;
      else {
        state.sel = key;
        focus = true;
      }
      place();
    }, 240);
  }

  function advance(o) {
    focus = false;
    state.shortlist = null;
    cloud.clear();
    playLog.add(state.now, o.id);
    state.trail = state.trail.filter((t) => t !== o.id);
    state.trail.push(state.now);
    state.now = o.id;
    beat.setBpm(song(o.id).bpm || beat.bpm, performance.now());
    computeOptions();
    place();
  }

  // ---------- per frame ----------
  function update(dt) {
    for (const k in geo) geo[k] = approach(geo[k], goal[k], dt, 9);
    for (const [key, r] of nodes) {
      r.x = approach(r.x, r.tx, dt, 9);
      r.y = approach(r.y, r.ty, dt, 9);
      r.s = approach(r.s, r.ts, dt, 9);
      r.a = approach(r.a, r.ta, dt, r.ta > r.a ? 6 : 12);
      const lane = (r.role === 'opt' || r.role === 'sel') && !r.dead && !r.hidden;
      if (r.delay > 0 && lane) r.delay -= dt;
      else r.grow = approach(r.grow, lane ? 1 : 0, dt, lane ? 4 : 12);
      r.el.style.transform = `translate3d(${r.x}px,${r.y}px,0) scale(${r.s})`;
      r.el.style.opacity = r.a.toFixed(3);
      if (r.dead && r.a < 0.02) {
        r.el.remove();
        nodes.delete(key);
      }
    }
    for (const b of [steps, beats]) {
      b.x = approach(b.x, b.tx, dt, 9);
      b.y = approach(b.y, b.ty, dt, 9);
      b.a = approach(b.a, b.ta, dt, 6);
      b.el.style.transform = `translate3d(${b.x}px,${b.y}px,0)`;
      b.el.style.opacity = b.a.toFixed(3);
    }
  }

  // Displace a base path along its normal by the wave. `s` is distance along the line from the
  // left edge of the screen, shared by the trunk and every lane so the wave flows across the split.
  function wave(basePts, s0, waveAt, k) {
    const out = [];
    let s = s0;
    for (let i = 0; i < basePts.length; i++) {
      const p = basePts[i];
      if (i) s += Math.hypot(p.x - basePts[i - 1].x, p.y - basePts[i - 1].y);
      const a = basePts[Math.max(0, i - 1)], b = basePts[Math.min(basePts.length - 1, i + 1)];
      let nx = -(b.y - a.y), ny = b.x - a.x;
      const nl = Math.hypot(nx, ny) || 1;
      nx /= nl;
      ny /= nl;
      const o = waveAt(s) * k(s);
      out.push({ x: p.x + nx * o, y: p.y + ny * o, s });
    }
    return out;
  }

  function stroke(ctx, pts, n = pts.length) {
    if (n < 2) return;
    ctx.beginPath();
    ctx.moveTo(pts[0].x, pts[0].y);
    for (let i = 1; i < n; i++) ctx.lineTo(pts[i].x, pts[i].y);
    ctx.stroke();
  }
  function strokeAround(ctx, pts, s0, s1, n = pts.length) {
    let started = false;
    ctx.beginPath();
    for (let i = 0; i < n; i++) {
      const p = pts[i];
      if (p.s < s0 || p.s > s1) continue;
      if (!started) {
        ctx.moveTo(p.x, p.y);
        started = true;
      } else ctx.lineTo(p.x, p.y);
    }
    if (started) ctx.stroke();
  }
  const gradX = (ctx, x0, x1, stops) => {
    const g = ctx.createLinearGradient(x0, 0, x1, 0);
    for (const [x, c, a] of stops) g.addColorStop(clamp(0, (x - x0) / (x1 - x0 || 1), 1), rgba(c, a));
    return g;
  };

  function draw(ctx, dt, now) {
    update(dt);
    const p = beat.phase(now);
    const bi = Math.floor(p);
    const f = p - bi;
    const b4 = ((bi % 4) + 4) % 4;
    const down = b4 === 0;
    const env = Math.exp(-f * 6.5); // sharp on the beat, then decays
    const amp = down ? 1 : 0.62; // beat 1 hits harder
    if (bi !== lastBeat) {
      beatDots.forEach((d, i) => d.classList.toggle('on', i === b4));
      lastBeat = bi;
    }
    const gNow = tint(song(state.now)).rgb;
    const white = [235, 235, 245];

    // Glow of the playing song's color, breathing on the 1.
    const nowR = nodes.get(state.now);
    const gx = nowR ? nowR.x + nowR.w * nowR.s * 0.5 : geo.nowX;
    const R = Math.max(W, H) * 0.55;
    const bg = ctx.createRadialGradient(gx, geo.lineY, 0, gx, geo.lineY, R);
    bg.addColorStop(0, rgba(gNow, 0.09 + 0.05 * env * (down ? 1 : 0.3)));
    bg.addColorStop(1, rgba(gNow, 0));
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    // The wave: a gentle carrier always moving one wavelength per beat, plus a packet that leaves
    // the playing song on each beat and reaches the end of the lanes as the next beat lands.
    const lam = clamp(70, base * 1.6, 110);
    const sStart = geo.nowX + 10 - 30;
    const sEnd = geo.right + 10 + (narrow ? 60 : geo.laneX - geo.splitX);
    const sc = sStart + (sEnd - sStart) * (1 - (1 - f) ** 2);
    const sig = narrow ? 70 : 95;
    const A0 = 2, A1 = clamp(5, base * 0.14, 8.5) * amp; // peaks stay clear of the titles
    const waveAt = (s) => Math.sin(2 * Math.PI * (s / lam - p)) * (A0 + A1 * Math.exp(-(((s - sc) / sig) ** 2)));
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';

    // Trunk: from the left edge, under the played songs and the playing one, to the split.
    const trunkEnd = geo.trunkEnd;
    cloud.update(dt, now, env * amp);
    const tb = [];
    for (let x = -10; x <= trunkEnd; x += 3) tb.push({ x, y: geo.lineY });
    tb.push({ x: trunkEnd, y: geo.lineY });
    const kTrunk = (s) => smooth(sStart - 90, sStart + 30, s) * (narrow ? 1 - 0.5 * smooth(sStart + 200, geo.right, s) : 1);
    const trunk = wave(tb, 0, waveAt, kTrunk);
    const tStops = (a) => [[0, white, 0], [geo.nowX - 60, white, 0.22 * a], [geo.nowX + 10, gNow, a], [trunkEnd, gNow, narrow ? 0.35 * a : a]];
    ctx.globalCompositeOperation = 'lighter';
    ctx.strokeStyle = gradX(ctx, 0, trunkEnd, tStops(0.1 + 0.1 * env * amp));
    ctx.lineWidth = 10;
    stroke(ctx, trunk);
    ctx.strokeStyle = gradX(ctx, 0, trunkEnd, tStops(0.4 * amp));
    ctx.lineWidth = 12;
    strokeAround(ctx, trunk, sc - sig * 1.3, sc + sig * 1.3);
    ctx.globalCompositeOperation = 'source-over';
    ctx.strokeStyle = gradX(ctx, 0, trunkEnd, tStops(0.95));
    ctx.lineWidth = 2.6 + 0.8 * env * amp;
    stroke(ctx, trunk);

    // Lanes: one per song that can come next, splitting off the trunk.
    const sSplit = geo.splitX + 10;
    for (const r of nodes.values()) {
      if (r.role !== 'opt' && r.role !== 'sel') continue;
      if (r.grow < 0.01 || r.a < 0.01) continue;
      const og = tint(song(r.id)).rgb;
      const isSel = r.role === 'sel';
      const played = r.opt && r.opt.played;
      const laneY = lineOf(r);
      const P0 = { x: geo.splitX, y: geo.lineY };
      const P3 = { x: geo.laneX, y: laneY };
      let C1, C2;
      if (narrow) {
        C1 = { x: P0.x, y: P0.y + (P3.y - P0.y) * 0.8 };
        C2 = { x: P0.x + (P3.x - P0.x) * 0.2, y: P3.y };
      } else {
        const dx = P3.x - P0.x;
        C1 = { x: P0.x + dx * 0.55, y: P0.y };
        C2 = { x: P3.x - dx * 0.55, y: P3.y };
      }
      const lb = [];
      for (let i = 0; i <= 28; i++) {
        const t = i / 28, u = 1 - t;
        const a = u * u * u, b = 3 * u * u * t, c = 3 * u * t * t, d = t * t * t;
        lb.push({ x: a * P0.x + b * C1.x + c * C2.x + d * P3.x, y: a * P0.y + b * C1.y + c * C2.y + d * P3.y });
      }
      for (let x = geo.laneX + 4; x <= geo.right; x += 4) lb.push({ x, y: laneY });
      // Wide: starts with the trunk's own swing so the wave flows through the split without a jump.
      // Narrow: the drop down the left edge stays still and the wave starts where the lane levels out.
      const kLane = played ? 0 : isSel ? 0.9 : 0.5;
      let curveLen = 0;
      for (let i = 1; i <= 28; i++) curveLen += Math.hypot(lb[i].x - lb[i - 1].x, lb[i].y - lb[i - 1].y);
      const k0 = kTrunk(sSplit);
      const kAt = narrow
        ? (s) => kLane * smooth(sSplit + curveLen, sSplit + curveLen + 50, s)
        : (s) => k0 + (kLane - k0) * smooth(sSplit, sSplit + 70, s);
      const pts = wave(lb, sSplit, waveAt, (s) => kAt(s) * (1 - 0.6 * smooth(sSplit + 80, sEnd, s)));
      const n = Math.max(2, Math.ceil(pts.length * (1 - (1 - r.grow) ** 3)));
      const a = r.a * (played ? 0.3 : 1);
      const lStops = (al) => [[geo.splitX, gNow, al], [geo.laneX + 50, og, al], [geo.right, og, al * 0.3]];

      ctx.globalCompositeOperation = 'lighter';
      ctx.strokeStyle = gradX(ctx, geo.splitX, geo.right, lStops((0.07 + 0.1 * env * amp) * a * (isSel ? 1 : 0.6)));
      ctx.lineWidth = isSel ? 9 : 6;
      stroke(ctx, pts, n);
      if (!played) {
        ctx.strokeStyle = gradX(ctx, geo.splitX, geo.right, lStops(0.38 * amp * a * (isSel ? 1 : 0.55)));
        ctx.lineWidth = isSel ? 11 : 7;
        strokeAround(ctx, pts, sc - sig * 1.3, sc + sig * 1.3, n);
      }
      ctx.globalCompositeOperation = 'source-over';
      ctx.strokeStyle = gradX(ctx, geo.splitX, geo.right, lStops((isSel ? 0.95 : 0.5) * a));
      ctx.lineWidth = (isSel ? 2.6 : 1.5) + (played ? 0 : 0.6 * env * amp);
      stroke(ctx, pts, n);
    }

    if (state.view === 'cloud') {
      cloud.drawThreads(ctx, geo.lineY, gNow);
      return;
    }
    // Where the line splits.
    const sp = trunk.find((q) => q.x >= geo.splitX) || trunk[trunk.length - 1];
    ctx.fillStyle = rgba(gNow, 1);
    ctx.beginPath();
    ctx.arc(sp.x, sp.y, 3.5 + 1.5 * env * amp, 0, Math.PI * 2);
    ctx.fill();
  }

  computeOptions();

  return {
    layout(w, h, insets) {
      W = w;
      H = h;
      ins = insets;
      narrow = W < 700;
      base = narrow ? clamp(30, W * 0.088, 44) : clamp(40, Math.min(W, H) * 0.066, 64);
      stage.style.setProperty('--base', `${base}px`);
      stage.classList.toggle('narrow', narrow);
      stage.classList.toggle('wide', !narrow);
      place();
    },
    playFrom(id) {
      if (id === state.now) return;
      advance({ id });
    },
    nowId: () => state.now,
    playedIds: () => new Set([...state.trail, state.now]),
    draw,
  };
}
