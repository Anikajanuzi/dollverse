/** Pose and expression library. Bones rest axis-aligned, so every triple is a plain
 *  XYZ rotation in degrees seen from the front. Left-side bones only need writing once:
 *  "arm~" style keys mirror to the right. */
import { GESTURES } from "./holds";

export type Vec3 = [number, number, number];
export interface Pose { name: string; bones: Record<string, Vec3>; hips?: Vec3; gaze?: [number, number]; expression?: string }

const both = (o: Record<string, Vec3>) => {
  const out: Record<string, Vec3> = {};
  for (const [k, [x, y, z]] of Object.entries(o)) { out[k + "L"] = [x, y, z]; out[k + "R"] = [x, -y, -z]; }
  return out;
};
const left = (o: Record<string, Vec3>) => Object.fromEntries(Object.entries(o).map(([k, v]) => [k + "L", v])) as Record<string, Vec3>;
const right = (o: Record<string, Vec3>) => Object.fromEntries(Object.entries(o).map(([k, [x, y, z]]) => [k + "R", [x, -y, -z]])) as Record<string, Vec3>;

/** A solved right-hand gesture on the right arm, the left (mirrored), or both. */
const gesture = (name: string, side: "L" | "R" | "both") => Object.fromEntries(Object.entries(GESTURES[name]).flatMap(([k, [x, y, z]]) => {
  const l: [string, Vec3] = [k.slice(0, -1) + "L", [x, -y, -z]], r: [string, Vec3] = [k, [x, y, z]];
  return side === "both" ? [l, r] : [side === "L" ? l : r];
})) as Record<string, Vec3>;

/** Relaxed doll fingers. */
const softHand: Record<string, Vec3> = {
  index1: [3, 0, -12], index2: [2, 0, -18], index3: [0, 0, -12], middle1: [2, 0, -20], middle2: [2, 0, -25], middle3: [0, 0, -16],
  ring1: [0, 0, -27], ring2: [0, 0, -30], ring3: [0, 0, -20], pinky1: [-3, 0, -30], pinky2: [0, 0, -32], pinky3: [0, 0, -20], thumb2: [0, 10, -10],
};
const legsIn: Record<string, Vec3> = { upperLeg: [0, 0, -5.2], lowerLeg: [0, 0, 1.2], foot: [0, 0, 4] };
const armDown: Record<string, Vec3> = { clavicle: [0, 0, -3], upperArm: [6, 6, -30], foreArm: [-16, -20, -10], hand: [-6, -10, 4] };
const base = { ...both(legsIn), ...both(armDown), ...both(softHand) };

/** Right leg carries the weight, left knee soft: the classic doll-box stance. */
const contra: Record<string, Vec3> = {
  hips: [0, -5, 4.5], spine: [0, 3, -5], chest: [-2, 5, -3.5], neck: [2, 2, 3], head: [1, 5, 5],
  clavicleR: [0, 0, 4], upperArmR: [6, -8, 27], foreArmR: [-44, 48, 8], handR: [14, 10, -26],
  index1R: [2, 0, 6], middle1R: [2, 0, 18], ring1R: [0, 0, 28], pinky1R: [-2, 0, 30],
  upperLegR: [0, 4, 1], lowerLegR: [0, 0, -1], footR: [0, 0, -4], upperLegL: [-9, 14, -9], lowerLegL: [14, 0, 2], footL: [-5, 0, 3],
};

