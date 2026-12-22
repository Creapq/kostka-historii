// What makes the sunny street a lived-in place (Michał 22.12.2026: "więcej dobrych elementów tła"): strings of flags over
// the road, café tables under parasols, fruit stands, flower tubs, bicycles and chalk boards along the houses, and in the sky
// hot-air balloons and birds. Everything moves a little. Placed in the gaps between trees, lamps and benches; "clear" and
// "plain" rectangles of the street stay empty. scene_check.py (street_furniture) repeats the same placement loop.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { hash01 } from "../core/rng";
import type { Vfx } from "../vfx";

type Rect = [number, number, number, number];
export type StreetLifeParams = { seed: number; road: number; pavement: number; z0: number; z1: number; benches: boolean; clear: Rect[]; plain?: Rect[]; giants?: [number, number, number][] };
const FLAGS = ["#ff4d5e", "#ffc928", "#2fb8ff", "#3fd07a", "#ff7ac0", "#8a6bff"];
const glossy = (color: string, more: THREE.MeshPhysicalMaterialParameters = {}) => new THREE.MeshPhysicalMaterial({ color, roughness: 0.42, clearcoat: 0.4, ...more });
const mesh = (g: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, shadow = true) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = shadow; return o; };

/** where the pavement decor stands: [x, z, kind 0..4] */
export const decorSpots = (p: StreetLifeParams): [number, number, number][] => {
  const out: [number, number, number][] = [], x = p.road + p.pavement - 1.15, rects = [...(p.clear ?? []), ...(p.plain ?? [])];
  for (let z = p.z0 - 11.5, k = 0; z > p.z1; z -= 11, k++) for (const sx of [-1, 1]) {
    const odd = (k + (sx > 0 ? 1 : 0)) % 2 === 0;
    if (p.benches && !odd && k % 3 === 1) continue; // a bench stands here
    if (rects.some(([a, b, c, d]) => sx * x + 1.6 > Math.min(a, c) && sx * x - 1.6 < Math.max(a, c) && z + 1.8 > Math.min(b, d) && z - 1.8 < Math.max(b, d))) continue;
    out.push([sx * x, z, (k * 2 + (sx > 0 ? 3 : 0)) % 5]);
  }
  return out;
};

