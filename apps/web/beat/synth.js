// synth.js: synthetic salsa and merengue with an exact beat grid, for testing beat-core.js.
//
// Rafa's library holds no salsa or merengue yet (2026-12-02), so these stand in until it does.
// Each style is drawn from the parts that carry its pulse, and the parts that confuse a beat
// finder: no kick drum, a bass that anticipates the beat (salsa) or sits on and off it
// (merengue), off-beat piano, horns and accordion, a singing voice with vibrato, a live band's
// slow tempo drift and a few milliseconds of human timing. Pure ES module: Node and the browser.
//
//   const song = synthSong('salsa', { sampleRate: 48000, seconds: 150, bpm: 96, seed: 1 });
//   song.samples (Float32Array, mono), song.beats (beat times in seconds), song.bpm

export const STYLES = {
  // salsa: 3-2 son clave, a verse with bongo martillo and cáscara, a montuno with the campana
  salsa: { bpm: 96, drift: 0.015, jitter: 0.007, clave: '3-2', mix: { campana: 1, piano: 1, horns: 1, bass: 1 } },
  // salsa dura: faster, 2-3 clave, louder piano and horns, quieter bell
  salsaDura: { bpm: 104, drift: 0.008, jitter: 0.009, clave: '2-3', mix: { campana: 0.6, piano: 1.6, horns: 1.5, bass: 1.2 } },
  // merengue orquesta: güira, tambora, bass on and off the beat, saxophone jaleo
  merengue: { bpm: 134, drift: 0, jitter: 0.005, mix: { guira: 1, tambora: 1, bass: 1, sax: 1, accordion: 0 } },
  // merengue típico: faster, accordion on the off-beats, güira up front, lighter bass
  merengueTipico: { bpm: 148, drift: 0.01, jitter: 0.007, mix: { guira: 1.3, tambora: 0.9, bass: 0.6, sax: 0, accordion: 1.4 } },
};

function rng(seed) {
  let s = seed >>> 0 || 1;
  return () => {
    s ^= s << 13; s >>>= 0;
    s ^= s >> 17;
    s ^= s << 5; s >>>= 0;
    return s / 4294967296;
  };
}