export const POSES: Record<string, Pose> = {
  dollbox: { name: "Doll box", bones: { ...base, ...contra } },
  hip: {
    name: "Hand on hip", hips: [0.012, 0, 0], expression: "confident",
    bones: { ...base, ...contra, chest: [0, -6, -3], head: [0, 8, 6], ...left({ clavicle: [0, 0, 4], upperArm: [18, 30, -8], foreArm: [-12, -92, -62], hand: [0, -10, -20] }) },
  },
  bothhips: {
    name: "Power stance", expression: "confident",
    bones: { ...base, spine: [-3, 0, 0], head: [4, 0, 0], ...both({ upperLeg: [0, 6, 1.5], foot: [0, 0, -2], clavicle: [0, 0, 3], upperArm: [18, 30, -8], foreArm: [-12, -92, -62], hand: [0, -10, -20] }) },
  },
  curtsy: {
    name: "Royal curtsy", expression: "sweet",
    bones: {
      ...base, hips: [3, 0, 0], spine: [6, 0, 0], chest: [5, 0, 0], neck: [6, 0, 0], head: [8, 10, 5],
      ...both({ clavicle: [0, 0, -2], upperArm: [-4, 0, -14], foreArm: [8, 0, 14], hand: [0, 0, 26] }),
      upperLegR: [-24, 0, 4], lowerLegR: [40, 0, 0], footR: [-16, 0, 0], upperLegL: [6, 10, -13], lowerLegL: [42, 0, 0], footL: [-6, 0, 6], toesL: [-26, 0, 0],
    },
  },
  arabesque: {
    name: "Ballet fifth", expression: "dreamy",
    bones: {
      ...base, spine: [-3, 0, 0], chest: [-4, 0, 0], head: [-4, -14, 4],
      ...both({ clavicle: [0, 0, 14], upperArm: [-8, -14, 92], foreArm: [-12, 0, 56], hand: [0, 0, 26] }),
      upperLegR: [0, 14, 6], footR: [0, 0, -6], upperLegL: [-7, 26, -10], lowerLegL: [0, 0, 0], footL: [26, 0, 4], toesL: [10, 0, 0],
    },
  },
  second: {
    name: "Swan arms", expression: "sweet",
    bones: {
      ...base, chest: [-3, 0, 0], head: [0, -20, -4],
      ...both({ clavicle: [0, 0, 4], upperArm: [-14, -12, 34], foreArm: [-6, -8, 14], hand: [0, 0, -12] }),
      upperLegR: [0, 14, 5], footR: [0, 0, -5], upperLegL: [-26, 22, 2], lowerLegL: [2, 0, 0], footL: [38, 0, 0], toesL: [6, 0, 0],
    },
  },
  offering: {
    name: "Fairy whisper", expression: "wonder", gaze: [-0.12, 0.06],
    bones: {
      ...base, ...contra, chest: [-2, -10, -2], neck: [0, -8, 0], head: [-4, -22, -5],
      ...right({ clavicle: [0, 0, 5], upperArm: [-38, -14, -4], foreArm: [-62, 0, 20], hand: [-34, 30, 14] }),
      ...left({ upperArm: [6, 10, -30], foreArm: [-20, -46, -20] }),
    },
  },
  wave: {
    name: "Hello!", expression: "happy",
    bones: { ...base, ...contra, head: [0, -6, -8], ...right({ clavicle: [0, 0, 6], upperArm: [-6, 0, 18], foreArm: [-24, 0, 104], hand: [0, 0, -14] }), ...left({ upperArm: [6, 0, -30] }) },
  },
  runway: {
    name: "Runway stop", expression: "confident", hips: [-0.014, 0, 0],
    bones: {
      ...base, hips: [0, -8, 6], spine: [-3, 4, -6], chest: [-3, 8, -4], neck: [0, 0, 3], head: [3, 6, 3],
      upperLegR: [4, 6, -1], lowerLegR: [0, 0, -1], footR: [0, 0, -6], upperLegL: [-16, 16, -13], lowerLegL: [16, 0, 0], footL: [0, 0, 6],
      ...right({ clavicle: [0, 0, 4], upperArm: [18, 30, -8], foreArm: [-12, -92, -62], hand: [0, -10, -20] }),
    },
  },
  sassy: {
    name: "Attitude", expression: "smirk",
    bones: {
      ...base, hips: [0, 10, -6], spine: [0, -4, 7], chest: [-3, -10, 5], neck: [0, 4, -3], head: [4, -6, -9],
      upperLegL: [0, 6, 4], footL: [0, 0, 2], upperLegR: [-14, -20, 10], lowerLegR: [18, 0, 0], footR: [-4, 0, -4],
      ...left({ clavicle: [0, 0, 5], upperArm: [18, 30, -8], foreArm: [-12, -92, -62], hand: [0, -10, -20] }),
      ...right({ upperArm: [-14, 0, -26], foreArm: [-36, 0, 66], hand: [-10, 0, 30] }),
    },
  },
  peace: {
    name: "Photo booth", expression: "wink",
    bones: {
      ...base, ...contra, chest: [0, 6, -4], head: [0, 6, 12],
      ...left({ clavicle: [0, 0, 5], upperArm: [-34, -6, -22], foreArm: [-46, 0, 98], hand: [0, 0, 6], index1: [0, 0, 6], index2: [0, 0, 0], index3: [0, 0, 0], middle1: [0, 0, -6], middle2: [0, 0, 0],
        ring1: [30, 0, -70], ring2: [0, 0, -80], ring3: [0, 0, -40], pinky1: [30, 0, -70], pinky2: [0, 0, -80], pinky3: [0, 0, -40], thumb2: [0, 30, -30] }),
      ...right({ upperArm: [18, 30, -8], foreArm: [-12, -92, -62], hand: [0, -10, -20] }),
    },
  },
  blowkiss: {
    name: "Blow a kiss", expression: "kiss",
    bones: { ...base, ...contra, head: [2, 4, 4], chest: [0, 0, 0], ...gesture("kiss", "L") },
  },
  heartsup: {
    name: "Arms up!", expression: "laugh",
    bones: { ...base, chest: [-5, 0, 0], head: [-6, 0, 5], ...both({ clavicle: [0, 0, 16], upperArm: [-6, 0, 82], foreArm: [-10, 0, 22], hand: [0, 0, 8], index1: [0, 0, 6], middle1: [0, 0, 0], ring1: [0, 0, -4], pinky1: [0, 0, -10], index2: [0, 0, 0], middle2: [0, 0, 0], ring2: [0, 0, 0], pinky2: [0, 0, 0] }),
      upperLegL: [-20, 8, -8], lowerLegL: [62, 0, 0], footL: [26, 0, 4] },
  },
  shyfold: {
    name: "Shy sway", expression: "shy",
    bones: { ...base, hips: [0, 8, 4], spine: [2, 0, -5], chest: [3, -6, -3], head: [9, 12, 11], ...both({ clavicle: [0, 0, 2], upperArm: [-10, 0, -36], foreArm: [-30, -46, -14], hand: [0, 0, -14] }),
      upperLegL: [-6, -14, -9], lowerLegL: [10, 0, 0], footL: [0, -8, 4], upperLegR: [0, 8, 0] },
  },
  overshoulder: {
    name: "Over the shoulder", expression: "smirk",
    bones: { ...base, hips: [0, 58, 4], spine: [0, -6, -4], chest: [-3, -10, -4], neck: [0, -20, 2], head: [2, -34, 5], ...left({ clavicle: [0, 0, 4], upperArm: [18, 30, -8], foreArm: [-12, -92, -62], hand: [0, -10, -20] }), upperLegR: [-12, 0, 4], lowerLegR: [18, 0, 0], footR: [8, 0, 0] },
  },
  princesswave: {
    name: "Royal wave", expression: "sweet",
    bones: { ...base, ...contra, head: [0, 6, 5], ...gesture("wave", "L") },
  },
  wish: {
    name: "Make a wish", expression: "dreamy", gaze: [0, 0.2],
    bones: { ...base, ...contra, spine: [0, 0, 0], chest: [0, 0, 0], hips: [0, 0, 0], upperLegL: [-4, 0, -6], neck: [-3, 0, 0], head: [-7, 0, 4], ...gesture("wish", "both") },
  },
  leap: {
    name: "Fairy leap", hips: [0, 0.16, 0], expression: "happy",
    bones: { ...base, hips: [4, 0, 0], chest: [-8, 0, 0], head: [-4, 10, 0], ...both({ clavicle: [0, 0, 8], upperArm: [-6, 0, 46], foreArm: [-6, 0, 16], hand: [0, 0, -14] }),
      upperLegR: [-46, 0, 2], lowerLegR: [6, 0, 0], footR: [44, 0, 0], toesR: [10, 0, 0], upperLegL: [48, 0, -4], lowerLegL: [22, 0, 0], footL: [44, 0, 0], toesL: [10, 0, 0] },
  },
  dance: {
    name: "Dance floor", expression: "laugh",
    bones: { ...base, hips: [0, -12, -9], spine: [0, 6, 9], chest: [-2, 10, 7], head: [2, -4, -11], ...left({ clavicle: [0, 0, 14], upperArm: [-10, 0, 74], foreArm: [-20, 0, 46], hand: [0, 0, 10] }), ...right({ upperArm: [-10, 0, -20], foreArm: [-40, -30, 40], hand: [0, 0, 0] }),
      upperLegL: [-6, 12, 7], lowerLegL: [10, 0, 0], upperLegR: [-24, -10, 6], lowerLegR: [44, 0, 0], footR: [18, 0, 0] },
  },
  hairflip: {
    name: "Hair flick", expression: "confident",
    bones: { ...base, ...contra, chest: [-3, 4, -2], head: [-4, -6, 6], ...gesture("hair", "L") },
  },
  callme: {
    name: "Call me", expression: "wink",
    bones: { ...base, ...contra, chest: [0, 0, -2], head: [2, 2, -6], ...gesture("phone", "L") },
  },
  kickback: {
    name: "Heel pop", expression: "happy",
    bones: { ...base, hips: [0, 34, 3], spine: [0, -6, -3], chest: [-3, -10, -3], head: [0, -16, 6], ...both({ clavicle: [0, 0, 5], upperArm: [6, 0, -14], foreArm: [-10, 0, 10], hand: [0, 0, 34] }), upperLegL: [4, 0, -6], lowerLegL: [88, 0, 0], footL: [34, 0, 0] },
  },
  sidestep: {
    name: "Side step", hips: [0, -0.012, 0], expression: "confident",
    bones: { ...base, hips: [0, 0, 5], spine: [0, 0, -7], chest: [-2, 6, -5], head: [3, 8, 8], ...right({ clavicle: [0, 0, 4], upperArm: [18, 30, -8], foreArm: [-12, -92, -62], hand: [0, -10, -20] }), upperLegL: [-4, 14, 17], lowerLegL: [2, 0, 0], footL: [6, 0, -12], upperLegR: [-6, -6, -1], lowerLegR: [12, 0, 0] },
  },
};

