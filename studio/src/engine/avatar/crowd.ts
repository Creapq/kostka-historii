// Instanced crowds: hundreds of simplified avatars (two legs, torso, two arms, head with a drawn face, hair cap) in a
// few draw calls. Members stand, chat, cheer, walk or run; who goes where is planned in crowdMotion.ts
// (walkers cross the crowd's rectangle in one direction and never turn back). Every member has a face (grouped by skin and expression) and blinks.
// Everything is a function of (frame, seed).
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { hash01, rng } from "../core/rng";
import { headGeometry } from "./build";
import { headTexture } from "./outfits";
import { idleLook, planCrowd, type Blocked, type Occupant } from "./crowdMotion";
import { buildHair, type HairStyle } from "./hair";
import { ICON_NAMES, iconTexture } from "./icons";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { dialMesh } from "./dial";

export const PALETTES: Record<string, { shirts: string[]; legs: string[]; flag: string }> = {
  fire: { shirts: ["#b3262a", "#f2d31c", "#1c1a1a", "#7a1218", "#8e1622", "#efe9e2", "#c0502a"], legs: ["#2b2726", "#5a3a22", "#3a3d44", "#7a3d22"], flag: "#c8201c" },
  water: { shirts: ["#35b890", "#178a86", "#7ad0e0", "#f2f2f2", "#6a3f9c", "#a8c9a8", "#2a6aa8"], legs: ["#2b2726", "#0a359c", "#577586", "#6c6768"], flag: "#1f7a70" },
};
const SKINS = ["#e8c6a2", "#d7a07c", "#c98f66", "#8a5a3a", "#f0d2b4", "#4a2c22"];
const HAIRS = ["#17120f", "#3a2418", "#7a3a22", "#c9a878", "#e3cf7a", "#c4201a", "#6a6e74"];
/** clothes and hair for the extras of a small crowd, so no two next to each other look the same (Michał 22.12.2026: "każda inaczej wyglądała") */
const CLOTHES = ["#ff5a5f", "#ffb52e", "#3f8efc", "#2fbf71", "#9b5de5", "#f15bb5", "#00a6a6", "#f7f3e8", "#ff8c42", "#5b7cfa", "#c0392b", "#7bc950"];
const STYLES: HairStyle[] = ["sidePart", "bob", "curly", "ponytail", "messy", "bun", "spikyTop", "beanieHigh", "long", "capVisor", "tufts", "pigtails"];
const VARIED = 90;     // bigger crowds keep the light hair cap
const HAIR_GEO = new Map<HairStyle, THREE.BufferGeometry>();
const hairGeometry = (style: HairStyle) => {
  let g = HAIR_GEO.get(style);
  if (!g) {
    const parts: THREE.BufferGeometry[] = [], grp = buildHair(style, "#ffffff"); grp.updateMatrixWorld(true);
    grp.traverse((o) => { const me = o as THREE.Mesh; if (!me.isMesh) return; const q = me.geometry.index ? me.geometry.toNonIndexed() : me.geometry.clone(); for (const k of Object.keys(q.attributes)) if (k !== "position" && k !== "normal") q.deleteAttribute(k); parts.push(q.applyMatrix4(me.matrixWorld)); });
    HAIR_GEO.set(style, (g = mergeGeometries(parts)!));
  }
  return g;
};
/** the faces a crowd wears, by mood */
export const MOODS: Record<string, string[]> = {
  calm: ["happyArcs", "neutralTalk", "dotSmile", "blank", "bigHappy"],
  worried: ["worried", "blank", "nervous", "neutralTalk"],
  panic: ["scream", "worried", "hollowShock", "nervous", "scream"],
  cheer: ["bigHappy", "laugh", "happyArcs", "bigHappy"],
  yawn: ["yawn", "yawn", "eyesClosedTalk", "yawn", "happyArcs"],
  stunned: ["blank", "hollowShock", "blank", "worried"],
  angry: ["angryTalk", "angryFrown", "grittedAngry", "angryTalk"], // gwiazdka: the whole market roars "not with a finger!"
};

