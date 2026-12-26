// The trial ground (22.12.2026, film "zero"): a round square of dark flagstones with glowing rune rings, fire bowls on pillars,
// a night town with lit windows all round it, a town hall with a clock, wooded foothills. The black mountain behind the town
// is not here: it is the titan "gora" (vfx/tytan.ts), so it can open its eyes. The camera looks toward -Z.
import * as THREE from "three";
import { hash01, rng } from "../core/rng";
import { makeCanvas, noiseCanvas } from "../tex/textures";
import { groundRelief } from "../tex/relief";
import { vfx, type Vfx } from "../vfx";
import { buildHouses, type House } from "./domy";

export type ArenaParams = { seed: number; hall: boolean; /** nothing at all: open space for shots away from the town */ empty?: boolean; bowls: boolean; roofs: boolean; rune: string; runeGain: number; houses: number; lit: number; /** frame at which every roof slides off */ drop?: number; /** frame at which something knocks the tower of the town hall over */ hallHit?: number; /** houses keep out of these rectangles */ clear: [number, number, number, number][] };
export const ARENA_DEFAULTS: ArenaParams = { seed: 5, hall: true, bowls: true, roofs: true, rune: "#4a8dff", runeGain: 1.1, houses: 150, lit: 0.55, clear: [] };
export const HALL: [number, number] = [-30, -86];

