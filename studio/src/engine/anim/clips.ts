// Animation clips as keyframe data (degrees, frames at 30 fps) and a seekable evaluator.
// Conventions: shoulderPitch 0 = arm down, 90 = forward, 180 = up; shoulderRoll 0 = against body, 90 = straight out;
// hipPitch + = leg forward; headYaw + = to the left of the character; headPitch + = down; torsoPitch + = lean forward.
// elbow + = forearm forward/up, knee + = heel back; waistPitch/Yaw/Roll bend the upper body at the hips.
// Timings measured on the reference (reconstruction report D, section 8); rig-space angles are estimates.
import { evalTrack, Key } from "../core/ease";
import { Registry } from "../core/registry";

export type Pose = Record<string, number>;
export type Clip = { loop?: boolean; period?: number; tracks: Record<string, Key[]> };

export const clips = new Registry<Clip>("clip");
const both = (name: string, keys: Key[]) => ({ ["L." + name]: keys, ["R." + name]: keys });

clips.add("rest", { tracks: {} });
clips.add("shrugOut", { tracks: both("shoulderRoll", [{ f: 0, v: 0 }, { f: 2, v: 40, ease: "backOut" }, { f: 3, v: 42 }, { f: 15, v: 35, ease: "settle" }]) });
clips.add("wave", {
  tracks: {
    "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 3, v: 165, ease: "snap" }, { f: 26, v: 165 }, { f: 28, v: 0, ease: "snap" }],
    "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 3, v: 72, ease: "snap" }, { f: 8.75, v: 24, ease: "sine" }, { f: 14.5, v: 72, ease: "sine" }, { f: 20.25, v: 24, ease: "sine" }, { f: 26, v: 72, ease: "sine" }, { f: 28, v: 0, ease: "snap" }],
  },
});
clips.add("handUpQuick", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 2, v: 120, ease: "snap" }], "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 2, v: 15, ease: "snap" }] } });
// a hand held up in front, a little inward (two glowing hands side by side, "promise")
clips.add("handUpInR", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 4, v: 82, ease: "snap" }], "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 4, v: -14, ease: "snap" }] } });
clips.add("handUpInL", { tracks: { "L.shoulderPitch": [{ f: 0, v: 0 }, { f: 4, v: 82, ease: "snap" }], "L.shoulderRoll": [{ f: 0, v: 0 }, { f: 4, v: -14, ease: "snap" }] } });
// the glowing palm shown beside the body at chest height (never in front of the face)
clips.add("showHand", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 4, v: 72, ease: "snap" }], "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 4, v: 26, ease: "snap" }] } });
// legs like jelly: the body sags and wobbles, arms hang a little out
clips.add("jelly", { loop: true, period: 16, tracks: { rootY: [{ f: 0, v: -0.05 }, { f: 8, v: -0.3, ease: "sine" }, { f: 16, v: -0.05, ease: "sine" }], torsoPitch: [{ f: 0, v: 6 }, { f: 8, v: 12, ease: "sine" }, { f: 16, v: 6, ease: "sine" }], headRoll: [{ f: 0, v: -5 }, { f: 8, v: 5, ease: "sine" }, { f: 16, v: -5, ease: "sine" }], "L.hipPitch": [{ f: 0, v: 4 }, { f: 8, v: -6, ease: "sine" }, { f: 16, v: 4, ease: "sine" }], "R.hipPitch": [{ f: 0, v: -6 }, { f: 8, v: 4, ease: "sine" }, { f: 16, v: -6, ease: "sine" }] } });
// pokretlo (21.12.2026): hands on the belt dial, clapping, a jar shaken so fast the arms blur, both arms reaching out
clips.add("dialTwist", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 4, v: 4, ease: "snap" }], "R.elbow": [{ f: 0, v: 0 }, { f: 4, v: 52, ease: "snap" }], "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 4, v: -12, ease: "snap" }], headPitch: [{ f: 0, v: 0 }, { f: 4, v: 14, ease: "snap" }] } });
clips.add("dialPull", { loop: true, period: 10, tracks: {
  ...both("shoulderPitch", [{ f: 0, v: 30 }, { f: 5, v: 40, ease: "sine" }, { f: 10, v: 30, ease: "sine" }]), ...both("shoulderRoll", [{ f: 0, v: -22 }]),
  torsoPitch: [{ f: 0, v: -4 }, { f: 5, v: -10, ease: "sine" }, { f: 10, v: -4, ease: "sine" }], headPitch: [{ f: 0, v: 10 }], headRoll: [{ f: 0, v: -4 }, { f: 5, v: 4, ease: "sine" }, { f: 10, v: -4, ease: "sine" }] } });
