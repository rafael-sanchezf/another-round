// beat-mic.js: the beat line's ear in the browser. The iPad's microphone through beat-core.js,
// with a tap on the 1 as the fallback and the anchor.
//
//   import { createBeat } from '../beat/beat-mic.js';
//   const beat = createBeat({ bpm: 96, onBeat: (b) => pulse(b.downbeat) });
//   button.onclick = () => beat.startMic();       // must come from a tap: iOS asks for the mic
//   tapArea.onpointerdown = () => beat.tap();      // first tap of a run: "this is the 1"
//   each frame: const p = beat.phase();            // p.beats: whole numbers fall on beats
//
// Where the beat comes from, best first:
//   mic   the microphone has locked (on its own, or held on the beat a tap gave it)
//   tap   taps only: the first tap of a run is beat 1, three or more also set the tempo
//   free  neither: the song's BPM from Rekordbox, at an arbitrary phase
//
// A tap does two jobs. The first tap of a run (after a 2-second pause) says "this is the 1": it
// sets the bar and, with the mic running, tells the mic which pile of onsets is the beat (salsa
// and merengue need this; reggaeton does not). Taps after it in the same run are "tapping along":
// each is measured against the beat the page shows, and the median gap is the phase error readout,
// which calibrate() turns into the latency correction.

import { createTracker } from './beat-core.js';

const WORKLET = new URL('./mic-worklet.js', import.meta.url);
const RUN_GAP_MS = 2000;

