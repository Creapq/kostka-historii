// The furniture of the places (places.ts): each function draws one prop at the current place of the kit, front to +z,
// standing on y = 0. Sizes must match the footprints in params/places.json, because scene_check.py and the extras use those.
import * as THREE from "three";
import { hash01 } from "../core/rng";
import { Kit, label, type V3 } from "./placeKit";

export const TOY = ["#ff4d5e", "#ffc928", "#2fa8ff", "#3fcf7a", "#ff7ac0", "#8a6bff", "#ff8a2a", "#22c3c3"];
const WOOD = "#c98a4e", DARKWOOD = "#8a5a34", CREAM = "#fff6e4", IRON = "#3a4048", PI = Math.PI;
type Prop = (k: Kit, seed: number) => void;
const pick = (seed: number, n = 1) => TOY[Math.floor(hash01(n * 13 + 1, seed) * TOY.length)];
const h = (n: number, seed: number) => hash01(n, seed);

const tree = (k: Kit, s: number, greens: string[]) => {
  k.surface("matte").cyl(0.35, 0.6, 5, "#7a5236", [0, 2.5, 0]); k.surface("gloss");
  for (let i = 0; i < 8; i++) { const a = i * 0.9 + s, r = i ? 1.5 : 0; k.ball(1.7 + 0.5 * h(i, s), greens[i % greens.length], [Math.cos(a) * r, 6.4 + (i ? h(i + 9, s) * 1.6 : 2.0), Math.sin(a) * r]); }
};
const pine = (k: Kit, s: number, snow: boolean) => {
  k.surface("matte").cyl(0.35, 0.5, 2.4, "#6e4a30", [0, 1.2, 0]); k.surface("gloss");
  const g = snow ? ["#2f7d5a", "#3a8f66"] : ["#2f8a4a", "#3ba05a", "#267a42"];
  for (let i = 0; i < 4; i++) {
    const r = 3.1 - i * 0.68, y = 3.0 + i * 1.95;
    k.cyl(0.35 * (3 - i) / 3 + 0.02, r, 2.7, g[(i + Math.floor(h(3, s) * 3)) % g.length], [0, y, 0], [0, i * 0.4, 0], 14);
    if (snow) k.cyl(0.02 + 0.33 * (3 - i) / 3, r * 0.68, 1.75, "#f7fbff", [0, y + 0.56, 0], [0, i * 0.4, 0], 14);
  }
};
const lamp = (k: Kit, snow: boolean) => {
  const c = snow ? "#2c3440" : "#e8485a";
  k.cyl(0.11, 0.17, 6, c, [0, 3, 0]).cyl(0.3, 0.4, 0.6, c, [0, 0.3, 0]).ball(0.2, "#ffd24a", [0, 6.0, 0]);
  k.surface("glow"); for (let i = 0; i < 3; i++) k.ball(0.36, "#fff0c0", [Math.cos(i * 2.1) * 0.62, 6.35, Math.sin(i * 2.1) * 0.62]); k.surface("gloss");
  for (let i = 0; i < 3; i++) { k.cyl(0.05, 0.05, 0.7, c, [Math.cos(i * 2.1) * 0.3, 6.05, Math.sin(i * 2.1) * 0.3], [0, -i * 2.1, 1.35]); if (snow) k.ball(0.33, "#ffffff", [Math.cos(i * 2.1) * 0.62, 6.62, Math.sin(i * 2.1) * 0.62], [1, 0.45, 1]); }
};
const bench: Prop = (k) => {
  for (let i = 0; i < 3; i++) k.box([2.9, 0.12, 0.26], WOOD, [0, 0.9, -0.28 + i * 0.3]);
  for (let i = 0; i < 2; i++) k.box([2.9, 0.28, 0.1], WOOD, [0, 1.25 + i * 0.36, -0.46]);
  for (const x of [-1.2, 1.2]) k.box([0.14, 0.9, 0.85], IRON, [x, 0.45, 0]).box([0.14, 0.9, 0.12], IRON, [x, 1.3, -0.56]);
};
const flowerTub: Prop = (k, s) => {
  k.cyl(0.8, 0.6, 0.95, pick(s), [0, 0.48, 0]);
  for (let i = 0; i < 7; i++) { const a = i * 0.9, r = i ? 0.45 : 0; k.ball(0.42, "#4cb848", [Math.cos(a) * r, 1.15, Math.sin(a) * r]); }
  for (let i = 0; i < 12; i++) { const a = i * 2.4, r = 0.2 + 0.5 * h(i, s); k.ball(0.15, TOY[i % 6], [Math.cos(a) * r, 1.55 + 0.2 * (1 - r), Math.sin(a) * r]); }
};
/** a counter under a striped roof: funfair stand or Christmas booth */
const STALLS = ["LODY", "WATA CUKROWA", "GOFRY", "NAGRODY", "LEMONIADA", "RZUTKI"], XMAS = ["PIERNIKI", "KAKAO", "BOMBKI", "PREZENTY", "CZAPKI"], RYNEK = ["PĄCZKI", "CZAPKI", "JABŁKA", "KAKAO", "LAMPIONY", "SZALIKI"];
const goods = (k: Kit, s: number, kind: number, y: number, z: number) => {
  for (let i = 0; i < 6; i++) {
    const x = -1.85 + i * 0.74, c = TOY[(i + s) % 8];
    if (kind % 3 === 0) k.cyl(0.02, 0.2, 0.55, "#e8b060", [x, y + 0.28, z], [PI, 0, 0], 12).ball(0.25, c, [x, y + 0.68, z]);
    else if (kind % 3 === 1) k.cyl(0.03, 0.03, 0.8, CREAM, [x, y + 0.4, z]).ball(0.34, i % 2 ? "#ffb0d8" : "#a8dcff", [x, y + 0.95, z], [1, 1.25, 1]);
    else k.ball(0.28, c, [x, y + 0.28, z]).ball(0.19, c, [x, y + 0.65, z]).ball(0.08, c, [x - 0.14, y + 0.82, z]).ball(0.08, c, [x + 0.14, y + 0.82, z]);
  }
};
const stall = (xmas: boolean, names?: string[]): Prop => (k, s) => {
  const c = xmas ? ["#d8283c", "#1f8a50", "#c8862a"][s % 3] : TOY[s % 8], w = xmas ? DARKWOOD : CREAM, y = 4.75;
  k.box([4.6, 1.5, 1.0], xmas ? WOOD : c, [0, 0.76, 0.85]).box([4.8, 0.16, 1.25], CREAM, [0, 1.6, 0.85]);
  for (let i = 0; i < 7; i++) k.box([0.3, 1.2, 0.06], xmas ? "#dca066" : i % 2 ? CREAM : c, [-1.95 + i * 0.65, 0.76, 1.38], undefined, 0.02);
  for (const x of [-2.2, 2.2]) for (const z of [-1.2, 1.2]) k.box([0.2, y, 0.2], w, [x, y / 2, z]);
  k.box([4.4, 3.6, 0.14], xmas ? WOOD : "#ffe9bd", [0, 2.2, -1.2]).box([4.0, 0.12, 0.7], w, [0, 2.7, -0.8]);
  goods(k, s, s, 1.68, 0.95); goods(k, s + 3, s + 1, 2.76, -0.8);
  if (xmas) { // a snowy gable roof
    for (const d of [-1, 1]) k.box([5.6, 0.22, 2.35], DARKWOOD, [0, y + 0.62, d * 0.93], [d * 0.62, 0, 0]).box([5.8, 0.36, 2.3], "#fbfdff", [0, y + 0.9, d * 0.95], [d * 0.62, 0, 0], 0.16);
    k.surface("glow"); for (let i = 0; i < 12; i++) k.ball(0.11, ["#ffd860", "#ff6a5a", "#7fe08a", "#7ac8ff"][i % 4], [-2.5 + i * 0.455, y - 0.18 - 0.14 * Math.sin(i * 1.05) ** 2, 2.0]); k.surface("gloss");
  } else {
    for (let i = 0; i < 8; i++) k.box([0.66, 0.1, 3.9], i % 2 ? CREAM : c, [-2.31 + i * 0.66, y + 0.55, 0.3], [0.3, 0, 0], 0.03).cyl(0.33, 0.33, 0.1, i % 2 ? CREAM : c, [-2.31 + i * 0.66, y - 0.05, 2.14], [PI / 2 + 0.05, 0, 0], 16);
    k.surface("glow"); for (let i = 0; i < 9; i++) k.ball(0.1, "#fff0b0", [-2.4 + i * 0.6, y - 0.44, 2.2]); k.surface("gloss");
  }
  k.board(3.6, 0.85, [0, y + (xmas ? -0.62 : 1.65), xmas ? 1.42 : 1.6], label((names ?? (xmas ? XMAS : STALLS))[s % (names ? names.length : xmas ? 5 : 6)], c)).box([3.8, 1.0, 0.12], CREAM, [0, y + (xmas ? -0.62 : 1.65), xmas ? 1.33 : 1.5], undefined, 0.05);
};
const hut: Prop = (k, s) => {
  const c = TOY[s % 8];
  k.box([4.4, 4.6, 4.4], c, [0, 2.7, 0]).box([4.7, 0.4, 5.2], WOOD, [0, 0.25, 0.2]);
  for (let i = 0; i < 6; i++) k.box([0.36, 4.5, 0.06], CREAM, [-1.83 + i * 0.73, 2.7, 2.22], undefined, 0.02);
  k.box([1.7, 3.3, 0.16], CREAM, [0, 2.15, 2.3]).box([1.35, 3.0, 0.16], TOY[(s + 3) % 8], [0, 2.1, 2.36]).ball(0.12, "#ffd24a", [0.45, 2.1, 2.5]);
  for (const d of [-1, 1]) k.box([3.5, 0.25, 5.3], d > 0 ? CREAM : "#fbe3b4", [d * 1.3, 5.75, 0.1], [0, 0, -d * 0.62]);
  k.add(tri(4.3, 1.55), c, [0, 4.95, 2.12]).add(tri(4.3, 1.55), c, [0, 4.95, -2.12]);
};
const tri = (w: number, hh: number) => new THREE.ExtrudeGeometry(new THREE.Shape([new THREE.Vector2(-w / 2, 0), new THREE.Vector2(w / 2, 0), new THREE.Vector2(0, hh)]), { depth: 0.08, bevelEnabled: false });
/** one palm leaf: a folded blade that arches out along +z and droops, its edge cut into fingers */
let FROND: THREE.BufferGeometry | null = null;
const frond = () => {
  if (FROND) return FROND;
  const N = 22, pos: number[] = [], P = (u: number): V3 => [0, 1.25 * Math.sin(u * 2.3) - 2.5 * u * u * u, 4.7 * u - 0.7 * u * u], half = (u: number) => 0.12 + 0.95 * Math.sin(Math.min(1, u * 1.05 + 0.1) * PI) ** 0.7;
  for (let i = 0; i < N; i++) for (const d of [-1, 1]) {
    const u0 = i / N, u1 = (i + 1) / N, a = P(u0), b = P(u1), w = half((u0 + u1) / 2), tip: V3 = [d * w, b[1] - 0.42 * w, b[2] + 0.35], t0: V3 = [d * w * 0.72, a[1] - 0.26 * w, a[2] + 0.12];
    const f = d > 0 ? [a, t0, b, t0, tip, b] : [a, b, t0, t0, b, tip]; for (const q of f) pos.push(...q);
  }
  FROND = new THREE.BufferGeometry(); FROND.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); FROND.computeVertexNormals();
  return FROND;
};
const books = (k: Kit, s: number, y: number, z: number, w: number) => { let x = -w / 2, i = 0; while (x < w / 2 - 0.2) { const t = 0.16 + 0.16 * h(i, s), hh = 0.75 + 0.35 * h(i + 40, s); k.box([t - 0.02, hh, 0.7], TOY[Math.floor(h(i + 80, s) * 8)], [x + t / 2, y + hh / 2, z], undefined, 0.03); x += t; i++; } };
/** a row of packets, tins and bottles on one board of a shop shelf */
const packets = (k: Kit, s: number, y: number, z: number, w: number) => {
  let x = -w / 2 + 0.1, i = 0;
  while (x < w / 2 - 0.5) {
    const kind = Math.floor(h(i, s) * 3), c = TOY[Math.floor(h(i + 50, s) * 8)], c2 = TOY[Math.floor(h(i + 90, s) * 8)], n = 2 + Math.floor(h(i + 20, s) * 2);
    for (let j = 0; j < n && x < w / 2 - 0.45; j++) {
      if (kind === 0) { k.box([0.5, 0.95, 0.4], c, [x + 0.27, y + 0.48, z], undefined, 0.05).box([0.36, 0.36, 0.04], CREAM, [x + 0.27, y + 0.55, z + 0.21], undefined, 0.01); x += 0.56; }
      else if (kind === 1) { k.cyl(0.24, 0.24, 0.66, c, [x + 0.26, y + 0.33, z], undefined, 14).cyl(0.245, 0.245, 0.26, c2, [x + 0.26, y + 0.33, z], undefined, 14); x += 0.54; }
      else { k.cyl(0.2, 0.22, 0.7, c, [x + 0.24, y + 0.35, z], undefined, 14).cyl(0.08, 0.18, 0.3, c, [x + 0.24, y + 0.85, z], undefined, 12).cyl(0.1, 0.1, 0.12, CREAM, [x + 0.24, y + 1.05, z], undefined, 10); x += 0.5; }
    }
    x += 0.12; i++;
  }
};

