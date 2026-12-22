// SET T — sunny toy-town street (Michał 15.12, style of the "Pusto?!" thumbnail): warm brick pavement, light pavements,
// two rows of colourful narrow townhouses with curved gables, white window frames, shop fronts with striped awnings,
// flower boxes, round trees, black street lamps, benches and planters; a rounded skyline closes the far end.
// The street runs along -Z; the camera usually stands near z = 0..10 looking down it.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { rng } from "../core/rng";
import { makeCanvas, toTexture } from "../tex/textures";
import { fieldFromCanvas, reliefMaterial } from "../tex/relief";
import { buildSkyline } from "./skyline";

export type SunnyStreetParams = {
  seed: number;
  /** half width of the roadway (brick) and pavement width */
  road: number; pavement: number;
  /** houses from z0 down to z1 on both sides */
  z0: number; z1: number;
  walls: string[]; roofs: string[]; awnings: string[];
  trees: boolean; lamps: boolean; benches: boolean;
  /** flags over the road, café tables, stands, bicycles, balloons and birds (streetLife.ts); leave it on */
  lively?: boolean;
  /** rectangles [x0, z0, x1, z1] kept free of trees, lamps and benches (a story's own door, bench, stall), so the
   *  street furniture stays on everywhere else. Never switch trees/lamps/benches off for that (21.12, „drzwi”). */
  clear: [number, number, number, number][];
  /** rectangles [x0, z0, x1, z1] in front of a facade where a story puts its own door or shop: every house whose front
   *  touches one gets a plain ground and first floor (no painted windows, door, shop, awning or flower boxes), so the
   *  prop never sits on top of painted windows (21.12, „promise”: the green door cut the windows above it). */
  plain?: [number, number, number, number][];
  /** giants in the shot [x, z, r]: no string of flags hangs through them */
  giants?: [number, number, number][];
};
export const SUNNY_STREET: SunnyStreetParams = {
  seed: 5, road: 8, pavement: 4.5, z0: 14, z1: -150,
  walls: ["#f3d27a", "#f2e6cf", "#e9a98f", "#a9cbe0", "#b8d8b0", "#d9785c", "#f0c0a8", "#e6d3a8"],
  roofs: ["#b8563a", "#8a4a3a", "#5a6a8a", "#a0502e"],
  awnings: ["#e0a020", "#2f8a5a", "#c83a3a", "#3a6ab8"],
  trees: true, lamps: true, benches: true, clear: [],
};

const brickCanvas = (seed: number) => {
  const S = 512, { canvas, ctx } = makeCanvas(S), r = rng(seed), rows = 16, bh = S / rows, bw = bh * 2;
  ctx.fillStyle = "#8a5a48"; ctx.fillRect(0, 0, S, S);
  const base = [new THREE.Color("#c9826a"), new THREE.Color("#b8705a"), new THREE.Color("#d69a7e"), new THREE.Color("#a8644e")];
  for (let y = 0; y < rows; y++)
    for (let x = -1; x < S / bw + 1; x++) {
      const c = base[Math.floor(r() * base.length)].clone().multiplyScalar(0.92 + r() * 0.14);
      ctx.fillStyle = `#${c.getHexString()}`;
      ctx.beginPath(); ctx.roundRect(x * bw + (y % 2) * bw / 2 + 2, y * bh + 2, bw - 4, bh - 4, 5); ctx.fill();
    }
  return canvas;
};
const slabCanvas = () => {
  const S = 256, { canvas, ctx } = makeCanvas(S);
  ctx.fillStyle = "#a9a49c"; ctx.fillRect(0, 0, S, S);
  for (let y = 0; y < 2; y++) for (let x = 0; x < 2; x++) { ctx.fillStyle = (x + y) % 2 ? "#d8d4cc" : "#cfcac2"; ctx.beginPath(); ctx.roundRect(x * 128 + 3, y * 128 + 3, 122, 122, 8); ctx.fill(); }
  return canvas;
};

