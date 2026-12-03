# The beat line's ear

Finds where the beat falls through the iPad's microphone, given the song's BPM, with a tap on the 1
as the fallback and the anchor. Built standalone for play mode to import. Results: `RESULTS.md`.

| File | What |
|---|---|
| `beat-core.js` | The analysis. Pure ES module: Node and Safari. Audio in, beat clock and confidence out. |
| `beat-mic.js` | The browser side: mic through an AudioWorklet, taps, `onBeat`, latency correction. |
| `mic-worklet.js` | Hands mic samples to the page. |
| `index.html`, `page.js` | The test page: one line pulsing to the beat, and the numbers behind it. |
| `synth.js` | Synthetic salsa and merengue with an exact grid (none in his library yet). |
| `harness.mjs` | Scores the core on real and synthetic songs; real ones decoded in place by `afconvert`. |
| `read_grids.py` | Rekordbox's beat grids, from copies of its analysis files in `data/beat/anlz`. |
| `serve.py` | HTTPS on port 8443, certificates in `data/certs`. |

## On the iPad, once (about 10 minutes)

1. On the Mac: `python3 apps/web/beat/serve.py`; it prints the Mac's addresses.
2. iPad Safari: open `https://<Mac address>:8443/ca.crt`, accept the warning, allow the profile (or AirDrop `data/certs/dj-map-local-ca.crt`).
3. Settings, Profile Downloaded (or General, VPN & Device Management): install "dj-map local CA".
4. Settings, General, About, Certificate Trust Settings: turn on full trust for "dj-map local CA".
5. Open `https://<Mac name>.local:8443/beat/`, tap Start mic, allow the microphone.

The certificate authority can vouch only for local names and private addresses, so it cannot
impersonate any public site; its key stays in `data/certs` on the Mac. When the Mac's wifi address
changes, `serve.py` re-issues its own certificate and the iPad needs nothing new. Nothing is added to
the Mac's keychain. To check the page on the Mac without the iPad: `python3 apps/web/beat/serve.py
--plain --port 8444` and open `http://localhost:8444/beat/`.

## Using the test page

- Set the BPM, Start mic, play the song from the speakers.
- Reggaeton: the line locks on its own in a few seconds ("Beat from: mic").
- Salsa, merengue, or a lock that looks off: tap once on the 1. The mic holds the beat there.
- Keep tapping along after that first tap: "Phase error" is the median gap between your taps and
  the line. "Use the tap error as latency" stores it, which corrects the iPad's own mic and screen
  delay.
- Self-test runs the core on synthetic salsa and merengue without the mic.

## For play mode

```js
import { createBeat } from '../beat/beat-mic.js';
const beat = createBeat({ bpm: song.bpm, onBeat: (b) => flash(b.downbeat) });
startButton.onclick = () => beat.startMic(); // needs a tap: iOS asks for the mic
beatDots.onpointerdown = (e) => beat.tap(e.timeStamp); // the first tap of a run is the 1
// every frame: const p = beat.phase(); p.beats is whole on each beat, p.inBar is 0 on the 1
// next song: beat.setBpm(next.bpm)
```

`beat.phase()` replaces the sketch's `beat.phase(now)` clock; its `tap` keeps the sketch's rule
that the first tap of a run is beat 1 and three or more set the tempo when the mic is off.
