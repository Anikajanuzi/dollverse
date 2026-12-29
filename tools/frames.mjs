// Where to stand to photograph each kind of garment (used for thumbnails and contact sheets).
const F = { dress: [[0, .80, 0], 5.0], top: [[0, 1.22, 0], 1.75], bottom: [[0, .62, 0], 3.3], outer: [[0, 1.10, 0], 2.9], legs: [[0, .36, 0], 2.2], shoes: [[0, .12, .03], 1.6], neck: [[0, 1.42, .06], .95], ears: [[0, 1.545, .06], .62],
  hands: [[0, 1.10, 0], 2.0], bag: [[.24, .98, 0], 1.6], head: [[0, 1.72, 0], 1.25], face: [[0, 1.63, .1], .72], fantasy: [[0, 1.25, 0], 3.6], back: [[0, 1.25, 0], 3.6], held: [[-.20, 1.22, .16], 2.3], clip: [[0, 1.72, 0], 1.1], scarf: [[0, 1.36, 0], 1.5], waist: [[0, 1.05, 0], 1.2], wrist: [[.22, 1.16, .1], 1.6],
  horns: [[0, 1.80, 0], 1.3], tail: [[0, .85, -.2], 2.6], fangs: [[0, 1.575, .12], .30], marks: [[0, 1.60, .1], .75] };
const YAW = { ears: .75, shoes: .7, bag: 1.25, back: Math.PI + .35, clip: 2.6, wrist: .4, dress: .2, tail: Math.PI - .6, marks: .25 };
// Pieces that are not worn where the rest of their slot is.
const OWN = { "messenger-owl-pin": { at: [.05, 1.33, .06], dist: .6, yaw: .2 }, "headset-mic": { at: [0, 1.62, 0], dist: 1.0, yaw: .7 }, "single-sequin-glove": { at: [.2, 1.05, 0], dist: 1.4, yaw: .3 } };
export function frame(slot, id) { const [at, dist] = F[slot] ?? F.dress; return OWN[id] ?? { at, dist, yaw: YAW[slot] ?? .15 }; }
