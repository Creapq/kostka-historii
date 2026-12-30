// Titans and aura fights (22.12.2026, film "zero"; Michał: monsters that look awesome, a fight, auras).
//   titan:     a colossus 10 units tall (times `scale`), kind "krol" (the horned king: black armour, bone horns, red cracks) or
//              "gora" (the mountain: slate, snowy peaks, pines on the shoulders) or "nikt" (nobody's monster, 23.12.2026: a gaunt
//              black body with a hole where the heart should be, a cracked bone mask, a broken halo). Joints are driven by `keys`:
//              { channel: [{ f, v, ease }] }; angles in degrees. Channels: x y z yaw lean twist headPitch headYaw jaw eyes glow
//              grow (times the scale), turn (0..1 the light changes from `glow` to `glow2`), burst (0..1 falls to dust), L./R. arm (0 hangs, 90 forward, 180 up) roll elbow grip (0 open, 1 fist) point (1 = the index finger stays straight) hip knee.
//   aura:      a burning energy shell round a figure; beam, shockwave, rift (torn sky), bolts, debris, crystal, counter, and the
//              camera-bound flash and speedlines; drain (sparks sucked from one place to another), skystars (stars that go out),
//              groundeye (an eye that opens in the ground), blast (a billowing explosion), slash (the arc of a blow), flare (a lens streak),
//              invert (a frame or two in negative, on the hardest hits).
//              Kinds of 24.12.2026 (film "pierwszy"): "pierwszy" (the First: the colossus the town stands on; brown strata, gold cracks,
//              woods and whole streets on its head and shoulders; `domy` = a house on every fingertip, best with the arm raised) and
//              "trojca" (gora, nikt and krol fused: antlers, mask, halo; blue, violet and red cracks at once). More effects: kosmos.ts.
// Everything is a pure function of the frame, like the rest of the library.
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import type { Registry } from "../core/registry";
import { evalTrack, type Key } from "../core/ease";
import { hash01, rng } from "../core/rng";
import { noiseCanvas, softDiscTexture, toTexture } from "../tex/textures";
import type { VfxBuilder } from "./index";
import { moonBall } from "./kosmos";

type V3 = [number, number, number];
const d2r = Math.PI / 180;
const hdr = (hex: string, k: number) => new THREE.Color(hex).multiplyScalar(k);
let DISC: THREE.Texture | null = null;
const disc = () => (DISC ??= softDiscTexture(128, 0.02));
const glowSprite = (color: string, gain: number, size: number) => {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: disc(), color: hdr(color, gain), blending: THREE.AdditiveBlending, depthWrite: false, fog: false, transparent: true }));
  s.scale.setScalar(size); return s;
};
type Tracks = Record<string, Key[]>;
const track = (k: Tracks | undefined, name: string, f: number, rest = 0) => (k?.[name]?.length ? evalTrack(k[name], f) : rest);
const NOISE = /* glsl */ `
  float h(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
  float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
    return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }`;

// ---------------------------------------------------------------- titan
/** turning to stone: a line of embers crosses the body (uStY = feet and crown in the world, uStD 1 = from the crown down), behind it everything is dead rock */
const STONE = /* glsl */ `#include <color_fragment>
  float stH = (vSt.x - uStY.x) / (uStY.y - uStY.x); stH = mix(stH, 1.0 - stH, uStD); float stG = uStone * 1.3 - 0.12 - stH - (vSt.y - 0.5) * 0.10;
  float stK = smoothstep(0.0, 0.03, stG) * step(0.001, uStone), stE = exp(-abs(stG - 0.005) * 42.0) * step(0.001, uStone) * step(uStone, 0.995);
  //LIGHT
  float stL = dot(diffuseColor.rgb, vec3(0.3, 0.59, 0.11)); diffuseColor.rgb = mix(diffuseColor.rgb, uStC * (0.35 + 1.5 * sqrt(max(0.0, stL))) , stK);
`;
/** glowing fractures: branching broken lines on black */
const crackCanvas = (seed: number, count = 26) => {
  const S = 512, c = document.createElement("canvas"); c.width = c.height = S;
  const g = c.getContext("2d")!, r = rng(seed);
  g.fillStyle = "#000"; g.fillRect(0, 0, S, S); g.lineCap = "round"; g.lineJoin = "round";
  const run = (x: number, y: number, a: number, len: number, w: number) => {
    const pts: [number, number][] = [[x, y]];
    for (let i = 0; i < len; i++) { a += (r() - 0.5) * 1.5; x += Math.cos(a) * 17; y += Math.sin(a) * 17; pts.push([x, y]); if (w > 1.5 && r() < 0.22) run(x, y, a + (r() < 0.5 ? 1 : -1), len * 0.5, w * 0.6); }
    for (const [lw, al] of [[w * 5, 0.12], [w * 2.2, 0.35], [w, 1]] as const) for (const ox of [0, -S, S]) for (const oy of [0, -S, S]) { g.strokeStyle = `rgba(255,255,255,${al})`; g.lineWidth = lw; g.beginPath(); pts.forEach(([px, py], i) => (i ? g.lineTo(px + ox, py + oy) : g.moveTo(px + ox, py + oy))); g.stroke(); }
  };
  for (let i = 0; i < count; i++) run(r() * S, r() * S, r() * 6.28, 5 + r() * 7, 2 + r() * 2.4);
  return c;
};
type Layer = "rock" | "bone" | "glow";
type Part = { group: THREE.Group; geos: Record<Layer, THREE.BufferGeometry[]>; tint: [number, number, number] };
type BoxOpts = { l?: Layer; c: string; rot?: V3; top?: [number, number]; sh?: [number, number] };