const parasol = (color: string) => {
  const g = new THREE.Group(), white = glossy("#fff8ec"), col = glossy(color);
  g.add(mesh(new THREE.CylinderGeometry(0.07, 0.07, 4.6, 8), white, 0, 2.3, 0));
  for (let i = 0; i < 8; i++) { const s = mesh(new THREE.ConeGeometry(1.55, 0.95, 4, 1, true, (i * Math.PI) / 4, Math.PI / 4), i % 2 ? white : col, 0, 4.55, 0); (s.material as THREE.Material).side = THREE.DoubleSide; g.add(s); }
  g.add(mesh(new THREE.SphereGeometry(0.14, 12, 8), col, 0, 5.08, 0));
  return g;
};
const cafe = (c: string) => {
  const g = parasol(c), top = glossy("#ffffff"), iron = glossy("#3a4048"), seat = glossy(c);
  g.add(mesh(new THREE.CylinderGeometry(0.8, 0.8, 0.1, 24), top, 0, 1.5, 0), mesh(new THREE.CylinderGeometry(0.42, 0.5, 0.1, 18), iron, 0, 0.06, 0));
  for (const dz of [-1.35, 1.35]) { g.add(mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.14, 18), seat, 0, 0.95, dz), mesh(new THREE.CylinderGeometry(0.07, 0.07, 0.9, 8), iron, 0, 0.45, dz)); }
  g.add(mesh(new THREE.CylinderGeometry(0.15, 0.12, 0.26, 14), glossy("#ff7a4a"), -0.25, 1.68, 0.2), mesh(new THREE.CylinderGeometry(0.15, 0.12, 0.26, 14), glossy("#38b6e8"), 0.2, 1.68, -0.25));
  return g;
};
const fruit = (c: string, seed: number) => {
  const g = new THREE.Group(), wood = glossy("#c98a4e", { roughness: 0.7 }), cols = ["#ff5038", "#ffb020", "#6cc83c", "#ffd83a", "#a04ad0", "#ff8a2a"];
  for (const [i, y] of [0.75, 1.35].entries()) for (let j = 0; j < 3; j++) {
    const b = mesh(new RoundedBoxGeometry(0.75, 0.42, 0.95, 2, 0.05), wood, -0.35 + i * 0.75, y, -1.05 + j * 1.05); g.add(b);
    const m = glossy(cols[(i * 3 + j + Math.floor(hash01(3, seed) * 6)) % 6]);
    for (let n = 0; n < 6; n++) g.add(mesh(new THREE.SphereGeometry(0.17, 12, 8), m, b.position.x - 0.18 + (n % 2) * 0.36, y + 0.27, b.position.z - 0.3 + Math.floor(n / 2) * 0.3));
  }
  for (const dz of [-1.5, 1.5]) g.add(mesh(new THREE.CylinderGeometry(0.06, 0.06, 3.4, 8), wood, -0.6, 1.7, dz));
  for (let j = 0; j < 6; j++) { const s = mesh(new THREE.BoxGeometry(1.9, 0.07, 0.54), glossy(j % 2 ? "#fff8ec" : c), 0.1, 3.45, -1.35 + j * 0.54); s.rotation.z = 0.22; g.add(s); }
  return g;
};
const tub = (seed: number) => {
  const g = new THREE.Group(), leaf = glossy("#4cb848", { roughness: 0.6 });
  g.add(mesh(new THREE.CylinderGeometry(0.75, 0.55, 0.95, 20), glossy(["#f07a4a", "#4aa8d8", "#f2c83a"][Math.floor(hash01(5, seed) * 3)]), 0, 0.48, 0));
  for (let i = 0; i < 7; i++) { const a = i * 0.9, r = i ? 0.45 : 0; g.add(mesh(new THREE.SphereGeometry(0.42, 14, 10), leaf, Math.cos(a) * r, 1.15 + (i ? 0 : 0.25), Math.sin(a) * r)); }
  for (let i = 0; i < 12; i++) { const a = i * 2.4, r = 0.25 + 0.5 * hash01(i, seed); g.add(mesh(new THREE.SphereGeometry(0.14, 10, 8), glossy(FLAGS[i % 6]), Math.cos(a) * r, 1.5 + 0.22 * (1 - r), Math.sin(a) * r)); }
  return g;
};
const bike = (c: string) => {
  const g = new THREE.Group(), frame = glossy(c), dark = glossy("#2a2e36");
  const bar = (a: [number, number], b: [number, number], r = 0.07, m = frame) => { const d = Math.hypot(b[0] - a[0], b[1] - a[1]), o = mesh(new THREE.CylinderGeometry(r, r, d, 8), m, 0, (a[1] + b[1]) / 2, (a[0] + b[0]) / 2); o.rotation.x = Math.atan2(b[0] - a[0], b[1] - a[1]); g.add(o); };
  for (const z of [-1.05, 1.05]) { const w = mesh(new THREE.TorusGeometry(0.68, 0.085, 8, 26), dark, 0, 0.76, z); w.rotation.y = Math.PI / 2; g.add(w); }
  bar([-1.05, 0.76], [-0.45, 1.75]); bar([-0.45, 1.6], [0.7, 1.7]); bar([-0.1, 0.72], [0.7, 1.7]); bar([-0.45, 1.7], [-0.1, 0.72]); bar([1.05, 0.76], [0.65, 2.05]); bar([-1.05, 0.76], [-0.1, 0.72]);
  g.add(mesh(new RoundedBoxGeometry(0.32, 0.14, 0.62, 2, 0.06), dark, 0, 1.85, -0.5), mesh(new THREE.BoxGeometry(0.95, 0.08, 0.08), dark, 0, 2.08, 0.65), mesh(new RoundedBoxGeometry(0.7, 0.45, 0.5, 2, 0.08), glossy("#d8a860"), 0, 1.75, 1.12));
  g.rotation.z = 0.1;
  return g;
};
const board = (c: string) => {
  const g = new THREE.Group(), wood = glossy("#b0703a"), slate = glossy("#2e4a44", { roughness: 0.8 });
  for (const s of [-1, 1]) { const b = new THREE.Group(); b.add(mesh(new RoundedBoxGeometry(1.35, 1.9, 0.1, 2, 0.04), wood, 0, 0.95, 0), mesh(new THREE.BoxGeometry(1.1, 1.55, 0.05), slate, 0, 1.0, s * 0.06)); b.position.z = s * 0.3; b.rotation.x = -s * 0.16; g.add(b);
    b.add(mesh(new THREE.CircleGeometry(0.26, 24), new THREE.MeshStandardMaterial({ color: c, side: THREE.DoubleSide }), 0, 1.35, s * 0.1, false)); for (const y of [0.85, 0.62]) b.add(mesh(new THREE.BoxGeometry(0.75, 0.07, 0.02), new THREE.MeshStandardMaterial({ color: "#fff4e0" }), 0, y, s * 0.1, false)); }
  g.rotation.y = Math.PI / 2 - 0.5;
  return g;
};