export function createBeat(opts = {}) {
  let bpm = opts.bpm || 100;
  let mode = opts.mode || 'auto';
  let latencyMs = opts.latencyMs ?? 25; // mic in plus screen out; calibrate() measures it
  const onBeat = opts.onBeat || null;

  let ctx = null;
  let stream = null;
  let node = null;
  let tracker = null;
  let ctxStart = null; // audio context time of the first sample the tracker got
  let fed = 0; // seconds pushed into the tracker

  // tap clock (performance.now milliseconds)
  let tapT0 = null;
  let tapBpm = null;
  let run = []; // taps of the current run
  let lastTap = -Infinity;
  const errs = []; // tap-along gaps, ms; positive = tapped after the beat shown
  let downIndex = 0; // a beat number (of the clock in use) that is a 1
  const free0 = performance.now();

  // ---------- time ----------
  // performance.now() milliseconds <-> audio context seconds
  function ctxAt(ms) {
    if (!ctx) return null;
    if (ctx.getOutputTimestamp) {
      const ts = ctx.getOutputTimestamp();
      if (ts.performanceTime) return ts.contextTime + (ms - ts.performanceTime) / 1000;
    }
    return ctx.currentTime + (ms - performance.now()) / 1000;
  }
  // the tracker's audio time of the sound heard at `ms`: a sample is stamped about latencyMs after
  // its sound reached the mic, and the screen shows a frame a little after it is drawn
  const trackerTime = (ms) => ctxAt(ms + latencyMs) - ctxStart;

  // ---------- the mic ----------
  async function startMic() {
    if (ctx) return;
    stream = await navigator.mediaDevices.getUserMedia({
      audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false, channelCount: 1 },
    });
    ctx = new (window.AudioContext || window.webkitAudioContext)();
    if (ctx.state === 'suspended') await ctx.resume();
    await ctx.audioWorklet.addModule(WORKLET);
    const src = ctx.createMediaStreamSource(stream);
    node = new AudioWorkletNode(ctx, 'beat-mic', { numberOfInputs: 1, numberOfOutputs: 1, outputChannelCount: [1] });
    const mute = ctx.createGain(); // Safari runs a worklet only if it leads to the speakers
    mute.gain.value = 0;
    src.connect(node).connect(mute).connect(ctx.destination);
    tracker = createTracker({ sampleRate: ctx.sampleRate, bpm, mode });
    ctxStart = null;
    fed = 0;
    node.port.onmessage = (e) => {
      const { samples, time } = e.data;
      const start = time - samples.length / ctx.sampleRate;
      if (ctxStart == null) ctxStart = start;
      // a gap (the page was in the background): fill short ones with silence, start over after long
      const gap = start - (ctxStart + fed);
      if (gap > 2) {
        tracker.reset();
        ctxStart = start;
        fed = 0;
      } else if (gap > 0.01) {
        const n = Math.round(gap * ctx.sampleRate);
        tracker.push(new Float32Array(n));
        fed += n / ctx.sampleRate;
      }
      tracker.push(samples);
      fed += samples.length / ctx.sampleRate;
    };
  }

  function stopMic() {
    if (stream) for (const t of stream.getTracks()) t.stop();
    if (ctx) ctx.close();
    ctx = stream = node = tracker = null;
    ctxStart = null;
  }

  // ---------- which clock ----------
  function micState() {
    if (!tracker || ctxStart == null) return null;
    return tracker.state();
  }
  function source() {
    const s = micState();
    if (s && s.locked) return 'mic';
    if (tapT0 != null) return 'tap';
    return 'free';
  }
  function rawBeats(ms, src) {
    if (src === 'mic') return tracker.phaseAt(trackerTime(ms));
    if (src === 'tap') return (ms - tapT0) / (60000 / tapBpm);
    return (ms - free0) / (60000 / bpm);
  }

  // where the beat is at `ms`: beats (whole numbers on beats), the beat in the bar (0 is the 1)
  let lastSrc = 'free';
  function phase(ms = performance.now()) {
    const src = source();
    if (src !== lastSrc) {
      // keep the bar when the source changes: the new clock's beat nearest the old clock's last 1
      const oldBeats = rawBeats(ms, lastSrc);
      const oldPos = (((Math.floor(oldBeats) - downIndex) % 4) + 4) % 4;
      downIndex = Math.floor(rawBeats(ms, src)) - oldPos;
      lastSrc = src;
    }
    const beats = rawBeats(ms, src);
    const inBar = (((Math.floor(beats) - downIndex) % 4) + 4) % 4;
    return { beats, inBar, frac: beats - Math.floor(beats), source: src };
  }

  // ---------- taps ----------
  function tap(ms = performance.now()) {
    const newRun = ms - lastTap > RUN_GAP_MS;
    lastTap = ms;
    const s = micState();
    if (newRun) {
      run = [ms];
      if (tracker && s) {
        // "this is the 1": the mic holds the beat here from now on
        const t = trackerTime(ms);
        tracker.anchor(t);
        downIndex = Math.round(tracker.phaseAt(t));
        lastSrc = 'mic';
      } else {
        tapBpm = tapBpm || bpm;
        tapT0 = ms;
        downIndex = 0;
        lastSrc = 'tap';
      }
      return;
    }
    run.push(ms);
    // tapping along: how far each tap lands from the beat shown
    const p = phase(ms);
    const off = p.frac > 0.5 ? p.frac - 1 : p.frac;
    const P = 60000 / currentBpm();
    errs.push(off * P);
    if (errs.length > 8) errs.shift();
    // with no mic, three or more taps set the tempo
    if (!(s && s.locked) && run.length >= 3) {
      const iv = [];
      for (let i = 1; i < run.length; i++) iv.push(run[i] - run[i - 1]);
      iv.sort((a, b) => a - b);
      const med = iv[iv.length >> 1];
      tapBpm = Math.min(200, Math.max(60, 60000 / med));
      // the first tap of the run stays the 1
      tapT0 = run[0];
      downIndex = 0;
    }
  }

  // the tap-along median, then make it the latency correction
  function tapError() {
    if (errs.length < 3) return null;
    const s = [...errs].sort((a, b) => a - b);
    return s[s.length >> 1];
  }
  function calibrate() {
    const e = tapError();
    if (e == null) return null;
    latencyMs -= e; // taps after the shown beat: the shown beat is early, so look further back
    errs.length = 0;
    return latencyMs;
  }

  function currentBpm() {
    const s = micState();
    if (s && s.locked) return s.bpm;
    if (tapT0 != null) return tapBpm;
    return bpm;
  }

  function setBpm(next) {
    bpm = next;
    tapBpm = null;
    tapT0 = null;
    if (tracker) tracker.setBpm(next);
  }

  function setMode(next) {
    mode = next;
    if (tracker && ctx) {
      tracker = createTracker({ sampleRate: ctx.sampleRate, bpm, mode });
      ctxStart = null;
      fed = 0;
    }
  }

  function status() {
    const s = micState();
    return {
      source: source(),
      mic: !!ctx,
      locked: !!(s && s.locked),
      anchored: !!(s && s.anchored),
      confidence: s ? s.confidence : 0,
      uses: s ? s.uses : null,
      bpm: currentBpm(),
      givenBpm: bpm,
      latencyMs,
      tapErrorMs: tapError(),
      taps: errs.length,
    };
  }

  // ---------- onBeat ----------
  let lastBeat = null;
  let raf = 0;
  function loop() {
    const p = phase();
    const b = Math.floor(p.beats);
    if (lastBeat != null && b !== lastBeat && onBeat) {
      onBeat({ beat: b, inBar: p.inBar, downbeat: p.inBar === 0, source: p.source, ...status() });
    }
    lastBeat = b;
    raf = requestAnimationFrame(loop);
  }
  if (onBeat) raf = requestAnimationFrame(loop);

  return {
    startMic, stopMic, tap, phase, status, setBpm, setMode, calibrate,
    setLatency(ms) { latencyMs = ms; },
    release() { if (tracker) tracker.release(); },
    destroy() { cancelAnimationFrame(raf); stopMic(); },
  };
}
