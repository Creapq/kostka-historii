// Six furnished places besides the street and the home (Michał 22.12.2026: "żeby każdy film działa się gdzie indziej",
// "ładne mają być te miejsca i dopracowane"): funfair, beach, forest camp, classroom, shop, winter market. The layouts live
// in params/places.json, so scene_check.py and the extras know what stands where; the props are drawn in placeProps.ts.
// Free stage in every place: x from -7 to 7, z from about 4 down to -14 (indoors to -10); the camera usually stands at z 0..12.
import * as THREE from "three";
import data from "../../../params/places.json";
import { hash01 } from "../core/rng";
import { fieldFromCanvas, reliefMaterial } from "../tex/relief";
import { makeCanvas, noiseCanvas, toTexture } from "../tex/textures";
import type { Vfx } from "../vfx";
import { vfx } from "../vfx";
import { Kit, label } from "./placeKit";
import { PROPS, TOY } from "./placeProps";

type Move = (f: number, camera?: THREE.PerspectiveCamera) => void;
type Item = [string, number, number, number, number];
type Room = { left: number; right: number; back: number; front: number; height: number };
type Place = { indoor: boolean; nazwa: string; room?: Room; items: Item[] };
export type PlaceParams = {
  /** rectangles [x0, z0, x1, z1] where the story puts its own things: furniture touching one is left out */
  clear?: [number, number, number, number][];
  /** where giants stand, as [x, z, r]: garlands that would cut through them or hang in front of them are not hung (reel.ts fills this in) */
  giants?: [number, number, number][];
  /** sylwester78: extra pieces for this shot only, e.g. a taxi or a bus */
  extra?: Item[];
  /** sylwester78: height of fresh deep snow people wade through (studs), tram tracks down the middle, the flat's door open, wall clock [h, min] */
  zaspa?: number; tory?: boolean; drzwi?: boolean; godz?: [number, number];
  /** other colours of stalls, huts, tents: any number */
  seed?: number;
};
export const PLACES = data.places as unknown as Record<string, Place>;
const KINDS = data.kinds as unknown as Record<string, [number, number, number, string]>;

/** footprint of an item as circles along its longer side; hills and boats are out of reach and have none */
export const footprint = ([kind, x, z, yaw, scale]: Item): { x: number; z: number; r: number }[] => {
  const [w, d] = KINDS[kind], r = (Math.min(w, d) / 2) * scale, L = Math.max(w, d) * scale, a = (yaw * Math.PI) / 180;
  if (!r) return [];
  const n = Math.max(1, Math.ceil(L / (2 * r))), out = [];
  for (let i = 0; i < n; i++) { const t = n === 1 ? 0 : -L / 2 + r + ((L - 2 * r) * i) / (n - 1), lx = w >= d ? t : 0, lz = w >= d ? 0 : t; out.push({ x: x + lx * Math.cos(a) + lz * Math.sin(a), z: z - lx * Math.sin(a) + lz * Math.cos(a), r }); }
  return out;
};
export const placeItems = (name: string, p: PlaceParams): Item[] =>
  PLACES[name].items.filter((it) => !footprint(it).some((c) => (p.clear ?? []).some(([x0, z0, x1, z1]) => c.x + c.r > Math.min(x0, x1) && c.x - c.r < Math.max(x0, x1) && c.z + c.r > Math.min(z0, z1) && c.z - c.r < Math.max(z0, z1))));

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial({ roughness: 0.85, ...o });
const floor = (scene: THREE.Scene, m: THREE.Material, w = 900, d = 900, x = 0, z = 0) => { const o = new THREE.Mesh(new THREE.PlaneGeometry(w, d), m); o.rotation.x = -Math.PI / 2; o.position.set(x, 0, z); o.receiveShadow = true; scene.add(o); return o; };
const relief = (dark: string, light: string, repeat: number, strength: number, cells = 6) => { const c = noiseCanvas({ size: 512, seed: 11, dark, light, baseCells: cells, octaves: 5, contrast: 1.1, grain: 0.25 }); return reliefMaterial(c, fieldFromCanvas(c), { repeat: [repeat, repeat], strength, cavity: 0.05, roughness: 0.9 }); };
const checker = (a: string, b: string, line: string, n = 2) => { const S = 512, { canvas, ctx } = makeCanvas(S), q = S / n; ctx.fillStyle = line; ctx.fillRect(0, 0, S, S); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { ctx.fillStyle = (x + y) % 2 ? a : b; ctx.beginPath(); ctx.roundRect(x * q + 2, y * q + 2, q - 4, q - 4, 8); ctx.fill(); } return canvas; };

/** green or white hills closing the horizon */
const hills = (scene: THREE.Scene, items: Item[], colors: string[]) => items.filter((i) => i[0] === "hill").forEach(([, x, z, , s], i) => {
  const o = new THREE.Mesh(new THREE.SphereGeometry(14, 40, 24), std({ color: colors[i % colors.length] })); o.scale.set(1.7 * s, 0.75 * s, 1.1 * s); o.position.set(x, -4.5 * s, z); o.receiveShadow = true; scene.add(o);
});
/** strings of little lamps or flags between two rows, hanging in a curve */
const garland = (k: Kit, x: number, y: number, z: number, lamps: boolean, i0: number) => {
  const N = lamps ? 26 : 16;
  for (let i = 0; i <= N; i++) { const u = (i / N) * 2 - 1, yy = y - 1.7 * (1 - u * u); if (lamps) k.surface("glow").ball(0.15, ["#fff0b0", "#ffd860", "#ff9a7a", "#9fe0ff"][(i + i0) % 4], [u * x, yy - 0.12, z]); else k.surface("gloss").add(new THREE.ConeGeometry(0.42, 1.0, 3), TOY[(i + i0) % 6], [u * x, yy - 0.5, z], [Math.PI, 0, 0], [1, 1, 0.12]); }
  const pts = Array.from({ length: 21 }, (_, i) => new THREE.Vector3(((i / 20) * 2 - 1) * x, y - 1.7 * (1 - ((i / 20) * 2 - 1) ** 2), z)); k.surface("gloss").add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 30, 0.035, 5), lamps ? "#2c3440" : "#ffffff", [0, 0, 0]);
};

