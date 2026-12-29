/** Original music and effects, synthesised on the fly, so there is nothing to download or license. */
type Fx = "tap" | "dress" | "sparkle" | "whoosh" | "shutter" | "unlock" | "undo" | "enter";
type Tune = { bpm: number; steps: number; melody: (number | null)[]; bass: number[]; chords: number[][]; lead: OscillatorType; drums: boolean };

export type TuneName = "waltz" | "bounce" | "shimmer" | "creep" | "tide" | "orbit";

const N = null;
/** Notes are semitones from A4. All tunes were written for this game. */
const TUNES: Record<TuneName, Tune> = {
  waltz: {
    bpm: 132, steps: 3, lead: "sine", drums: false,
    melody: [3, N, 7, 10, N, 7, 8, N, 5, 3, N, N, 1, N, 5, 8, N, 12, 10, N, N, N, 7, 8, 10, N, 15, 14, N, 10, 12, N, 8, 7, N, N, 5, N, 8, 7, N, 2, 3, N, N, N, N, N],
    bass: [-21, -16, -24, -21, -23, -16, -14, -14, -21, -17, -16, -24, -16, -14, -21, -21], chords: [[-9, -5, -2], [-9, -4, 0], [-4, 0, 3], [-9, -5, -2], [-11, -7, -4], [-4, 0, 3], [-2, 2, 5], [-2, 2, 5], [-9, -5, -2], [-5, -2, 2], [-4, 0, 3], [-9, -5, -2], [-4, 0, 3], [-2, 2, 5], [-9, -5, -2], [-9, -5, -2]],
  },
  bounce: {
    bpm: 236, steps: 4, lead: "square", drums: true,
    melody: [7, N, 7, 5, N, 3, N, 5, 7, N, 10, N, 7, N, N, N, 5, N, 5, 3, N, 2, N, 3, 5, N, 2, N, -2, N, N, N, 3, N, 3, 7, N, 8, N, 7, 5, N, 3, N, 5, N, 7, N, 8, N, 7, 5, N, 3, N, 2, 3, N, N, 3, N, N, N, N],
    bass: [-21, -21, -24, -24, -16, -16, -14, -14, -24, -24, -16, -16, -14, -14, -21, -21], chords: [[-9, -5, -2], [-9, -5, -2], [-12, -9, -5], [-12, -9, -5], [-4, 0, 3], [-4, 0, 3], [-2, 2, 5], [-2, 2, 5], [-12, -9, -5], [-12, -9, -5], [-4, 0, 3], [-4, 0, 3], [-2, 2, 5], [-2, 2, 5], [-9, -5, -2], [-9, -5, -2]],
  },
  shimmer: {
    bpm: 208, steps: 4, lead: "triangle", drums: true,
    melody: [5, N, 9, 12, N, 12, N, 9, 10, N, 9, N, 5, N, N, N, 2, N, 5, 10, N, 10, N, 9, 7, N, 5, N, 7, N, N, N, 9, N, 12, 16, N, 14, N, 12, 14, N, 12, 10, N, 9, N, N, 10, N, 9, 7, N, 4, N, 7, 5, N, N, 0, 5, N, N, N],
    bass: [-16, -16, -19, -19, -23, -23, -21, -21, -16, -12, -23, -23, -23, -21, -16, -16], chords: [[-7, -4, 0], [-7, -4, 0], [-7, -3, 0], [-7, -3, 0], [-7, -2, 2], [-7, -2, 2], [-9, -5, -2], [-5, -2, 1], [-7, -4, 0], [-3, 0, 4], [-7, -2, 2], [-7, -2, 2], [-7, -2, 2], [-5, -2, 1], [-7, -3, 0], [-7, -3, 0]],
  },
  creep: {
    bpm: 196, steps: 4, lead: "triangle", drums: true,
    melody: [0, N, 3, N, 2, 3, N, N, 0, N, -1, N, 0, N, N, N, 0, N, 3, N, 5, 6, N, 5, 3, N, 2, N, -1, N, N, N, 8, N, 7, N, 5, N, 3, N, 5, N, 3, N, 2, N, 0, N, -1, N, 2, N, 5, N, 4, 5, 3, 2, N, -1, 0, N, N, N],
    bass: [-24, -24, -24, -17, -24, -24, -19, -17, -16, -16, -19, -19, -17, -17, -24, -24], chords: [[-9, -5, 0], [-9, -5, 0], [-9, -5, 0], [-10, -5, -1], [-9, -5, 0], [-9, -6, 0], [-7, -4, 0], [-10, -5, -1], [-9, -4, 0], [-9, -4, 0], [-7, -4, 0], [-7, -4, 0], [-10, -7, -1], [-10, -7, -1], [-9, -5, 0], [-9, -5, 0]],
  },
  tide: {
    bpm: 152, steps: 3, lead: "sine", drums: false,
    melody: [N, 5, 9, 12, N, 9, 14, N, 12, 9, N, 5, 7, N, 10, 14, N, 10, 12, N, N, 9, N, N, N, 5, 9, 12, N, 17, 16, N, 14, 12, N, 9, 10, N, 14, 12, N, 7, 9, N, 7, 5, N, N, 2, N, 5, 9, N, 5, 10, N, 9, 5, N, 2, 0, N, 4, 7, N, 10, 9, N, N, 12, N, N, 14, N, 12, 10, N, 9, 7, N, 5, 4, N, 0, 5, N, 9, 12, N, 9, 5, N, N, N, N, N],
    bass: [-16, -12, -19, -16, -14, -21, -16, -12, -16, -12, -9, -16, -14, -21, -16, -16, -19, -19, -23, -23, -21, -21, -16, -12, -23, -14, -21, -21, -16, -12, -16, -16],
    chords: [[-7, -3, 0], [-7, -3, 0], [-7, -3, 2], [-7, -3, 0], [-7, -2, 2], [-9, -5, -2], [-7, -3, 0], [-7, -3, 0], [-7, -3, 0], [-7, -3, 0], [-3, 0, 5], [-7, -3, 0], [-7, -2, 2], [-9, -5, -2], [-7, -3, 0], [-7, -3, 0], [-7, -3, 2], [-7, -3, 2], [-7, -2, 2], [-7, -2, 2], [-9, -5, 0], [-9, -5, -2], [-7, -3, 0], [-7, -3, 0], [-7, -2, 2], [-7, -2, 2], [-9, -5, -2], [-9, -5, -2], [-7, -3, 0], [-7, -3, 0], [-7, -3, 0], [-7, -3, 0]],
  },
  orbit: {
    bpm: 224, steps: 4, lead: "sine", drums: true,
    melody: [7, N, 14, 11, N, 7, N, 6, 4, N, 11, 7, N, 4, N, 2, 0, N, 7, 4, N, 0, N, 4, 6, N, 9, N, 14, N, N, N, 7, N, 14, 11, N, 7, N, 14, 16, N, 19, N, 14, N, 11, N, 12, N, 11, 7, N, 4, N, 6, 7, N, N, 2, 7, N, N, N],
    bass: [-14, -14, -17, -17, -21, -21, -19, -19, -14, -14, -17, -17, -21, -19, -14, -14], chords: [[-2, 2, 6], [-2, 2, 6], [-5, -2, 2], [-5, -2, 2], [-9, -5, -2], [-9, -5, -2], [-7, -3, 0], [-7, -3, 2], [-2, 2, 6], [-2, 2, 6], [-5, -2, 2], [-5, -2, 2], [-9, -5, -2], [-7, -3, 0], [-2, 2, 5], [-2, 2, 5]],
  },
};
const hz = (n: number) => 440 * 2 ** (n / 12);

