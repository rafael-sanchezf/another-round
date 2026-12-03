// beat-core.js: where the beat falls, given the song's BPM.
//
// Pure ES module, no DOM and no Web Audio, so the same code runs in Node (the harness) and in
// Safari (the mic). Feed it mono audio frames of any length with push(); read the beat clock with
// state() or phaseAt(t). Time is audio time in seconds since the first sample pushed.
//
// How it works, in one paragraph. Every ~5 ms a short FFT is cut into four bands (low: kick and
// bass; low-mid: congas, tambora, snare body; mid: cowbell, clave, piano, horns; high: güira,
// maracas, hats). Each band gives an onset strength: how much louder it just got. Knowing the BPM
// (and allowing the DJ's pitch fader to move it by up to ±8%), each band's onsets are folded onto
// one beat, for every candidate tempo, with a few seconds of memory. Where the folded onsets pile
// up is where the beat falls. Two ways of reading the pile are measured:
//   kick   the low band alone: the kick drum (reggaeton, house).
//   pulse  every band, each weighted by how sharply it piles up: the cowbell, güira, congas and
//          bass that carry salsa and merengue.
//   auto   kick when the kick is clear, pulse otherwise. This is what play mode should use.
// A beat clock per mode follows the estimate smoothly, and says it is locked once it has been
// confident and steady for a moment.

export const BANDS = [
  { id: 'low', lo: 30, hi: 200 },
  { id: 'lowmid', lo: 200, hi: 600 },
  { id: 'mid', lo: 600, hi: 3000 },
  { id: 'high', lo: 3000, hi: 12000 },
];
export const MODES = ['auto', 'kick', 'pulse'];

const K = 48; // phase bins per beat
const LOCK_ON = 0.5; // confidence needed to lock
const LOCK_OFF = 0.25; // below this for UNLOCK_AFTER seconds, the lock is dropped
const LOCK_HOLD = 1.0; // seconds of steady confidence before locking
const UNLOCK_AFTER = 3.0;
const COAST_BELOW = 0.25; // a locked clock ignores estimates less confident than this

const clamp01 = (x) => (x < 0 ? 0 : x > 1 ? 1 : x);
const wrap = (x) => x - Math.round(x); // to [-0.5, 0.5]

