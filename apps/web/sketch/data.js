// The library the screens draw from. Live: Rafa's real library from the server on the Mac (port
// 8421). Fallback, when the server is down: the sample below, labelled as such on screen.
//
// Sample data, 2026-12-02. Song titles and mashup pairs come from Rafa's own file names in
// ~/Music/DJ. Genres and the BPMs not printed in a file name are Claude's guesses until the
// Rekordbox export is read. Merengue and salsa songs are samples: none are in his library yet.

// The spectrum: genres sit on one hue wheel, cool to warm (OKLCH hue, degrees). Live, the list
// comes from the server (map v2, Rafa's genres, 2026-12-03); these are the sample's own.
const SAMPLE_GENRES = [
  { id: 'open', name: 'Open format', hue: 200 },
  { id: 'trap', name: 'Trap', hue: 255 },
  { id: 'new', name: 'New school', hue: 295 },
  { id: 'reggaeton', name: 'Reggaeton', hue: 338 },
  { id: 'old', name: 'Old school', hue: 20 },
  { id: 'salsa', name: 'Salsa', hue: 58 },
  { id: 'merengue', name: 'Merengue', hue: 100 },
];
export const GENRES = [...SAMPLE_GENRES];

// id, title, artist, genre, bpm, release year, owned
// Artists are separated by ", " so shared artists can be matched. Years are from memory and are
// replaced by Rekordbox's own year tag once the export is read.
const ROWS = [
  ['givemeeverything', 'Give Me Everything', 'Pitbull, Ne-Yo', 'open', 129, 2011],
  ['millionvoices', 'Million Voices', 'Otto Knows', 'open', 128, 2012],
  ['igottafeeling', 'I Gotta Feeling', 'Black Eyed Peas', 'open', 128, 2009],
  ['partyrock', 'Party Rock Anthem', 'LMFAO', 'open', 130, 2011],
  ['memories', 'Memories', 'David Guetta, Kid Cudi', 'open', 128, 2010],

  ['leyseca', 'Ley Seca', 'Jhay Cortez, Anuel AA', 'trap', 94, 2020],
  ['ultrasolo', 'Ultra Solo Remix', 'Polimá Westcoast, Feid', 'trap', 96, 2022],
  ['jeepeta', 'La Jeepeta Remix', 'Nio García, Anuel AA, Myke Towers', 'trap', 92, 2020],

  ['yonaguni', 'Yonaguni', 'Bad Bunny', 'new', 98, 2021],
  ['titi', 'Tití Me Preguntó', 'Bad Bunny', 'new', 111, 2022],
  ['neverita', 'La Neverita', 'Bad Bunny', 'new', 122, 2022],
  ['pantysito', 'Pantysito', 'Feid, Alejo, Robi', 'new', 96, 2023],
  ['despecha', 'Despechá', 'Rosalía', 'new', 130, 2022],
  ['lisboa', 'Lisboa', 'Quevedo', 'new', 97, 2023],
  ['puntog', 'Punto G', 'Quevedo', 'new', 94, 2022],
  ['sinsenal', 'Sin Señal', 'Quevedo, Ovy On The Drums', 'new', 118, 2022],
  ['unavez', 'Una Vez', 'Bad Bunny, Mora', 'new', 92, 2022],
  ['normal', 'Normal', 'Feid', 'new', 96, 2022],
  ['ojitos', 'Ojitos Lindos', 'Bad Bunny, Bomba Estéreo', 'new', 80, 2022],

  ['merehuso', 'Me Rehúso', 'Danny Ocean', 'reggaeton', 105, 2016],
  ['dejala', 'Déjala Que Vuelva', 'Piso 21, Manuel Turizo', 'reggaeton', 96, 2017],
  ['otravez', 'Otra Vez', 'Zion & Lennox, J Balvin', 'reggaeton', 98, 2016],
  ['dakiti', 'Dakiti', 'Bad Bunny, Jhay Cortez', 'reggaeton', 110, 2020],
  ['micuarto', 'Mi Cuarto', 'Jerry Di', 'reggaeton', 94, 2021],
  ['unavainaloca', 'Una Vaina Loca', 'Fuego', 'reggaeton', 96, 2015],
  ['n911', '911', 'Sech', 'reggaeton', 92, 2022],

  ['ladespedida', 'La Despedida', 'Daddy Yankee', 'old', 96, 2010],
  ['danzakuduro', 'Danza Kuduro', 'Don Omar, Lucenzo', 'old', 130, 2010],
  ['loquepaso', 'Lo Que Pasó, Pasó', 'Daddy Yankee', 'old', 97, 2004],
  ['llamado', 'Llamado De Emergencia', 'Daddy Yankee', 'old', 94, 2008],
  ['bandoleros', 'Bandoleros', 'Don Omar, Tego Calderón', 'old', 96, 2005],

  ['vivirmivida', 'Vivir Mi Vida', 'Marc Anthony', 'salsa', 100, 2013, false],
  ['valiolapena', 'Valió La Pena', 'Marc Anthony', 'salsa', 96, 2004, false],

  ['suavemente', 'Suavemente', 'Elvis Crespo', 'merengue', 135, 1998, false],
  ['laduena', 'La Dueña Del Swing', 'Los Hermanos Rosario', 'merengue', 140, 1996, false],
];

