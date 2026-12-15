// A dense, soft-edged town backdrop: rows of houses, tall blocks and round towers behind a set (Michał 15.12: "więcej
// zabudowy w tle, mniej kanciaste"). Bodies are rounded boxes with a window facade, roofs are bevelled gables, domes
// or rounded hips; a few round towers with domes. Deterministic from the seed. Used by tabletPlaza, townStreet, nightField.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeCanvas } from "../tex/textures";

export type SkylineRow = {
  /** footprint centres are spread over x and z */
  x: [number, number]; z: [number, number];
  count: number;
  /** wall height range, width and depth range (studs) */
  h: [number, number]; w?: [number, number]; d?: [number, number];
  /** chance a building is a round tower with a dome instead of a house */
  towers?: number;
};
export type SkylineOpts = {
  seed: number;
  rows: SkylineRow[];
  /** keep these rectangles free: [x0, x1, z0, z1] */
  avoid?: [number, number, number, number][];
  walls: string[]; roofs: string[]; window: string; dome?: string;
  /** night: share of windows lit and their brightness */
  night?: { lit: number; gain: number; color: string };
  /** buildings face +z (towards the camera) unless they stand to the side: faceX turns them to face the street */
  faceX?: boolean;
};

const facadeCache = new Map<string, THREE.Texture>();
/** one window bay: plaster with soft noise, a window with a rounded top, a sill; lit windows glow at night */
const bayTexture = (wall: string, win: string, glow: string | null) => {
  const key = wall + win + glow;
  const hit = facadeCache.get(key);
  if (hit) return hit;
  const S = 128, { canvas, ctx } = makeCanvas(S);
  ctx.fillStyle = wall; ctx.fillRect(0, 0, S, S);
  const base = new THREE.Color(wall), r = rng(7);
  for (let k = 0; k < 220; k++) { // soft plaster mottling
    const c = base.clone().multiplyScalar(0.9 + r() * 0.16);
    ctx.fillStyle = `#${c.getHexString()}`; ctx.globalAlpha = 0.35;
    ctx.beginPath(); ctx.arc(r() * S, r() * S, 4 + r() * 10, 0, Math.PI * 2); ctx.fill();
  }
  ctx.globalAlpha = 1;
  const x = 40, y = 30, w = 48, h = 66;
  ctx.fillStyle = `#${base.clone().multiplyScalar(1.12).getHexString()}`; // light frame
  ctx.beginPath(); ctx.roundRect(x - 6, y - 6, w + 12, h + 12, [30, 30, 4, 4]); ctx.fill();
  ctx.fillStyle = glow ?? win;
  ctx.beginPath(); ctx.roundRect(x, y, w, h, [24, 24, 3, 3]); ctx.fill();
  ctx.fillStyle = `#${base.clone().multiplyScalar(1.05).getHexString()}`;
  ctx.fillRect(x + w / 2 - 2, y + 4, 4, h - 4); ctx.fillRect(x, y + h * 0.45, w, 4); // mullions
  ctx.fillStyle = `#${base.clone().multiplyScalar(0.7).getHexString()}`;
  ctx.fillRect(x - 8, y + h + 6, w + 16, 7); // sill
  const t = new THREE.CanvasTexture(canvas);
  t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4;
  facadeCache.set(key, t);
  return t;
};

/** emissive mask for lit windows: black except the window panes */
let MASK: THREE.Texture | null = null;
const windowMask = () => {
  if (MASK) return MASK;
  const S = 128, { canvas, ctx } = makeCanvas(S);
  ctx.fillStyle = "#000"; ctx.fillRect(0, 0, S, S);
  ctx.fillStyle = "#fff"; ctx.beginPath(); ctx.roundRect(40, 30, 48, 66, [24, 24, 3, 3]); ctx.fill();
  const t = new THREE.CanvasTexture(canvas);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return (MASK = t);
};

/** a gable roof with softly bevelled edges, 1 x 1 x 1 (width along x, ridge along z, height up) */
let GABLE: THREE.BufferGeometry | null = null;
const gable = () => {
  if (GABLE) return GABLE;
  const s = new THREE.Shape([new THREE.Vector2(-0.5, 0), new THREE.Vector2(0.5, 0), new THREE.Vector2(0, 1)]);
  const g = new THREE.ExtrudeGeometry(s, { depth: 0.94, bevelEnabled: true, bevelThickness: 0.03, bevelSize: 0.035, bevelSegments: 3 });
  g.translate(0, 0, -0.47);
  g.computeVertexNormals();
  return (GABLE = g);
};

