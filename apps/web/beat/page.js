// page.js: the beat line lab. One line pulsing to the beat, and the numbers behind it.

import { createBeat } from './beat-mic.js';
import { createTracker } from './beat-core.js';
import { synthSong } from './synth.js';

const $ = (id) => document.getElementById(id);
const dots = [...document.querySelectorAll('#dots i')];
const cv = $('cv');
const g = cv.getContext('2d');

const beat = createBeat({
  bpm: +$('bpm').value,
  onBeat(b) {
    dots.forEach((d, i) => {
      d.classList.toggle('on', i === b.inBar);
      d.classList.toggle('one', i === 0);
    });
  },
});

// ---------- controls ----------
$('bpm').addEventListener('change', () => {
  const v = +$('bpm').value;
  if (v >= 60 && v <= 200) beat.setBpm(v);
});
$('mode').addEventListener('change', () => beat.setMode($('mode').value));
$('mic').addEventListener('click', async () => {
  const st = beat.status();
  if (st.mic) {
    beat.stopMic();
    $('mic').textContent = 'Start mic';
    return;
  }
  try {
    await beat.startMic();
    $('mic').textContent = 'Stop mic';
    say('Listening. Play the song; the line locks on its own for reggaeton. For salsa and merengue, tap on the 1.');
  } catch (e) {
    say(window.isSecureContext
      ? `No microphone: ${e.message || e}`
      : 'No microphone: the page needs https (or localhost). Open it through apps/web/beat/serve.py.');
  }
});
const tapEl = $('tap');
tapEl.addEventListener('pointerdown', (e) => {
  e.preventDefault();
  beat.tap(e.timeStamp || performance.now());
  tapEl.classList.add('hit');
  setTimeout(() => tapEl.classList.remove('hit'), 90);
});
$('cal').addEventListener('click', () => {
  const v = beat.calibrate();
  if (v != null) say(`Latency correction now ${Math.round(v)} ms.`);
});
$('release').addEventListener('click', () => {
  beat.release();
  say('Tap forgotten: the mic decides on its own again.');
});
function say(t) { $('msg').textContent = t; }

// ---------- the line ----------
function resize() {
  const r = cv.getBoundingClientRect();
  const dpr = Math.min(window.devicePixelRatio || 1, 3);
  cv.width = Math.round(r.width * dpr);
  cv.height = Math.round(r.height * dpr);
  g.setTransform(dpr, 0, 0, dpr, 0, 0);
}
addEventListener('resize', resize);
resize();