// ---------- moving pieces
const ferris = (scene: THREE.Scene, [, x, z, yaw, s]: Item, seed: number) => {
  const base = new Kit(), wheel = new Kit(), R = 14, H = 17, n = 12;
  for (const d of [-1.7, 1.7]) for (const sx of [-1, 1]) base.box([0.7, H + 1.5, 0.7], "#ffffff", [sx * 3.6, H / 2, d * 1.4], [0, 0, sx * 0.21]);
  base.box([11, 1.2, 7], "#ff4d5e", [0, 0.6, 0]).box([11.6, 0.3, 7.6], "#ffc928", [0, 1.25, 0]);
  for (const d of [-1.2, 1.2]) { wheel.add(new THREE.TorusGeometry(R, 0.24, 8, 72), "#ff7ac0", [0, 0, d]).add(new THREE.TorusGeometry(R * 0.62, 0.15, 8, 60), "#ffc928", [0, 0, d]); for (let i = 0; i < n; i++) wheel.box([0.2, R * 2, 0.2], "#fff6e4", [0, 0, d], [0, 0, (i * Math.PI) / n], 0.04); }
  wheel.cyl(1.3, 1.3, 3.4, "#2fa8ff", [0, 0, 0], [Math.PI / 2, 0, 0], 28).surface("glow"); for (let i = 0; i < 48; i++) for (const d of [-1.5, 1.5]) wheel.ball(0.2, i % 2 ? "#fff0b0" : "#ff9ad0", [Math.cos((i * Math.PI) / 24) * R, Math.sin((i * Math.PI) / 24) * R, d]);
  const g = new THREE.Group(), spin = wheel.bake(), cabins: THREE.Group[] = []; spin.position.y = H; g.add(base.bake(), spin);
  for (let i = 0; i < n; i++) { const c = TOY[(i + seed) % 8], k = new Kit(); k.cyl(1.15, 0.8, 1.25, c, [0, -1.9, 0], undefined, 20).striped(1.45, 0.8, [c, "#fff6e4"], [0, -0.1, 0], 12).cyl(0.07, 0.07, 1.4, "#ffffff", [0, -0.9, 0]).ball(0.34, ["#f0c8a4", "#d8a070", "#8a5a3a"][i % 3], [-0.3, -1.05, 0]).ball(0.34, ["#e8b890", "#f4d0b4", "#b88058"][i % 3], [0.38, -1.05, 0.1]); const b = k.bake(); g.add(b); cabins.push(b); }
  g.position.set(x, 0, z); g.rotation.y = (yaw * Math.PI) / 180; g.scale.setScalar(s); scene.add(g);
  return (f: number) => { const a = f * 0.0075 + seed; spin.rotation.z = a; cabins.forEach((b, i) => { const t = a + (i * 2 * Math.PI) / n; b.position.set(Math.cos(t) * R, H + Math.sin(t) * R, 0); b.rotation.z = 0.05 * Math.sin(f * 0.06 + i); }); };
};
const carousel = (scene: THREE.Scene, [, x, z, , s]: Item, seed: number) => {
  const still = new Kit(), turn = new Kit(), horses: { g: THREE.Group; a: number }[] = [], top = new THREE.Group();
  still.cyl(6.9, 7, 0.6, "#ff4d5e", [0, 0.3, 0], undefined, 40).cyl(6.5, 6.5, 0.16, "#fff0c8", [0, 0.66, 0], undefined, 40);
  turn.cyl(1.4, 1.4, 6.4, "#ffc928", [0, 3.8, 0], undefined, 24).striped(7.2, 3.6, ["#ff4d5e", "#fff6e4"], [0, 9.2, 0], 24, 0.2).ball(0.5, "#ffc928", [0, 11.2, 0]);
  for (let i = 0; i < 24; i++) turn.add(new THREE.CylinderGeometry(7.2, 7.2, 1.0, 1, 1, true, (i * Math.PI) / 12, Math.PI / 12), i % 2 ? "#ffc928" : "#2fa8ff", [0, 6.9, 0]);
  turn.surface("glow"); for (let i = 0; i < 30; i++) turn.ball(0.16, "#fff0b0", [Math.cos((i * Math.PI) / 15) * 7.26, 6.9, Math.sin((i * Math.PI) / 15) * 7.26]);
  top.add(turn.bake());
  for (let i = 0; i < 8; i++) { const k = new Kit(), c = ["#ffffff", "#f0c090", "#ffd0e4", "#c8e4ff"][i % 4], d = TOY[(i + seed) % 8]; k.ball(0.62, c, [0, 0, 0], [0.75, 0.85, 1.5]).cyl(0.26, 0.4, 1.3, c, [0, 0.75, 0.85], [0.5, 0, 0]).ball(0.4, c, [0, 1.35, 1.3], [0.7, 0.75, 1.2]).box([0.14, 1.1, 0.5], d, [0, 1.05, 0.62], [0.5, 0, 0]).box([1.0, 0.2, 0.9], d, [0, 0.5, 0]).cyl(0.06, 0.16, 1.1, d, [0, -0.05, -1.15], [0.7, 0, 0]).cyl(0.07, 0.07, 6, "#ffd24a", [0, 0.6, 0]); for (const lx of [-0.28, 0.28]) for (const lz of [-0.65, 0.65]) k.cyl(0.12, 0.1, 1.1, c, [lx, -0.85, lz], [lz > 0 ? -0.5 : 0.5, 0, 0]); const g = k.bake(), a = (i * Math.PI) / 4; g.position.set(Math.sin(a) * 4.9, 3, Math.cos(a) * 4.9); g.rotation.y = a + Math.PI / 2; top.add(g); horses.push({ g, a }); }
  const g = new THREE.Group(); g.add(still.bake(), top); g.position.set(x, 0, z); g.scale.setScalar(s); scene.add(g);
  return (f: number) => { top.rotation.y = f * 0.016; horses.forEach((h) => { h.g.position.y = 3 + 0.55 * Math.sin(f * 0.09 + h.a * 3); }); };
};
const sea = (scene: THREE.Scene) => {
  // the water starts behind the wet sand at z = -33 and swells a little; two lines of foam run up the beach
  const geo = new THREE.PlaneGeometry(700, 420, 120, 70).rotateX(-Math.PI / 2), pos = geo.attributes.position as THREE.BufferAttribute;
  const o = new THREE.Mesh(geo, new THREE.MeshPhysicalMaterial({ color: "#1fb4d8", roughness: 0.16, clearcoat: 0.7, clearcoatRoughness: 0.15 })); o.position.set(0, -0.12, -240); scene.add(o);
  const wet = new THREE.Mesh(new THREE.PlaneGeometry(700, 5), std({ color: "#d8b070", roughness: 0.35 })); wet.rotation.x = -Math.PI / 2; wet.position.set(0, 0.03, -31.2); wet.receiveShadow = true; scene.add(wet);
  const shape = (seed: number, w: number) => { const g = new THREE.PlaneGeometry(320, 1, 160, 1).rotateX(-Math.PI / 2), p = g.attributes.position as THREE.BufferAttribute; for (let i = 0; i < p.count; i++) { const x = p.getX(i), side = p.getZ(i) > 0 ? 1 : -1; p.setZ(i, 0.9 * Math.sin(x * 0.17 + seed) + 0.45 * Math.sin(x * 0.41 + seed * 2) + side * (w / 2) * (0.75 + 0.35 * Math.sin(x * 0.6 + seed))); } g.computeVertexNormals(); return g; };
  const foam = [0, 1, 2].map((i) => { const m = new THREE.Mesh(shape(i * 2.3, 0.9 - i * 0.18), new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.6, transparent: true, opacity: 0.9 })); m.position.y = 0.06 + i * 0.03; scene.add(m); return m; });
  return (f: number) => {
    for (let i = 0; i < pos.count; i++) { const x = pos.getX(i), z = pos.getZ(i), near = Math.min(1, Math.max(0, (205 - z) / 25)); pos.setY(i, near * (0.32 * Math.sin(x * 0.12 + f * 0.05) + 0.3 * Math.sin(z * 0.2 - f * 0.07 + x * 0.04)) - (1 - near) * 0.02); }
    pos.needsUpdate = true; geo.computeVertexNormals();
    foam.forEach((m, i) => { m.position.z = -34.2 - i * 4.5 + 1.5 * Math.sin(f * 0.035 + i * 1.7); });
  };
};
const snowfall = (scene: THREE.Scene, seed: number) => {
  const N = 1500, im = new THREE.InstancedMesh(new THREE.SphereGeometry(0.075, 6, 5), new THREE.MeshBasicMaterial({ color: "#ffffff" }), N), m = new THREE.Matrix4(); im.frustumCulled = false; scene.add(im);
  return (f: number, cam?: THREE.PerspectiveCamera) => {
    for (let i = 0; i < N; i++) {
      const x = -34 + 68 * hash01(i, seed + 2) + 0.7 * Math.sin(f * 0.03 + i), y = 24 - ((hash01(i, seed + 1) * 24 + (0.06 + 0.05 * hash01(i, seed)) * f) % 24), z = -58 + 74 * hash01(i, seed + 3);
      // a flake right before the lens would be a big white ball: it shrinks away
      const near = cam ? THREE.MathUtils.smoothstep(Math.hypot(cam.position.x - x, cam.position.y - y, cam.position.z - z), 7, 13) : 1, s = near * (0.7 + 0.9 * hash01(i, seed + 4));
      im.setMatrixAt(i, m.makeScale(s, s, s).setPosition(x, y, z));
    }
    im.instanceMatrix.needsUpdate = true;
  };
};
const gulls = (scene: THREE.Scene, seed: number, color = "#ffffff") => {
  const wing = new THREE.BufferGeometry(); wing.setAttribute("position", new THREE.Float32BufferAttribute([0, 0, -0.28, 0, 0, 0.28, 1.3, 0, -0.1], 3)); wing.computeVertexNormals();
  const ink = new THREE.MeshBasicMaterial({ color, side: THREE.DoubleSide }), all = Array.from({ length: 9 }, (_, i) => { const g = new THREE.Group(), l = new THREE.Mesh(wing, ink), r = new THREE.Mesh(wing, ink); r.scale.x = -1; g.add(l, r); scene.add(g); return { g, l, r, i }; });
  return (f: number) => all.forEach(({ g, l, r, i }) => { const h = (n: number) => hash01(i, seed + n); g.position.set(-24 + 48 * h(1) + f * (0.06 + 0.05 * h(2)), 15 + 9 * h(3) + 0.5 * Math.sin(f * 0.05 + i), -38 - 45 * h(4)); const a = 0.5 * Math.sin(f * 0.4 + i * 1.7); l.rotation.z = a; r.rotation.z = -a; });
};