const buildTitan = (kind: string, glowHex: string, seed: number, gain: number, domy = false, skin?: string[], bare = false) => {
  const last = kind === "ostatni"; let moon: ReturnType<typeof moonBall> | null = null;
  const r = rng(seed + 77), king = kind === "krol", nikt = kind === "nikt", tro = kind === "trojca", old = kind === "pierwszy", UV = old ? 0.62 : 0.24;
  let tint: [number, number, number] = [1, 1, 1];      // colour of the cracks and light of the parts made from here on (trojca has three)
  const TB: [number, number, number] = [0.16, 0.5, 1], TR: [number, number, number] = [1, 0.13, 0.05], TV: [number, number, number] = [0.62, 0.2, 1]; if (tro) tint = TV;
  const root = new THREE.Group(), body = new THREE.Group(); root.add(body);
  const parts: Part[] = [];
  const part = (parent: THREE.Object3D, x: number, y: number, z: number): Part => { const group = new THREE.Group(); group.position.set(x, y, z); parent.add(group); const p: Part = { group, geos: { rock: [], bone: [], glow: [] }, tint }; parts.push(p); return p; };
  /** a block whose top may be narrower (`top`) or pushed aside (`sh`): plates, wedges, spikes */
  const box = (p: Part, x: number, y: number, z: number, w: number, hh: number, d: number, o: BoxOpts) => {
    const g = new THREE.BoxGeometry(w, hh, d).toNonIndexed(), pos = g.getAttribute("position") as THREE.BufferAttribute, uv = g.getAttribute("uv") as THREE.BufferAttribute;
    const [tw, td] = o.top ?? [1, 1], [sx, sz] = o.sh ?? [0, 0], nor = g.getAttribute("normal"), ou = r() * 4, ov = r() * 4;
    for (let i = 0; i < pos.count; i++) {
      const up = pos.getY(i) > 0, ax = Math.abs(nor.getX(i)), ay = Math.abs(nor.getY(i));
      const u = ax > 0.5 ? pos.getZ(i) : pos.getX(i), v = ay > 0.5 ? pos.getZ(i) : pos.getY(i); uv.setXY(i, ou + u * UV, ov + v * UV);
      if (up) pos.setXYZ(i, pos.getX(i) * tw + sx, pos.getY(i), pos.getZ(i) * td + sz);
    }
    g.computeVertexNormals();
    const m = new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(...(o.rot ?? [0, 0, 0]))), new THREE.Vector3(1, 1, 1)); g.applyMatrix4(m);
    const c = new THREE.Color(o.c).multiplyScalar(0.8 + r() * 0.42), n = pos.count, col = new Float32Array(n * 3), cen = new Float32Array(n * 4), tin = new Float32Array(n * 3), k = r();
    for (let i = 0; i < n; i++) { col.set([c.r, c.g, c.b], i * 3); cen.set([x, y, z, k], i * 4); tin.set(p.tint, i * 3); }
    g.setAttribute("color", new THREE.BufferAttribute(col, 3)); g.setAttribute("aCen", new THREE.BufferAttribute(cen, 4)); g.setAttribute("aTint", new THREE.BufferAttribute(tin, 3));
    p.geos[o.l ?? "rock"].push(g);
  };
  const both = (fn: (s: number) => void) => { fn(1); fn(-1); };
  const [D, M, L, B] = skin ?? (last ? ["#23242f", "#5b5e70", "#8f93a6", "#dfe2ee"] : [king ? "#1b1218" : nikt ? "#0e0a1a" : tro ? "#15121f" : old ? "#2a2018" : "#2b3142", king ? "#3a141c" : nikt ? "#1c1433" : tro ? "#2b2444" : old ? "#4a3a28" : "#414a60", king ? "#6e1c22" : nikt ? "#33255c" : tro ? "#4c4570" : old ? "#6f5a3e" : "#5d6985", king ? "#cdbb96" : nikt ? "#d9cfee" : tro ? "#efe6ff" : old ? "#a08e6c" : "#dfe9f6"]), GOLD = "#b8862e";
  /** a horn: a chain of narrowing blocks along a bend */
  const horn = (p: Part, from: V3, a0: number, bend: number, len: number, w: number, n: number, side: number, tilt = 0, limb = false): V3[] => {
    let [x, y, z] = from, a = a0; const at: V3[] = [];
    for (let i = 0; i < n; i++) { const k = 1 - i / n, seg = len / n; x += (Math.sin(a) * seg) / 2 * side; y += (Math.cos(a) * seg) / 2; z += tilt * seg; box(p, x, y, z, w * k + 0.05, seg * 1.22, w * k + 0.05, { l: nikt || limb ? "rock" : "bone", c: nikt || limb ? (i % 2 ? M : L) : i % 2 ? "#a8926a" : B, rot: [0, 0, -a * side], top: [0.82, 0.82] }); x += (Math.sin(a) * seg) / 2 * side; y += (Math.cos(a) * seg) / 2; at.push([x, y, z]); a += bend / n; }
    return at;
  };
  /** a bit of town (tiny lit houses) and wood on a shelf of the First: centre, half sizes, how many */
  const town = (p: Part, x: number, y: number, z: number, w: number, d: number, houses: number, pines: number) => {
    const plots: [number, number][] = [], free = (q: number) => { for (let t = 0; t < 60; t++) { const px = x + (r() - 0.5) * 2 * w, pz = z + (r() - 0.5) * 2 * d; if (plots.every(([a, b]) => Math.max(Math.abs(a - px), Math.abs(b - pz)) > q)) { plots.push([px, pz]); return true; } } return false; };
    for (let i = 0; i < houses; i++) { if (!free(0.15)) break; const [hx, hz] = plots[plots.length - 1], hh = 0.08 + r() * 0.13, q = 0.07 + r() * 0.045, a = r() * 0.6 - 0.3; box(p, hx, y + hh / 2, hz, q, hh, q, { l: "bone", c: ["#6a6296", "#56648e", "#86708e", "#8a6480"][i % 4], rot: [0, a, 0] }); box(p, hx, y + hh + q * 0.4, hz, q * 1.25, q * 0.9, q * 1.25, { l: "bone", c: ["#3a3070", "#7a2f52", "#2c4a78"][i % 3], top: [0.05, 0.05], rot: [0, a, 0] }); for (let j = 0; j < 2; j++) box(p, hx + (j - 0.5) * q * 0.45, y + hh * (0.4 + 0.3 * ((i + j) % 2)), hz + q * 0.52, q * 0.2, q * 0.28, 0.02, { l: "glow", c: "#fff", rot: [0, a, 0] }); }
    for (let i = 0; i < pines; i++) { if (!free(0.1)) break; const [hx, hz] = plots[plots.length - 1], k = 0.1 + r() * 0.1; box(p, hx, y + k / 2, hz, k * 0.55, k, k * 0.55, { l: "bone", c: ["#2f7a4c", "#23603f", "#4a8a3c"][i % 3], top: [0.05, 0.05], rot: [0, r() * 3, 0] }); }
  };

  // hips and belly
  const hips = part(body, 0, 3.6, 0);
  box(hips, 0, 0, 0, 2.3, 0.9, 1.5, { c: D }); box(hips, 0, -0.45, 0.72, 0.9, 1.3, 0.3, { c: L, top: [1.35, 1] });
  if (nikt) for (let i = 0; i < 13; i++) { const a = (i / 13) * 6.283, q = 2.3 + (i * 7 % 5) * 0.34; box(hips, Math.sin(a) * 1.15, -0.2 - q / 2, Math.cos(a) * 0.85, 0.62, q, 0.16, { c: i % 3 ? D : M, top: [1.3, 1], rot: [-Math.cos(a) * 0.2, a, 0] }); } // the torn robe
  both((s) => { box(hips, s * 1.05, -0.3, 0.45, 0.85, 1.2, 0.9, { c: M, top: [1.15, 1.1], rot: [0, 0, s * 0.18] }); if (king || tro) box(hips, s * 0.75, 0.32, 0.8, 0.7, 0.24, 0.16, { l: "bone", c: GOLD }); });
  const chest = part(hips.group, 0, 0.4, 0);
  if (nikt) {
    // ribs round a hole: there is nobody inside
    box(chest, 0, 0.3, 0, 1.15, 1.1, 0.9, { c: D }); box(chest, 0, 1.9, -0.75, 2.9, 2.5, 0.5, { c: "#07050d", top: [1.15, 1] }); box(chest, 0, 3.05, -0.1, 3.7, 0.7, 1.5, { c: D, top: [0.7, 0.8] });
    for (let i = 0; i < 12; i++) { const a = (i / 12) * 6.283 + 0.26, x = Math.sin(a), y = Math.cos(a); box(chest, x * 1.32, 1.86 + y * 1.18, 0.35, 0.66, 0.8 + (i % 3) * 0.14, 1.5 - (i % 2) * 0.35, { c: i % 3 === 0 ? L : i % 2 ? M : D, top: [1.35, 0.8], rot: [0, 0, -a] }); box(chest, x * 0.9, 1.86 + y * 0.8, 0.62, 0.42, 0.07, 0.5, { l: "glow", c: "#ffffff", rot: [0, 0, -a] }); }
    both((s) => { for (let i = 0; i < 3; i++) box(chest, s * (1.5 + i * 0.14), 1.0 + i * 0.75, 0.75, 0.9, 0.2, 0.5, { l: "bone", c: B, rot: [0, -s * 0.5, s * 0.5], top: [0.8, 0.7] }); });
  } else {
  box(chest, 0, 0.45, 0, 1.75, 1.1, 1.2, { c: D }); for (let i = 0; i < 3; i++) both((s) => box(chest, s * 0.48, 0.1 + i * 0.36, 0.62, 0.8, 0.27, 0.3, { c: i % 2 ? M : L, rot: [0, 0, s * 0.12] }));
  box(chest, 0, 2.0, -0.05, 3.5, 2.2, 1.9, { c: D, top: [1.16, 0.95] });
  both((s) => {
    box(chest, s * 0.95, 2.2, 0.98, 1.6, 1.35, 0.5, { c: L, top: [1.05, 0.7], rot: [-0.06, s * 0.16, s * -0.06] });
    box(chest, s * 0.86, 1.22, 0.98, 1.3, 0.42, 0.42, { c: M, rot: [0, s * 0.14, s * 0.24] });
    box(chest, s * 1.35, 2.96, 0.5, 1.2, 0.5, 1.3, { c: M, rot: [0, 0, -s * 0.2] });
    box(chest, s * 0.75, 2.95, -1.05, 1.0, 1.7, 0.7, { c: D, top: [0.5, 0.5], sh: [s * 0.2, -0.4] });
  });
  // the heart: a lozenge of light in a dark setting, veins running from it
  box(chest, 0, 1.82, 1.2, 0.72, 0.72, 0.3, { c: "#0a080c", rot: [0, 0, Math.PI / 4] }); box(chest, 0, 1.82, 1.36, 0.44, 0.44, 0.2, { l: "glow", c: "#ffffff", rot: [0, 0, Math.PI / 4] });
  both((s) => { box(chest, s * 0.62, 2.12, 1.27, 0.62, 0.07, 0.1, { l: "glow", c: "#ffffff", rot: [0, 0, s * 0.45] }); box(chest, s * 0.5, 1.4, 1.22, 0.5, 0.07, 0.1, { l: "glow", c: "#ffffff", rot: [0, 0, -s * 0.6] }); });
  }
  // spine spikes, seen on the silhouette
  for (let i = 0; i < 5; i++) box(chest, 0, 0.6 + i * 0.62, -1.15 - 0.1 * i, 0.34, 1.0 + i * 0.12, 0.5, { l: king || nikt || tro || last ? "bone" : "rock", c: king || nikt || tro || last ? B : M, top: [0.1, 0.1], rot: [-0.9, 0, 0] });
  if (old) for (let i = 0; i < 46; i++) { const s = i % 2 ? 1 : -1, y = 0.2 + r() * 2.6, w = 0.3 + r() * 0.5; box(chest, s * r() * 1.8, y, 0.95 + r() * 0.3, w, 0.12 + r() * 0.2, 0.3, { c: [L, M, "#3f5a34"][i % 3], rot: [0, s * 0.15, (r() - 0.5) * 0.3] }); }   // strata and moss

  // head
  const head = part(chest.group, 0, 3.15, 0.55), jaw = part(head.group, 0, 0.32, 0.15), eyes: THREE.Group[] = [];
  const glowM = new THREE.MeshBasicMaterial({ color: hdr(glowHex, gain), fog: false });
  const hotM = new THREE.MeshBasicMaterial({ color: new THREE.Color(glowHex).lerp(new THREE.Color("#ffffff"), 0.7).multiplyScalar(gain * 1.1), fog: false });
  const eye = (x: number, y: number, z: number, w: number, hh: number, tilt: number) => {
    const e = new THREE.Group(); e.position.set(x, y, z); e.rotation.set(-0.08, x * 0.3, tilt); head.group.add(e);
    const shape = (k: number) => { const q = new THREE.Shape(), a = (w / 2) * k, b = (hh / 2) * k, i = -Math.sign(x); q.moveTo(-a, 0); q.lineTo(-a * 0.35, b); q.lineTo(a * 0.6, b * 0.85); q.lineTo(a, 0); q.lineTo(a * 0.3, -b * 0.8); q.lineTo(-a * 0.5, -b * 0.75); q.closePath(); const g = new THREE.ShapeGeometry(q); void i; return g; };
    const o = new THREE.Mesh(shape(1), glowM), i = new THREE.Mesh(shape(0.55), hotM); (o.material as THREE.Material).side = THREE.DoubleSide; hotM.side = THREE.DoubleSide; i.position.z = 0.02; e.add(o, i);
    const halo = glowSprite(glowHex, 0.42, w * 2.5); halo.position.z = 0.12; e.add(halo); eyes.push(e);
  };
  if (king) {
    box(head, 0, 1.0, 0, 1.6, 1.25, 1.5, { l: "bone", c: "#8d7c62", top: [0.86, 0.85] }); box(head, 0, 1.5, -0.1, 1.85, 0.55, 1.6, { c: L, top: [0.75, 0.8] });
    both((s) => {
      box(head, s * 0.42, 1.26, 0.8, 0.86, 0.3, 0.42, { l: "bone", c: B, rot: [0.1, 0, s * 0.36], top: [1, 0.6] });              // the brow, frowning
      box(head, s * 0.42, 0.93, 0.72, 0.7, 0.44, 0.1, { c: "#070406" }); eye(s * 0.42, 0.95, 0.8, 0.66, 0.3, s * 0.34);
      box(head, s * 0.66, 0.6, 0.62, 0.42, 0.44, 0.5, { l: "bone", c: "#a8926a", rot: [0, 0, s * 0.3] });                              // cheekbones
      for (let i = 0; i < 4; i++) box(head, s * (0.13 + i * 0.2), 0.3, 0.76 - i * 0.05, 0.16, i === 2 ? 0.52 : 0.3, 0.16, { l: "bone", c: "#f2e8cc", top: [1, 1], rot: [Math.PI, 0, 0], sh: [0, 0] });
      for (let i = 0; i < 4; i++) box(jaw, s * (0.12 + i * 0.19), 0.06, 0.62 - i * 0.05, 0.14, i === 1 ? 0.46 : 0.26, 0.14, { l: "bone", c: "#f2e8cc", top: [0.15, 0.15] });
      // antlers: one long sweep, three points
      const at = horn(head, [s * 0.72, 1.45, -0.1], 1.25, -1.35, 4.3, 0.52, 9, s, -0.04);
      horn(head, at[2], 0.05, -0.3, 1.5, 0.3, 4, s, 0.14); horn(head, at[4], 0.95, -0.7, 1.6, 0.27, 4, s, 0.05); horn(head, at[6], -0.7, 0.3, 1.05, 0.2, 3, s, 0.1);
      horn(head, [s * 0.75, 0.85, 0.2], 1.7, -0.9, 1.5, 0.28, 5, s, 0.22);
    });
    box(head, 0, 0.72, 0.83, 0.2, 0.3, 0.12, { c: "#070406", top: [0.3, 1] }); box(head, 0, 1.72, 0.66, 0.26, 0.4, 0.2, { l: "glow", c: "#fff", rot: [-0.3, 0, 0], top: [0.4, 1] });
    for (let i = -2; i <= 2; i++) box(head, i * 0.34, 2.05 - Math.abs(i) * 0.1, 0.1, 0.24, 0.95 - Math.abs(i) * 0.2, 0.24, { l: "bone", c: GOLD, top: [0.1, 0.1], rot: [0, 0, -i * 0.14] });
    box(jaw, 0, -0.14, 0.22, 1.25, 0.32, 1.0, { l: "bone", c: "#8d7c62", top: [1.1, 1.05] }); box(jaw, 0, -0.3, 0.6, 0.5, 0.42, 0.35, { l: "bone", c: "#a8926a", rot: [Math.PI, 0, 0], top: [0.4, 0.5] });
    box(head, 0, 0.36, 0.2, 1.0, 0.3, 0.8, { l: "glow", c: "#ffffff" });                                                                // fire in the throat
  } else if (last) {
    // the Last: the moon itself for a head, hanging over a broken collar; behind the shoulders a crescent of shards
    if (!bare) {
    moon = moonBall({ r: 2.0, iris: glowHex }); moon.object.position.set(0, 2.0, 0.1); head.group.add(moon.object);
    for (let i = 0; i < 9; i++) { const a = (i / 9) * 6.283; box(head, Math.sin(a) * 1.15, -0.05 + (i % 2) * 0.14, Math.cos(a) * 0.95 - 0.1, 0.62, 0.75 + (i % 3) * 0.2, 0.3, { l: "bone", c: i % 2 ? B : L, top: [0.4, 0.6], rot: [Math.cos(a) * 0.45, 0, -Math.sin(a) * 0.45] }); }
    box(head, 0, -0.1, -0.1, 1.3, 0.35, 1.1, { l: "glow", c: "#ffffff" });
    for (let i = 0; i < 25; i++) { const a = -2.3 + (i / 24) * 4.6, k = Math.cos(a / 1.55) ** 0.7, q = 4.6; box(chest, Math.sin(a) * q, 2.9 + Math.cos(a) * q, -1.7, 0.28 + 1.25 * k, 0.95, 0.35 + 0.5 * k, { l: "bone", c: i % 3 ? B : L, rot: [0, 0, -a + Math.PI / 2], top: [0.92, 1] }); if (i > 3 && i < 21 && i % 2) box(chest, Math.sin(a) * (q - 0.75 * k), 2.9 + Math.cos(a) * (q - 0.75 * k), -1.5, 0.5, 0.09, 0.12, { l: "glow", c: "#fff", rot: [0, 0, -a] }); }
    }
  } else if (old) {
    // the First: a long stone face, deep sockets, a beard of roots; on its crown stands a piece of the town
    box(head, 0, 1.05, 0, 2.0, 1.7, 1.7, { c: D, top: [0.94, 0.94] }); box(head, 0, 1.72, 0.3, 2.35, 0.62, 1.75, { c: L, top: [0.92, 0.86], rot: [-0.1, 0, 0] }); box(head, 0, 1.95, 0.05, 2.9, 0.34, 2.3, { c: M }); box(head, 0, 2.14, 0, 2.7, 0.14, 2.1, { l: "bone", c: "#3f6a38" });
    if (!bare) { town(head, 0, 2.2, 0, 1.2, 0.9, 110, 60); box(head, 0.15, 2.65, -0.2, 0.22, 0.95, 0.22, { l: "bone", c: "#6a6296" }); box(head, 0.15, 3.25, -0.2, 0.3, 0.42, 0.3, { l: "bone", c: "#2b2152", top: [0.05, 0.05] }); box(head, 0.15, 2.95, -0.08, 0.13, 0.13, 0.03, { l: "glow", c: "#fff" }); }
    box(head, 0, 1.0, 0.98, 0.42, 1.0, 0.5, { c: L, top: [0.62, 0.7], rot: [-0.12, 0, 0] }); box(head, 0, 0.58, 1.12, 0.62, 0.28, 0.42, { c: M });
    both((s) => {
      box(head, s * 0.55, 1.5, 0.95, 1.05, 0.34, 0.55, { c: M, rot: [0.18, 0, s * 0.24], top: [1, 0.6] });
      box(head, s * 0.54, 1.12, 0.83, 0.86, 0.5, 0.12, { c: "#080502" }); eye(s * 0.54, 1.14, 0.92, 0.82, 0.36, s * 0.22);
      box(head, s * 0.8, 0.66, 0.62, 0.62, 0.62, 0.7, { c: L, rot: [0, s * 0.3, -s * 0.16], top: [1.2, 1] }); box(head, s * 1.12, 1.0, -0.1, 0.4, 1.5, 1.2, { c: M, top: [0.8, 0.8] });
      box(jaw, s * 0.42, -0.08, 0.62, 0.8, 0.5, 0.8, { c: M, rot: [0, s * 0.16, s * 0.06] });
      for (let i = 0; i < 9; i++) { const x = 0.08 + i * 0.125, q = 1.9 - i * 0.12 + (i % 3) * 0.35; box(jaw, s * x, -0.3 - q / 2, 0.95 - i * 0.06, 0.15, q, 0.15, { c: i % 3 ? "#4a3a28" : "#3f5a34", top: [1.5, 1.5], rot: [0.08 * (i % 3), 0, s * (0.03 + i * 0.016)] }); }
      for (let i = 0; i < 4; i++) box(head, s * (0.14 + i * 0.2), 0.34, 0.92 - i * 0.05, 0.17, 0.2, 0.14, { l: "bone", c: B });
    });
    box(head, 0, 0.24, 0.4, 1.2, 0.3, 0.8, { l: "glow", c: "#ffffff" }); box(head, 0, 1.78, 1.16, 0.12, 0.42, 0.08, { l: "glow", c: "#fff", rot: [-0.1, 0, 0.5] }); box(head, -0.5, 1.84, 1.1, 0.07, 0.4, 0.08, { l: "glow", c: "#fff", rot: [0, 0, -0.6] });
  } else if (nikt || tro) {
    box(head, 0, 1.15, -0.2, 1.3, 2.0, 1.3, { c: D, top: [0.75, 0.7] });
    // a long cracked mask with a frown, narrow at the bottom; the jaws are far too big for it
    box(head, 0, 2.02, 0.5, 1.5, 0.9, 0.5, { l: "bone", c: B, top: [0.42, 0.5], rot: [-0.2, 0, 0] }); box(head, 0, 1.08, 0.72, 0.3, 1.2, 0.44, { l: "bone", c: B, top: [1.3, 0.9] }); box(head, 0, 0.62, 0.95, 0.2, 0.34, 0.1, { c: "#05030a", top: [0.2, 1] });
    both((s) => {
      box(head, s * 0.42, 1.52, 0.86, 0.95, 0.34, 0.5, { l: "bone", c: "#efe8ff", rot: [0.15, 0, s * 0.5], top: [1, 0.5] }); box(head, s * 0.44, 1.16, 0.7, 0.78, 0.62, 0.14, { c: "#040208" }); eye(s * 0.42, 1.14, 0.82, 0.58, 0.22, s * 0.5);
      box(head, s * 0.52, 0.66, 0.6, 0.5, 0.75, 0.42, { l: "bone", c: "#a99cc9", rot: [0, s * 0.3, -s * 0.32], top: [1.5, 1] });
      box(head, s * 0.26, 2.05, 0.77, 0.3, 0.18, 0.1, { c: "#040208", rot: [0, 0, s * 0.7] }); eye(s * 0.26, 2.05, 0.83, 0.24, 0.1, s * 0.7);                                    // a second, smaller pair
      for (let i = 0; i < 6; i++) { const x = 0.1 + i * 0.17, z = 0.86 - i * i * 0.028; box(head, s * x, 0.34 - [0.42, 0.26, 0.36, 0.2, 0.3, 0.16][i] - 0.02 + i * 0.03, z, 0.15, [0.84, 0.52, 0.72, 0.4, 0.6, 0.32][i], 0.15, { l: "bone", c: "#f4efff", top: [0.06, 0.06], rot: [Math.PI, 0, s * i * 0.03] });
        box(jaw, s * x, 0.04 + i * 0.05, z - 0.12, 0.14, [0.5, 0.78, 0.44, 0.66, 0.38, 0.3][i], 0.14, { l: "bone", c: "#e2d8f8", top: [0.06, 0.06] }); }
      box(jaw, s * 0.62, 0.0, 0.05, 0.55, 0.5, 1.5, { c: M, rot: [0, -s * 0.22, 0] }); box(jaw, s * 0.95, 0.5, -0.25, 0.24, 1.3, 0.6, { l: "bone", c: "#a99cc9", top: [0.4, 0.5], rot: [0, 0, -s * 0.15] });
      box(jaw, s * 0.4, -0.75, 0.55, 0.12, 1.3, 0.12, { c: D, rot: [Math.PI, 0, 0], top: [0.1, 0.1] }); box(jaw, s * 0.72, -0.6, 0.3, 0.1, 0.9, 0.1, { c: D, rot: [Math.PI, 0, 0], top: [0.1, 0.1] });                       // black slime hanging off the chin
      box(head, s * 0.98, 1.5, -0.2, 0.42, 3.1, 0.9, { c: M, top: [0.2, 0.4], sh: [s * 0.35, -0.3] });                                                                        // the hood
    });
    box(jaw, 0, -0.3, 0.55, 1.1, 0.4, 0.7, { c: M, top: [1.2, 1.1] }); box(head, 0, -0.05, 0.25, 1.15, 1.3, 0.5, { l: "glow", c: "#ffffff" });
    box(head, 0.34, 1.95, 0.8, 0.05, 0.9, 0.06, { l: "glow", c: "#fff", rot: [-0.2, 0, 0.5] }); box(head, -0.12, 0.98, 0.95, 0.04, 0.6, 0.05, { l: "glow", c: "#fff", rot: [0, 0, -0.35] });
    if (tro) both((s) => { const keep = head.tint; head.tint = TR;                       // the king's antlers and his gold crown
      const at = horn(head, [s * 0.8, 1.9, -0.1], 1.2, -1.3, 4.9, 0.6, 9, s, -0.04); horn(head, at[2], 0.05, -0.3, 1.8, 0.34, 4, s, 0.14); horn(head, at[4], 0.95, -0.7, 1.9, 0.3, 4, s, 0.05); horn(head, at[6], -0.7, 0.3, 1.2, 0.22, 3, s, 0.1);
      for (let i = 0; i < 3; i++) box(head, s * (0.12 + i * 0.3), 2.5 - i * 0.16, 0.45, 0.24, 0.9 - i * 0.18, 0.24, { l: "bone", c: "#e0a83a", top: [0.1, 0.1], rot: [0, 0, -s * (0.1 + i * 0.16)] }); head.tint = keep; });
    // six long limbs like a spider's, growing out of the back
    both((s) => { for (const [y, a0, bend, len, z] of [[2.9, 0.5, 1.9, 8.4, 0.03], [2.2, 1.0, 1.7, 7.6, 0.07], [1.4, 1.5, 1.5, 6.6, 0.11]] as const) horn(chest, [s * 0.9, y, -1.1], a0, bend, len, 0.5, 9, s, z, true); });
    // the broken halo: shards hanging in a ring behind the head, two of them missing
    for (let i = 0; i < 13; i++) { if (i === 4 || i === 9) continue; const a = (i / 13) * 6.283 + 0.2, k = 0.95 + (i * 5 % 4) * 0.3; box(head, Math.sin(a) * 2.35, 1.5 + Math.cos(a) * 2.35, -0.95, 0.42, k, 0.22, { l: "bone", c: i % 2 ? B : "#a89cc8", top: [0.12, 0.6], rot: [0, 0, -a] }); box(head, Math.sin(a) * 1.72, 1.5 + Math.cos(a) * 1.72, -0.95, 0.5, 0.09, 0.09, { l: "glow", c: "#fff", rot: [0, 0, -a] }); }
  } else {
    box(head, 0, 0.95, 0, 1.75, 1.35, 1.6, { c: D, top: [0.8, 0.8] }); box(head, 0, 1.38, 0.42, 1.62, 0.5, 0.95, { c: M, top: [0.7, 0.55] });
    both((s) => {
      box(head, s * 0.46, 1.22, 0.82, 0.98, 0.34, 0.42, { c: L, rot: [0.12, 0, s * 0.32], top: [1, 0.5] });
      box(head, s * 0.45, 0.86, 0.74, 0.82, 0.46, 0.12, { c: "#05060c" }); eye(s * 0.45, 0.88, 0.84, 0.8, 0.32, s * 0.3);
      box(head, s * 0.78, 0.55, 0.35, 0.5, 0.95, 0.95, { c: M, top: [1.1, 0.9], rot: [0, 0, s * 0.12] });
      box(head, s * 0.4, 0.42, 0.75, 0.55, 0.42, 0.4, { c: L, rot: [0, s * 0.3, -s * 0.2] });
      box(jaw, s * 0.32, -0.12, 0.5, 0.62, 0.44, 0.75, { c: M, rot: [0, s * 0.2, s * 0.1] });
    });
    box(jaw, 0, -0.2, 0.75, 0.42, 0.66, 0.4, { c: L, top: [1.3, 1.1] }); box(head, 0, 0.62, 0.93, 0.3, 0.6, 0.2, { c: L, top: [0.5, 0.6] });
    for (let i = 0; i < 7; i++) box(head, (i - 3) * 0.16, 0.24 + (i % 2) * 0.07, 0.86 - Math.abs(i - 3) * 0.05, 0.11, 0.2, 0.08, { l: "glow", c: "#ffffff", top: [0.2, 1], rot: [i % 2 ? Math.PI : 0, 0, 0] });
    // the crown of summits, snow on top: this is what looked like a mountain
    for (const [x, z, h1, w] of [[0, -0.2, 2.7, 1.25], [-0.72, -0.1, 1.75, 0.9], [0.76, -0.2, 1.95, 0.9], [-1.15, -0.35, 1.05, 0.7], [1.18, -0.3, 1.1, 0.7]] as const) {
      box(head, x, 1.45 + h1 / 2, z, w, h1, w, { c: x ? M : L, top: [0.12, 0.12], sh: [x * 0.12, 0], rot: [-0.12, 0, -x * 0.12] });
      box(head, x * 1.11 + x * 0.05 * h1, 1.45 + h1 * 0.79, z - 0.07 * h1, w * 0.46, h1 * 0.46, w * 0.46, { l: "bone", c: B, top: [0.1, 0.1], rot: [-0.12, 0, -x * 0.12] });
    }
  }

  /** a house standing on a fingertip: it grows down the finger's own axis, so it is upright when the arm points up */
  const house = (p: Part, x: number, y: number, i: number) => { const c = ["#9a86b8", "#7a90c0", "#c09070", "#b07a96", "#8aa07a"][i], q = 0.24; box(p, x, y - 0.03, 0.02, 0.36, 0.08, 0.34, { l: "bone", c: "#3f6a38" }); box(p, x, y - 0.22, 0.02, q, 0.32, q, { l: "bone", c }); box(p, x, y - 0.47, 0.02, q * 1.3, 0.2, q * 1.3, { l: "bone", c: ["#7a2f52", "#2c4a78", "#3a3070"][i % 3], rot: [Math.PI, 0, 0], top: [0.05, 0.05] }); for (const [wx, wy] of [[-0.05, -0.16], [0.06, -0.27]]) for (const wz of [1, -1]) { box(p, x + wx, y + wy, 0.02 + wz * (q / 2 + 0.006), 0.05, 0.08, 0.02, { l: "glow", c: "#fff" }); box(p, x + wz * (q / 2 + 0.006), y + wy, 0.02 + wx, 0.02, 0.08, 0.05, { l: "glow", c: "#fff" }); } };
  // arms, hands with fingers that close
  const arms = {} as Record<"L" | "R", { sh: THREE.Group; el: THREE.Group; fingers: THREE.Group[]; hand: THREE.Group }>;
  const legs = {} as Record<"L" | "R", { hip: THREE.Group; knee: THREE.Group }>;
  for (const S of ["L", "R"] as const) {
    if (tro) tint = S === "L" ? TB : TR;
    const s = S === "L" ? 1 : -1, up = part(chest.group, s * 2.15, 2.6, 0); up.group.rotation.order = "ZXY";
    box(up, s * 0.35, -0.75, 0, 1.05, 1.9, 1.05, { c: D }); box(up, s * 0.5, -0.8, 0.12, 0.95, 1.1, 1.1, { c: M, top: [1.1, 1.1] });
    if (old) {
      // a shelf of land on each shoulder, with a street and a wood
      box(up, s * 0.35, 0.3, 0, 2.3, 0.95, 2.1, { c: L, top: [0.85, 0.85], rot: [0, 0, -s * 0.06] }); box(up, s * 0.4, 0.78, 0, 2.1, 0.2, 1.9, { l: "bone", c: "#3f6a38" }); town(up, s * 0.4, 0.88, 0, 0.95, 0.85, 45, 45); for (let i = 0; i < 6; i++) box(up, s * (0.2 + i * 0.16), -0.35 - (i % 3) * 0.2, 1.0, 0.1, 0.9, 0.1, { c: "#3f5a34", rot: [Math.PI, 0, 0], top: [0.2, 0.2] });
    } else if (king || (tro && S === "R")) {
      box(up, s * 0.4, 0.35, 0, 1.75, 0.85, 1.75, { c: L, top: [0.7, 0.75], rot: [0, 0, -s * 0.22] }); box(up, s * 0.62, -0.06, 0, 1.75, 0.5, 1.6, { c: M, rot: [0, 0, -s * 0.34] }); box(up, s * 0.42, 0.05, 0.86, 1.5, 0.14, 0.1, { l: "bone", c: GOLD, rot: [0, 0, -s * 0.24] });
      for (const [x, z, k] of [[0.1, 0.1, 1.5], [0.75, 0.2, 1.75], [0.5, -0.5, 1.3]] as const) box(up, s * x, 0.7 + k / 2, z, 0.4, k, 0.4, { l: "bone", c: B, top: [0.08, 0.08], rot: [0, 0, -s * (0.25 + x * 0.5)] });
    } else if (last) {
      for (const [x, y, z, w, h, t] of [[0.15, 0.55, 0, 1.9, 0.75, 0.25], [0.6, 0.18, 0.1, 1.9, 0.65, 0.5], [0.85, -0.25, 0, 1.6, 0.6, 0.75]] as const) { box(up, s * x, y, z, w, h, 1.95, { l: "bone", c: y > 0.4 ? B : L, top: [0.75, 0.8], rot: [0, 0, -s * t] }); box(up, s * (x + 0.05), y - h * 0.42, 0.95, w * 0.8, 0.09, 0.1, { l: "glow", c: "#fff", rot: [0, 0, -s * t] }); }
      for (const [x, z, k] of [[0.25, 0.3, 1.5], [0.8, 0, 2.0], [0.45, -0.55, 1.3]] as const) box(up, s * x, 0.8 + k / 2, z, 0.5, k, 0.5, { l: "bone", c: B, top: [0.06, 0.06], sh: [s * 0.3, -0.1], rot: [0, 0, -s * (0.2 + x * 0.4)] });
    } else if (nikt) {
      box(up, s * 0.3, 0.3, 0, 1.3, 0.7, 1.3, { c: L, top: [0.6, 0.7], rot: [0, 0, -s * 0.3] }); for (const [x, z, k] of [[0.2, 0, 2.3], [0.7, 0.15, 1.7], [0.95, -0.3, 1.1]] as const) box(up, s * x, 0.5 + k / 2, z - 0.2, 0.36, k, 0.36, { l: "bone", c: B, top: [0.06, 0.06], sh: [s * 0.35, -0.3], rot: [0, 0, -s * (0.2 + x * 0.6)] });
    } else {
      for (const [x, y, z, w, k] of [[0.1, 0.5, 0, 1.6, 2.2], [0.85, 0.2, 0.15, 1.3, 1.5], [0.45, 0.35, -0.6, 1.3, 1.8], [0.4, 0.15, 0.62, 1.1, 1.2]] as const) { box(up, s * x, y + k * 0.3, z, w, k, w, { c: k > 2 ? L : M, top: [0.2, 0.2], rot: [0, k, -s * 0.12] }); if (k > 1.4) box(up, s * (x + 0.06 * k), y + k * 0.66, z, w * 0.42, k * 0.36, w * 0.42, { l: "bone", c: B, top: [0.12, 0.12], rot: [0, k, -s * 0.12] }); }
      for (let i = 0; i < 7; i++) { const a = i * 2.4, x = s * (0.4 + Math.cos(a) * 0.72), z = Math.sin(a) * 0.72, y = 0.42 + (i % 3) * 0.08; for (let q = 0; q < 2; q++) box(up, x, y + q * 0.16, z, 0.26 - q * 0.08, 0.28, 0.26 - q * 0.08, { l: "bone", c: "#1f5a44", top: [0.1, 0.1] }); }
    }
    const el = part(up.group, s * 0.38, -1.75, 0);
    box(el, 0, -0.95, 0.03, 1.05, 1.9, 1.05, { c: D, top: [0.9, 0.9] }); box(el, s * 0.16, -0.95, 0.12, 1.1, 1.5, 1.15, { c: L, top: [1.2, 1.15] }); box(el, 0, -0.05, -0.25, 0.8, 0.8, 0.9, { c: M });
    for (let i = 0; i < 3; i++) box(el, s * (0.72 + 0.03 * i), -0.4 - i * 0.5, 0, 0.3, 0.85 - i * 0.14, 0.42, { l: king || nikt || tro || last ? "bone" : "rock", c: king || nikt || tro || last ? B : M, top: [0.1, 0.1], rot: [0, 0, -s * 1.1] });
    box(el, s * 0.1, -0.95, 0.72, 0.12, 1.1, 0.08, { l: "glow", c: "#fff" });
    const hand = part(el.group, 0, -2.0, 0.02), fingers: THREE.Group[] = [];
    box(hand, 0, -0.35, 0, 1.0, 0.8, 0.95, { c: M }); box(hand, s * 0.22, -0.3, 0, 0.75, 0.66, 1.02, { c: L });
    for (let i = 0; i < 4; i++) { // along z, curling toward the body
      const k1 = part(hand.group, s * 0.1, -0.72, -0.36 + i * 0.25); box(k1, 0, -0.24, 0, 0.3, 0.56, 0.22, { c: D }); box(k1, s * 0.1, -0.2, 0, 0.2, 0.4, 0.23, { c: L });
      const k2 = part(k1.group, 0, -0.5, 0); box(k2, 0, -0.26, 0, 0.26, 0.6, 0.2, { l: king || nikt ? "bone" : "rock", c: king || nikt ? B : M, top: [1, 1], rot: nikt ? [0, 0, Math.PI] : [0, 0, 0] }); if (nikt || tro || last) box(k2, 0, -0.75, 0, 0.24, 0.7, 0.18, { l: "bone", c: B, rot: [Math.PI, 0, 0], top: [0.1, 0.1] }); if (domy) house(k2, 0, -0.56, i); fingers.push(k1.group, k2.group);
    }
    const th = part(hand.group, -s * 0.3, -0.35, 0.5); box(th, 0, -0.22, 0.05, 0.3, 0.66, 0.28, { c: M }); fingers.push(th.group); if (domy) house(th, 0, -0.55, 4);
    if (nikt) { up.group.scale.set(0.86, 1.14, 0.86); hand.group.scale.setScalar(1.22); }   // long thin arms, big claws
    arms[S] = { sh: up.group, el: el.group, fingers, hand: hand.group };
    const hip = part(body, s * 0.85, 3.4, 0); box(hip, 0, -0.75, 0, 1.15, 1.9, 1.2, { c: D }); box(hip, s * 0.12, -0.7, 0.28, 1.15, 1.35, 1.0, { c: M, top: [1.15, 1.1] });
    const kn = part(hip.group, 0, -1.65, 0); box(kn, 0, -0.8, 0, 1.15, 1.75, 1.2, { c: D, top: [0.85, 0.85] }); box(kn, 0, -0.75, 0.32, 1.1, 1.35, 0.85, { c: L, top: [1.0, 1.0] }); box(kn, 0, 0.1, 0.55, 0.8, 0.85, 0.5, { l: king || tro || last ? "bone" : "rock", c: king || tro || last ? B : L, top: [0.4, 0.4] }); box(kn, 0, -1.55, 0.35, 1.5, 0.45, 2.0, { c: M, top: [0.8, 0.7] });
    legs[S] = { hip: hip.group, knee: kn.group };
  }

  // materials: rock with bump and glowing fractures, horn, light; all of them can blow apart (uBurst)
  const burst = { value: 0 }, stone = { value: 0 }, stoneY = { value: new THREE.Vector2(0, 1) }, stoneDown = { value: 0 }, stoneC = { value: new THREE.Color("#6d7078") }, stoneE = { value: new THREE.Color("#ff5a3a") };
  let light: THREE.MeshBasicMaterial | null = null;
  const canBurst = (m: THREE.Material) => { m.onBeforeCompile = (s) => {
    s.uniforms.uBurst = burst; Object.assign(s.uniforms, { uStone: stone, uStY: stoneY, uStD: stoneDown, uStC: stoneC, uStE: stoneE });
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nattribute vec4 aCen; attribute vec3 aTint; varying vec3 vTint; varying vec2 vSt; uniform float uBurst;")
      .replace("#include <begin_vertex>", `#include <begin_vertex>
        vTint = aTint;
        if (uBurst > 0.0) { float k = clamp(uBurst * 1.5 - aCen.w * 0.5, 0.0, 1.0); vec3 dir = normalize(vec3(sin(aCen.w * 91.0), 0.35 + sin(aCen.w * 37.0), cos(aCen.w * 63.0)));
          transformed = (transformed - aCen.xyz) * (1.0 - k) + aCen.xyz + dir * k * (2.0 + aCen.w * 5.0) + vec3(0.0, k * k * 2.0, 0.0); }
        vSt = vec2((modelMatrix * vec4(transformed, 1.0)).y, aCen.w);`);
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vTint; varying vec2 vSt; uniform float uStone, uStD; uniform vec2 uStY; uniform vec3 uStC, uStE;").replace("#include <color_fragment>", STONE).replace("#include <emissivemap_fragment>", "#include <emissivemap_fragment>\ntotalEmissiveRadiance = totalEmissiveRadiance * vTint * (1.0 - stK) + uStE * stE * 2.0;");
    if (m === light) s.fragmentShader = s.fragmentShader.replace("//LIGHT", "diffuseColor.rgb *= mix(vec3(1.0), vTint * 1.4, step(0.001, 3.0 - dot(vTint, vec3(1.0)))); diffuseColor.rgb = mix(diffuseColor.rgb, uStC * 0.12, stK) + uStE * stE;");
  }; return m; };
  const bump = toTexture(noiseCanvas({ size: 256, seed: 31, dark: "#707070", light: "#d8d8d8", baseCells: 8, octaves: 4, contrast: 1.5, grain: 0.3 }));
  const rock = canBurst(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.62, metalness: king ? 0.35 : 0.05, bumpMap: bump, bumpScale: 1.4, map: bump, emissive: new THREE.Color(glowHex), emissiveMap: toTexture(crackCanvas(seed % 7 + 3)), emissiveIntensity: 1 })) as THREE.MeshStandardMaterial;
  const bone = canBurst(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.5, bumpMap: bump, bumpScale: 0.8 }));
  light = glowM.clone(); light.fog = false; canBurst(light);
  const mats: Record<Layer, THREE.Material> = { rock, bone, glow: light };
  for (const p of parts) for (const l of ["rock", "bone", "glow"] as Layer[]) if (p.geos[l].length) { const m = new THREE.Mesh(mergeGeometries(p.geos[l]), mats[l]); m.castShadow = m.receiveShadow = l !== "glow"; m.frustumCulled = false; p.group.add(m); }
  return { moon, stone, stoneY, stoneDown, stoneC, stoneE, root, body, hips: hips.group, chest: chest.group, head: head.group, jaw: jaw.group, eyes, arms, legs, rock, light, glowM, hotM, burst, halos: eyes.map((e) => (e.children[2] as THREE.Sprite).material) };
};

