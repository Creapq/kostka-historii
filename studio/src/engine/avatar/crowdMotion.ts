// Where the extras of a crowd stand and walk (no drawing here). Michał 21.12: extras must look natural and never pace
// up and down. So: a walker crosses the scene in ONE direction for the whole shot; some stop once for a moment and go on
// the same way; whoever runs out of room slows down and stays there. Those who stand form small chatting groups on a
// street, or face `facing` in an audience. Nobody comes closer than an arm's width to anybody else (other crowds and
// the actors of the shot included) at any time of the shot; whoever does not fit is left out.
// Everything is a function of (spec, seed, shot length).
import { hash01, rng } from "../core/rng";

export type MotionSpec = {
  count: number;
  area: [number, number, number, number];
  facing?: number; walk?: number; walkDir?: number; bothWays?: boolean; speed?: number; run?: boolean; cheer?: number;
  groups?: number; seed?: number;
};
/** things of the set nobody may stand in or walk through (sets/obstacles.ts) */
export type Blocked = { rounds: { x: number; z: number; r: number }[]; maxX?: number; box?: [number, number, number, number] };
/** somebody who takes up room in the shot: ground position at local frame f */
export type Occupant = { at: (f: number) => [number, number]; moving: boolean; yaw?: number };
export type MemberState = {
  x: number; z: number; yaw: number;
  /** distance walked so far, and pace: 0 standing .. 1 full speed */
  dist: number; pace: number;
};
export type Member = Occupant & {
  state: (f: number) => MemberState;
  /** index inside a chatting group and the size of that group; undefined for everybody else */
  chat?: { k: number; of: number; id: number };
  walking: boolean;
};

const ROOM = 4.1;        // an avatar is 4 studs wide with its arms, so two pass each other at this distance
const STAND = 3.4;       // two standing people, one behind the other
const MIN_WALK = 6;      // less room than this is not worth a walk: that member stands
const STEP = 3;          // frames between two distance checks

/** speed profile of one walker: full pace, at most one pause, a soft stop at the end of the room */
const walkTable = (vmax: number, frames: number, room: number, pause?: { from: number; to: number }) => {
  const acc = vmax / 10, dist = [0], pace: number[] = [], turn = [0];
  const paused = (f: number) => !!pause && f >= pause.from && f < pause.to;
  let v = paused(0) ? 0 : vmax, d = 0, t = 0, ending = false;
  for (let f = 0; f <= frames; f++) {
    pace.push(v / vmax);
    if (room - d <= (v * v) / (2 * acc) + v) ending = true;
    const goal = ending || paused(f) ? 0 : vmax;
    v += Math.max(-acc, Math.min(acc, goal - v));
    d = Math.min(room, d + v);
    if (ending && v === 0) t += (1 - t) * 0.08;
    dist.push(d); turn.push(t);
  }
  const read = (a: number[], f: number) => {
    const u = Math.max(0, Math.min(a.length - 1, f)), i = Math.floor(u), n = Math.min(a.length - 1, i + 1);
    return a[i] + (a[n] - a[i]) * (u - i);
  };
  return { dist: (f: number) => read(dist, f), pace: (f: number) => read(pace, f), turn: (f: number) => read(turn, f), total: d };
};

