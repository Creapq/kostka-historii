// Skała z twarzą (film „Echo Odpowiada Na Pytania”): duży kanciasty głaz z narysowaną twarzą, która zmienia miny,
// mówi (usta w rytm słów), nuci (nuty wylatują z ust), pęka (rysa rośnie) i zrasta się. Spadające kamienie.
// Wszystko jest funkcją numeru klatki (bez stanu), zgodnie z zasadą silnika.
import * as THREE from "three";
import type { Registry } from "../core/registry";
import { rng, hash01 } from "../core/rng";
import { EXPRESSIONS, drawFace, Mouth } from "../avatar/faces";

type Key = { f: number; v: any };
const at = (keys: Key[] | undefined, f: number, dflt: any) => {
  let v = dflt;
  for (const k of keys ?? []) if (f >= k.f) v = k.v;
  return v;
};
const lerpKeys = (keys: { f: number; v: number }[] | undefined, f: number, dflt: number) => {
  if (!keys || !keys.length) return dflt;
  if (f <= keys[0].f) return keys[0].v;
  for (let i = 1; i < keys.length; i++) {
    if (f <= keys[i].f) {
      const a = keys[i - 1], b = keys[i], u = (f - a.f) / Math.max(1, b.f - a.f);
      return a.v + (b.v - a.v) * (u * u * (3 - 2 * u));
    }
  }
  return keys[keys.length - 1].v;
};
const inRanges = (r: [number, number][] | undefined, f: number) => (r ?? []).some(([a, b]) => f >= a && f < b);

const STONE = "#8d8698";

function rockGeometry(seed: number) {
  const g = new THREE.IcosahedronGeometry(1, 1);
  const r = rng(seed), pos = g.attributes.position as THREE.BufferAttribute;
  const seen = new Map<string, number>();
  for (let i = 0; i < pos.count; i++) {
    const key = [pos.getX(i), pos.getY(i), pos.getZ(i)].map((v) => v.toFixed(3)).join(",");
    let k = seen.get(key);
    if (k === undefined) { k = 0.86 + r() * 0.26; seen.set(key, k); }
    pos.setXYZ(i, pos.getX(i) * k, pos.getY(i) * k, pos.getZ(i) * k);
  }
  g.computeVertexNormals();
  return g.toNonIndexed();
}

// crack: a jagged polyline from the top down across the face; `amount` 0..1 = how much of it is drawn
function drawCrack(g: CanvasRenderingContext2D, S: number, amount: number, seed: number) {
  if (amount <= 0.001) return;
  const r = rng(seed);
  const pts: [number, number][] = [[0.62, 0.0]];
  for (let i = 1; i <= 12; i++) pts.push([0.62 + (r() - 0.5) * 0.18 - i * 0.012, i / 12]);
  const n = amount * (pts.length - 1);
  g.strokeStyle = "#141018"; g.lineCap = "round"; g.lineJoin = "round";
  g.lineWidth = 0.028 * S;
  g.beginPath();
  g.moveTo(pts[0][0] * S, pts[0][1] * S);
  for (let i = 1; i <= Math.floor(n); i++) g.lineTo(pts[i][0] * S, pts[i][1] * S);
  const fr = n - Math.floor(n), i0 = Math.floor(n);
  if (i0 + 1 < pts.length && fr > 0) g.lineTo((pts[i0][0] + (pts[i0 + 1][0] - pts[i0][0]) * fr) * S, (pts[i0][1] + (pts[i0 + 1][1] - pts[i0][1]) * fr) * S);
  g.stroke();
  // side branches
  g.lineWidth = 0.014 * S;
  for (let b = 2; b < Math.floor(n); b += 3) {
    const [x, y] = pts[b], d = b % 2 ? 1 : -1;
    g.beginPath(); g.moveTo(x * S, y * S); g.lineTo((x + d * 0.08) * S, (y + 0.05) * S); g.lineTo((x + d * 0.13) * S, (y + 0.04) * S); g.stroke();
  }
}

function noteTexture() {
  const S = 128, c = document.createElement("canvas");
  c.width = c.height = S;
  const g = c.getContext("2d")!;
  g.fillStyle = "#fff6c8"; g.strokeStyle = "#fff6c8"; g.lineWidth = 9;
  g.beginPath(); g.ellipse(46, 92, 20, 15, -0.4, 0, Math.PI * 2); g.fill();
  g.beginPath(); g.moveTo(64, 88); g.lineTo(64, 20); g.lineTo(96, 34); g.stroke();
  return new THREE.CanvasTexture(c);
}

/**
 * params: pos [x,y,z] (bottom centre), size (height in studs, default 12), rotY (deg),
 * faces [{f, v: expression}], talk [[f0,f1]...], hum [[f0,f1]...], blink true/false,
 * crack [{f, v 0..1}], shake [[f0,f1]...], look [{f, v:[x,y]}]
 */
