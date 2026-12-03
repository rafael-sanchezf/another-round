// The focus view's detail for one next song: every mashup and version he owns that helps first,
// then how to mix in (still sample steps, so it comes second until the steps are trusted), with a
// suggestion from the tempo and style gap.
import { song, versionsOf } from './data.js';
import { tint, esc } from './core.js';
import { coverHTML, blendHTML, BLENDS, blendStyle } from './art.js';

const byText = (l) => (l.by && l.by !== 'unknown' ? ` by ${esc(l.by)}` : '');

// Suggestions from the numbers alone; his own recipe always comes first.
export function tips(fromId, toId, link) {
  const a = song(fromId), b = song(toId);
  const d = (b.bpm || 0) - (a.bpm || 0), ad = Math.abs(d);
  const dir = d > 0 ? 'up' : 'down';
  const out = [];
  if (link.kind === 'mashup') out.push('The mashup carries the tempo change. Mix into the file, not the original.');
  else if (!a.bpm || !b.bpm) out.push('One of these has no BPM yet. Check both tempos in Rekordbox before you blend.');
  else if (ad <= 3) out.push(`Tempos match (${a.bpm} to ${b.bpm}). Blend over 16 beats and swap the bass on the 1.`);
  else if (ad <= 8) out.push(`${ad} BPM ${dir}. Ride the tempo fader through a short blend, or loop the out and cut on the 1.`);
  else out.push(`${ad} BPM ${dir}, too far to blend. Echo out or cut on the 1, or use a transition edit.`);
  if (a.genre !== b.genre) out.push(`Style change, ${tint(a).name} to ${tint(b).name}. Let the outro breathe, then drop it on the 1.`);
  return out;
}

const row = (cover, name, sub, tag, attrs = '') => `
  <div class="dt-row"${attrs}>${cover}
    <div class="dt-rt"><div class="n">${esc(name)}</div>${sub ? `<div class="by">${sub}</div>` : ''}</div>
    ${tag ? `<span class="k">${esc(tag)}</span>` : ''}
  </div>`;

export function detailHTML(fromId, o) {
  const a = song(fromId), b = song(o.id), l = o.link;
  const d = a.bpm && b.bpm ? b.bpm - a.bpm : null;
  // The mashup files that join these two, read from the playing song's files.
  const pair = versionsOf(fromId).filter((v) => v.with === o.id);
  const pairBy = pair.find((v) => v.by);

  const how = l.kind === 'line'
    ? `<p class="dt-none"><b>Your line.</b> No steps on it yet${l.note ? `: ${esc(l.note)}` : ''}. Steps for your own lines come with phase 2.</p>`
    : l.kind === 'recipe'
    ? `<ol class="dt-steps">${l.steps.map((s) => `<li>${esc(s)}</li>`).join('')}</ol>`
    : l.kind === 'none'
      ? '<p class="dt-none">No line between these two yet. Try it, and draw the line on the map if it works.</p>'
      : `<p class="dt-none"><b>Play the mashup</b>, ${esc(a.title)} x ${esc(b.title)}${pairBy ? ` by ${esc(pairBy.by)}` : byText(l)}${l.note ? ` · ${esc(l.note)}` : ''}. The file does the transition for you.</p>`;

  // Files he owns that help: mashups of the two songs first, then every other version of the next one.
  const rows = pair.map((v) => row(blendHTML(fromId, o.id, 'dt-cv'), v.name, `${v.by ? `${esc(v.by)} · ` : ''}plays the transition`, 'Mashup'));
  for (const v of versionsOf(o.id)) {
    if (v.with === fromId) continue;
    rows.push(row(v.with ? blendHTML(o.id, v.with, 'dt-cv') : coverHTML(o.id, 'dt-cv'), v.name, v.by ? esc(v.by) : '', v.kind));
  }

  return `
    <div class="dt-bpm"><b>${a.bpm || '—'}</b><i>→</i><b>${b.bpm || '—'}</b><span>BPM</span>${d === null ? '' : `<em>${d > 0 ? '+' : ''}${d}</em>`}
      <span class="dt-g">${esc(tint(a).name)} → ${esc(tint(b).name)}${o.played ? ' · played tonight' : ''}</span></div>
    <h4>Mashups and versions <span>${rows.length}</span></h4>
    ${rows.length ? `<div class="dt-list">${rows.join('')}</div>` : '<p class="fine">None you own yet.</p>'}
    <h4>How to mix in${l.kind === 'recipe' ? '<em class="dt-sample">sample steps</em>' : ''}</h4>
    ${how}
    <ul class="dt-tips">${tips(fromId, o.id, l).map((t) => `<li><span>Suggested</span>${esc(t)}</li>`).join('')}</ul>
    <div class="dt-blend"><span>Mashup covers</span>${BLENDS.map((s) => `<button data-blend="${s}" class="${s === blendStyle() ? 'on' : ''}">${s[0].toUpperCase()}${s.slice(1)}</button>`).join('')}</div>
    <div class="dt-foot"><button class="ghost-btn" data-act="back">All options</button><span>Double-tap ${esc(b.title)} once it's playing</span></div>`;
}