// ---------- rooms
const room = (scene: THREE.Scene, k: Kit, R: Room, o: { wall: string; band: string; trim: string; ceiling: string; floor: THREE.Material }) => {
  const w = R.right - R.left, d = R.front - R.back, cx = (R.left + R.right) / 2, cz = (R.front + R.back) / 2, H = R.height;
  floor(scene, o.floor, w, d, cx, cz);
  k.place().surface("flat").box([w + 1, 0.5, d + 1], o.ceiling, [cx, H + 0.25, cz], undefined, 0.02);
  // walls are one-sided planes: a camera that stands behind one looks through it into the room
  const wall = (len: number, at: [number, number, number], ry: number) => {
    const { canvas, ctx } = makeCanvas(64, 512); ctx.fillStyle = o.wall; ctx.fillRect(0, 0, 64, 512); const y = 512 * (1 - 3.4 / H); ctx.fillStyle = o.band; ctx.fillRect(0, y, 64, 512); ctx.fillStyle = o.trim; ctx.fillRect(0, y - 9, 64, 14); ctx.fillRect(0, 492, 64, 20);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(len, H), std({ map: toTexture(canvas) })); m.position.set(...at); m.rotation.y = ry; m.receiveShadow = true; scene.add(m);
  };
  wall(w, [cx, H / 2, R.back], 0); wall(w, [cx, H / 2, R.front], Math.PI); wall(d, [R.left, H / 2, cz], Math.PI / 2); wall(d, [R.right, H / 2, cz], -Math.PI / 2);
  k.surface("glow"); for (let z = R.back + 5; z < R.front - 2; z += 7.5) for (const x of [cx - w * 0.24, cx + w * 0.24]) k.box([1.1, 0.12, 4.4], "#fffdf2", [x, H - 0.12, z], undefined, 0.04); k.surface("gloss");
};
const windowOn = (k: Kit, x: number, z: number, yaw: number, garden: boolean) => { // a big window with a sunny view, curtains and a sill
  k.place(x, z, yaw).board(5.4, 5, [0, 6.6, 0.07], (g, W, H) => {
    const s = g.createLinearGradient(0, 0, 0, H); s.addColorStop(0, "#5ab8f4"); s.addColorStop(1, "#d8f2ff"); g.fillStyle = s; g.fillRect(0, 0, W, H);
    g.fillStyle = "#ffffff"; for (const [cx, cy, r] of [[0.25, 0.25, 34], [0.33, 0.22, 44], [0.43, 0.26, 32], [0.75, 0.38, 28], [0.82, 0.35, 36]]) { g.beginPath(); g.arc(cx * W, cy * H, r, 0, 7); g.fill(); }
    if (garden) { g.fillStyle = "#7ed06a"; g.beginPath(); g.ellipse(W * 0.3, H * 1.05, W * 0.6, H * 0.35, 0, 0, 7); g.fill(); g.fillStyle = "#5cbc52"; g.beginPath(); g.ellipse(W * 0.85, H * 1.08, W * 0.5, H * 0.33, 0, 0, 7); g.fill(); g.fillStyle = "#8a5a34"; g.fillRect(W * 0.7, H * 0.55, 18, 90); g.fillStyle = "#3fa648"; for (const [a, b] of [[0.72, 0.5], [0.66, 0.56], [0.78, 0.56]]) { g.beginPath(); g.arc(a * W, b * H, 44, 0, 7); g.fill(); } }
  });
  for (const [w, h, x0, y0] of [[5.9, 0.3, 0, 9.2], [5.9, 0.3, 0, 4.0], [0.3, 5.4, -2.8, 6.6], [0.3, 5.4, 2.8, 6.6], [0.18, 5, 0, 6.6], [5.4, 0.18, 0, 7.4]]) k.box([w, h, 0.26], "#ffffff", [x0, y0, 0.16], undefined, 0.04);
  k.box([6.3, 0.2, 0.9], "#ffffff", [0, 3.9, 0.45]); for (const sx of [-1, 1]) for (let i = 0; i < 4; i++) k.cyl(0.2, 0.26, 5.9, i % 2 ? "#ffb84a" : "#ffc864", [sx * (2.55 + i * 0.32), 6.6, 0.55]); k.cyl(0.08, 0.08, 7.6, "#c98a4e", [0, 9.65, 0.55], [0, 0, Math.PI / 2]);
};
const picture = (n: number) => (g: CanvasRenderingContext2D, W: number, H: number) => { // children's drawings for the classroom wall
  g.fillStyle = "#fffdf4"; g.fillRect(0, 0, W, H); const c = TOY[n % 8]; g.lineWidth = 7; g.lineCap = "round";
  if (n % 4 === 0) { g.fillStyle = "#ffd83a"; g.beginPath(); g.arc(W * 0.75, H * 0.25, H * 0.13, 0, 7); g.fill(); g.fillStyle = c; g.fillRect(W * 0.2, H * 0.5, W * 0.4, H * 0.32); g.fillStyle = "#c84a3a"; g.beginPath(); g.moveTo(W * 0.14, H * 0.5); g.lineTo(W * 0.4, H * 0.25); g.lineTo(W * 0.66, H * 0.5); g.fill(); g.fillStyle = "#5cbc52"; g.fillRect(0, H * 0.82, W, H * 0.18); }
  else if (n % 4 === 1) { for (let i = 0; i < 6; i++) { g.strokeStyle = TOY[i]; g.beginPath(); g.arc(W / 2, H * 0.8, H * (0.6 - i * 0.07), Math.PI, 0); g.stroke(); } }
  else if (n % 4 === 2) { g.fillStyle = c; g.beginPath(); g.ellipse(W / 2, H / 2, W * 0.27, H * 0.2, 0, 0, 7); g.fill(); g.beginPath(); g.moveTo(W * 0.72, H * 0.5); g.lineTo(W * 0.92, H * 0.32); g.lineTo(W * 0.92, H * 0.68); g.fill(); g.fillStyle = "#20242c"; g.beginPath(); g.arc(W * 0.36, H * 0.45, 7, 0, 7); g.fill(); }
  else { g.strokeStyle = "#3fa648"; g.beginPath(); g.moveTo(W / 2, H * 0.9); g.lineTo(W / 2, H * 0.4); g.stroke(); g.fillStyle = c; for (let i = 0; i < 6; i++) { g.beginPath(); g.arc(W / 2 + Math.cos(i * 1.047) * H * 0.15, H * 0.36 + Math.sin(i * 1.047) * H * 0.15, H * 0.1, 0, 7); g.fill(); } g.fillStyle = "#ffd83a"; g.beginPath(); g.arc(W / 2, H * 0.36, H * 0.1, 0, 7); g.fill(); }
};

