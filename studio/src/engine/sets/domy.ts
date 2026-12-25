// Houses for the night town (25.12.2026, films "ostatni" and "wszystkie"; Michał: buildings should look natural, nothing may overlap).
// One builder for the ring of streets round the square (arena) and for the blocks of town torn out of the ground (vfx "dzielnica"):
// a plinth, a gabled or hipped roof with eaves, a chimney, a door, windows with frames and sills, a timber band. Everything instanced.
import * as THREE from "three";
import { hash01 } from "../core/rng";

export type House = { x: number; z: number; w: number; h: number; d: number; yaw: number; y?: number; hip?: boolean; c?: number; lit?: number };
type Mats = { walls?: string[]; roofs?: string[]; window?: THREE.MeshBasicMaterial; /** frame at which the roofs come off (the nearest to the middle first) */ drop?: number; roof?: boolean };
const WALLS = ["#7a6f9c", "#64749c", "#8c7488", "#977468", "#6b8494", "#8a8098"], ROOFS = ["#4a3c86", "#86385c", "#365488", "#5c4080", "#7a4a3c"];

/** a gabled prism, 1 x 1 x 1: the ridge runs along x, eaves at y = 0 */
const prism = () => {
  const p = [[-0.5, 0, 0.5], [0.5, 0, 0.5], [0.5, 1, 0], [-0.5, 1, 0], [-0.5, 0, -0.5], [0.5, 0, -0.5]], f = [[0, 1, 2], [0, 2, 3], [5, 4, 3], [5, 3, 2], [4, 0, 3], [1, 5, 2], [4, 5, 1], [4, 1, 0]], v: number[] = [];
  for (const t of f) for (const i of t) v.push(...p[i]);
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(v, 3)); g.computeVertexNormals(); return g;
};