function draw() {
  const r = cv.getBoundingClientRect();
  const W = r.width;
  const H = r.height;
  g.clearRect(0, 0, W, H);
  const p = beat.phase();
  const st = beat.status();
  const f = p.frac;
  const env = Math.exp(-f * 6.5); // sharp on the beat, then decays
  const amp = p.inBar === 0 ? 1 : 0.62; // the 1 hits harder
  const x0 = W * 0.06;
  const x1 = W * 0.94;
  const y = H * 0.45;
  const grad = g.createLinearGradient(x0, 0, x1, 0);
  grad.addColorStop(0, '#38bdf8');
  grad.addColorStop(0.5, '#a78bfa');
  grad.addColorStop(1, '#fb7185');
  // how sure: a dimmer line when the beat is a guess
  const sure = p.source === 'mic' ? 0.55 + 0.45 * st.confidence : p.source === 'tap' ? 0.8 : 0.35;
  g.globalAlpha = sure;
  g.strokeStyle = grad;
  g.lineCap = 'round';
  g.shadowColor = '#a78bfa';
  g.shadowBlur = 8 + 30 * env * amp;
  g.lineWidth = 3 + 14 * env * amp;
  g.beginPath();
  // a packet leaves the left end on each beat and reaches the right end as the next one lands
  const steps = 160;
  for (let i = 0; i <= steps; i++) {
    const u = i / steps;
    const d = u - f;
    const bump = Math.exp(-(d * d) / 0.004) * 18 * amp;
    const carrier = Math.sin((u - f) * Math.PI * 2 * 2) * 2.5;
    const yy = y - bump - carrier;
    const xx = x0 + (x1 - x0) * u;
    if (i === 0) g.moveTo(xx, yy);
    else g.lineTo(xx, yy);
  }
  g.stroke();
  g.globalAlpha = 1;
  g.shadowBlur = 0;
  // the source, small, under the line
  g.fillStyle = '#8a90a6';
  g.font = '14px -apple-system, system-ui, sans-serif';
  g.textAlign = 'center';
  const label = p.source === 'mic' ? (st.anchored ? 'mic, held on your tap' : 'mic') : p.source === 'tap' ? 'your taps' : 'BPM only, not lined up';
  g.fillText(label, W / 2, y + 48);

  // readout
  $('r-src').textContent = p.source;
  $('r-src').className = p.source === 'mic' ? 'ok' : p.source === 'tap' ? 'warn' : 'bad';
  $('r-conf').textContent = st.mic ? `${Math.round(st.confidence * 100)}%` : '-';
  $('r-conf').className = !st.mic ? '' : st.confidence > 0.6 ? 'ok' : st.confidence > 0.3 ? 'warn' : 'bad';
  $('r-bpm').textContent = st.mic && st.locked ? st.bpm.toFixed(1) : '-';
  $('r-uses').textContent = st.uses || '-';
  const e = st.tapErrorMs;
  $('r-err').textContent = e == null ? (st.taps ? `${st.taps} taps…` : '-') : `${e > 0 ? '+' : ''}${Math.round(e)} ms`;
  $('r-err').className = e == null ? '' : Math.abs(e) <= 30 ? 'ok' : Math.abs(e) <= 60 ? 'warn' : 'bad';
  $('r-lat').textContent = `${Math.round(st.latencyMs)} ms`;
  $('cal').disabled = !(st.locked && e != null);
  $('release').disabled = !st.anchored;
  requestAnimationFrame(draw);
}
requestAnimationFrame(draw);

// ---------- self-test: the core on synthetic songs, no mic ----------
$('self').addEventListener('click', () => {
  $('self').disabled = true;
  $('selftest').textContent = 'Running…';
  setTimeout(() => {
    const lines = [];
    for (const style of ['salsa', 'merengue']) {
      const song = synthSong(style, { sampleRate: 48000, seconds: 40, seed: 3 });
      for (const withTap of [false, true]) {
        const r = runOnce(song, withTap);
        lines.push(`${style.padEnd(9)} ${withTap ? 'one tap ' : 'mic only'}  lock ${r.lock == null ? 'none' : r.lock.toFixed(1) + ' s'}  median ${r.med == null ? '-' : r.med.toFixed(0) + ' ms'}  within 30 ms ${r.w30 == null ? '-' : Math.round(r.w30 * 100) + '%'}`);
      }
    }
    $('selftest').textContent = lines.join('\n') + '\n(mic only: salsa and merengue lock half a beat off; one tap fixes it)';
    $('self').disabled = false;
  }, 30);
});

function runOnce(song, withTap) {
  const tr = createTracker({ sampleRate: song.sampleRate, bpm: song.bpm });
  const x = song.samples;
  const beats = song.beats;
  const errs = [];
  let lock = null;
  let bi = 0;
  let tapped = !withTap;
  for (let i = 0; i < x.length; i += 128) {
    tr.push(x.subarray(i, i + 128));
    const now = tr.time;
    if (!tapped && now >= 4) {
      let tb = beats[0];
      for (const b of beats) if (b <= now) tb = b;
      tr.anchor(tb + 0.015);
      tapped = true;
    }
    while (bi < beats.length && beats[bi] <= now) {
      const st = tr.state();
      if (lock == null && st.locked) lock = st.lockedAt;
      if (lock != null) {
        const P = beats[bi + 1] ? beats[bi + 1] - beats[bi] : 60 / song.bpm;
        let e = tr.nearestBeat(beats[bi]) - beats[bi];
        e -= Math.round(e / P) * P;
        errs.push(Math.abs(e));
      }
      bi++;
    }
  }
  errs.sort((a, b) => a - b);
  return {
    lock,
    med: errs.length ? errs[errs.length >> 1] * 1000 : null,
    w30: errs.length ? errs.filter((e) => e <= 0.03).length / errs.length : null,
  };
}
