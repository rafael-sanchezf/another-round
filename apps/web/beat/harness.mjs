// harness.mjs: run beat-core.js over real songs and synthetic ones, score it against the truth.
//
//   node apps/web/beat/harness.mjs              # the test set, writes data/beat/results.json
//   node apps/web/beat/harness.mjs --check-grid # where the kick sits against Rekordbox's grid
//
// Real songs are read in place from ~/Music/DJ and decoded by macOS afconvert to a temporary WAV
// in data/beat/tmp, deleted right after. Truth for them is Rekordbox's own beat grid, read from
// copies of its analysis files (data/beat/grids.json, made by read_grids.py). Truth for the
// synthetic salsa and merengue is the grid they were built on (synth.js).
//
// Each song is listened to from three starting points, 45 seconds each, as if the iPad started
// listening mid-song. Conditions: clean (the file as is), noisy (a loud room: reverb, a phone mic's
// bass roll-off, crowd chatter 6 dB under the music, claps and shouts), and pitch +3% (the deck
// sped up 3% while the app still holds the track's own BPM).

import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createTracker, MODES } from './beat-core.js';
import { synthSong, biquad } from './synth.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, '../../..');
const DATA = path.join(ROOT, 'data', 'beat');
const TMP = path.join(DATA, 'tmp');
const MUSIC = path.join(os.homedir(), 'Music', 'DJ');
const SR = 48000;
const SEG = 45;
const MP3_SHIFT = 0.015;

export const SONGS = [
  { id: 'gasolina', genre: 'reggaeton', file: "Gasolina (Luigi Beltr†n 'Llegamos a la Disco' Intro Edit).mp3" },
  { id: 'te-felicito', genre: 'reggaeton', file: 'Te Felicito (Luigi Beltr†n Extended Edit).mp3' },
  { id: 'party', genre: 'reggaeton', file: 'Party (Luigi Beltr†n Party Starter).mp3' },
  // Rekordbox's grid on this file sits 45-55 ms after the onsets in every band, ~40 ms later than
  // on his other MP3s (gridone check, 2026-12-02): scored against the grid moved 40 ms earlier
  { id: 'volvi-yonaguni', genre: 'bachata x reggaeton', file: 'Volví x Yonaguni Mashup, Aventura,Bad Bunny, SIMONET (EXTENDED).mp3', gridFixMs: -40 },
  { id: 'ultra-solo-house', genre: 'house remix', file: 'Ultra Soloq Remix Conrado & Lucas Cash.wav' },
  { id: 'salsa-synth', genre: 'salsa (synthetic)', synth: 'salsa', seed: 11 },
  { id: 'salsa-dura-synth', genre: 'salsa (synthetic)', synth: 'salsaDura', seed: 23 },
  { id: 'merengue-synth', genre: 'merengue (synthetic)', synth: 'merengue', seed: 37 },
  { id: 'merengue-tipico-synth', genre: 'merengue (synthetic)', synth: 'merengueTipico', seed: 41 },
];

// ---------- audio in ----------
const nfc = (s) => s.normalize('NFC');
let fileIndex = null;
function findFile(name) {
  if (!fileIndex) {
    fileIndex = new Map();
    const walk = (d) => {
      for (const e of fs.readdirSync(d, { withFileTypes: true })) {
        const p = path.join(d, e.name);
        if (e.isDirectory()) walk(p);
        else if (!fileIndex.has(nfc(e.name))) fileIndex.set(nfc(e.name), p);
      }
    };
    walk(MUSIC);
  }
  return fileIndex.get(nfc(name));
}

export function decode(file) {
  fs.mkdirSync(TMP, { recursive: true });
  const tmp = path.join(TMP, `decode-${process.pid}-${Date.now()}.wav`);
  try {
    execFileSync('afconvert', ['-f', 'WAVE', '-d', `LEF32@${SR}`, '-c', '1', file, tmp], { stdio: 'pipe' });
    return readWavF32(fs.readFileSync(tmp));
  } finally {
    fs.rmSync(tmp, { force: true });
  }
}

function readWavF32(buf) {
  let p = 12;
  let fmt = null;
  while (p + 8 <= buf.length) {
    const id = buf.toString('ascii', p, p + 4);
    const size = buf.readUInt32LE(p + 4);
    const body = p + 8;
    if (id === 'fmt ') fmt = { format: buf.readUInt16LE(body), ch: buf.readUInt16LE(body + 2), sr: buf.readUInt32LE(body + 4), bits: buf.readUInt16LE(body + 14) };
    if (id === 'data') {
      if (!fmt || fmt.bits !== 32 || fmt.ch !== 1) throw new Error('expected mono float32 WAV');
      const n = Math.floor(Math.min(size, buf.length - body) / 4);
      const out = new Float32Array(n);
      for (let i = 0; i < n; i++) out[i] = buf.readFloatLE(body + i * 4);
      return out;
    }
    p = body + size + (size & 1);
  }
  throw new Error('no data chunk');
}

