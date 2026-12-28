// The reel program: renders a list of shots (shots.json) back to back. Each shot gets its own stage (scene, camera,
// post chain), built the first time one of its frames is requested. Everything is a pure function of the frame.
import * as THREE from "three";
import cast from "../../../data/cast.json";
import { castFile } from "../../schema/cast";
import { shotsFile, type ShotSpec } from "../../schema/shots";
import { evalClip, clips, type Pose } from "../anim/clips";
import { Avatar } from "../avatar/build";
import { attachHeld } from "../avatar/held";
/** polnoc: feet height at local frame f from keys [{f, v}] (linear, held before the first and after the last key) */
const riseAt = (keys: { f: number; v: number }[] | undefined, f: number, base: number) => {
  if (!keys?.length) return base;
  if (f <= keys[0].f) return keys[0].v;
  for (let i = 1; i < keys.length; i++) if (f <= keys[i].f) { const a = keys[i - 1], b = keys[i], u = (f - a.f) / Math.max(1e-6, b.f - a.f); return a.v + (b.v - a.v) * u; }
  return keys[keys.length - 1].v;
};
import { attachGlow } from "../avatar/glow";
import { attachDial } from "../avatar/dial";
import { EXPRESSIONS } from "../avatar/faces";
import { cameraSpeed, evalCamera } from "../camera/eval";
import { evalStep } from "../core/ease";
import { programs, type Engine, type Stage } from "../Engine";
import { applyLook, contactShadow, looks } from "../looks";
import { rimLight, vivify } from "../looks/vivid";
import { sets } from "../sets";
import { addLife } from "../anim/life";
import { obstaclesOf } from "../sets/obstacles";
import { buildEmotes } from "../avatar/emote";
import { buildCrowd } from "../avatar/crowd";
import type { Occupant } from "../avatar/crowdMotion";
import { vfx } from "../vfx";
import { hash01 } from "../core/rng";
import type { Mouth } from "../avatar/faces";

const STRIDE: Record<string, number> = { walk: 4.6, runLeaning: 6.5 }; // studs covered by one loop of the clip
const TALK: Mouth[] = ["bigD", "smallD", "o", "smallD"];                 // mouth shapes cycled while a word is spoken, 3 frames each

const SAMPLES = 8; // the reference smears into about 8 discrete ghost copies
const BLUR_DEG = 0.45, BLUR_MOVE = 0.35; // per-frame camera turn (deg) / travel (studs) above which a frame is blurred

type Built = { stage: Stage; spec: ShotSpec; start: number; update: (local: number) => void; seed: number };