/** facade of one townhouse: plaster, white-framed windows per floor, a shop front or a door on the ground floor */
const facadeCanvas = (wall: string, floors: number, cols: number, shop: boolean, seed: number, plain = false) => {
  const W = 128 * cols, H = 128 * floors, { canvas, ctx } = makeCanvas(W, H), r = rng(seed);
  ctx.fillStyle = wall; ctx.fillRect(0, 0, W, H);
  const base = new THREE.Color(wall), dark = `#${base.clone().multiplyScalar(0.8).getHexString()}`;
  ctx.fillStyle = dark; for (let f = 1; f < floors; f++) ctx.fillRect(0, f * 128 - 5, W, 8); // string courses
  for (let f = 0; f < (plain ? floors - 2 : floors - 1); f++)
    for (let c = 0; c < cols; c++) {
      const x = c * 128 + 34, y = f * 128 + 22, w = 60, h = 80;
      ctx.fillStyle = "#fbf8f2"; ctx.beginPath(); ctx.roundRect(x - 7, y - 7, w + 14, h + 14, [18, 18, 4, 4]); ctx.fill();
      const glass = ctx.createLinearGradient(x, y, x + w, y + h); glass.addColorStop(0, "#9cc8e8"); glass.addColorStop(1, "#4a7898");
      ctx.fillStyle = glass; ctx.beginPath(); ctx.roundRect(x, y, w, h, [14, 14, 2, 2]); ctx.fill();
      ctx.fillStyle = "#fbf8f2"; ctx.fillRect(x + w / 2 - 3, y, 6, h); ctx.fillRect(x, y + h * 0.42, w, 6);
      if (r() < 0.35) { ctx.fillStyle = ["#2f6a4a", "#3a5a8a", "#8a3a3a"][Math.floor(r() * 3)]; ctx.fillRect(x - 22, y - 4, 14, h + 8); ctx.fillRect(x + w + 8, y - 4, 14, h + 8); } // shutters
    }
  const g0 = (floors - 1) * 128;
  if (plain) return canvas;
  if (shop) {
    ctx.fillStyle = "#3a2a22"; ctx.fillRect(10, g0 + 16, W - 20, 112);
    const glass = ctx.createLinearGradient(0, g0, 0, g0 + 128); glass.addColorStop(0, "#bfe0f4"); glass.addColorStop(1, "#5a88a8");
    ctx.fillStyle = glass; ctx.fillRect(20, g0 + 26, W - 40, 92);
    ctx.fillStyle = "#3a2a22"; for (let k = 1; k < cols * 2; k++) ctx.fillRect((k * W) / (cols * 2) - 3, g0 + 26, 6, 92);
  } else {
    const dx = Math.floor(r() * cols) * 128 + 36;
    ctx.fillStyle = ["#5a3a28", "#2f5a4a", "#3a4a7a"][Math.floor(r() * 3)];
    ctx.beginPath(); ctx.roundRect(dx, g0 + 20, 56, 108, [28, 28, 0, 0]); ctx.fill();
    ctx.fillStyle = "#e8c060"; ctx.beginPath(); ctx.arc(dx + 44, g0 + 80, 4, 0, Math.PI * 2); ctx.fill();
  }
  return canvas;
};
const stripes = (a: string) => {
  const { canvas, ctx } = makeCanvas(128, 32);
  for (let k = 0; k < 8; k++) { ctx.fillStyle = k % 2 ? "#fbf6ea" : a; ctx.fillRect(k * 16, 0, 16, 32); }
  return toTexture(canvas);
};

/** a curved (bell) gable outline, 1 wide, 1 tall, base at y = 0 */
const gableShape = (kind: number) => {
  const s = new THREE.Shape();
  s.moveTo(-0.5, 0);
  if (kind === 0) { s.lineTo(-0.5, 0.25); s.quadraticCurveTo(-0.5, 0.55, -0.22, 0.62); s.lineTo(-0.2, 0.9); s.quadraticCurveTo(0, 1.05, 0.2, 0.9); s.lineTo(0.22, 0.62); s.quadraticCurveTo(0.5, 0.55, 0.5, 0.25); }
  else if (kind === 1) { s.lineTo(-0.5, 0.2); s.lineTo(-0.3, 0.2); s.lineTo(-0.3, 0.5); s.lineTo(-0.12, 0.5); s.lineTo(-0.12, 0.8); s.quadraticCurveTo(0, 0.92, 0.12, 0.8); s.lineTo(0.12, 0.5); s.lineTo(0.3, 0.5); s.lineTo(0.3, 0.2); s.lineTo(0.5, 0.2); }
  else { s.lineTo(0, 0.75); }
  s.lineTo(0.5, 0); s.closePath();
  return s;
};

