// The song page: everything about one song in one place. Its numbers, how often he has played it,
// every version he owns, where it goes (lines he drew and mashups he owns, most used first), and
// what the crate partner will look for online. Opened from search, the map card, the Song tab, or
// by tapping the playing song.
import { LINKS, song, versionsOf } from './data.js';
import { GENRE, rgba, esc } from './core.js';
import { coverHTML, avatarHTML, artOf, blendHTML } from './art.js';
import { playLog, ago } from './log.js';

export function createSong({ root, onPlay, playedTonight }) {
  const body = root.querySelector('.scroll');
  let current = null;

  function show(id) {
    current = id;
    const s = song(id);
    const g = GENRE[s.genre];
    const a = artOf(id);
    const versions = versionsOf(id);
    const plays = playLog.plays(id);
    const len = a.seconds ? `${Math.floor(a.seconds / 60)}:${String(a.seconds % 60).padStart(2, '0')}` : '—';
    const links = LINKS.filter((l) => l.a === id || l.b === id)
      .map((l) => ({ l, other: l.a === id ? l.b : l.a }))
      .map((x) => ({ ...x, used: playLog.used(id, x.other) }))
      .sort((p, q) => q.used - p.used || (p.l.kind === 'recipe' ? -1 : 1) - (q.l.kind === 'recipe' ? -1 : 1));

    root.style.setProperty('--c', rgba(g.rgb));
    root.style.setProperty('--glow', rgba(g.rgb, 0.16));
    body.innerHTML = `
      <div class="hero">
        ${coverHTML(id, 'hero-cv')}
        <div class="hero-t">
          <div class="chip">${esc(g.name)}${s.owned ? '' : ' · not in your library'}</div>
          <h1>${esc(s.title)}</h1>
          <p class="who">${avatarHTML(id)}${esc(s.artist)}</p>
          <div class="stats">
            <div><b>${s.bpm}</b><span>BPM</span></div>
            <div><b>—</b><span>Key</span></div>
            <div><b>${s.year}</b><span>Year</span></div>
            <div><b>${len}</b><span>Length</span></div>
          </div>
          ${a.album ? `<p class="album">From ${esc(a.album)}</p>` : ''}
          <button class="play-btn">Play from here</button>
        </div>
      </div>

      <section class="history">
        <h3>Your history</h3>
        <div class="stats">
          <div><b>${plays}</b><span>time${plays === 1 ? '' : 's'} played</span></div>
          <div><b>${esc(ago(playLog.last(id)))}</b><span>last played</span></div>
          <div><b>${playedTonight(id) ? 'Yes' : 'No'}</b><span>played tonight</span></div>
        </div>
        <p class="fine">Counted from your taps in play mode. Rekordbox's own history joins in phase 3.</p>
      </section>

      <div class="cols">
        <section>
          <h3>Versions you own <span>${versions.length}</span></h3>
          ${versions.length
            ? `<ul class="list">${versions.map((v) => `<li>${v.with ? blendHTML(id, v.with, 'li-cv') : coverHTML(id, 'li-cv')}<span class="k">${esc(v.kind)}</span><span class="n">${esc(v.name)}</span>${v.by ? `<span class="by">${esc(v.by)}</span>` : ''}</li>`).join('')}</ul>`
            : '<p class="fine">None yet.</p>'}
        </section>

        <section>
          <h3>Goes into <span>${links.length}</span></h3>
          ${links.length
            ? `<div class="list">${links.map(({ l, other, used }) => {
              const o = song(other);
              const how = l.kind === 'recipe' ? `${l.steps.length} steps` : `Mashup${l.by && l.by !== 'unknown' ? ` · ${esc(l.by)}` : ''}`;
              return `<div class="go" data-id="${other}" style="--oc:${rgba(GENRE[o.genre].rgb)}">
                ${l.kind === 'mashup' ? blendHTML(id, other, 'go-cv') : coverHTML(other, 'go-cv')}
                <div class="go-t"><div class="n">${esc(o.title)}</div><div class="by">${esc(o.artist)} · ${o.bpm} BPM</div></div>
                <div class="go-r"><div>${how}</div>${used ? `<b>used ${used}×</b>` : ''}</div>
              </div>`;
            }).join('')}</div>`
            : '<p class="fine">No lines yet. Draw one on the map.</p>'}
        </section>
      </div>

      <section class="online">
        <h3>More online</h3>
        <div class="soon">
          <div>Mashups and remixes of ${esc(s.title)} on SoundCloud, checked against what you own.</div>
          <span>Phase 4</span>
        </div>
      </section>`;

    body.querySelector('.play-btn').onclick = () => onPlay(id);
    body.querySelectorAll('.go').forEach((el) => {
      el.onclick = () => show(el.dataset.id);
    });
    body.scrollTop = 0;
  }

  return { show, current: () => current };
}