const SAMPLE_SONGS = ROWS.map(([id, title, artist, genre, bpm, year, owned = true]) => ({
  id, title, artist, genre, bpm, year, owned,
  artists: artist.split(/,\s*/).map((a) => a.toLowerCase()),
}));

// Accent- and case-blind text for search: "rehuso" finds "Rehúso".
export const fold = (s) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();

// A mashup is a file he owns that joins two songs: a ready-made line.
// A recipe is a line he drew, with steps. Recipe steps here are placeholders for phase 2.
const SAMPLE_LINKS = [
  { a: 'merehuso', b: 'dejala', kind: 'recipe', steps: ['Loop the last 4 beats at the out marker', 'Start deck 2 from pad 1', 'Cut the bass, swap on the chorus'] },
  { a: 'merehuso', b: 'yonaguni', kind: 'mashup', by: 'Luigi Beltrán', note: '105 → 98' },
  { a: 'merehuso', b: 'givemeeverything', kind: 'mashup', by: 'Luigi Beltrán', note: '105 → 129' },
  { a: 'merehuso', b: 'leyseca', kind: 'mashup', by: 'Try It' },
  { a: 'merehuso', b: 'ultrasolo', kind: 'mashup', by: 'Luigi Beltrán', note: 'rework' },
  { a: 'merehuso', b: 'unavainaloca', kind: 'mashup', by: 'Dj Diego' },
  { a: 'merehuso', b: 'micuarto', kind: 'mashup', by: 'unknown' },
  { a: 'dakiti', b: 'merehuso', kind: 'recipe', steps: ['Let Dakiti ride 8 bars past the last chorus', 'Start Me Rehúso from pad 1 on the 1', 'Fader across over 4 beats'] },
  { a: 'ojitos', b: 'dakiti', kind: 'recipe', steps: ['Echo out on the last vocal', 'Drop Dakiti from pad 3'] },
  { a: 'dejala', b: 'ladespedida', kind: 'recipe', steps: ['Loop the outro, 8 beats', 'Start the intro from pad 1', 'Swap the bass on the 1'] },
  { a: 'dejala', b: 'unavainaloca', kind: 'recipe', steps: ['Mix out on the hook', 'Pad 2 into the first verse'] },
  { a: 'yonaguni', b: 'millionvoices', kind: 'mashup', by: 'LIYO', note: '104 → 128' },
  { a: 'yonaguni', b: 'titi', kind: 'recipe', steps: ['Loop the last 4 beats', 'Pad 1 into the intro', 'Bass swap on the drop'] },
  { a: 'neverita', b: 'ladespedida', kind: 'mashup', by: 'Luigi Beltrán' },
  { a: 'neverita', b: 'igottafeeling', kind: 'mashup', by: 'Luigi Beltrán' },
  { a: 'otravez', b: 'pantysito', kind: 'mashup', by: 'Jotape' },
  { a: 'otravez', b: 'neverita', kind: 'mashup', by: 'Luigi Beltrán', note: '98 → 122' },
  { a: 'titi', b: 'partyrock', kind: 'mashup', by: 'Luigi Beltrán', note: '111 → 130' },
  { a: 'givemeeverything', b: 'partyrock', kind: 'recipe', steps: ['Both near 130: blend over 16 beats', 'Pad 1 at the drop'] },
  { a: 'despecha', b: 'danzakuduro', kind: 'mashup', by: 'Alex Gonzalez' },
  { a: 'puntog', b: 'unavez', kind: 'mashup', by: 'Luigi Beltrán' },
  { a: 'unavez', b: 'normal', kind: 'mashup', by: 'DJ Hummer' },
  { a: 'normal', b: 'n911', kind: 'mashup', by: 'IMATOLOSA' },
  { a: 'lisboa', b: 'loquepaso', kind: 'mashup', by: 'Ronal Herrera', note: '97 BPM' },
  { a: 'llamado', b: 'jeepeta', kind: 'mashup', by: 'DJ Kisko' },
  { a: 'sinsenal', b: 'memories', kind: 'mashup', by: 'William Garezz', note: '118 → 128' },
  { a: 'ultrasolo', b: 'leyseca', kind: 'recipe', steps: ['Loop 4 beats at the out marker', 'Pad 1, swap on the 1'] },
  { a: 'bandoleros', b: 'loquepaso', kind: 'recipe', steps: ['Loop 4 beats at the out marker', 'Quick cut on the 1'] },
  { a: 'llamado', b: 'bandoleros', kind: 'recipe', steps: ['Let the intro run', 'Swap at bar 9'] },
  { a: 'danzakuduro', b: 'suavemente', kind: 'recipe', steps: ['Ride the last chorus', 'Hot cue the horns on pad 1', 'Cut on the 1, no blend'] },
  { a: 'suavemente', b: 'vivirmivida', kind: 'recipe', steps: ['Echo out the merengue', 'Start the salsa intro clean'] },
];

