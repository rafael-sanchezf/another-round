// Wires the three screens (map, play, song) to one canvas, one animation loop and one search bar.
import { SONGS, fold, versionsOf } from './data.js';
import { GENRE, rgba, approach, esc } from './core.js';
import { loadArt, coverHTML } from './art.js';
import { createMap } from './map.js';
import { createPlay } from './play.js';
import { createSong } from './song.js';

await loadArt(); // covers first, so every screen is built with them

const canvas = document.getElementById('fx');
const ctx = canvas.getContext('2d');
const probe = document.getElementById('probe');
let W = 0, H = 0, DPR = 1;

const start = location.hash.slice(1);
let mode = ['map', 'play', 'song'].includes(start) ? start : 'map';
const mix = { map: mode === 'map' ? 1 : 0, play: mode === 'play' ? 1 : 0 };

const openSong = (id) => setMode('song', id);
const play = createPlay({ root: document.getElementById('play'), onOpenSong: openSong });
const playFrom = (id) => {
  play.playFrom(id);
  setMode('play');
};
const map = createMap({ root: document.getElementById('map'), onPlay: playFrom, onOpenSong: openSong });
const songView = createSong({
  root: document.getElementById('song'),
  onPlay: playFrom,
  playedTonight: (id) => play.playedIds().has(id),
});

function setMode(m, songId) {
  mode = m;
  document.body.dataset.mode = m;
  document.querySelectorAll('#nav button').forEach((b) => b.classList.toggle('on', b.dataset.mode === m));
  if (m === 'map') map.select(play.nowId());
  if (m === 'song') songView.show(songId || songView.current() || play.nowId());
  history.replaceState(null, '', `#${m}`);
}
document.querySelectorAll('#nav button').forEach((b) => b.addEventListener('click', () => setMode(b.dataset.mode)));

// ---------- search: title or artist, accents ignored ----------
const input = document.querySelector('#search input');
const results = document.getElementById('results');
let hits = [];
let active = 0;

function renderResults() {
  const q = fold(input.value.trim());
  if (!q) {
    hits = [];
    results.hidden = true;
    return;
  }
  const played = play.playedIds();
  hits = SONGS.map((s) => {
    const t = fold(s.title), a = fold(s.artist);
    const score = t.startsWith(q) ? 0 : t.includes(q) ? 1 : a.includes(q) ? 2 : -1;
    return { s, score };
  })
    .filter((h) => h.score >= 0)
    .sort((x, y) => x.score - y.score || x.s.title.localeCompare(y.s.title))
    .slice(0, 7);
  active = Math.min(active, Math.max(0, hits.length - 1));
  results.innerHTML = hits.length
    ? hits.map(({ s }, i) => {
      const v = versionsOf(s.id).length || 1;
      const tag = played.has(s.id) ? '<b>played tonight</b>' : s.owned ? `${v} version${v === 1 ? '' : 's'}` : 'not in library';
      return `<div class="res${i === active ? ' on' : ''}" data-id="${s.id}" style="--c:${rgba(GENRE[s.genre].rgb)}">
        ${coverHTML(s.id, 'rc')}<div class="mid"><div class="tt">${esc(s.title)}</div><div class="ar">${esc(s.artist)}</div></div>
        <div class="rt">${s.bpm} BPM<br>${tag}</div></div>`;
    }).join('')
    : '<div class="empty">No song or artist matches</div>';
  results.hidden = false;
}

function closeSearch() {
  input.value = '';
  hits = [];
  results.hidden = true;
  input.blur();
}

// Play mode: the result becomes the song playing. Map: found and opened. Song tab: its page.
function choose(id) {
  closeSearch();
  if (mode === 'play') play.playFrom(id);
  else if (mode === 'song') songView.show(id);
  else map.focus(id);
}

input.addEventListener('input', () => {
  active = 0;
  renderResults();
});
input.addEventListener('focus', renderResults);
input.addEventListener('keydown', (e) => {
  if (e.key === 'Enter' && hits[active]) choose(hits[active].s.id);
  else if (e.key === 'Escape') closeSearch();
  else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
    e.preventDefault();
    active = (active + (e.key === 'ArrowDown' ? 1 : -1) + hits.length) % Math.max(1, hits.length);
    renderResults();
  }
});
results.addEventListener('pointerdown', (e) => {
  const row = e.target.closest('.res');
  if (!row) return;
  e.preventDefault();
  choose(row.dataset.id);
});
document.addEventListener('pointerdown', (e) => {
  if (!e.target.closest('#search')) results.hidden = true;
});

// ---------- size and loop ----------
function resize() {
  W = window.innerWidth;
  H = window.innerHeight;
  DPR = Math.min(2, window.devicePixelRatio || 1);
  canvas.width = Math.round(W * DPR);
  canvas.height = Math.round(H * DPR);
  const cs = getComputedStyle(probe);
  const ins = {
    t: parseFloat(cs.paddingTop) || 0,
    r: parseFloat(cs.paddingRight) || 0,
    b: parseFloat(cs.paddingBottom) || 0,
    l: parseFloat(cs.paddingLeft) || 0,
  };
  input.placeholder = W < 600 ? 'Search' : 'Search songs or artists';
  map.layout(W, H, ins);
  play.layout(W, H, ins);
}
window.addEventListener('resize', resize);
resize();
setMode(mode);

let last = performance.now();
function frame(now) {
  const dt = Math.min(0.05, (now - last) / 1000);
  last = now;
  mix.map = approach(mix.map, mode === 'map' ? 1 : 0, dt, 9);
  mix.play = approach(mix.play, mode === 'play' ? 1 : 0, dt, 9);
  ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
  ctx.clearRect(0, 0, W, H);
  if (mix.map > 0.005) {
    ctx.globalAlpha = mix.map;
    map.draw(ctx, dt);
  }
  ctx.globalAlpha = mix.play;
  play.draw(ctx, dt, now); // always runs, so the beat and the springs keep time
  ctx.globalAlpha = 1;
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