const DRESS: Record<string, (scene: THREE.Scene, k: Kit, items: Item[], seed: number, giants: [number, number, number][], p: PlaceParams) => Move[]> = {
  funfair: (scene, k, items, seed, giants) => {
    const c = checker("#f6c9a0", "#f9dcb8", "#e0a878"); floor(scene, reliefMaterial(c, fieldFromCanvas(c), { repeat: [130, 130], strength: 0.6, cavity: 0.04, roughness: 0.7 }));
    k.place().surface("matte").box([6.4, 0.06, 90], "#e8586a", [0, 0.02, -24], undefined, 0.02).surface("gloss"); // a red carpet of paving down the middle
    for (let z = -2.5, i = 0; z > -32; z -= 9, i++) { if (giants.some(([, gz, r]) => gz - z < r)) continue; garland(k, 9.6, 13.4, z, i % 2 === 0, i); for (const x of [-9.6, 9.6]) { for (let j = 0; j < 7; j++) k.place().cyl(0.13, 0.13, 1.05, j % 2 ? "#ffffff" : "#e8485a", [x, 6.7 + j * 1.05, z]); k.ball(0.26, "#ffc928", [x, 13.9, z]); } }
    // the gate of the funfair, straight ahead
    k.place(0, -39).surface("gloss"); for (const x of [-8, 8]) k.cyl(0.9, 1.1, 10, "#8a6bff", [x, 5, 0]).striped(1.7, 2.4, ["#ffc928", "#ff4d5e"], [x, 11.2, 0], 12).ball(0.4, "#ffffff", [x, 12.5, 0]); k.box([16, 2.6, 0.7], "#ff4d5e", [0, 9.4, 0], undefined, 0.3).board(14.4, 2, [0, 9.4, 0.4], label("WESOŁE MIASTECZKO", "#ff4d5e", "#fff2a0")).surface("glow"); for (let i = 0; i < 34; i++) for (const y of [8.15, 10.65]) k.ball(0.15, "#fff0b0", [-7.6 + i * 0.46, y, 0.42]); k.surface("gloss");
    return [...items.filter((i) => i[0] === "ferris").map((i, n) => ferris(scene, i, seed + n)), ...items.filter((i) => i[0] === "carousel").map((i, n) => carousel(scene, i, seed + n)), gulls(scene, seed)];
  },
  beach: (scene, k, items, seed) => {
    floor(scene, relief("#e8c07a", "#fbe3ae", 90, 1.2), 900, 440, 0, 188.5); hills(scene, items, ["#6cc46a", "#58b45e", "#84d078"]);
    for (let i = 0; i < 46; i++) { const x = -34 + 68 * hash01(i, 5), z = 8 - 37 * hash01(i, 6); if (Math.abs(x) < 6 && z > -13) continue; k.place(x, z, 360 * hash01(i, 7), 0.6 + 0.6 * hash01(i, 8)).surface("gloss"); if (i % 3) k.ball(0.22, ["#ffb0a0", "#fff2dc", "#ffd0e0"][i % 3], [0, 0.08, 0], [1, 0.45, 0.8]); else for (let j = 0; j < 5; j++) k.box([0.16, 0.1, 0.5], "#ff7a4a", [Math.sin(j * 1.257) * 0.2, 0.07, Math.cos(j * 1.257) * 0.2], [0, j * 1.257, 0], 0.04); }
    for (let i = 0; i < 16; i++) { k.place(-30 + i * 4, -52).ball(0.4, i % 2 ? "#ff4d5e" : "#ffffff", [0, 0.25, 0]); }
    return [sea(scene), gulls(scene, seed)];
  },
  forest: (scene, k, items, seed) => {
    floor(scene, relief("#5aa84a", "#86cc62", 80, 1.4)); hills(scene, items, ["#5cae58", "#4c9e54", "#70bc62"]);
    k.place().surface("matte"); for (let i = 0; i < 30; i++) { const z = 14 - i * 1.7; k.add(new THREE.CylinderGeometry(3 + 0.7 * hash01(i, 3), 3.1, 0.05, 18), "#d9b274", [1.8 * Math.sin(z * 0.11), 0.012 + 0.0006 * i, z], [0, i, 0], [1, 1, 0.8]); } k.surface("gloss"); // a sandy path
    for (let i = 0; i < 260; i++) { const x = -34 + 68 * hash01(i, 15), z = 12 - 52 * hash01(i, 16); if (Math.abs(x - 1.8 * Math.sin(z * 0.11)) < 4.6) continue; k.place(x, z, 360 * hash01(i, 17), 0.7 + 0.6 * hash01(i, 18)); if (i % 3) for (let j = 0; j < 4; j++) k.cyl(0.005, 0.07, 0.75, j % 2 ? "#4c9e3e" : "#6cbc50", [0.13 * j - 0.2, 0.34, 0.1 * (j % 2)], [0, 0, 0.25 - j * 0.17], 5); else k.cyl(0.03, 0.03, 0.6, "#4c9e3e", [0, 0.3, 0], undefined, 5).ball(0.16, TOY[i % 6], [0, 0.65, 0], [1, 0.6, 1]).ball(0.08, "#ffe04a", [0, 0.72, 0]); }
    const fx: Move[] = [gulls(scene, seed, "#f4fbff")];
    for (const [kind, x, z] of items) if (kind === "campfire") { const fl = vfx.get("flame")({ pos: [x, 0.5, z], size: 1.7, light: 7 }, seed); scene.add(fl.object); fx.push((f, cam) => { if (cam) fl.update(f, cam); }); }
    // butterflies over the clearing
    const wing = new THREE.CircleGeometry(0.17, 10), flies = Array.from({ length: 8 }, (_, i) => { const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: TOY[i], side: THREE.DoubleSide, emissive: new THREE.Color(TOY[i]), emissiveIntensity: 0.2 }), a = new THREE.Group(), b = new THREE.Group(); for (const [p, s] of [[a, 1], [b, -1]] as const) { const w = new THREE.Mesh(wing, m); w.rotation.x = -Math.PI / 2; w.position.x = s * 0.16; p.add(w); } g.add(a, b); scene.add(g); return { g, a, b, i }; });
    fx.push((f) => flies.forEach(({ g, a, b, i }) => { const t = f * 0.02 + i * 2; g.position.set((i % 2 ? 1 : -1) * (7.5 + 1.5 * Math.sin(t)), 2.4 + 0.9 * Math.sin(t * 2.3 + i), -2 - i * 1.8 + 1.4 * Math.cos(t * 1.3)); g.rotation.y = t; const w = 0.9 * Math.sin(f * 0.8 + i); a.rotation.z = w; b.rotation.z = -w; }));
    return fx;
  },
  school: (scene, k, _items) => {
    const R = PLACES.school.room!, { canvas, ctx } = makeCanvas(512); // plank floor
    ctx.fillStyle = "#c08a4c"; ctx.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 8; i++) for (let j = -1; j < 3; j++) { const l = 60 + 9 * hash01(i * 5 + j + 9, 3); ctx.fillStyle = `hsl(31, 58%, ${l}%)`; ctx.fillRect(j * 256 + (i % 2) * 128 + 2, i * 64 + 2, 252, 60); }
    room(scene, k, R, { wall: "#f9e2a0", band: "#7accba", trim: "#ffffff", ceiling: "#ffffff", floor: new THREE.MeshPhysicalMaterial({ map: toTexture(canvas, [5, 5]), roughness: 0.4, clearcoat: 0.35 }) });
    k.place(0.6, R.back).surface("gloss").box([11.4, 5.4, 0.22], "#c98a4e", [0, 6.3, 0.12]).board(10.8, 4.8, [0, 6.3, 0.26], (g, W, H) => {
      g.fillStyle = "#2c6a54"; g.fillRect(0, 0, W, H); g.globalAlpha = 0.1; g.fillStyle = "#ffffff"; for (let i = 0; i < 9; i++) { g.beginPath(); g.ellipse(W * hash01(i, 1), H * hash01(i, 2), 150, 34, hash01(i, 3), 0, 7); g.fill(); } g.globalAlpha = 1;
      g.fillStyle = "#fdfdf2"; g.textBaseline = "middle"; g.font = `700 ${H * 0.2}px Arial, sans-serif`; g.fillText("2 + 2 = 4", W * 0.07, H * 0.26); g.font = `700 ${H * 0.13}px Arial, sans-serif`; g.fillStyle = "#ffe27a"; g.fillText("Dzień dobry!", W * 0.07, H * 0.56);
      g.strokeStyle = "#ffb0c4"; g.lineWidth = 6; g.beginPath(); g.arc(W * 0.78, H * 0.36, H * 0.17, 0, 7); g.stroke(); g.beginPath(); g.arc(W * 0.78, H * 0.39, H * 0.09, 0.2, 2.9); g.stroke(); for (const d of [-1, 1]) { g.beginPath(); g.arc(W * 0.78 + d * H * 0.06, H * 0.31, 5, 0, 7); g.stroke(); }
      g.strokeStyle = "#a8e4ff"; g.strokeRect(W * 0.6, H * 0.68, H * 0.17, H * 0.17); g.beginPath(); g.moveTo(W * 0.74, H * 0.85); g.lineTo(W * 0.79, H * 0.67); g.lineTo(W * 0.84, H * 0.85); g.closePath(); g.stroke();
    }).box([10.8, 0.16, 0.5], "#e8b878", [0, 3.62, 0.42]).box([0.5, 0.14, 0.18], "#ffffff", [-2, 3.77, 0.45]).box([0.5, 0.14, 0.18], "#ffb0c4", [-1.2, 3.77, 0.45]).box([0.9, 0.3, 0.35], "#5a6ad8", [2.6, 3.85, 0.45]);
    k.board(1.9, 1.9, [0, 10.35, 0.2], (g, W, H) => { g.fillStyle = "#ff5a5f"; g.beginPath(); g.arc(W / 2, H / 2, W * 0.49, 0, 7); g.fill(); g.fillStyle = "#fffdf4"; g.beginPath(); g.arc(W / 2, H / 2, W * 0.41, 0, 7); g.fill(); g.strokeStyle = "#20242c"; g.lineCap = "round"; g.lineWidth = 9; g.beginPath(); g.moveTo(W * 0.5, H * 0.24); g.lineTo(W / 2, H / 2); g.lineTo(W * 0.66, H * 0.58); g.stroke(); });
    ["A", "B", "C", "D", "E"].forEach((t, i) => k.board(1.1, 1.1, [-12.6 + i * 1.25, 10.3, 0.12], label(t, TOY[i])));
    for (let i = 0; i < 3; i++) k.board(1.9, 1.5, [-13.2 + i * 2.2, 7.6 + (i % 2) * 0.35, 0.1], picture(i)); for (let i = 0; i < 3; i++) k.board(1.9, 1.5, [8.2 + i * 2.3, 8.9 - (i % 2) * 0.35, 0.1], picture(i + 3));
    for (const z of [-8.2, -0.4, 7.4]) windowOn(k, R.left, z, 90, true);
    k.place(R.right, 3, -90); for (let i = 0; i < 8; i++) k.board(2.1, 1.6, [-8 + (i % 4) * 2.6, 6.1 + Math.floor(i / 4) * 2.1, 0.1], picture(i + 2)); k.box([3.4, 7.6, 0.3], "#ffffff", [8.4, 3.8, 0.15]).box([2.9, 7.2, 0.34], "#ff8a2a", [8.4, 3.65, 0.2]).ball(0.18, "#ffd24a", [7.3, 3.5, 0.48]).board(1.4, 1.2, [8.4, 5.6, 0.4], label("1A", "#ffffff", "#ff8a2a"));
    for (let i = 0; i < 9; i++) k.place(-12 + i * 3, 1 + 3 * Math.sin(i * 2)).cyl(0.012, 0.012, 1.8 + 0.4 * (i % 3), "#ffffff", [0, R.height - 1, 0], undefined, 4).box([0.8, 0.8, 0.05], TOY[i % 8], [0, R.height - 2 - 0.2 * (i % 3), 0], [0, i, Math.PI / 4], 0.02);
    return [];
  },
  shop: (scene, k, _items) => {
    const R = PLACES.shop.room!, c = checker("#e2eef4", "#a8d4ea", "#c4d8e2", 4);
    room(scene, k, R, { wall: "#a9dcf4", band: "#ffc83a", trim: "#ff5a5f", ceiling: "#f8fbff", floor: new THREE.MeshPhysicalMaterial({ map: toTexture(c, [5, 5]), roughness: 0.22, clearcoat: 0.6 }) });
    k.place().surface("gloss");
    ([["OWOCE", "#3fcf7a", 7.4, -3], ["PROMOCJA", "#ff4d5e", 0, -13.5], ["SŁODYCZE", "#ff7ac0", -7.4, -7]] as const).forEach(([t, col, x, z]) => { k.place(x, z).box([4.4, 1.3, 0.22], col, [0, 9.4, 0]).board(4.1, 1.05, [0, 9.4, 0.14], label(t, col)).board(4.1, 1.05, [0, 9.4, -0.14], label(t, col), [0, Math.PI, 0]); for (const dx of [-1.7, 1.7]) k.cyl(0.03, 0.03, 3, "#8a98a4", [dx, 11.5, 0]); });
    for (let i = 0; i < 6; i++) { k.place(-4 + (i % 2) * 8, -14 + Math.floor(i / 2) * 6.5); for (let j = 0; j < 3; j++) k.ball(0.45, TOY[(i * 3 + j) % 8], [(j - 1) * 0.6, 11.4 - (j === 1 ? 0 : 0.35), 0], [1, 1.2, 1]); }
    // a pyramid of tins at the end of the aisle
    k.place(0, -14.2); for (let r = 0; r < 5; r++) for (let i = 0; i < 5 - r; i++) { const x = (i - (4 - r) / 2) * 0.86, y = 0.45 + r * 0.9; k.cyl(0.4, 0.4, 0.86, r % 2 ? "#ffc928" : "#ff4d5e", [x, y, 0], undefined, 22).cyl(0.405, 0.405, 0.36, "#fff6e4", [x, y, 0], undefined, 22).cyl(0.36, 0.36, 0.03, "#d8e0e8", [x, y + 0.44, 0], undefined, 22); }
    return [];
  },
  rynek: (scene, k, items, seed, giants) => {
    // a snowy town square on a winter afternoon: snow with a trodden cobble path to the town hall, snowbanks along the houses, flag and lamp garlands
    floor(scene, relief("#d4e2f2", "#f6faff", 70, 0.9)); hills(scene, items, ["#f4f9ff", "#e6f0fc", "#ffffff"]);
    k.place().surface("matte"); for (let i = 0; i < 170; i++) { const z = 14 - 48 * hash01(i, 41), x = -4.5 + 9 * hash01(i, 42); k.add(new THREE.CylinderGeometry(0.45 + 0.25 * hash01(i, 43), 0.6, 0.05, 7), ["#c8b8a8", "#b8a898", "#d0c0ae"][i % 3], [x, 0.012 + i * 0.0001, z], [0, i, 0], [1.2, 1, 0.9]); } k.surface("gloss");
    for (let i = 0; i < 30; i++) { const sd = i % 2 ? 1 : -1; k.place(sd * (17.2 + 1.2 * hash01(i, 51)), 10 - i * 1.6, 0, 1).surface("matte").ball(1, "#fbfdff", [0, 0, 0], [1.5, 0.5 + 0.35 * hash01(i, 52), 1.2]); } k.surface("gloss");
    for (let z = -2.5, i = 0; z > -30; z -= 9, i++) if (!giants.some(([, gz, r]) => gz - z < r)) garland(k, 9.6, 9.4, z, i % 2 === 1, i);
    return [snowfall(scene, seed), gulls(scene, seed, "#2a2e3a")];
  },
  podworko: (scene, k, items, seed, giants) => {
    // polnoc (26.12.2026): a snowy courtyard of tenements on New Year's Eve: trodden paths round the big tree, snowbanks along the walls,
    // strings of little lamps hung between the houses, snow falling
    floor(scene, relief("#c8d6ea", "#f2f7ff", 70, 0.9));
    k.place().surface("matte"); for (let i = 0; i < 160; i++) { const a = (i / 160) * Math.PI * 2, r = 7.2 + 0.8 * hash01(i, 61); k.add(new THREE.CylinderGeometry(0.5 + 0.3 * hash01(i, 62), 0.7, 0.05, 9), ["#b8c4d4", "#c8d0dc", "#aebccc"][i % 3], [Math.cos(a) * r, 0.012 + 0.0001 * i, -27 + Math.sin(a) * r], [0, i, 0], [1, 1, 0.8]); }
    for (let i = 0; i < 90; i++) { const z = 14 - 36 * hash01(i, 63), x = -3 + 6 * hash01(i, 64); k.add(new THREE.CylinderGeometry(0.45 + 0.25 * hash01(i, 65), 0.6, 0.05, 8), ["#bcc8d8", "#c8d2de"][i % 2], [x, 0.014 + 0.0001 * i, z], [0, i, 0], [1, 1, 0.8]); }
    for (let i = 0; i < 40; i++) { const sd = i % 2 ? 1 : -1; k.place(sd * (17.4 + 1.0 * hash01(i, 66)), 12 - i * 1.4, 0, 1).surface("matte").ball(1, "#fbfdff", [0, 0, 0], [1.5, 0.5 + 0.35 * hash01(i, 67), 1.2]); }
    for (let i = 0; i < 14; i++) k.place(-20 + i * 3.1, -40.6 - 0.6 * hash01(i, 68), 0, 1).surface("matte").ball(1, "#fbfdff", [0, 0, 0], [1.6, 0.55, 1.1]);
    k.surface("gloss");
    for (const [z, y, i] of [[-4.5, 10.4, 0], [-15.5, 11.2, 1], [-38.5, 11.6, 2]] as const) if (!giants.some(([, gz, r]) => gz - z < r)) garland(k, 17.6, y, z, true, i);
    void items;
    return [snowfall(scene, seed)];
  },
  zimowaUlica: (scene, k, items, seed, giants) => {
    // kac (28.12.2026): a sunny winter morning on a street of colourful little houses, doors facing the street; a trodden brick lane
    // down the middle, snowbanks along the houses between the doors, flag garlands over the road, white hills at both ends
    floor(scene, relief("#d4e2f2", "#f8fbff", 70, 0.9)); hills(scene, items, ["#f4f9ff", "#e6f0fc", "#ffffff"]);
    k.place().surface("matte"); for (let i = 0; i < 220; i++) { const z = 30 - 85 * hash01(i, 71), x = -5 + 10 * hash01(i, 72); k.add(new THREE.CylinderGeometry(0.45 + 0.25 * hash01(i, 73), 0.6, 0.05, 7), ["#c89a86", "#b88a76", "#d0aa94"][i % 3], [x, 0.012 + i * 0.0001, z], [0, i, 0], [1.2, 1, 0.9]); }
    const doors = items.filter((it) => it[0] === "snowHouse" && Math.abs(it[1]) === 17).map((it) => it[2]);
    for (let i = 0; i < 44; i++) { const sd = i % 2 ? 1 : -1, z = 22 - Math.floor(i / 2) * 3.2 - 1.1 * hash01(i, 74); if (doors.some((dz) => Math.abs(dz - z) < 2.6)) continue; k.place(sd * (12.0 + 0.4 * hash01(i, 75)), z, 0, 1).ball(1, "#fbfdff", [0, 0, 0], [0.9, 0.45 + 0.3 * hash01(i, 76), 1.3]); }
    k.surface("gloss");
    for (let z = 3.5, i = 0; z > -45; z -= 10, i++) if (!giants.some(([, gz, r]) => Math.abs(gz - z) < r)) garland(k, 11.8, 9.2, z, i % 2 === 1, i);
    return [snowfall(scene, seed), gulls(scene, seed, "#2a2e3a")];
  },
  blokowisko: (scene, k, _items, seed, _giants, p) => {
    // sylwester78 (30.12.2026): prefab blocks on a winter night, a trodden street, drifts along it, heavy snowfall
    floor(scene, relief("#b8c8e4", "#eef4ff", 70, 0.9));
    k.place().surface("matte");
    if (!p.zaspa && !p.tory) for (let i = 0; i < 160; i++) { const z = 24 - 66 * hash01(i, 81), x = -5 + 10 * hash01(i, 82); k.add(new THREE.CylinderGeometry(0.4 + 0.3 * hash01(i, 83), 0.6, 0.05, 8), ["#aab8d0", "#bcc8dc"][i % 2], [x, 0.014 + 0.0001 * i, z], [0, i, 0], [1, 1, 0.8]); }
    for (let i = 0; i < 60; i++) { const sd = i % 2 ? 1 : -1; k.place(sd * (12.6 + 1.6 * hash01(i, 84)), 16 - i * 0.95, 0, 1).surface("matte").ball(1, "#f6faff", [0, 0, 0], [1.9, 0.7 + 0.7 * hash01(i, 85), 1.5]); }
    k.place();
    if (p.tory) for (const x of [-3.4, -0.9, 0.9, 3.4]) { k.surface("gloss").box([0.2, 0.16, 120], "#5a6274", [x, 0.08, -20], undefined, 0.04); }
    if (p.tory) { for (let i = 0; i < 40; i++) k.surface("matte").box([7.8, 0.05, 0.5], "#a8b4c8", [0, 0.03, 20 - i * 2], undefined, 0.02); for (const z of [-6, -26, -46]) k.surface("gloss").cyl(0.16, 0.2, 13, "#4a5468", [-7.6, 6.5, z]).cyl(0.08, 0.08, 8, "#4a5468", [-3.7, 12.4, z], [0, 0, Math.PI / 2]); for (const x of [-2.15, 2.15]) k.box([0.05, 0.05, 120], "#2a3040", [x, 11.6, -20], undefined, 0.01); }
    if (p.zaspa) { // a rolling surface of deep snow with a furrow the walkers have ploughed
      const g = new THREE.PlaneGeometry(44, 90, 88, 180).rotateX(-Math.PI / 2), q = g.attributes.position as THREE.BufferAttribute;
      for (let i = 0; i < q.count; i++) { const x = q.getX(i), z = q.getZ(i); q.setY(i, p.zaspa * (1 + 0.13 * Math.sin(x * 0.55 + z * 0.23) + 0.1 * Math.sin(z * 0.6 - x * 0.31)) + 0.03 * hash01(i, 5)); }
      g.computeVertexNormals(); const o = new THREE.Mesh(g, std({ color: "#eaf1ff" })); o.position.set(0, 0, -18); o.receiveShadow = true; o.castShadow = true; scene.add(o);
    }
    k.surface("gloss");
    return [snowfall(scene, seed), snowfall(scene, seed + 40)];
  },
  mieszkanie: (scene, k, _items, seed, _giants, p) => {
    const R = PLACES.mieszkanie.room!, old = seed % 2 === 0, { canvas, ctx } = makeCanvas(512); // herringbone-like parquet
    for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { ctx.fillStyle = `hsl(27, 52%, ${44 + 9 * hash01(x * 9 + y, 3)}%)`; ctx.fillRect(x * 64, y * 64, 64, 64); ctx.strokeStyle = "rgba(60,30,10,.35)"; for (let j = 1; j < 4; j++) { ctx.beginPath(); if ((x + y) % 2) { ctx.moveTo(x * 64 + j * 16, y * 64); ctx.lineTo(x * 64 + j * 16, y * 64 + 64); } else { ctx.moveTo(x * 64, y * 64 + j * 16); ctx.lineTo(x * 64 + 64, y * 64 + j * 16); } ctx.stroke(); } }
    room(scene, k, R, { wall: old ? "#c9d6a8" : "#f0b868", band: old ? "#a8b888" : "#d88a42", trim: "#fff2dc", ceiling: "#f6ecdc", floor: new THREE.MeshPhysicalMaterial({ map: toTexture(canvas, [4, 4]), roughness: 0.4, clearcoat: 0.4 }) });
    // seventies wallpaper: big soft circles above the band
    k.place(0, R.back).surface("matte"); for (let i = 0; i < 11; i++) for (let j = 0; j < 3; j++) { const x = -10 + i * 2, y = 4.5 + j * 1.9 + (i % 2) * 0.95; if (y < R.height - 0.7) k.cyl(0.72, 0.72, 0.02, old ? "#b4c690" : "#e8984a", [x, y, 0.02], [Math.PI / 2, 0, 0]).cyl(0.42, 0.42, 0.02, old ? "#dce6c0" : "#ffd89a", [x, y, 0.035], [Math.PI / 2, 0, 0]); }
    k.surface("gloss");
    // the window: night and snow outside, a drift on the sill
    k.place(R.right, -1, -90).board(6, 4.6, [0, 5.6, 0.07], (g, W, H) => { g.fillStyle = "#1c2a6a"; g.fillRect(0, 0, W, H); g.fillStyle = "#31407e"; g.fillRect(W * 0.1, H * 0.3, W * 0.35, H); g.fillRect(W * 0.58, H * 0.18, W * 0.3, H); g.fillStyle = "#ffd98a"; for (let i = 0; i < 22; i++) g.fillRect(W * (i % 2 ? 0.13 : 0.61) + (i % 5) * W * 0.055, H * 0.36 + Math.floor(i / 5) * H * 0.13, W * 0.03, H * 0.06); g.fillStyle = "#ffffff"; for (let i = 0; i < 90; i++) { g.beginPath(); g.arc(W * hash01(i, 1), H * hash01(i, 2), 3 + 4 * hash01(i, 3), 0, 7); g.fill(); } g.beginPath(); g.ellipse(W / 2, H * 1.04, W * 0.6, H * 0.16, 0, 0, 7); g.fill(); });
    for (const [w, h, x, y] of [[6.5, 0.3, 0, 8.0], [6.7, 0.35, 0, 3.2], [0.3, 5, -3.1, 5.6], [0.3, 5, 3.1, 5.6], [0.2, 4.6, 0, 5.6]]) k.box([w, h, 0.3], "#ffffff", [x, y, 0.18], undefined, 0.04);
    for (const d of [-1, 1]) for (let i = 0; i < 4; i++) k.box([0.4, 5.8, 0.22], old ? "#e8d8b0" : "#c84a2e", [d * (3.0 + i * 0.36), 5.6, 0.42 + (i % 2) * 0.08], undefined, 0.1);
    // the front door in the back wall, right of the wall unit: shut, or open on a cold blue staircase
    k.place(5.0, R.back); k.box([3.9, 7.0, 0.2], "#fff2dc", [0, 3.5, 0.06]);
    if (p.drzwi) { k.surface("glow").box([3.2, 6.5, 0.1], "#6f8fd0", [0, 3.3, 0.14], undefined, 0.01).surface("gloss"); k.box([0.2, 6.5, 3.1], "#8a4a26", [1.72, 3.3, 1.7], [0, 0.12, 0], 0.04).ball(0.17, "#ffd24a", [1.42, 3.3, 2.9]); }
    else { k.box([3.2, 6.5, 0.2], "#8a4a26", [0, 3.3, 0.16], undefined, 0.05).ball(0.18, "#ffd24a", [-1.2, 3.3, 0.36]).cyl(0.12, 0.12, 0.08, "#ffd24a", [0, 5.0, 0.28], [Math.PI / 2, 0, 0]); for (const y of [1.7, 4.4]) for (const x of [-0.7, 0.7]) k.box([1.0, 2.0, 0.06], "#9c5a30", [x, y, 0.28], undefined, 0.02); }
    // wall clock over the door side
    const [gh, gm] = p.godz ?? [22, 10]; k.place(1.7, R.back).cyl(0.95, 0.95, 0.16, "#8a4a26", [0, 7.3, 0.1], [Math.PI / 2, 0, 0], 30).cyl(0.8, 0.8, 0.06, "#fffaf0", [0, 7.3, 0.2], [Math.PI / 2, 0, 0], 30);
    for (const [a, l, w] of [[((gh % 12) + gm / 60) / 12, 0.42, 0.11], [gm / 60, 0.64, 0.08]]) { const t = a * 2 * Math.PI; k.box([w, l, 0.05], "#20242c", [Math.sin(t) * l * 0.5, 7.3 + Math.cos(t) * l * 0.5, 0.26], [0, 0, -t], 0.01); }
    // paper chains and a lamp
    if (!old) for (let c = 0; c < 2; c++) for (let i = 0; i <= 30; i++) { const u = (i / 30) * 2 - 1; k.place(0, R.back + 1.2 + c * 6).ball(0.17, TOY[i % 6], [u * 10.6, 9.2 - 1.3 * (1 - u * u), 0], [1, 1.2, 0.5]); }
    k.place(0, -3).cyl(0.04, 0.04, 1.4, "#5a4030", [0, 8.9, 0]).cyl(0.5, 1.3, 0.9, "#ff9a3a", [0, 7.9, 0]).surface("glow").ball(0.4, "#fff2c0", [0, 7.5, 0]).surface("gloss");
    k.place(0.2, -4.4).surface("matte").box([10, 0.05, 7.5], old ? "#8a5a4a" : "#b8402e", [0, 0.04, 0], undefined, 0.02).box([9, 0.06, 6.5], old ? "#b88a6a" : "#e8b860", [0, 0.05, 0], undefined, 0.02).box([8, 0.07, 5.5], old ? "#8a5a4a" : "#b8402e", [0, 0.06, 0], undefined, 0.02).surface("gloss");
    return [];
  },
  winter: (scene, k, items, seed, giants) => {
    floor(scene, relief("#cfdff2", "#f4f9ff", 70, 0.9)); hills(scene, items, ["#f4f9ff", "#e6f0fc", "#ffffff"]);
    k.place().surface("matte"); for (let i = 0; i < 150; i++) { const z = 14 - 50 * hash01(i, 21), x = -5.5 + 11 * hash01(i, 22); k.add(new THREE.CylinderGeometry(0.5 + 0.3 * hash01(i, 23), 0.7, 0.05, 9), ["#c8d2de", "#d8c8b8", "#bcc8d8"][i % 3], [x, 0.012 + i * 0.0001, z], [0, i, 0], [1.2, 1, 0.8]); } k.surface("gloss"); // trodden stones showing through
    for (let i = 0; i < 34; i++) { const s = i % 2 ? 1 : -1; k.place(s * (15.5 + 1.6 * hash01(i, 31)), 10 - i * 1.45, 0, 1).surface("matte").ball(1, "#fbfdff", [0, 0, 0], [1.6, 0.55 + 0.4 * hash01(i, 32), 1.3]); } k.surface("gloss");
    for (let z = -5.5, i = 0; z > -30; z -= 9, i++) if (!giants.some(([, gz, r]) => gz - z < r)) garland(k, 9.6, 8.6, z, true, i);
    return [snowfall(scene, seed)];
  },
};
const MOVING = ["ferris", "carousel", "hill"];
export const buildPlace = (name: string, scene: THREE.Scene, p: PlaceParams): Vfx[] => {
  const k = new Kit(), items = [...placeItems(name, p), ...(p.extra ?? [])], sd = p.seed ?? 0;
  items.forEach((it, i) => { if (!MOVING.includes(it[0])) { k.place(it[1], it[2], it[3], it[4]).surface("gloss"); PROPS[it[0]](k, i + sd); } });
  const moves = DRESS[name](scene, k, items, sd + 1, p.giants ?? [], p); scene.add(k.bake());
  const update = (f: number, camera?: THREE.PerspectiveCamera) => moves.forEach((m) => m(f, camera)); update(0);
  return [{ object: new THREE.Group(), update }];
};
