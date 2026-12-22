// The life layer (Michał 22.12.2026: "postacie mają się lepiej zachowywać, bardziej ludzko"): laid over the clips of every
// actor, so nobody ever stands like a figure on a shelf. Breathing, weight shifts, glances at the others, arms that hang
// loosely with a bent elbow, a gesture that fits the emotion on every change of face, and a cartoon take (small hop,
// squash and stretch) on strong ones. Clips win: a channel animated by a clip is never overridden, only the free ones move.
// Pure function of the frame. Actor "life": 0 switches it off, 0.5 calms it down (default 1).
import { ease } from "../core/ease";
import { hash01 } from "../core/rng";
import type { Pose } from "./clips";

export type Emotion = "joy" | "laugh" | "shock" | "worry" | "anger" | "smug" | "sad" | "calm";
export const EMOTION: Record<string, Emotion> = {
  bigHappy: "joy", dotSmile: "joy", happyArcs: "joy", laugh: "laugh", hollowShock: "shock", scream: "shock", mouthSmall: "shock",
  worried: "worry", nervous: "worry", disgust: "worry", angryTalk: "anger", angryFrown: "anger", grittedAngry: "anger",
  smug: "smug", deadpan: "sad", blank: "calm", neutralTalk: "calm", eyesClosedTalk: "calm", yawn: "sad",
};
type Gesture = { pose: Pose; shake?: [string, number, number][] }; // shake: channel, amplitude, period in frames
const G: Record<Emotion, Gesture[]> = {
  joy: [
    { pose: { "L.shoulderPitch": 48, "R.shoulderPitch": 48, "L.shoulderRoll": 26, "R.shoulderRoll": 26, "L.elbow": 82, "R.elbow": 82, waistPitch: -5, headPitch: -5 }, shake: [["rootY", 0.09, 9]] },
    { pose: { "L.shoulderPitch": 30, "L.shoulderRoll": 34, "L.elbow": 88, headRoll: 7, waistRoll: -4, waistYaw: 7 } },
  ],
  laugh: [{ pose: { "R.shoulderPitch": 18, "R.shoulderRoll": 12, "R.elbow": 78, "L.shoulderRoll": 16, "L.elbow": 34, waistPitch: 9, headPitch: -12 }, shake: [["rootY", 0.07, 6], ["waistPitch", 4, 6]] }],
  shock: [
    { pose: { "L.shoulderPitch": 42, "R.shoulderPitch": 42, "L.shoulderRoll": 34, "R.shoulderRoll": 34, "L.elbow": 96, "R.elbow": 96, waistPitch: -11, headPitch: 5 }, shake: [["headYaw", 1.6, 4]] },
    { pose: { "L.shoulderPitch": 14, "R.shoulderPitch": 14, "L.shoulderRoll": 40, "R.shoulderRoll": 40, "L.elbow": 40, "R.elbow": 40, waistPitch: -9 }, shake: [["headYaw", 1.6, 4]] },
  ],
  worry: [
    { pose: { "L.shoulderPitch": 26, "L.shoulderRoll": 22, "L.elbow": 104, waistRoll: 4, waistPitch: 5, headRoll: -7, headPitch: 5 } },
    { pose: { "L.shoulderPitch": 20, "R.shoulderPitch": 20, "L.shoulderRoll": 20, "R.shoulderRoll": 20, "L.elbow": 62, "R.elbow": 62, waistPitch: 6, headRoll: 6 }, shake: [["waistYaw", 2.5, 16]] },
  ],
  anger: [{ pose: { "L.shoulderPitch": 12, "R.shoulderPitch": 12, "L.shoulderRoll": 17, "R.shoulderRoll": 17, "L.elbow": 78, "R.elbow": 78, waistPitch: 10, headPitch: -7 }, shake: [["L.elbow", 7, 5], ["R.elbow", 7, 5]] }],
  smug: [
    { pose: { "L.shoulderPitch": 26, "L.shoulderRoll": 36, "L.elbow": 86, waistPitch: -6, headRoll: 8, headPitch: -5, waistYaw: 8 } },
    { pose: { "L.shoulderRoll": 28, "R.shoulderRoll": 28, "L.shoulderPitch": 18, "R.shoulderPitch": 18, "L.elbow": 74, "R.elbow": 74, waistPitch: -5, headRoll: -8 } },
  ],
  sad: [{ pose: { waistPitch: 9, headPitch: 9, "L.elbow": 6, "R.elbow": 6, headRoll: 5 } }],
  calm: [
    { pose: { "L.shoulderPitch": 24, "L.shoulderRoll": 18, "L.elbow": 72, waistYaw: -6, headRoll: 4 }, shake: [["L.elbow", 9, 14]] },
    { pose: { "L.shoulderPitch": 22, "R.shoulderPitch": 22, "L.shoulderRoll": 20, "R.shoulderRoll": 20, "L.elbow": 66, "R.elbow": 66, waistPitch: 3 }, shake: [["L.elbow", 8, 14], ["R.elbow", 8, 14]] },
  ],
};