export function createTracker(opts = {}) {
  const sr = opts.sampleRate || 48000;
  const range = opts.range ?? 0.08; // how far the room's tempo may sit from the given BPM
  const step = opts.step ?? 0.003;
  const memory = opts.memory ?? 4; // seconds the fold remembers
  const prefer = opts.mode || 'auto';
  const onFrame = opts.onFrame || null;

  // ~5 ms hop, window four hops long (21 ms at 48 kHz)
  const hop = 2 ** Math.round(Math.log2(sr * 0.005));
  const N = hop * 4;
  const NH = N / 2;
  const fps = sr / hop;
  const evalEvery = Math.max(1, Math.round(fps * 0.05)); // re-read the fold 20 times a second
  const B = BANDS.length;

  // ---------- FFT tables ----------
  const bits = Math.log2(N);
  const rev = new Uint32Array(N);
  for (let i = 0; i < N; i++) {
    let r = 0;
    for (let b = 0; b < bits; b++) r |= ((i >> b) & 1) << (bits - 1 - b);
    rev[i] = r;
  }
  const cosT = new Float64Array(NH);
  const sinT = new Float64Array(NH);
  for (let i = 0; i < NH; i++) {
    cosT[i] = Math.cos((2 * Math.PI * i) / N);
    sinT[i] = -Math.sin((2 * Math.PI * i) / N);
  }
  const win = new Float64Array(N);
  for (let i = 0; i < N; i++) win[i] = 0.5 - 0.5 * Math.cos((2 * Math.PI * i) / N);
  const re = new Float64Array(N);
  const im = new Float64Array(N);
  let logMag = new Float64Array(NH + 1);
  let prevLog = new Float64Array(NH + 1);
  const bandLo = BANDS.map((b) => Math.max(1, Math.round((b.lo * N) / sr)));
  const bandHi = BANDS.map((b, i) => Math.max(bandLo[i], Math.min(NH - 1, Math.round((b.hi * N) / sr))));

  function fft() {
    for (let i = 0; i < N; i++) {
      const j = rev[i];
      if (j > i) {
        let t = re[i]; re[i] = re[j]; re[j] = t;
        t = im[i]; im[i] = im[j]; im[j] = t;
      }
    }
    for (let size = 2; size <= N; size <<= 1) {
      const half = size >> 1;
      const tstep = N / size;
      for (let i = 0; i < N; i += size) {
        for (let j = 0, k = 0; j < half; j++, k += tstep) {
          const a = i + j;
          const b = a + half;
          const tr = re[b] * cosT[k] - im[b] * sinT[k];
          const ti = re[b] * sinT[k] + im[b] * cosT[k];
          re[b] = re[a] - tr; im[b] = im[a] - ti;
          re[a] += tr; im[a] += ti;
        }
      }
    }
  }

  // ---------- input ring ----------
  const ring = new Float32Array(N);
  let ringPos = 0;
  let sinceHop = 0;
  let consumed = 0; // samples pushed so far
  let frames = 0;

  // ---------- onset state per band ----------
  const fluxMean = new Float64Array(B);
  const level = new Float64Array(B).fill(-1);
  const aMean = 1 - Math.exp(-1 / (fps * 0.3));
  const aLevel = 1 - Math.exp(-1 / (fps * 5));
  const v = new Float64Array(B);

  // ---------- tempo candidates and folds ----------
  let bpm = opts.bpm || 120;
  let C = 0;
  let freq; // beats per second per candidate
  let dev; // relative tempo offset per candidate
  let fold; // C * B * K
  let gain = 1;
  let tRef = 0;
  function setupCandidates() {
    const n = Math.round(range / step);
    C = 2 * n + 1;
    freq = new Float64Array(C);
    dev = new Float64Array(C);
    for (let c = 0; c < C; c++) {
      dev[c] = (c - n) * step;
      freq[c] = (bpm / 60) * (1 + dev[c]);
    }
    fold = new Float64Array(C * B * K);
    gain = 1;
    tRef = consumed / sr;
  }
  setupCandidates();

  // ---------- per-mode readouts and clocks ----------
  const makeClock = () => ({
    init: false, T: 0, P: 60 / bpm, index: 0, locked: false, lockedAt: null, anchored: false,
    cs: 0, okTime: 0, badTime: 0, offTime: 0, hist: [], cand: { kick: -1, pulse: -1 },
    tpl: { kick: null, pulse: null },
  });
  const clocks = { auto: makeClock(), kick: makeClock(), pulse: makeClock() };
  const raws = { kick: null, pulse: null, auto: null };
  let autoUses = 'kick';
  let autoOther = 0; // seconds the other mode has been better
  let lastEvalT = 0;

  // scratch
  const sm = new Float64Array(K);
  const zs = new Float64Array(B * K);
  const comb = new Float64Array(K);
  const zpk = new Float64Array(B);
  const w = new Float64Array(B);

  function frame() {
    for (let i = 0; i < N; i++) {
      re[i] = ring[(ringPos + i) % N] * win[i];
      im[i] = 0;
    }
    fft();
    const norm = 4 / N;
    for (let k = 1; k <= NH; k++) {
      const m = Math.sqrt(re[k] * re[k] + im[k] * im[k]) * norm;
      logMag[k] = Math.log1p(1000 * m);
    }
    for (let b = 0; b < B; b++) {
      let s = 0;
      const lo = bandLo[b];
      const hi = bandHi[b];
      for (let k = lo; k <= hi; k++) {
        // compare with the loudest neighbour a frame ago, so a sliding pitch is not an onset
        let p = prevLog[k];
        if (prevLog[k - 1] > p) p = prevLog[k - 1];
        if (k + 1 <= NH && prevLog[k + 1] > p) p = prevLog[k + 1];
        const d = logMag[k] - p;
        if (d > 0) s += d;
      }
      const flux = s / (hi - lo + 1);
      const o = flux > fluxMean[b] ? flux - fluxMean[b] : 0;
      fluxMean[b] += aMean * (flux - fluxMean[b]);
      if (level[b] < 0) level[b] = o + 1e-6;
      level[b] += aLevel * (o - level[b]);
      v[b] = o / (level[b] + 1e-9);
    }
    const t = (consumed - N / 2) / sr; // the window's centre
    const sw = logMag; logMag = prevLog; prevLog = sw;
    frames++;
    if (onFrame) onFrame(t, v);
    if (frames < 3) return; // the first frames compare against silence

    let g = Math.exp((t - tRef) / memory);
    if (g > 1e12) {
      const s = 1 / g;
      for (let i = 0; i < fold.length; i++) fold[i] *= s;
      tRef = t;
      g = 1;
    }
    gain = g;
    for (let c = 0; c < C; c++) {
      let ph = t * freq[c];
      ph -= Math.floor(ph);
      const x = ph * K;
      const i0 = x | 0;
      const fr = x - i0;
      const i1 = i0 + 1 === K ? 0 : i0 + 1;
      const base = c * B * K;
      for (let b = 0; b < B; b++) {
        const val = v[b] * g;
        const o = base + b * K;
        fold[o + i0] += val * (1 - fr);
        fold[o + i1] += val * fr;
      }
    }
    if (frames % evalEvery === 0) evaluate(t);
  }

  // z-scored, lightly smoothed fold of band b at candidate c into zs[b*K..]; returns its peak z
  function zBand(c, b) {
    const o = c * B * K + b * K;
    let mu = 0;
    for (let k = 0; k < K; k++) {
      const a = fold[o + (k === 0 ? K - 1 : k - 1)];
      const d = fold[o + (k === K - 1 ? 0 : k + 1)];
      sm[k] = 0.25 * a + 0.5 * fold[o + k] + 0.25 * d;
      mu += sm[k];
    }
    mu /= K;
    let vv = 0;
    for (let k = 0; k < K; k++) vv += (sm[k] - mu) * (sm[k] - mu);
    const sd = Math.sqrt(vv / K) + 1e-12;
    let pk = -1e9;
    const zo = b * K;
    for (let k = 0; k < K; k++) {
      const z = (sm[k] - mu) / sd;
      zs[zo + k] = z;
      if (z > pk) pk = z;
    }
    return pk;
  }

  // combine bands at candidate c for a mode into comb[]; returns its peak
  function combine(c, mode) {
    for (let b = 0; b < B; b++) zpk[b] = zBand(c, b);
    if (mode === 'kick') {
      for (let b = 0; b < B; b++) w[b] = b === 0 ? 1 : 0;
    } else {
      for (let b = 0; b < B; b++) w[b] = zpk[b] > 2 ? zpk[b] - 2 : 0;
    }
    let wn = 0;
    for (let b = 0; b < B; b++) wn += w[b] * w[b];
    wn = Math.sqrt(wn) || 1;
    let pk = -1e9;
    for (let k = 0; k < K; k++) {
      let s = 0;
      for (let b = 0; b < B; b++) if (w[b]) s += w[b] * zs[b * K + k];
      s /= wn;
      comb[k] = s;
      if (s > pk) pk = s;
    }
    return pk;
  }

  function readMode(mode, clock) {
    if (clock.anchored && clock.init) return readAnchored(mode, clock);
    // pick the tempo candidate whose fold piles up most sharply, gently preferring the given BPM
    let best = -1;
    let bestScore = -1e9;
    let curScore = -1e9;
    // a locked clock moves its tempo only a little at a time: a pitch fader moves slowly
    const fLock = clock.locked && clock.init ? 1 / clock.P : 0;
    for (let c = 0; c < C; c++) {
      if (fLock && Math.abs(freq[c] / fLock - 1) > 0.012) continue;
      const prior = Math.exp(-0.5 * (dev[c] / 0.05) ** 2);
      const s = combine(c, mode) * prior;
      if (s > bestScore) { bestScore = s; best = c; }
      if (c === clock.cand[mode]) curScore = s;
    }
    if (best < 0) best = clock.cand[mode] >= 0 ? clock.cand[mode] : (C - 1) >> 1;
    if (clock.cand[mode] >= 0 && curScore > -1e9 && bestScore < curScore * 1.05) best = clock.cand[mode];
    clock.cand[mode] = best;
    const globalPeak = combine(best, mode);
    const tempoConf = clamp01((globalPeak - 3) / 2);
    // peak, refined between bins
    let i = 0;
    for (let k = 1; k < K; k++) if (comb[k] > comb[i]) i = k;
    const a = comb[(i + K - 1) % K];
    const b = comb[i];
    const d = comb[(i + 1) % K];
    const den = a - 2 * b + d;
    const off = den < 0 ? Math.max(-0.5, Math.min(0.5, (0.5 * (a - d)) / den)) : 0;
    let phi = (i + off) / K;
    phi -= Math.floor(phi);
    // the strongest rival at least 0.15 beat away: two equal piles (on-beat and off-beat) mean
    // the estimate could be half a beat out
    let mn = Infinity;
    for (let k = 0; k < K; k++) if (comb[k] < mn) mn = comb[k];
    let rival = mn;
    const gap = Math.round(K * 0.15);
    for (let k = 0; k < K; k++) {
      let dist = Math.abs(k - i);
      if (dist > K / 2) dist = K - dist;
      if (dist < gap) continue;
      const p = comb[k];
      if (p > rival && p >= comb[(k + K - 1) % K] && p >= comb[(k + 1) % K]) rival = p;
    }
    const ratio = (rival - mn) / (b - mn + 1e-9);
    const conf = clamp01((b - 2.5) / 2.0) * clamp01((1 - ratio) / 0.3);
    return { f: freq[best], phi, conf, tempoConf, peak: b, ratio, bpm: freq[best] * 60 };
  }

  // After a tap. The tap says where the beat is; the first clear fold after it is kept as a
  // template: the rhythm's shape with the beat at zero (in merengue the loudest pile can sit off
  // the beat). From then on the clock follows that shape: every tempo within 1.2% of the clock's,
  // every shift within an eighth of a beat of the clock's beat, and the best match wins. So the mic
  // can correct the tap's error and the band's drift but never hop to the off-beat.
  function readAnchored(mode, clock) {
    const fc = 1 / clock.P;
    const reach = Math.round(K * 0.12); // follows drift; the tap snap already took out the tap's own error
    const binOf = (c) => {
      let ph = clock.T * freq[c];
      ph -= Math.floor(ph);
      return Math.round(ph * K); // where the clock puts the beat, in bins of this fold
    };
    const at = (ci, k) => comb[(((k + ci) % K) + K) % K];
    let near = 0;
    for (let c = 1; c < C; c++) if (Math.abs(freq[c] - fc) < Math.abs(freq[near] - fc)) near = c;
    let tpl = clock.tpl[mode];

    if (!tpl) {
      const gp = combine(near, mode);
      const ci = binOf(near);
      if (gp >= 3) {
        // the fold is clear: keep its shape, centred on the onset pile nearest the tap (a tap
        // lands a few tens of ms off, and the beat nearly always carries some onset of its own)
        const r = Math.round(K * 0.08);
        let snap = 0;
        let top = 0.5;
        for (let d = -r; d <= r; d++) {
          const x = at(ci, d);
          if (x > top && x >= at(ci, d - 1) && x >= at(ci, d + 1)) { top = x; snap = d; }
        }
        tpl = clock.tpl[mode] = new Float64Array(K);
        for (let k = 0; k < K; k++) tpl[k] = at(ci, k + snap);
        clock.cand[mode] = near;
      } else {
        // no clear shape yet: coast on the tap (chasing the nearest pile can walk the clock onto
        // a 16th note)
        let phi = ci / K;
        phi -= Math.floor(phi);
        return { f: freq[near], phi, conf: 0, tempoConf: 0, peak: gp, ratio: 0, bpm: freq[near] * 60, anchored: true };
      }
    }

    let tn = 0;
    for (let k = 0; k < K; k++) tn += tpl[k] * tpl[k];
    const match = (c) => {
      combine(c, mode);
      let cn = 0;
      for (let k = 0; k < K; k++) cn += comb[k] * comb[k];
      const norm = Math.sqrt(tn * cn) || 1;
      const ci = binOf(c);
      let bd = 0;
      let bc = -Infinity;
      const corr = new Float64Array(2 * reach + 1);
      for (let d = -reach; d <= reach; d++) {
        let x = 0;
        for (let k = 0; k < K; k++) x += tpl[k] * at(ci, k + d);
        x /= norm; // -1..1: how well the rhythm still has the shape it had at the tap
        corr[d + reach] = x;
        if (x > bc) { bc = x; bd = d; }
      }
      let off = 0;
      if (bd > -reach && bd < reach) {
        const a = corr[bd + reach - 1];
        const b = corr[bd + reach];
        const e = corr[bd + reach + 1];
        const den = a - 2 * b + e;
        if (den < 0) off = Math.max(-0.5, Math.min(0.5, (0.5 * (a - e)) / den));
      }
      return { c, ci, d: bd, off, corr: bc };
    };

    let best = null;
    let cur = null;
    for (let c = 0; c < C; c++) {
      if (Math.abs(freq[c] / fc - 1) > 0.012) continue;
      const m = match(c);
      if (!best || m.corr > best.corr) best = m;
      if (c === clock.cand[mode]) cur = m;
    }
    if (!best) best = match(near);
    if (cur && cur.corr >= best.corr - 0.02) best = cur;
    clock.cand[mode] = best.c;
    match(best.c); // leave this fold in comb[]

    let phi = (best.ci + best.d + best.off) / K;
    phi -= Math.floor(phi);
    const conf = clamp01((best.corr - 0.3) / 0.4);
    if (conf > 0.6 && Math.abs(best.d + best.off) <= 1) {
      // let the shape follow the song slowly (a new section, the room filling up), only while the
      // clock sits where the shape says, so the shape cannot walk the clock off the beat
      const shift = best.ci + best.d;
      for (let k = 0; k < K; k++) tpl[k] = 0.99 * tpl[k] + 0.01 * comb[(((k + shift) % K) + K) % K];
    }
    // the shape changed (the drums came in, a breakdown ended): take a new one where the clock is
    clock.lowCorr = best.corr < 0.4 ? (clock.lowCorr || 0) + 1 : 0;
    if (clock.lowCorr > 30) { clock.tpl[mode] = null; clock.lowCorr = 0; }
    return { f: freq[best.c], phi, conf, tempoConf: conf, peak: best.corr, ratio: 0, bpm: freq[best.c] * 60, anchored: true };
  }

  function updateClock(k, t, raw, dt) {
    if (!raw) return;
    const P = 1 / raw.f;
    const n = Math.round(t * raw.f - raw.phi);
    const tb = (n + raw.phi) / raw.f; // the raw estimate's beat nearest now
    k.cs += 0.25 * (raw.conf - k.cs);
    k.hist.push(tb);
    if (k.hist.length > 20) k.hist.shift();
    let spread = 0;
    for (const x of k.hist) spread += wrap((x - tb) / P) ** 2;
    spread = Math.sqrt(spread / k.hist.length);
    if (!k.init) {
      k.init = true; k.T = tb; k.P = P; k.index = 0;
      return;
    }
    while (k.T + k.P <= t) { k.T += k.P; k.index++; }
    while (k.T > t) { k.T -= k.P; k.index--; }
    const e = wrap((tb - k.T) / k.P);
    if (!k.locked) {
      k.T += e * k.P;
      k.P = P;
      if (k.cs >= LOCK_ON && spread < 0.05) k.okTime += dt;
      else k.okTime = 0;
      if (k.okTime >= LOCK_HOLD) {
        k.locked = true; k.lockedAt = t; k.badTime = 0; k.offTime = 0;
      }
    } else {
      if (raw.conf >= COAST_BELOW) {
        if (Math.abs(e) < (k.anchored ? 0.25 : 0.2)) {
          k.T += 0.15 * e * k.P;
          k.badTime = 0;
        } else if (!k.anchored) {
          k.badTime += dt;
          if (k.badTime > 2.0 && raw.conf >= LOCK_ON && spread < 0.05) { k.T += e * k.P; k.badTime = 0; }
        }
      }
      if (raw.conf >= COAST_BELOW || raw.tempoConf >= 0.3) k.P += 0.1 * (P - k.P);
      if (k.anchored) k.P = Math.min(k.Panchor * 1.03, Math.max(k.Panchor * 0.97, k.P));
      if (k.cs < LOCK_OFF && !k.anchored) k.offTime += dt;
      else k.offTime = 0;
      if (k.offTime > UNLOCK_AFTER) { k.locked = false; k.okTime = 0; k.lockedAt = null; }
    }
    while (k.T + k.P <= t) { k.T += k.P; k.index++; }
  }

  function evaluate(t) {
    const dt = lastEvalT ? t - lastEvalT : 0.05;
    lastEvalT = t;
    const active = opts.allModes ? MODES : [prefer];
    for (const m of active) {
      if (m !== 'auto') {
        raws[m] = readMode(m, clocks[m]);
        continue;
      }
      // after a tap, auto follows the whole rhythm's shape: every band, the sharpest weighing most
      if (clocks.auto.anchored) {
        autoUses = 'pulse';
        raws.auto = readMode('pulse', clocks.auto);
        continue;
      }
      // before a tap, auto reads both ways and follows whichever has been the clearer for two
      // seconds running
      const rk = readMode('kick', clocks.auto);
      const rp = readMode('pulse', clocks.auto);
      const wantsSwitch = autoUses === 'kick' ? rp.conf > rk.conf + 0.05 : rk.conf > rp.conf + 0.05;
      autoOther = wantsSwitch ? autoOther + dt : 0;
      if (autoOther > 2) { autoUses = autoUses === 'kick' ? 'pulse' : 'kick'; autoOther = 0; }
      raws.auto = autoUses === 'kick' ? rk : rp;
    }
    for (const m of active) updateClock(clocks[m], t, raws[m], dt);
  }

  // ---------- public ----------
  function push(samples) {
    for (let i = 0; i < samples.length; i++) {
      ring[ringPos] = samples[i];
      ringPos = ringPos + 1 === N ? 0 : ringPos + 1;
      consumed++;
      if (++sinceHop === hop) {
        sinceHop = 0;
        if (consumed >= N) frame();
      }
    }
  }

  function state(mode = prefer) {
    const k = clocks[mode];
    const raw = raws[mode];
    return {
      mode,
      uses: mode === 'auto' ? autoUses : mode,
      ready: k.init,
      locked: k.locked,
      lockedAt: k.lockedAt,
      anchored: k.anchored,
      confidence: k.cs,
      bpm: k.init ? 60 / k.P : bpm,
      T: k.T, // a beat, in audio seconds
      P: k.P, // seconds per beat
      index: k.index, // the beat count at T
      raw,
      time: consumed / sr,
    };
  }

  // beats since the clock started; whole numbers fall on beats
  function phaseAt(t, mode = prefer) {
    const k = clocks[mode];
    return k.index + (t - k.T) / k.P;
  }

  // the clock's beat nearest time t
  function nearestBeat(t, mode = prefer) {
    const k = clocks[mode];
    return k.T + Math.round((t - k.T) / k.P) * k.P;
  }

  // A tap: a beat falls at audio time t (already corrected for the tap's own latency). The clocks
  // jump to it, count on from there, and from now on the mic only refines the phase near it.
  function anchor(tap) {
    const { t, f } = snapTap(tap);
    for (const m of MODES) {
      const k = clocks[m];
      if (!k.init) {
        k.init = true; k.T = t; k.P = f ? 1 / f : 60 / bpm; k.index = 0;
      } else {
        k.index += Math.round((t - k.T) / k.P);
        k.T = t;
        if (f) k.P = 1 / f; // the tempo read across the whole range, not only near the old guess
      }
      const now = consumed / sr;
      while (k.T + k.P <= now) { k.T += k.P; k.index++; }
      k.anchored = true; k.locked = true; k.lockedAt = t; k.Panchor = k.P; k.lowCorr = 0;
      k.hist = []; k.badTime = 0; k.offTime = 0;
      k.tpl = { kick: null, pulse: null };
      k.cs = Math.max(k.cs, LOCK_ON);
    }
  }

  // A tap picks the pile, the mic picks the spot: move the tap to the strongest onset pile within
  // 0.15 beat of it (a 16th note is 0.25 away, so this never hops to a neighbour), the nearer
  // the better. Too early in the listening, or no pile near: the tap stands as it is.
  function snapTap(t) {
    if (frames < fps * 2) return { t, f: 0 };
    let best = 0;
    const k = clocks[prefer === 'kick' || prefer === 'pulse' ? prefer : 'auto'];
    if (k.locked && k.init && !k.anchored) {
      // the mic had already locked: keep its tempo
      for (let c = 1; c < C; c++) if (Math.abs(freq[c] - 1 / k.P) < Math.abs(freq[best] - 1 / k.P)) best = c;
    } else {
      // not locked yet: read the tempo across the whole range
      let bestScore = -1e9;
      for (let c = 0; c < C; c++) {
        const sc = combine(c, 'pulse') * Math.exp(-0.5 * (dev[c] / 0.05) ** 2);
        if (sc > bestScore) { bestScore = sc; best = c; }
      }
    }
    combine(best, 'pulse');
    const f = freq[best];
    let ph = t * f;
    ph -= Math.floor(ph);
    const x = ph * K;
    const r = Math.round(K * 0.15);
    let pick = null;
    let pickScore = 0;
    for (let d = -r; d <= r + 1; d++) {
      const k = ((Math.floor(x) + d) % K + K) % K;
      const v = comb[k];
      if (v < 0.5 || v < comb[(k + K - 1) % K] || v < comb[(k + 1) % K]) continue;
      let dist = k - x;
      dist -= Math.round(dist / K) * K;
      if (Math.abs(dist) > r) continue;
      const score = v * (1 - Math.abs(dist) / (2 * r));
      if (score > pickScore) { pickScore = score; pick = { k, dist }; }
    }
    if (!pick) return { t, f };
    const a = comb[(pick.k + K - 1) % K];
    const b = comb[pick.k];
    const e = comb[(pick.k + 1) % K];
    const den = a - 2 * b + e;
    const off = den < 0 ? Math.max(-0.5, Math.min(0.5, (0.5 * (a - e)) / den)) : 0;
    return { t: t + (pick.dist + off) / K / f, f };
  }

  // forget the tap: the mic decides the phase on its own again
  function release() {
    for (const m of MODES) clocks[m].anchored = false;
  }

  function setBpm(next) {
    bpm = next;
    setupCandidates();
    for (const m of MODES) {
      const k = clocks[m];
      k.cand = { kick: -1, pulse: -1 };
      k.locked = false; k.okTime = 0; k.lockedAt = null; k.hist = []; k.anchored = false;
    }
  }

  function reset() {
    setBpm(bpm);
    for (const m of MODES) clocks[m] = makeClock();
    autoUses = 'kick';
    autoOther = 0;
  }

  return {
    push, state, phaseAt, nearestBeat, anchor, release, setBpm, reset,
    get time() { return consumed / sr; },
    info: { sampleRate: sr, hop, N, fps, candidates: C, bins: K },
  };
}