export const planCrowd = (spec: MotionSpec, frames: number, others: Occupant[] = [], blocked: Blocked = { rounds: [] }): Member[] => {
  const seed = spec.seed ?? 1, r = rng(seed * 31 + 17), [x0, z0, x1, z1] = spec.area, W = Math.max(0.01, x1 - x0), D = Math.max(0.01, z1 - z0);
  const rad = Math.PI / 180, facing = (spec.facing ?? 0) * rad, walkYaw = (spec.walkDir ?? spec.facing ?? 0) * rad;
  const speed = spec.speed ?? (spec.run ? 0.42 : 0.2), walk = spec.walk ?? 0;
  const groups = spec.groups ?? (walk > 0 && !spec.run && (spec.cheer ?? 0) <= 0.4 ? 0.7 : 0);
  const placed: Occupant[] = [...others], out: Member[] = [];

  const clash = (a: Occupant, b: Occupant) => {
    if (!a.moving && !b.moving) {
      const [ax, az] = a.at(0), [bx, bz] = b.at(0), dx = bx - ax, dz = bz - az;
      if (Math.hypot(dx, dz) < STAND) return true;
      // shoulder to shoulder they need the full width of both arms
      return [a.yaw, b.yaw].some((y) => y !== undefined && Math.abs(dx * Math.cos(y) - dz * Math.sin(y)) < ROOM && Math.abs(dx * Math.sin(y) + dz * Math.cos(y)) < 1.3);
    }
    for (let f = 0; f < frames + STEP; f += STEP) {
      const [ax, az] = a.at(Math.min(f, frames)), [bx, bz] = b.at(Math.min(f, frames));
      if (Math.hypot(bx - ax, bz - az) < ROOM) return true;
    }
    return false;
  };
  // half a body with its arms is about 1.5 studs from the middle
  const inSet = (m: Occupant) => {
    for (let f = 0; f < (m.moving ? frames + STEP : 1); f += STEP) {
      const [x, z] = m.at(Math.min(f, frames));
      if (blocked.maxX !== undefined && Math.abs(x) > blocked.maxX) return true;
      if (blocked.box && (x < blocked.box[0] || z < blocked.box[1] || x > blocked.box[2] || z > blocked.box[3])) return true;
      if (blocked.rounds.some((b) => Math.hypot(b.x - x, b.z - z) < b.r + 1.5)) return true;
    }
    return false;
  };
  const fits = (m: Occupant) => !inSet(m) && !placed.some((p) => clash(m, p));
  const add = (...ms: Member[]) => { placed.push(...ms); out.push(...ms); };
  const stander = (x: number, z: number, yaw: number, chat?: Member["chat"]): Member => ({
    at: () => [x, z], moving: false, walking: false, yaw, chat, state: () => ({ x, z, yaw, dist: 0, pace: 0 }),
  });

  let standing = 0;
  const alongX = Math.abs(Math.sin(walkYaw)) > Math.abs(Math.cos(walkYaw)), L = alongX ? W : D;
  for (let i = 0; i < spec.count; i++) {
    if (r() >= walk) { standing++; continue; }
    const back = !!spec.bothWays && r() < 0.5, sign = ((alongX ? Math.sin(walkYaw) : Math.cos(walkYaw)) >= 0 ? 1 : -1) * (back ? -1 : 1);
    const v = speed * (0.85 + r() * 0.3), phase = r() * 40, side = (r() < 0.5 ? -1 : 1) * (25 + r() * 30) * rad;
    let pause: { from: number; to: number } | undefined;
    if (!spec.run && frames >= 45 && r() < 0.3) { const from = -15 + r() * frames * 0.6; pause = { from, to: from + 30 + r() * 40 }; }
    const need = v * frames;
    let done = false;
    for (let t = 0; t < 40 && !done; t++) {
      // most start far enough back to keep walking until the cut; the starts are spread so they do not march in a row
      const s0 = r() * Math.max(L * 0.35, L - need), room = L - s0 - r() * L * 0.15, cross = r();
      if (room < MIN_WALK) break;
      const tab = walkTable(v, frames, room, pause), yaw = alongX ? (sign * Math.PI) / 2 : sign > 0 ? 0 : Math.PI;
      const from = sign > 0 ? s0 : L - s0;
      const at = (f: number): [number, number] => {
        const s = from + sign * tab.dist(f);
        return alongX ? [x0 + s, z0 + cross * D] : [x0 + cross * W, z0 + s];
      };
      const m: Member = {
        at, moving: true, walking: true,
        state: (f) => { const [x, z] = at(f); return { x, z, yaw: yaw + side * tab.turn(f), dist: tab.dist(f) + phase, pace: tab.pace(f) }; },
      };
      if (fits(m)) { add(m); done = true; }
    }
    if (!done && L < MIN_WALK * 1.5) standing++;   // no room to walk at all: stand instead
  }

  // chatting groups of two or three, turned to each other and a little open towards `facing`
  let inGroups = Math.round(standing * groups), id = 0;
  while (inGroups >= 2) {
    const of = inGroups === 3 || (inGroups > 4 && r() < 0.4) ? 3 : 2, R = of === 2 ? 1.75 : 2.3;
    let done = false;
    for (let t = 0; t < 40 && !done; t++) {
      const cx = x0 + r() * W, cz = z0 + r() * D;
      // the pair stands across `facing`, so the camera sees both from the side; in a narrow strip it stands along it
      const turn = facing + (t % 2 ? Math.PI / 2 : 0) + (r() - 0.5) * 0.7;
      const ms = Array.from({ length: of }, (_, k) => {
        const a = turn + (of === 2 ? Math.PI / 2 + k * Math.PI : Math.PI + (k * 2 * Math.PI) / 3), x = cx + Math.sin(a) * R, z = cz + Math.cos(a) * R;
        const inward = a + Math.PI, open = Math.atan2(Math.sin(facing - inward), Math.cos(facing - inward));
        return stander(x, z, inward + Math.max(-0.4, Math.min(0.4, of === 2 ? open : 0)), { k, of, id });
      });
      if (ms.some((m) => { const [x, z] = m.at(0); return x < x0 || x > x1 || z < z0 || z > z1; }) || !ms.every(fits)) continue;
      add(...ms); done = true; id++;
    }
    inGroups -= of;
    if (done) standing -= of;
  }
  for (let i = 0; i < standing; i++) for (let t = 0; t < 40; t++) {
    const m = stander(x0 + r() * W, z0 + r() * D, facing + (r() - 0.5) * 0.5);
    if (fits(m)) { add(m); break; }
  }
  return out;
};

/** where a standing person looks, in radians from straight ahead: rests, then turns the head calmly to something else */
export const idleLook = (f: number, i: number, seed: number, range: number) => {
  const period = 70 + hash01(i * 11 + 3, seed) * 50, u = f / period + hash01(i * 19 + 5, seed) * 10, n = Math.floor(u);
  const pick = (k: number) => (hash01(i * 101 + k, seed + 5) * 2 - 1) * range;
  const t = Math.min(1, ((u - n) * period) / 14), e = t * t * (3 - 2 * t);
  return pick(n - 1) + (pick(n) - pick(n - 1)) * e;
};
