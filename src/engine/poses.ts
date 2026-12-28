/** Pose and expression library. Bones rest axis-aligned, so every triple is a plain
 *  XYZ rotation in degrees seen from the front. Left-side bones only need writing once:
 *  "arm~" style keys mirror to the right. */
export type Vec3 = [number, number, number];
export interface Pose { name: string; bones: Record<string, Vec3>; hips?: Vec3; gaze?: [number, number]; expression?: string }

const both = (o: Record<string, Vec3>) => {
  const out: Record<string, Vec3> = {};
  for (const [k, [x, y, z]] of Object.entries(o)) { out[k + "L"] = [x, y, z]; out[k + "R"] = [x, -y, -z]; }
  return out;
};
const left = (o: Record<string, Vec3>) => Object.fromEntries(Object.entries(o).map(([k, v]) => [k + "L", v])) as Record<string, Vec3>;
const right = (o: Record<string, Vec3>) => Object.fromEntries(Object.entries(o).map(([k, [x, y, z]]) => [k + "R", [x, -y, -z]])) as Record<string, Vec3>;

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
};

/** Arm override while a handbag hangs from the left forearm. */
export const CARRY: Record<string, Vec3> = left({ clavicle: [0, 0, 2], upperArm: [-6, 4, -33], foreArm: [-62, -34, -10], hand: [0, 0, -18] });
/** Fingers closed round a wand. */
export const GRIP: Record<string, Vec3> = right(Object.fromEntries(["index", "middle", "ring", "pinky"].flatMap((f) => [[f + "1", [14, 0, -46]], [f + "2", [10, 0, -58]], [f + "3", [0, 0, -36]]])) as Record<string, Vec3>);

export const EXPRESSIONS: Record<string, { name: string; morphs: Record<string, number> }> = {
  sweet: { name: "Sweet", morphs: { smile: 1.0, browUp: 0.12, mouthOpen: 0.09 } },
  happy: { name: "Joyful", morphs: { smile: 0.95, mouthOpen: 0.32, browUp: 0.35 } },
  dreamy: { name: "Dreamy", morphs: { smile: 0.35, blinkL: 0.34, blinkR: 0.34, browUp: 0.3 } },
  wonder: { name: "Wonder", morphs: { mouthOpen: 0.3, browUp: 0.8, wide: 0.55, smile: 0.35 } },
  confident: { name: "Confident", morphs: { smile: 0.4, blinkL: 0.18, blinkR: 0.18, browUp: 0.15 } },
  smirk: { name: "Attitude", morphs: { pout: 0.35, smile: 0.35, browUp: 0.35, blinkL: 0.22, blinkR: 0.22 } },
  pout: { name: "Pout", morphs: { pout: 0.9, browDown: 0.25, wide: 0.2 } },
  wink: { name: "Wink", morphs: { smile: 0.85, blinkL: 1, mouthOpen: 0.15, browUp: 0.2 } },
  shy: { name: "Shy", morphs: { smile: 0.3, sad: 0.35, browUp: 0.2 } },
};