let grids = null;
function gridFor(name) {
  if (!grids) grids = JSON.parse(fs.readFileSync(path.join(DATA, 'grids.json'), 'utf8'));
  const g = grids.find((x) => nfc(x.name) === nfc(name));
  if (!g) throw new Error(`no Rekordbox grid for ${name}`);
  return g;
}

export function loadSong(s) {
  if (s.synth) {
    const song = synthSong(s.synth, { sampleRate: SR, seconds: 150, seed: s.seed });
    return { samples: song.samples, beats: song.beats, bpm: song.bpm };
  }
  const file = findFile(s.file);
  if (!file) throw new Error(`not found in ~/Music/DJ: ${s.file}`);
  const g = gridFor(s.file);
  const bpm = g.bpm[Math.floor(g.bpm.length / 2)];
  return { samples: decode(file), beats: Float64Array.from(g.t), bpm, file };
}

// ---------- a loud room ----------
function rngf(seed) {
  let x = seed >>> 0 || 1;
  return () => { x ^= x << 13; x >>>= 0; x ^= x >> 17; x ^= x << 5; x >>>= 0; return x / 4294967296; };
}

export function roomify(src, sr, seed = 5) {
  const rand = rngf(seed);
  const n = src.length;
  const rms = (a) => { let s = 0; for (let i = 0; i < a.length; i += 7) s += a[i] * a[i]; return Math.sqrt(s / Math.ceil(a.length / 7)); };
  // reverb: four combs and two all-passes, RT60 0.8 s, about as loud as the direct sound
  const rt = 0.8;
  const wet = new Float32Array(n);
  for (const ms of [29.7, 37.1, 41.1, 43.7]) {
    const d = Math.round((ms / 1000) * sr);
    const g = Math.pow(10, (-3 * (ms / 1000)) / rt);
    const buf = new Float32Array(d);
    let j = 0;
    for (let i = 0; i < n; i++) {
      const y = buf[j];
      buf[j] = src[i] + g * y;
      wet[i] += y;
      j = j + 1 === d ? 0 : j + 1;
    }
  }
  for (const ms of [5, 1.7]) {
    const d = Math.round((ms / 1000) * sr);
    const buf = new Float32Array(d);
    let j = 0;
    for (let i = 0; i < n; i++) {
      const bv = buf[j];
      const x = wet[i] + 0.7 * bv;
      wet[i] = bv - 0.7 * x;
      buf[j] = x;
      j = j + 1 === d ? 0 : j + 1;
    }
  }
  const out = new Float32Array(n);
  const wg = (0.9 * rms(src)) / (rms(wet) + 1e-9);
  for (let i = 0; i < n; i++) out[i] = src[i] + wg * wet[i];
  // the phone mic: little below 90 Hz, soft above 12 kHz
  const hp1 = biquad('hp', 90, sr), hp2 = biquad('hp', 90, sr), lp = biquad('lp', 12000, sr);
  for (let i = 0; i < n; i++) out[i] = lp(hp2(hp1(out[i])));
  // the crowd: six voices of chatter plus a rumble, 6 dB under the music
  const noise = new Float32Array(n);
  for (let v = 0; v < 6; v++) {
    const bh = biquad('hp', 250 + rand() * 200, sr), bl = biquad('lp', 2500 + rand() * 1500, sr);
    let env = 0, target = 0, next = 0;
    for (let i = 0; i < n; i++) {
      if (i >= next) { target = rand() < 0.7 ? 0.3 + rand() : 0; next = i + Math.round(sr * (0.08 + rand() * 0.25)); }
      env += 0.002 * (target - env);
      noise[i] += env * bl(bh(rand() * 2 - 1));
    }
  }
  const rl = biquad('lp', 400, sr);
  for (let i = 0; i < n; i++) noise[i] += 0.2 * rl(rand() * 2 - 1);
  const ng = (rms(out) * Math.pow(10, -6 / 20)) / (rms(noise) + 1e-9);
  for (let i = 0; i < n; i++) out[i] += ng * noise[i];
  // claps and shouts, about one a second, at random times
  let peak = 0;
  for (let i = 0; i < n; i += 13) peak = Math.max(peak, Math.abs(out[i]));
  let t = 0;
  while (true) {
    t += -Math.log(1 - rand()) / 0.9;
    const s0 = Math.round(t * sr);
    if (s0 >= n) break;
    const shout = rand() < 0.4;
    const bh = biquad('hp', shout ? 500 : 1000, sr), bl = biquad('lp', shout ? 3000 : 6000, sr);
    const dur = shout ? 0.4 : 0.06;
    const amp = peak * (0.25 + 0.35 * rand());
    let ph = 0;
    for (let i = 0; i < dur * sr && s0 + i < n; i++) {
      const tt = i / sr;
      const env = shout ? Math.sin((Math.PI * tt) / dur) : Math.exp(-tt / 0.015);
      let x;
      if (shout) { ph += (2 * Math.PI * (600 + 900 * tt / dur)) / sr; x = Math.sin(ph) + 0.4 * Math.sin(2 * ph) + 0.3 * (rand() * 2 - 1); }
      else x = bl(bh(rand() * 2 - 1));
      out[s0 + i] += amp * env * x;
    }
  }
  return out;
}

