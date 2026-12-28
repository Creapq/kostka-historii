// Creatures on the avatar's rig: they walk, dance and act with the same clips and expressions as people, but bring their own
// head and body. Cast: { "papafritas": { ..., "creature": "papafritas" }, "potwor": { ..., "creature": "monster" } }.
//   papafritas: an enormous potato (Michał 22.12.2026, with a picture): one smooth body, sprouts with green leaves on top, big
//               brown eyes, pink cheeks, a grey scarf round the middle, white gloves, thin legs in green shoes. Give it scale 3.
//   monster:    our own monster: a huge furry purple head on a round body, horns, three eyes, a mouth full of teeth. It can
//               really swallow: the mouths "scream" and "bigD" open wide.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { hash01 } from "../core/rng";
import { noiseCanvas, toTexture } from "../tex/textures";
import { EXPRESSIONS, type FaceOpts, type FaceSpec, type Mouth } from "./faces";

export type CreatureKind = "papafritas" | "monster" | "cucumber" | "pizza";
const phys = (color: string, o: THREE.MeshPhysicalMaterialParameters = {}) => new THREE.MeshPhysicalMaterial({ color, roughness: 0.5, clearcoat: 0.3, clearcoatRoughness: 0.35, ...o });
const add = (g: THREE.Object3D, geo: THREE.BufferGeometry, m: THREE.Material, x = 0, y = 0, z = 0, s: [number, number, number] = [1, 1, 1], r: [number, number, number] = [0, 0, 0]) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.scale.set(...s); o.rotation.set(...r); o.castShadow = o.receiveShadow = true; g.add(o); return o; };
const ball = new THREE.SphereGeometry(1, 40, 28), knob = new THREE.SphereGeometry(1, 14, 10);

/** fine speckles and shallow bumps of potato skin */
let PEEL: THREE.CanvasTexture | null = null;
const peelBump = () => (PEEL ??= toTexture(noiseCanvas({ size: 512, seed: 21, dark: "#8c8c8c", light: "#c8c8c8", baseCells: 9, octaves: 4, contrast: 1, grain: 0.15 }), [3, 2]));
type Eye = { iris: THREE.Group; lid: THREE.Mesh; brow: THREE.Mesh; arc: THREE.Mesh; side: number; r: number; white: THREE.Mesh; browY: number };
/** an eyeball in the face: white, iris that looks around, an eyelid that closes, a brow */
const eye = (head: THREE.Object3D, x: number, y: number, z: number, r: number, side: number, skin: THREE.Material, iris: string, browColor: string, share: number): Eye => {
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = side * 0.16; head.add(g);
  add(g, ball, skin, 0, 0, -0.1 * r, [r * 1.17, r * 1.17, r * 0.72]);                                     // the socket's rim
  const white = add(g, ball, new THREE.MeshPhysicalMaterial({ color: "#ffffff", roughness: 0.12, clearcoat: 1, emissive: new THREE.Color("#ffffff"), emissiveIntensity: 0.18 }), 0, 0, 0, [r, r, r * 0.75]);
  const i = new THREE.Group(); g.add(i);
  add(i, ball, phys(iris, { roughness: 0.15, clearcoat: 1 }), 0, 0, r * 0.5, [r * share, r * share, r * 0.34]);
  add(i, ball, phys("#0c0a10", { roughness: 0.1, clearcoat: 1 }), 0, 0, r * 0.62, [r * share * 0.68, r * share * 0.68, r * 0.27]);
  const shine = new THREE.MeshBasicMaterial({ color: "#ffffff" }); add(i, knob, shine, -r * share * 0.34, r * share * 0.38, r * 0.87, [r * 0.16, r * 0.16, r * 0.05]); add(i, knob, shine, r * share * 0.32, -r * share * 0.3, r * 0.86, [r * 0.08, r * 0.08, r * 0.04]);
  const lid = add(g, new THREE.SphereGeometry(1, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), skin, 0, 0, 0, [r * 1.08, r * 1.08, r * 0.99]);
  const arc = add(g, new THREE.TorusGeometry(r * 0.72, r * 0.1, 8, 24, Math.PI), new THREE.MeshStandardMaterial({ color: "#1c1420" }), 0, -r * 0.25, r * 0.97);
  const brow = add(g, new THREE.CapsuleGeometry(r * 0.12, r * 1.25, 6, 12), phys(browColor, { roughness: 0.8 }), 0, r * 1.24, r * 0.58, [1, 1, 1], [0, 0, Math.PI / 2]);
  return { iris: i, lid, brow, arc, side, r, white, browY: r * 1.24 };
};
type Shape = "smile" | "open" | "wide" | "frown" | "flat" | "grit" | "round";
const shapeOf: Record<Mouth, Shape> = { smallD: "open", bigD: "wide", frown: "frown", dash: "flat", smirk: "smile", grit: "grit", teethGrid: "grit", zigzag: "grit", smileU: "smile", wideU: "smile", o: "round", scream: "wide", wavy: "flat" };
const INK = new THREE.MeshStandardMaterial({ color: "#2a1018", roughness: 0.6 });
const line = (pts: [number, number][], r: number, z: (x: number, y: number) => number) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(([x, y]) => new THREE.Vector3(x, y, z(x, y)))), 28, r, 8);
const curve = (w: number, d: number): [number, number][] => Array.from({ length: 9 }, (_, i) => { const u = i / 4 - 1; return [u * w, d * (u * u - 0.5)]; });
/** an open mouth cut into the face: a dark hollow, a tongue, rows of teeth */
const hollow = (w: number, h: number, z: number, teeth: number, sharp: boolean, lip: THREE.Material) => {
  const g = new THREE.Group(), cream = phys("#fffbe8", { roughness: 0.25, clearcoat: 0.8 });
  add(g, ball, lip, 0, 0, z - 0.05, [w * 1.1, h * 1.13, 0.16]); add(g, ball, new THREE.MeshStandardMaterial({ color: "#4a0c1c", roughness: 0.9 }), 0, 0, z + 0.03, [w, h, 0.16]); add(g, ball, phys("#ff6a86"), 0, -h * 0.5, z + 0.12, [w * 0.55, h * 0.36, 0.12]);
  for (let i = 0; i < teeth; i++) for (const up of teeth > 3 && sharp ? [1, -1] : [1]) { const u = ((i + 0.5) / teeth) * 2 - 1, y = Math.sqrt(Math.max(0, 1 - u * u * 0.94)) * h * up, k = sharp ? 0.34 * h * (0.25 + 0.75 * Math.sqrt(Math.max(0, 1 - u * u))) * (0.75 + 0.5 * hash01(i, up + 5)) : 0.17 * h; add(g, sharp ? new THREE.ConeGeometry((w / teeth) * 0.92, k * 2, 10) : new THREE.CapsuleGeometry((w / teeth) * 0.85, 0.01, 4, 10), cream, u * w * 0.95, y * 0.93 - up * k * 0.85, z + 0.1, [1, 1, 0.6], [0, 0, up > 0 && sharp ? Math.PI : 0]); }
  return g;
};