export const buildSunnyStreet = (scene: THREE.Scene, p: SunnyStreetParams) => {
  const r = rng(p.seed);
  const brick = brickCanvas(p.seed);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(1200, 1200), reliefMaterial(brick, fieldFromCanvas(brick), { repeat: [150, 150], strength: 1.2, cavity: 0.05, roughness: 0.75 }));
  ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);

  const slab = new THREE.MeshStandardMaterial({ map: toTexture(slabCanvas(), [p.pavement / 2, 90]), roughness: 0.8 });
  const kerb = new THREE.MeshStandardMaterial({ color: "#bdb8b0", roughness: 0.7 });
  const len = p.z0 - p.z1 + 60, zc = (p.z0 + p.z1) / 2 - 20;
  for (const sx of [-1, 1]) {
    const pav = new THREE.Mesh(new RoundedBoxGeometry(p.pavement, 0.35, len, 2, 0.12), [slab, slab, slab, slab, slab, slab]);
    pav.position.set(sx * (p.road + p.pavement / 2), 0.175, zc); pav.receiveShadow = true; scene.add(pav);
    const k = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, len, 10), kerb);
    k.rotation.x = Math.PI / 2; k.position.set(sx * p.road, 0.2, zc); scene.add(k);
  }

  const roofMats = p.roofs.map((c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.55 }));
  const white = new THREE.MeshPhysicalMaterial({ color: "#fbf8f2", roughness: 0.4, clearcoat: 0.3 });
  const xFront = p.road + p.pavement;
  for (const sx of [-1, 1]) {
    let z = p.z0, i = 0;
    while (z > p.z1) {
      const w = 7 + r() * 4, floors = 3 + Math.floor(r() * 2), h = floors * 3.6, d = 12, cols = w > 9 ? 3 : 2, shop0 = r() < 0.5;
      const wall = p.walls[Math.floor(r() * p.walls.length)], kind = Math.floor(r() * 3);
      const fx = sx * xFront, plain = (p.plain ?? []).some(([x0, z0, x1, z1]) => fx + 1 > Math.min(x0, x1) && fx - 1 < Math.max(x0, x1) && z > Math.min(z0, z1) && z - w < Math.max(z0, z1));
      const shop = shop0 && !plain;
      const front = new THREE.MeshStandardMaterial({ map: toTexture(facadeCanvas(wall, floors, cols, shop, p.seed * 100 + i + (sx > 0 ? 50 : 0), plain)), roughness: 0.75 });
      const side = new THREE.MeshStandardMaterial({ color: wall, roughness: 0.8 });
      const g = new THREE.Group();
      // local frame: facade faces +z, width along x; rotated so the facade faces the street
      const body = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, 0.35), [side, side, side, side, front, side]);
      body.position.set(0, h / 2, -d / 2); g.add(body);
      const gh = kind === 2 ? 3.2 : 4.5 + r() * 1.5;
      const gable = new THREE.Mesh(new THREE.ExtrudeGeometry(gableShape(kind), { depth: 0.02, bevelEnabled: true, bevelThickness: 0.25, bevelSize: 0.02, bevelSegments: 3 }), side);
      gable.scale.set(w, gh, 1); gable.position.set(0, h, -0.4); g.add(gable);
      const cornice = new THREE.Mesh(new RoundedBoxGeometry(w + 0.4, 0.45, 0.7, 2, 0.18), white);
      cornice.position.set(0, h, 0); g.add(cornice);
      const roofMat = roofMats[Math.floor(r() * roofMats.length)];
      const tri = new THREE.Shape([new THREE.Vector2(-0.52, 0), new THREE.Vector2(0.52, 0), new THREE.Vector2(0, 1)]);
      const roof = new THREE.Mesh(new THREE.ExtrudeGeometry(tri, { depth: 1, bevelEnabled: true, bevelThickness: 0.02, bevelSize: 0.02, bevelSegments: 2 }), roofMat);
      roof.scale.set(w, gh * 0.8, d - 0.8); roof.position.set(0, h, -d); g.add(roof);
      if (r() < 0.6) { const ch = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.5, 2.4, 14), new THREE.MeshStandardMaterial({ color: "#9a5a44", roughness: 0.8 })); ch.position.set((r() - 0.5) * w * 0.5, h + gh * 0.7, -d * 0.6); g.add(ch); }
      if (shop) { // striped awning over the shop front
        const aw = new THREE.Mesh(new THREE.PlaneGeometry(w - 0.6, 2.2), new THREE.MeshStandardMaterial({ map: stripes(p.awnings[Math.floor(r() * p.awnings.length)]), side: THREE.DoubleSide, roughness: 0.6 }));
        aw.rotation.x = -1.05; aw.position.set(0, h - (floors - 1) * 3.6 - 0.2, 0.95); g.add(aw);
        const val = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, w - 0.6, 10), white);
        val.rotation.z = Math.PI / 2; val.position.set(0, h - (floors - 1) * 3.6 - 1.15, 1.85); g.add(val);
      } else if (shop0) r(); // a plain house skips its awning but keeps the draw
      // flower boxes under the first-floor windows
      const floorY = h - 3.6 * (floors - 1) + 0.6;
      for (let c = 0; c < cols; c++) if (r() < 0.6) {
        if (plain) { for (let k = 0; k < 10; k++) r(); continue; } // same random draws, so the other houses stay as they were
        const x = (-0.5 + (c + 0.5) / cols) * w;
        const box = new THREE.Mesh(new RoundedBoxGeometry(1.8, 0.45, 0.5, 2, 0.12), new THREE.MeshStandardMaterial({ color: "#8a5a3a", roughness: 0.8 }));
        box.position.set(x, floorY, 0.3); g.add(box);
        for (let k = 0; k < 5; k++) {
          const fl = new THREE.Mesh(new THREE.SphereGeometry(0.2, 12, 8), new THREE.MeshStandardMaterial({ color: ["#e84a6a", "#f2c230", "#f08ab0", "#ffffff", "#c83a3a"][Math.floor(r() * 5)], roughness: 0.6 }));
          fl.position.set(x - 0.7 + k * 0.35, floorY + 0.35, 0.3 + (r() - 0.5) * 0.2); g.add(fl);
        }
      }
      g.traverse((o) => { o.castShadow = true; o.receiveShadow = true; });
      g.rotation.y = sx < 0 ? Math.PI / 2 : -Math.PI / 2;
      g.position.set(sx * xFront, 0, z - w / 2);
      scene.add(g);
      z -= w + 0.05; i++;
    }
  }

  const bark = new THREE.MeshStandardMaterial({ color: "#6a4a32", roughness: 0.9 });
  const leaves = [new THREE.MeshPhysicalMaterial({ color: "#4fa040", roughness: 0.5, clearcoat: 0.3 }), new THREE.MeshPhysicalMaterial({ color: "#3d8a36", roughness: 0.5, clearcoat: 0.3 })];
  const iron = new THREE.MeshPhysicalMaterial({ color: "#1e2226", roughness: 0.35, clearcoat: 0.5 });
  const glow = new THREE.MeshStandardMaterial({ color: "#fff4d6", emissive: new THREE.Color("#ffe8b0"), emissiveIntensity: 0.6 });
  const xs = p.road + 1.3;
  for (let z = p.z0 - 6, k = 0; z > p.z1; z -= 11, k++) {
    for (const sx of [-1, 1]) {
      const x = sx * xs, odd = (k + (sx > 0 ? 1 : 0)) % 2 === 0;
      const kept = (cx: number, cz: number, rad: number) => (p.clear ?? []).some(([x0, z0, x1, z1]) => cx + rad > Math.min(x0, x1) && cx - rad < Math.max(x0, x1) && cz + rad > Math.min(z0, z1) && cz - rad < Math.max(z0, z1));
      if (kept(x, z, odd && p.trees ? 2.6 : 0.6)) continue;
      if (p.trees && odd) {
        const t = new THREE.Group();
        const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.4, 4.4, 12), bark); trunk.position.y = 2.2; t.add(trunk);
        for (let j = 0; j < 6; j++) {
          const a = j * 1.1, rr = j === 0 ? 0 : 1.1;
          const b = new THREE.Mesh(new THREE.SphereGeometry(1.35 + r() * 0.4, 20, 14), leaves[j % 2]);
          b.position.set(Math.cos(a) * rr, 5.2 + (j === 0 ? 0.9 : r() * 0.6), Math.sin(a) * rr); t.add(b);
        }
        t.traverse((o) => { o.castShadow = true; });
        t.position.set(x, 0.35, z); scene.add(t);
      } else if (p.lamps) {
        const l = new THREE.Group();
        const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.16, 5.2, 12), iron); pole.position.y = 2.6; l.add(pole);
        const base = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.34, 0.6, 12), iron); base.position.y = 0.3; l.add(base);
        const lantern = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.22, 0.7, 6), glow); lantern.position.y = 5.5; l.add(lantern);
        const cap = new THREE.Mesh(new THREE.ConeGeometry(0.42, 0.4, 6), iron); cap.position.y = 6.05; l.add(cap);
        l.traverse((o) => { o.castShadow = true; });
        l.position.set(x, 0.35, z); scene.add(l);
        if (p.benches && k % 3 === 1 && !kept(sx * (xs + 1.6), z - 4, 1.4)) {
          const bn = new THREE.Group(), wood = new THREE.MeshStandardMaterial({ color: "#8a5a32", roughness: 0.6 });
          const seat = new THREE.Mesh(new RoundedBoxGeometry(0.8, 0.15, 2.6, 2, 0.06), wood); seat.position.y = 0.8; bn.add(seat);
          const back = new THREE.Mesh(new RoundedBoxGeometry(0.15, 0.7, 2.6, 2, 0.06), wood); back.position.set(sx * 0.35, 1.25, 0); bn.add(back);
          for (const dz of [-1.1, 1.1]) { const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.8, 8), iron); leg.position.set(0, 0.4, dz); bn.add(leg); }
          bn.traverse((o) => { o.castShadow = true; });
          bn.position.set(sx * (xs + 1.6), 0.35, z - 4); scene.add(bn);
        }
      }
    }
  }
  scene.add(buildSkyline({
    seed: p.seed + 3,
    rows: [{ x: [-60, 60], z: [p.z1 - 40, p.z1 - 10], count: 10, h: [12, 26], towers: 0.25 }],
    walls: p.walls, roofs: p.roofs, window: "#4a7898", dome: "#7fb8c8",
  }));
};
