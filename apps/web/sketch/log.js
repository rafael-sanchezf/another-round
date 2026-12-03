// The play log: every time a song becomes "now playing", from what, and when. This is the first
// piece of the learning loop: what he played, how often, and which transitions he actually used.
// In the sketch it lives in this browser only; the real one is the `play` table on the Mac.
const KEY = 'djmap.sketch.log.v1';

let entries = [];
try {
  entries = JSON.parse(localStorage.getItem(KEY) || '[]');
} catch { /* storage blocked: this session only */ }

const save = () => {
  try { localStorage.setItem(KEY, JSON.stringify(entries.slice(-2000))); } catch { /* fine */ }
};

export const playLog = {
  // The sketch starts mid-set; on a first visit, log that sample set so the counts agree with it.
  seedIfEmpty(ids) {
    if (entries.length) return;
    const t = Date.now();
    ids.forEach((id, i) => entries.push({ from: ids[i - 1] || null, to: id, at: t - (ids.length - 1 - i) * 4 * 60000 }));
    save();
  },
  add(from, to) {
    entries.push({ from, to, at: Date.now() });
    save();
  },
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