clips.add("clap", { loop: true, period: 8, tracks: {
  ...both("shoulderPitch", [{ f: 0, v: 38 }]), ...both("elbow", [{ f: 0, v: 48 }]), rootY: [{ f: 0, v: 0 }, { f: 4, v: 0.12, ease: "sine" }, { f: 8, v: 0, ease: "sine" }], ...both("shoulderRoll", [{ f: 0, v: 6 }, { f: 4, v: -16, ease: "sine" }, { f: 8, v: 6, ease: "sine" }]) } });
clips.add("jarShake", { loop: true, period: 3, tracks: {
  ...both("shoulderPitch", [{ f: 0, v: 50 }, { f: 1.5, v: 82, ease: "sine" }, { f: 3, v: 50, ease: "sine" }]), "R.shoulderRoll": [{ f: 0, v: -18 }, { f: 1.5, v: 4, ease: "sine" }, { f: 3, v: -18, ease: "sine" }],
  "L.shoulderRoll": [{ f: 0, v: 4 }, { f: 1.5, v: -18, ease: "sine" }, { f: 3, v: 4, ease: "sine" }], headPitch: [{ f: 0, v: 8 }] } });
clips.add("holdUp", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 4, v: 95, ease: "snap" }], "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 4, v: -6, ease: "snap" }] } });
clips.add("reachBoth", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 3, v: 55, ease: "snap" }]), ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 3, v: -12, ease: "snap" }]), torsoPitch: [{ f: 0, v: 0 }, { f: 3, v: 8, ease: "snap" }] } });
clips.add("flail", { loop: true, period: 10, tracks: {
  "L.shoulderPitch": [{ f: 0, v: 120 }, { f: 5, v: 160, ease: "sine" }, { f: 10, v: 120, ease: "sine" }], "R.shoulderPitch": [{ f: 0, v: 160 }, { f: 5, v: 120, ease: "sine" }, { f: 10, v: 160, ease: "sine" }],
  ...both("shoulderRoll", [{ f: 0, v: 35 }]) } });
clips.add("pointUp", {
  tracks: {
    "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 2, v: 135, ease: "snap" }, { f: 3, v: 145, ease: "backOut" }, { f: 5, v: 140 }, { f: 18, v: 140 }, { f: 20, v: 0, ease: "snap" }],
    "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 3, v: 20, ease: "snap" }, { f: 18, v: 20 }, { f: 20, v: 0, ease: "snap" }],
  },
});
clips.add("armsUp", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 2, v: 160, ease: "backOut" }]), ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 2, v: 20, ease: "snap" }]) } });
clips.add("castForward", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 7, v: 95, ease: "snap" }, { f: 9, v: 90 }], torsoPitch: [{ f: 0, v: 0 }, { f: 9, v: 0 }, { f: 11, v: -10, ease: "snap" }] } });
clips.add("castUpBoth", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 4, v: 150, ease: "snap" }]), ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 4, v: 25, ease: "snap" }]) } });
clips.add("reachForward", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 3, v: 62, ease: "snap" }] } }); // arm held forward and down, as in S24
clips.add("heart", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 4, v: 52, ease: "snap" }], "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 4, v: -28, ease: "snap" }] } }); // right hand to the chest
clips.add("presentPlate", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 14, v: 80, ease: "smooth" }] } });
clips.add("cheerLoop", {
  loop: true, period: 12,
  tracks: {
    "L.shoulderPitch": [{ f: 0, v: 150 }, { f: 6, v: 175, ease: "sine" }, { f: 12, v: 150, ease: "sine" }],
    "R.shoulderPitch": [{ f: 0, v: 175 }, { f: 6, v: 150, ease: "sine" }, { f: 12, v: 175, ease: "sine" }],
    ...both("shoulderRoll", [{ f: 0, v: 20 }]),
    rootY: [{ f: 0, v: 0 }, { f: 3, v: 0.15, ease: "sine" }, { f: 6, v: 0, ease: "sine" }, { f: 9, v: 0.15, ease: "sine" }, { f: 12, v: 0, ease: "sine" }],
  },
});
// 22.12.2026: walking and running with elbows, knees, a bobbing body and counter-rotating shoulders
const osc = (a: number, b: number, P: number, ph = 0): Key[] => // a at phase 0, b half a loop later; ph = shift in frames
  Array.from({ length: 9 }, (_, i) => ({ f: (i * P) / 8, v: (a + b) / 2 + ((a - b) / 2) * Math.cos(2 * Math.PI * (i / 8 - ph / P)), ease: "linear" }));
