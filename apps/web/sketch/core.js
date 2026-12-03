// Shared pieces: genre colors on one spectrum, the beat clock, curves and glow drawing.
import { GENRES, LIB } from './data.js';

// ---------- color: OKLCH to sRGB, chroma pulled in until it fits the screen's gamut ----------
function oklabToLinear(L, a, b) {
  const l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3;
  const m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3;
  const s = (L - 0.0894841775 * a - 1.291485548 * b) ** 3;
  return [
    4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
    -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
    -0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s,
  ];
}
const encode = (x) => {
  x = Math.min(1, Math.max(0, x));
  return Math.round(255 * (x <= 0.0031308 ? 12.92 * x : 1.055 * x ** (1 / 2.4) - 0.055));
};
export function oklch(L, C, hue) {
  const h = (hue * Math.PI) / 180;
  for (let c = C, i = 0; i < 40; i++, c *= 0.95) {
    const lin = oklabToLinear(L, c * Math.cos(h), c * Math.sin(h));
    if (lin.every((v) => v >= -0.001 && v <= 1.001)) return lin.map(encode);
  }
  return oklabToLinear(L, 0, 0).map(encode);
}
export const rgba = (c, a = 1) => `rgba(${c[0]},${c[1]},${c[2]},${a})`;
export const mix = (a, b, t) => [0, 1, 2].map((i) => Math.round(a[i] + (b[i] - a[i]) * t));

// One palette per hue: lines, dots and glow; tinted titles; pill fill on the dark map.
const palette = (hue) => ({ rgb: oklch(0.77, 0.17, hue), soft: oklch(0.9, 0.07, hue), fill: oklch(0.3, 0.07, hue) });
const GREY = { name: 'No genre', hue: 0, rgb: oklch(0.77, 0, 0), soft: oklch(0.9, 0, 0), fill: oklch(0.3, 0, 0) };

export const GENRE = {};
// Built again once the library has loaded, since live genres come from the server.
export function paintGenres() {
  for (const k of Object.keys(GENRE)) delete GENRE[k];
  for (const g of GENRES) GENRE[g.id] = Object.assign(g, palette(g.hue));
}
paintGenres();

// Map v2's reggaeton is a river from old school to new school, its color shifting with the
// song's era along the way.
const lerp = (x, xs, ys) => {
  if (x <= xs[0]) return ys[0];
  for (let i = 1; i < xs.length; i++) {
    if (x <= xs[i]) return ys[i - 1] + ((ys[i] - ys[i - 1]) * (x - xs[i - 1])) / (xs[i] - xs[i - 1]);
  }
  return ys[ys.length - 1];
};
export function riverAt(b, era) {
  const tl = b.timeline;
  return era && tl && tl.year && tl.year.length ? lerp(era, tl.year, tl.t) : 0.5;
}
export function riverHue(b, t) {
  const old = b.old_hue < b.new_hue ? b.old_hue + 360 : b.old_hue;
  return (old + (b.new_hue - old) * t) % 360;
}
const tints = new Map();
// A song's colors: its genre's, or on the river, the river's at the song's era.
export function tint(s) {
  const g = (s && GENRE[s.genre]) || GREY;
  const b = LIB.map && LIB.map.bubbles && LIB.map.bubbles[s && s.genre];
  if (!b || b.kind !== 'river' || b.old_hue == null) return g;
  const hue = Math.round(riverHue(b, riverAt(b, s.era)));
  if (!tints.has(hue)) tints.set(hue, { ...palette(hue), name: g.name, hue, id: g.id });
  return tints.get(hue);
}
export const genreOf = (id) => GENRE[id] || GREY;

// ---------- the beat clock: fixed tempo in the sketch, tap to line it up with real music ----------
export const beat = {
  bpm: 105,
  t0: performance.now(),
  taps: [],
  tapped: false,
  phase(now) {
    return ((now - this.t0) / 60000) * this.bpm;
  },
  setBpm(bpm, now) {
    const p = this.phase(now);
    this.bpm = bpm;
    this.t0 = now - (p * 60000) / bpm;
    this.tapped = false;
    this.taps = [];
  },
  // First tap of a run is beat 1; three or more taps also set the tempo.
  tap(now) {
    const T = this.taps;
    if (T.length && now - T[T.length - 1] > 2000) T.length = 0;
    T.push(now);
    if (T.length > 8) T.shift();
    if (T.length >= 3) {
      const gaps = T.slice(1).map((t, i) => t - T[i]).sort((x, y) => x - y);
      const med = gaps[Math.floor(gaps.length / 2)];
      this.bpm = Math.min(200, Math.max(60, 60000 / med));
    }
    const k = (T.length - 1) % 4;
    this.t0 = now - (k * 60000) / this.bpm;
    this.tapped = true;
  },
};