function resample(src, r) {
  const n = Math.floor(src.length / r);
  const out = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const x = i * r;
    const j = Math.floor(x);
    const f = x - j;
    out[i] = src[j] * (1 - f) + (src[j + 1] ?? 0) * f;
  }
  return out;
}

// ---------- scoring ----------
const median = (a) => {
  if (!a.length) return null;
  const s = [...a].sort((x, y) => x - y);
  const m = s.length >> 1;
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
};

// tap: { at: seconds into the segment, sdMs: how far a human tap lands from the beat, seed }
export function runSegment(samples, beats, bpm, start, len = SEG, tap = null) {
  const s0 = Math.round(start * SR);
  const s1 = Math.min(samples.length, Math.round((start + len) * SR));
  const tr = createTracker({ sampleRate: SR, bpm, mode: 'auto', allModes: true });
  const rel = [];
  for (const b of beats) if (b >= start && b < start + len) rel.push(b - start);
  const res = {};
  for (const m of MODES) res[m] = { lockAt: null, errs: [], held: 0, total: 0 };
  let bi = 0;
  const chunk = 128;
  const rand = tap ? rngf(tap.seed || 9) : null;
  let tapped = !tap;
  for (let i = s0; i < s1; i += chunk) {
    tr.push(samples.subarray(i, Math.min(s1, i + chunk)));
    const now = tr.time;
    if (!tapped && now >= tap.at) {
      // the beat he heard a moment ago, tapped a little early or late
      let tb = rel[0];
      for (const b of rel) if (b <= now && Math.abs(b - tap.at) < Math.abs(tb - tap.at)) tb = b;
      let g = 0;
      for (let j = 0; j < 6; j++) g += rand();
      tr.anchor(tb + ((g - 3) / Math.sqrt(0.5)) * (tap.sdMs / 1000));
      tapped = true;
    }
    while (bi < rel.length && rel[bi] <= now) {
      const tb = rel[bi];
      const Ptrue = bi + 1 < rel.length ? rel[bi + 1] - tb : bi > 0 ? tb - rel[bi - 1] : 60 / bpm;
      for (const m of MODES) {
        const st = tr.state(m);
        const r = res[m];
        if (r.lockAt == null && st.locked) r.lockAt = st.lockedAt ?? now;
        if (r.lockAt == null) continue;
        let e = tr.nearestBeat(tb, m) - tb;
        e -= Math.round(e / Ptrue) * Ptrue; // a whole beat early or late is still on the beat
        r.errs.push(e);
        r.total++;
        if (st.locked) r.held++;
      }
      bi++;
    }
  }
  return res;
}

export function scoreSong(samples, beats, bpm, tap = null) {
  const dur = samples.length / SR;
  const starts = dur <= SEG + 1 ? [0] : [0.15, 0.45, 0.75].map((f) => f * (dur - SEG));
  const out = {};
  for (const m of MODES) out[m] = { locks: [], errs: [], held: 0, total: 0 };
  for (const st of starts) {
    const r = runSegment(samples, beats, bpm, st, SEG, tap && { ...tap, seed: (tap.seed || 9) + Math.round(st) });
    for (const m of MODES) {
      out[m].locks.push(r[m].lockAt);
      out[m].errs.push(...r[m].errs);
      out[m].held += r[m].held;
      out[m].total += r[m].total;
    }
  }
  const summary = {};
  for (const m of MODES) {
    const o = out[m];
    const abs = o.errs.map(Math.abs);
    summary[m] = {
      lockS: o.locks.map((x) => (x == null ? null : +x.toFixed(1))),
      lockMedianS: o.locks.every((x) => x == null) ? null : +median(o.locks.map((x) => (x == null ? SEG : x))).toFixed(1),
      medianErrMs: abs.length ? +(median(abs) * 1000).toFixed(1) : null,
      biasMs: o.errs.length ? +(median(o.errs) * 1000).toFixed(1) : null,
      within30: abs.length ? +(abs.filter((x) => x <= 0.03).length / abs.length).toFixed(3) : null,
      heldShare: o.total ? +(o.held / o.total).toFixed(3) : null,
      beats: abs.length,
      segmentsLocked: o.locks.filter((x) => x != null).length,
      segments: o.locks.length,
    };
  }
  return summary;
}