/** a three-storey tenement 10 wide and 8 deep: coloured plaster, cream cornices with snow, 3 x 3 lit windows with curtains and sills,
 *  a door with a wreath; `clock` = an attic over the cornice with a big round clock face (no hands: a story draws its own, centre x 0, y 16.6, z 4.36) */
const tenement = (k: Kit, s: number, clock: boolean) => {
  const c = ["#f2a65a", "#e8705a", "#7ab8d8", "#8ac48a", "#f0cf7a", "#d88ab0", "#b49ae8"][s % 7], H = 13.2, D = 4;
  k.box([10, H, 8], c, [0, H / 2, 0]).box([10.4, 0.5, 8.4], CREAM, [0, H + 0.25, 0]).box([10.3, 0.4, 8.3], "#fbfdff", [0, H + 0.7, 0], undefined, 0.16).box([10.2, 1.0, 8.2], "#c8b8a8", [0, 0.5, 0]);
  for (const y of [4.6, 8.9]) k.box([10.2, 0.25, 8.2], CREAM, [0, y, 0]);
  const curtain = ["#e8303c", "#2fa8ff", "#3fcf7a", "#ff7ac0", "#ffc928"][s % 5];
  for (const [x, y] of [[-3.2, 2.6], [3.2, 2.6], [-3.2, 6.7], [0, 6.7], [3.2, 6.7], [-3.2, 11], [0, 11], [3.2, 11]] as [number, number][]) {
    const lit = h(Math.round(x * 3 + y * 7), s) > 0.18;
    k.box([2.0, 2.5, 0.2], CREAM, [x, y, D + 0.05]);
    k.surface("glow").box([1.6, 2.1, 0.12], lit ? (h(Math.round(x + y), s + 3) > 0.5 ? "#ffdf90" : "#ffc878") : "#3a4a78", [x, y, D + 0.12], undefined, 0.02).surface("gloss");
    if (lit) for (const d of [-1, 1]) k.box([0.42, 2.0, 0.08], curtain, [x + d * 0.6, y, D + 0.22], undefined, 0.02);
    k.box([0.1, 2.1, 0.08], CREAM, [x, y + 0.0, D + 0.24], undefined, 0.02).box([2.3, 0.26, 0.55], "#ffffff", [x, y - 1.32, D + 0.3], undefined, 0.12);
  }
  k.box([2.2, 3.6, 0.3], ["#3a6a8a", "#8a3a3a", "#3a7a5a"][s % 3], [0, 2.0, D + 0.1]).box([2.7, 4.0, 0.2], CREAM, [0, 2.1, D + 0.02]).ball(0.13, "#ffd24a", [0.7, 1.9, D + 0.32]).add(new THREE.TorusGeometry(0.5, 0.16, 10, 20), "#2f8a52", [0, 3.0, D + 0.36]).ball(0.13, "#e8303c", [0, 2.52, D + 0.5]);
  if (clock) {
    k.box([6, 5.6, 1.2], c, [0, H + 3.4, D - 0.7]).box([6.4, 0.45, 1.5], CREAM, [0, H + 6.3, D - 0.7]).box([6.3, 0.35, 1.45], "#fbfdff", [0, H + 6.65, D - 0.7], undefined, 0.14);
    k.cyl(2.35, 2.35, 0.24, "#20242c", [0, 16.6, D + 0.0], [PI / 2, 0, 0], 40);
    k.board(4.4, 4.4, [0, 16.6, D + 0.16], (g, W, Hh) => {
      g.fillStyle = "#fffaf0"; g.beginPath(); g.arc(W / 2, Hh / 2, W * 0.49, 0, 7); g.fill(); g.strokeStyle = "#c89a3a"; g.lineWidth = W * 0.03; g.stroke();
      g.fillStyle = "#20242c"; for (let i = 0; i < 12; i++) { const a = (i * PI) / 6; g.beginPath(); g.arc(W / 2 + Math.sin(a) * W * 0.4, Hh / 2 - Math.cos(a) * W * 0.4, i % 3 ? W * 0.02 : W * 0.04, 0, 7); g.fill(); }
      g.fillStyle = "#c89a3a"; g.font = `700 ${W * 0.09}px Arial, sans-serif`; g.textAlign = "center"; g.fillText("XII", W / 2, Hh * 0.27);
    });
  }
};

