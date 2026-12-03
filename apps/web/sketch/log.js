// The play log: every time a song becomes "now playing", from what, and when. The first piece of
// the learning loop: what he played, how often, and which transitions he actually used.
// Live: read from and written to the server's `play` table. Sample: this browser only.
import { LIB, loadPlays, postPlay } from './data.js';

const KEY = 'djmap.sketch.log.v1';
let entries = [];

const save = () => {
  if (LIB.mode === 'live') return;
  try { localStorage.setItem(KEY, JSON.stringify(entries.slice(-2000))); } catch { /* fine */ }
};

export const playLog = {
  // Live: his real plays, newest first from the server, kept oldest first here.
  async init() {
    if (LIB.mode === 'live') {
      try {
        const rows = await loadPlays();
        entries = rows.map((r) => ({ id: r.id, from: r.from_song_id, to: r.song_id, at: Date.parse(r.played_at) })).reverse();
      } catch { entries = []; }
      return;
    }
    try { entries = JSON.parse(localStorage.getItem(KEY) || '[]'); } catch { entries = []; }
  },
  // The sample starts mid-set; on a first visit, log that sample set so the counts agree with it.
  // Never in live mode: his real history is never padded.
  seedIfEmpty(ids) {
    if (LIB.mode === 'live' || entries.length) return;
    const t = Date.now();
    ids.forEach((id, i) => entries.push({ from: ids[i - 1] || null, to: id, at: t - (ids.length - 1 - i) * 4 * 60000 }));
    save();
  },
  add(from, to) {
    const e = { from, to, at: Date.now() };
    entries.push(e);
    if (LIB.mode === 'live') {
      const ref = `sketch-${e.at}-${Math.random().toString(36).slice(2, 8)}`;
      postPlay(to, from, ref).then((r) => { e.id = r && r.id; }).catch(() => { e.unsaved = true; });
    } else save();
  },
  recent: () => entries,
  plays: (id) => entries.filter((e) => e.to === id).length,
  last(id) {
    for (let i = entries.length - 1; i >= 0; i--) if (entries[i].to === id) return entries[i].at;
    return null;
  },
  used: (from, to) => entries.filter((e) => (e.from === from && e.to === to) || (e.from === to && e.to === from)).length,
};

export function ago(t) {
  if (!t) return 'never';
  const m = Math.round((Date.now() - t) / 60000);
  if (m < 1) return 'just now';
  if (m < 60) return `${m} min ago`;
  const h = Math.round(m / 60);
  if (h < 24) return `${h} hour${h === 1 ? '' : 's'} ago`;
  const d = Math.round(h / 24);
  return `${d} day${d === 1 ? '' : 's'} ago`;
}