clips.add("walk", {
  loop: true, period: 20,
  tracks: {
    "L.shoulderPitch": osc(-32, 34, 20), "R.shoulderPitch": osc(34, -32, 20), ...both("shoulderRoll", [{ f: 0, v: 5 }]),
    "L.elbow": osc(12, 46, 20), "R.elbow": osc(46, 12, 20),
    "L.hipPitch": osc(32, -30, 20), "R.hipPitch": osc(-30, 32, 20),
    "L.knee": osc(2, 40, 20, 4), "R.knee": osc(40, 2, 20, 4),
    waistYaw: osc(-7, 7, 20), waistRoll: osc(2.5, -2.5, 20, 5), torsoPitch: [{ f: 0, v: 3 }],
    rootY: osc(-0.07, 0.05, 10),
  },
});
// the Papafritas dance (22.12.2026): 135 beats a minute like the music mood "frytki", so one beat is 13.33 frames; the hips swing,
// the knees bounce on every beat and the hands take turns tossing fries over the shoulder
const BEAT = 1800 / 135, DANCE = 2 * BEAT, wave = (a: number, b: number, ph = 0) => osc(a, b, DANCE, ph), bounce = (a: number, b: number, ph = 0): Key[] => [...osc(a, b, BEAT, ph), ...osc(a, b, BEAT, ph).slice(1).map((k) => ({ ...k, f: k.f + BEAT }))];
clips.add("frytki", { loop: true, period: DANCE, tracks: {
  "L.shoulderPitch": wave(150, 48), "R.shoulderPitch": wave(48, 150), ...both("shoulderRoll", bounce(26, 14)),
  "L.elbow": wave(38, 104, 2), "R.elbow": wave(104, 38, 2),
  waistRoll: wave(13, -13), waistYaw: wave(-12, 12, 3), headRoll: wave(-11, 11, 1), headPitch: bounce(7, -5), headYaw: wave(8, -8),
  "L.hipPitch": bounce(34, 2), "R.hipPitch": bounce(34, 2), ...both("knee", bounce(34, 2)), rootY: bounce(-0.16, 0.05),
} });
/** everybody joins in: both hands in the air, a jump on every beat */
clips.add("frytkiSkok", { loop: true, period: DANCE, tracks: {
  ...both("shoulderPitch", bounce(118, 168)), ...both("shoulderRoll", bounce(30, 16)), ...both("elbow", bounce(62, 14)),
  waistRoll: wave(7, -7), headRoll: wave(-9, 9), headPitch: bounce(4, -10), ...both("hipPitch", bounce(28, 0)), ...both("knee", bounce(28, 0)), rootY: bounce(-0.1, 0.62),
} });
// potrzasanie (22.12.2026): a polite nod, a present held at the ear and shaken, hips that sway on their own, a foot tapping the beat
clips.add("nod", { loop: true, period: 14, tracks: { headPitch: [{ f: 0, v: -2 }, { f: 7, v: 16, ease: "sine" }, { f: 14, v: -2, ease: "sine" }] } });
clips.add("giftHold", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 4, v: 42, ease: "snap" }], "R.elbow": [{ f: 0, v: 0 }, { f: 4, v: 58, ease: "snap" }], "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 4, v: -8, ease: "snap" }] } });
clips.add("giftEar", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 8, v: 112, ease: "smooth" }], "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 8, v: 34, ease: "smooth" }], "R.elbow": [{ f: 0, v: 0 }, { f: 8, v: 70, ease: "smooth" }], headRoll: [{ f: 0, v: 0 }, { f: 8, v: 10, ease: "smooth" }] } });
clips.add("giftShake", { loop: true, period: 4, tracks: {
  "R.shoulderPitch": [{ f: 0, v: 104 }, { f: 2, v: 122, ease: "sine" }, { f: 4, v: 104, ease: "sine" }], "R.shoulderRoll": [{ f: 0, v: 30 }, { f: 2, v: 40, ease: "sine" }, { f: 4, v: 30, ease: "sine" }], "R.elbow": [{ f: 0, v: 70 }], headRoll: [{ f: 0, v: 10 }] } });