// Versions beyond the mashups: edits and remixes he owns (from file names).
const EXTRA = {
  merehuso: [['Edit', 'Me Rehúso, Midnight Edit', 'C-Mireles']],
  dejala: [['Edit', 'Déjala Que Vuelva', 'Jose Tena']],
  dakiti: [['Edit', 'Dakiti, esteroides edit', 'ALVAMA']],
  ojitos: [['Edit', 'We Found Ojitos Lindos', 'IMATOLOSA']],
  unavez: [['Remix', 'Una Vez (Remix)', '']],
  n911: [['Remix', '911 House Remix', 'Facundo Majdalani']],
};

// ---------- the library in use: live or sample ----------
export const SONGS = [];
export const LINKS = [];
export const LIB = {
  mode: 'sample', // 'live' once the server answers
  api: `${location.protocol}//${location.hostname}:8421/api`,
  neighbours: {}, // the placement model's nearest songs, by song id
  stale: false, // a fix changed the library since the map was drawn
  map: null, // map v2 from the server: genres, bubbles, the reggaeton river, the English cutoff
};
// Testing against another server: ?api=http://host:port/api
try {
  const q = new URLSearchParams(location.search).get('api');
  if (q) LIB.api = q;
} catch { /* fine */ }
// The map draws in this world; the server keeps positions from 0 to 1. Map v2 is laid out on a
// square (its genres sit around a circle), so the world is square then.
export const WORLD = { w: 1600, h: 1200 };

// English songs are hidden on the map and in the Cloud unless he turns them on (Rafa, 2026-12-03).
// Remembered on this device. They keep their spots, so turning English on moves nothing.
const ENGLISH_KEY = 'djmap.sketch.english';
export const PREFS = { english: false };
try { PREFS.english = localStorage.getItem(ENGLISH_KEY) === '1'; } catch { /* off */ }
export function setEnglish(on) {
  PREFS.english = on;
  try { localStorage.setItem(ENGLISH_KEY, on ? '1' : '0'); } catch { /* this visit only */ }
}
export const isEnglish = (s) => !!(LIB.map && s && (s.english || 0) >= LIB.map.english_cutoff);
export const hiddenOnMap = (s) => !PREFS.english && isEnglish(s);

const byId = {};
const versionCache = {};
export const song = (id) => byId[id];

// The server's style names to the color wheel's genres.
const STYLE = {
  'open format': 'open', 'new school': 'new', 'old school': 'old',
  reggaeton: 'reggaeton', trap: 'trap', salsa: 'salsa', merengue: 'merengue',
};

function index() {
  for (const k of Object.keys(byId)) delete byId[k];
  for (const s of SONGS) byId[s.id] = s;
}

