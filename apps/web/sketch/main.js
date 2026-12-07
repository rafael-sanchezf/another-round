// Wires the three screens (map, play, song) to one canvas, one animation loop and one search bar.
import { SONGS, LIB, fold, song, versionCount, loadLibrary, searchApi, hiddenOnMap } from './data.js';
import { createFix } from './fix.js';
import { tint, paintGenres, rgba, approach, esc } from './core.js';
import { loadArt, coverHTML } from './art.js';
import { playLog } from './log.js';
import { createMap } from './map.js';
import { createPlay } from './play.js';
import { createSong } from './song.js';

// The real library first (or the sample if the server is down), then covers and his plays, so
// every screen is built with them.
await loadLibrary();
paintGenres(); // live genres and their colors come with the library
await loadArt();
await playLog.init();
document.body.dataset.lib = LIB.mode;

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
  onFix: (id) => fix.open(id),
  playedTonight: (id) => play.playedIds().has(id),
});
// The fix screen sits inside the Song tab; closing it goes back to the song page.
const fix = createFix({
  root: document.getElementById('song'),
  onClose: (id) => songView.show(id || songView.current() || play.nowId()),
});

function setMode(m, songId) {
  // A fix changed songs the map and play mode were built from: draw them again from the Mac.
  if (LIB.stale && (m === 'map' || m === 'play')) {
    history.replaceState(null, '', `#${m}`);
    location.reload();
    return;
  }
  if (fix.isOpen()) fix.close();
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

// Live: the server's search, which also reads every file name ("me rehuso" finds Me Rehúso in all
// eight files). Sample: titles and artists here. Answers that come back late are dropped.
let asked = 0;
let searchTimer = 0;
function localHits(q) {
  return SONGS.map((s) => {
    const t = fold(s.title), a = fold(s.artist);
    const score = t.startsWith(q) ? 0 : t.includes(q) ? 1 : a.includes(q) ? 2 : -1;
    return { s, score };
  })
    .filter((h) => h.score >= 0)
    .sort((x, y) => x.score - y.score || x.s.title.localeCompare(y.s.title))
    .slice(0, 7);
}
function renderResults() {
  const raw = input.value.trim();
  const q = fold(raw);
  if (!q) {
    hits = [];
    results.hidden = true;
    return;
  }
  if (LIB.mode !== 'live') {
    hits = localHits(q);
    drawResults();
    return;
  }
  clearTimeout(searchTimer);
  const n = ++asked;
  searchTimer = setTimeout(async () => {
    try {
      const d = await searchApi(raw);
      if (n !== asked) return;
      hits = (d.songs || []).map((x) => ({ s: song(x.id) })).filter((h) => h.s).slice(0, 7);
    } catch {
      if (n !== asked) return;
      hits = localHits(q);
    }
    drawResults();
  }, 140);
}
function drawResults() {
  const played = play.playedIds();
  active = Math.min(active, Math.max(0, hits.length - 1));
  results.innerHTML = hits.length
    ? hits.map(({ s }, i) => {
      const v = versionCount(s.id) || 1;
      // English songs are still found when English is off; on the map they are hidden.
      const files = s.owned ? `${v} file${v === 1 ? '' : 's'}` : 'not in library';
      const tag = played.has(s.id) ? '<b>played tonight</b>' : mode === 'map' && hiddenOnMap(s) ? 'English, hidden' : files;
      return `<div class="res${i === active ? ' on' : ''}" data-id="${s.id}" style="--c:${rgba(tint(s).rgb)}">
        ${coverHTML(s.id, 'rc')}<div class="mid"><div class="tt">${esc(s.title)}</div><div class="ar">${esc(s.artist)}</div></div>
        <div class="rt">${s.bpm ? `${s.bpm} BPM` : ''}<br>${tag}</div></div>`;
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
  else if (mode === 'song' && fix.isOpen()) fix.openSong(id);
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
    drawResults();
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