clips.add("hipSway", { loop: true, period: DANCE, tracks: { waistRoll: wave(11, -11), waistYaw: wave(-8, 8, 3), rootY: bounce(-0.08, 0.02), ...both("shoulderPitch", [{ f: 0, v: 28 }]), ...both("elbow", [{ f: 0, v: 96 }]), ...both("shoulderRoll", [{ f: 0, v: -30 }]) } });
clips.add("footTap", { loop: true, period: BEAT, tracks: { "R.hipPitch": [{ f: 0, v: 4 }, { f: BEAT / 2, v: 24, ease: "sine" }, { f: BEAT, v: 4, ease: "sine" }], "R.knee": [{ f: 0, v: 4 }, { f: BEAT / 2, v: 30, ease: "sine" }, { f: BEAT, v: 4, ease: "sine" }] } });
clips.add("runLeaning", {
  loop: true, period: 14,
  tracks: {
    torsoPitch: [{ f: 0, v: 14 }], headPitch: [{ f: 0, v: -14 }], waistPitch: [{ f: 0, v: 6 }],
    "L.shoulderPitch": osc(-55, 60, 14), "R.shoulderPitch": osc(60, -55, 14), ...both("shoulderRoll", [{ f: 0, v: 8 }]), ...both("elbow", [{ f: 0, v: 82 }]),
    "L.hipPitch": osc(58, -42, 14), "R.hipPitch": osc(-42, 58, 14),
    "L.knee": osc(25, 88, 14, 3), "R.knee": osc(88, 25, 14, 3),
    waistYaw: osc(-12, 12, 14), rootY: osc(-0.05, 0.22, 7),
  },
});