export const PROPS: Record<string, Prop> = {

  // --- rynek (town square in winter): a town hall with a clock tower, small Christmas trees in pots
  townHall: (k, s) => {
    const wall = ["#f2c46a", "#e88a6a", "#8ec4e0"][s % 3], H = 13;
    k.box([18, H, 8], wall, [0, H / 2, 0]).box([18.6, 0.6, 8.6], CREAM, [0, H + 0.3, 0]).box([18.4, 1.2, 8.4], "#c8b8a0", [0, 0.6, 0]);
    for (const x of [-6.6, -3.3, 3.3, 6.6]) for (const y of [4.2, 9.2]) { k.box([2.0, 2.8, 0.2], CREAM, [x, y, 4.04]); k.surface("glow").box([1.6, 2.4, 0.12], "#ffdf90", [x, y, 4.12], undefined, 0.02).surface("gloss").box([0.12, 2.4, 0.1], CREAM, [x, y, 4.2], undefined, 0.02).box([2.3, 0.26, 0.5], "#ffffff", [x, y - 1.5, 4.3], undefined, 0.12); }
    k.box([3.4, 5.2, 0.3], "#7a4a2e", [0, 2.6, 4.1]).box([4.2, 0.5, 0.5], CREAM, [0, 5.4, 4.2]).ball(0.15, "#ffd24a", [0.9, 2.6, 4.3]);
    for (const d of [-1, 1]) k.box([19.6, 0.45, 5.6], "#b04a3a", [0, H + 2.0, d * 2.15], [d * 0.62, 0, 0]).box([19.8, 0.55, 5.4], "#fbfdff", [0, H + 2.35, d * 2.2], [d * 0.62, 0, 0], 0.22);
    // the tower: from the roof up, the clock face looks at the square (+z)
    k.box([6, 14, 6], wall, [0, H + 7, 0.6]).box([6.6, 0.6, 6.6], CREAM, [0, H + 14.3, 0.6]).box([6.4, 0.6, 6.4], CREAM, [0, H + 3.2, 0.6]);
    k.cyl(0.01, 4.8, 6.5, "#2f7d5a", [0, H + 17.9, 0.6], undefined, 4).ball(0.45, "#ffd24a", [0, H + 21.4, 0.6]);
    k.cyl(2.45, 2.45, 0.3, "#20242c", [0, H + 8.6, 3.66], [Math.PI / 2, 0, 0], 40);
    k.board(4.6, 4.6, [0, H + 8.6, 3.84], (g, W, Hh) => {
      g.fillStyle = "#fffaf0"; g.beginPath(); g.arc(W / 2, Hh / 2, W * 0.49, 0, 7); g.fill(); g.strokeStyle = "#20242c"; g.lineWidth = W * 0.03; g.stroke();
      g.fillStyle = "#20242c"; for (let i = 0; i < 12; i++) { const a = (i * Math.PI) / 6; g.beginPath(); g.arc(W / 2 + Math.sin(a) * W * 0.4, Hh / 2 - Math.cos(a) * W * 0.4, i % 3 ? W * 0.018 : W * 0.035, 0, 7); g.fill(); }
      g.lineCap = "round"; g.lineWidth = W * 0.045; g.beginPath(); g.moveTo(W / 2, Hh / 2); g.lineTo(W / 2, Hh * 0.17); g.stroke(); g.lineWidth = W * 0.055; g.beginPath(); g.moveTo(W / 2, Hh / 2); g.lineTo(W * 0.72, Hh * 0.38); g.stroke();
      g.fillStyle = "#e8303c"; g.beginPath(); g.arc(W / 2, Hh / 2, W * 0.04, 0, 7); g.fill();
    });
    void s;
  },
  potPine: (k, s) => {
    k.cyl(0.85, 0.65, 1.1, pick(s), [0, 0.55, 0]).cyl(0.78, 0.78, 0.1, "#fbfdff", [0, 1.1, 0]);
    for (let i = 0; i < 3; i++) { const r = 1.25 - i * 0.33, y = 1.9 + i * 1.0; k.cyl(0.02 + 0.12 * (2 - i), r, 1.4, i % 2 ? "#2f8a52" : "#267a48", [0, y, 0], [0, i, 0], 14).cyl(0.02 + 0.1 * (2 - i), r * 0.62, 0.8, "#f7fbff", [0, y + 0.35, 0], [0, i, 0], 14); for (let j = 0; j < 5; j++) { const a = j * 1.257 + i; k.ball(0.13, TOY[(j + i + s) % 8], [Math.cos(a) * r * 0.85, y - 0.55, Math.sin(a) * r * 0.85]); } }
    k.ball(0.22, "#ffd24a", [0, 4.45, 0]);
  },
  stall: stall(false), xmasStall: stall(true), squareStall: stall(false, RYNEK), bench, flowerTub, beachHut: hut,
  bulbLamp: (k) => lamp(k, false), snowLamp: (k) => lamp(k, true),
  pine: (k, s) => pine(k, s, false), snowPine: (k, s) => pine(k, s, true),
  tree: (k, s) => tree(k, s, s % 5 === 0 ? ["#f0a030", "#e8882a"] : ["#58b848", "#48a53e", "#6cc858"]),
  bush: (k, s) => { for (let i = 0; i < 6; i++) k.ball(0.75 + 0.3 * h(i, s), i % 2 ? "#4fae46" : "#62c052", [Math.cos(i * 1.1) * (i ? 0.75 : 0), 0.55 + 0.35 * h(i + 7, s), Math.sin(i * 1.1) * (i ? 0.75 : 0)]); for (let i = 0; i < 9; i++) k.ball(0.13, TOY[(i + s) % 5], [Math.cos(i * 2.4) * 1.1, 1.15 + 0.4 * h(i, s), Math.sin(i * 2.4) * 1.1]); },
  hill: (k, s) => { k.surface("matte").ball(14, "#ffffff", [0, -4, 0], [1.6, 0.72, 1.1]).surface("gloss"); void s; },
  // --- funfair
  circus: (k, s) => {
    const c = [TOY[(s % 2) * 2], CREAM];
    for (let i = 0; i < 24; i++) k.add(new THREE.CylinderGeometry(10, 10.4, 7, 1, 1, true, (i * PI) / 12, PI / 12), c[i % 2], [0, 3.5, 0]);
    k.striped(11, 7, c, [0, 10.5, 0], 24, 3).striped(3, 5.5, c, [0, 16.7, 0], 24).cyl(0.12, 0.12, 4, CREAM, [0, 21, 0]).box([2.2, 1.2, 0.1], "#ffc928", [1.15, 22.2, 0], undefined, 0.03);
    k.box([4.6, 5.6, 0.5], "#ffc928", [0, 2.8, 10.35]).box([3.6, 5, 0.5], "#5a2038", [0, 2.5, 10.6]).board(5.6, 1.3, [0, 6.7, 11.35], label("CYRK", "#8a6bff"));
  },
  popcorn: (k) => {
    k.box([2.1, 1.5, 1.4], "#e8344a", [0, 1.35, 0]).box([2.3, 0.14, 1.6], CREAM, [0, 2.15, 0]).box([1.7, 1.0, 1.0], "#ffe9a0", [0, 2.65, 0]);
    for (const x of [-0.95, 0.95]) for (const z of [-0.62, 0.62]) k.cyl(0.06, 0.06, 1.7, "#ffc928", [x, 3.0, z]);
    for (let i = 0; i < 34; i++) k.ball(0.17, i % 3 ? "#fff6d8" : "#ffe28a", [-0.75 + 1.5 * h(i, 3), 3.1 + 0.35 * h(i, 5), -0.42 + 0.84 * h(i, 7)]);
    k.box([2.4, 0.35, 1.7], "#e8344a", [0, 3.95, 0], undefined, 0.15).board(2, 0.55, [0, 1.45, 0.73], label("POPCORN", "#e8344a", "#ffe28a"));
    for (const x of [-1.1, 1.1]) k.add(new THREE.TorusGeometry(0.55, 0.09, 8, 24), "#ffc928", [x, 0.64, 0.3], [0, PI / 2, 0]).cyl(0.1, 0.1, 0.2, "#ffc928", [x, 0.64, 0.3], [0, 0, PI / 2]);
  },
  balloons: (k, s) => { k.cyl(0.45, 0.5, 0.5, pick(s), [0, 0.25, 0]).cyl(0.05, 0.05, 4.2, CREAM, [0, 2.4, 0]); for (let i = 0; i < 13; i++) { const a = i * 2.4, r = 0.25 + 0.95 * Math.sqrt(i / 13), y = 6.2 - r * 0.9 + 0.5 * h(i, s); k.ball(0.55, TOY[i % 8], [Math.cos(a) * r, y, Math.sin(a) * r], [1, 1.18, 1]).cyl(0.012, 0.012, y - 4, "#ffffff", [Math.cos(a) * r * 0.5, (y + 3.9) / 2, Math.sin(a) * r * 0.5], [Math.sin(a) * r / (y - 3.4), 0, -Math.cos(a) * r / (y - 3.4)], 4); } },
  booth: (k) => { k.box([3.4, 4.4, 2.8], "#2fa8ff", [0, 2.2, 0]).box([2.2, 1.7, 0.2], "#fff2c0", [0, 2.9, 1.36]).box([2.7, 0.18, 0.8], CREAM, [0, 1.95, 1.6]).striped(2.9, 1.9, ["#ffc928", CREAM], [0, 5.35, 0], 16).ball(0.28, "#ff4d5e", [0, 6.4, 0]).board(2.8, 0.7, [0, 4.02, 1.47], label("BILETY", "#ff4d5e")); },
  // --- beach
  palm: (k, s) => {
    k.surface("matte"); let x = 0; for (let i = 0; i < 9; i++) { x += 0.035 * i; k.cyl(0.3 - i * 0.012, 0.4 - i * 0.014, 0.98, i % 2 ? "#a87848" : "#b98855", [x, 0.45 + i * 0.86, 0], [0, i, -0.05 * i / 2]); } k.surface("gloss");
    for (let i = 0; i < 11; i++) k.add(frond(), i % 2 ? "#3fae4a" : "#5cc85c", [x, 8.35 + (i % 2) * 0.22, 0], [0, (i * 2 * PI) / 11 + s, 0], [1, 1, 0.92 + 0.2 * h(i, s)]);
    for (let i = 0; i < 3; i++) k.ball(0.32, "#7a4a28", [x + Math.cos(i * 2.1) * 0.42, 7.85, Math.sin(i * 2.1) * 0.42]);
  },
  parasolTowel: (k, s) => {
    const c = pick(s), d = pick(s, 5); k.cyl(0.07, 0.07, 4.6, CREAM, [0.9, 2.3, -1.2]).striped(2.3, 1.2, [c, CREAM], [0.9, 4.6, -1.2], 12).ball(0.13, c, [0.9, 5.25, -1.2]);
    for (let i = 0; i < 6; i++) k.box([1.6, 0.06, 0.6], i % 2 ? CREAM : d, [-0.7, 0.06, -1.5 + i * 0.6], undefined, 0.02);
    k.ball(0.5, "#ffffff", [1.2, 0.5, 0.9]); for (let i = 0; i < 3; i++) k.ball(0.5, TOY[(s + i * 2) % 8], [1.2, 0.5, 0.9], [1.012, 1.012, 0.34]); k.cyl(0.32, 0.24, 0.6, d, [0.35, 0.3, 1.5]).box([0.09, 0.9, 0.09], "#ffc928", [0.4, 0.75, 1.5], [0, 0, 0.3], 0.02);
  },
  lifeguard: (k) => { for (const x of [-1.3, 1.3]) for (const z of [-1.3, 1.3]) k.box([0.28, 3.6, 0.28], CREAM, [x, 1.8, z]); k.box([3.4, 0.25, 3.4], "#ff5a4a", [0, 3.6, 0]).box([2.8, 2.6, 2.3], "#ffc928", [0, 5.0, -0.4]).box([1.9, 1.1, 0.2], "#a8e0ff", [0, 5.3, 0.72]).box([3.6, 0.3, 3.4], "#ff5a4a", [0, 6.6, -0.2], [0.12, 0, 0]).cyl(0.06, 0.06, 2.4, CREAM, [1.4, 7.8, -1]).box([1.3, 0.8, 0.06], "#ff3a3a", [0.72, 8.5, -1], undefined, 0.02).add(new THREE.TorusGeometry(0.5, 0.18, 10, 22), "#ff5a4a", [0, 4.2, 0.95]); for (let i = 0; i < 5; i++) k.box([1.2, 0.12, 0.3], WOOD, [0, 0.6 + i * 0.65, 2.0 - i * 0.12]); for (const x of [-0.62, 0.62]) k.box([0.12, 3.7, 0.16], WOOD, [x, 1.8, 1.78], [-0.18, 0, 0]); },
  sandcastle: (k) => { const c = "#f2cf86", d = "#e8bf70"; k.surface("matte").cyl(1.2, 1.35, 0.5, d, [0, 0.25, 0]).box([1.3, 0.9, 1.3], c, [0, 0.9, 0]); for (const [x, z] of [[-0.75, -0.75], [0.75, -0.75], [-0.75, 0.75], [0.75, 0.75]]) k.cyl(0.3, 0.36, 1.3, c, [x, 1.0, z]).cyl(0.01, 0.36, 0.5, d, [x, 1.88, z]); k.cyl(0.3, 0.36, 0.7, c, [0, 1.6, 0]).surface("gloss").cyl(0.02, 0.02, 0.8, CREAM, [0, 2.2, 0]).box([0.4, 0.26, 0.03], "#ff4d5e", [0.2, 2.45, 0], undefined, 0.01); },
  surfboards: (k, s) => { for (let i = 0; i < 3; i++) { const c = TOY[(s + i * 3) % 8]; k.ball(1, c, [-1.1 + i * 1.1, 2.4, 0], [0.48, 2.5, 0.09]).ball(1, CREAM, [-1.1 + i * 1.1, 2.4, 0.02], [0.13, 2.42, 0.1]); } k.box([3.4, 0.16, 0.2], WOOD, [0, 1.4, -0.2]).box([0.16, 1.4, 0.2], WOOD, [-1.5, 0.7, -0.25]).box([0.16, 1.4, 0.2], WOOD, [1.5, 0.7, -0.25]); },
  beachBar: (k, s) => { for (const x of [-3.6, 3.6]) for (const z of [-1.8, 1.8]) k.cyl(0.16, 0.18, 4.8, "#b98855", [x, 2.4, z]); for (let i = 0; i < 14; i++) k.cyl(0.24, 0.24, 1.6, i % 2 ? "#d8a864" : "#c89450", [-3.2 + i * 0.49, 0.8, 1.7]); k.box([7.6, 0.2, 1.3], CREAM, [0, 1.7, 1.7]).box([7, 3.8, 0.2], "#22c3c3", [0, 2, -1.7]).box([6.6, 0.14, 0.7], WOOD, [0, 2.9, -1.3]); goods(k, s, 2, 2.98, -1.3); goods(k, s, 0, 1.82, 1.6); k.surface("matte"); for (const d of [-1, 1]) for (let i = 0; i < 4; i++) k.box([8.8, 0.5, 1.1], i % 2 ? "#e0b86a" : "#d0a452", [0, 6.45 - i * 0.5, d * (0.45 + i * 0.68)], [d * 0.62, 0, 0], 0.16); k.surface("gloss").board(4.2, 1, [0, 4.55, 2.45], label("SOKI", "#ff8a2a")); },
  lighthouse: (k) => { for (let i = 0; i < 6; i++) k.cyl(2.9 - i * 0.24, 3.14 - i * 0.24, 4, i % 2 ? CREAM : "#ff4d5e", [0, 2 + i * 4, 0], undefined, 28); k.cyl(2.6, 2.6, 0.4, IRON, [0, 24.2, 0], undefined, 28).cyl(1.3, 1.3, 2.6, "#fff0a8", [0, 25.7, 0]).cyl(0.1, 2.1, 2.2, "#ff4d5e", [0, 28.1, 0]).ball(0.3, "#ffc928", [0, 29.3, 0]).cyl(5, 6, 1.2, "#b8a890", [0, 0.3, 0], undefined, 12); },
  boat: (k, s) => { const c = pick(s); k.ball(1, c, [0, 0.3, 0], [3.6, 1.1, 1.3]).box([5.6, 0.2, 1.9], WOOD, [0, 1.0, 0]).cyl(0.1, 0.12, 8, WOOD, [0, 4.8, 0]).add(tri(4.2, 6.6), CREAM, [1.6, 1.9, 0]).add(tri(2.4, 5), pick(s, 4), [-1.7, 1.9, 0]); },
  // --- forest
  tent: (k, s) => { const c = pick(s), L = 5.6; for (const d of [-1, 1]) k.box([4.9, 0.14, L], d > 0 ? c : c, [d * 1.35, 2.05, 0], [0, 0, -d * 0.98], 0.05); k.add(tri(5.3, 3.9), CREAM, [0, 0.05, -L / 2 + 0.1]).add(tri(5.2, 3.8), "#ffe3a0", [0, 0.05, L / 2 - 0.5]).add(tri(2.2, 3.1), "#5a4a70", [0, 0.05, L / 2 - 0.36]).box([0.16, 0.16, L + 0.4], CREAM, [0, 4.15, 0]); for (const x of [-2.75, 2.75]) for (const z of [-2.6, 2.6]) k.cyl(0.07, 0.07, 0.5, IRON, [x, 0.2, z]); },
  log: (k) => { k.surface("matte").cyl(0.55, 0.55, 4.2, "#8a5e3c", [0, 0.52, 0], [0, 0, PI / 2]).surface("gloss"); for (const x of [-1, 1]) k.cyl(0.47, 0.47, 0.06, "#e8c088", [x * 2.11, 0.52, 0], [0, 0, PI / 2]).cyl(0.25, 0.25, 0.08, "#d0a068", [x * 2.115, 0.52, 0], [0, 0, PI / 2]); },
  campfire: (k) => { k.surface("matte"); for (let i = 0; i < 10; i++) k.ball(0.34, i % 2 ? "#a0a0a8" : "#84848e", [Math.cos(i * 0.628) * 1.15, 0.2, Math.sin(i * 0.628) * 1.15], [1, 0.8, 1]); for (let i = 0; i < 5; i++) k.cyl(0.13, 0.15, 1.7, "#6e4a30", [Math.cos(i * 1.257) * 0.35, 0.6, Math.sin(i * 1.257) * 0.35], [Math.sin(i * 1.257) * -0.7, 0, Math.cos(i * 1.257) * 0.7]); k.surface("gloss"); },
  mushroom: (k) => { k.cyl(0.2, 0.28, 0.9, CREAM, [0, 0.45, 0]).ball(0.62, "#e8303c", [0, 0.9, 0], [1, 0.75, 1]); for (let i = 0; i < 7; i++) k.ball(0.1, "#ffffff", [Math.cos(i * 0.9) * (i ? 0.42 : 0), i ? 1.22 : 1.36, Math.sin(i * 0.9) * (i ? 0.42 : 0)]); },
  rock: (k, s) => { k.surface("matte").ball(1.2, "#9aa0aa", [0, 0.5, 0], [1.1, 0.85, 0.9]).ball(0.75, "#868d98", [0.9, 0.3, 0.4], [1, 0.8, 1]).ball(0.6, "#6fae5a", [-0.2, 1.2, 0], [1.1, 0.35, 0.9]).surface("gloss"); void s; },
  signpost: (k) => { k.cyl(0.14, 0.17, 4.8, DARKWOOD, [0, 2.4, 0]); for (const [y, t, r] of [[4.2, "JEZIORO", 0.2], [3.4, "SZCZYT", -0.25]] as const) k.box([2.5, 0.65, 0.14], WOOD, [0, y, 0.2], [0, r, 0]).board(2.3, 0.5, [Math.sin(r) * 0.09, y, 0.2 + 0.085], label(t, WOOD), [0, r, 0]); },
  cabin: (k) => { for (let i = 0; i < 8; i++) k.cyl(0.36, 0.36, 11, i % 2 ? "#a8703e" : "#b87e48", [0, 0.4 + i * 0.68, 3.7], [0, 0, PI / 2]).cyl(0.36, 0.36, 8, i % 2 ? "#a8703e" : "#b87e48", [5.2, 0.4 + i * 0.68, 0], [PI / 2, 0, 0]).cyl(0.36, 0.36, 8, i % 2 ? "#a8703e" : "#b87e48", [-5.2, 0.4 + i * 0.68, 0], [PI / 2, 0, 0]); k.box([2.2, 4, 0.3], "#3a8a6a", [0, 2.05, 4.05]).ball(0.14, "#ffd24a", [0.75, 2, 4.28]); for (const x of [-3.3, 3.3]) k.box([2.1, 1.9, 0.3], CREAM, [x, 3, 4.0]).box([1.7, 1.5, 0.3], "#ffe9a0", [x, 3, 4.06]).box([0.12, 1.5, 0.1], CREAM, [x, 3, 4.24], undefined, 0.02).box([2.2, 0.5, 0.6], "#e8485a", [x, 1.8, 4.3]); for (const d of [-1, 1]) k.box([12.6, 0.4, 6.3], "#d8553e", [0, 7.6, d * 2.35], [d * 0.72, 0, 0]); for (const x of [-5.2, 5.2]) k.add(tri(7.6, 3.7), "#b87e48", [x, 5.5, 0], [0, PI / 2, 0]); k.box([1.3, 4, 1.3], "#a0a0a8", [3.4, 9, -1.4]); },
  // --- school
  desk: (k, s) => { k.box([3.7, 0.18, 1.7], "#f2c880", [0, 2.35, -0.6]).box([3.4, 0.5, 1.4], "#e8b868", [0, 2.0, -0.6]); for (const x of [-1.6, 1.6]) for (const z of [-1.25, 0.05]) k.cyl(0.08, 0.08, 2.3, IRON, [x, 1.15, z]); for (const x of [-0.95, 0.95]) { const c = TOY[(s + (x > 0 ? 3 : 0)) % 8]; k.box([1.3, 0.16, 1.1], c, [x, 1.4, 1.05]).box([1.3, 1.0, 0.14], c, [x, 2.2, 1.6]); for (const dx of [-0.5, 0.5]) for (const z of [0.6, 1.55]) k.cyl(0.05, 0.05, 1.4, IRON, [x + dx, 0.7, z]); k.box([0.8, 0.09, 1.05], TOY[(s + (x > 0 ? 5 : 1)) % 8], [x, 2.5, -0.6], [0, 0.15 * x, 0], 0.02).box([0.78, 0.05, 1.0], CREAM, [x, 2.56, -0.58], [0, 0.15 * x + 0.05, 0], 0.01).cyl(0.04, 0.04, 0.7, "#ffc928", [x + 0.55, 2.5, -0.5], [PI / 2, 0, 0.4], 6); } },
  teacherDesk: (k, s) => { k.box([5.2, 0.22, 2.1], "#c98a4e", [0, 3.0, 0]).box([4.8, 2.8, 0.2], "#b87840", [0, 1.45, 0.75]).box([1.3, 2.8, 1.8], "#b87840", [-1.75, 1.45, 0]).box([1.3, 2.8, 1.8], "#b87840", [1.75, 1.45, 0]); for (let i = 0; i < 4; i++) k.box([1.3, 0.24, 0.95], TOY[(s + i) % 8], [-1.6 + 0.05 * i, 3.25 + i * 0.25, 0], [0, i * 0.12, 0], 0.04); k.ball(0.28, "#e8303c", [0.3, 3.38, 0.3]).cyl(0.03, 0.03, 0.2, DARKWOOD, [0.3, 3.7, 0.3], undefined, 6).cyl(0.24, 0.2, 0.55, "#2fa8ff", [1.6, 3.4, 0.2]); for (let i = 0; i < 5; i++) k.cyl(0.035, 0.035, 0.8, TOY[i], [1.52 + 0.04 * i, 3.75, 0.2], [0, 0, 0.2 - i * 0.1], 6); },
  bookshelf: (k, s) => { k.box([4.3, 7.2, 0.16], WOOD, [0, 3.6, -0.55]); for (const x of [-2.1, 2.1]) k.box([0.18, 7.2, 1.25], WOOD, [x, 3.6, 0]); for (let i = 0; i < 5; i++) { k.box([4.1, 0.16, 1.2], WOOD, [0, 0.2 + i * 1.72, 0]); if (i < 4) books(k, s + i * 7, 0.29 + i * 1.72, 0.05, 3.9); } },
  globe: (k) => { k.cyl(0.6, 0.7, 0.25, DARKWOOD, [0, 0.13, 0]).cyl(0.12, 0.16, 2, DARKWOOD, [0, 1.2, 0]).ball(0.95, "#3a9cf0", [0, 3.2, 0]); for (let i = 0; i < 9; i++) { const a = i * 2.4, y = -0.75 + i * 0.18, r = Math.sqrt(1 - y * y) * 0.62; k.ball(0.42, i % 2 ? "#5cc058" : "#7ad06a", [Math.cos(a) * r, 3.2 + y * 0.62, Math.sin(a) * r]); } k.add(new THREE.TorusGeometry(1.08, 0.06, 8, 30, PI * 1.1), "#ffc928", [0, 3.2, 0], [0, 0, -1.9]); },
  plant: (k, s) => { k.cyl(0.75, 0.55, 1.2, pick(s), [0, 0.6, 0]).cyl(0.68, 0.68, 0.1, "#6e4a30", [0, 1.18, 0]); for (let i = 0; i < 12; i++) { const a = i * 2.4; k.ball(0.95, i % 2 ? "#3fae4a" : "#58c458", [Math.cos(a) * 0.45, 1.9 + (i % 6) * 0.35, Math.sin(a) * 0.45], [0.24, 1.0, 0.24]); } },
  lockers: (k, s) => { for (let i = 0; i < 4; i++) { const c = TOY[(s + i) % 8], x = -1.92 + i * 1.28; k.box([1.24, 7, 1.3], c, [x, 3.55, 0]); for (let j = 0; j < 3; j++) k.box([0.7, 0.08, 0.04], CREAM, [x, 6.2 - j * 0.22, 0.67], undefined, 0.01); k.ball(0.1, "#ffd24a", [x + 0.42, 3.5, 0.7]); } },
  // --- shop
  shelf: (k, s) => { k.box([7.2, 0.5, 2.1], "#f4f7fa", [0, 0.25, 0]).box([7.2, 6.2, 0.14], "#dfe8f0", [0, 3.1, 0]); for (const x of [-3.6, 3.6]) k.box([0.14, 6.3, 2.1], "#ffc928", [x, 3.15, 0]); for (let i = 0; i < 4; i++) for (const d of [-1, 1]) { const y = 0.5 + i * 1.5; k.box([7.1, 0.1, 0.95], "#ffffff", [0, y, d * 0.53]).box([7.1, 0.2, 0.05], TOY[(s + 1) % 8], [0, y, d * 1.03], undefined, 0.01); packets(k, s + i * 11 + d, y + 0.06, d * 0.55, 6.9); } },
  wallShelf: (k, s) => { k.box([7.1, 7.8, 0.14], "#dfe8f0", [0, 3.9, -0.75]); for (const x of [-3.55, 3.55]) k.box([0.14, 7.8, 1.6], "#2fa8ff", [x, 3.9, 0]); for (let i = 0; i < 5; i++) { const y = 0.3 + i * 1.5; k.box([7.0, 0.12, 1.5], "#ffffff", [0, y, 0]).box([7.0, 0.22, 0.05], TOY[(s + i) % 8], [0, y, 0.78], undefined, 0.01); packets(k, s + i * 17, y + 0.07, 0.35, 6.8); } },
  fridge: (k, s) => { k.box([4.4, 8, 1.7], "#eef4f8", [0, 4, -0.05]).box([4.5, 1.1, 1.8], "#2fa8ff", [0, 7.6, 0]).board(3.6, 0.8, [0, 7.6, 0.92], label("ZIMNE", "#2fa8ff")); k.surface("glow").box([3.9, 6.1, 0.05], "#e6f6ff", [0, 3.7, 0.81]).surface("gloss"); for (let i = 0; i < 4; i++) { k.box([3.9, 0.08, 0.55], "#cfe2ee", [0, 0.8 + i * 1.5, 1.05 - 0.2]); packets(k, s + i * 5, 0.85 + i * 1.5, 0.92, 3.8); } for (const x of [-2.02, 0, 2.02]) k.box([0.14, 6.2, 0.24], "#b8c8d4", [x, 3.75, 1.0]); },
  crates: (k, s) => { for (let j = 0; j < 2; j++) for (let i = 0; i < 3; i++) { const x = -1.42 + i * 1.42, y = 0.95 + (1 - j) * 0.65, z = -0.6 + j * 1.2, c = ["#ff4a38", "#ffb020", "#6cc83c", "#ffe04a", "#a04ad0", "#ff8a2a"][(i + j * 3 + s) % 6]; k.box([1.34, 0.5, 1.12], WOOD, [x, y, z], [0.12, 0, 0]).box([1.3, y - 0.2, 0.9], DARKWOOD, [x, (y - 0.2) / 2, z], undefined, 0.03); for (let n = 0; n < 12; n++) k.ball(0.2, c, [x - 0.45 + (n % 4) * 0.3, y + 0.32 + 0.05 * h(n, s), z - 0.33 + Math.floor(n / 4) * 0.33]); } },
  checkout: (k) => { k.box([2.3, 2.6, 5.8], "#ff5a5f", [0, 1.35, 0]).box([1.6, 0.1, 3.6], "#2a2e36", [0, 2.72, 0.8]).box([2.4, 0.18, 1.9], CREAM, [0, 2.72, -1.95]).box([0.9, 0.9, 0.2], "#2a2e36", [0, 3.4, -1.7], [-0.2, 0.3, 0]); k.surface("glow").box([0.74, 0.7, 0.04], "#a8f0ff", [0.04, 3.42, -1.58], [-0.2, 0.3, 0]).surface("gloss"); packets(k, 5, 2.78, 0.4, 1.4); k.cyl(0.07, 0.07, 3.4, IRON, [0.95, 4.2, -2.5]).box([1.3, 0.8, 0.3], "#3fcf7a", [0.95, 5.9, -2.5]).board(1.1, 0.7, [0.95, 5.9, -2.33], label("1", "#3fcf7a")); },
  cart: (k, s) => { for (let i = 0; i < 4; i++) k.box([1.7, 0.07, 2.4], "#c0ccd6", [0, 1.3 + i * 0.42, 0.1], undefined, 0.02); for (const x of [-0.85, 0.85]) for (let i = 0; i < 6; i++) k.cyl(0.035, 0.035, 1.4, "#c0ccd6", [x, 1.95, -1.05 + i * 0.46], undefined, 6); k.box([1.8, 0.14, 0.14], "#ff5a5f", [0, 2.95, -1.4]); for (const [x, z] of [[-0.7, -0.9], [0.7, -0.9], [-0.7, 1.1], [0.7, 1.1]]) k.cyl(0.2, 0.2, 0.14, "#2a2e36", [x, 0.2, z], [0, 0, PI / 2]).cyl(0.05, 0.05, 1.1, "#c0ccd6", [x, 0.75, z], undefined, 6); for (let i = 0; i < 7; i++) k.box([0.5, 0.7, 0.5], TOY[(i + s) % 8], [-0.5 + (i % 3) * 0.5, 2.0 + 0.35 * h(i, s), -0.7 + Math.floor(i / 3) * 0.7], [h(i, 3) * 0.5, i, 0]); },
  // --- winter
  xmasTree: (k) => {
    k.surface("matte").cyl(0.9, 1.1, 2.6, "#6e4a30", [0, 1.3, 0]).surface("gloss");
    for (let i = 0; i < 6; i++) { const r = 5.4 - i * 0.82, y = 4.2 + i * 2.7; k.cyl(0.25 + (5 - i) * 0.17, r, 4.0, i % 2 ? "#2f8a52" : "#267a48", [0, y, 0], [0, i * 0.3, 0], 20); for (let j = 0; j < 12 - i; j++) { const a = (j * 2 * PI) / (12 - i) + i; k.ball(0.36, TOY[(j + i * 3) % 8], [Math.cos(a) * r * 0.97, y - 1.9, Math.sin(a) * r * 0.97]); k.surface("glow").ball(0.15, "#fff0a0", [Math.cos(a + 0.25) * r * 0.62, y - 0.42, Math.sin(a + 0.25) * r * 0.62]).surface("gloss"); } }
    k.surface("glow"); for (let i = 0; i < 5; i++) k.cyl(0.01, 0.42, 1.5, "#ffd84a", [Math.sin(i * 1.257) * 0.7, 20.4 + Math.cos(i * 1.257) * 0.7, 0], [0, 0, -i * 1.257], 4); k.ball(0.5, "#ffd84a", [0, 20.4, 0]).surface("gloss");
  },
  snowman: (k, s) => { const w = "#fbfdff", c = pick(s); k.ball(1.2, w, [0, 1.05, 0]).ball(0.88, w, [0, 2.65, 0]).ball(0.64, w, [0, 3.85, 0]).cyl(0.01, 0.12, 0.7, "#ff8a2a", [0, 3.85, 0.9], [PI / 2, 0, 0]); for (const x of [-0.22, 0.22]) k.ball(0.09, "#20242c", [x, 4.05, 0.58]); for (let i = 0; i < 5; i++) k.ball(0.055, "#20242c", [-0.24 + i * 0.12, 3.6 + 0.04 * (i - 2) ** 2, 0.59]); for (let i = 0; i < 3; i++) k.ball(0.09, "#20242c", [0, 3.05 - i * 0.35, 0.8 + i * 0.05]); k.add(new THREE.TorusGeometry(0.6, 0.17, 10, 24), c, [0, 3.3, 0], [PI / 2, 0, 0]).box([0.3, 1.0, 0.14], c, [0.35, 2.85, 0.82], [0.2, 0, 0.1]).cyl(0.72, 0.72, 0.09, "#2a2e3a", [0, 4.35, 0]).cyl(0.46, 0.46, 0.75, "#2a2e3a", [0, 4.75, 0]).cyl(0.47, 0.47, 0.16, c, [0, 4.5, 0]); for (const d of [-1, 1]) k.cyl(0.05, 0.07, 1.5, DARKWOOD, [d * 1.3, 3.0, 0], [0, 0, -d * 1.05], 6); },
  sled: (k) => { for (const x of [-0.6, 0.6]) k.box([0.12, 0.16, 3], "#e8303c", [x, 0.12, 0]).add(new THREE.TorusGeometry(0.4, 0.07, 8, 12, PI / 2), "#e8303c", [x, 0.5, 1.45], [0, -PI / 2, -PI / 2]).box([0.1, 0.6, 0.1], IRON, [x, 0.4, -0.9]).box([0.1, 0.6, 0.1], IRON, [x, 0.4, 0.9]); for (let i = 0; i < 4; i++) k.box([0.36, 0.12, 2.6], WOOD, [-0.6 + i * 0.4, 0.75, 0]); },
  gifts: (k, s) => { for (const [x, z, a, y0, i] of [[-0.55, 0, 1.1, 0, 0], [0.65, 0.2, 0.9, 0, 1], [0, -0.5, 1.0, 0, 2], [-0.35, 0, 0.7, 1.1, 3]] as const) { const c = TOY[(s + i * 2) % 8], d = TOY[(s + i * 2 + 1) % 8]; k.box([a, a, a], c, [x, y0 + a / 2, z]).box([a + 0.04, a + 0.03, 0.2], d, [x, y0 + a / 2, z], undefined, 0.02).box([0.2, a + 0.03, a + 0.04], d, [x, y0 + a / 2, z], undefined, 0.02).ball(0.17, d, [x - 0.15, y0 + a + 0.1, z]).ball(0.17, d, [x + 0.15, y0 + a + 0.1, z]); } },
  // --- podworko (polnoc, 26.12.2026): a courtyard of tall tenements at night, snow on the cornices, warm lit windows with curtains
  kamienica: (k, s) => tenement(k, s, false),
  zegarDom: (k, s) => tenement(k, s, true),
  snowHouse: (k, s) => {
    const c = ["#f2a65a", "#e8705a", "#7ab8d8", "#8ac48a", "#f0cf7a", "#d88ab0"][s % 6], hh = 8.5;
    k.box([9.4, hh, 8.4], c, [0, hh / 2, 0]).box([2, 3.8, 0.3], ["#3a6a8a", "#8a3a3a", "#3a7a5a"][s % 3], [0, 1.95, 4.25]).box([2.5, 4.2, 0.2], CREAM, [0, 2.1, 4.2]).ball(0.13, "#ffd24a", [0.65, 1.95, 4.45]).add(new THREE.TorusGeometry(0.5, 0.16, 10, 20), "#2f8a52", [0, 2.9, 4.45]).ball(0.13, "#e8303c", [0, 2.42, 4.6]);
    for (const [x, y] of [[-3.1, 2.4], [3.1, 2.4], [-3.1, 6.2], [0, 6.2], [3.1, 6.2]] as V3[] | [number, number][]) { k.box([2.0, 2.2, 0.2], CREAM, [x, y, 4.22]); k.surface("glow").box([1.6, 1.8, 0.14], "#ffdf90", [x, y, 4.3], undefined, 0.02).surface("gloss").box([0.12, 1.8, 0.1], CREAM, [x, y, 4.4], undefined, 0.02).box([1.6, 0.12, 0.1], CREAM, [x, y + 0.2, 4.4], undefined, 0.02).box([2.2, 0.26, 0.55], "#ffffff", [x, y - 1.1, 4.4], undefined, 0.12); }
    k.add(tri(9.3, 5), c, [0, hh, 4.0]).add(tri(9.3, 5), c, [0, hh, -4.1]);
    for (const d of [-1, 1]) k.box([7.6, 0.4, 9.4], "#9a4a3a", [d * 2.55, hh + 2.45, 0], [0, 0, -d * 0.82]).box([7.5, 0.6, 9.7], "#fbfdff", [d * 2.75, hh + 2.95, 0], [0, 0, -d * 0.82], 0.28);
    k.box([1.3, 3.4, 1.3], "#b06a50", [2.8, hh + 4.6, -1]).box([1.6, 0.4, 1.6], "#ffffff", [2.8, hh + 6.4, -1], undefined, 0.18);
  },
  // --- sylwester78 (30.12.2026): a Warsaw estate of prefab blocks in the winter of 1978, and a flat of that time. raw() = plain boxes, cheap
  blok: (k, s) => {
    const W = 24, H = 25, D = 5, raw = (sz: V3, c: string, at: V3) => k.add(new THREE.BoxGeometry(...sz), c, at), panel = ["#c9d0dc", "#d8d2c6", "#c4cfd4"][s % 3], accent = ["#e08a4a", "#5a9ac8", "#7ab07a", "#d8b04a"][s % 4];
    k.surface("matte").box([W, H, D * 2], panel, [0, H / 2, 0]).surface("gloss");
    for (let f = 0; f < 7; f++) {
      const y = 4.9 + f * 3.0; raw([W + 0.1, 0.1, D * 2 + 0.1], "#8f98a8", [0, y - 1.5, 0]);
      for (let i = 0; i < 7; i++) {
        const x = -9.9 + i * 3.3, r = h(i + f * 9, s + 2), balcony = i % 3 === 1;
        raw([2.0, 1.75, 0.16], "#f4f6fa", [x, y, D + 0.05]);
        k.surface("glow"); raw([1.7, 1.45, 0.1], r > 0.52 ? "#ffd98a" : r > 0.36 ? "#ffbf78" : "#2c3c6c", [x, y, D + 0.12]); k.surface("gloss");
        raw([0.1, 1.45, 0.08], "#f4f6fa", [x, y, D + 0.2]);
        if (balcony) { raw([3.0, 0.16, 1.5], "#a8b0bc", [x, y - 1.25, D + 0.8]); raw([3.0, 1.1, 0.12], accent, [x, y - 0.7, D + 1.5]); k.box([3.0, 0.26, 0.5], "#ffffff", [x, y - 0.08, D + 1.45], undefined, 0.12); }
        else k.box([2.2, 0.22, 0.45], "#ffffff", [x, y - 0.95, D + 0.2], undefined, 0.1);
      }
    }
    k.box([W + 0.6, 0.9, D * 2 + 0.6], "#fbfdff", [0, H + 0.4, 0], undefined, 0.35);
    for (const x of [-6.6, 6.6]) { k.box([3.0, 3.1, 0.2], "#5a6478", [x, 1.6, D + 0.1]).box([4.0, 0.3, 2.0], "#aab2be", [x, 3.45, D + 1.0]).box([4.1, 0.45, 2.1], "#ffffff", [x, 3.8, D + 1.0], undefined, 0.2); k.surface("glow").box([1.1, 2.6, 0.1], "#ffe2a0", [x - 0.65, 1.5, D + 0.24], undefined, 0.02).box([1.1, 2.6, 0.1], "#ffe2a0", [x + 0.65, 1.5, D + 0.24], undefined, 0.02).ball(0.2, "#fff0c0", [x, 3.15, D + 1.2]).surface("gloss"); }
  },
  fiat: (k, s) => car(k, ["#d8483a", "#e8d8b0", "#4a86b8", "#7a9a5a"][s % 4], false, true),
  taxi: (k) => car(k, "#e8dcc0", true, false),
  autobus: (k) => { // a red and cream city bus stuck in a drift, dark inside but for one lamp, front to +z
    k.box([5.0, 3.0, 17], "#d23a30", [0, 2.5, 0], undefined, 0.35).box([4.9, 2.6, 16.8], "#f2e6c8", [0, 5.0, 0], undefined, 0.5).box([4.9, 0.7, 16.9], "#fbfdff", [0, 6.5, 0], undefined, 0.3);
    for (const d of [-1, 1]) for (let i = 0; i < 6; i++) k.box([0.1, 1.6, 2.1], i % 3 === 1 ? "#ffd98a" : "#48608c", [d * 2.47, 5.0, -6.3 + i * 2.5], undefined, 0.03);
    k.box([4.1, 1.9, 0.12], "#6a86b0", [0, 5.0, 8.42], undefined, 0.05).box([0.1, 1.9, 0.16], "#f2e6c8", [0, 5.0, 8.46], undefined, 0.02).board(2.4, 0.62, [0, 6.12, 8.46], label("104", "#20242c", "#ffd98a"));
    for (const x of [-1.7, 1.7]) k.cyl(0.42, 0.42, 0.2, "#fff6d0", [x, 2.6, 8.5], [PI / 2, 0, 0]);
    k.surface("matte"); for (const [x, z, r] of [[0, 9.2, 2.0], [-2.4, 8.2, 1.7], [2.4, 8.0, 1.8], [-3, 3, 1.6], [3, 3.6, 1.7], [-3, -2, 1.7], [3, -2.4, 1.6], [-3, -7, 1.8], [3, -7, 1.7]]) k.ball(r, "#fbfdff", [x, 0.1, z], [1.3, 0.85, 1.3]); k.surface("gloss");
  },
  postoj: (k) => { k.cyl(0.13, 0.16, 6.6, "#5a6478", [0, 3.3, 0]).box([3.4, 1.7, 0.24], "#20242c", [0, 6.9, 0]).board(3.2, 1.5, [0, 6.9, 0.14], label("TAXI", "#ffc928", "#20242c")).box([3.6, 0.36, 0.5], "#ffffff", [0, 7.85, 0], undefined, 0.16).box([1.6, 0.9, 0.14], "#2f6ab8", [0, 5.2, 0.05]).board(1.4, 0.74, [0, 5.2, 0.14], label("POSTÓJ", "#2f6ab8")); },
  meblo: (k, s) => { // the wall unit every flat had: cupboards below, glass with crystal, books, a telly in the middle
    const W0 = "#a5642e", D0 = "#7c4620", B = (x0: number, y: number, q: number) => { for (let i = 0, x = x0 - 1.5; x < x0 + 1.3; i++) { const t = 0.16 + 0.16 * h(i, q), hh = 1.1 + 0.45 * h(i + 40, q); k.box([t - 0.02, hh, 0.8], ["#8a3a2a", "#3a5a7a", "#c89a4a", "#4a6a4a", "#e0d0b0"][Math.floor(h(i + 80, q) * 5)], [x + t / 2, y + hh / 2, 0.2], undefined, 0.03); x += t; } }; k.box([10.4, 7.4, 0.2], D0, [0, 3.7, -0.75]);
    for (const x of [-5.1, -1.75, 1.75, 5.1]) k.box([0.2, 7.4, 1.6], W0, [x, 3.7, 0]); for (const y of [0.12, 2.6, 5.0, 7.35]) k.box([10.4, 0.2, 1.7], W0, [0, y, 0]);
    for (let i = 0; i < 6; i++) k.box([1.55, 2.2, 0.14], W0, [-4.25 + i * 1.7, 1.35, 0.78]).ball(0.09, "#ffd24a", [-4.25 + i * 1.7 + (i % 2 ? -0.55 : 0.55), 1.5, 0.9]);
    k.box([2.9, 2.0, 1.2], "#4a2a18", [0, 3.75, 0.1], undefined, 0.16).surface("glow").box([1.9, 1.5, 0.1], "#a8c8e8", [-0.35, 3.78, 0.72], undefined, 0.05).surface("gloss").cyl(0.14, 0.14, 0.1, "#ffd24a", [1.05, 4.2, 0.74], [PI / 2, 0, 0]).cyl(0.14, 0.14, 0.1, "#ffd24a", [1.05, 3.7, 0.74], [PI / 2, 0, 0]);
    B(-3.45, 2.72, s); B(3.45, 5.12, s + 5); B(-3.45, 5.12, s + 9);
    for (let i = 0; i < 5; i++) k.cyl(0.24, 0.14, 0.7, "#d8f0ff", [2.4 + i * 0.52, 3.1, 0.2]).cyl(0.05, 0.05, 0.3, "#d8f0ff", [2.4 + i * 0.52, 2.85, 0.2]);
    k.ball(0.4, "#3a9a4a", [0, 5.7, 0.2]).cyl(0.3, 0.22, 0.5, "#e8703a", [0, 5.3, 0.2]);
  },
  stol: (k) => { // the New Year's table: white cloth, eggs in mayonnaise (many), salad, bottles, glasses
    k.box([7.4, 0.24, 3.2], "#fdfcf6", [0, 2.6, 0], undefined, 0.08).box([7.5, 0.9, 0.08], "#f4f0e4", [0, 2.2, 1.62]).box([7.5, 0.9, 0.08], "#f4f0e4", [0, 2.2, -1.62]); for (const x of [-3.2, 3.2]) for (const z of [-1.2, 1.2]) k.box([0.24, 2.5, 0.24], DARKWOOD, [x, 1.25, z]);
    for (const [cx, cz] of [[-2.4, 0.55], [0, 0.7], [2.4, 0.5]]) { k.cyl(0.95, 0.8, 0.1, "#e8f0f8", [cx, 2.78, cz]); for (let i = 0; i < 7; i++) { const a = i * 1.05, r = i ? 0.56 : 0; k.ball(0.24, "#ffffff", [cx + Math.cos(a) * r, 2.92, cz + Math.sin(a) * r], [1, 0.7, 1.2]).ball(0.13, "#ffe48a", [cx + Math.cos(a) * r, 3.07, cz + Math.sin(a) * r], [1.1, 0.5, 1.1]); } }
    for (const [x, z, c] of [[-1.3, -0.7, "#2f8a4a"], [-0.8, -0.9, "#e8a23a"], [1.4, -0.8, "#2f8a4a"], [3.1, -0.7, "#e8a23a"]] as const) k.cyl(0.2, 0.22, 1.0, c, [x, 3.2, z]).cyl(0.08, 0.16, 0.5, c, [x, 3.9, z]).cyl(0.1, 0.1, 0.12, "#ffd24a", [x, 4.18, z]);
    k.cyl(0.7, 0.45, 0.6, "#f0f6ff", [0.4, 3.0, -0.75]); for (let i = 0; i < 10; i++) k.ball(0.17, ["#ff9a4a", "#7ac04a", "#fff0c0"][i % 3], [0.4 + 0.4 * Math.cos(i * 2.4), 3.32, -0.75 + 0.4 * Math.sin(i * 2.4)]);
    for (let i = 0; i < 6; i++) k.cyl(0.14, 0.1, 0.5, "#cfeaff", [-3.3 + i * 1.3, 2.98, 1.3 - (i % 2) * 0.2]);
  },
  wersalka: (k) => { k.box([6.4, 1.3, 2.6], "#c8682e", [0, 0.95, 0], undefined, 0.3).box([6.4, 2.0, 0.8], "#b85a26", [0, 2.1, -1.0], undefined, 0.3).box([0.7, 1.9, 2.7], "#b85a26", [-3.2, 1.2, 0], undefined, 0.25).box([0.7, 1.9, 2.7], "#b85a26", [3.2, 1.2, 0], undefined, 0.25).box([1.3, 1.1, 0.4], "#ffd06a", [-1.9, 2.1, -0.35], [-0.25, 0, 0.1], 0.18).box([1.3, 1.1, 0.4], "#7ab8a0", [1.7, 2.1, -0.35], [-0.25, 0, -0.1], 0.18); },
  choineczka: (k, s) => { k.cyl(0.5, 0.4, 0.8, "#b84a3a", [0, 0.4, 0]); for (let i = 0; i < 4; i++) { const r = 1.5 - i * 0.33, y = 1.7 + i * 0.95; k.cyl(0.06, r, 1.5, i % 2 ? "#2f8a52" : "#267a48", [0, y, 0]); for (let j = 0; j < 7 - i; j++) { const a = (j * 2 * PI) / (7 - i) + i; k.surface(j % 2 ? "glow" : "gloss").ball(0.15, j % 2 ? "#ffe89a" : TOY[(j + i + s) % 8], [Math.cos(a) * r * 0.92, y - 0.6, Math.sin(a) * r * 0.92]); } k.surface("gloss"); } k.surface("glow").ball(0.24, "#ffd84a", [0, 5.35, 0]).surface("gloss"); },
};
/** a boxy saloon car of the seventies, front to +z; taxi = a lit roof sign, snowy = parked and half buried */
export const car = (k: Kit, c: string, taxi: boolean, snowy: boolean) => {
  k.box([4.2, 1.35, 9.4], c, [0, 1.55, 0], undefined, 0.28).box([3.7, 1.5, 4.9], c, [0, 2.9, -0.5], undefined, 0.34).box([4.3, 0.16, 9.5], "#c8d0d8", [0, 1.45, 0], undefined, 0.05);
  k.box([3.3, 1.05, 0.12], "#8ab4dc", [0, 2.95, 1.96], [-0.12, 0, 0], 0.04).box([3.3, 1.0, 0.12], "#6a90bc", [0, 2.95, -2.96], [0.1, 0, 0], 0.04);
  for (const d of [-1, 1]) for (const z of [-1.6, 0.6]) k.box([0.12, 0.95, 1.8], "#7aa4d0", [d * 1.86, 2.98, z], undefined, 0.04);
  k.box([3.8, 0.6, 0.14], "#2a2e36", [0, 1.65, 4.7], undefined, 0.04).box([4.4, 0.32, 0.35], "#d8dee6", [0, 0.95, 4.75]).box([4.4, 0.32, 0.35], "#d8dee6", [0, 0.95, -4.75]).board(1.3, 0.34, [0, 0.98, 4.95], label("WA 1978", "#20242c"));
  k.surface("glow"); for (const x of [-1.45, 1.45]) k.cyl(0.32, 0.32, 0.12, snowy ? "#c8d4e0" : "#fff6d0", [x, 1.68, 4.78], [PI / 2, 0, 0]).box([0.6, 0.36, 0.08], "#e83a3a", [x, 1.7, -4.74]); k.surface("gloss");
  for (const x of [-1.95, 1.95]) for (const z of [-2.9, 2.9]) k.cyl(0.82, 0.82, 0.5, "#22262e", [x, 0.82, z], [0, 0, PI / 2]).cyl(0.42, 0.42, 0.54, "#c8d0d8", [x, 0.82, z], [0, 0, PI / 2]);
  if (taxi) { k.box([1.9, 0.62, 0.6], "#20242c", [0, 3.95, -0.2], undefined, 0.08).surface("glow").box([1.75, 0.5, 0.64], "#ffd24a", [0, 3.95, -0.2], undefined, 0.04).surface("gloss").board(1.6, 0.44, [0, 3.95, 0.14], label("TAXI", "#ffd24a", "#20242c")); for (const d of [-1, 1]) for (let i = 0; i < 12; i++) k.box([0.06, 0.24, 0.36], i % 2 ? "#20242c" : "#ffffff", [d * 2.12, 1.95, -2.1 + i * 0.37], undefined, 0.01); }
  k.box([3.5, snowy ? 0.6 : 0.24, 4.5], "#fbfdff", [0, 3.72, -0.5], undefined, 0.12); if (snowy) k.box([3.9, 0.4, 2.6], "#fbfdff", [0, 2.35, 3.3], undefined, 0.18).box([3.9, 0.4, 1.6], "#fbfdff", [0, 2.35, -3.9], undefined, 0.18);
  if (snowy) { k.surface("matte"); for (const [x, z] of [[-2.3, 3], [2.3, 2.6], [-2.3, -1], [2.3, -1.4], [0, 5], [-1.8, -4.8], [1.8, -4.8]]) k.ball(1.2, "#fbfdff", [x, 0.1, z], [1.2, 0.9, 1.4]); k.surface("gloss"); }
};