class Sound {
  private ctx?: AudioContext; private music?: GainNode; private fx?: GainNode; private room?: ConvolverNode;
  private tune: TuneName | null = null; private step = 0; private next = 0; private timer?: ReturnType<typeof setInterval>;
  private level = { music: 0.5, sfx: 0.7, muted: false };

  /** Browsers only allow sound after a tap or key press, so this runs on the first one. */
  wake() {
    if (this.ctx) { if (this.ctx.state === "suspended") void this.ctx.resume(); return; }
    const c = (this.ctx = new AudioContext()), len = c.sampleRate * 1.8, ir = c.createBuffer(2, len, c.sampleRate);
    for (let ch = 0; ch < 2; ch++) { const d = ir.getChannelData(ch); for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / len) ** 3; }
    this.room = c.createConvolver(); this.room.buffer = ir; const wet = c.createGain(); wet.gain.value = 0.35; this.room.connect(wet).connect(c.destination);
    this.music = c.createGain(); this.fx = c.createGain();
    for (const g of [this.music, this.fx]) { g.connect(c.destination); g.connect(this.room); }
    this.apply(0.01); if (this.tune) this.run();
    document.addEventListener("visibilitychange", () => void (document.hidden ? c.suspend() : c.resume()));
  }
  set(l: { music: number; sfx: number; muted: boolean }) { this.level = l; this.apply(0.15); }
  private apply(t: number) {
    if (!this.ctx) return; const now = this.ctx.currentTime, { music, sfx, muted } = this.level;
    this.music!.gain.setTargetAtTime(muted ? 0 : music * 0.5, now, t); this.fx!.gain.setTargetAtTime(muted ? 0 : sfx * 0.7, now, t);
  }
  playTune(t: TuneName | null) { if (t === this.tune) return; this.tune = t; this.step = 0; clearInterval(this.timer); this.timer = undefined; if (t && this.ctx) this.run(); }
  private run() { if (this.timer) return; this.next = this.ctx!.currentTime + 0.1; this.timer = setInterval(() => this.schedule(), 90); }

  private schedule() {
    const c = this.ctx!, t = this.tune && TUNES[this.tune]; if (!t || c.state !== "running") return;
    if (this.next < c.currentTime) this.next = c.currentTime + 0.05;
    while (this.next < c.currentTime + 0.35) {
      const i = this.step, at = this.next, beat = 60 / t.bpm, inBar = i % t.steps, bar = Math.floor(i / t.steps) % t.chords.length, m = t.melody[i % t.melody.length];
      if (m !== null) { this.note(hz(m + 12), at, t.drums ? 0.22 : 1.1, t.drums ? 0.045 : 0.13, t.lead, this.music!); if (!t.drums) this.note(hz(m + 24), at, 0.6, 0.04, "sine", this.music!); }
      if (inBar === 0) this.note(hz(t.bass[bar]), at, beat * 2, 0.15, "triangle", this.music!);
      else if (!t.drums || inBar === 2) for (const n of t.chords[bar]) this.note(hz(n), at, beat * 0.9, 0.035, "triangle", this.music!);
      if (t.drums) { if (inBar === 0) this.note(110, at, 0.16, 0.3, "sine", this.music!, 42); this.noise(at, inBar === 2 ? 0.14 : 0.04, inBar === 2 ? 0.09 : 0.03, inBar === 2 ? 1800 : 7000, this.music!); }
      this.step++; this.next += beat;
    }
  }
  private note(f: number, at: number, dur: number, vol: number, type: OscillatorType, out: AudioNode, to?: number) {
    const c = this.ctx!, o = c.createOscillator(), g = c.createGain(); o.type = type; o.frequency.setValueAtTime(f, at); if (to) o.frequency.exponentialRampToValueAtTime(to, at + dur);
    g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(vol, at + 0.008); g.gain.exponentialRampToValueAtTime(0.0004, at + dur); o.connect(g).connect(out); o.start(at); o.stop(at + dur + 0.02);
  }
  private grain?: AudioBuffer;
  private noise(at: number, dur: number, vol: number, freq: number, out: AudioNode, to = freq) {
    const c = this.ctx!; if (!this.grain) { this.grain = c.createBuffer(1, c.sampleRate, c.sampleRate); const d = this.grain.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; }
    const s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain(); s.buffer = this.grain; f.type = "bandpass"; f.Q.value = 0.9; f.frequency.setValueAtTime(freq, at); f.frequency.exponentialRampToValueAtTime(to, at + dur);
    g.gain.setValueAtTime(vol, at); g.gain.exponentialRampToValueAtTime(0.0004, at + dur); s.connect(f).connect(g).connect(out); s.start(at, Math.random() * 0.5, dur + 0.02);
  }
  /** Plays a run of notes, in semitones from A4, like a chime. */
  chime(ns: number[], gap: number, vol: number) { if (!this.ctx || this.ctx.state !== "running") return; const t = this.ctx.currentTime; ns.forEach((n, i) => { this.note(hz(n), t + i * gap, 1.3, vol, "sine", this.fx!); this.note(hz(n + 12), t + i * gap, 0.5, vol * 0.3, "triangle", this.fx!); }); }
  /** Animals and other small voices, synthesised. */
  voice(k: "meow" | "woof" | "squeak" | "caw" | "boo" | "dolphin" | "conch" | "puff" | "maracas" | "choir") {
    if (!this.ctx || this.ctx.state !== "running") return; const c = this.ctx, t = c.currentTime;
    const cry = (at: number, dur: number, path: [number, number, number], vol: number) => {
      const o = c.createOscillator(), f = c.createBiquadFilter(), g = c.createGain(); o.type = "sawtooth"; f.type = "bandpass"; f.Q.value = 2.2;
      o.frequency.setValueAtTime(path[0], at); o.frequency.linearRampToValueAtTime(path[1], at + dur * 0.35); o.frequency.linearRampToValueAtTime(path[2], at + dur);
      f.frequency.setValueAtTime(path[0] * 1.6, at); f.frequency.linearRampToValueAtTime(path[1] * 2.6, at + dur * 0.4); f.frequency.linearRampToValueAtTime(path[2] * 1.5, at + dur);
      g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(vol, at + dur * 0.18); g.gain.exponentialRampToValueAtTime(0.0004, at + dur); o.connect(f).connect(g).connect(this.fx!); o.start(at); o.stop(at + dur + 0.02);
    };
    if (k === "squeak") for (const d of [0, 0.13, 0.24]) cry(t + d, 0.09, [1500, 2300, 1700], 0.16);
    else if (k === "caw") for (const d of [0, 0.3]) { cry(t + d, 0.24, [560, 640, 380], 0.34); this.noise(t + d, 0.18, 0.08, 1500, this.fx!, 900); }
    else if (k === "boo") cry(t, 0.95, [330, 520, 240], 0.3);
    else if (k === "dolphin") { for (let i = 0; i < 7; i++) this.noise(t + i * 0.045, 0.02, 0.16, 5200, this.fx!); for (const [d, a, b, e] of [[0.36, 1500, 2900, 2100], [0.62, 1800, 3300, 1500]] as const) { const o = c.createOscillator(), g = c.createGain(); o.frequency.setValueAtTime(a, t + d); o.frequency.exponentialRampToValueAtTime(b, t + d + 0.10); o.frequency.exponentialRampToValueAtTime(e, t + d + 0.22); g.gain.setValueAtTime(0, t + d); g.gain.linearRampToValueAtTime(0.10, t + d + 0.03); g.gain.exponentialRampToValueAtTime(0.0004, t + d + 0.24); o.connect(g).connect(this.fx!); o.start(t + d); o.stop(t + d + 0.26); } }
    else if (k === "conch") for (const [d, l, n] of [[0, 1.3, -17], [1.35, 1.9, -12]] as const) { cry(t + d, l, [hz(n) * 0.94, hz(n), hz(n) * 0.98], 0.42); this.note(hz(n), t + d, l, 0.16, "triangle", this.fx!); }
    else if (k === "puff") { this.noise(t, 0.35, 0.22, 500, this.fx!, 2400); this.note(260, t, 0.35, 0.16, "sine", this.fx!, 760); this.note(760, t + 2.9, 0.8, 0.12, "sine", this.fx!, 220); }
    else if (k === "maracas") for (let i = 0; i < 20; i++) { this.noise(t + i * 0.3, 0.05, 0.20, 6500, this.fx!); if (i % 2) this.noise(t + i * 0.3 + 0.15, 0.04, 0.12, 7500, this.fx!); if (i % 4 === 0) this.note(hz([3, 7, 10, 7, 3][i / 4]), t + i * 0.3, 0.6, 0.10, "triangle", this.fx!); }
    else if (k === "choir") for (let i = 0; i < 6; i++) for (const n of [[-9, -5, 3], [-4, 0, 3], [-2, 2, 5], [-9, -5, 3], [-4, 0, 8], [-9, -2, 7]][i]) { this.note(hz(n), t + i * 0.88, 1.05, 0.07, "sine", this.fx!); this.note(hz(n) * 1.004, t + i * 0.88, 1.0, 0.05, "triangle", this.fx!); }
    else if (k === "meow") { cry(t, 0.42, [620, 880, 560], 0.32); } else for (const d of [0, 0.2]) { cry(t + d, 0.13, [420, 520, 210], 0.5); this.noise(t + d, 0.07, 0.12, 900, this.fx!, 400); }
  }
  /** Four bars of a dance beat. */
  beat() {
    if (!this.ctx || this.ctx.state !== "running") return; const t = this.ctx.currentTime, o = this.fx!, b = 0.45;
    for (let i = 0; i < 16; i++) { this.note(130, t + i * b, 0.18, 0.42, "sine", o, 44); if (i % 2) this.noise(t + i * b, 0.12, 0.20, 1900, o); this.noise(t + (i + 0.5) * b, 0.04, 0.10, 8000, o); this.note(hz([3, 3, 6, 8, 10, 8, 6, 3][i % 8] - 12), t + (i + 0.5) * b, 0.2, 0.10, "square", o); }
  }
  play(k: Fx) {
    if (!this.ctx || this.ctx.state !== "running") return; const t = this.ctx.currentTime, o = this.fx!;
    const run = (ns: number[], gap: number, dur: number, vol: number) => ns.forEach((n, i) => this.note(hz(n), t + i * gap, dur, vol, "sine", o));
    if (k === "tap") this.note(1150, t, 0.07, 0.16, "sine", o, 1500);
    if (k === "undo") this.note(900, t, 0.12, 0.16, "sine", o, 560);
    if (k === "whoosh") this.noise(t, 0.5, 0.3, 500, o, 2600);
    if (k === "dress") { this.noise(t, 0.42, 0.24, 900, o, 5200); run([15, 19, 22, 27], 0.055, 0.5, 0.09); }
    if (k === "sparkle") run([27, 31, 34, 39], 0.05, 0.6, 0.07);
    if (k === "shutter") { this.noise(t, 0.05, 0.6, 3200, o); this.noise(t + 0.09, 0.06, 0.45, 2200, o); }
    if (k === "unlock") run([10, 15, 19, 22, 27, 31], 0.09, 1.1, 0.12);
    if (k === "enter") { this.noise(t, 0.9, 0.24, 400, o, 5000); run([3, 10, 15, 19, 22, 27, 34], 0.07, 1.2, 0.09); }
  }
}
export const sound = new Sound();