const buildShot = (e: Engine, spec: ShotSpec, start: number, index: number, CAST: ReturnType<typeof castFile.parse>): Built => {
  const scene = new THREE.Scene();
  const camera = e.makeCamera(spec.camera.fov ?? 47);
  const vivid = spec.vivid ?? 1;
  const look = vivify({ ...looks.get(spec.look), ...(spec.lookOverrides as object | undefined) } as ReturnType<typeof looks.get>, spec.look, vivid);
  const focus = spec.actors[0] ? new THREE.Vector3(spec.actors[0].pos[0], 2, spec.actors[0].pos[1]) : new THREE.Vector3(0, 2, 0);
  // giants (monster, the enormous potato): garlands keep clear of them along their whole path, and the shadow box grows to hold them
  const heads = spec.actors.map((a) => ({ a, size: a.scale ?? CAST[a.character]?.scale ?? 1 })).filter((q) => q.size > 1.2);
  const giants = heads.flatMap(({ a, size }) => [a.pos, ...(a.path ?? []).map((q) => q.pos)].map(([x, z]) => [x, z, size * 2.4] as [number, number, number]));
  const tallest = Math.max(1, ...heads.map((q) => q.size));
  applyLook(scene, look, spec.shadow ? new THREE.Vector3(...spec.shadow.focus) : focus, spec.shadow?.extent ?? Math.max(14, tallest * 9));
  rimLight(scene, new THREE.Vector3(...spec.camera.keys[spec.camera.keys.length - 1].pos), focus, spec.look, vivid);
  const setFx = sets.get(spec.set)(scene, giants.length ? { ...spec.setParams, giants } : spec.setParams ?? {}, index * 7919 + 13) ?? [];
  const actors = spec.actors.map((a, ai) => {
    const def = CAST[a.character];
    if (!def) throw new Error(`shot ${spec.id}: unknown character "${a.character}". Known: ${Object.keys(CAST).join(", ")}`);
    for (const c of a.clips ?? []) clips.get(c.clip); // fail early on unknown clips
    for (const f of a.faces ?? []) if (!EXPRESSIONS[f.v]) throw new Error(`shot ${spec.id}: unknown expression "${f.v}"`);
    const av = new Avatar(def, a.faces?.[0]?.v ?? "neutralTalk");
    av.root.rotation.order = "YXZ";
    av.root.scale.setScalar(a.scale ?? def.scale ?? 1);
    av.root.position.set(a.pos[0], a.lift ?? 0, a.pos[1]);
    av.root.rotation.set(-THREE.MathUtils.degToRad(a.pitch ?? 0), THREE.MathUtils.degToRad(a.yaw ?? 0), 0);
    scene.add(av.root);
    if (a.prop === "spear") {
      // a pole standing on the ground beside the hand, with a small square flag (the arm stays down in the reference)
      const hand = av.handAnchor("R"), g = new THREE.Group();
      const wood = new THREE.MeshStandardMaterial({ color: "#6a4a32", roughness: 0.8 });
      const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.15, 9, 8), wood);
      pole.position.y = 2.5;
      const tip = new THREE.Mesh(new THREE.ConeGeometry(0.22, 0.9, 6), new THREE.MeshStandardMaterial({ color: "#2a2422", roughness: 0.5 }));
      tip.position.y = 7.45;
      const flag = new THREE.Mesh(new THREE.BoxGeometry(0.45, 1.2, 0.05), new THREE.MeshStandardMaterial({ color: a.propColor ?? "#c8201c", roughness: 0.8 }));
      flag.position.set(-0.38, 5.4, 0); // small narrow flag below the tip, as on f01779
      g.add(pole, tip, flag);
      g.position.set(-0.05, 0, 0.66); // measured on f01779: the pole stands 1.55 studs from the body centre, in front of the arm
      g.traverse((o) => { o.castShadow = true; });
      hand.add(g);
    }
    if (a.prop === "umbrella" || a.prop === "notebook" || a.prop === "blocks" || a.prop === "cookie" || a.prop === "keys" || a.prop === "jacket" || a.prop === "tray" || a.prop === "boot" || a.prop === "paper" || a.prop === "suitcase" || a.prop === "ball" || a.prop === "jar" || a.prop === "jarOpen" || a.prop === "bags" || a.prop === "fries" || a.prop === "gift" || a.prop === "pawn" || a.prop === "donut" || a.prop === "lantern" || a.prop === "trousers" || a.prop === "mug" || a.prop === "cucumber" || a.prop === "cucumberBit" || a.prop === "cucumberTiny" || a.prop === "cucumberTinyBit") attachHeld(av, a.prop, a.propColor);
    const glow0 = a.glow ? attachGlow(av, a.glow) : null, dial = a.dial ? attachDial(av, a.dial) : null;
    const glow = glow0 || dial ? (f: number) => { glow0?.(f); dial?.(f); } : null;
    // speed trail: see-through copies of the figure that follow it a fraction of a frame later (no shadows, no depth writes)
    const ghosts: Avatar[] = [];
    for (let k = 1; k <= (a.trail ?? 0); k++) {
      const gh = new Avatar(def, a.faces?.[0]?.v ?? "neutralTalk");
      gh.root.rotation.order = "YXZ"; gh.root.scale.setScalar(a.scale ?? def.scale ?? 1);
      const op = 0.5 * (1 - (k - 1) / (a.trail ?? 1)) + 0.06;
      const fade = (m: THREE.Material) => { const c = m.clone(); c.transparent = true; c.opacity = op; c.depthWrite = false; return c; };
      gh.root.traverse((o) => { const mesh = o as THREE.Mesh; if (mesh.isMesh) { mesh.material = Array.isArray(mesh.material) ? mesh.material.map(fade) : fade(mesh.material); mesh.castShadow = false; mesh.renderOrder = 2; } });
      scene.add(gh.root); ghosts.push(gh);
    }
    const blob = contactShadow(3.4 * (a.scale ?? def.scale ?? 1), a.lift ? 0 : a.contactShadow ?? 0.7);
    blob.position.set(a.pos[0], 0.02, a.pos[1]);
    scene.add(blob);
    // where the actor is at local frame f, and how far they have travelled by then
    const path = a.path && a.path.length > 1 ? a.path : null;
    const at = (f: number): [number, number, number, number] => {   // x, z, distance so far, heading (radians)
      if (!path) return [a.pos[0], a.pos[1], 0, THREE.MathUtils.degToRad(a.yaw ?? 0)];
      let dist = 0, x = path[0].pos[0], z = path[0].pos[1], head = THREE.MathUtils.degToRad(a.yaw ?? 0);
      for (let i = 1; i < path.length; i++) {
        const p = path[i - 1], q = path[i], dx = q.pos[0] - p.pos[0], dz = q.pos[1] - p.pos[1], len = Math.hypot(dx, dz);
        const u = q.f === p.f ? 1 : Math.min(1, Math.max(0, (f - p.f) / (q.f - p.f)));
        if (len > 0.001 && (u > 0 || i === 1)) head = Math.atan2(dx, dz);
        x = p.pos[0] + dx * u; z = p.pos[1] + dz * u; dist += len * u;
        if (u < 1) break;
      }
      return [x, z, dist, a.yaw !== undefined ? THREE.MathUtils.degToRad(a.yaw) : head];
    };
    const size = a.scale ?? def.scale ?? 1, upright = !a.pitch && size > 0.4;
    const life = upright ? a.life ?? 1 : 0;
    const emotes = buildEmotes(upright && a.emote !== false ? a.faces ?? [] : [], spec.fullFrames ?? spec.frames, index * 31 + ai);
    scene.add(emotes.object);
    return { av, a, at, blob, path, glow, ghosts, life, emotes, size };
  });
  const seed = index * 7919 + 13;
  const fx = (spec.vfx ?? []).map((v, k) => {
    const built = vfx.get(v.type)(v as Record<string, any>, seed + k * 101);
    scene.add(built.object);
    const q = v as Record<string, any>;   // "follow": index of the actor this effect travels with, "lag": frames it trails behind
    return { ...built, follow: typeof q.follow === "number" ? (q.follow as number) : -1, lag: (q.lag as number) ?? 0 };
  });
  // extras keep clear of the actors and of the crowds built before them, over the whole length of the shot
  const taken: Occupant[] = actors.map(({ at, path, a }) => ({ at: (f) => { const [x, z] = at(f); return [x, z]; }, moving: !!path, yaw: THREE.MathUtils.degToRad(a.yaw ?? 0) }));
  const blocked = obstaclesOf(spec.set, spec.setParams ?? {});
  const crowds = (spec.crowds ?? []).map((c, k) => {
    const built = buildCrowd({ ...c, seed: c.seed ?? seed + k }, spec.fullFrames ?? spec.frames, taken, blocked);
    taken.push(...built.members);
    scene.add(built.object);
    return built;
  });
  const face = new THREE.Vector3();
  const update = (local: number) => {
    actors.forEach(({ av, a, at, blob, path, glow, ghosts, life, size }, ai) => {
      glow?.(local);
      const [x, z, dist, heading] = at(local);
      const ry = riseAt(a.rise, local, a.lift ?? 0);
      av.root.position.set(x, ry, z); av.root.rotation.y = heading + THREE.MathUtils.degToRad((a.spin ?? 0) * local); blob.position.set(x, 0.02, z); blob.visible = ry < 1.5;
      const poseAt = (lf: number, d: number) => {
        const p: Pose = {};
        for (const c of [...(a.clips ?? [])].sort((p, q) => p.at - q.at)) if (lf >= c.at) {
          // a walker's steps follow the ground: the loop advances with the distance covered, not with time
          const t = path && STRIDE[c.clip] ? (d / STRIDE[c.clip]) * (clips.get(c.clip).period ?? 20) : lf - c.at;
          Object.assign(p, evalClip(c.clip, t));
        }
        return p;
      };
      const pose: Pose = poseAt(local, dist);
      const k = Math.ceil(local);                                   // faces change on whole frames
      const word = (a.talk ?? []).find(([f0, f1]) => k >= f0 && k < f1);
      const mouth = word ? TALK[(Math.floor((k - word[0]) / 3) + (word[1] - word[0] > 9 ? 0 : 1)) % TALK.length] : undefined;
      if (word && k - word[0] < 3) pose.headPitch = (pose.headPitch ?? 0) + 4;   // a small nod on each word
      const period = 78 + Math.floor(hash01(ai * 17 + 3, seed) * 44), off = Math.floor(hash01(ai * 29 + 11, seed) * period);
      const blink = a.blink !== false && ((k + off) % period) < 3;
      // someone near enough to glance at
      let other: number | undefined, best = 7, room = 1;
      actors.forEach((o, j) => { if (j === ai) return; const [ox, oz] = o.at(local), d = Math.hypot(ox - x, oz - z); room = Math.min(room, Math.max(0, (d / ((size + o.size) / 2) - 3.3) / 2.4)); if (d < best) { best = d; const r = Math.atan2(ox - x, oz - z) - heading; other = (Math.atan2(Math.sin(r), Math.cos(r)) * 180) / Math.PI; } });
      const [px, pz] = at(local - 1), moving = !!path && Math.hypot(x - px, z - pz) > 0.01;
      const alive = addLife(pose, { f: local, seed: seed + ai * 97, faces: a.faces ?? [], talking: !!a.talk?.length && a.talk.some(([f0, f1]) => k >= f0 - 4 && k < f1 + 8), moving, handsFull: !!a.prop || (!!a.glow && a.glow.hand !== "pocket"), other, room, amount: life });
      av.setPose(alive.pose); av.tick(local, a.wind);
      ghosts.forEach((gh, k) => {
        const gl = local - (k + 1) * (a.trailLag ?? 0.35), [gx, gz, gd, gyaw] = at(gl);
        gh.root.position.set(gx, a.lift ?? 0, gz); gh.root.rotation.y = gyaw; gh.setPose(poseAt(gl, gd));   // a moment earlier: fast arms smear too
      });
      av.setExpression(a.faces?.length ? evalStep(a.faces, k) : "neutralTalk", mouth || blink || a.look || alive.look ? { mouth, blink, look: a.look ?? alive.look } : undefined);
    });
    // punch-ins close in on the first actor's face
    evalCamera(camera, spec.camera, local, seed, spec.camera.punch?.length && actors[0] ? actors[0].av.facePoint(face) : undefined);
    for (const o of actors) if (o.emotes.any) o.emotes.update(local, o.av.facePoint(face), camera, o.size);
    for (const c of crowds) c.update(local);
    for (const v of fx) {
      if (v.follow >= 0 && actors[v.follow]) {
        const who = actors[v.follow], [x, z] = who.at(local - v.lag);
        v.object.position.set(x - who.a.pos[0], riseAt(who.a.rise, local - v.lag, who.a.lift ?? 0) - (who.a.lift ?? 0), z - who.a.pos[1]);   // polnoc: rises with a figure pulled into the sky
      }
      v.update(local, camera);
    }
    for (const v of setFx) v.update(local, camera);
  };
  return { stage: { scene, camera, post: look.post }, spec, start, update, seed };
};

