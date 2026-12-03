// Album covers and artist photos. apps/web/fetch_art.py saves them in data/art/ (never committed)
// and serve.py serves them at art/. Without them every cover falls back to a genre-colored tile.
import { song } from './data.js';
import { esc } from './core.js';

const ART = { songs: {} };

export async function loadArt() {
  try {
    const r = await fetch('art/index.json', { cache: 'no-store' });
    if (r.ok) ART.songs = (await r.json()).songs || {};
  } catch { /* no art yet: tiles */ }
}

export const artOf = (id) => ART.songs[id] || {};
const url = (file) => (file ? `art/${encodeURIComponent(file)}` : null);
export const coverUrl = (id) => url(artOf(id).cover);
export const artistUrl = (id) => url(artOf(id).artistPic);

// A square cover; `cls` sets its size in CSS.
export function coverHTML(id, cls = 'cv') {
  const u = coverUrl(id);
  return u
    ? `<div class="${cls}" style="background-image:url('${u}')"></div>`
    : `<div class="${cls} none">${esc(song(id).title.slice(0, 1))}</div>`;
}

// ---------- mashup covers: both songs in one tile ----------
// Bottom left is the first song, top right the second. Three seams to compare, switchable in the
// sketch: a hard wavy line, a straight diagonal, or a soft fade.
export const BLENDS = ['wave', 'split', 'fade'];
const BLEND_KEY = 'djmap.sketch.blend';

// The wavy seam runs from the top-left corner to the bottom-right one, 1.5 waves long.
const WAVE = Array.from({ length: 41 }, (_, i) => {
  const t = i / 40;
  const d = 8 * Math.sin(2 * Math.PI * 1.5 * t) * Math.sqrt(Math.sin(Math.PI * t));
  return `${(100 * t + d * 0.7071).toFixed(2)} ${(100 * t - d * 0.7071).toFixed(2)}`;
}).join(' L ');
const waveMask = `<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100' preserveAspectRatio='none'><path d='M ${WAVE} L 100 0 Z' fill='black'/></svg>`;
document.documentElement.style.setProperty('--wave-mask', `url("data:image/svg+xml,${encodeURIComponent(waveMask)}")`);

export function blendStyle() {
  try {
    const s = localStorage.getItem(BLEND_KEY);
    if (BLENDS.includes(s)) return s;
  } catch { /* default */ }
  return 'wave';
}
export function setBlend(s) {
  document.body.dataset.blend = s;
  try { localStorage.setItem(BLEND_KEY, s); } catch { /* this visit only */ }
}
document.body.dataset.blend = blendStyle();

export function blendHTML(a, b, cls = 'cv') {
  const layer = (id, k) => {
    const u = coverUrl(id);
    return u
      ? `<div class="bl ${k}" style="background-image:url('${u}')"></div>`
      : `<div class="bl ${k} none">${esc(song(id).title.slice(0, 1))}</div>`;
  };
  return `<div class="${cls} blend">${layer(a, 'bl-a')}${layer(b, 'bl-b')}<svg class="seam" viewBox="0 0 100 100" preserveAspectRatio="none"><path class="s-wave" d="M ${WAVE}"/><path class="s-split" d="M 0 0 L 100 100"/></svg></div>`;
}

// A small round artist photo, or nothing.
export function avatarHTML(id, cls = 'av') {
  const u = artistUrl(id);
  return u ? `<span class="${cls}" style="background-image:url('${u}')"></span>` : '';
}
