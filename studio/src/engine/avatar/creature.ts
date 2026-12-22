// Creatures on the avatar's rig: they walk, dance and act with the same clips and expressions as people, but bring their own
// head and body. Cast: { "papafritas": { ..., "creature": "papafritas" }, "potwor": { ..., "creature": "monster" } }.
//   papafritas: the potato-fries granny of the December 2026 meme as a toy: tall bald yellow head, huge dark eyes, pointed ears,
//               thin arms, a grey knitted scarf, a pink dress with white dots, a clog on one foot and the other one bare.
//   monster:    our own monster: a huge furry purple head on a round body, horns, three eyes, a mouth full of teeth. It can
//               really swallow: the mouths "scream" and "bigD" open wide.
import * as THREE from "three";
import { hash01 } from "../core/rng";
import { EXPRESSIONS, type FaceOpts, type FaceSpec, type Mouth } from "./faces";

export type CreatureKind = "papafritas" | "monster";
const phys = (color: string, o: THREE.MeshPhysicalMaterialParameters = {}) => new THREE.MeshPhysicalMaterial({ color, roughness: 0.5, clearcoat: 0.3, clearcoatRoughness: 0.35, ...o });
const add = (g: THREE.Object3D, geo: THREE.BufferGeometry, m: THREE.Material, x = 0, y = 0, z = 0, s: [number, number, number] = [1, 1, 1], r: [number, number, number] = [0, 0, 0]) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.scale.set(...s); o.rotation.set(...r); o.castShadow = o.receiveShadow = true; g.add(o); return o; };
const ball = new THREE.SphereGeometry(1, 40, 28), knob = new THREE.SphereGeometry(1, 14, 10);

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
  if (!monster) {
    faceY = 1.45;
    // the head: a tall egg, wide at the brow and narrow at the chin
    const pts = Array.from({ length: 40 }, (_, i) => { const t = i / 39, y = t * 2.25; return new THREE.Vector2(i === 39 ? 0 : 0.97 * Math.sin(Math.PI * Math.min(1, 0.09 + 0.91 * t ** 0.86)) ** 0.62 * (0.7 + 0.42 * t), y); });
    add(head, new THREE.LatheGeometry(pts, 56), sm, 0, 0, 0, [0.96, 1, 0.94]);
    for (const s of [-1, 1]) { const ear = new THREE.Group(); ear.position.set(s * 0.8, 1.05, -0.05); ear.rotation.set(0, s * 0.35, s * -0.5); head.add(ear); add(ear, new THREE.ConeGeometry(0.24, 0.85, 20), sm, 0, 0.28, 0, [1, 1, 0.42]); add(ear, new THREE.ConeGeometry(0.14, 0.55, 16), phys("#f0a58c"), 0, 0.24, 0.075, [1, 1, 0.3]); eyes.push(eye(head, s * 0.37, 1.27, 0.68, 0.33, s, sm, "#4a2a18", "#b98a4a", 0.78)); add(head, knob, phys("#ff9a86", { transparent: true, opacity: 0.55 }), s * 0.52, 0.8, 0.62, [0.17, 0.11, 0.1]); for (let i = 0; i < 2; i++) add(head, line([[s * 0.2, 1.84 + i * 0.13], [s * 0.02, 1.87 + i * 0.13], [-s * 0.0, 1.87 + i * 0.13]], 0.012, () => 0.8 - i * 0.12), deep); }
    add(head, knob, sm, 0, 0.95, 0.9, [0.13, 0.17, 0.17]); // a small nose
    head.position.y = 0.42;
    mouthAt.position.set(0, 0.56, 0);
    const z = (x: number) => 0.83 - 0.34 * x * x; // follows the narrow chin
    for (const [n, w, d] of [["smile", 0.36, 0.24], ["frown", 0.28, -0.22], ["flat", 0.22, 0.02]] as const) mouths[n] = add(mouthAt, line(curve(w, d), 0.035, z), INK);
    mouths.open = hollow(0.22, 0.14, 0.78, 2, false, deep); mouths.wide = hollow(0.35, 0.26, 0.75, 4, false, deep); mouths.round = hollow(0.15, 0.19, 0.79, 0, false, deep);
    const gr = new THREE.Group(); add(gr, ball, INK, 0, 0, 0.77, [0.32, 0.13, 0.08]); for (let i = 0; i < 6; i++) add(gr, new THREE.BoxGeometry(0.075, 0.15, 0.04), phys("#fffbe8"), -0.225 + i * 0.09, 0, 0.835); mouths.grit = gr;

    // the grey knitted scarf: three thick rolls with ribs, a knot and two ends
    const wool = phys("#9298a4", { roughness: 0.95, clearcoat: 0 }), wool2 = phys("#7d838f", { roughness: 0.95, clearcoat: 0 });
    for (const [i, [r, y, t]] of ([[0.9, 3.93, 0.27], [0.82, 4.2, 0.25], [0.66, 4.42, 0.2]] as const).entries()) { add(parts.upper, new THREE.TorusGeometry(r, t, 14, 48), i % 2 ? wool2 : wool, 0, y, 0.03, [1.06, 0.92, 1], [Math.PI / 2 + 0.05 * i, 0, 0]); for (let k = 0; k < 30; k++) { const a = (k / 30) * Math.PI * 2; add(parts.upper, new THREE.TorusGeometry(t * 1.01, 0.022, 5, 14), i % 2 ? wool : wool2, Math.cos(a) * r * 1.06, y, 0.03 + Math.sin(a) * r * 0.92, [1, 1, 1], [0, -a, 0]); } }
    add(parts.upper, ball, wool, 0.28, 3.95, 0.96, [0.32, 0.29, 0.25]);
    for (const [x, l, rz] of [[0.14, 1.5, -0.08], [0.5, 1.15, 0.12]] as const) { const e = new THREE.Group(); e.position.set(x, 3.85, 0.93); e.rotation.z = rz; parts.upper.add(e); add(e, new THREE.CapsuleGeometry(0.21, l, 6, 14), wool, 0, -l / 2 - 0.05, 0, [1, 1, 0.5]); for (let k = 0; k < 7; k++) add(e, new THREE.BoxGeometry(0.43, 0.035, 0.24), wool2, 0, -0.15 - (k * l) / 7, 0); for (let k = 0; k < 5; k++) add(e, new THREE.CylinderGeometry(0.025, 0.025, 0.24, 5), wool2, -0.15 + k * 0.075, -l - 0.32, 0); }
    // the dress: a flared skirt from the chest to the knees, white dots all over it
    const pink = phys("#ff86b4", { roughness: 0.7, clearcoat: 0.1, side: THREE.DoubleSide }), dot = phys("#ffffff", { roughness: 0.7, clearcoat: 0.1 }); parts.torso.scale.set(0.74, 1, 0.98);
    const prof: [number, number][] = [[0.95, 0], [0.98, -0.6], [1.02, -1.1], [1.22, -1.75], [1.52, -2.45], [1.62, -2.72], [1.55, -2.72]];
    add(parts.upper, new THREE.LatheGeometry(prof.map(([r, y]) => new THREE.Vector2(r, y)).reverse(), 48), pink, 0, 3.88, 0, [1, 1, 0.8]);
    const radius = (y: number) => { for (let i = 1; i < 6; i++) if (y >= prof[i][1]) { const [r0, y0] = prof[i - 1], [r1, y1] = prof[i]; return r0 + ((r1 - r0) * (y0 - y)) / (y0 - y1); } return 1.6; };
    for (let j = 0; j < 6; j++) for (let k = 0; k < 11; k++) { const y = -0.35 - j * 0.44, a = ((k + (j % 2) / 2) / 11) * Math.PI * 2, r = radius(y) + 0.004, nx = Math.sin(a), nz = Math.cos(a); const d = add(parts.upper, new THREE.CircleGeometry(0.115, 18), dot, nx * (r + 0.012), 3.88 + y, nz * (r * 0.8 + 0.012)); d.lookAt(d.position.clone().add(new THREE.Vector3(nx * 0.8, 0.22 * (j > 2 ? 1 : 0), nz))); d.castShadow = false; }
    add(parts.upper, new THREE.TorusGeometry(1.6, 0.06, 8, 48), dot, 0, 1.17, 0, [1, 0.8, 1], [Math.PI / 2, 0, 0]);
    // thin limbs; a clog on the left foot, toes on the bare right one
    for (const s of ["L", "R"] as const) { parts.arms[s].forEach((m) => m.scale.set(0.5, 1, 0.52)); parts.legs[s].forEach((m) => m.scale.set(0.5, 1, 0.55)); }
    for (const s of ["L", "R"] as const) { const o = parts.arms[s][parts.arms[s].length - 1].parent!; add(o, ball, sm, 0, -0.98, 0, [0.29, 0.31, 0.29]); add(o, knob, sm, s === "L" ? -0.2 : 0.2, -0.93, 0.2, [0.1, 0.17, 0.1]); }
    const croc = phys("#6fcf5a", { roughness: 0.6 }), hole = new THREE.MeshStandardMaterial({ color: "#2f7a2c" });
    add(parts.knee.L, ball, croc, 0, -0.86, 0.24, [0.42, 0.3, 0.68]); add(parts.knee.L, new THREE.BoxGeometry(0.78, 0.12, 1.22), croc, 0, -0.95, 0.16); add(parts.knee.L, new THREE.TorusGeometry(0.38, 0.06, 8, 20, Math.PI), croc, 0, -0.68, -0.05, [1, 1, 1], [-Math.PI / 2 - 0.2, 0, Math.PI]);
    for (let i = 0; i < 6; i++) add(parts.knee.L, knob, hole, -0.16 + (i % 3) * 0.16, -0.62 - 0.03 * Math.floor(i / 3) - 0.02 * ((i % 3) - 1) ** 2, 0.34 + Math.floor(i / 3) * 0.19, [0.045, 0.03, 0.045]);
    add(parts.knee.R, ball, sm, 0, -0.88, 0.2, [0.3, 0.17, 0.56]); for (let i = 0; i < 5; i++) add(parts.knee.R, knob, sm, -0.22 + i * 0.1, -0.92, 0.72 - 0.035 * Math.abs(i - 3), [i === 3 ? 0.09 : 0.065, 0.08, 0.1]);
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
      e.brow.position.y = e.browY + (f.brows === "raised" ? 0.22 * e.r : angry ? -0.36 * e.r : 0); e.brow.rotation.z = Math.PI / 2 + (e.side || 0) * (angry ? 0.45 : sad ? -0.4 : -0.08);
      e.brow.visible = e.side !== 0;
    }
  };
  return { head, faceY, set };
};