async function api(path, opts = {}, ms = 5000) {
  const ctl = new AbortController();
  const timer = setTimeout(() => ctl.abort(), ms);
  try {
    const r = await fetch(`${LIB.api}${path}`, {
      ...opts, signal: ctl.signal, headers: opts.body ? { 'Content-Type': 'application/json' } : {},
    });
    if (!r.ok) throw new Error(`${r.status} ${await r.text()}`);
    return r.status === 204 ? null : r.json();
  } finally {
    clearTimeout(timer);
  }
}

function fromApi(s, ids) {
  const artists = s.artists || [];
  // Map v2: style is already one of the server's genre ids. Before it: the old style names.
  const genre = ids ? (ids.has(s.style) ? s.style : null) : STYLE[s.style] || 'open';
  return {
    id: s.id, title: s.title, artist: artists.join(', ') || 'Unknown artist',
    artists: artists.map((a) => a.toLowerCase()), genre,
    between: ids && ids.has(s.between) ? s.between : null,
    english: s.english ?? null, era: s.era ? Math.round(s.era) : null,
    bpm: s.bpm ? Math.round(s.bpm) : null, year: s.year || null, owned: true,
    versionCount: s.version_count || 0, plays: s.plays || 0, lastPlayed: s.last_played ? Date.parse(s.last_played) : null,
    placement: s.placement || null,
  };
}
// His lines are one way: "from goes well into to".
const lineFromApi = (l) => ({ id: l.id, a: l.from_song_id, b: l.to_song_id, kind: 'line', note: l.note || '', steps: [] });

// The server's library into the arrays every screen reads. Also used after a fix, in place.
function applyLibrary(d) {
  const m = d.map && Array.isArray(d.map.genres) && d.map.genres.length ? d.map : null;
  if (m) {
    LIB.map = { english_cutoff: 0.5, bubbles: {}, ...m };
    GENRES.length = 0;
    GENRES.push(...m.genres.map((g) => ({ id: g.id, name: g.name, hue: +g.hue, english_only: !!g.english_only })));
    WORLD.w = WORLD.h = 1700;
  }
  const ids = m ? new Set(GENRES.map((g) => g.id)) : null;
  SONGS.length = 0;
  LINKS.length = 0;
  SONGS.push(...d.songs.map((s) => fromApi(s, ids)));
  index();
  for (const l of d.links || []) LINKS.push(lineFromApi(l));
  for (const l of d.implied_links || []) {
    if (byId[l.from_song_id] && byId[l.to_song_id]) {
      LINKS.push({ a: l.from_song_id, b: l.to_song_id, kind: 'mashup', versionIds: l.version_ids || [] });
    }
  }
}

export async function loadLibrary() {
  try {
    applyLibrary(await api('/library', {}, 3500));
    LIB.mode = 'live';
    try {
      const r = await fetch('layout/neighbours.json', { cache: 'no-store' });
      if (r.ok) {
        // v1 keys it "songs"; v2 "items", which also holds files (kept to songs here).
        const n = await r.json();
        const all = n.songs || n.items || {};
        for (const id in all) {
          if (byId[id]) LIB.neighbours[id] = all[id].filter(([j]) => byId[j]);
        }
      }
    } catch { /* the cloud falls back to its own guesses */ }
  } catch {
    SONGS.length = 0;
    LINKS.length = 0;
    LIB.map = null;
    GENRES.length = 0;
    GENRES.push(...SAMPLE_GENRES);
    WORLD.w = 1600; WORLD.h = 1200;
    SONGS.push(...SAMPLE_SONGS);
    LINKS.push(...SAMPLE_LINKS);
    index();
    LIB.mode = 'sample';
  }
}

// Every song a song can go into: his lines one way, mashups both ways. One entry per song, his
// own line first when there is one.
export function linksFrom(id) {
  const out = new Map();
  const rank = { line: 0, recipe: 1, mashup: 2 };
  for (const l of LINKS) {
    let other = null;
    if (l.kind === 'line') other = l.a === id ? l.b : null;
    else other = l.a === id ? l.b : l.b === id ? l.a : null;
    if (!other || !byId[other]) continue;
    const have = out.get(other);
    if (!have || rank[l.kind] < rank[have.kind]) out.set(other, l);
  }
  return [...out].map(([other, link]) => ({ id: other, link }));
}

