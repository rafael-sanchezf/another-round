// The fix screen: fixing by hand what the name reader got wrong. Opened from a song page's Fix
// button. Left: the files it was unsure of ("Needs a look") and his fixes, each with undo. Right:
// the file or song being fixed. Four fixes: what kind a file is, which songs are in it (a mix's
// tracklist, in order), a song's name and details, and two songs that are one (merge) or one that
// is two (split). Each goes to the Mac at once and is kept through every re-import.
import { LIB, GENRES, song, searchApi, reloadLibrary, loadReview, loadFixes, loadSongDetail, sendFix, undoFix } from './data.js';
import { tint, genreOf, rgba, esc } from './core.js';
import { coverUrl } from './art.js';
import { ago } from './log.js';

const KINDS = ['original', 'extended', 'edit', 'remix', 'mashup', 'transition', 'intro', 'mix', 'other'];
const cap = (k) => (k ? k[0].toUpperCase() + k.slice(1) : 'File');
const plural = (n, one, many = `${one}s`) => `${n} ${n === 1 ? one : many}`;
const splitArtists = (t) => t.split(/\s*(?:,|&|\bfeat\.?|\bft\.?|\by\b)\s*/i).map((a) => a.trim()).filter(Boolean);
const titleFromId = (id) => {
  const t = String(id).split('--')[0].replace(/-/g, ' ');
  return t ? t[0].toUpperCase() + t.slice(1) : id;
};
const fileLabel = (path) => String(path).split('/').pop().replace(/\.[a-z0-9]{2,4}$/i, '');
// Where a file sits under the music folder ("Rekordbox library", "New, not in Rekordbox / Singles"),
// to tell apart two files with the same name.
function folderOf(path) {
  const parts = String(path || '').split('/').slice(0, -1);
  const i = parts.lastIndexOf('DJ');
  return (i >= 0 ? parts.slice(i + 1) : parts.slice(-2)).join(' / ');
}
const songsRead = (f) => (f.songs || []).map((s) => s.title).join(f.kind === 'mix' ? ', ' : ' x ');

// A cover for a song that may not be on the map (a merged or brand-new song has no art).
function tile(id, title, cls) {
  const u = id && song(id) ? coverUrl(id) : null;
  const c = id && song(id) ? rgba(tint(song(id)).rgb) : 'rgba(150,150,160,1)';
  return u
    ? `<div class="${cls}" style="background-image:url('${u}')"></div>`
    : `<div class="${cls} none" style="--c:${c}">${esc((title || '?').slice(0, 1))}</div>`;
}
// A file's cover: its one song, both songs of a mashup, or a blank tile for a set.
function fileTile(f, cls) {
  const ss = f.songs || [];
  if (ss.length >= 2 && song(ss[0].id) && song(ss[1].id) && coverUrl(ss[0].id) && coverUrl(ss[1].id)) {
    return `<div class="${cls} blend"><div class="bl bl-a" style="background-image:url('${coverUrl(ss[0].id)}')"></div><div class="bl bl-b" style="background-image:url('${coverUrl(ss[1].id)}')"></div></div>`;
  }
  if (ss.length) return tile(ss[0].id, ss[0].title, cls);
  return `<div class="${cls} none fx-set">${f.kind === 'mix' ? '≋' : '?'}</div>`;
}