export type CrowdSpec = {
  palette: "fire" | "water";
  count: number;
  /** ground rectangle [x0, z0, x1, z1] */
  area: [number, number, number, number];
  /** degrees; 0 faces +Z */
  facing?: number;
  /** fraction that cheer (arms-up loop), and fraction carrying spears */
  cheer?: number;
  spears?: number;
  /** fraction of the members with a small thought cloud (with a picture) over their head */
  thoughts?: number;
  seed?: number;
  /** which faces the members wear (default calm; cheer > 0.4 defaults to cheer) */
  mood?: string;
  /** fraction that walk (0..1); they travel along walkDir (degrees, default = facing), half of them the other way if bothWays.
   *  Each one keeps one direction for the whole shot, so give the rectangle at least 0.2 (run 0.42) x frames studs of length */
  walk?: number;
  walkDir?: number;
  bothWays?: boolean;
  /** studs per frame (walk 0.2, run 0.42) and running pose */
  speed?: number;
  run?: boolean;
  /** fraction of the standing members that chat in groups of 2-3 (default 0.7 in a crowd that walks, else 0) */
  groups?: number;
  /** fraction of the members whose right hand glows (a promise not kept yet); they hold that hand a little forward */
  glow?: number;
  /** fraction of the members with a speed dial at the belt (pokretlo), each showing a number from 2 to 10 */
  dial?: number;
};