export type LifeInput = {
  f: number; seed: number;
  faces: { f: number; v: string }[];
  /** speaking right now: livelier hands */
  talking: boolean;
  /** walking or running along a path */
  moving: boolean;
  /** the right hand carries or shows something: it does not gesture */
  handsFull: boolean;
  /** direction (degrees, relative to where the body faces) of someone worth a glance, if any */
  other?: number;
  /** elbow room: 1 = free, 0 = somebody stands right beside, so the arms stay close to the body */
  room?: number;
  amount: number;
};

const S = (f: number, period: number, ph = 0) => Math.sin(2 * Math.PI * (f / period + ph));
/** a value that sits still, then moves to the next one in 6 frames, like a real glance */
const glance = (f: number, seed: number, ch: number, every: number) => {
  const off = hash01(ch * 13 + 5, seed) * every, k = Math.floor((f + off) / every), u = ease("snap", (f + off - k * every) / 6);
  const at = (n: number) => hash01(n * 31 + ch, seed) * 2 - 1;
  return at(k - 1) + (at(k) - at(k - 1)) * u;
};

/** adds the life layer to a pose; returns where the eyes glance too */
export const addLife = (pose: Pose, q: LifeInput): { pose: Pose; look?: [number, number] } => {
  const { f, seed, amount: A } = q;
  if (A <= 0) return { pose };
  const out: Pose = { ...pose }, free = (k: string) => pose[k] === undefined;
  const tight = q.room ?? 1;
  const add = (k: string, v: number) => { out[k] = (out[k] ?? 0) + v * A * (/shoulder|elbow/.test(k) ? tight : 1); };
  const armFree = (s: "L" | "R") => free(`${s}.shoulderPitch`) && free(`${s}.shoulderRoll`) && !(s === "R" && q.handsFull);

  // the emotion on the face, and how long ago it changed
  let cur = q.faces[0]?.v ?? "neutralTalk", since = f + 1e3, idx = 0;
  q.faces.forEach((k, i) => { if (k.f <= f) { cur = k.v; idx = i; since = i === 0 && k.f <= 0 ? f + 6 : f - k.f; } });
  const mood = EMOTION[cur] ?? "calm";

  if (q.moving) { add("headYaw", glance(f, seed, 1, 46) * 5); return { pose: out }; }

  // breathing and weight shifting from foot to foot
  const ph = hash01(3, seed);
  add("rootY", -0.02 + 0.02 * S(f, 84, ph)); add("waistPitch", 1.2 * S(f, 84, ph + 0.2));
  const sway = S(f, 118, ph * 3);
  add("waistRoll", 2.0 * sway); add("waistYaw", 3.2 * S(f, 146, ph * 2));
  for (const s of ["L", "R"] as const) if (armFree(s)) {
    const sg = s === "L" ? 1 : -1;
    add(`${s}.shoulderRoll`, 6 + 1.5 * sway * sg); add(`${s}.shoulderPitch`, 2 + 3 * S(f, 92, ph + (sg > 0 ? 0 : 0.3))); if (free(`${s}.elbow`)) add(`${s}.elbow`, 15 + 3 * S(f, 84, ph));
  }

  // glances: mostly around the camera, now and then at the person next to them
  const g1 = glance(f, seed, 7, 44), toOther = q.other !== undefined && hash01(Math.floor(f / 44) * 7 + 2, seed) < 0.45;
  const yaw = toOther ? Math.max(-30, Math.min(30, q.other! * 0.6)) : g1 * 7;
  const prevOther = q.other !== undefined && hash01((Math.floor(f / 44) - 1) * 7 + 2, seed) < 0.45, u44 = ease("snap", (f % 44) / 6);
  const prevYaw = f < 44 ? yaw : prevOther ? Math.max(-30, Math.min(30, q.other! * 0.6)) : g1 * 7;
  add("headYaw", prevYaw + (yaw - prevYaw) * u44); add("headPitch", glance(f, seed, 9, 58) * 3); add("headRoll", glance(f, seed, 11, 66) * 3.5);

  // a gesture on every change of face, and again every second and a half while the shot goes on
  const every = q.talking ? 34 : 50, round = Math.floor(since / every), t = since - round * every, list = G[mood];
  const wants = round === 0 || q.talking || hash01(round * 17 + idx * 5, seed) < 0.7;
  if (wants) {
    const ges = list[Math.floor(hash01(idx * 11 + round * 3 + 1, seed) * list.length) % list.length], flip = hash01(idx * 5 + round * 7 + 2, seed) < 0.5 && !q.handsFull;
    const hold = every - 12, e = t < 6 ? ease("backOut", t / 6) : t < hold ? 1 : 1 - ease("smooth", (t - hold) / 11);
    const strength = round === 0 ? 1 : 0.75;
    const name = (k: string) => (flip ? k.replace(/^([LR])\./, (_, s) => (s === "L" ? "R." : "L.")) : k), sgn = (k: string) => (flip && /Yaw|Roll/.test(k) && !/shoulder/.test(k) ? -1 : 1);
    const ok = (k: string) => { const m = /^([LR])\./.exec(k); return m ? armFree(m[1] as "L" | "R") && free(k) : true; };
    for (const [k0, v] of Object.entries(ges.pose)) { const k = name(k0); if (ok(k)) add(k, v * e * strength * sgn(k0)); }
    for (const [k0, a, p] of ges.shake ?? []) { const k = name(k0); if (ok(k)) add(k, a * e * S(f, p)); }
  }
  // the cartoon take: a dip, a stretch upward, a soft landing
  const punch = ({ shock: 1, joy: 0.65, laugh: 0.5, anger: 0.45, smug: 0.25, worry: 0.3, sad: 0, calm: 0.15 } as Record<Emotion, number>)[mood];
  if (since < 14 && punch > 0) {
    const a = since < 2 ? -since / 2 : since < 6 ? -1 + 2 * ease("easeOutQuad", (since - 2) / 4) : since < 10 ? 1 - 1.4 * ease("easeInQuad", (since - 6) / 4) : -0.4 * (1 - ease("easeOutQuad", (since - 10) / 4));
    out.squash = 1 + 0.07 * a * punch * A;
    if (free("rootY")) add("rootY", 0.38 * Math.max(0, a) * punch);
  }
  if (q.talking) { add("headPitch", 2.4 * S(f, 11, ph)); add("waistPitch", 1.5 * S(f, 23, ph)); }
  const lx = Math.round((yaw / 30) * 2) * 0.02;
  return { pose: out, look: lx ? [lx, 0] : undefined };
};