export function createFix({ root, onClose }) {
  const el = root.querySelector('.fix');
  const toastEl = document.createElement('div');
  toastEl.className = 'toast fx-toast';
  toastEl.hidden = true;
  root.append(toastEl);

  let review = { reasons: [], files: [], total: 0 };
  let fixes = [];
  let tab = 'look'; // 'look': needs a look; 'mine': his fixes
  let sel = null; // { type: 'file' | 'song', id }
  let back = null; // the song whose page he came from
  let draft = null; // staged edits on the open item, saved with one button
  let busy = false;
  let narrowEdit = false; // narrow screens show the list or the editor, not both
  const files = new Map(); // version id -> the file, from the review list or a song's detail
  const details = {}; // song id -> /songs/{id}
  const titles = {}; // song id -> title, so a fix can still be named after a merge hides the song

  const isOpen = () => document.body.dataset.fix === '1';
  const t = (id) => (song(id) && song(id).title) || titles[id] || titleFromId(id);
  function remember(d) {
    if (d && d.id && d.title) titles[d.id] = d.title;
  }

  // ---------- loading ----------
  async function loadLists() {
    const [r, f] = await Promise.all([loadReview(), loadFixes()]);
    review = r;
    fixes = f;
    for (const x of r.files) {
      files.set(x.id, x);
      (x.songs || []).forEach(remember);
    }
  }
  async function loadSong(id, fresh = false) {
    if (!details[id] || fresh) {
      const d = await loadSongDetail(id);
      // A merged song's page points at the song it went into.
      details[id] = d;
      remember(d);
      for (const g of d.versions_by_kind || []) {
        for (const v of g.versions || []) {
          if (v.present === false) continue;
          files.set(v.id, v);
          (v.songs || []).forEach(remember);
        }
      }
    }
    return details[id];
  }

  // ---------- open and close ----------
  async function open(songId) {
    document.body.dataset.fix = '1';
    back = songId || back;
    tab = 'look';
    narrowEdit = !!songId;
    if (LIB.mode !== 'live') {
      el.innerHTML = `${head()}<div class="fx-off"><h2>Fixing needs the library server</h2><p>Start it on the Mac (<code>uv run djmap serve</code> in <code>server/</code>), then reload this page. The sample library cannot be fixed.</p></div>`;
      wireHead();
      return;
    }
    el.innerHTML = `${head()}<div class="fx-off"><p>Reading what needs a look…</p></div>`;
    wireHead();
    try {
      await loadLists();
      if (songId) {
        await loadSong(songId, true);
        sel = { type: 'song', id: songId };
      } else if (!sel && review.files.length) {
        sel = { type: 'file', id: review.files[0].id };
      }
      draft = null;
      render();
    } catch (e) {
      const old = /^404/.test(String(e.message || ''));
      el.innerHTML = old
        ? `${head()}<div class="fx-off"><h2>The library server needs a restart</h2><p>It was started before the fix screen existed. Stop it (Ctrl-C where it runs), start it again with <code>uv run djmap serve</code> in <code>server/</code>, then tap Fix again.</p></div>`
        : `${head()}<div class="fx-off"><h2>The library server did not answer</h2><p>${esc(e.message || e)}</p></div>`;
      wireHead();
    }
  }
  function close() {
    if (!isOpen()) return;
    delete document.body.dataset.fix;
    toastEl.hidden = true;
    let id = back;
    while (id && !song(id) && details[id] && details[id].merged_into) id = details[id].merged_into;
    onClose(id && song(id) ? id : null);
  }

  // ---------- after a fix: read everything again ----------
  async function apply(fix, said) {
    if (busy) return null;
    busy = true;
    el.classList.add('busy');
    try {
      const batch = await sendFix(fix);
      await reloadLibrary();
      for (const k of Object.keys(details)) delete details[k];
      await loadLists();
      if (sel && sel.type === 'song') {
        // merged away: follow it to the song it went into
        const d = await loadSong(sel.id, true);
        if (d.merged_into) {
          sel = { type: 'song', id: d.merged_into };
          await loadSong(sel.id, true);
        }
      }
      if (back) await loadSong(back, true).catch(() => {});
      draft = null;
      render();
      toast(said, batch.id);
      return batch;
    } catch (e) {
      toast(`Not saved: ${String(e.message || e).replace(/^\d+ /, '').slice(0, 120)}`);
      return null;
    } finally {
      busy = false;
      el.classList.remove('busy');
    }
  }
  async function undo(id) {
    if (busy) return;
    busy = true;
    try {
      await undoFix(id);
      await reloadLibrary();
      for (const k of Object.keys(details)) delete details[k];
      await loadLists();
      if (sel && sel.type === 'song') await loadSong(sel.id, true).catch(() => { sel = null; });
      if (sel && sel.type === 'file' && !files.has(sel.id)) sel = null;
      draft = null;
      render();
      toast('Undone');
    } catch (e) {
      toast(`Could not undo: ${String(e.message || e).slice(0, 100)}`);
    } finally {
      busy = false;
    }
  }

  let toastTimer = 0;
  function toast(text, undoId) {
    toastEl.innerHTML = `<span>${esc(text)}</span>${undoId ? '<button>Undo</button>' : ''}`;
    toastEl.hidden = false;
    const b = toastEl.querySelector('button');
    if (b) b.onclick = () => { toastEl.hidden = true; undo(undoId); };
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { toastEl.hidden = true; }, undoId ? 6000 : 3000);
  }

  // ---------- drawing ----------
  function head() {
    const name = back && song(back) ? song(back).title : null;
    return `<div class="fx-head">
      <button class="fx-back">‹ ${name ? esc(name) : 'Song page'}</button>
      <h1>Fix what was read wrong</h1>
      ${narrowEdit && review.total ? `<button class="fx-tolist">Needs a look <b>${review.total}</b></button>` : ''}
    </div>`;
  }
  function wireHead() {
    el.querySelector('.fx-back').onclick = close;
  }

  function render() {
    const scrollList = el.querySelector('.fx-items');
    const keepList = scrollList ? scrollList.scrollTop : 0;
    el.innerHTML = `${head()}
      <div class="fx-cols${narrowEdit ? ' editing' : ''}">
        <aside class="fx-list">
          <div class="fx-tabs">
            <button data-tab="look" class="${tab === 'look' ? 'on' : ''}">Needs a look <b>${review.total}</b></button>
            <button data-tab="mine" class="${tab === 'mine' ? 'on' : ''}">Your fixes <b>${fixes.length}</b></button>
          </div>
          <div class="fx-items">${tab === 'look' ? lookList() : mineList()}</div>
        </aside>
        <main class="fx-edit">${editor()}</main>
      </div>`;
    wireHead();
    el.querySelector('.fx-items').scrollTop = keepList;
    el.querySelectorAll('.fx-tabs button').forEach((b) => {
      b.onclick = () => { tab = b.dataset.tab; render(); };
    });
    el.querySelectorAll('.fx-it[data-file]').forEach((r) => {
      r.onclick = () => select({ type: 'file', id: +r.dataset.file });
    });
    el.querySelectorAll('.fx-undo').forEach((b) => {
      b.onclick = (e) => { e.stopPropagation(); undo(+b.dataset.id); };
    });
    wireEditor();
  }

  async function select(s) {
    sel = s;
    draft = null;
    narrowEdit = true;
    if (s.type === 'song') {
      try { await loadSong(s.id); } catch { /* drawn with what is known */ }
    }
    render();
    const ed = el.querySelector('.fx-edit');
    if (ed) ed.scrollTop = 0;
  }

  function lookList() {
    if (!review.total) return '<p class="fx-empty">Nothing needs a look. Every file is read the way you want it.</p>';
    return review.reasons.filter((r) => r.count).map((r) => `
      <h4>${esc(r.label)} <span>${r.count}</span></h4>
      ${review.files.filter((f) => f.reason === r.id).map((f) => fileRow(f)).join('')}`).join('');
  }
  function fileRow(f) {
    const ss = f.songs || [];
    const twin = review.files.some((x) => x.id !== f.id && x.name === f.name);
    const read = `${ss.length ? `read as ${songsRead(f)}` : 'no songs yet'}${twin ? ` · in ${folderOf(f.path)}` : ''}`;
    const on = sel && sel.type === 'file' && sel.id === f.id;
    return `<div class="fx-it${on ? ' on' : ''}" data-file="${f.id}">
      ${fileTile(f, 'fx-cv')}
      <div class="fx-it-t"><div class="n">${esc(f.name)}</div><div class="by"><b>${esc(cap(f.kind))}</b> · ${esc(read)}</div></div>
    </div>`;
  }

  function describe(b) {
    const q = b.request || {};
    const fileRow = (b.rows || []).find((r) => r.target === 'version');
    const file = fileRow ? fileLabel(fileRow.key) : 'a file';
    switch (b.type) {
      case 'merge': return `Merged ${t(q.song_id)} into ${t(q.into_song_id)}`;
      case 'split': return `${plural((q.version_ids || []).length, 'file')} of ${t(q.song_id)} now hold ${(q.new_song || {}).title || 'a new song'}`;
      case 'set_songs': return (q.song_ids || []).length
        ? `${file}: ${(q.song_ids || []).map(t).join(', ')}`
        : `${file}: no songs`;
      case 'set_version':
        if ('review' in q && Object.keys(q).length === 3) return `${file} looks right`;
        if (q.kind) return `${file} is ${/^[aeiou]/.test(q.kind) ? 'an' : 'a'} ${q.kind}`;
        return `${file} fixed`;
      case 'set_song': {
        const what = ['title', 'artists', 'year', 'style'].filter((k) => k in q)
          .map((k) => ({ title: 'name', artists: 'artist', year: 'year', style: 'genre' })[k]);
        return `${q.title || t(q.song_id)}: ${what.join(', ')} changed`;
      }
      default: return b.type;
    }
  }
  function mineList() {
    if (!fixes.length) return '<p class="fx-empty">No fixes yet. Each one shows here, newest first, with undo.</p>';
    return fixes.map((b) => `<div class="fx-it fx-mine">
      <div class="fx-it-t"><div class="n">${esc(describe(b))}</div><div class="by">${esc(ago(Date.parse(b.created_at.replace(' ', 'T') + (/[zZ+]/.test(b.created_at) ? '' : 'Z'))))}</div></div>
      <button class="fx-undo" data-id="${b.id}">Undo</button>
    </div>`).join('');
  }

  function editor() {
    if (!sel) return '<div class="fx-pick"><p>Pick a file on the left, or open a song and tap Fix.</p></div>';
    return sel.type === 'file' ? fileEditor(files.get(sel.id)) : songEditor(details[sel.id]);
  }

  // ---------- one file ----------
  function fileEditor(f) {
    if (!f) return '<div class="fx-pick"><p>That file is no longer in the library.</p></div>';
    const reason = review.reasons.find((r) => r.id === f.reason);
    if (!draft) draft = { songs: (f.songs || []).map((s) => ({ id: s.id, title: s.title })), open: null, swap: null };
    const saved = (f.songs || []).map((s) => s.id).join('|');
    const changed = draft.songs.map((s) => s.id).join('|') !== saved;
    const isSet = f.kind === 'mix' || !(f.songs || []).length;
    const mins = f.duration_s ? `${Math.floor(f.duration_s / 60)}:${String(Math.round(f.duration_s % 60)).padStart(2, '0')}` : null;
    const facts = [f.made_by && `by ${f.made_by}`, f.bpm && `${Math.round(f.bpm)} BPM`, mins].filter(Boolean).join(' · ');
    return `
      <div class="fx-card">
        ${fileTile(f, 'fx-hcv')}
        <div class="fx-card-t">
          <div class="chip">${esc(reason ? reason.label : cap(f.kind))}</div>
          <h2>${esc(f.name)}</h2>
          ${facts ? `<p class="fx-sub">${esc(facts)}</p>` : ''}
          <p class="fx-file">${f.name !== f.file_name ? `${esc(f.file_name)}<br>` : ''}in ${esc(folderOf(f.path))}</p>
        </div>
      </div>
      ${f.review ? `<p class="fx-note"><span>The name reader was unsure</span>${esc(f.review)}</p>` : ''}

      <section>
        <h3>${isSet ? 'Tracklist, in order' : 'Songs in this file'} <span>${draft.songs.length}</span></h3>
        ${draft.songs.length ? `<ol class="fx-songs">${draft.songs.map((s, i) => songRow(s, i, f, changed)).join('')}</ol>` : `<p class="fine">${isSet ? 'No tracklist yet. Add the songs in the order they play.' : 'No song yet.'}</p>`}
        <div class="fx-find" data-find="add"></div>
        ${changed ? `<div class="fx-save"><button class="fx-primary" data-act="save-songs">Save ${isSet ? 'tracklist' : 'songs'}</button><button class="fx-ghost" data-act="reset-songs">Cancel</button></div>` : ''}
      </section>

      <section>
        <h3>What kind of file</h3>
        <div class="fx-kinds">${KINDS.map((k) => `<button data-kind="${k}" class="${f.kind === k ? 'on' : ''}">${cap(k)}</button>`).join('')}</div>
      </section>

      ${f.review ? `<div class="fx-foot">
        <button class="fx-primary fx-done">${changed ? 'Save and mark it right' : 'It looks right now'}</button>
        <span>Takes it off the list. Undo any time.</span>
      </div>` : ''}`;
  }
  function songRow(s, i, f, changed) {
    const x = song(s.id);
    const who = x ? x.artist : '';
    const open = draft.open === i;
    const n = draft.songs.length;
    const inFile = (f.songs || []).some((y) => y.id === s.id);
    return `<li class="${open ? 'open' : ''}" data-i="${i}">
      <div class="fx-row" data-act="toggle">
        <span class="no">${i + 1}</span>
        ${tile(s.id, s.title, 'fx-scv')}
        <div class="fx-it-t"><div class="n">${esc(s.title)}</div><div class="by">${who && who !== 'Unknown artist' ? esc(who) : '<em>no artist</em>'}</div></div>
        <span class="fx-more">${open ? '−' : '•••'}</span>
      </div>
      ${open ? `<div class="fx-acts">
        ${i > 0 ? '<button data-act="up">Move up</button>' : ''}
        ${i < n - 1 ? '<button data-act="down">Move down</button>' : ''}
        <button data-act="swap">It's a different song</button>
        <button data-act="song">Fix this song</button>
        <button data-act="rm" class="warn">Remove</button>
      </div>
      ${draft.swap === i ? `<div class="fx-find" data-find="swap"></div>${!inFile || changed ? '<p class="fine">A new song can be made here once the list above is saved.</p>' : ''}` : ''}` : ''}
    </li>`;
  }

  // ---------- one song ----------
  const songWas = (d) => ({
    title: d.title, artists: (d.artists || []).join(', '), year: d.year ? String(d.year) : '',
    style: (song(d.id) ? song(d.id).genre : d.style) || '',
  });
  const songChanged = (d) => {
    const was = songWas(d);
    return Object.keys(was).some((k) => (draft[k] || '') !== was[k]);
  };
  function songEditor(d) {
    if (!d) return '<div class="fx-pick"><p>That song is no longer in the library.</p></div>';
    const s = song(d.id);
    const g = s ? tint(s) : genreOf(d.style);
    const vs = (d.versions_by_kind || []).flatMap((x) => x.versions).filter((v) => v.present !== false);
    if (!draft) draft = { ...songWas(d), picked: new Set(), merge: null };
    const changed = songChanged(d);
    const nPicked = draft.picked.size;
    return `
      <div class="fx-card" style="--c:${rgba(g.rgb)}">
        ${tile(d.id, d.title, 'fx-hcv')}
        <div class="fx-card-t">
          <div class="chip">${esc(g.name || 'Song')}</div>
          <h2>${esc(d.title)}</h2>
          <p class="fx-sub">${esc((d.artists || []).join(', ') || 'No artist')}${d.year ? ` · ${d.year}` : ''} · ${plural(vs.length, 'file')}</p>
        </div>
      </div>

      <section>
        <h3>Name and details</h3>
        <div class="fx-fields">
          <label><span>Title</span><input data-f="title" value="${esc(draft.title)}" autocomplete="off" spellcheck="false"></label>
          <label><span>Artists</span><input data-f="artists" value="${esc(draft.artists)}" placeholder="Comma between artists" autocomplete="off" spellcheck="false"></label>
          <label class="yr"><span>Year</span><input data-f="year" value="${esc(draft.year)}" inputmode="numeric" maxlength="4" autocomplete="off"></label>
        </div>
        <div class="fx-genres">${GENRES.map((x) => `<button data-genre="${x.id}" class="${draft.style === x.id ? 'on' : ''}" style="--gc:${rgba(genreOf(x.id).rgb)}">${esc(x.name)}</button>`).join('')}</div>
        ${changed ? '<div class="fx-save"><button class="fx-primary" data-act="save-song">Save</button><button class="fx-ghost" data-act="reset-song">Cancel</button></div>' : ''}
      </section>

      <section>
        <h3>Files <span>${vs.length}</span></h3>
        <p class="fine">Tap a file to fix it. Tick the ones that hold a different song to split them off.</p>
        <ul class="fx-files">${vs.map((v) => `<li data-file="${v.id}" class="${draft.picked.has(v.id) ? 'picked' : ''}">
          <button class="fx-ck" data-pick="${v.id}" aria-label="Tick">${draft.picked.has(v.id) ? '✓' : ''}</button>
          <div class="fx-row" data-open="${v.id}">
            <span class="k">${esc(cap(v.kind))}</span>
            <div class="fx-it-t"><div class="n">${esc(v.name)}</div>${v.made_by ? `<div class="by">${esc(v.made_by)}</div>` : ''}</div>
            ${v.review ? '<span class="fx-flag" title="Needs a look">!</span>' : ''}<span class="fx-more">›</span>
          </div>
        </li>`).join('')}</ul>
        ${nPicked ? `<div class="fx-split">
          <p>${plural(nPicked, 'ticked file holds', 'ticked files hold')} a different song. Which one?</p>
          <div class="fx-find" data-find="split"></div>
        </div>` : ''}
      </section>

      <section>
        <h3>Same song as another?</h3>
        <p class="fine">Merging moves this song's files, lines and plays into the other one, and hides this one.</p>
        ${draft.merge ? `<div class="fx-confirm">
          <p>Merge <b>${esc(d.title)}</b> into <b>${esc(draft.merge.title)}</b>${draft.merge.by ? ` (${esc(draft.merge.by)})` : ''}?</p>
          <button class="fx-primary" data-act="merge">Merge</button><button class="fx-ghost" data-act="no-merge">Cancel</button>
        </div>` : '<div class="fx-find" data-find="merge"></div>'}
      </section>`;
  }

  // ---------- search inside the editor: add a song, swap one, merge into one, split to one ----------
  function finder(box, { placeholder, exclude = new Set(), onPick, onCreate }) {
    box.innerHTML = `<input type="search" placeholder="${esc(placeholder)}" autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false"><div class="fx-res" hidden></div>`;
    const input = box.querySelector('input');
    const res = box.querySelector('.fx-res');
    let asked = 0, timer = 0, hits = [];
    const draw = (q) => {
      const rows = hits.map((h, i) => `<div class="fx-hit" data-i="${i}">${tile(h.id, h.title, 'fx-scv')}<div class="fx-it-t"><div class="n">${esc(h.title)}</div><div class="by">${esc((h.artists || []).join(', ') || 'no artist')} · ${plural(h.version_count || 0, 'file')}</div></div></div>`);
      if (onCreate && q) {
        rows.push(`<div class="fx-hit fx-new" data-new="1"><div class="fx-scv none fx-plus">+</div><div class="fx-it-t"><div class="n">New song “${esc(q)}”</div><div class="by">Not in your library yet</div></div></div>`);
      }
      res.innerHTML = rows.join('') || '<div class="fx-nohit">No song matches</div>';
      res.hidden = false;
    };
    input.addEventListener('input', () => {
      const q = input.value.trim();
      clearTimeout(timer);
      if (!q) { res.hidden = true; return; }
      const n = ++asked;
      timer = setTimeout(async () => {
        try {
          const d = await searchApi(q);
          if (n !== asked) return;
          hits = (d.songs || []).filter((h) => !exclude.has(h.id)).slice(0, 6);
          hits.forEach(remember);
        } catch { hits = []; }
        draw(q);
      }, 160);
    });
    res.addEventListener('pointerdown', (e) => {
      const row = e.target.closest('.fx-hit');
      if (!row) return;
      e.preventDefault();
      res.hidden = true;
      if (row.dataset.new) onCreate(input.value.trim());
      else onPick(hits[+row.dataset.i]);
    });
    return input;
  }

  // A new song's artist, asked right where it was named.
  function askArtist(box, title, onDone) {
    box.innerHTML = `<div class="fx-newsong">
      <p>New song <b>${esc(title)}</b>. Who is it by?</p>
      <input type="text" placeholder="Artist, comma between several" autocomplete="off" spellcheck="false">
      <button class="fx-primary">Make it</button><button class="fx-ghost">Cancel</button>
    </div>`;
    const input = box.querySelector('input');
    input.focus();
    const [ok, no] = box.querySelectorAll('button');
    const go = () => onDone({ title, artists: splitArtists(input.value) });
    ok.onclick = go;
    input.onkeydown = (e) => { if (e.key === 'Enter') go(); };
    no.onclick = () => render();
  }

  function wireEditor() {
    const ed = el.querySelector('.fx-edit');
    const tl = el.querySelector('.fx-tolist');
    if (tl) tl.onclick = () => { narrowEdit = false; render(); };
    if (!sel) return;
    if (sel.type === 'file') wireFile(ed, files.get(sel.id));
    else wireSong(ed, details[sel.id]);
  }

  function wireFile(ed, f) {
    if (!f) return;
    const saveSongs = () => apply({ type: 'set_songs', version_id: f.id, song_ids: draft.songs.map((s) => s.id) },
      draft.songs.length ? `${f.kind === 'mix' ? 'Tracklist' : 'Songs'} saved: ${draft.songs.map((s) => s.title).join(', ')}` : 'Songs cleared');
    ed.querySelectorAll('.fx-kinds button').forEach((b) => {
      b.onclick = () => {
        if (b.dataset.kind === f.kind) return;
        apply({ type: 'set_version', version_id: f.id, kind: b.dataset.kind }, `Marked ${cap(b.dataset.kind).toLowerCase()}`);
      };
    });
    ed.querySelectorAll('.fx-songs li').forEach((li) => {
      const i = +li.dataset.i;
      li.querySelectorAll('[data-act]').forEach((b) => {
        b.onclick = () => {
          const a = b.dataset.act;
          const S = draft.songs;
          if (a === 'toggle') { draft.open = draft.open === i ? null : i; draft.swap = null; }
          if (a === 'up' && i > 0) { [S[i - 1], S[i]] = [S[i], S[i - 1]]; draft.open = i - 1; }
          if (a === 'down' && i < S.length - 1) { [S[i + 1], S[i]] = [S[i], S[i + 1]]; draft.open = i + 1; }
          if (a === 'rm') { S.splice(i, 1); draft.open = null; }
          if (a === 'swap') draft.swap = draft.swap === i ? null : i;
          if (a === 'song') { select({ type: 'song', id: S[i].id }); return; }
          render();
        };
      });
    });
    const add = ed.querySelector('[data-find="add"]');
    if (add) {
      finder(add, {
        placeholder: draft.songs.length ? 'Add another song' : 'Add a song',
        exclude: new Set(draft.songs.map((s) => s.id)),
        onPick: (h) => { draft.songs.push({ id: h.id, title: h.title }); draft.open = null; render(); },
      });
    }
    const swap = ed.querySelector('[data-find="swap"]');
    if (swap) {
      const i = draft.swap;
      const was = draft.songs[i];
      const saved = (f.songs || []).map((s) => s.id).join('|') === draft.songs.map((s) => s.id).join('|');
      const input = finder(swap, {
        placeholder: `Which song is it, if not ${was.title}?`,
        exclude: new Set(draft.songs.map((s) => s.id)),
        onPick: (h) => { draft.songs[i] = { id: h.id, title: h.title }; draft.swap = null; draft.open = null; render(); },
        // A song not in the library yet: split this file off the wrong song into a new one.
        onCreate: saved ? (title) => askArtist(swap, title, (nw) => apply(
          { type: 'split', song_id: was.id, version_ids: [f.id], new_song: nw },
          `${nw.title} made, and this file now holds it`)) : null,
      });
      input.focus();
    }
    const s = ed.querySelector('[data-act="save-songs"]');
    if (s) s.onclick = saveSongs;
    const r = ed.querySelector('[data-act="reset-songs"]');
    if (r) r.onclick = () => { draft = null; render(); };
    const done = ed.querySelector('.fx-done');
    if (done) {
      done.onclick = async () => {
        const i = review.files.findIndex((x) => x.id === f.id);
        const next = review.files[i + 1] || review.files[i - 1] || null;
        const changed = (f.songs || []).map((x) => x.id).join('|') !== draft.songs.map((x) => x.id).join('|');
        if (changed && !(await saveSongs())) return;
        if (await apply({ type: 'set_version', version_id: f.id, review: null }, `${fileLabel(f.file_name)} looks right`)) {
          if (next && files.has(next.id)) select({ type: 'file', id: next.id });
        }
      };
    }
  }

  function wireSong(ed, d) {
    if (!d) return;
    ed.querySelectorAll('.fx-fields input').forEach((inp) => {
      inp.addEventListener('input', () => {
        const before = !!ed.querySelector('[data-act="save-song"]');
        draft[inp.dataset.f] = inp.value;
        const after = songChanged(d);
        if (before !== after) {
          // redraw for the Save button, keeping the caret where it was
          const f = inp.dataset.f, pos = inp.selectionStart;
          render();
          const again = el.querySelector(`.fx-fields input[data-f="${f}"]`);
          if (again) { again.focus(); try { again.setSelectionRange(pos, pos); } catch { /* fine */ } }
        }
      });
      inp.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') { const b = el.querySelector('[data-act="save-song"]'); if (b) b.click(); }
      });
    });
    ed.querySelectorAll('.fx-genres button').forEach((b) => {
      b.onclick = () => { draft.style = b.dataset.genre; render(); };
    });
    const save = ed.querySelector('[data-act="save-song"]');
    if (save) {
      save.onclick = () => {
        const fix = { type: 'set_song', song_id: d.id };
        if (draft.title.trim() && draft.title.trim() !== d.title) fix.title = draft.title.trim();
        const artists = splitArtists(draft.artists);
        if (artists.join('|') !== (d.artists || []).join('|')) fix.artists = artists;
        const y = draft.year.trim() ? parseInt(draft.year, 10) : null;
        if (draft.year.trim() && !(y >= 1950 && y <= new Date().getFullYear() + 1)) { toast('The year should look like 2016'); return; }
        if ((y || null) !== (d.year || null)) fix.year = y;
        const genreNow = song(d.id) ? song(d.id).genre : d.style;
        if (draft.style && draft.style !== genreNow) fix.style = draft.style;
        if (Object.keys(fix).length === 2) { draft = null; render(); return; }
        apply(fix, `${fix.title || d.title} saved`);
      };
    }
    const reset = ed.querySelector('[data-act="reset-song"]');
    if (reset) reset.onclick = () => { draft = null; render(); };
    ed.querySelectorAll('[data-pick]').forEach((b) => {
      b.onclick = () => {
        const id = +b.dataset.pick;
        if (draft.picked.has(id)) draft.picked.delete(id); else draft.picked.add(id);
        render();
      };
    });
    ed.querySelectorAll('[data-open]').forEach((r) => {
      r.onclick = () => select({ type: 'file', id: +r.dataset.open });
    });
    const split = ed.querySelector('[data-find="split"]');
    if (split) {
      const ids = [...draft.picked];
      finder(split, {
        placeholder: 'A new song, or one already in your library',
        exclude: new Set([d.id]),
        // Already in the library: each ticked file gets that song in place of this one.
        onPick: async (h) => {
          for (const vid of ids) {
            const f = files.get(vid);
            const songIds = (f.songs || []).map((x) => (x.id === d.id ? h.id : x.id));
            const ok = await apply({ type: 'set_songs', version_id: vid, song_ids: [...new Set(songIds)] },
              `${plural(ids.length, 'file')} moved to ${h.title}`);
            if (!ok) return;
          }
        },
        onCreate: (title) => askArtist(split, title, (nw) => apply(
          { type: 'split', song_id: d.id, version_ids: ids, new_song: { ...nw, style: draft.style || undefined } },
          `${nw.title} made from ${plural(ids.length, 'file')}`)),
      });
    }
    const merge = ed.querySelector('[data-find="merge"]');
    if (merge) {
      finder(merge, {
        placeholder: 'Find the song it is the same as',
        exclude: new Set([d.id]),
        onPick: (h) => { draft.merge = { id: h.id, title: h.title, by: (h.artists || []).join(', ') }; render(); },
      });
    }
    const m = ed.querySelector('[data-act="merge"]');
    if (m) m.onclick = () => apply({ type: 'merge', song_id: d.id, into_song_id: draft.merge.id }, `Merged into ${draft.merge.title}`);
    const nm = ed.querySelector('[data-act="no-merge"]');
    if (nm) nm.onclick = () => { draft.merge = null; render(); };
  }

  // Search on the fix screen opens a song to fix.
  function openSong(id) {
    select({ type: 'song', id });
  }

  return { open, close, openSong, isOpen };
}