export const buildHouses = (list: House[], seed: number, o: Mats = {}) => {
  const g = new THREE.Group(), n = list.length, M = new THREE.Matrix4(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), S = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0), X = new THREE.Vector3(1, 0, 0), c = new THREE.Color(), q2 = new THREE.Quaternion();
  const std = (rough: number, flat = false) => new THREE.MeshStandardMaterial({ roughness: rough, flatShading: flat }), box = new THREE.BoxGeometry(1, 1, 1);
  const win = o.window ?? new THREE.MeshBasicMaterial({ color: new THREE.Color("#ffb648").multiplyScalar(1.15) });
  const inst = (geo: THREE.BufferGeometry, m: THREE.Material, cap: number, shadow = true) => { const q = new THREE.InstancedMesh(geo, m, Math.max(1, cap)); q.count = 0; q.frustumCulled = false; q.castShadow = q.receiveShadow = shadow; g.add(q); return q; };
  // room for every detail: tall houses have more windows, and drawing past the buffer turns the whole frame into huge triangles
  const cells = list.reduce((a, h) => a + Math.max(2, Math.round(h.h / 4.6)) * (h.w > 9 ? 3 : 2), 0);
  const walls = inst(box, std(0.85), n * 3), trim = inst(box, std(0.8), n * 12 + cells * 6), gable = inst(prism(), std(0.7, true), n), hip = inst(new THREE.ConeGeometry(Math.SQRT1_2, 1, 4).rotateY(Math.PI / 4).translate(0, 0.5, 0), std(0.7, true), n), glass = inst(box, win, cells, false), dark = inst(box, new THREE.MeshStandardMaterial({ color: "#1a1c34", roughness: 0.25, metalness: 0.2 }), cells, false);
  const put = (m: THREE.InstancedMesh, h: House, x: number, y: number, z: number, sx: number, sy: number, sz: number, col?: string, k = 1) => { if (m.count >= m.instanceMatrix.count) throw new Error(`buildHouses: za mało miejsca (${m.instanceMatrix.count}) na elementy domów`); Q.setFromAxisAngle(Y, h.yaw); P.set(x, 0, z).applyQuaternion(Q); P.set(P.x + h.x, (h.y ?? 0) + y, P.z + h.z); m.setMatrixAt(m.count, M.compose(P, Q, S.set(sx, sy, sz))); if (col) m.setColorAt(m.count, c.set(col).multiplyScalar(k)); return m.count++; };
  const tops: { m: THREE.InstancedMesh; i: number; h: House; s: THREE.Vector3; y: number }[] = [];
  list.forEach((h, i) => {
    const R = (k: number) => hash01(i * 13 + k, seed), col = (o.walls ?? WALLS)[(h.c ?? Math.floor(R(1) * 6)) % (o.walls ?? WALLS).length], rc = (o.roofs ?? ROOFS)[Math.floor(R(2) * 5) % (o.roofs ?? ROOFS).length], k = 0.82 + R(3) * 0.3, floors = Math.max(2, Math.round(h.h / 4.6)), fh = h.h / floors, u = Math.min(h.w, 9) / 9;
    put(walls, h, 0, h.h / 2, 0, h.w, h.h, h.d, col, k); put(trim, h, 0, 0.4, 0, h.w + 0.35, 0.8, h.d + 0.35, "#3a384e"); put(trim, h, 0, h.h - 0.18, 0, h.w + 0.3, 0.36, h.d + 0.3, col, k * 0.62);
    for (let f = 1; f < floors; f++) put(trim, h, 0, f * fh, 0, h.w + 0.16, 0.2, h.d + 0.16, col, k * 0.6);
    const rh = h.hip ? h.w * 0.85 : h.d * (0.55 + R(4) * 0.2), s = new THREE.Vector3(h.w + 1.0, rh, h.d + 1.1), m = h.hip ? hip : gable;
    if (o.roof !== false) { tops.push({ m, i: put(m, h, 0, h.h, 0, s.x, s.y, s.z, rc, 0.85 + R(5) * 0.35), h, s, y: h.h }); if (o.drop === undefined && !h.hip) { const cx = (R(6) < 0.5 ? -1 : 1) * h.w * 0.27, cz = -h.d * 0.2; put(walls, h, cx, h.h + rh * 0.62 + 0.5, cz, 0.95, rh * 0.5 + 1.6, 0.95, "#5a4a58"); put(trim, h, cx, h.h + rh * 0.87 + 1.35, cz, 1.25, 0.3, 1.25, "#2e2a3e"); } }
    const zf = h.d / 2, cols = h.w > 9 ? 3 : 2, door = Math.floor(R(7) * cols), step = h.w / cols;
    put(trim, h, (door - (cols - 1) / 2) * step, 1.75, zf + 0.06, 1.9 * u + 0.4, 3.5, 0.24, "#2a2438"); put(trim, h, (door - (cols - 1) / 2) * step, 1.6, zf + 0.14, 1.5 * u + 0.3, 3.0, 0.24, ["#7a3a3c", "#3a5a6a", "#5a4a2e"][i % 3]);
    for (let f = 0; f < floors; f++) for (let q = 0; q < cols; q++) { if (!f && q === door) continue; const x = (q - (cols - 1) / 2) * step, y = (f + 0.56) * fh, ww = Math.min(1.35, step * 0.46), wh = Math.min(2.0, fh * 0.46); put(trim, h, x, y, zf + 0.03, ww + 0.4, wh + 0.4, 0.2, "#d8cfe0", 0.42); put(R(20 + f * 4 + q) < (h.lit ?? 0.55) ? glass : dark, h, x, y, zf + 0.09, ww, wh, 0.2); put(trim, h, x, y, zf + 0.17, 0.1, wh, 0.12, "#2a2438"); put(trim, h, x, y - wh / 2 - 0.22, zf + 0.16, ww + 0.6, 0.18, 0.5, "#d8cfe0", 0.5); }
  });
  g.traverse((m) => { const q = m as THREE.InstancedMesh; if (q.isInstancedMesh && q.instanceColor) q.instanceColor.needsUpdate = true; });
  const drop = o.drop;
  return { group: g, window: win, update: (f: number) => { if (drop === undefined) return; for (const [j, t] of tops.entries()) {
    const { h } = t, wait = Math.hypot(h.x, h.z) * 0.05 + hash01(j, seed + 5) * 5, a = Math.max(0, f - drop - wait), G = 0.055, land = (0.42 + Math.sqrt(0.42 * 0.42 + 2 * G * (t.y - 0.4))) / G, u = Math.min(a, land), y = t.y + 0.42 * u - (G * u * u) / 2, out = (h.d * 0.5 + t.s.y * 0.55 + 1.2) * (u / land);
    Q.setFromAxisAngle(Y, h.yaw); P.set(0, 0, out).applyQuaternion(Q); q2.setFromAxisAngle(X, 1.25 * (u / land)); Q.multiply(q2); t.m.setMatrixAt(t.i, M.compose(P.set(P.x + h.x, y, P.z + h.z), Q, t.s)); } gable.instanceMatrix.needsUpdate = hip.instanceMatrix.needsUpdate = true; } };
};
