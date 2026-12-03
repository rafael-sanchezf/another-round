// mic-worklet.js: hands the microphone's samples to the page, 1024 at a time, with the audio
// context time at which the last one was processed. Loaded by beat-mic.js.

class BeatMic extends AudioWorkletProcessor {
  constructor() {
    super();
    this.buf = new Float32Array(1024);
    this.n = 0;
  }

  process(inputs) {
    const ch = inputs[0] && inputs[0][0];
    if (ch) {
      for (let i = 0; i < ch.length; i++) {
        this.buf[this.n++] = ch[i];
        if (this.n === this.buf.length) {
          // currentTime and sampleRate are globals of the audio worklet scope
          this.port.postMessage({ samples: this.buf, time: currentTime + (i + 1) / sampleRate }, [this.buf.buffer]);
          this.buf = new Float32Array(1024);
          this.n = 0;
        }
      }
    }
    return true;
  }
}

registerProcessor('beat-mic', BeatMic);
