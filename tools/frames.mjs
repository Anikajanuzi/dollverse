// Where to stand to photograph each kind of garment (used for thumbnails and contact sheets).
const F = { dress: [[0, .80, 0], 5.0], top: [[0, 1.22, 0], 1.75], bottom: [[0, .62, 0], 3.3], outer: [[0, 1.10, 0], 2.9], legs: [[0, .36, 0], 2.2], shoes: [[0, .12, .03], 1.6], neck: [[0, 1.42, .06], .95], ears: [[0, 1.545, .06], .62],
  hands: [[0, 1.10, 0], 2.0], bag: [[.24, .98, 0], 1.6], head: [[0, 1.72, 0], 1.25], face: [[0, 1.63, .1], .72], fantasy: [[0, 1.25, 0], 3.6], back: [[0, 1.25, 0], 3.6], held: [[-.20, 1.22, .16], 2.3], clip: [[0, 1.72, 0], 1.1], scarf: [[0, 1.36, 0], 1.5], waist: [[0, 1.05, 0], 1.2], wrist: [[.22, 1.16, .1], 1.6] };
const YAW = { ears: .75, shoes: .7, bag: .5, back: Math.PI + .35, clip: 2.6, wrist: .4, dress: .2 };
export function frame(slot, id) { const [at, dist] = F[slot] ?? F.dress; return { at, dist, yaw: YAW[slot] ?? .15 }; }
