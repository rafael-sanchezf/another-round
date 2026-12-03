// Sketch data, 2026-12-02. Song titles and mashup pairs come from Rafa's own file names in
// ~/Music/DJ. Genres and the BPMs not printed in a file name are Claude's guesses until the
// Rekordbox export is read. Merengue and salsa songs are samples: none are in his library yet.

// The spectrum: genres sit on one hue wheel, cool to warm (OKLCH hue, degrees).
// "Open format" is Claude's addition for his English and EDM crossovers; his to rename or drop.
export const GENRES = [
  { id: 'open', name: 'Open format', hue: 200 },
  { id: 'trap', name: 'Trap', hue: 255 },
  { id: 'new', name: 'New school', hue: 295 },
  { id: 'reggaeton', name: 'Reggaeton', hue: 338 },
  { id: 'old', name: 'Old school', hue: 20 },
  { id: 'salsa', name: 'Salsa', hue: 58 },
  { id: 'merengue', name: 'Merengue', hue: 100 },
];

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

export const SONGS = ROWS.map(([id, title, artist, genre, bpm, year, owned = true]) => ({
  id, title, artist, genre, bpm, year, owned,
  artists: artist.split(/,\s*/).map((a) => a.toLowerCase()),
}));

// Accent- and case-blind text for search: "rehuso" finds "Rehúso".
export const fold = (s) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();

// A mashup is a file he owns that joins two songs: a ready-made line.
// A recipe is a line he drew, with steps. Recipe steps here are placeholders for phase 2.
export const LINKS = [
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

const byId = Object.fromEntries(SONGS.map((s) => [s.id, s]));
export const song = (id) => byId[id];

export function versionsOf(id) {
  const s = byId[id];
  if (!s.owned) return [];
  const mash = LINKS.filter((l) => l.kind === 'mashup' && (l.a === id || l.b === id)).map((l) => {
    const other = byId[l.a === id ? l.b : l.a];
    return { kind: 'Mashup', name: `${s.title} x ${other.title}`, by: l.by === 'unknown' ? '' : l.by, with: other.id };
  });
  const extra = (EXTRA[id] || []).map(([kind, name, by]) => ({ kind, name, by }));
  return [...extra, ...mash];
}

// Where tonight's sketch set starts.
export const START = { trail: ['ojitos', 'dakiti'], now: 'merehuso' };