programs.add("reel", (e, props) => {
  const file = shotsFile.parse(props);
  const CAST = castFile.parse(file.cast ?? cast); // a video brings its own characters; data/cast.json is only the fallback
  const starts: number[] = [];
  let total = 0;
  for (const s of file.shots) { starts.push(total); total += s.frames; }
  const built = new Map<number, Built>();
  // a time t in (n-1, n] belongs to whole frame n, so sub-frame samples never cross a cut
  const at = (t: number) => {
    const n = Math.min(total - 1, Math.max(0, Math.ceil(t)));
    let i = starts.length - 1;
    while (i > 0 && starts[i] > n) i--;
    let b = built.get(i);
    if (!b) {
      // keep at most two shots alive (the one being drawn and its neighbour); a 100-shot video would otherwise exhaust the GPU
      for (const [k, old] of built) if (built.size >= 2 && k !== i) { e.release(old.stage); built.delete(k); }
      built.set(i, (b = buildShot(e, file.shots[i], starts[i], i, CAST)));
    }
    return b;
  };
  return {
    update: (t) => {
      const b = at(t);
      b.update(t - b.start + (b.spec.startAt ?? 0));
      e.setStage(b.stage);
    },
    samples: (frame) => {
      const b = at(frame), mb = b.spec.motionBlur ?? "auto", local = frame - b.start + (b.spec.startAt ?? 0);
      if (mb === "off") return 1;
      if (Array.isArray(mb)) return mb.some(([a, z]) => local >= a && local <= z) ? SAMPLES : 1;
      const sp = cameraSpeed(b.stage.camera, b.spec.camera, local, b.seed);
      return sp.deg > BLUR_DEG || sp.move > BLUR_MOVE ? SAMPLES : 1;
    },
  };
});