// ---------- where Rekordbox's grid sits against the decoded audio ----------
function checkGrid() {
  const g = JSON.parse(fs.readFileSync(path.join(DATA, 'grids.json'), 'utf8'));
  const pick = { mp3: [], wav: [] };
  for (const x of g) {
    if (!x.t.length || new Set(x.bpm).size !== 1) continue;
    const ext = x.name.toLowerCase().endsWith('.mp3') ? 'mp3' : x.name.toLowerCase().endsWith('.wav') ? 'wav' : null;
    if (!ext || pick[ext].length >= 15 || !findFile(x.name)) continue;
    pick[ext].push(x);
  }
  const rows = [];
  for (const ext of ['wav', 'mp3']) {
    for (const x of pick[ext]) {
      const samples = decode(findFile(x.name));
      const hist = new Float64Array(61); // -150..+150 ms in 5 ms bins
      let bi = 0;
      const beats = x.t;
      const tr = createTracker({
        sampleRate: SR, bpm: x.bpm[0],
        onFrame(t, v) {
          while (bi + 1 < beats.length && Math.abs(beats[bi + 1] - t) < Math.abs(beats[bi] - t)) bi++;
          const d = t - beats[bi];
          if (Math.abs(d) <= 0.15) hist[Math.round(d * 1000 / 5) + 30] += v[0];
        },
      });
      tr.push(samples);
      let k = 0;
      for (let i = 1; i < hist.length; i++) if (hist[i] > hist[k]) k = i;
      rows.push({ ext, name: x.name, peakMs: (k - 30) * 5 });
    }
  }
  for (const ext of ['wav', 'mp3']) {
    const p = rows.filter((r) => r.ext === ext).map((r) => r.peakMs);
    console.log(`${ext}: ${p.length} songs, kick onset vs grid, median ${median(p)} ms, all: ${p.join(' ')}`);
  }
  fs.writeFileSync(path.join(DATA, 'grid-check.json'), JSON.stringify(rows, null, 1));
}

// ---------- main ----------
function main() {
  if (process.argv.includes('--check-grid')) return checkGrid();
  const only = process.argv.find((a) => a.startsWith('--only='))?.slice(7);
  const results = [];
  for (const s of SONGS) {
    if (only && !only.split(',').includes(s.id)) continue;
    const t0 = Date.now();
    const song = loadSong(s);
    // Rekordbox's grid on an MP3 sits ~15 ms later than afconvert's decode of it (--check-grid:
    // kick onsets at -10 ms on MP3s, +5 ms on WAVs); line the truth up with the audio we decode
    const shift = (song.file && /\.mp3$/i.test(song.file) ? -MP3_SHIFT : 0) + (s.gridFixMs || 0) / 1000;
    const beats = shift ? song.beats.map((b) => b + shift) : song.beats;
    const noisyAudio = roomify(song.samples, SR, 5);
    const tap = { at: 4, sdMs: 25 };
    const clean = scoreSong(song.samples, beats, song.bpm);
    const noisy = scoreSong(noisyAudio, beats, song.bpm);
    const tapClean = scoreSong(song.samples, beats, song.bpm, tap);
    const tapNoisy = scoreSong(noisyAudio, beats, song.bpm, tap);
    const r = 1.03;
    const pitched = scoreSong(resample(song.samples, r), beats.map((b) => b / r), song.bpm);
    results.push({ ...s, bpm: song.bpm, seconds: +(song.samples.length / SR).toFixed(1), clean, noisy, tapClean, tapNoisy, pitched });
    const f = (x) => `${x.lockMedianS ?? '-'}s ${x.medianErrMs ?? '-'}ms ${x.within30 == null ? '-' : Math.round(x.within30 * 100) + '%'}`;
    console.log(`${s.id.padEnd(22)} AUTO clean ${f(clean.auto)} | noisy ${f(noisy.auto)} | tap ${f(tapClean.auto)} / ${f(tapNoisy.auto)} | +3% ${f(pitched.auto)} || KICK ${f(clean.kick)} / ${f(noisy.kick)} | PULSE ${f(clean.pulse)} / ${f(noisy.pulse)}  (${((Date.now() - t0) / 1000).toFixed(1)}s)`);
  }
  if (!only) fs.writeFileSync(path.join(DATA, 'results.json'), JSON.stringify(results, null, 1));
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) main();