export type Creature = { head: THREE.Group; faceY: number; set: (name: string, o?: FaceOpts) => void };
export const buildCreature = (kind: CreatureKind, skin: string, parts: { upper: THREE.Group; waist: THREE.Group; arms: Record<"L" | "R", THREE.Object3D[]>; legs: Record<"L" | "R", THREE.Object3D[]>; knee: Record<"L" | "R", THREE.Group>; torso: THREE.Mesh }): Creature => {
  const head = new THREE.Group(), monster = kind === "monster", eyes: Eye[] = [], mouths = {} as Record<Shape, THREE.Object3D>;
  const sm = phys(skin, { roughness: 0.55, emissive: new THREE.Color(skin), emissiveIntensity: 0.07 }), deep = phys("#" + new THREE.Color(skin).multiplyScalar(0.72).getHexString(), { roughness: 0.6 });
  const mouthAt = new THREE.Group(); head.add(mouthAt);
  let faceY: number;
  const limbs = (skinM: THREE.Material, paw: THREE.Material, shoeM: THREE.Material | null, sh: [number, number], thick = 0.17) => {
    for (const s of ["L", "R"] as const) {
      const sx = s === "L" ? 1 : -1, fore = parts.arms[s][1].parent!, shoulder = parts.arms[s][0].parent!, thigh = parts.legs[s][0].parent!;
      for (const o of [...parts.arms[s], ...parts.legs[s]]) o.visible = false;
      shoulder.position.set(sx * sh[0], sh[1], 0);
      add(shoulder, new THREE.CapsuleGeometry(thick, 0.9, 8, 16), skinM, sx * 0.3, -0.5, 0, [1, 1, 1], [0, 0, sx * 0.12]);
      add(fore, new THREE.CapsuleGeometry(thick * 0.95, 0.5, 8, 16), skinM, 0, -0.3, 0);
      add(fore, ball, paw, 0, -0.75, 0, [0.3, 0.3, 0.26]);
      for (let i = 0; i < 3; i++) add(fore, new THREE.CapsuleGeometry(0.08, 0.14, 6, 10), paw, 0, -1.0, -0.13 + i * 0.13);
      add(thigh, new THREE.CapsuleGeometry(thick * 1.25, 0.9, 8, 16), skinM, 0, -0.45, 0); add(parts.knee[s], new THREE.CapsuleGeometry(thick * 1.15, 0.6, 8, 16), skinM, 0, -0.36, 0);
      if (shoeM) add(parts.knee[s], ball, shoeM, sx * 0.03, -0.8, 0.2, [0.38, 0.26, 0.56]);
    }
  };
  if (kind === "cucumber") {
    // ogorek (28.12.2026): a tall green cucumber with pale warts, a stalk on top, big eyes, very thick dark brows, little paws
    faceY = 1.2;
    const peel = phys(skin, { roughness: 0.45, clearcoat: 0.5, bumpMap: peelBump(), bumpScale: 0.5, emissive: new THREE.Color(skin), emissiveIntensity: 0.08 }), wart = phys("#b8e86a", { roughness: 0.5 }), stripe = phys("#" + new THREE.Color(skin).multiplyScalar(0.7).getHexString(), { roughness: 0.5, clearcoat: 0.4 });
    const R = 1.05;
    const top = Array.from({ length: 30 }, (_, i) => { const u = i / 29; return new THREE.Vector2(R * Math.cos((u * Math.PI) / 2) ** 0.5, -0.1 + 2.4 * Math.sin((u * Math.PI) / 2)); });
    add(head, new THREE.LatheGeometry(top, 48), peel, 0, 0, 0, [1, 1, 0.92]);
    parts.torso.visible = false;
    const bot = Array.from({ length: 30 }, (_, i) => { const u = i / 29; return new THREE.Vector2(R * Math.sin((u * Math.PI) / 2) ** 0.5, 1.6 + 2.45 * (1 - Math.cos((u * Math.PI) / 2))); });
    add(parts.upper, new THREE.LatheGeometry(bot, 48), peel, 0, 0, 0, [1, 1, 0.92]);
    for (let k = 0; k < 6; k++) { const a = Math.PI * (0.6 + k * 0.28); for (const [to, y0, h] of [[parts.upper, 2.2, 1.7], [head, 0.0, 1.9]] as const) { const st = add(to, new THREE.CapsuleGeometry(0.06, h, 4, 8), stripe, Math.sin(a) * R * 0.99, y0 + h / 2, Math.cos(a) * R * 0.92); st.rotation.y = a; } }
    for (let k = 0; k < 26; k++) { const a = (k * 2.39996) % (Math.PI * 2), y = 1.9 + ((k * 0.618) % 1) * 4.2; if (Math.cos(a) > 0.35 && y > 4.3 && y < 6.6) continue; const to = y > 3.96 ? head : parts.upper, yy = y > 3.96 ? y - 3.96 : y; add(to, knob, wart, Math.sin(a) * R * 0.98, yy, Math.cos(a) * R * 0.9, [0.09, 0.09, 0.09]); }
    add(head, new THREE.CylinderGeometry(0.12, 0.18, 0.5, 10), phys("#6a8a2a", { roughness: 0.8 }), 0.05, 2.45, 0, [1, 1, 1], [0, 0, 0.3]);
    for (const s of [-1, 1]) {
      eyes.push(eye(head, s * 0.42, 1.25, 0.86, 0.34, s * 1.4, peel, "#3a2a14", "#123a10", 0.6));
      const e = eyes[eyes.length - 1]; e.brow.scale.set(2.3, 1.15, 2.0); (e.brow.material as THREE.MeshPhysicalMaterial).color.set("#123a10");
    }
    mouthAt.position.set(0, 0.5, 0);
    const z = (x: number) => 0.92 * Math.sqrt(Math.max(0.05, R * R - x * x)) + 0.04, lips = phys("#2a5a1a", { roughness: 0.4, clearcoat: 0.6 });
    for (const [n, w, d] of [["smile", 0.4, 0.24], ["frown", 0.32, -0.22], ["flat", 0.28, 0.03]] as const) { mouths[n] = add(mouthAt, line(curve(w, d), 0.065, z), lips); for (const x of [-w, w]) add(mouths[n]!, ball, lips, x, d / 2, z(x), [0.065, 0.065, 0.065]); }
    mouths.open = hollow(0.28, 0.16, 0.98, 2, false, lips); mouths.wide = hollow(0.46, 0.34, 0.94, 4, false, lips); mouths.round = hollow(0.18, 0.22, 1.0, 0, false, lips);
    const gr = new THREE.Group(); add(gr, ball, lips, 0, 0, 0.98, [0.4, 0.16, 0.1]); for (let i = 0; i < 6; i++) add(gr, new RoundedBoxGeometry(0.1, 0.18, 0.05, 2, 0.02), phys("#fffbe8"), -0.27 + i * 0.11, 0, 1.06 - 0.05 * (i / 2.5 - 1) ** 2); mouths.grit = gr;
    limbs(peel, phys("#8ad24a", { roughness: 0.5 }), phys("#1e5a1a", { roughness: 0.4, clearcoat: 0.6 }), [0.98, 3.5], 0.16);
  } else if (kind === "pizza") {
    // ogorek: a round frozen pizza standing on its edge: red sauce, cheese, pepperoni, a golden crust, icicles, big teary eyes
    faceY = 1.3;
    const sauce = phys(skin, { roughness: 0.4, clearcoat: 0.5, emissive: new THREE.Color(skin), emissiveIntensity: 0.08 }), crust = phys("#e0a24a", { roughness: 0.6 }), cheese = phys("#ffd860", { roughness: 0.45, clearcoat: 0.3 }), pep = phys("#b8241c", { roughness: 0.4, clearcoat: 0.6 }), ice = phys("#dff4ff", { roughness: 0.1, clearcoat: 1, transmission: 0, emissive: new THREE.Color("#bfe8ff"), emissiveIntensity: 0.25 });
    const C = 1.3, Rp = 1.65;
    add(head, new THREE.CylinderGeometry(Rp, Rp, 0.36, 48), crust, 0, C, 0, [1, 1, 1], [Math.PI / 2, 0, 0]);
    add(head, new THREE.CylinderGeometry(Rp * 0.88, Rp * 0.88, 0.06, 48), sauce, 0, C, 0.19, [1, 1, 1], [Math.PI / 2, 0, 0]);
    add(head, new THREE.TorusGeometry(Rp * 0.94, 0.17, 12, 48), crust, 0, C, 0.12);
    for (const [x, y, r] of [[-0.95, 0.4, 0.3], [0.9, 0.55, 0.26], [-0.7, -0.75, 0.24], [0.75, -0.8, 0.3], [0.05, -1.15, 0.22], [1.15, -0.2, 0.18], [-1.2, -0.15, 0.2]] as const) add(head, ball, cheese, x, C + y, 0.21, [r * 1.3, r, 0.04]);
    for (const [x, y] of [[-1.05, -0.4], [1.05, 0.15], [0.45, -1.05], [-0.4, -1.1], [0.0, 1.25]] as const) add(head, new THREE.CylinderGeometry(0.2, 0.2, 0.05, 20), pep, x, C + y, 0.24, [1, 1, 1], [Math.PI / 2, 0, 0]);
    for (let k = 0; k < 9; k++) { const a = Math.PI * (1.15 + k * 0.088); add(head, new THREE.ConeGeometry(0.07, 0.3 + 0.2 * ((k * 0.37) % 1), 8), ice, Math.cos(a) * Rp * 1.02, C + Math.sin(a) * Rp * 1.02 - 0.12, 0.1, [1, 1, 1], [0, 0, Math.PI]); }
    parts.torso.visible = false;
    for (const s of [-1, 1]) {
      eyes.push(eye(head, s * 0.48, C + 0.35, 0.28, 0.4, s * 0.4, sauce, "#5a2a10", "#3a160a", 0.6));
      add(head, ball, phys("#7ad0ff", { roughness: 0.05, clearcoat: 1, emissive: new THREE.Color("#4ab0ff"), emissiveIntensity: 0.3 }), s * 0.78, C - 0.15, 0.32, [0.09, 0.13, 0.06]);
    }
    mouthAt.position.set(0, C - 0.5, 0);
    const z = () => 0.3, lips = phys("#5a0c0c", { roughness: 0.4, clearcoat: 0.6 });
    for (const [n, w, d] of [["smile", 0.45, 0.26], ["frown", 0.38, -0.24], ["flat", 0.32, 0.03]] as const) { mouths[n] = add(mouthAt, line(curve(w, d), 0.07, z), lips); for (const x of [-w, w]) add(mouths[n]!, ball, lips, x, d / 2, z(), [0.07, 0.07, 0.07]); }
    mouths.open = hollow(0.3, 0.17, 0.22, 2, false, lips); mouths.wide = hollow(0.5, 0.36, 0.2, 4, false, lips); mouths.round = hollow(0.2, 0.24, 0.24, 0, false, lips);
    const gr = new THREE.Group(); add(gr, ball, lips, 0, 0, 0.24, [0.44, 0.17, 0.08]); for (let i = 0; i < 6; i++) add(gr, new RoundedBoxGeometry(0.11, 0.2, 0.05, 2, 0.02), phys("#fffbe8"), -0.29 + i * 0.115, 0, 0.3); mouths.grit = gr;
    limbs(crust, crust, null, [1.0, 3.9], 0.15);
  } else if (!monster) {
    faceY = 1.05;
    const peel = phys(skin, { roughness: 0.62, clearcoat: 0.18, bumpMap: peelBump(), bumpScale: 0.6 }), dent = phys("#" + new THREE.Color(skin).multiplyScalar(0.8).getHexString(), { roughness: 0.75, clearcoat: 0 });
    // the potato in two halves that meet under the scarf: the dome turns with the head, the belly stays with the body
    const dome = Array.from({ length: 40 }, (_, i) => { const u = i / 39; return new THREE.Vector2(1.5 * Math.cos((u * Math.PI) / 2) ** 0.62, -0.28 + 2.5 * Math.sin((u * Math.PI) / 2) ** 1.12); });
    add(head, new THREE.LatheGeometry(dome, 72), peel, 0, 0, 0, [1, 1, 0.92]);
    parts.torso.visible = false;
    const belly = Array.from({ length: 40 }, (_, i) => { const u = i / 39; return new THREE.Vector2(1.5 * Math.sin((u * Math.PI) / 2) ** 0.6, 1.55 + 2.35 * (1 - Math.cos((u * Math.PI) / 2)) ** 0.95); });
    add(parts.upper, new THREE.LatheGeometry(belly, 72), peel, 0, 0, 0, [1, 1, 0.92]);
    // potato eyes: shallow dimples with a rim, one of them a belly button
    const dimple = (to: THREE.Object3D, a: number, y: number, r: number, R: number) => { const g = new THREE.Group(); g.position.set(Math.sin(a) * R, y, Math.cos(a) * R * 0.92); g.rotation.y = a; to.add(g); add(g, ball, dent, 0, 0, 0, [r, r * 0.8, 0.045]); add(g, new THREE.TorusGeometry(r, r * 0.16, 10, 28), peel, 0, 0, 0.01, [1, 0.8, 0.6]); };
    dimple(parts.upper, 0.12, 2.45, 0.25, 1.21); dimple(parts.upper, -1.15, 2.9, 0.16, 1.39); dimple(parts.upper, 2.5, 2.7, 0.24, 1.33); dimple(parts.upper, 3.7, 3.1, 0.17, 1.44); dimple(head, 1.45, 0.75, 0.15, 1.41); dimple(head, 2.8, 0.9, 0.22, 1.37); dimple(head, 3.9, 0.45, 0.16, 1.47);
    // three sprouts with round green leaves
    const stem = phys("#fbf3d6", { roughness: 0.5 }), leaf = phys("#7ed83a", { roughness: 0.4, clearcoat: 0.6 });
    for (const [x, h, r] of [[-0.3, 0.62, 0.3], [0.02, 0.78, 0.02], [0.33, 0.58, -0.38]] as const) { const g = new THREE.Group(); g.position.set(x, 2.12 - Math.abs(x) * 0.18, 0); g.rotation.z = r; head.add(g); add(g, new THREE.CylinderGeometry(0.065, 0.1, h, 14), stem, 0, h / 2, 0); add(g, ball, leaf, 0, h + 0.04, 0, [0.29, 0.12, 0.21], [0.15, 0, r * 0.4]); add(g, new THREE.CapsuleGeometry(0.012, 0.3, 4, 8), phys("#4ea81e"), 0, h + 0.16, 0.02, [1, 1, 1], [0, 0, Math.PI / 2]); }
    for (const s of [-1, 1]) {
      eyes.push(eye(head, s * 0.47, 1.3, 1.07, 0.36, s * 1.6, peel, "#7a3416", "#8a4a1c", 0.6));
      const e = eyes[eyes.length - 1]; e.browY = e.r * 1.12; e.brow.position.set(-s * 0.03, e.browY, e.r * 0.42); e.brow.rotation.y = s * 0.3; // the brows lie on the curved forehead
      add(head, ball, phys("#ffa48c", { roughness: 0.8, clearcoat: 0 }), s * 0.95, 0.72, 0.99, [0.25, 0.19, 0.07], [0, s * 0.74, 0]);
    }
    mouthAt.position.set(0, 0.62, 0);
    const z = (x: number) => 0.92 * Math.sqrt(Math.max(0.1, 1.42 ** 2 - x * x)) + 0.03, lips = phys("#8a1f16", { roughness: 0.4, clearcoat: 0.6 });
    for (const [n, w, d] of [["smile", 0.46, 0.27], ["frown", 0.36, -0.24], ["flat", 0.32, 0.03]] as const) { mouths[n] = add(mouthAt, line(curve(w, d), 0.075, z), lips); for (const x of [-w, w]) add(mouths[n]!, ball, lips, x, d / 2, z(x), [0.075, 0.075, 0.075]); }
    mouths.open = hollow(0.32, 0.17, 1.24, 2, false, lips); mouths.wide = hollow(0.52, 0.34, 1.2, 4, false, lips); mouths.round = hollow(0.2, 0.25, 1.26, 0, false, lips);
    const gr = new THREE.Group(); add(gr, ball, lips, 0, 0, 1.24, [0.46, 0.18, 0.1]); for (let i = 0; i < 7; i++) add(gr, new RoundedBoxGeometry(0.105, 0.2, 0.05, 2, 0.02), phys("#fffbe8"), -0.33 + i * 0.11, 0, 1.335 - 0.05 * (i / 3 - 1) ** 2); mouths.grit = gr;

    // the grey scarf: a soft roll all the way round, knitted ribs, a knot at the side and one long end
    const wool = phys("#aab2c0", { roughness: 0.95, clearcoat: 0 }), wool2 = phys("#8f97a6", { roughness: 0.95, clearcoat: 0 });
    add(parts.upper, new THREE.TorusGeometry(1.52, 0.25, 18, 72), wool, 0, 3.86, 0, [1, 0.92, 1], [Math.PI / 2, 0, 0]);
    for (let k = 0; k < 64; k++) { const a = (k / 64) * Math.PI * 2; add(parts.upper, new THREE.TorusGeometry(0.252, 0.017, 5, 16), wool2, Math.cos(a) * 1.52, 3.86, Math.sin(a) * 1.4, [1, 1, 1], [0, -a, 0]); }
    add(parts.upper, ball, wool, 1.02, 3.84, 1.2, [0.33, 0.32, 0.28]);
    const end = new THREE.Group(); end.position.set(1.06, 3.7, 1.27); end.rotation.set(0.05, 0.7, 0.07); parts.upper.add(end);
    add(end, new RoundedBoxGeometry(0.52, 1.5, 0.15, 3, 0.07), wool, 0, -0.72, 0); for (let k = 0; k < 8; k++) add(end, new THREE.BoxGeometry(0.53, 0.03, 0.17), wool2, 0, -0.2 - k * 0.16, 0); for (let k = 0; k < 6; k++) add(end, new THREE.CylinderGeometry(0.028, 0.028, 0.2, 6), wool2, -0.2 + k * 0.08, -1.54, 0);

    // round limbs instead of the boxes: orange arms with big white gloves, thin legs with green shoes
    const glove = phys("#ffffff", { roughness: 0.55, clearcoat: 0.3 }), shoe = phys("#5fd02c", { roughness: 0.28, clearcoat: 0.9 }), sole = phys("#f6fbef", { roughness: 0.6 });
    for (const s of ["L", "R"] as const) {
      const sx = s === "L" ? 1 : -1, fore = parts.arms[s][1].parent!, shoulder = parts.arms[s][0].parent!, thigh = parts.legs[s][0].parent!;
      for (const o of [...parts.arms[s], ...parts.legs[s]]) o.visible = false;
      shoulder.position.set(sx * 1.13, 3.72, 0);
      add(shoulder, new THREE.CapsuleGeometry(0.19, 0.95, 8, 18), peel, sx * 0.42, -0.5, 0, [1, 1, 1], [0, 0, sx * 0.16]);
      add(fore, new THREE.CapsuleGeometry(0.185, 0.5, 8, 18), peel, 0, -0.27, 0);
      add(fore, new THREE.TorusGeometry(0.23, 0.1, 10, 24), glove, 0, -0.58, 0, [1, 1, 1], [Math.PI / 2, 0, 0]); add(fore, ball, glove, 0, -0.9, 0, [0.35, 0.36, 0.28]);
      for (let i = 0; i < 3; i++) add(fore, new THREE.CapsuleGeometry(0.115, 0.2, 6, 12), glove, 0, -1.24 + 0.03 * Math.abs(i - 1), -0.19 + i * 0.19, [1, 1, 1], [0.12 * (1 - i), 0, sx * -0.12]);
      add(fore, new THREE.CapsuleGeometry(0.11, 0.17, 6, 12), glove, -sx * 0.1, -0.88, 0.32, [1, 1, 1], [-0.7, 0, 0]);
      add(thigh, new THREE.CapsuleGeometry(0.25, 0.85, 8, 20), peel, 0, -0.42, 0, [1, 1, 1]); add(parts.knee[s], new THREE.CapsuleGeometry(0.21, 0.65, 8, 20), peel, 0, -0.36, 0);
      add(parts.knee[s], ball, shoe, sx * 0.03, -0.77, 0.24, [0.45, 0.3, 0.68]); add(parts.knee[s], new THREE.CylinderGeometry(0.44, 0.46, 0.12, 30), sole, sx * 0.03, -0.94, 0.24, [1, 1, 1.5]);
    }
  } else {
    faceY = 1.2;
    const horn = phys("#ffe2a0", { roughness: 0.35, clearcoat: 0.6 }), spot = phys("#33d6c4"), belly = phys("#c9a4ff", { roughness: 0.7 });
    add(head, ball, sm, 0, 1.15, 0, [1.72, 1.45, 1.32]);
    // tufts of fur lying over each other, all round the back and the crown
    const tuft = new THREE.ConeGeometry(0.17, 0.62, 6), up = new THREE.Vector3(0, 1, 0), m = new THREE.Matrix4(), c = new THREE.Color();
    const furry = (to: THREE.Object3D, N: number, at: [number, number, number], rad: [number, number, number], bare: (n: THREE.Vector3) => boolean) => {
      const fur = new THREE.InstancedMesh(tuft, phys(skin, { roughness: 0.85, clearcoat: 0 }), N); fur.castShadow = fur.receiveShadow = true; fur.frustumCulled = false; to.add(fur);
    for (let i = 0; i < N; i++) { const y = 1 - (2 * (i + 0.5)) / N, a = i * 2.39996, r = Math.sqrt(1 - y * y), n = new THREE.Vector3(Math.sin(a) * r, y, Math.cos(a) * r), front = bare(n); const dir = new THREE.Vector3(n.x, n.y * 0.6 - 0.75, n.z).normalize(); m.compose(new THREE.Vector3(at[0] + n.x * rad[0], at[1] + n.y * rad[1], at[2] + n.z * rad[2]), new THREE.Quaternion().setFromUnitVectors(up, dir), front ? new THREE.Vector3(0, 0, 0) : new THREE.Vector3(1, 0.8 + 0.5 * hash01(i, 3), 0.7)); fur.setMatrixAt(i, m); fur.setColorAt(i, c.set("#ffffff").multiplyScalar(0.82 + 0.3 * hash01(i, 9))); }
    };
    furry(head, 900, [0, 1.15, 0], [1.68, 1.41, 1.28], (n) => n.z > 0.42 && n.y < 0.75);
    furry(parts.upper, 750, [0, 2.85, -0.05], [1.58, 1.51, 1.16], (n) => (n.z > 0.45 && Math.abs(n.x) < 0.72) || n.y > 0.8);
    for (const s of [-1, 1]) { for (let i = 0; i < 6; i++) add(head, new THREE.CylinderGeometry(0.29 - i * 0.045, 0.34 - i * 0.045, 0.32, 18), i % 2 ? phys("#f0b85a") : horn, s * (0.98 + 0.16 * i - 0.022 * i * i), 2.25 + i * 0.25, 0, [1, 1, 1], [0, 0, -s * (0.55 - i * 0.16)]); eyes.push(eye(head, s * 0.62, 1.62, 1.02, 0.43, s, sm, "#ffb020", "#3a1468", 0.66)); add(head, knob, spot, s * 1.45, 0.95, 0.68, [0.16, 0.2, 0.08]); add(head, knob, spot, s * 1.3, 0.62, 0.83, [0.1, 0.12, 0.06]); }
    eyes.push(eye(head, 0, 2.17, 0.88, 0.27, 0, sm, "#3fd07a", "#3a1468", 0.66)); // the third eye
    mouthAt.position.set(0, 0.7, 0);
    const z = (x: number, y: number) => 1.32 * Math.sqrt(Math.max(0.05, 1 - (x / 1.72) ** 2 - ((y - 0.45) / 1.45) ** 2)) + 0.03;
    for (const [n, w, d] of [["smile", 0.95, 0.42], ["frown", 0.8, -0.36], ["flat", 0.8, 0.05]] as const) { const g = new THREE.Group(); add(g, line(curve(w, d), 0.06, z), INK); for (const x of [-0.55, 0.55]) { const y = d * ((x / w) ** 2 - 0.5); add(g, new THREE.ConeGeometry(0.11, 0.34, 10), phys("#fffbe8"), x, y + 0.13, z(x, y) + 0.04); } mouths[n] = g; }
    mouths.open = hollow(0.7, 0.3, 1.17, 6, true, deep); mouths.wide = hollow(1.12, 0.66, 1.08, 8, true, deep); mouths.wide.position.y = -0.05; mouths.round = hollow(0.42, 0.42, 1.18, 4, true, deep);
    const gr = new THREE.Group(); add(gr, ball, INK, 0, 0, 1.12, [0.95, 0.3, 0.2]); for (let i = 0; i < 9; i++) for (const up1 of [1, -1]) add(gr, new THREE.ConeGeometry(0.11, 0.32, 10), phys("#fffbe8"), -0.76 + i * 0.19, up1 * 0.12, 1.34 - 0.33 * (i / 4 - 1) ** 2, [1, 1, 0.6], [0, 0, up1 > 0 ? Math.PI : 0]); mouths.grit = gr;
    // a round body with a light belly, spots, a tail, claws and big feet
    parts.torso.visible = false; add(parts.upper, ball, sm, 0, 2.85, -0.05, [1.62, 1.55, 1.2]); add(parts.upper, ball, belly, 0, 2.7, 0.3, [1.18, 1.18, 0.95]);
    for (const [x, y, zz, r] of [[-1.42, 3.15, 0.5, 0.17], [-1.35, 2.7, 0.62, 0.11], [1.44, 2.95, 0.48, 0.18], [1.28, 2.45, 0.68, 0.12], [-0.8, 3.0, -1.02, 0.24], [0.6, 2.6, -1.14, 0.28], [0.1, 3.5, -1.08, 0.2]]) add(parts.upper, knob, spot, x, y, zz, [r, r * 1.15, r * 0.6]);
    for (let i = 0; i < 9; i++) add(parts.upper, ball, i % 2 ? deep : sm, 0.35 * Math.sin(i * 0.5), 2.0 - 0.75 * Math.sin(i * 0.42) + i * 0.09, -1.15 - i * 0.22, [0.46 - i * 0.036, 0.46 - i * 0.036, 0.42 - i * 0.03]); add(parts.upper, new THREE.ConeGeometry(0.24, 0.6, 12), spot, 0.35 * Math.sin(4.2), 2.5, -3.05, [1, 1, 1], [-1.0, 0, 0]);
    for (const s of ["L", "R"] as const) {
      const fore = parts.arms[s][parts.arms[s].length - 1].parent!; parts.arms[s].forEach((o) => { o.scale.set(0.95, 1.06, 0.95); });
      add(fore, ball, sm, 0, -0.95, 0.05, [0.62, 0.5, 0.58]); for (const x of [-0.32, 0, 0.32]) add(fore, new THREE.ConeGeometry(0.11, 0.4, 10), horn, x, -1.38, 0.28, [1, 1, 1], [Math.PI * 0.93, 0, 0]);
      add(parts.knee[s], ball, sm, 0, -0.72, 0.28, [0.6, 0.34, 0.85]); for (const x of [-0.3, 0, 0.3]) add(parts.knee[s], new THREE.ConeGeometry(0.12, 0.34, 10), horn, x, -0.84, 1.08, [1, 1, 1], [Math.PI / 2, 0, 0]);
    }
  }
  for (const k of Object.keys(mouths) as Shape[]) mouthAt.add(mouths[k]);
  const set = (name: string, o?: FaceOpts) => {
    const f: FaceSpec = EXPRESSIONS[name], locked = f.mouth === "scream" || f.mouth === "grit" || f.mouth === "teethGrid", now = shapeOf[!locked && o?.mouth ? o.mouth : f.mouth];
    for (const k of Object.keys(mouths) as Shape[]) mouths[k].visible = k === now;
    const [lx, ly] = o?.look ?? f.look ?? [0, 0], happy = f.eyes === "arcs" || f.eyes === "closedWavy", shut = (o?.blink && now !== "wide" && now !== "grit") || f.eyes === "lines", angry = f.brows === "angry", sad = f.brows === "worried";
    for (const e of eyes) {
      e.iris.visible = !happy && !shut; e.white.visible = !happy && !shut; e.arc.visible = happy;
      e.iris.position.set(lx * 3.2 * e.r, -ly * 3.2 * e.r, 0);
      // the lid turns down over the eyeball: 0 = tucked away, 1 = shut
      const close = happy || shut ? 1 : f.eyes === "halfLid" ? 0.5 : angry ? 0.36 : 0.12; e.lid.rotation.x = -1.1 + close * 2.1; if (close === 1) e.lid.rotation.x = 1.45;
      e.brow.position.y = e.browY + (f.brows === "raised" ? 0.22 * e.r : angry ? -0.36 * e.r : 0); e.brow.rotation.z = Math.PI / 2 + Math.sign(e.side) * (angry ? 0.45 : sad ? -0.4 : -0.08);
      e.brow.visible = e.side !== 0;
    }
  };
  return { head, faceY, set };
};