/** Arm override while a handbag hangs from the left forearm. */
export const CARRY: Record<string, Vec3> = left({ clavicle: [0, 0, 2], upperArm: [-6, 4, -33], foreArm: [-62, -34, -10], hand: [0, 0, -18] });

export const EXPRESSIONS: Record<string, { name: string; morphs: Record<string, number> }> = {
  sweet: { name: "Sweet", morphs: { smile: 1.0, browUp: 0.12, mouthOpen: 0.09 } },
  happy: { name: "Joyful", morphs: { smile: 0.95, mouthOpen: 0.32, browUp: 0.35 } },
  dreamy: { name: "Dreamy", morphs: { smile: 0.35, blinkL: 0.34, blinkR: 0.34, browUp: 0.3 } },
  wonder: { name: "Wonder", morphs: { mouthOpen: 0.3, browUp: 0.8, wide: 0.55, smile: 0.35 } },
  confident: { name: "Confident", morphs: { smile: 0.4, blinkL: 0.18, blinkR: 0.18, browUp: 0.15 } },
  smirk: { name: "Attitude", morphs: { pout: 0.35, smile: 0.35, browUp: 0.35, blinkL: 0.22, blinkR: 0.22 } },
  pout: { name: "Pout", morphs: { pout: 0.9, browDown: 0.25, wide: 0.2 } },
  wink: { name: "Wink", morphs: { smile: 0.85, blinkL: 1, mouthOpen: 0.15, browUp: 0.2 } },
  laugh: { name: "Laughing", morphs: { smile: 1, mouthOpen: 0.5, browUp: 0.4, blinkL: 0.45, blinkR: 0.45 } },
  kiss: { name: "Kiss", morphs: { pout: 1, blinkL: 0.25, blinkR: 0.25, browUp: 0.3 } },
  daydream: { name: "Eyes closed", morphs: { smile: 0.6, blinkL: 1, blinkR: 1, browUp: 0.25 } },
  fierce: { name: "Fierce", morphs: { browDown: 0.6, blinkL: 0.24, blinkR: 0.24, pout: 0.3 } },
  gasp: { name: "Gasp", morphs: { mouthOpen: 0.55, wide: 0.9, browUp: 1 } },
  tender: { name: "Wistful", morphs: { sad: 0.6, browUp: 0.35, blinkL: 0.12, blinkR: 0.12 } },
  shy: { name: "Shy", morphs: { smile: 0.3, sad: 0.35, browUp: 0.2 } },
};