// Smoothly move a value toward its target, frame-rate independent.
export const approach = (cur, target, dt, rate = 10) => cur + (target - cur) * (1 - Math.exp(-dt * rate));
export const clamp = (lo, v, hi) => Math.min(hi, Math.max(lo, v));
export const easeOut = (t) => 1 - (1 - t) ** 3;

// ---------- curves ----------
export function cubic(p0, p1, p2, p3, n = 40) {
  const pts = [];
  const cum = [0];
  for (let i = 0; i <= n; i++) {
    const t = i / n, u = 1 - t;
    const a = u * u * u, b = 3 * u * u * t, c = 3 * u * t * t, d = t * t * t;
    pts.push({ x: a * p0.x + b * p1.x + c * p2.x + d * p3.x, y: a * p0.y + b * p1.y + c * p2.y + d * p3.y });
    if (i) cum.push(cum[i - 1] + Math.hypot(pts[i].x - pts[i - 1].x, pts[i].y - pts[i - 1].y));
  }
  return { pts, cum, len: cum[n] };
}

export function pointAt(c, f) {
  const s = clamp(0, f, 1) * c.len;
  let lo = 0, hi = c.cum.length - 1;
  while (hi - lo > 1) {
    const mid = (lo + hi) >> 1;
    if (c.cum[mid] < s) lo = mid; else hi = mid;
  }
  const seg = c.cum[hi] - c.cum[lo] || 1;
  const t = (s - c.cum[lo]) / seg;
  return { x: c.pts[lo].x + (c.pts[hi].x - c.pts[lo].x) * t, y: c.pts[lo].y + (c.pts[hi].y - c.pts[lo].y) * t };
}

// Stroke the part of a curve between two fractions of its length.
export function strokeRange(ctx, c, from, to) {
  if (to <= from) return;
  const a = pointAt(c, from);
  ctx.beginPath();
  ctx.moveTo(a.x, a.y);
  for (let i = 1; i < c.pts.length; i++) {
    const f = c.cum[i] / c.len;
    if (f <= from) continue;
    if (f >= to) break;
    ctx.lineTo(c.pts[i].x, c.pts[i].y);
  }
  const b = pointAt(c, to);
  ctx.lineTo(b.x, b.y);
  ctx.stroke();
}

// A comet of light riding a curve: head at `head`, fading tail behind it.
export function comet(ctx, c, head, tail, colA, colB, k, w) {
  const from = Math.max(0, head - tail);
  const N = 16;
  ctx.lineCap = 'round';
  let prev = pointAt(c, from);
  for (let i = 1; i <= N; i++) {
    const f = from + ((head - from) * i) / N;
    const p = pointAt(c, f);
    const q = i / N;
    ctx.strokeStyle = rgba(mix(colA, colB, f), k * q * q);
    ctx.lineWidth = w * (0.35 + 0.65 * q);
    ctx.beginPath();
    ctx.moveTo(prev.x, prev.y);
    ctx.lineTo(p.x, p.y);
    ctx.stroke();
    prev = p;
  }
  const col = mix(colA, colB, head);
  const R = w * 3.4;
  const g = ctx.createRadialGradient(prev.x, prev.y, 0, prev.x, prev.y, R);
  g.addColorStop(0, rgba([255, 255, 255], 0.95 * k));
  g.addColorStop(0.28, rgba(col, 0.75 * k));
  g.addColorStop(1, rgba(col, 0));
  ctx.fillStyle = g;
  ctx.beginPath();
  ctx.arc(prev.x, prev.y, R, 0, Math.PI * 2);
  ctx.fill();
}

export function dot(ctx, x, y, r, col, a = 1) {
  ctx.fillStyle = rgba(col, a);
  ctx.beginPath();
  ctx.arc(x, y, r, 0, Math.PI * 2);
  ctx.fill();
}

export const esc = (s) => String(s).replace(/[&<>"']/g, (ch) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[ch]);