const cap = (k) => (k ? k[0].toUpperCase() + k.slice(1) : 'File');

// The files he owns that hold a song. Live: fetched once per song, then cached.
export function versionsOf(id) {
  if (LIB.mode === 'live') return versionCache[id] || [];
  const s = byId[id];
  if (!s || !s.owned) return [];
  const mash = LINKS.filter((l) => l.kind === 'mashup' && (l.a === id || l.b === id)).map((l) => {
    const other = byId[l.a === id ? l.b : l.a];
    return { kind: 'Mashup', name: `${s.title} x ${other.title}`, by: l.by === 'unknown' ? '' : l.by, with: other.id };
  });
  const extra = (EXTRA[id] || []).map(([kind, name, by]) => ({ kind, name, by }));
  return [...extra, ...mash];
}
export const versionCount = (id) => (LIB.mode === 'live' ? (byId[id] || {}).versionCount || 0 : versionsOf(id).length);

export async function loadVersions(id) {
  if (LIB.mode !== 'live') return versionsOf(id);
  if (versionCache[id]) return versionCache[id];
  const d = await api(`/songs/${encodeURIComponent(id)}`);
  const out = [];
  for (const g of d.versions_by_kind || []) {
    for (const v of g.versions || []) {
      if (v.present === false) continue;
      const inside = v.songs || [];
      const other = inside.find((x) => x.id !== id && byId[x.id]);
      out.push({
        kind: cap(v.kind), versionId: v.id, file: v.name, by: v.made_by || '', bpm: v.bpm,
        name: inside.length > 1 ? inside.map((x) => x.title).join(' x ') : v.name,
        with: v.kind === 'mashup' && other ? other.id : null,
      });
    }
  }
  versionCache[id] = out;
  return out;
}

// ---------- writes: live goes to the server, sample stays in this page ----------
export async function savePlacement(id, x, y) {
  const s = byId[id];
  if (s) s.placement = { ...(s.placement || {}), x, y, pinned: true, source: 'rafa' };
  if (LIB.mode === 'live') await api(`/placements/${encodeURIComponent(id)}`, { method: 'PUT', body: JSON.stringify({ x, y, group: s ? s.genre : undefined }) });
}

export async function addLink(from, to) {
  if (LIB.mode !== 'live') {
    const l = { id: `local-${Date.now()}`, a: from, b: to, kind: 'line', note: '', steps: [] };
    LINKS.push(l);
    return l;
  }
  const link = lineFromApi(await api('/links', { method: 'POST', body: JSON.stringify({ from_song_id: from, to_song_id: to }) }));
  if (!LINKS.some((l) => l.kind === 'line' && l.id === link.id)) LINKS.push(link);
  return link;
}

export async function deleteLink(id) {
  if (LIB.mode === 'live') await api(`/links/${id}`, { method: 'DELETE' });
  const i = LINKS.findIndex((l) => l.kind === 'line' && l.id === id);
  if (i >= 0) LINKS.splice(i, 1);
}

// ---------- the fix screen: what was read wrong, his fixes, and undo ----------
// After a fix the library is read again in place; the map is built once, so it is redrawn
// (a page reload) the next time he goes back to it.
export async function reloadLibrary() {
  applyLibrary(await api('/library', {}, 8000));
  for (const k of Object.keys(versionCache)) delete versionCache[k];
  LIB.stale = true;
}
export const loadReview = () => api('/review', {}, 8000);
export const loadFixes = () => api('/corrections', {}, 8000);
export const loadSongDetail = (id) => api(`/songs/${encodeURIComponent(id)}`);
export const sendFix = (fix) => api('/corrections', { method: 'POST', body: JSON.stringify(fix) }, 15000);
export const undoFix = (id) => api(`/corrections/${id}`, { method: 'DELETE' }, 15000);

export const postPlay = (songId, fromId, ref) => api('/plays', {
  method: 'POST',
  body: JSON.stringify({ song_id: songId, from_song_id: fromId || null, played_at: new Date().toISOString(), client_ref: ref }),
});
export const loadPlays = () => api('/plays?limit=2000');
export const searchApi = (q) => api(`/search?q=${encodeURIComponent(q)}`);

// Where the sample set starts (live: from his real plays, else an empty trail).
export const START = { trail: ['ojitos', 'dakiti'], now: 'merehuso' };