/** pose of a clip at local frame f (frames since the clip started). Pure and seekable. */
export const evalClip = (id: string, f: number): Pose => {
  const c = clips.get(id);
  const lf = c.loop && c.period ? ((f % c.period) + c.period) % c.period : f;
  const pose: Pose = {};
  for (const [name, keys] of Object.entries(c.tracks)) pose[name] = evalTrack(keys, lf);
  return pose;
};
// zero (22.12.2026): kneeling (knights style and on both knees), brushing dust off the trousers, a limp body in flight, hanging arms
const hold = (v: number, n = 5, from = 0): Key[] => [{ f: 0, v: from }, { f: n, v, ease: "snap" }];
clips.add("kneel", { tracks: { rootY: hold(-1), "R.hipPitch": hold(90), "R.knee": hold(90), "L.hipPitch": hold(0), "L.knee": hold(88), headPitch: hold(16), "R.shoulderPitch": hold(34), "R.elbow": hold(40), "L.shoulderPitch": hold(6), "R.shoulderRoll": hold(4), "L.shoulderRoll": hold(6) } });
clips.add("kneelBoth", { tracks: { rootY: hold(-1), ...both("hipPitch", hold(0)), ...both("knee", hold(88)), ...both("shoulderPitch", hold(16)), ...both("shoulderRoll", hold(12)), waistPitch: hold(6) } });
clips.add("brush", { loop: true, period: 14, tracks: { waistPitch: [{ f: 0, v: 14 }], headPitch: [{ f: 0, v: 20 }], "R.shoulderPitch": osc(34, 6, 14), "R.elbow": osc(30, 8, 14), "L.shoulderPitch": osc(6, 34, 14), "L.elbow": osc(8, 30, 14), ...both("shoulderRoll", [{ f: 0, v: 3 }]) } });
clips.add("thrown", { tracks: { ...both("shoulderPitch", hold(105, 3)), ...both("shoulderRoll", hold(16, 3)), ...both("hipPitch", hold(62, 3)), ...both("knee", hold(18, 3)), waistPitch: hold(26, 3), headPitch: hold(14, 3) } });
clips.add("calm", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 2 }]), ...both("shoulderRoll", [{ f: 0, v: 5 }]), ...both("elbow", [{ f: 0, v: 8 }]) } });
clips.add("fists", { tracks: { ...both("shoulderPitch", hold(12, 4)), ...both("shoulderRoll", hold(24, 4)), ...both("elbow", hold(40, 4)), waistPitch: hold(-4, 4) } });
// gwiazdka (23.12.2026): pointing at a star (down at the snow, up at the sky, held), the guilty hand hidden behind the back,
// an elbow raised instead of a finger, the star held at the belly, winding up and throwing, hands in pockets, scratching the head,
// counting on fingers, stamping a foot, flying with arms out
clips.add("pointDown", { tracks: { "R.shoulderPitch": [{ f: 0, v: 20 }, { f: 3, v: 58, ease: "snap" }], "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 3, v: 8, ease: "snap" }], headPitch: [{ f: 0, v: 0 }, { f: 3, v: 16, ease: "snap" }] } });
clips.add("pointSky", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 3, v: 150, ease: "backOut" }], "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 3, v: 14, ease: "snap" }], headPitch: [{ f: 0, v: 0 }, { f: 4, v: -14, ease: "snap" }] } });
clips.add("pointFwd", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 3, v: 100, ease: "backOut" }], "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 3, v: 6, ease: "snap" }], torsoPitch: [{ f: 0, v: 0 }, { f: 3, v: 5, ease: "snap" }] } });
clips.add("hideHand", { tracks: { "R.shoulderPitch": [{ f: 0, v: 40 }, { f: 3, v: -38, ease: "snap" }], "R.elbow": [{ f: 0, v: 0 }, { f: 3, v: 48, ease: "snap" }], "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 3, v: -10, ease: "snap" }] } });
clips.add("elbowUp", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 3, v: 118, ease: "backOut" }], "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 3, v: 62, ease: "snap" }], "R.elbow": [{ f: 0, v: 0 }, { f: 3, v: 105, ease: "snap" }] } });
clips.add("starHold", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 4, v: 42, ease: "snap" }]), ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 4, v: -16, ease: "snap" }]), ...both("elbow", [{ f: 0, v: 0 }, { f: 4, v: 46, ease: "snap" }]) } });
clips.add("windUp", { loop: true, period: 9, tracks: { "R.shoulderPitch": [{ f: 0, v: -30 }, { f: 3, v: 90, ease: "sine" }, { f: 5, v: 170, ease: "sine" }, { f: 7, v: 90, ease: "sine" }, { f: 9, v: -30, ease: "sine" }], "R.shoulderRoll": [{ f: 0, v: 30 }], torsoPitch: [{ f: 0, v: -4 }] } });
clips.add("throwUp", { tracks: { "R.shoulderPitch": [{ f: 0, v: 10 }, { f: 4, v: -45, ease: "sine" }, { f: 8, v: 168, ease: "snap" }], "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 8, v: 12, ease: "snap" }], torsoPitch: [{ f: 0, v: 0 }, { f: 4, v: 8, ease: "sine" }, { f: 8, v: -10, ease: "snap" }], headPitch: [{ f: 0, v: 0 }, { f: 9, v: -18, ease: "snap" }] } });
clips.add("pockets", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 30 }, { f: 3, v: -6, ease: "snap" }]), ...both("shoulderRoll", [{ f: 0, v: 30 }, { f: 3, v: 4, ease: "snap" }]), ...both("elbow", [{ f: 0, v: 0 }, { f: 3, v: 22, ease: "snap" }]) } });
clips.add("scratchHead", { loop: true, period: 8, tracks: { "R.shoulderPitch": [{ f: 0, v: 148 }], "R.shoulderRoll": [{ f: 0, v: 58 }, { f: 4, v: 64, ease: "sine" }, { f: 8, v: 58, ease: "sine" }], "R.elbow": [{ f: 0, v: 96 }, { f: 4, v: 108, ease: "sine" }, { f: 8, v: 96, ease: "sine" }], headRoll: [{ f: 0, v: 6 }] } });
clips.add("countFingers", { loop: true, period: 14, tracks: { "L.shoulderPitch": [{ f: 0, v: 74 }], "L.shoulderRoll": [{ f: 0, v: -10 }], "L.elbow": [{ f: 0, v: 40 }, { f: 7, v: 52, ease: "sine" }, { f: 14, v: 40, ease: "sine" }], "R.shoulderPitch": [{ f: 0, v: 62 }, { f: 7, v: 70, ease: "sine" }, { f: 14, v: 62, ease: "sine" }], "R.shoulderRoll": [{ f: 0, v: -22 }], "R.elbow": [{ f: 0, v: 44 }] } });
clips.add("stomp", { loop: true, period: 10, tracks: { "R.hipPitch": [{ f: 0, v: 0 }, { f: 3, v: 28, ease: "sine" }, { f: 5, v: 0, ease: "snap" }, { f: 10, v: 0 }], "R.knee": [{ f: 0, v: 0 }, { f: 3, v: 40, ease: "sine" }, { f: 5, v: 0, ease: "snap" }], rootY: [{ f: 0, v: 0 }, { f: 5, v: -0.06, ease: "snap" }, { f: 8, v: 0, ease: "sine" }] } });
clips.add("fly", { loop: true, period: 16, tracks: { ...both("shoulderPitch", [{ f: 0, v: 40 }, { f: 8, v: 60, ease: "sine" }, { f: 16, v: 40, ease: "sine" }]), ...both("shoulderRoll", [{ f: 0, v: 70 }]), "L.hipPitch": [{ f: 0, v: 18 }, { f: 8, v: -12, ease: "sine" }, { f: 16, v: 18, ease: "sine" }], "R.hipPitch": [{ f: 0, v: -12 }, { f: 8, v: 18, ease: "sine" }, { f: 16, v: -12, ease: "sine" }], ...both("knee", [{ f: 0, v: 30 }]) } });
// jutro (24.12.2026): a deep stage bow, a doughnut lifted to the mouth and back (loop), both hands pulling a cap down over the eyes,
// a proud raised finger like at a speech, both hands offering something on open palms
clips.add("bow", { loop: true, period: 22, tracks: { waistPitch: [{ f: 0, v: 0 }, { f: 7, v: 38, ease: "smooth" }, { f: 14, v: 38 }, { f: 22, v: 0, ease: "smooth" }], headPitch: [{ f: 0, v: 0 }, { f: 7, v: 14, ease: "smooth" }, { f: 22, v: 0, ease: "smooth" }], "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 7, v: 30, ease: "smooth" }, { f: 22, v: 0, ease: "smooth" }], "R.elbow": [{ f: 0, v: 0 }, { f: 7, v: 70, ease: "smooth" }, { f: 22, v: 0, ease: "smooth" }], "L.shoulderPitch": [{ f: 0, v: 0 }, { f: 7, v: -30, ease: "smooth" }, { f: 22, v: 0, ease: "smooth" }] } });
clips.add("munch", { loop: true, period: 16, tracks: { "R.shoulderPitch": [{ f: 0, v: 30 }, { f: 6, v: 70, ease: "smooth" }, { f: 9, v: 70 }, { f: 16, v: 30, ease: "smooth" }], "R.elbow": [{ f: 0, v: 40 }, { f: 6, v: 105, ease: "smooth" }, { f: 9, v: 105 }, { f: 16, v: 40, ease: "smooth" }], "R.shoulderRoll": [{ f: 0, v: -6 }, { f: 6, v: -22, ease: "smooth" }, { f: 16, v: -6, ease: "smooth" }], headPitch: [{ f: 0, v: 0 }, { f: 7, v: -8, ease: "sine" }, { f: 16, v: 0, ease: "sine" }] } });
clips.add("capDown", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 5, v: 150, ease: "smooth" }]), ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 5, v: 28, ease: "smooth" }]), ...both("elbow", [{ f: 0, v: 0 }, { f: 5, v: 52, ease: "smooth" }]), headPitch: [{ f: 0, v: 0 }, { f: 6, v: 10, ease: "smooth" }] } });
clips.add("fingerUp", { tracks: { "R.shoulderPitch": [{ f: 0, v: 0 }, { f: 4, v: 150, ease: "backOut" }], "R.shoulderRoll": [{ f: 0, v: 0 }, { f: 4, v: 18, ease: "snap" }], torsoPitch: [{ f: 0, v: 0 }, { f: 4, v: -6, ease: "snap" }] } });
clips.add("offer", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 8, v: 64, ease: "smooth" }]), ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 8, v: -12, ease: "smooth" }]), ...both("elbow", [{ f: 0, v: 0 }, { f: 8, v: 20, ease: "smooth" }]) } });
// polnoc (26.12.2026): both hands over the ears (a firework is coming), and a sleepy head that droops to one side
clips.add("earsCover", { tracks: { ...both("shoulderPitch", [{ f: 0, v: 0 }, { f: 4, v: 146, ease: "snap" }]), ...both("shoulderRoll", [{ f: 0, v: 0 }, { f: 4, v: 62, ease: "snap" }]), ...both("elbow", [{ f: 0, v: 0 }, { f: 4, v: 104, ease: "snap" }]), headPitch: [{ f: 0, v: 0 }, { f: 5, v: 6, ease: "smooth" }] } });
clips.add("doze", { tracks: { headRoll: [{ f: 0, v: 0 }, { f: 18, v: 16, ease: "smooth" }], headPitch: [{ f: 0, v: 0 }, { f: 18, v: 14, ease: "smooth" }] } });