export function registerSkala(vfx: Registry<any>) {
vfx.add("skala", (p: Record<string, any>, seed: number) => {
  const size = p.size ?? 12, base: [number, number, number] = p.pos ?? [0, 0, -14];
  const root = new THREE.Group();
  root.position.set(...base);
  root.rotation.y = THREE.MathUtils.degToRad(p.rotY ?? 0);
  const body = new THREE.Mesh(rockGeometry(seed + 7), new THREE.MeshStandardMaterial({ color: p.color ?? STONE, roughness: 0.95, flatShading: true }));
  body.scale.set(size * 0.62, size * 0.5, size * 0.42);
  body.position.y = size * 0.46;
  body.castShadow = body.receiveShadow = true;
  root.add(body);
  // a few loose boulders at the foot
  const r = rng(seed + 3);
  for (let i = 0; i < 5; i++) {
    const s = size * (0.06 + r() * 0.07);
    const m = new THREE.Mesh(rockGeometry(seed + 20 + i), new THREE.MeshStandardMaterial({ color: STONE, roughness: 0.95, flatShading: true }));
    m.scale.setScalar(s);
    const a = -1.2 + i * 0.6;
    m.position.set(Math.sin(a) * size * 0.68, s * 0.7, Math.cos(a) * size * 0.4);
    m.castShadow = m.receiveShadow = true;
    root.add(m);
  }
  // face decal on the front
  const S = 512, cv = document.createElement("canvas");
  cv.width = cv.height = S;
  const ctx = cv.getContext("2d")!;
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  const face = new THREE.Mesh(new THREE.PlaneGeometry(size * 0.8, size * 0.8),
    new THREE.MeshStandardMaterial({ map: tex, transparent: true, roughness: 0.9, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4 }));
  face.position.set(0, size * 0.47, size * 0.42 * 1.0);
  root.add(face);
  // crack over the whole rock front (separate, bigger decal)
  const cv2 = document.createElement("canvas");
  cv2.width = cv2.height = S;
  const ctx2 = cv2.getContext("2d")!;
  const tex2 = new THREE.CanvasTexture(cv2);
  const crack = new THREE.Mesh(new THREE.PlaneGeometry(size * 1.0, size * 0.95),
    new THREE.MeshBasicMaterial({ map: tex2, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -6 }));
  crack.position.set(0, size * 0.48, size * 0.42 * 0.95);
  root.add(crack);
  // hum notes
  const NT = noteTexture(), notes: THREE.Sprite[] = [];
  for (let i = 0; i < 6; i++) {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: NT, transparent: true, depthWrite: false, fog: false }));
    s.scale.setScalar(size * 0.09);
    root.add(s); notes.push(s);
  }
  let lastKey = "", lastCrack = -1;
  const update = (f: number) => {
    const fi = Math.floor(f);
    const name = at(p.faces, fi, "neutralTalk");
    const spec = EXPRESSIONS[name] ?? EXPRESSIONS.neutralTalk;
    const talking = inRanges(p.talk, fi);
    const mouths: Mouth[] = ["smallD", "o", "bigD", "dash"];
    const mouth = talking ? mouths[Math.floor(hash01(Math.floor(fi / 3), seed) * 4)] : undefined;
    const blink = p.blink !== false && (fi + seed * 13) % 97 < 4;
    const look = at(p.look, fi, undefined);
    const key = name + (mouth ?? "") + (blink ? "b" : "") + (look ? look.join(",") : "");
    if (key !== lastKey) {
      ctx.clearRect(0, 0, S, S);
      drawFace(ctx, S, spec, { mouth, blink, look });
      tex.needsUpdate = true; lastKey = key;
    }
    const c = Math.round(lerpKeys(p.crack, fi, 0) * 60) / 60;
    if (c !== lastCrack) {
      ctx2.clearRect(0, 0, S, S);
      drawCrack(ctx2, S, c, seed + 99);
      tex2.needsUpdate = true; lastCrack = c;
    }
    const sh = inRanges(p.shake, fi) ? 1 : 0;
    root.position.x = base[0] + sh * Math.sin(f * 2.7) * size * 0.012;
    root.rotation.z = sh * Math.sin(f * 3.3) * 0.006;
    const humming = inRanges(p.hum, fi);
    notes.forEach((s, i) => {
      const cyc = 40, ph = ((f + i * (cyc / notes.length)) % cyc) / cyc;
      s.visible = humming;
      s.position.set(size * (0.05 + Math.sin(ph * 6 + i) * 0.12), size * (0.42 + ph * 0.55), size * 0.45);
      (s.material as THREE.SpriteMaterial).opacity = Math.sin(ph * Math.PI);
    });
  };
  update(0);
  return { object: root, update };
});

/** falling stones: count, area [x0, z0, x1, z1], top (y), start (local frame), every (frames between), size */
vfx.add("kamienie", (p: Record<string, any>, seed: number) => {
  const n = p.count ?? 14, area: number[] = p.area ?? [-6, -12, 6, -6], top = p.top ?? 14, start = p.start ?? 0, every = p.every ?? 3;
  const g = new THREE.Group(), r = rng(seed), stones: { m: THREE.Mesh; x: number; z: number; t0: number; spin: number; s: number }[] = [];
  for (let i = 0; i < n; i++) {
    const s = (p.size ?? 0.7) * (0.6 + r() * 0.8);
    const m = new THREE.Mesh(rockGeometry(seed + i), new THREE.MeshStandardMaterial({ color: STONE, roughness: 0.95, flatShading: true }));
    m.scale.setScalar(s);
    m.castShadow = true;
    g.add(m);
    stones.push({ m, x: area[0] + r() * (area[2] - area[0]), z: area[1] + r() * (area[3] - area[1]), t0: start + i * every + r() * every, spin: (r() - 0.5) * 0.4, s });
  }
  const update = (f: number) => {
    for (const st of stones) {
      const t = f - st.t0;
      st.m.visible = t >= 0;
      if (t < 0) continue;
      const gAcc = 0.06; // studs per frame²
      const tHit = Math.sqrt((2 * (top - st.s)) / gAcc);
      let y: number;
      if (t < tHit) y = top - 0.5 * gAcc * t * t;
      else { const tb = t - tHit, v = gAcc * tHit * 0.25; y = st.s + Math.max(0, v * tb - 0.5 * gAcc * tb * tb); }
      st.m.position.set(st.x, y, st.z);
      st.m.rotation.set(t * st.spin, t * st.spin * 0.7, 0);
    }
  };
  update(0);
  return { object: g, update };
});
}