export const buildArena = (scene: THREE.Scene, p: ArenaParams, seed: number): Vfx[] => {
  const r = rng(p.seed), fx: Vfx[] = [];
  // flagstones
  const { canvas, ctx } = makeCanvas(1024), base = noiseCanvas({ size: 1024, seed: 9, dark: "#33324a", light: "#6a6886", baseCells: 10, octaves: 5, contrast: 1.4, grain: 0.35 });
  ctx.drawImage(base, 0, 0);
  for (let y = 0; y < 8; y++) for (let x = -1; x < 6; x++) { const w = 1024 / 5, h = 128, ox = (y % 2) * w * 0.5; ctx.fillStyle = `rgba(${hash01(x * 9 + y, 3) > 0.5 ? "150,150,205" : "8,6,22"},${0.05 + hash01(x + y * 7, 4) * 0.2})`; ctx.fillRect(x * w + ox, y * h, w, h); ctx.strokeStyle = "rgba(6,5,16,0.95)"; ctx.lineWidth = 7; ctx.strokeRect(x * w + ox, y * h, w, h); ctx.strokeStyle = "rgba(170,175,230,0.22)"; ctx.lineWidth = 2; ctx.strokeRect(x * w + ox + 5, y * h + 5, w - 10, h - 10); }
  const before = new Set(scene.children);
  const plaza = new THREE.Mesh(new THREE.CircleGeometry(40, 96), groundRelief(canvas, 7, { repeat: [7, 7], strength: 1.6, roughness: 0.5 })); plaza.rotation.x = -Math.PI / 2; plaza.position.y = 0; plaza.receiveShadow = true; scene.add(plaza);
  const soil = new THREE.Mesh(new THREE.CircleGeometry(900, 64), groundRelief(noiseCanvas({ size: 512, seed: 4, dark: "#12131f", light: "#2c3044", baseCells: 12, octaves: 5, contrast: 1.4, grain: 0.3 }), 8, { repeat: [90, 90], strength: 1.4, roughness: 0.95 })); soil.rotation.x = -Math.PI / 2; soil.position.y = -0.12; soil.receiveShadow = true; scene.add(soil);
  // rune rings
  const rm = new THREE.MeshBasicMaterial({ color: new THREE.Color(p.rune).multiplyScalar(p.runeGain), fog: false }), flat = (g: THREE.BufferGeometry, y: number) => { const o = new THREE.Mesh(g, rm); o.rotation.x = -Math.PI / 2; o.position.y = y; scene.add(o); return o; };
  flat(new THREE.RingGeometry(13.8, 14.05, 96), 0.03); flat(new THREE.RingGeometry(17.4, 17.6, 96), 0.03); flat(new THREE.RingGeometry(30, 30.3, 96), 0.03);
  const marks = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 0.02, 1), rm, 96), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), S = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0);
  for (let i = 0; i < 96; i++) { const a = (Math.floor(i / 3) / 32) * Math.PI * 2 + ((i % 3) - 1) * 0.034, R = 15.7 + (hash01(i, 6) - 0.5) * 1.6; marks.setMatrixAt(i, M.compose(P.set(Math.cos(a) * R, 0.03, Math.sin(a) * R), Q.setFromAxisAngle(Y, -a + (hash01(i, 7) > 0.6 ? 0.8 : 0)), S.set(0.4 + hash01(i, 8) * 1.5, 1, 0.16))); } scene.add(marks);
  // low wall and fire bowls round the edge
  const stone = new THREE.MeshStandardMaterial({ color: "#3d3b54", roughness: 0.8 }), dark = new THREE.MeshStandardMaterial({ color: "#25233a", roughness: 0.8 });
  const block = (geo: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, ry = 0) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.rotation.y = ry; o.castShadow = o.receiveShadow = true; scene.add(o); return o; };
  for (let i = 0; i < 40; i++) { const a = (i / 40) * Math.PI * 2, x = Math.cos(a) * 37, z = Math.sin(a) * 37; if (i % 5 === 0 || z > 22) continue; block(new THREE.BoxGeometry(5.0, 1.5, 1.2), i % 2 ? stone : dark, x, 0.75, z, -a + Math.PI / 2); }
  if (p.bowls) for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI * 2 + 0.39, x = Math.cos(a) * 33, z = Math.sin(a) * 33; if (z > 20) continue; block(new THREE.CylinderGeometry(0.75, 1.05, 6.4, 8), stone, x, 3.2, z); block(new THREE.CylinderGeometry(1.5, 0.8, 1.0, 8), dark, x, 6.8, z); block(new THREE.BoxGeometry(2.4, 0.7, 2.4), dark, x, 0.35, z); const f = vfx.get("flame")({ pos: [x, 7.1, z], size: 2.6, gain: 1.15, light: Math.abs(z) < 34 && z < 0 ? 26 : 0, reach: 26 }, seed + i * 17); scene.add(f.object); fx.push(f); }
  // the town: streets in arcs round the square, every house on its own plot (gaps and alleys, no walls inside walls)
  const homes: House[] = [];
  for (let ring = 0; ring < 5; ring++) {
    const R = 55 + ring * 17; let a = Math.PI - 0.06 + r() * 0.05, last = 0, run = 0;
    while (a < Math.PI * 2 + 0.06) {
      const w = 7.5 + r() * 4.5, d = 7.5 + r() * 2, arc = R * Math.hypot(1.12 * Math.sin(a), Math.cos(a)), gap = ++run % 4 ? 0.9 + r() * 0.7 : 4.5; a += (last / 2 + w / 2 + (last ? gap : 0)) / arc; last = w;
      const x = Math.cos(a) * R * 1.12, z = Math.sin(a) * R, h = 9 + r() * 8 + ring * 2.6; if (a > Math.PI * 2 + 0.06) break;
      if ((p.hall && Math.hypot(x - HALL[0], z - HALL[1]) < 22) || p.clear.some(([x0, z0, x1, z1]) => x > x0 - w * 0.75 && x < x1 + w * 0.75 && z > z0 - w * 0.75 && z < z1 + w * 0.75)) continue;
      homes.push({ x, z, w, h, d, yaw: Math.atan2(-x, -z), hip: w < 9 && r() < 0.3, lit: p.lit });
    }
  }
  const town = buildHouses(homes, p.seed, { walls: ["#5a5484", "#48527c", "#6c5a7a", "#54607e", "#75606c"], roofs: ["#3a3266", "#5c2a4c", "#2a4068", "#4a3670", "#55382f"], roof: p.roofs, drop: p.drop }); scene.add(town.group);
  if (p.drop !== undefined) fx.push({ object: new THREE.Group(), update: town.update });
  if (p.hall) { const keepScene = scene, body = new THREE.Group(), tower = new THREE.Group(); keepScene.add(body, tower); const put = (o: THREE.Object3D, up = false) => { (up ? tower : body).add(o); return o; };
    const [x, z] = HALL, m1 = new THREE.MeshStandardMaterial({ color: "#57507e", roughness: 0.8 }), rf = new THREE.MeshStandardMaterial({ color: "#2b2152", roughness: 0.6, flatShading: true }), lamp = new THREE.MeshBasicMaterial({ color: new THREE.Color("#ffd27a").multiplyScalar(1.3) });
    put(block(new THREE.BoxGeometry(26, 18, 14), m1, x, 9, z)); put(block(new THREE.ConeGeometry(14, 9, 4).rotateY(Math.PI / 4).scale(1.35, 1, 0.8), rf, x, 22.4, z)); put(block(new THREE.BoxGeometry(8, 34, 8), m1, x, 17, z + 4), true); put(block(new THREE.BoxGeometry(9.4, 1.4, 9.4), dark, x, 34.4, z + 4), true); put(block(new THREE.ConeGeometry(6.4, 13, 4).rotateY(Math.PI / 4), rf, x, 41.5, z + 4), true);
    const face = new THREE.Mesh(new THREE.CylinderGeometry(2.7, 2.7, 0.3, 32).rotateX(Math.PI / 2), lamp); face.position.set(x, 28, z + 8.1); put(face, true); for (const [l, a] of [[1.9, 0.5], [1.3, 2.4]]) { const q = new THREE.Mesh(new THREE.BoxGeometry(0.3, l, 0.1).translate(0, l / 2, 0), dark); q.position.set(x, 28, z + 8.35); q.rotation.z = a; put(q, true); }
    for (let i = 0; i < 10; i++) { const q = new THREE.Mesh(new THREE.BoxGeometry(1.5, 3, 0.2), lamp); q.position.set(x + (i % 5 - 2) * 4.7 + (i % 5 === 2 ? 99 : 0), i < 5 ? 5 : 12, z + 7.1); put(q); } 
    if (p.hallHit !== undefined) { const hit = p.hallHit; fx.push({ object: new THREE.Group(), update: (f) => { const t = Math.max(0, f - hit), a = Math.min(1.45, t * t * 0.0016 + t * 0.022); tower.position.set(x, 0, z + 4); for (const o of tower.children) o.position.set(o.userData.x ??= o.position.x - x, o.position.y, o.userData.z ??= o.position.z - z - 4); tower.rotation.z = a; tower.position.y = -Math.min(6, t * 0.16); } }); } }
  // foothills and pines between the town and the mountain
  const hill = new THREE.MeshStandardMaterial({ color: "#20243a", roughness: 1, flatShading: true }), pines = new THREE.InstancedMesh(new THREE.ConeGeometry(1, 1, 6), new THREE.MeshStandardMaterial({ color: "#1d3a3e", roughness: 0.9, flatShading: true }), 260); let pn = 0;
  for (let i = 0; i < 16; i++) { const a = Math.PI + (i / 15) * Math.PI, R = 175 + (i % 3) * 26, x = Math.cos(a) * R * 1.1, z = Math.sin(a) * R, w = 40 + r() * 26, h = 14 + r() * 17, o = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 2), hill); o.position.set(x, -2, z); o.scale.set(w, h, w * 0.7); o.receiveShadow = true; scene.add(o);
    for (let q = 0; q < 16 && pn < 260; q++) { const t = r() * 6.28, u = Math.sqrt(r()) * 0.75, px = Math.cos(t) * u, pz = Math.sin(t) * u, hh = 7 + r() * 7; pines.setMatrixAt(pn++, M.compose(P.set(x + px * w, -2 + h * Math.sqrt(1 - u * u) * 0.95 + hh * 0.4, z + pz * w * 0.7), Q.identity(), S.set(hh * 0.32, hh, hh * 0.32))); } }
  pines.count = pn; pines.frustumCulled = false; scene.add(pines);
  if (p.empty) { for (const o of [...scene.children]) if (!before.has(o)) scene.remove(o); return []; }
  return fx;
};
