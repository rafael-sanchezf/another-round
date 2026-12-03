// The focus view's detail for one next song: how to get there, a suggestion from the tempo and
// style gap, every mashup and version that helps, and the other songs he could go to instead.
import { LINKS, song, versionsOf } from './data.js';
import { GENRE, esc } from './core.js';
import { coverHTML, blendHTML, BLENDS, blendStyle } from './art.js';

const byText = (l) => (l.by && l.by !== 'unknown' ? ` by ${esc(l.by)}` : '');

// Suggestions from the numbers alone; his own recipe always comes first.
export function tips(fromId, toId, link) {
  const a = song(fromId), b = song(toId);
  const d = b.bpm - a.bpm, ad = Math.abs(d);
  const dir = d > 0 ? 'up' : 'down';
  const out = [];
  if (link.kind === 'mashup') out.push('The mashup carries the tempo change. Mix into the file, not the original.');
  else if (ad <= 3) out.push(`Tempos match (${a.bpm} to ${b.bpm}). Blend over 16 beats and swap the bass on the 1.`);
  else if (ad <= 8) out.push(`${ad} BPM ${dir}. Ride the tempo fader through a short blend, or loop the out and cut on the 1.`);
  else out.push(`${ad} BPM ${dir}, too far to blend. Echo out or cut on the 1, or use a transition edit.`);
  if (a.genre !== b.genre) out.push(`Style change, ${GENRE[a.genre].name} to ${GENRE[b.genre].name}. Let the outro breathe, then drop it on the 1.`);
  return out;
}

const row = (cover, name, sub, tag, attrs = '') => `
  <div class="dt-row"${attrs}>${cover}
    <div class="dt-rt"><div class="n">${esc(name)}</div>${sub ? `<div class="by">${sub}</div>` : ''}</div>
    ${tag ? `<span class="k">${esc(tag)}</span>` : ''}
  </div>`;

export function detailHTML(fromId, o, options) {
  const a = song(fromId), b = song(o.id), l = o.link;
  const d = b.bpm - a.bpm;

  const how = l.kind === 'recipe'
    ? `<ol class="dt-steps">${l.steps.map((s) => `<li>${esc(s)}</li>`).join('')}</ol>`
    : `<div class="dt-mash">${blendHTML(fromId, o.id, 'dt-bc')}<p><b>Play the mashup.</b> ${esc(a.title)} x ${esc(b.title)}${byText(l)}${l.note ? ` · ${esc(l.note)}` : ''}. The file does the transition for you.</p></div>`;

  // Files he owns that help: mashups of the two songs first, then every other version of the next one.
  const rows = [];
  for (const m of LINKS) {
    const pair = (m.a === fromId && m.b === o.id) || (m.b === fromId && m.a === o.id);
    if (m.kind === 'mashup' && pair) {
      rows.push(row(blendHTML(fromId, o.id, 'dt-cv'), `${a.title} x ${b.title}`, `${m.by && m.by !== 'unknown' ? `${esc(m.by)} · ` : ''}plays the transition`, 'Mashup'));
    }
  }
  for (const v of versionsOf(o.id)) {
    if (v.with === fromId) continue;
    rows.push(row(v.with ? blendHTML(o.id, v.with, 'dt-cv') : coverHTML(o.id, 'dt-cv'), v.name, v.by ? esc(v.by) : '', v.kind));
  }

  // Other places to go from here, closest in tempo to this one first.
  const alts = options
    .filter((x) => x.key !== o.key && !x.played)
    .sort((p, q) => Math.abs(song(p.id).bpm - b.bpm) - Math.abs(song(q.id).bpm - b.bpm))
    .slice(0, 3)
    .map((x) => {
      const s = song(x.id);
      const cover = x.link.kind === 'mashup' ? blendHTML(fromId, x.id, 'dt-cv') : coverHTML(x.id, 'dt-cv');
      return row(cover, s.title, `${esc(s.artist)} · ${s.bpm} BPM`, x.link.kind === 'recipe' ? `${x.link.steps.length} steps` : 'Mashup', ` data-alt="${esc(x.key)}"`);
    });

  return `
    <div class="dt-bpm"><b>${a.bpm}</b><i>→</i><b>${b.bpm}</b><span>BPM</span><em>${d > 0 ? '+' : ''}${d}</em>
      <span class="dt-g">${esc(GENRE[a.genre].name)} → ${esc(GENRE[b.genre].name)}${o.played ? ' · played tonight' : ''}</span></div>
    <h4>How to mix in</h4>
    ${how}
    <ul class="dt-tips">${tips(fromId, o.id, l).map((t) => `<li><span>Suggested</span>${esc(t)}</li>`).join('')}</ul>
    <h4>Mashups and versions <span>${rows.length}</span></h4>
    ${rows.length ? `<div class="dt-list">${rows.join('')}</div>` : '<p class="fine">None you own yet.</p>'}
    ${alts.length ? `<h4>Or instead</h4><div class="dt-list">${alts.join('')}</div>` : ''}
    <div class="dt-blend"><span>Mashup covers</span>${BLENDS.map((s) => `<button data-blend="${s}" class="${s === blendStyle() ? 'on' : ''}">${s[0].toUpperCase()}${s.slice(1)}</button>`).join('')}</div>
    <div class="dt-foot"><button class="ghost-btn" data-act="back">All options</button><button class="play-btn" data-act="play">It's playing</button></div>`;
}