/** frames: length of the shot; others: actors and earlier crowds of the shot, whom the members keep clear of */
export const buildCrowd = (spec: CrowdSpec, frames: number, others: Occupant[] = [], blocked?: Blocked) => {
  const members = planCrowd(spec, frames, others, blocked), n = members.length, seed = spec.seed ?? 1, r = rng(seed), pal = PALETTES[spec.palette];
  const g = new THREE.Group();
  if (!n) return { object: g, update: () => {}, members };   // nobody fits
  const m = (roughness = 0.85) => new THREE.MeshStandardMaterial({ roughness });
  const mk = (geo: THREE.BufferGeometry, count = n) => {
    const im = new THREE.InstancedMesh(geo, m(), count);
    im.castShadow = true; im.receiveShadow = true; im.frustumCulled = false;
    g.add(im);
    return im;
  };
  // rounded edges and a smooth hair cap, matching the hero avatars (Michał 15.12: "mniej kanciate")
  const rb = (w: number, h: number, d: number, rad: number) => new RoundedBoxGeometry(w, h, d, 3, rad);
  const leg = () => rb(0.975, 2, 1, 0.14).translate(0, -1, 0); // pivot at the hip
  const legL = mk(leg()), legR = mk(leg()), torso = mk(rb(2, 2, 1, 0.16));
  const armL = mk(rb(1, 2, 1, 0.14).translate(0.5, -1, 0)), armR = mk(rb(1, 2, 1, 0.14).translate(-0.5, -1, 0));
  const varied = n <= VARIED;
  const styleOf = (i: number) => STYLES[(i * 5 + seed * 3) % STYLES.length];   // 5 and 12 share no factor: twelve people, twelve haircuts
  const hair = varied ? null : mk(new THREE.SphereGeometry(0.67, 32, 12, 0, Math.PI * 2, 0, Math.PI / 2 * 0.95).scale(1, 0.78, 1).rotateX(-0.18));
  const wigs = new Map<HairStyle, { im: THREE.InstancedMesh }>(), wigSlot: number[] = [];
  if (varied) {
    const count = new Map<HairStyle, number>();
    for (let i = 0; i < n; i++) { const s = styleOf(i), k = count.get(s) ?? 0; wigSlot.push(k); count.set(s, k + 1); }
    for (const [s, k] of count) { const im = mk(hairGeometry(s), k); (im.material as THREE.MeshStandardMaterial).roughness = 0.45; wigs.set(s, { im }); }
  }
  const faces = MOODS[spec.mood ?? ((spec.cheer ?? 0) > 0.4 ? "cheer" : "calm")] ?? MOODS.calm;
  const stride = spec.run ? 6.5 : 4.6;
  const who = members.map((m, i) => {
    const s0 = m.state(0);
    return {
      m, i, x: s0.x, z: s0.z, yaw: s0.yaw, walking: m.walking,
      cheer: !m.walking && !m.chat && r() < (spec.cheer ?? 0.15), spear: !m.chat && r() < (spec.spears ?? 0), phase: r() * 12, rate: 0.8 + r() * 0.45,
      // a crowd of different heights: some teenagers, some tall people
      tall: varied ? 0.84 + 0.26 * hash01(i * 23 + 9, seed) : 1,
      skin: Math.floor(r() * SKINS.length), face: Math.floor(r() * faces.length), slot: 0, px: 0, pz: 0, pb: 0, pyaw: 0,
    };
  });
  const c = new THREE.Color();
  who.forEach((w, i) => {
    const pick = pal.shirts[Math.floor(r() * pal.shirts.length)], shirt = varied && i % 4 !== 3 ? CLOTHES[(i * 5 + seed * 7) % CLOTHES.length] : pick, legc = pal.legs[Math.floor(r() * pal.legs.length)];
    torso.setColorAt(i, c.set(shirt)); armL.setColorAt(i, c.set(shirt)); armR.setColorAt(i, c.set(shirt));
    legL.setColorAt(i, c.set(legc)); legR.setColorAt(i, c.set(legc));
    const hue = c.set(HAIRS[Math.floor(r() * HAIRS.length)]), s = styleOf(i);
    if (varied && (s === "beanieHigh" || s === "capVisor")) hue.set(CLOTHES[(i * 5 + seed * 7 + 6) % CLOTHES.length]);
    if (hair) hair.setColorAt(i, hue); else wigs.get(s)!.im.setColorAt(wigSlot[i], hue);
  });
  // heads: one instanced mesh per (skin, face), so every member has a drawn face and the group can blink
  const groups = new Map<string, { im: THREE.InstancedMesh; mat: THREE.MeshStandardMaterial; skin: string; face: string; k: number }>();
  const tally = new Map<string, number>();
  for (const w of who) { const key = w.skin + ":" + w.face; w.slot = tally.get(key) ?? 0; tally.set(key, w.slot + 1); }
  let gi = 0;
  for (const [key, count] of tally) {
    const [s, f] = key.split(":").map(Number), mat = new THREE.MeshStandardMaterial({ roughness: 0.7, map: headTexture(SKINS[s], faces[f]) });
    const im = new THREE.InstancedMesh(headGeometry(), mat, count);
    im.castShadow = true; im.frustumCulled = false; g.add(im);
    groups.set(key, { im, mat, skin: SKINS[s], face: faces[f], k: gi++ });
  }
  // spears: pole + square flag, standing beside the carrier
  const carriers = who.filter((w) => w.spear && !w.walking);
  if (carriers.length) {
    const poles = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.09, 0.09, 8.5, 6).translate(0, 4.25, 0), new THREE.MeshStandardMaterial({ color: "#6a4a32", roughness: 0.8 }), carriers.length);
    const flags = new THREE.InstancedMesh(new THREE.BoxGeometry(1.3, 0.9, 0.05).translate(0.7, 7.7, 0), new THREE.MeshStandardMaterial({ color: pal.flag, roughness: 0.8 }), carriers.length);
    const tips = new THREE.InstancedMesh(new THREE.ConeGeometry(0.2, 0.8, 5).translate(0, 8.9, 0), new THREE.MeshStandardMaterial({ color: "#2a2422", roughness: 0.5 }), carriers.length);
    const M = new THREE.Matrix4();
    carriers.forEach((w, k) => {
      M.makeRotationY(w.yaw).setPosition(w.x + Math.cos(w.yaw) * 1.6, 0, w.z - Math.sin(w.yaw) * 1.6);
      poles.setMatrixAt(k, M); flags.setMatrixAt(k, M); tips.setMatrixAt(k, M);
    });
    for (const im of [poles, flags, tips]) { im.castShadow = true; im.frustumCulled = false; g.add(im); }
  }

  // thought clouds: one merged puff geometry (instanced) plus a picture plane per icon, following each thinker's head
  const thinkers = who.filter((w) => hash01(w.i * 3 + 1, seed + 9) < (spec.thoughts ?? 0));
  let puffs: THREE.InstancedMesh | null = null; const pics = new Map<string, { im: THREE.InstancedMesh; members: typeof who }>();
  if (thinkers.length) {
    const part = (rad: number, x: number, y: number, sx = 1, sy = 1) => { const q = new THREE.IcosahedronGeometry(rad, 1); q.scale(sx, sy, 0.8); q.translate(x, y, 0); return q; };
    const geo = mergeGeometries([part(0.95, 0, 0, 1.25, 0.9), part(0.7, -1.05, -0.1), part(0.72, 1.05, -0.05), part(0.62, 0.45, 0.5), part(0.6, -0.45, 0.45), part(0.2, -0.5, -1.15), part(0.11, -0.9, -1.6)])!;
    puffs = new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 1, emissive: "#ffffff", emissiveIntensity: 0.3 }), thinkers.length);
    puffs.frustumCulled = false; puffs.castShadow = false; g.add(puffs);
    thinkers.forEach((w, k) => { const name = ICON_NAMES[Math.floor(hash01(w.i * 7 + 2, seed + 4) * ICON_NAMES.length)]; if (!pics.has(name)) { const im = new THREE.InstancedMesh(new THREE.PlaneGeometry(1.7, 1.7), new THREE.MeshBasicMaterial({ map: iconTexture(name), transparent: true, depthWrite: false, toneMapped: false }), thinkers.length); im.frustumCulled = false; im.count = 0; im.renderOrder = 3; g.add(im); pics.set(name, { im, members: [] }); } pics.get(name)!.members.push(w); void k; });
    for (const e of pics.values()) e.im.count = e.members.length;
  }
  // glowing hands: a bright cube over the right hand of some members (bloom does the halo)
  const glowers = who.filter((w) => hash01(w.i * 5 + 2, seed + 21) < (spec.glow ?? 0));
  const glowSet = new Set(glowers.map((w) => w.i));
  let glowIm: THREE.InstancedMesh | null = null;
  if (glowers.length) {
    glowIm = new THREE.InstancedMesh(new RoundedBoxGeometry(1.2, 0.7, 1.2, 2, 0.16).translate(-1.5, 0, 0), new THREE.MeshBasicMaterial({ color: new THREE.Color("#ffd23a").multiplyScalar(2.0), toneMapped: false }), glowers.length);
    glowIm.frustumCulled = false; g.add(glowIm);
  }
  // speed dials at the belt: one small group per member (belt + dial), moved with the member every frame
  const dialers = who.filter((w) => hash01(w.i * 11 + 4, seed + 33) < (spec.dial ?? 0)).map((w) => {
    const grp = new THREE.Group(); grp.matrixAutoUpdate = false;
    const belt = new THREE.Mesh(new RoundedBoxGeometry(2.06, 0.26, 1.06, 2, 0.06), new THREE.MeshStandardMaterial({ color: "#2a2228", roughness: 0.6 })); belt.position.set(0, 2.16, 0);
    const v = 2 + Math.floor(hash01(w.i * 13 + 7, seed + 41) * 9), { g: d } = dialMesh(0.44, Math.min(10, v));
    d.position.set(-0.46, 2.42, 0.62);
    grp.add(belt, d); g.add(grp);
    return { w, grp };
  });
  const thoughtY = 8.6;
  const base = new THREE.Matrix4(), local = new THREE.Matrix4(), rot = new THREE.Matrix4(), out = new THREE.Matrix4(), tilt = new THREE.Matrix4();
  const put = (im: THREE.InstancedMesh, i: number, x: number, y: number, z: number, rx = 0, ry = 0) => {
    local.makeTranslation(x, y, z);
    if (ry) local.multiply(rot.makeRotationY(ry));
    if (rx) local.multiply(rot.makeRotationX(rx));
    im.setMatrixAt(i, out.multiplyMatrices(base, local));
  };
  const size = new THREE.Vector3();
  const update = (f: number) => {
    for (const w of who) {
      const st = w.m.state(f), { x, z, yaw, pace } = st, still = 1 - pace, chat = w.m.chat;
      // standing people breathe and look around; a crowd that watches something keeps its eyes on it
      const breath = 0.03 * Math.sin(f * 0.09 + w.phase);
      let up = 0, upR = 0, bob = 0, swing = 0, look = still * idleLook(f, w.i, seed, chat ? 0.25 : w.walking || spec.walk ? 0.55 : 0.15);
      if (w.walking) {
        const ph = (st.dist / stride) * Math.PI * 2;
        swing = pace * Math.sin(ph) * (spec.run ? 0.96 : 0.61); bob = pace * 0.08 * Math.abs(Math.sin(ph));
        up = spec.run ? -0.7 * pace : -swing * 0.85; upR = spec.run ? -0.7 * pace : swing * 0.85;
      } else if (w.cheer) {
        const t = ((f * w.rate + w.phase) / 12) * Math.PI * 2;
        up = (162 + 12 * Math.sin(t)) * (Math.PI / 180); upR = up * 0.93;
        bob = 0.15 * Math.abs(Math.sin(t)); look = 0;
      } else if (chat) {
        // they take turns talking: about 1.7 s each, the speaker's hand moves
        const u = f / 50 + hash01(chat.id * 7 + 1, seed) * 6, turn = Math.floor(u) % chat.of, k = Math.sin((u - Math.floor(u)) * Math.PI);
        if (turn === chat.k) upR = k * (0.55 + 0.15 * Math.sin(f * 0.35));
      } else if (hash01(w.i, seed) < 0.25) up = upR = 0.1; // a few hold their arms slightly forward
      up += still * breath; upR += still * breath;
      if (glowSet.has(w.i) && !spec.run) upR = w.walking ? 0.55 : 0.75; // the glowing hand is held up a little, so it reads
      base.makeRotationY(yaw).setPosition(x, bob, z);
      if (w.tall !== 1) base.scale(size.setScalar(w.tall));
      if (w.walking && spec.run) base.multiply(tilt.makeRotationX(0.42 * pace)); // lean into the run
      put(legL, w.i, 0.5, 2, 0, -swing); put(legR, w.i, -0.5, 2, 0, swing);
      put(torso, w.i, 0, 3, 0);
      if (hair) put(hair, w.i, 0, 4.72, 0, 0, look); else put(wigs.get(styleOf(w.i))!.im, wigSlot[w.i], 0, 3.96, 0, 0, look);
      put(armL, w.i, 1, 4, 0, -up); put(armR, w.i, -1, 4, 0, -upR);
      const grp = groups.get(w.skin + ":" + w.face)!;
      put(grp.im, w.slot, 0, 3.96, 0, 0, look);
      w.px = x; w.pz = z; w.pb = bob; w.pyaw = yaw;
    }
    for (const { w, grp } of dialers) { grp.matrix.makeRotationY(w.pyaw).setPosition(w.px, w.pb, w.pz).scale(size.setScalar(w.tall)); grp.matrixWorldNeedsUpdate = true; }
    if (glowIm) {
      const M = new THREE.Matrix4(), T = new THREE.Matrix4();
      glowers.forEach((w, k) => {
        const up = w.walking ? 0.55 : 0.75;
        M.makeRotationY(w.pyaw).setPosition(w.px, w.pb, w.pz).scale(size.setScalar(w.tall));
        // hand end of the right arm: shoulder (-1, 4, 0), arm 2 long, swung forward by `up`
        T.makeTranslation(0, 4 - 2.0 * Math.cos(up) + 0.28 * Math.cos(up), 2.0 * Math.sin(up) - 0.28 * Math.sin(up));
        T.multiply(new THREE.Matrix4().makeRotationX(-up));
        glowIm!.setMatrixAt(k, M.multiply(T));
      });
      glowIm.instanceMatrix.needsUpdate = true;
    }
    if (puffs) {
      const M = new THREE.Matrix4(), S = new THREE.Matrix4();
      thinkers.forEach((w, k) => { const b = Math.sin(f * 0.06 + w.phase) * 0.12; S.makeScale(0.85, 0.85, 0.85); M.makeTranslation(w.px ?? w.x, thoughtY + b + (w.pb ?? 0), (w.pz ?? w.z)).multiply(S); puffs!.setMatrixAt(k, M); });
      puffs.instanceMatrix.needsUpdate = true;
      for (const e of pics.values()) { e.members.forEach((w, k) => { const b = Math.sin(f * 0.06 + w.phase) * 0.12; M.makeTranslation(w.px ?? w.x, thoughtY + 0.35 + b + (w.pb ?? 0), (w.pz ?? w.z) + 0.85); e.im.setMatrixAt(k, M); }); e.im.instanceMatrix.needsUpdate = true; }
    }
    for (const im of [legL, legR, torso, armL, armR, ...(hair ? [hair] : [...wigs.values()].map((w) => w.im))]) im.instanceMatrix.needsUpdate = true;
    const k = Math.ceil(f);
    for (const grp of groups.values()) {
      grp.im.instanceMatrix.needsUpdate = true;
      // each face group blinks on its own schedule: 3 frames shut about every 2.5 to 4 seconds
      const period = 75 + Math.floor(hash01(grp.k * 13 + 5, seed) * 45), off = Math.floor(hash01(grp.k * 7 + 1, seed) * period);
      const blink = ((k + off) % period) < 3;
      const map = headTexture(grp.skin, grp.face, blink ? { blink: true } : undefined);
      if (grp.mat.map !== map) { grp.mat.map = map; grp.mat.needsUpdate = true; }
    }
  };
  update(0);
  return { object: g, update, members };
};