const balloon = (c: string, c2: string) => {
  const g = new THREE.Group(), pts = [[0.02, -1.45], [0.35, -1.3], [0.85, -0.6], [1.12, 0.15], [1.0, 0.8], [0.6, 1.2], [0.02, 1.35]].map(([x, y]) => new THREE.Vector2(x, y));
  const curve = new THREE.SplineCurve(pts).getPoints(20);
  for (let i = 0; i < 10; i++) g.add(mesh(new THREE.LatheGeometry(curve, 4, (i * Math.PI) / 5, Math.PI / 5), glossy(i % 2 ? c : c2, { side: THREE.DoubleSide, emissive: new THREE.Color(i % 2 ? c : c2), emissiveIntensity: 0.05 }), 0, 0, 0, false));
  g.add(mesh(new RoundedBoxGeometry(0.42, 0.34, 0.42, 2, 0.06), glossy("#a86a3a"), 0, -2.05, 0, false));
  for (const [x, z] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) g.add(mesh(new THREE.CylinderGeometry(0.015, 0.015, 0.62, 5), glossy("#6a4a32"), x * 0.17, -1.6, z * 0.17, false));
  return g;
};

export const buildStreetLife = (p: StreetLifeParams): Vfx => {
  const object = new THREE.Group(), xf = p.road + p.pavement;
  for (const [i, [x, z, kind]] of decorSpots(p).entries()) {
    const sd = p.seed * 17 + i, c = FLAGS[Math.floor(hash01(1, sd) * 6)], sx = Math.sign(x);
    const o = kind === 0 ? cafe(c) : kind === 1 ? tub(sd) : kind === 2 ? bike(c) : kind === 3 ? fruit(c, sd) : board(c);
    if (kind === 3 && sx > 0) o.rotation.y = Math.PI;
    o.position.set(x + (kind === 2 ? sx * 0.45 : 0), 0.35, z); object.add(o);
  }
  // strings of flags from house to house, hung in a slack curve; one instanced triangle per flag
  const lines: { z: number; y: number }[] = [];
  for (let z = p.z0 - 17, k = 0; z > p.z1 + 20; z -= 19, k++) if (!(p.giants ?? []).some(([, gz, r]) => gz - z < r)) lines.push({ z, y: 10.6 + (k % 2) * 1.2 });
  const tri = new THREE.BufferGeometry(); tri.setAttribute("position", new THREE.Float32BufferAttribute([-0.5, 0, 0, 0, -1.15, 0, 0.5, 0, 0], 3)); tri.setAttribute("normal", new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 1, 0, 0, 1], 3));
  const N = Math.floor((xf * 2) / 1.35), flags = new THREE.InstancedMesh(tri, new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: 0.7 }), Math.max(1, lines.length * N));
  flags.frustumCulled = false;
  const sag = (x: number) => -2.1 * (1 - (x / xf) ** 2), col = new THREE.Color();
  lines.forEach((l, j) => {
    for (let i = 0; i < N; i++) flags.setColorAt(j * N + i, col.set(FLAGS[(i + j * 2) % 6]));
    const pts = Array.from({ length: 21 }, (_, i) => { const x = -xf + (i / 20) * 2 * xf; return new THREE.Vector3(x, l.y + sag(x), l.z); });
    object.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 30, 0.045, 5), new THREE.MeshStandardMaterial({ color: "#f4f0e8" })));
  });
  object.add(flags);
  // sky: balloons far down the street in both directions, small flocks of birds
  const balloons = [[-9, 33, -125, 5.4], [10, 41, -165, 6], [3, 47, -230, 7], [-22, 50, -260, 8], [8, 34, 95, 5.4], [-10, 44, 140, 6.5]].map(([x, y, z, s], i) => {
    const b = balloon(FLAGS[(i * 2 + p.seed) % 6], i % 2 ? "#f6e6cc" : FLAGS[(i * 2 + p.seed + 1) % 6]); b.scale.setScalar(s); object.add(b);
    return { b, x, y, z, ph: hash01(i, p.seed) * 6 };
  });
  const wing = new THREE.BufferGeometry(); wing.setAttribute("position", new THREE.Float32BufferAttribute([0, 0, -0.28, 0, 0, 0.28, 1.3, 0, -0.1], 3)); wing.computeVertexNormals();
  const ink = new THREE.MeshBasicMaterial({ color: "#ffffff", side: THREE.DoubleSide }), birds = Array.from({ length: 10 }, (_, i) => {
    const g = new THREE.Group(), l = new THREE.Mesh(wing, ink), r = new THREE.Mesh(wing, ink); r.scale.x = -1; g.add(l, r); object.add(g);
    return { g, l, r, x: -16 + 32 * hash01(i, p.seed + 1), y: 21 + 9 * hash01(i, p.seed + 2), z: i < 7 ? -45 - 60 * hash01(i, p.seed + 3) : 40 + 40 * hash01(i, p.seed + 3), v: 0.07 + 0.05 * hash01(i, p.seed + 4), ph: hash01(i, p.seed + 5) * 6 };
  });
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), one = new THREE.Vector3(1, 1, 1), at = new THREE.Vector3();
  const update = (f: number) => {
    lines.forEach((l, j) => { for (let i = 0; i < N; i++) { const x = -xf + ((i + 0.5) / N) * 2 * xf; e.set(0.28 * Math.sin(f * 0.13 + i * 0.7 + j), 0, Math.atan((4.2 * x) / (xf * xf))); flags.setMatrixAt(j * N + i, m.compose(at.set(x, l.y + sag(x), l.z), q.setFromEuler(e), one)); } });
    flags.instanceMatrix.needsUpdate = true;
    for (const b of balloons) { b.b.position.set(b.x + 0.012 * f, b.y + 0.7 * Math.sin(f * 0.025 + b.ph), b.z); b.b.rotation.y = f * 0.004 + b.ph; }
    for (const b of birds) { b.g.position.set(b.x + b.v * f, b.y + 0.4 * Math.sin(f * 0.06 + b.ph), b.z); b.g.rotation.y = 0.35; const a = 0.55 * Math.sin(f * 0.55 + b.ph); b.l.rotation.z = a; b.r.rotation.z = -a; }
  };
  update(0);
  return { object, update };
};