export const buildSkyline = (o: SkylineOpts) => {
  const g = new THREE.Group();
  const r = rng(o.seed);
  const pick = <T,>(a: T[]) => a[Math.floor(r() * a.length) % a.length];
  const roofMats = o.roofs.map((c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.7 }));
  const domeMat = new THREE.MeshStandardMaterial({ color: o.dome ?? o.roofs[0], roughness: 0.45, metalness: 0.1 });
  const plainMats = new Map<string, THREE.MeshStandardMaterial>();
  const plain = (c: string) => plainMats.get(c) ?? (plainMats.set(c, new THREE.MeshStandardMaterial({ color: c, roughness: 0.9 })), plainMats.get(c)!);
  const facade = (wall: string, cols: number, rows: number) => {
    const lit = o.night && r() < o.night.lit;
    const tex = bayTexture(wall, o.window, lit ? `#${new THREE.Color(o.night!.color).getHexString()}` : null).clone();
    tex.repeat.set(cols, rows); tex.needsUpdate = true;
    if (!lit) return new THREE.MeshStandardMaterial({ map: tex, roughness: 0.9 });
    const mask = windowMask().clone();
    mask.repeat.set(cols, rows); mask.needsUpdate = true;
    return new THREE.MeshStandardMaterial({ map: tex, roughness: 0.9, emissive: new THREE.Color(o.night!.color), emissiveIntensity: o.night!.gain, emissiveMap: mask });
  };
  const placed: [number, number, number, number][] = [];
  const free = (x0: number, x1: number, z0: number, z1: number) =>
    ![...(o.avoid ?? []), ...placed].some(([a0, a1, b0, b1]) => x0 < a1 && x1 > a0 && z0 < b1 && z1 > b0);

  for (const row of o.rows) {
    for (let i = 0, tries = 0; i < row.count && tries < row.count * 6; tries++) {
      const w = (row.w ?? [9, 18])[0] + r() * ((row.w ?? [9, 18])[1] - (row.w ?? [9, 18])[0]);
      const d = (row.d ?? [8, 14])[0] + r() * ((row.d ?? [8, 14])[1] - (row.d ?? [8, 14])[0]);
      const h = row.h[0] + r() * (row.h[1] - row.h[0]);
      const x = row.x[0] + ((i + r() * 0.8 + 0.1) / row.count) * (row.x[1] - row.x[0]);
      const z = row.z[0] + r() * (row.z[1] - row.z[0]);
      const [fw, fd] = o.faceX ? [d, w] : [w, d];
      if (!free(x - fw / 2, x + fw / 2, z - fd / 2, z + fd / 2)) continue;
      placed.push([x - fw / 2 - 0.5, x + fw / 2 + 0.5, z - fd / 2 - 0.5, z + fd / 2 + 0.5]);
      i++;
      const b = new THREE.Group();
      const wall = pick(o.walls);
      if (r() < (row.towers ?? 0.08)) { // a round tower with a dome and a finial
        const rad = Math.min(w, d) * 0.32, th = h * 1.35;
        const tex = facade(wall, Math.max(3, Math.round((rad * 6.28) / 5)), Math.max(1, Math.round(th / 6)));
        const body = new THREE.Mesh(new THREE.CylinderGeometry(rad, rad * 1.04, th, 32), tex);
        body.position.y = th / 2;
        const cap = new THREE.Mesh(new THREE.SphereGeometry(rad * 1.12, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), domeMat);
        cap.scale.y = 1.25; cap.position.y = th;
        const ring = new THREE.Mesh(new THREE.TorusGeometry(rad * 1.06, rad * 0.08, 10, 40), plain(wall));
        ring.rotation.x = Math.PI / 2; ring.position.y = th;
        const fin = new THREE.Mesh(new THREE.SphereGeometry(rad * 0.18, 16, 12), domeMat);
        fin.position.y = th + rad * 1.4;
        b.add(body, cap, ring, fin);
      } else {
        const cols = Math.max(2, Math.round(w / 4.5)), rows = Math.max(1, Math.round(h / 5));
        const front = facade(wall, cols, rows), side = facade(wall, Math.max(1, Math.round(d / 4.5)), rows), top = plain(wall);
        // RoundedBox keeps BoxGeometry's groups: +x, -x, +y, -y, +z, -z
        const body = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, Math.min(0.9, w * 0.06)), [side, side, top, top, front, front]);
        body.position.y = h / 2;
        b.add(body);
        const roofMat = pick(roofMats), kind = r();
        if (kind < 0.55) { // bevelled gable, ridge along the depth or the width
          const roof = new THREE.Mesh(gable(), roofMat);
          const along = r() < 0.5;
          roof.scale.set((along ? w : d) * 1.08, 3 + r() * Math.min(6, w * 0.35), (along ? d : w) * 1.06);
          if (!along) roof.rotation.y = Math.PI / 2;
          roof.position.y = h - 0.05;
          b.add(roof);
          if (r() < 0.6) { // a round chimney
            const ch = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.7, 3, 16), plain(new THREE.Color(wall).multiplyScalar(0.75).getStyle()));
            ch.position.set((r() - 0.5) * w * 0.5, h + 1.5, (r() - 0.5) * d * 0.4);
            b.add(ch);
          }
        } else if (kind < 0.8) { // rounded hip roof: a squashed half-sphere over the footprint
          const roof = new THREE.Mesh(new THREE.SphereGeometry(0.5, 32, 12, 0, Math.PI * 2, 0, Math.PI / 2), roofMat);
          roof.scale.set(w * 1.06, 3 + r() * 4, d * 1.06);
          roof.position.y = h - 0.1;
          b.add(roof);
        } else { // flat top with a soft parapet and a small dome
          const par = new THREE.Mesh(new RoundedBoxGeometry(w * 1.02, 0.8, d * 1.02, 2, 0.35), plain(new THREE.Color(wall).multiplyScalar(0.85).getStyle()));
          par.position.y = h + 0.3;
          const dm = new THREE.Mesh(new THREE.SphereGeometry(Math.min(w, d) * 0.22, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), domeMat);
          dm.position.y = h + 0.6; dm.scale.y = 1.2;
          b.add(par, dm);
        }
      }
      b.position.set(x, 0, z);
      if (o.faceX) b.rotation.y = x < 0 ? Math.PI / 2 : -Math.PI / 2;
      b.traverse((m) => { (m as THREE.Mesh).receiveShadow = true; });
      g.add(b);
    }
  }
  return g;
};