export function synthSong(style, opts = {}) {
  const S = STYLES[style];
  if (!S) throw new Error(`unknown style ${style}`);
  const sr = opts.sampleRate || 48000;
  const seconds = opts.seconds || 150;
  const bpm0 = opts.bpm || S.bpm;
  const rand = rng(opts.seed || 7);
  const gauss = () => {
    let u = 0;
    for (let i = 0; i < 6; i++) u += rand();
    return (u - 3) / Math.sqrt(0.5);
  };
  const out = new Float32Array(Math.ceil(sr * seconds));
  const mix = S.mix;

  // ---------- the beat grid: a live band drifts slowly around its tempo ----------
  const beats = [];
  let t = 0.5;
  const driftPeriod = 37 + rand() * 10;
  while (t < seconds - 0.5) {
    beats.push(t);
    const bpmNow = bpm0 * (1 + S.drift * Math.sin((2 * Math.PI * t) / driftPeriod));
    t += 60 / bpmNow;
  }
  // time of sixteenth s (0..15) in bar `bar`
  const at = (bar, s) => {
    const bi = bar * 4 + Math.floor(s / 4);
    if (bi + 1 >= beats.length) return null;
    const f = (s % 4) / 4;
    return beats[bi] + f * (beats[bi + 1] - beats[bi]);
  };
  const human = () => gauss() * S.jitter;
  const bars = Math.floor(beats.length / 4) - 1;

  // ---------- sound primitives ----------
  function tone(t0, f, dur, amp, o = {}) {
    if (t0 == null) return;
    const decay = o.decay ?? dur / 4;
    const f2 = o.f2 ?? f;
    const harm = o.harm || [1];
    const att = o.attack ?? 0.002;
    const vib = o.vibrato || 0;
    const start = Math.max(0, Math.round(t0 * sr));
    const n = Math.min(out.length - start, Math.round(dur * sr));
    let ph = 0;
    for (let i = 0; i < n; i++) {
      const tt = i / sr;
      const glide = f2 + (f - f2) * Math.exp(-tt / 0.03);
      const fv = glide * (1 + vib * Math.sin(2 * Math.PI * 5.5 * tt));
      ph += (2 * Math.PI * fv) / sr;
      let s = 0;
      for (let h = 0; h < harm.length; h++) if (harm[h]) s += harm[h] * Math.sin(ph * (h + 1));
      const env = Math.min(1, tt / att) * Math.exp(-tt / decay);
      out[start + i] += amp * env * s;
    }
  }
  function noise(t0, dur, amp, lo, hi, o = {}) {
    if (t0 == null) return;
    const decay = o.decay ?? dur / 4;
    const att = o.attack ?? 0.001;
    // band-pass: one high-pass and one low-pass biquad (RBJ)
    const hp = biquad('hp', lo, sr);
    const lp = biquad('lp', hi, sr);
    const start = Math.max(0, Math.round(t0 * sr));
    const n = Math.min(out.length - start, Math.round(dur * sr));
    for (let i = 0; i < n; i++) {
      const tt = i / sr;
      const env = Math.min(1, tt / att) * Math.exp(-tt / decay);
      out[start + i] += amp * env * lp(hp(rand() * 2 - 1));
    }
  }

  // ---------- instruments ----------
  const clave = (t0) => { tone(t0, 2500, 0.08, 0.22, { decay: 0.025 }); noise(t0, 0.02, 0.08, 2000, 7000, { decay: 0.006 }); };
  const campana = (t0, acc) => tone(t0, 587, 0.3, 0.12 * mix.campana * acc, { decay: 0.12, harm: [1, 0, 0.5, 0, 0.3, 0, 0.2] });
  const campanaB = (t0, acc) => tone(t0, 845, 0.25, 0.08 * mix.campana * acc, { decay: 0.1, harm: [1, 0, 0.4] });
  const congaOpen = (t0, f) => { tone(t0, f * 1.06, 0.4, 0.32, { f2: f, decay: 0.16, harm: [1, 0.25] }); noise(t0, 0.03, 0.04, 800, 3000, { decay: 0.01 }); };
  const congaSlap = (t0) => { noise(t0, 0.08, 0.26, 900, 5000, { decay: 0.03 }); tone(t0, 360, 0.08, 0.12, { decay: 0.04 }); };
  const congaSoft = (t0) => tone(t0, 120, 0.08, 0.07, { decay: 0.04 });
  const bongo = (t0, f, a) => tone(t0, f, 0.15, a, { f2: f * 0.97, decay: 0.06, harm: [1, 0.3] });
  const maraca = (t0, a) => noise(t0, 0.08, a, 5000, 12000, { decay: 0.03, attack: 0.004 });
  const cascara = (t0) => { noise(t0, 0.04, 0.1, 1500, 5000, { decay: 0.015 }); tone(t0, 1800, 0.04, 0.06, { decay: 0.015 }); };
  const bass = (t0, f, dur, a = 1) => tone(t0, f, dur, 0.42 * a, { decay: dur * 0.7, attack: 0.006, harm: [1, 0.5, 0.25] });
  const chord = (t0, root, a) => {
    for (const r of [1, 1.26, 1.5, 2]) tone(t0, root * r, 0.35, 0.05 * a, { decay: 0.16, harm: [1, 0.4, 0.2, 0.1] });
  };
  const brass = (t0, root, dur, a) => {
    for (const r of [1, 1.26, 1.5]) tone(t0, root * r, dur, 0.06 * a, { decay: dur, attack: 0.015, harm: [1, 0.5, 0.33, 0.25, 0.2, 0.16, 0.14] });
  };
  const voice = (t0, f, dur, a) => tone(t0, f, dur, 0.09 * a, { decay: dur * 1.5, attack: 0.06, vibrato: 0.015, harm: [1, 0.6, 0.4, 0.25, 0.15] });
  const guiraLong = (t0, a) => noise(t0, 0.16, 0.12 * a, 3500, 10000, { attack: 0.03, decay: 0.05 });
  const guiraShort = (t0, a) => noise(t0, 0.06, 0.08 * a, 3500, 10000, { attack: 0.003, decay: 0.018 });
  const tamOpen = (t0, a) => { tone(t0, 150, 0.3, 0.36 * a, { f2: 132, decay: 0.12, harm: [1, 0.3] }); noise(t0, 0.04, 0.08 * a, 300, 1500, { decay: 0.015 }); };
  const tamSlap = (t0, a) => { noise(t0, 0.05, 0.18 * a, 700, 4000, { decay: 0.02 }); tone(t0, 240, 0.06, 0.1 * a, { decay: 0.03 }); };
  const tamRim = (t0, a) => { noise(t0, 0.03, 0.12 * a, 1500, 6000, { decay: 0.01 }); tone(t0, 950, 0.03, 0.06 * a, { decay: 0.012 }); };
  const accordion = (t0, root, a) => {
    for (const r of [1, 1.26, 1.5]) tone(t0, root * r, 0.14, 0.05 * a, { decay: 0.12, attack: 0.008, harm: [1, 0.7, 0.5, 0.35, 0.2] });
  };

  // I-IV-V-IV in a minor-ish key, one chord per bar
  const roots = [110, 146.8, 164.8, 146.8];
  const H = (bar, s) => { const x = at(bar, s); return x == null ? null : x + human(); };

  if (style.startsWith('salsa')) {
    const A = S.clave === '3-2' ? [0, 6, 12] : [4, 8];
    const Bc = S.clave === '3-2' ? [4, 8] : [0, 6, 12];
    for (let bar = 0; bar < bars; bar++) {
      const sec = bar < 4 ? 'intro' : Math.floor((bar - 4) / 8) % 2 === 0 ? 'verse' : 'montuno';
      const side = bar % 2 === 0 ? A : Bc;
      const root = roots[bar % 4];
      // bass tumbao: the and of 2 and beat 4, never beat 1
      bass(H(bar, 6), root / 2, 0.5, mix.bass);
      bass(H(bar, 12), (root / 2) * 1.5, 0.45, mix.bass);
      // piano montuno, mostly off the beat
      const pat = bar % 2 === 0 ? [2, 6, 8, 10, 14] : [0, 3, 6, 10, 12, 14];
      for (const s of pat) chord(H(bar, s), root * 2, mix.piano * (s % 4 === 0 ? 0.9 : 1.1));
      for (let s = 0; s < 16; s += 2) maraca(H(bar, s), s % 4 === 0 ? 0.07 : 0.05);
      if (sec === 'intro') continue;
      for (const s of side) clave(H(bar, s));
      // conga tumbao: heel, toe, slap on 2, toe, heel, toe, open tones on 4 and the and of 4
      congaSoft(H(bar, 0)); congaSoft(H(bar, 2)); congaSlap(H(bar, 4)); congaSoft(H(bar, 6));
      congaSoft(H(bar, 8)); congaSoft(H(bar, 10)); congaOpen(H(bar, 12), 196); congaOpen(H(bar, 14), 165);
      if (sec === 'verse') {
        // bongo martillo and timbal cáscara
        for (let s = 0; s < 16; s += 2) bongo(H(bar, s), s === 12 ? 420 : 640, s === 12 ? 0.16 : 0.08);
        const cas = bar % 2 === 0 ? [0, 4, 6, 10, 12] : [2, 4, 8, 10, 14];
        for (const s of cas) cascara(H(bar, s));
        // the singer: phrases that start anywhere
        if (bar % 2 === 0) {
          const s0 = Math.floor(rand() * 8);
          voice(H(bar, s0), root * 2 * (1 + 0.25 * Math.floor(rand() * 3)), 0.6 + rand() * 0.8, 1);
          voice(H(bar, s0 + 7), root * 2.5, 0.5 + rand() * 0.6, 0.9);
        }
      } else {
        // montuno: the bell on every beat, horn mambos, the coro
        for (const s of [0, 4, 8, 12]) campana(H(bar, s), s % 8 === 0 ? 1 : 0.7);
        for (const s of [2, 6, 10, 14]) campanaB(H(bar, s), 0.4);
        const hs = bar % 2 === 0 ? [3, 6, 10] : [0, 3, 6];
        for (const s of hs) brass(H(bar, s), root * 2.5, 0.18, mix.horns);
        if (bar % 4 === 1) voice(H(bar, 8), root * 2.5, 1.2, 1.1);
      }
    }
  } else {
    for (let bar = 0; bar < bars; bar++) {
      const sec = bar < 4 ? 'intro' : Math.floor((bar - 4) / 8) % 2 === 0 ? 'verse' : 'jaleo';
      const root = roots[bar % 4];
      // güira: a long scrape on each beat, two short ones after it
      for (let b = 0; b < 4; b++) {
        guiraLong(H(bar, b * 4), mix.guira);
        guiraShort(H(bar, b * 4 + 2), mix.guira);
        guiraShort(H(bar, b * 4 + 3), mix.guira * 0.8);
      }
      if (mix.accordion) for (const s of [2, 6, 10, 14]) accordion(H(bar, s), root * 2, mix.accordion);
      if (sec === 'intro') {
        if (mix.sax) for (let s = 0; s < 16; s++) tone(H(bar, s), root * 3 * (1 + 0.12 * (s % 3)), 0.1, 0.05 * mix.sax, { decay: 0.06, attack: 0.008, harm: [1, 0.6, 0.4, 0.3] });
        continue;
      }
      // tambora: rim clicks, a hand slap, open tones off the beat, a roll into every fourth bar
      for (const s of [0, 2, 10]) tamRim(H(bar, s), mix.tambora);
      for (const s of [4, 12]) tamSlap(H(bar, s), mix.tambora);
      for (const s of [6, 8, 14]) tamOpen(H(bar, s), mix.tambora);
      if (bar % 4 === 3) for (const s of [13, 15]) tamRim(H(bar, s), mix.tambora);
      // bass: on beat 1, the and of 2, beat 3, the and of 4
      bass(H(bar, 0), root / 2, 0.3, mix.bass);
      bass(H(bar, 6), (root / 2) * 1.5, 0.25, mix.bass);
      bass(H(bar, 8), root / 2, 0.3, mix.bass);
      bass(H(bar, 14), (root / 2) * 1.5, 0.25, mix.bass);
      if (sec === 'verse') {
        if (bar % 2 === 0) {
          const s0 = Math.floor(rand() * 8);
          voice(H(bar, s0), root * 2 * (1 + 0.25 * Math.floor(rand() * 3)), 0.5 + rand() * 0.6, 1);
        }
        if (mix.sax) for (const s of [0, 8]) brass(H(bar, s), root * 2, 0.6, 0.5 * mix.sax);
      } else if (mix.sax) {
        // saxophone jaleo: running sixteenths, pushed on the off-beats
        for (let s = 0; s < 16; s++) {
          tone(H(bar, s), root * 3 * (1 + 0.12 * ((s * 5) % 4)), 0.1, (s % 2 ? 0.08 : 0.05) * mix.sax, { decay: 0.06, attack: 0.008, harm: [1, 0.6, 0.4, 0.3] });
        }
      }
    }
  }

  let peak = 0;
  for (let i = 0; i < out.length; i++) if (Math.abs(out[i]) > peak) peak = Math.abs(out[i]);
  const g = peak ? 0.89 / peak : 1;
  for (let i = 0; i < out.length; i++) out[i] *= g;
  return { samples: out, beats: Float64Array.from(beats), bpm: bpm0, sampleRate: sr, style };
}

export function biquad(kind, f0, sr, q = Math.SQRT1_2) {
  const w0 = (2 * Math.PI * Math.min(f0, sr * 0.45)) / sr;
  const cw = Math.cos(w0);
  const al = Math.sin(w0) / (2 * q);
  let b0, b1, b2;
  if (kind === 'lp') { b0 = (1 - cw) / 2; b1 = 1 - cw; b2 = (1 - cw) / 2; }
  else { b0 = (1 + cw) / 2; b1 = -(1 + cw); b2 = (1 + cw) / 2; }
  const a0 = 1 + al;
  const a1 = -2 * cw;
  const a2 = 1 - al;
  const B0 = b0 / a0, B1 = b1 / a0, B2 = b2 / a0, A1 = a1 / a0, A2 = a2 / a0;
  let x1 = 0, x2 = 0, y1 = 0, y2 = 0;
  return (x) => {
    const y = B0 * x + B1 * x1 + B2 * x2 - A1 * y1 - A2 * y2;
    x2 = x1; x1 = x; y2 = y1; y1 = y;
    return y;
  };
}