export const registerTytan = (vfx: Registry<VfxBuilder>) => {
  vfx.add("titan", (p, seed) => {
    const king = p.kind === "krol", glow = p.glow ?? (king ? "#ff2a12" : p.kind === "nikt" ? "#b03cff" : p.kind === "trojca" ? "#f2e8ff" : p.kind === "ostatni" ? "#ff2a1a" : p.kind === "pierwszy" ? "#ffab2e" : "#3f9bff"), gain = p.gain ?? 1.9, k = p.keys as Tracks | undefined, scale = p.scale ?? 6;
    const t = buildTitan(p.kind ?? "krol", glow, king ? 11 : p.kind === "nikt" ? 38 : p.kind === "pierwszy" ? 52 : p.kind === "ostatni" ? 71 : p.look ?? 23, gain, p.domy, p.skin, p.bare); if (p.stoneColor) t.stoneC.value.set(p.stoneColor); if (p.stoneEdge) t.stoneE.value.set(p.stoneEdge); t.stoneDown.value = p.stoneDown ? 1 : 0; const at: V3 = p.pos ?? [0, 0, -40], yaw0 = p.yaw ?? 0;
    t.root.scale.setScalar(scale);
    const lamp = new THREE.PointLight(p.kind === "trojca" ? "#b890ff" : glow, 0, scale * 9, 1.4); lamp.position.set(0, p.kind === "nikt" ? 5 : 6.5, p.kind === "nikt" ? 5 : 2.6); t.root.add(lamp);
    const eyeC = t.glowM.color.clone(), hotC = t.hotM.color.clone(), litC = t.light.color.clone();
    const other = p.glow2 ? new THREE.Color(p.glow2) : null, first = new THREE.Color(glow), white = new THREE.Color("#ffffff"), now = new THREE.Color();
    return { object: t.root, update: (f) => {
      const v = (n: string, r = 0) => track(k, n, f, r), br = Math.sin(f * 0.07 + seed) * (p.breath ?? 1);
      t.root.position.set(at[0] + v("x"), at[1] + v("y"), at[2] + v("z")); t.root.rotation.y = (yaw0 + v("yaw")) * d2r; t.root.scale.setScalar(scale * v("grow", 1));
      if (other) { now.lerpColors(first, other, v("turn")); eyeC.copy(now).multiplyScalar(gain); litC.copy(eyeC); hotC.copy(now).lerp(white, 0.7).multiplyScalar(gain * 1.1); t.rock.emissive.copy(now); lamp.color.copy(now); for (const h of t.halos) h.color.copy(now).multiplyScalar(0.42); }
      t.body.rotation.x = v("tip") * d2r;
      t.hips.rotation.set(v("lean") * 0.35 * d2r, v("twist") * 0.4 * d2r, 0); t.chest.rotation.set((v("lean") * 0.65 + br * 0.8) * d2r, v("twist") * 0.6 * d2r, v("side") * d2r);
      t.head.rotation.set((v("headPitch") + br) * d2r, v("headYaw") * d2r, v("headRoll") * d2r); t.jaw.rotation.x = v("jaw") * d2r;
      for (const S of ["L", "R"] as const) {
        const s = S === "L" ? 1 : -1, a = t.arms[S], arm = v(`${S}.arm`, 8), roll = v(`${S}.roll`, 14) + br * 0.7;
        a.sh.rotation.set(-arm * d2r, 0, s * roll * d2r * (Math.cos(arm * d2r) >= 0 ? 1 : -1)); a.el.rotation.x = -v(`${S}.elbow`, 18) * d2r; a.hand.rotation.set(v(`${S}.wristX`) * d2r, v(`${S}.wrist`) * d2r, 0);
        const g = v(`${S}.grip`, 0.35), pt = 1 - v(`${S}.point`); a.fingers.forEach((q, i) => (i < 8 ? (q.rotation.z = -s * g * (i > 5 ? pt : 1) * (i % 2 ? 1.75 : 1.5)) : (q.rotation.x = -g * 0.8)));
        t.legs[S].hip.rotation.set(-v(`${S}.hip`) * d2r, 0, s * v("stance", 5) * d2r); t.legs[S].knee.rotation.x = v(`${S}.knee`) * d2r;
      }
      const open = v("eyes", 1), lit = v("glow", 1), fl = 0.92 + 0.08 * Math.sin(f * 0.9 + seed);
      for (const e of t.eyes) { e.scale.set(1, Math.max(0.001, open), 1); e.visible = open > 0.01; }
      t.glowM.color.copy(eyeC).multiplyScalar(0.35 + 0.65 * open); t.hotM.color.copy(hotC);
      t.light.color.copy(litC).multiplyScalar(lit * fl + 0.02); t.rock.emissiveIntensity = lit * fl * (p.cracks ?? 1.5); lamp.intensity = lit * (p.lamp ?? scale * (p.kind === "nikt" ? 26 : 60));
      const st = v("stone"), top = scale * v("grow", 1) * (p.stoneTop ?? (p.kind === "ostatni" ? 13 : 11)); t.stone.value = st; t.stoneY.value.set(t.root.position.y, t.root.position.y + top); lamp.intensity *= 1 - Math.min(1, st * 1.3);
      if (t.moon) t.moon.set(f, open * (1 - Math.min(1, st * 6)), v("look"), Math.min(1, st * 3), lit);
      t.burst.value = v("burst"); lamp.visible = t.burst.value < 0.6; for (const e of t.eyes) e.visible &&= t.burst.value < 0.05;
    } };
  });

  // ---------------------------------------------------------------- aura
  const AURA_VERT = /* glsl */ `varying vec2 vUv; varying float vF; uniform float uT; void main() { vUv = uv; vec3 q = position; float w = sin(uv.x * 25.1 + uT * 7.0 + uv.y * 6.0) * 0.06 * uv.y; q.xz *= 1.0 + w;
    vec4 mv = modelViewMatrix * vec4(q, 1.0); vec3 nn = normalize(normalMatrix * normal); vF = abs(dot(nn, normalize(mv.xyz))); gl_Position = projectionMatrix * mv; }`;
  const AURA_FRAG = /* glsl */ `varying vec2 vUv; varying float vF; uniform float uT, uGain, uSeed, uAsp; uniform vec3 uCore, uMid, uEdge; ${NOISE}
    void main() {
      float y = vUv.y, x = vUv.x * uAsp;
      float warp = n(vec2(x * 1.3 + uSeed, y * 2.0 - uT * 1.7)) - 0.5;
      float a = n(vec2(x * 3.2 + warp * 2.2 + uSeed, y * 2.6 - uT * 3.4));            // tongues
      float b = n(vec2(x * 9.0 + warp * 4.0, y * 3.4 - uT * 5.6 + uSeed));            // fine streaks
      float e = a * 0.66 + b * 0.42 - y * 0.62 + 0.12;
      float body = smoothstep(0.24, 0.36, e), hot = smoothstep(0.52, 0.68, e), line = smoothstep(0.035, 0.0, abs(e - 0.3)) * 0.9;
      vec3 c = mix(uEdge, uMid, smoothstep(0.26, 0.5, e)); c = mix(c, uCore, hot); c = c * body * (0.35 + 0.65 * b) + uMid * line;
      gl_FragColor = vec4(c * uGain * smoothstep(0.0, 0.25, vF) * smoothstep(1.0, 0.7, y), 1.0);
    }`;
  const PAL: Record<string, [string, string, string]> = { red: ["#ffe6a8", "#ff3a12", "#8a0412"], blue: ["#f0fbff", "#3f9bff", "#1f22c8"], violet: ["#fbeaff", "#a44bff", "#3a0cae"], gold: ["#fffbe0", "#ffb21e", "#b84a00"], green: ["#f0ffe0", "#6ae83a", "#1a8a2a"], pink: ["#fff0f8", "#ff7ac8", "#c02a80"] };
  /** pos, r (radius at the feet), h, pal, on (frame it ignites), off, gain; `front` 0..1 = how much burns in front of the figure */
  vfx.add("aura", (p, seed) => {
    const [c0, c1, c2] = PAL[p.pal ?? "blue"], g = new THREE.Group(), R = p.r ?? 2.2, H = p.h ?? 9, on = p.on ?? -999, off = p.off ?? 1e9, gain = p.gain ?? 0.72;
    g.position.set(...((p.pos ?? [0, 0, 0]) as V3));
    const prof = Array.from({ length: 22 }, (_, i) => { const u = i / 21; return new THREE.Vector2(R * (0.72 + 0.62 * Math.sin(Math.min(1, u * 1.6) * Math.PI * 0.62)) * (1 - 0.72 * u ** 1.8), H * u); });
    const geo = new THREE.LatheGeometry(prof, 40), ms: THREE.ShaderMaterial[] = [];
    const shell = (k: number, side: THREE.Side, gn: number, order: number) => { const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, side, vertexShader: AURA_VERT, fragmentShader: AURA_FRAG, uniforms: { uT: { value: 0 }, uGain: { value: gn }, uSeed: { value: (seed % 53) + k * 7 }, uAsp: { value: 7 }, uCore: { value: hdr(c0, 1.5) }, uMid: { value: hdr(c1, 1.25) }, uEdge: { value: hdr(c2, 1) } } }); m.userData.g = gn; ms.push(m); const o = new THREE.Mesh(geo, m); o.scale.set(k, 0.9 + k * 0.12, k); o.renderOrder = order; g.add(o); };
    shell(1, THREE.BackSide, gain, 3); shell(1.35, THREE.BackSide, gain * 0.6, 2); if ((p.front ?? 0.16) > 0) shell(1.12, THREE.FrontSide, gain * (p.front ?? 0.16), 5);
    const pool = new THREE.Mesh(new THREE.PlaneGeometry(R * 6, R * 6), new THREE.MeshBasicMaterial({ map: disc(), color: hdr(c1, 0.2 * gain), blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, fog: false })); pool.rotation.x = -Math.PI / 2; pool.position.y = 0.06; g.add(pool);
    const lamp = new THREE.PointLight(c1, 0, R * 14, 1.5); lamp.position.set(0, H * 0.5, -R * 0.9); g.add(lamp);
    // square sparks torn upward, and arcs of lightning round the figure
    const N = p.sparks ?? 46, bits = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ color: hdr(c0, 1.6), fog: false }), N); bits.frustumCulled = false; g.add(bits);
    const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), P = new THREE.Vector3(), S = new THREE.Vector3(), UP = p.up ?? 1;
    return { object: g, update: (f) => {
      const u = Math.max(0, Math.min(1, (f - on) / 7)), d = Math.max(0, Math.min(1, (off - f) / 10)), pop = u * d * (1 + 0.55 * Math.sin(Math.min(1, (f - on) / 14) * Math.PI) * (on > -900 ? 1 : 0));
      g.visible = pop > 0.001; if (!g.visible) return;
      g.scale.set(0.75 + 0.25 * u, 0.25 + 0.75 * pop, 0.75 + 0.25 * u);
      for (const m of ms) { m.uniforms.uT.value = f / 30; m.uniforms.uGain.value = m.userData.g * pop * (0.93 + 0.14 * hash01(Math.floor(f / 2), seed)); }
      lamp.intensity = (p.lamp ?? R * 9) * pop * (0.85 + 0.3 * hash01(Math.floor(f / 2), seed + 4)); (pool.material as THREE.MeshBasicMaterial).opacity = Math.min(1, pop);
      for (let i = 0; i < N; i++) { const sp = 0.012 + hash01(i, 3) * 0.02, q = (((f * sp * UP + hash01(i, 5)) % 1) + 1) % 1, a = hash01(i, 7) * 6.28 + q * 1.5, rr = R * (0.7 + hash01(i, 9) * 1.1), s = R * 0.03 * (0.5 + hash01(i, 11)) * Math.sin(Math.PI * q) * pop; P.set(Math.cos(a) * rr, q * H * 1.1, Math.sin(a) * rr); E.set(f * 0.1 + i, f * 0.13, 0); bits.setMatrixAt(i, M.compose(P, Q.setFromEuler(E), S.setScalar(Math.max(0.0001, s)))); }
      bits.instanceMatrix.needsUpdate = true;
    } };
  });

  // ---------------------------------------------------------------- lightning
  /** n bolts between a and b (or in a box round them), a new shape every 3 frames; color, w (width), jag, on/off, rate 0..1 = share of the time it strikes */
  vfx.add("bolts", (p, seed) => {
    const a = new THREE.Vector3(...(p.a as V3)), b = new THREE.Vector3(...(p.b as V3)), n = p.n ?? 1, SEG = 14, spread = p.spread ?? 0, w = p.w ?? 0.2, jag = p.jag ?? 0.12, on = p.on ?? -999, off = p.off ?? 1e9;
    const geo = new THREE.BufferGeometry(), pos = new Float32Array(n * SEG * 4 * 3), idx: number[] = []; for (let i = 0; i < n * SEG; i++) idx.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 2, i * 4 + 1, i * 4 + 3);
    geo.setAttribute("position", new THREE.BufferAttribute(pos, 3)); geo.setIndex(idx);
    const mesh = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: hdr(p.color ?? "#9fd0ff", p.gain ?? 2.4), fog: false, side: THREE.DoubleSide, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); mesh.frustumCulled = false;
    const len = a.distanceTo(b), v = new THREE.Vector3(), q = new THREE.Vector3(), side = new THREE.Vector3(), dir = new THREE.Vector3();
    return { object: mesh, update: (f, cam) => {
      const k = Math.floor(f / 3); mesh.visible = f >= on && f < off; if (!mesh.visible) return;
      let o = 0;
      for (let i = 0; i < n; i++) {
        const live = hash01(i * 7 + k, seed) < (p.rate ?? 0.75), off3 = (c: number, s: number) => (hash01(i * 31 + c + k * 13 * s, seed + s) - 0.5) * 2;
        const pt = (j: number, out: THREE.Vector3) => { const u = j / SEG, e = Math.sin(Math.PI * u); out.lerpVectors(a, b, u); out.x += off3(1, 1) * spread * (0.4 + u) + (hash01(j * 3 + i * 50 + k * 91, seed) - 0.5) * len * jag * 2 * e; out.y += (hash01(j * 5 + i * 51 + k * 77, seed) - 0.5) * len * jag * e; out.z += off3(2, 1) * spread * (0.4 + u) + (hash01(j * 7 + i * 52 + k * 55, seed) - 0.5) * len * jag * 2 * e; };
        for (let j = 0; j < SEG; j++) { pt(j, v); pt(j + 1, q); dir.subVectors(q, v); side.subVectors(cam.position, v).cross(dir).normalize().multiplyScalar(live ? w * (1 - 0.6 * (j / SEG)) * (0.6 + 0.6 * hash01(j + k, seed)) : 0); pos.set([v.x - side.x, v.y - side.y, v.z - side.z, v.x + side.x, v.y + side.y, v.z + side.z, q.x - side.x, q.y - side.y, q.z - side.z, q.x + side.x, q.y + side.y, q.z + side.z], o); o += 12; }
      }
      geo.attributes.position.needsUpdate = true;
    } };
  });

  // ---------------------------------------------------------------- beam
  /** a ray of energy from `from` to `to`: r, pal, on (frame it fires), grow (frames to arrive), off (frame it dies), hit = burst at the end,
   *  reach [{f,v}] = how much of the way it gets (two beams pushing against each other) */
  vfx.add("beam", (p, seed) => {
    const [c0, c1, c2] = PAL[p.pal ?? "red"], A = new THREE.Vector3(...(p.from as V3)), B = new THREE.Vector3(...(p.to as V3)), L = A.distanceTo(B), R = p.r ?? 2, on = p.on ?? 0, grow = p.grow ?? 5, off = p.off ?? 1e9, g = new THREE.Group();
    const mk = (r: number, gn: number, order: number) => { const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, side: THREE.FrontSide, uniforms: { uT: { value: 0 }, uG: { value: gn }, uC: { value: hdr(c0, 1.7) }, uM: { value: hdr(c1, 1.4) }, uE: { value: hdr(c2, 1) }, uL: { value: L / R } },
      vertexShader: `varying vec2 vUv; varying float vF; void main() { vUv = uv; vec4 mv = modelViewMatrix * vec4(position, 1.0); vF = abs(dot(normalize(normalMatrix * normal), normalize(mv.xyz))); gl_Position = projectionMatrix * mv; }`,
      fragmentShader: `varying vec2 vUv; varying float vF; uniform float uT, uG, uL; uniform vec3 uC, uM, uE; ${NOISE} void main() { float s = n(vec2(vUv.x * 14.0 + vUv.y * 3.0, vUv.y * uL * 0.5 - uT * 26.0)); float k = vF * 0.95 + (s - 0.5) * 0.5; vec3 c = mix(uE, uM, smoothstep(0.1, 0.45, k)); c = mix(c, uC, smoothstep(0.55, 0.85, k)); gl_FragColor = vec4(c * uG * smoothstep(0.02, 0.35, k), 1.0); }` });
      const o = new THREE.Mesh(new THREE.CylinderGeometry(r, r * (p.taper ?? 0.7), 1, 28, 1, true).translate(0, 0.5, 0), m); o.renderOrder = order; g.add(o); return { o, m, gn }; };
    const tubes = [mk(R, 1.1, 6), mk(R * 1.7, 0.45, 5)], q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), B.clone().sub(A).normalize());
    for (const t of tubes) { t.o.position.copy(A); t.o.quaternion.copy(q); }
    const s0 = glowSprite(c1, 1.1 * (p.gain ?? 1), R * 6), s1 = glowSprite(c0, 1.2 * (p.gain ?? 1), R * 8), lamp = new THREE.PointLight(c1, 0, R * 40, 1.3); s0.position.copy(A); g.add(s0, s1, lamp);
    return { object: g, update: (f) => {
      const u = Math.max(0, Math.min(1, (f - on) / grow)) * (p.reach ? evalTrack(p.reach, f) : 1), d = Math.max(0, Math.min(1, (off - f) / 6)); g.visible = u > 0 && d > 0; if (!g.visible) return;
      const w = d * (0.88 + 0.24 * hash01(Math.floor(f), seed)); for (const t of tubes) { t.o.scale.set(w, L * u, w); t.m.uniforms.uT.value = f / 30; t.m.uniforms.uG.value = t.gn * (p.gain ?? 1); }
      s1.position.lerpVectors(A, B, u); lamp.position.copy(s1.position); s1.scale.setScalar(R * (p.hit === false ? 3 : 8) * w); s0.scale.setScalar(R * 6 * w); lamp.intensity = (p.lamp ?? R * 160) * w;
    } };
  });

  // ---------------------------------------------------------------- shockwave: a dome of pressed air, a ring on the ground, dust
  /** pos, size (radius reached), on, life, pal; dome false = only the ring; tilt [x,y,z] radians turns the ring */
  vfx.add("shockwave", (p, seed) => {
    const [c0, c1] = PAL[p.pal ?? "gold"], g = new THREE.Group(), R = p.size ?? 30, on = p.on ?? 0, life = p.life ?? 22; g.position.set(...((p.pos ?? [0, 0, 0]) as V3)); if (p.tilt) g.rotation.set(...(p.tilt as V3));
    const ringM = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, side: THREE.DoubleSide, uniforms: { uK: { value: 0 }, uC: { value: hdr(c0, 1.6) }, uM: { value: hdr(c1, 1.3) } }, vertexShader: `varying vec2 vP; void main() { vP = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
      fragmentShader: `varying vec2 vP; uniform float uK; uniform vec3 uC, uM; ${NOISE} void main() { float r = length(vP), a = atan(vP.y, vP.x), e = n(vec2(a * 9.0, r * 5.0)) * 0.12; float ring = smoothstep(0.62, 0.95, r + e) * smoothstep(1.0, 0.96, r); float rays = smoothstep(0.55, 0.9, n(vec2(a * 26.0, 1.0))) * smoothstep(0.2, 0.9, r) * smoothstep(1.0, 0.85, r) * 0.35; gl_FragColor = vec4(mix(uM, uC, smoothstep(0.9, 1.0, r)) * (ring + rays) * (1.0 - uK), 1.0); }` });
    const ring = new THREE.Mesh(new THREE.CircleGeometry(1, 72), ringM); ring.rotation.x = -Math.PI / 2; ring.position.y = 0.2; g.add(ring);
    const domeM = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, side: THREE.DoubleSide, uniforms: { uK: { value: 0 }, uM: { value: hdr(c1, 0.9) } }, vertexShader: `varying float vF; void main() { vec4 mv = modelViewMatrix * vec4(position, 1.0); vF = abs(dot(normalize(normalMatrix * normal), normalize(mv.xyz))); gl_Position = projectionMatrix * mv; }`, fragmentShader: `varying float vF; uniform float uK; uniform vec3 uM; void main() { gl_FragColor = vec4(uM * pow(1.0 - vF, 3.0) * (1.0 - uK), 1.0); }` });
    if (p.dome !== false) g.add(new THREE.Mesh(new THREE.SphereGeometry(1, 40, 24), domeM));
    const N = p.dust === false ? 0 : 20, dust = Array.from({ length: N }, (_, i) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: disc(), color: p.dustColor ?? "#6a6078", transparent: true, depthWrite: false, opacity: 0 })); g.add(s); return { s, a: (i / N) * 6.283 + hash01(i, seed), k: 0.75 + hash01(i, seed + 1) * 0.5 }; });
    return { object: g, update: (f) => {
      const u = (f - on) / life; g.visible = u >= 0 && u < 1.8; if (!g.visible) return;
      const e = 1 - (1 - Math.min(1, u)) ** 3; ringM.uniforms.uK.value = domeM.uniforms.uK.value = Math.min(1, u); ring.scale.setScalar(Math.max(0.01, R * e)); if (p.dome !== false) g.children[1].scale.setScalar(Math.max(0.01, R * e * 0.9));
      for (const q of dust) { q.s.position.set(Math.cos(q.a) * R * e * q.k, R * 0.06 * (1 + u), Math.sin(q.a) * R * e * q.k); q.s.scale.setScalar(R * (0.16 + 0.3 * e)); q.s.material.opacity = 0.42 * Math.max(0, 1 - u / 1.8); }
    } };
  });

  // ---------------------------------------------------------------- a rift in the clouds: a turning whirl of light overhead
  /** pos (high up), size, pal, on (opens over `grow` frames) */
  vfx.add("rift", (p) => {
    const [c0, c1, c2] = PAL[p.pal ?? "red"], S = p.size ?? 300, on = p.on ?? -999, grow = p.grow ?? 14;
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, side: THREE.DoubleSide, uniforms: { uT: { value: 0 }, uK: { value: 0 }, uC: { value: hdr(c0, 1.3) }, uM: { value: hdr(c1, 1.05) }, uE: { value: hdr(c2, 0.9) } }, vertexShader: `varying vec2 vP; void main() { vP = uv * 2.0 - 1.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
      fragmentShader: `varying vec2 vP; uniform float uT, uK; uniform vec3 uC, uM, uE; ${NOISE} void main() { float r = length(vP), a = atan(vP.y, vP.x) + 2.6 * log(r + 0.05) + uT * 0.8; vec2 q = vec2(cos(a), sin(a)) * (1.5 + r * 2.0); float s = n(q * 2.1 + 9.0) * 0.6 + n(q * 5.0 + 3.0) * 0.4; float edge = smoothstep(uK, uK * 0.35, r); float arms = smoothstep(0.38, 0.78, s + (1.0 - r) * 0.2); float eye = smoothstep(0.09 * uK, 0.0, r); vec3 c = mix(uE, uM, arms) * (0.25 + arms) * edge; gl_FragColor = vec4(c + uC * eye * 0.9, 1.0); }` });
    const o = new THREE.Mesh(new THREE.PlaneGeometry(S, S), m); o.position.set(...((p.pos ?? [0, 120, -160]) as V3)); o.rotation.x = p.tilt ?? 1.15; o.renderOrder = -5;
    return { object: o, update: (f) => { m.uniforms.uT.value = f / 30; const u = Math.max(0, Math.min(1, (f - on) / grow)); m.uniforms.uK.value = 1 - (1 - u) ** 3; o.visible = u > 0; } };
  });

  // ---------------------------------------------------------------- debris: blocks thrown out of a point, they fall and stay
  /** pos, n, power (studs per frame), size, colors, on, spread (0 straight up .. 1 all round), dir [x,y,z] (a push), g (gravity), float = they hang in the air instead */
  vfx.add("debris", (p, seed) => {
    const n = p.n ?? 40, on = p.on ?? 0, pw = p.power ?? 0.6, G = p.g ?? 0.022, at: V3 = p.pos ?? [0, 0, 0], dir: V3 = p.dir ?? [0, 0, 0], size = p.size ?? 0.8, cols = p.colors ?? ["#4a4658", "#5c5870", "#35323f"], floor = p.floor ?? 0;
    const m = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshStandardMaterial({ roughness: 0.8, emissive: new THREE.Color(p.emissive ?? "#000000") }), n); m.castShadow = true; m.frustumCulled = false; const c = new THREE.Color();
    const b = Array.from({ length: n }, (_, i) => { const a = hash01(i, seed) * 6.283, sp = pw * (0.35 + hash01(i, seed + 1) * 0.9), out = (p.spread ?? 0.8) * hash01(i, seed + 2); m.setColorAt(i, c.set(cols[i % cols.length]).multiplyScalar(0.8 + 0.4 * hash01(i, 8))); return { v: [Math.cos(a) * sp * out + dir[0] * sp, sp * (1 - out * 0.45) + dir[1] * sp, Math.sin(a) * sp * out + dir[2] * sp] as V3, s: size * (0.35 + hash01(i, seed + 3) ** 2 * 1.3), w: (hash01(i, seed + 4) - 0.5) * 0.5, o: [(hash01(i, 21) - 0.5) * (p.area ?? 1), (hash01(i, 22) - 0.5) * (p.areaY ?? 1), (hash01(i, 23) - 0.5) * (p.area ?? 1)] as V3 }; });
    const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), P = new THREE.Vector3(), S = new THREE.Vector3();
    return { object: m, update: (f) => { m.visible = f >= on; const t0 = Math.max(0, f - on);
      b.forEach((q, i) => { let t = t0, y: number; if (p.float) { y = at[1] + q.o[1] + (1 - Math.exp(-t * 0.05)) * q.v[1] * 14 + Math.sin(f * 0.05 + i) * 0.3; t = 10 * (1 - Math.exp(-t * 0.05)); }
        else { const vy = q.v[1], y0 = at[1] + q.o[1] - floor - q.s * 0.3, land = (vy + Math.sqrt(Math.max(0, vy * vy + 2 * G * Math.max(0, y0)))) / G; t = Math.min(t, land); y = at[1] + q.o[1] + vy * t - (G * t * t) / 2; }
        P.set(at[0] + q.o[0] + q.v[0] * t, y, at[2] + q.o[2] + q.v[2] * t); E.set(q.w * t + i, q.w * t * 0.7, i); m.setMatrixAt(i, M.compose(P, Q.setFromEuler(E), S.set(q.s, q.s * 0.8, q.s * 1.1))); }); m.instanceMatrix.needsUpdate = true; } };
  });

  // ---------------------------------------------------------------- a broken-off horn stuck in the ground
  /** pos, h (length), r (thickness at the root), lean (degrees to the side), color, glow (colour of the hot break) */
  vfx.add("horn", (p) => {
    const g = new THREE.Group(), n = 11, H = p.h ?? 6, R = p.r ?? 0.8, bone = ["#d6c49e", "#b09a70"].map((c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.5 })); g.position.set(...((p.pos ?? [0, 0, 0]) as V3)); g.rotation.y = (p.yaw ?? 0) * d2r;
    let x = 0, y = -0.3, a = (p.lean ?? -22) * d2r; const seg = H / n;
    for (let i = 0; i < n; i++) { const k = 1 - i / n, w = R * 2 * (k * 0.92 + 0.06); x += Math.sin(a) * seg * 0.5; y += Math.cos(a) * seg * 0.5; const o = new THREE.Mesh(new THREE.CylinderGeometry(w * 0.42, w * 0.52, seg * 1.25, 8), bone[i % 2]); o.position.set(x, y, 0); o.rotation.z = -a; o.castShadow = o.receiveShadow = true; g.add(o); x += Math.sin(a) * seg * 0.5; y += Math.cos(a) * seg * 0.5; a += 0.13; }
    const hot = glowSprite(p.glow ?? "#ff3a12", 0.7, R * 5); hot.position.set(0, 0.3, 0.6); g.add(hot); const outer = new THREE.Group(); outer.add(g);   // outer: "follow" moves it with an actor
    return { object: outer, update: () => {} };
  });

  // ---------------------------------------------------------------- the crystal that measures auras, and its number
  /** pos, h, glow keys via `lit` [{f,v}], pal, crack (frame the fractures start to spread), blow (frame it shatters) */
  vfx.add("crystal", (p, seed) => {
    const [, c1] = PAL[p.pal ?? "blue"], H = p.h ?? 6, g = new THREE.Group(); g.position.set(...((p.pos ?? [0, 0, 0]) as V3));
    const stone = new THREE.MeshStandardMaterial({ color: "#3b3850", roughness: 0.7 }), ped = (r: number, h: number, y: number) => { const o = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.92, r, h, 8), stone); o.position.y = y; o.castShadow = o.receiveShadow = true; g.add(o); };
    ped(2.2, 0.5, 0.25); ped(1.6, 0.6, 0.8); ped(1.1, 0.5, 1.35);
    const tex = toTexture(crackCanvas(97, 34)), gem = new THREE.MeshPhysicalMaterial({ color: "#5a6ea8", roughness: 0.08, clearcoat: 1, flatShading: true, emissive: new THREE.Color(c1), emissiveIntensity: 0.1 }), gems = new THREE.Group(); g.add(gems);
    const veins = new THREE.MeshBasicMaterial({ map: tex, color: hdr("#ffffff", 0), blending: THREE.AdditiveBlending, transparent: true, depthWrite: false, fog: false });
    for (const [x, z, k, r] of [[0, 0, 1, 0], [0.75, 0.3, 0.55, -0.32], [-0.7, 0.25, 0.62, 0.3], [0.1, -0.7, 0.5, 0.05]] as const) { const geo = new THREE.CylinderGeometry(0.42 * k * (H / 6) * 1.5, 0.62 * k * (H / 6) * 1.5, H * 0.72 * k, 6), tip = new THREE.ConeGeometry(0.42 * k * (H / 6) * 1.5, H * 0.28 * k, 6); const q = new THREE.Group(); q.position.set(x, 1.4, z); q.rotation.z = r; for (const [gg, y] of [[geo, H * 0.36 * k], [tip, H * 0.86 * k]] as const) { const o = new THREE.Mesh(gg, gem); o.position.y = y; o.castShadow = true; const w = new THREE.Mesh(gg, veins); w.position.y = y; w.scale.setScalar(1.015); q.add(o, w); } gems.add(q); }
    const lamp = new THREE.PointLight(c1, 0, 40, 1.5), halo = glowSprite(c1, 0.5, H * 2.4); lamp.position.y = halo.position.y = 1.4 + H * 0.5; g.add(lamp, halo);
    const shards = vfx.get("debris")({ pos: [0, 1.4 + H * 0.4, 0], n: 46, power: 0.55, size: 0.7, areaY: H * 0.7, colors: ["#bfe0ff", "#7fb4ff", "#ffffff"], emissive: c1, on: p.blow ?? 1e9 }, seed); g.add(shards.object);
    return { object: g, update: (f, cam) => { const v = p.lit ? evalTrack(p.lit, f) : 0.1, cr = p.crack !== undefined ? Math.max(0, Math.min(1, (f - p.crack) / 20)) : 0, blown = f >= (p.blow ?? 1e9); gem.emissiveIntensity = 0.08 + v * 0.9; veins.color.setScalar(cr * 0.8); lamp.intensity = v * 130; halo.material.opacity = Math.min(1, v); halo.visible = v > 0.01 && !blown; gems.visible = !blown; shards.update(f, cam); } };
  });
  /** glowing number in the air: pos, size, keys [{ f, t }] (text from that frame), color, glitch */
  // znaki rysowane kształtem (bez czcionki; solid = pełny kolor z obrysem zamiast świecenia): t = "pauza" | "graj" | "lajk" (klockowy kciuk w górę)
  const box = (x: number, y: number, w: number, h: number): [number, number][] => [[x, y], [x + w, y], [x + w, y + h], [x, y + h]];
  const ICONS: Record<string, [number, number][][]> = { pauza: [box(166, 34, 66, 188), box(280, 34, 66, 188)], graj: [[[180, 30], [360, 128], [180, 226]]], lajk: [box(140, 116, 44, 108), [[196, 116], [236, 60], [240, 26], [276, 26], [288, 52], [280, 102], [372, 102], [372, 132], [364, 132], [364, 162], [354, 162], [354, 192], [342, 192], [342, 222], [196, 222]]] };
  vfx.add("counter", (p, seed) => {
    const keys = p.keys as { f: number; t: string }[], tex = new Map<string, THREE.Texture>(), col = p.color ?? "#9fd4ff";
    const draw = (t: string) => { let x = tex.get(t); if (x) return x; const c = document.createElement("canvas"); c.width = 512; c.height = 256; const g = c.getContext("2d")!; g.textAlign = "center"; g.textBaseline = "middle"; let fs = Math.min(210, 700 / Math.max(1, t.length)); const font = () => (g.font = `900 ${fs}px "DejaVu Sans", sans-serif`); font(); const over = (g.measureText(t).width + fs * 0.24) / 508; if (over > 1) { fs /= over; font(); } g.shadowColor = "#fff"; g.shadowBlur = 24; g.fillStyle = "#fff"; const ink = () => { const I = ICONS[t]; if (I) { g.beginPath(); for (const q of I) q.forEach(([px, py], i) => (i ? g.lineTo(px, py) : g.moveTo(px, py))), g.closePath(); if (p.solid) { g.shadowBlur = 0; g.lineWidth = 26; g.lineJoin = "round"; g.strokeStyle = "#08060f"; g.stroke(); } g.fill(); } else { if (p.solid) { g.shadowBlur = 0; g.lineWidth = fs * 0.24; g.lineJoin = "round"; g.strokeStyle = "#08060f"; g.strokeText(t, 256, 134); } g.fillText(t, 256, 134); } }; ink(); g.shadowBlur = 0; ink(); x = new THREE.CanvasTexture(c); tex.set(t, x); return x; };
    keys.forEach((k) => draw(k.t));
    const m = new THREE.SpriteMaterial({ map: draw(keys[0].t), color: hdr(col, p.gain ?? 1.5), transparent: true, depthWrite: false, depthTest: false, fog: false, blending: p.solid ? THREE.NormalBlending : THREE.AdditiveBlending }), s = new THREE.Sprite(m), size = p.size ?? 3; s.renderOrder = 8; const at = (p.pos ?? [0, 9, 0]) as V3;
    const holder = new THREE.Group(); holder.add(s);   // polnoc: a group, so `follow` can carry the number with its owner
    return { object: holder, update: (f) => { let k = keys[0]; for (const q of keys) if (q.f <= f) k = q; m.map = draw(k.t); s.visible = f >= keys[0].f; const pop = 1 + 0.5 * Math.max(0, 1 - (f - k.f) / 4), j = p.glitch ? (hash01(Math.floor(f), seed) - 0.5) * size * 0.16 : 0; s.position.set(at[0] + j, at[1], at[2]); s.scale.set(size * 2 * pop, size * pop, 1); } };
  });

  // ---------------------------------------------------------------- drain: sparks sucked out of one place into another
  /** from, to, n, pal (or color), size, area (how wide they start), swirl, speed, on/off */
  vfx.add("drain", (p, seed) => {
    const n = p.n ?? 90, A = new THREE.Vector3(...(p.from as V3)), B = new THREE.Vector3(...(p.to as V3)), len = A.distanceTo(B), area = p.area ?? len * 0.15, sw = p.swirl ?? len * 0.08, on = p.on ?? -999, off = p.off ?? 1e9, sz = p.size ?? len * 0.012;
    const m = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ color: hdr(p.color ?? PAL[p.pal ?? "blue"][1], p.gain ?? 1.8), fog: false, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }), n); m.frustumCulled = false;
    const dir = B.clone().sub(A).normalize(), u = new THREE.Vector3(0, 1, 0).cross(dir).normalize(), w = dir.clone().cross(u), at = (i: number, k: number, out: THREE.Vector3) => { const a = hash01(i, seed) * 6.283 + k * 4, r = area * hash01(i, seed + 1) * (1 - k) + sw * Math.sin(Math.PI * k); return out.lerpVectors(A, B, k).addScaledVector(u, Math.cos(a) * r).addScaledVector(w, Math.sin(a) * r); };
    const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), P2 = new THREE.Vector3(), S = new THREE.Vector3(), Z = new THREE.Vector3(0, 0, 1);
    return { object: m, update: (f) => { for (let i = 0; i < n; i++) { const T = 24 / (p.speed ?? 1) * (0.7 + hash01(i, seed + 2) * 0.7), c = (f - on) / T - hash01(i, seed + 3) * 1.4, born = on + (Math.floor(c) + hash01(i, seed + 3) * 1.4) * T, k = c - Math.floor(c), e = k ** 1.8, live = (c >= 0 || on < -900) && born <= off;
      at(i, e, P); at(i, Math.min(1, e + 0.04), P2).sub(P); const l = P2.length(); Q.setFromUnitVectors(Z, l > 1e-6 ? P2.divideScalar(l) : Z); const s = live ? sz * (0.5 + hash01(i, seed + 5)) * Math.min(1, k * 6) * (1 - e * 0.5) : 0; m.setMatrixAt(i, M.compose(P, Q, S.set(s, s, s * (1.5 + e * 9)))); } m.instanceMatrix.needsUpdate = true; } };
  });
  /** stars over the horizon; `out` = the frame they start to go out (sweeping up from the horizon over `sweep` frames) */
  vfx.add("skystars", (p, seed) => {
    const n = p.n ?? 260, R = p.r ?? 620, geo = new THREE.BufferGeometry(), pos = new Float32Array(n * 3), col = new Float32Array(n * 3), m = new THREE.PointsMaterial({ map: disc(), size: p.size ?? 15, vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false });
    const q = Array.from({ length: n }, (_, i) => { const a = Math.PI + 0.7 + hash01(i, seed) * (Math.PI - 1.4), h = 0.12 + hash01(i, seed + 1) * 1.0; pos.set([Math.cos(a) * Math.cos(h) * R, Math.sin(h) * R, Math.sin(a) * Math.cos(h) * R], i * 3); return { h: (h - 0.12) / 1.0, b: 0.35 + hash01(i, seed + 2) ** 2 * 1.4, c: new THREE.Color(i % 5 ? "#dfe6ff" : "#ffe0b0") }; });
    geo.setAttribute("position", new THREE.BufferAttribute(pos, 3)); geo.setAttribute("color", new THREE.BufferAttribute(col, 3)); const o = new THREE.Points(geo, m); o.frustumCulled = false; o.renderOrder = -6;
    return { object: o, update: (f) => { q.forEach((s, i) => { const d = f - (p.out ?? 1e9) - s.h * (p.sweep ?? 24), k = d < 0 ? 1 : d < 3 ? 1.8 : 0, b = s.b * k * (0.85 + 0.15 * Math.sin(f * 0.3 + i * 2)); col.set([s.c.r * b, s.c.g * b, s.c.b * b], i * 3); }); geo.attributes.color.needsUpdate = true; } };
  });
  /** an eye that opens in the ground: pos, w (width), yaw (degrees), on, grow, color; the pupil slides by look [{f,v}] (-1..1), the lids by open [{f,v}] (0..1) */
  vfx.add("groundeye", (p, seed) => {
    const W = p.w ?? 90, on = p.on ?? 0, grow = p.grow ?? 8, m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, fog: false, side: THREE.DoubleSide, uniforms: { uO: { value: 0 }, uT: { value: 0 }, uL: { value: 0 }, uK: { value: 1 }, uC: { value: hdr(p.color ?? "#ffb21e", p.gain ?? 1.5) } }, vertexShader: `varying vec2 vP; void main() { vP = uv * 2.0 - 1.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
      fragmentShader: `varying vec2 vP; uniform float uO, uT, uL, uK; uniform vec3 uC; ${NOISE} void main() { vec2 q = vP * vec2(1.25, 0.85); float ax = abs(q.x); q.y -= q.x * 0.16 * uK; float lid = ax < 1.0 ? pow(1.0 - ax * ax, 0.85) * 0.52 * uO : 0.0; float d = lid - abs(q.y); float edge = n(q * 14.0) * 0.03;
        vec2 e = q - vec2(uL * 0.3, 0.0); float r = length(e), a = atan(e.y, e.x); float iris = smoothstep(0.5, 0.46, r), rays = 0.45 + 0.55 * n(vec2(a * 14.0, r * 5.0 - uT)); float slit = smoothstep(0.012, 0.035, abs(e.x) - 0.075 * sqrt(max(0.0, 1.0 - pow(e.y / 0.46, 2.0))) * step(abs(e.y), 0.46)); float in_ = smoothstep(0.0, 0.02, d - edge) * step(0.02, uO);
        vec3 c = mix(uC * 0.28, uC * (0.35 + rays) * mix(vec3(1.0), vec3(1.0, 0.45, 0.2), smoothstep(0.15, 0.48, r)), iris); c += vec3(1.0, 0.95, 0.75) * smoothstep(0.24, 0.05, r) * 0.7; c *= slit; float halo = exp(-max(0.0, -d) * 7.0) * uO * smoothstep(1.0, 0.6, length(vP));
        gl_FragColor = vec4(mix(uC * 0.8, c, in_), max(in_, halo * 0.75)); }` });
    const g = new THREE.Group(), o = new THREE.Mesh(new THREE.PlaneGeometry(W * 1.6, W * 1.2), m), lamp = new THREE.PointLight(p.color ?? "#ffb21e", 0, W * 3, 1.2); g.position.set(...((p.pos ?? [0, 0.2, 0]) as V3)); g.rotation.y = (p.yaw ?? 0) * d2r; o.rotation.x = -Math.PI / 2; lamp.position.y = W * 0.12; g.add(o, lamp); void seed;
    m.uniforms.uK.value = p.side ?? 1;
    return { object: g, update: (f) => { const u = Math.max(0, Math.min(1, (f - on) / grow)), e = (u < 1 ? 1 - (1 - u) ** 3 : 1) * (p.open ? evalTrack(p.open, f) : 1); m.uniforms.uO.value = e; m.uniforms.uT.value = f / 30; m.uniforms.uL.value = p.look ? evalTrack(p.look, f) : 0; lamp.intensity = e * (p.lamp ?? W * 22); g.visible = u > 0; } };
  });

  /** a billowing explosion: pos, size, pal, on, life; the fire cools into smoke */
  vfx.add("blast", (p, seed) => {
    const [c0, c1, c2] = PAL[p.pal ?? "gold"], R = p.size ?? 20, on = p.on ?? 0, life = p.life ?? 34, g = new THREE.Group(); g.position.set(...((p.pos ?? [0, 0, 0]) as V3));
    const geo = new THREE.IcosahedronGeometry(1, 5), ms: { m: THREE.ShaderMaterial; o: THREE.Mesh; d: THREE.Vector3; k: number; t: number }[] = [];
    for (let i = 0; i < (p.n ?? 9); i++) { const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, fog: false, uniforms: { uK: { value: 0 }, uS: { value: i * 3.7 + (seed % 17) }, uA: { value: hdr(c0, 1.9) }, uB: { value: hdr(c1, 1.5) }, uC: { value: hdr(c2, 0.7) }, uD: { value: new THREE.Color(p.smoke ?? "#17131f") } },
      vertexShader: `uniform float uK, uS; varying float vN, vF; float h3(vec3 p) { p = fract(p * 0.3183 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); } float n3(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f); return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y), mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
        void main() { vec3 q = position * 2.2 + uS + vec3(0.0, -uK * 1.6, 0.0); vN = n3(q) * 0.6 + n3(q * 2.3) * 0.28 + n3(q * 5.0) * 0.12; vec4 mv = modelViewMatrix * vec4(position * (0.7 + vN * 0.75), 1.0); vF = abs(dot(normalize(normalMatrix * normal), normalize(mv.xyz))); gl_Position = projectionMatrix * mv; }`,
      fragmentShader: `uniform float uK; uniform vec3 uA, uB, uC, uD; varying float vN, vF; void main() { float t = vN * 1.15 + 0.35 - uK * 1.35; vec3 c = mix(uD, uC, smoothstep(0.0, 0.25, t)); c = mix(c, uB, smoothstep(0.2, 0.5, t)); c = mix(c, uA, smoothstep(0.5, 0.85, t)); gl_FragColor = vec4(c, smoothstep(0.05, 0.45, vF) * (1.0 - smoothstep(0.55, 1.0, uK))); }` });
      const o = new THREE.Mesh(geo, m), a = hash01(i, seed) * 6.283, e = hash01(i, seed + 1) * 1.6 - 0.5; o.renderOrder = 4; g.add(o); ms.push({ m, o, d: i ? new THREE.Vector3(Math.cos(a) * Math.cos(e), Math.sin(e), Math.sin(a) * Math.cos(e)) : new THREE.Vector3(), k: i ? 0.35 + hash01(i, seed + 2) * 0.35 : 0.7, t: i ? hash01(i, seed + 3) * 0.12 : 0 }); }
    const lamp = new THREE.PointLight(c1, 0, R * 9, 1.3); g.add(lamp);
    return { object: g, update: (f) => { const u = (f - on) / life; g.visible = u >= 0 && u < 1.15; if (!g.visible) return; for (const q of ms) { const k = Math.max(0, Math.min(1, u - q.t)), e = 1 - (1 - k) ** 4; q.m.uniforms.uK.value = k; q.o.position.copy(q.d).multiplyScalar(R * 0.75 * e); q.o.position.y += R * 0.25 * k; q.o.scale.setScalar(Math.max(0.001, R * q.k * (0.15 + 0.85 * e))); q.o.visible = k > 0 && k < 1; } lamp.intensity = (p.lamp ?? R * 60) * Math.max(0, 1 - u) ** 2; } };
  });
  /** the glowing arc a blow leaves in the air: pos, r, a0/a1 (degrees it sweeps from and to), rot [x,y,z] degrees, pal, on, sweep (frames), life, w (width) */
  vfx.add("slash", (p) => {
    const [c0, c1] = PAL[p.pal ?? "blue"], R = p.r ?? 20, a0 = (p.a0 ?? -60) * d2r, a1 = (p.a1 ?? 120) * d2r, on = p.on ?? 0, sw = p.sweep ?? 5, life = p.life ?? 12, w = p.w ?? 0.35, N = 60, geo = new THREE.BufferGeometry(), pos: number[] = [], uv: number[] = [], idx: number[] = [];
    for (let i = 0; i <= N; i++) { const a = a0 + ((a1 - a0) * i) / N, t = Math.sin(Math.PI * Math.min(1, (i / N) * 1.0)) ** 0.7; pos.push(Math.cos(a) * R, Math.sin(a) * R, 0, Math.cos(a) * R * (1 - w * t), Math.sin(a) * R * (1 - w * t), 0); uv.push(i / N, 1, i / N, 0); if (i < N) idx.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 2, i * 2 + 1, i * 2 + 3); }
    geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); geo.setIndex(idx);
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, side: THREE.DoubleSide, uniforms: { uH: { value: 0 }, uD: { value: 0 }, uA: { value: hdr(c0, 1.8) }, uB: { value: hdr(c1, 1.4) } }, vertexShader: `varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
      fragmentShader: `varying vec2 vUv; uniform float uH, uD; uniform vec3 uA, uB; ${NOISE} void main() { float s = n(vec2(vUv.y * 16.0, vUv.x * 5.0)); float k = step(vUv.x, uH) * smoothstep(uH - 0.95, uH, vUv.x) * (0.35 + 0.65 * s) * smoothstep(0.0, 0.5, vUv.y); gl_FragColor = vec4(mix(uB, uA, smoothstep(0.7, 1.0, vUv.y)) * k * (1.0 - uD) * 1.5, 1.0); }` });
    const o = new THREE.Mesh(geo, m); o.position.set(...((p.pos ?? [0, 0, 0]) as V3)); const q = (p.rot ?? [0, 0, 0]) as V3; o.rotation.set(q[0] * d2r, q[1] * d2r, q[2] * d2r); o.renderOrder = 7; o.frustumCulled = false;
    return { object: o, update: (f) => { const t = f - on; o.visible = t >= 0 && t < sw + life; m.uniforms.uH.value = Math.min(1, (t + 1) / sw); m.uniforms.uD.value = Math.max(0, (t - sw) / life); } };
  });
  /** a horizontal lens streak on a bright point: pos, size, color, k keys via `lit` [{f,v}] */
  vfx.add("flare", (p) => {
    const g = new THREE.Group(), S = p.size ?? 60, mk = (w: number, hh: number, k: number) => { const s = glowSprite(p.color ?? "#9fd0ff", k, 1); s.scale.set(w, hh, 1); s.material.depthTest = false; s.renderOrder = 9; g.add(s); return { s, w, hh }; }; g.position.set(...((p.pos ?? [0, 0, 0]) as V3));
    const l = [mk(S * 2.6, S * 0.05, 1.6), mk(S * 1.3, S * 0.12, 0.8), mk(S * 0.5, S * 0.5, 0.7), mk(S * 0.06, S * 0.9, 0.7)];
    return { object: g, update: (f) => { const v = p.lit ? evalTrack(p.lit, f) : 1; g.visible = v > 0.01; for (const q of l) q.s.scale.set(q.w * v, q.hh * (0.5 + 0.5 * v), 1); } };
  });

  // ---------------------------------------------------------------- bound to the camera
  const screen = (frag: string, uniforms: Record<string, { value: unknown }>, additive = true) => {
    const m = new THREE.ShaderMaterial({ transparent: true, depthTest: false, depthWrite: false, fog: false, blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending, uniforms, vertexShader: `varying vec2 vUv; void main() { vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`, fragmentShader: frag });
    const o = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m); o.frustumCulled = false; o.renderOrder = 50; return { o, m };
  };
  /** the picture in negative for a frame or two, on the hardest hits: at = list of frames */
  vfx.add("invert", (p) => { const { o, m } = screen(`uniform float uK; void main() { gl_FragColor = vec4(vec3(uK), 1.0); }`, { uK: { value: 1 } }); m.blending = THREE.CustomBlending; m.blendEquation = THREE.AddEquation; m.blendSrc = THREE.OneMinusDstColorFactor; m.blendDst = THREE.ZeroFactor; o.renderOrder = 60; const at = (p.at ?? [0]) as number[]; return { object: o, update: (f) => { o.visible = at.includes(Math.ceil(f)); } }; });
  /** a full-frame flash: on (frame), life (frames to fade), color, k (strength, keep it under 0.8) */
  vfx.add("flash", (p) => { const { o, m } = screen(`uniform vec3 uC; uniform float uA; void main() { gl_FragColor = vec4(uC, uA); }`, { uC: { value: new THREE.Color(p.color ?? "#ffffff") }, uA: { value: 0 } }, true); const on = p.on ?? 0, life = p.life ?? 6, k = p.k ?? 0.7; return { object: o, update: (f) => { const u = (f - on) / life; o.visible = u >= 0 && u < 1; m.uniforms.uA.value = k * (1 - u) ** 1.6; } }; });
  /** rays that rush toward a point of the frame: at [x, y] (0..1), color, k, on, off */
  vfx.add("speedlines", (p, seed) => { const { o, m } = screen(`varying vec2 vUv; uniform float uT, uA; uniform vec2 uP; uniform vec3 uC; ${NOISE} void main() { vec2 d = (vUv - uP) * vec2(0.5625, 1.0); float a = atan(d.y, d.x) * 28.0, r = length(d); float s = n(vec2(a, floor(uT) * 7.3)) * 0.65 + n(vec2(a * 2.7, floor(uT) * 3.1)) * 0.35; gl_FragColor = vec4(uC, smoothstep(0.58, 0.75, s) * smoothstep(0.16, 0.55, r) * uA); }`, { uT: { value: 0 }, uA: { value: p.k ?? 0.5 }, uP: { value: new THREE.Vector2(...((p.at ?? [0.5, 0.55]) as [number, number])) }, uC: { value: new THREE.Color(p.color ?? "#ffffff") } }, false); return { object: o, update: (f) => { m.uniforms.uT.value = f / 2 + (seed % 9); o.visible = f >= (p.on ?? -999) && f < (p.off ?? 1e9); } }; });
};
