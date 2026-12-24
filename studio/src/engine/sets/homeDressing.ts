// Built-in furnishing for the home/kitchen set (Michał 21.12 after „drzwi”: „sceneria wybrakowana i biedna”).
// The bot used to build the kitchen itself from bare boxes pushed against the wall: a grey room, a black stone band,
// flickering faces where its boxes met the wall. Now the set brings a full, colourful home in the channel's glossy
// toy style, and a story only says which stretches of the back wall must stay free (for its own door, hook, sign).
//
// Room (kitchen.ts): back wall face z = -D/2 + 0.3, left wall face x = -W/2 + 0.3, floor y = 0, open toward +Z/+X.
// Rule kept everywhere here: no two faces share a plane. Every piece stands GAP off the wall it touches, every flat
// thing lies GAP above what it lies on, and pieces that touch are given different depths.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { makeCanvas, toTexture } from "../tex/textures";

export type HomeDressing = "full" | "none";
export type DressingParams = { clock?: number;
  width: number; depth: number; height: number;
  window: { z: number; width: number; y0: number; y1: number };
  /** x ranges on the back wall to keep empty (a story's own door, hook, sign), e.g. [[3, 8.5], [-0.5, 1.7]] */
  clear: [number, number][];
  /** cabinet and accent colours (toy palette) */
  cabinets: string; counter: string; fridge: string; accent: string;
};

const GAP = 0.03;
const glossy = (color: string, rough = 0.35) => new THREE.MeshPhysicalMaterial({ color, roughness: rough, clearcoat: 0.5, clearcoatRoughness: 0.2 });
const matte = (color: string, rough = 0.8) => new THREE.MeshStandardMaterial({ color, roughness: rough });

const framedPicture = (seed: number) => {
  // a small cheerful painting: sky, hills, a sun, or a house; drawn, not photographic
  const { canvas, ctx } = makeCanvas(128, 96);
  const skies = ["#8fc4f0", "#f6c88a", "#b8e0f0", "#f0b0c0"], hills = ["#6ab04c", "#3a9a7a", "#8ac85a", "#e0a040"];
  ctx.fillStyle = skies[seed % 4]; ctx.fillRect(0, 0, 128, 96);
  ctx.fillStyle = "#ffe26a"; ctx.beginPath(); ctx.arc(30 + (seed * 23) % 70, 28, 12, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = hills[seed % 4]; ctx.beginPath(); ctx.moveTo(0, 70); ctx.quadraticCurveTo(40, 40, 80, 66); ctx.quadraticCurveTo(105, 52, 128, 62); ctx.lineTo(128, 96); ctx.lineTo(0, 96); ctx.fill();
  if (seed % 2) { ctx.fillStyle = "#e8604a"; ctx.fillRect(78, 50, 22, 18); ctx.fillStyle = "#8a3a2a"; ctx.beginPath(); ctx.moveTo(74, 52); ctx.lineTo(89, 38); ctx.lineTo(104, 52); ctx.fill(); }
  return toTexture(canvas);
};

/** at = the hour shown (19 = seven o'clock, 7.5 = half past seven); without it the plain clock of the earlier films */
const clockFace = (at?: number) => {
  const { canvas, ctx } = makeCanvas(128);
  ctx.fillStyle = "#fffaf0"; ctx.beginPath(); ctx.arc(64, 64, 62, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = "#2a2a30";
  for (let k = 0; k < 12; k++) { const a = (k / 12) * Math.PI * 2; ctx.beginPath(); ctx.arc(64 + Math.sin(a) * 50, 64 - Math.cos(a) * 50, k % 3 ? 3 : 6, 0, Math.PI * 2); ctx.fill(); }
  if (at !== undefined) {
    ctx.strokeStyle = "#2a2a30"; ctx.lineCap = "round";
    for (const [h, len, w] of [[(at % 1) * 2 * Math.PI, 42, 5], [((at % 12) / 12) * 2 * Math.PI, 26, 8]]) { const a = h - Math.PI / 2; // the cap of the turned cylinder shows the picture a quarter turn on
      ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(64, 64); ctx.lineTo(64 + Math.sin(a) * len, 64 - Math.cos(a) * len); ctx.stroke(); }
    return toTexture(canvas);
  }
  ctx.strokeStyle = "#2a2a30"; ctx.lineCap = "round"; ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(64, 64); ctx.lineTo(64, 30); ctx.stroke();
  ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(64, 64); ctx.lineTo(92, 74); ctx.stroke();
  return toTexture(canvas);
};

export const buildHomeDressing = (scene: THREE.Scene, p: DressingParams) => {
  const W = p.width, D = p.depth, H = p.height;
  const BZ = -D / 2 + 0.3 + GAP; // in front of the back wall
  const LX = -W / 2 + 0.3 + GAP; // in front of the left wall
  const free = (x0: number, x1: number) => !p.clear.some(([a, b]) => x1 > Math.min(a, b) && x0 < Math.max(a, b));
  const root = new THREE.Group();
  const add = (geo: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, parent: THREE.Object3D = root) => {
    const mesh = new THREE.Mesh(geo, m); mesh.position.set(x, y, z); parent.add(mesh); return mesh;
  };
  const rbox = (w: number, h: number, d: number, r = 0.08) => new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2 - 0.001, h / 2 - 0.001, d / 2 - 0.001));

  const cab = glossy(p.cabinets), top = glossy(p.counter, 0.45), knob = glossy("#f4d06a", 0.25), white = glossy("#fbf8f2");

  // 1. kitchen run on the back wall, left part: lower cabinets, worktop, tiled backsplash, a stove with a pot,
  //    open shelf with colourful jars. x from the left wall to about -6.
  const k0 = -W / 2 + 0.35, k1 = -6.2;
  if (free(k0, k1)) {
    const len = k1 - k0, cx = (k0 + k1) / 2, depth = 2.0, ch = 3.0;
    add(rbox(len, ch, depth, 0.1), cab, cx, ch / 2 + GAP, BZ + depth / 2);
    const doors = Math.max(2, Math.round(len / 2.2)), dw = len / doors;
    for (let i = 0; i < doors; i++) {
      const x = k0 + dw * (i + 0.5);
      add(rbox(dw - 0.22, ch - 0.6, 0.08, 0.03), glossy(i % 2 ? p.cabinets : p.accent), x, ch / 2 + 0.05, BZ + depth + 0.04);
      add(new THREE.SphereGeometry(0.11, 12, 8), knob, x + (i % 2 ? -1 : 1) * (dw / 2 - 0.45), ch * 0.62, BZ + depth + 0.16);
    }
    add(rbox(len + 0.2, 0.24, depth + 0.3, 0.06), top, cx, ch + 0.12 + GAP * 2, BZ + (depth + 0.3) / 2 - 0.02);
    // backsplash: a band of glossy tiles drawn on one panel (one face, so nothing can flicker)
    const { canvas, ctx } = makeCanvas(512, 128);
    ctx.fillStyle = "#f6f2ea"; ctx.fillRect(0, 0, 512, 128);
    const tiles = ["#7ec8c0", "#f2f0e8", "#f6b8a0", "#f2f0e8"];
    for (let i = 0; i < 16; i++) for (let j = 0; j < 4; j++) { ctx.fillStyle = tiles[(i + j) % 4]; ctx.fillRect(i * 32 + 2, j * 32 + 2, 28, 28); }
    add(new THREE.BoxGeometry(len, 2.2, 0.08), new THREE.MeshPhysicalMaterial({ map: toTexture(canvas, [len / 8, 1]), roughness: 0.25, clearcoat: 0.6 }), cx, ch + 0.3 + 1.1, BZ + 0.04);
    // stove plate and a red pot with a lid, a kettle
    const sx = k0 + len * 0.3;
    add(new THREE.BoxGeometry(2.0, 0.06, 1.5), matte("#2a2a30", 0.5), sx, ch + 0.27 + GAP * 3, BZ + 1.1);
    add(new THREE.CylinderGeometry(0.55, 0.5, 0.75, 20), glossy("#e0503a"), sx - 0.45, ch + 0.3 + 0.4 + GAP * 4, BZ + 1.1);
    add(new THREE.CylinderGeometry(0.58, 0.58, 0.08, 20), glossy("#c8402e"), sx - 0.45, ch + 0.3 + 0.82 + GAP * 5, BZ + 1.1);
    add(new THREE.SphereGeometry(0.42, 16, 12), glossy("#3a8ae0"), sx + 0.55, ch + 0.3 + 0.42 + GAP * 4, BZ + 1.05);
    // fruit bowl
    const fx = k0 + len * 0.78;
    add(new THREE.CylinderGeometry(0.65, 0.4, 0.35, 20), white, fx, ch + 0.3 + 0.2 + GAP * 4, BZ + 1.0);
    [["#e84a3a", -0.22, 0], ["#f2c230", 0.2, 0.05], ["#6ab04c", 0, -0.2]].forEach(([c, dx, dz]) => add(new THREE.SphereGeometry(0.24, 14, 10), glossy(c as string), fx + (dx as number), ch + 0.3 + 0.55 + GAP * 5, BZ + 1.0 + (dz as number)));
    // open shelf with jars, above the backsplash
    const shelfY = ch + 3.2;
    add(rbox(len - 0.6, 0.18, 1.0, 0.05), glossy("#c89a62", 0.5), cx, shelfY, BZ + 0.5);
    const jars = ["#e84a3a", "#f2c230", "#3a8ae0", "#6ab04c", "#e87ab0", "#f08a24"];
    const nj = Math.floor((len - 1.2) / 0.9);
    for (let i = 0; i < nj; i++) {
      const x = k0 + 0.9 + i * 0.9, hgt = 0.6 + ((i * 7) % 3) * 0.18;
      add(new THREE.CylinderGeometry(0.3, 0.3, hgt, 16), glossy(jars[i % jars.length], 0.2), x, shelfY + 0.09 + hgt / 2 + GAP, BZ + 0.5);
      add(new THREE.CylinderGeometry(0.32, 0.32, 0.12, 16), white, x, shelfY + 0.09 + hgt + 0.06 + GAP * 2, BZ + 0.5);
    }
  }

  // 2. fridge (mint, rounded) with a handle and three magnets
  const fx0 = -5.9, fx1 = -3.3;
  if (free(fx0, fx1)) {
    const fw = fx1 - fx0, fh = 7.2, fd = 2.0, cx = (fx0 + fx1) / 2;
    add(rbox(fw, fh, fd, 0.3), glossy(p.fridge, 0.25), cx, fh / 2 + GAP, BZ + fd / 2);
    add(new THREE.BoxGeometry(fw - 0.1, 0.06, 0.05), matte("#4a6a64", 0.6), cx, fh * 0.68, BZ + fd + 0.01);
    add(rbox(0.16, 1.6, 0.2, 0.06), glossy("#f2f2f2", 0.2), fx1 - 0.4, fh * 0.82, BZ + fd + 0.1);
    add(rbox(0.16, 1.4, 0.2, 0.06), glossy("#f2f2f2", 0.2), fx1 - 0.4, fh * 0.48, BZ + fd + 0.1);
    [["#e84a3a", -0.5, 6.4], ["#f2c230", 0.1, 5.9], ["#3a8ae0", -0.2, 3.8]].forEach(([c, dx, y]) => add(new THREE.CylinderGeometry(0.16, 0.16, 0.08, 12).rotateX(Math.PI / 2), glossy(c as string), cx + (dx as number), y as number, BZ + fd + 0.05));
    // a child's drawing on the fridge
    add(new THREE.BoxGeometry(1.1, 0.8, 0.02), new THREE.MeshStandardMaterial({ map: framedPicture(3), roughness: 0.9 }), cx - 0.2, 4.9, BZ + fd + 0.02);
  }

  // 3. middle of the back wall: two framed pictures and a wall clock (skipped where the story keeps the wall free)
  const pics: [number, number, number, number][] = [[-1.4, 7.2, 2.0, 1.5], [1.4, 6.6, 1.5, 1.9]];
  pics.forEach(([x, y, w, h], i) => {
    if (!free(x - w / 2 - 0.2, x + w / 2 + 0.2)) return;
    add(rbox(w + 0.3, h + 0.3, 0.14, 0.05), glossy(["#c89a62", "#e8604a"][i], 0.4), x, y, BZ + 0.07);
    add(new THREE.BoxGeometry(w, h, 0.04), new THREE.MeshStandardMaterial({ map: framedPicture(i), roughness: 0.6 }), x, y, BZ + 0.14 + 0.02 + GAP);
  });
  if (free(-0.6, 0.6)) {
    add(new THREE.CylinderGeometry(0.62, 0.62, 0.16, 28).rotateX(Math.PI / 2), glossy("#3a8ae0"), 0, 9.4, BZ + 0.08);
    add(new THREE.CylinderGeometry(0.54, 0.54, 0.02, 28).rotateX(Math.PI / 2), new THREE.MeshStandardMaterial({ map: clockFace(p.clock), roughness: 0.5 }), 0, 9.4, BZ + 0.16 + 0.01 + GAP);
  }

  // 4. right part of the back wall: a sideboard with a plant, a lamp and books
  const s0 = 9.0, s1 = 13.8;
  if (free(s0, s1)) {
    const sw = s1 - s0, cx = (s0 + s1) / 2, sh = 2.8, sd = 1.6;
    add(rbox(sw, sh, sd, 0.1), glossy("#e8a040", 0.4), cx, sh / 2 + GAP, BZ + sd / 2);
    for (const i of [0, 1]) add(rbox(sw / 2 - 0.3, sh - 0.6, 0.08, 0.03), glossy("#f2c268", 0.4), s0 + sw * (0.25 + 0.5 * i), sh / 2, BZ + sd + 0.04);
    // potted plant: pot + three leafy spheres
    add(new THREE.CylinderGeometry(0.5, 0.38, 0.8, 16), glossy("#d8603a"), s0 + 0.9, sh + 0.4 + GAP * 2, BZ + 0.8);
    [[0, 1.3, 0, 0.62], [-0.35, 1.05, 0.15, 0.45], [0.35, 1.1, -0.1, 0.48]].forEach(([dx, dy, dz, r]) => add(new THREE.SphereGeometry(r, 14, 10), glossy("#4aa850", 0.5), s0 + 0.9 + dx, sh + dy + GAP * 2, BZ + 0.8 + dz));
    // table lamp with a glowing shade
    add(new THREE.CylinderGeometry(0.12, 0.3, 1.2, 12), glossy("#f4efe6"), s1 - 1.0, sh + 0.6 + GAP * 2, BZ + 0.8);
    const shade = new THREE.MeshStandardMaterial({ color: "#ffe2a0", emissive: new THREE.Color("#ffcf70"), emissiveIntensity: 0.6, roughness: 0.7 });
    add(new THREE.CylinderGeometry(0.4, 0.62, 0.8, 18, 1, true), shade, s1 - 1.0, sh + 1.55 + GAP * 2, BZ + 0.8);
    // books
    ["#3a8ae0", "#e84a3a", "#6ab04c", "#f2c230"].forEach((c, i) => add(rbox(0.22, 0.9 - (i % 2) * 0.15, 0.7, 0.03), glossy(c, 0.5), cx - 0.2 + i * 0.26, sh + 0.45 - (i % 2) * 0.075 + GAP * 2, BZ + 0.6));
    // picture above
    add(rbox(2.4, 1.6, 0.14, 0.05), glossy("#3a8ae0", 0.4), cx, 6.3, BZ + 0.07);
    add(new THREE.BoxGeometry(2.1, 1.3, 0.04), new THREE.MeshStandardMaterial({ map: framedPicture(2), roughness: 0.6 }), cx, 6.3, BZ + 0.16 + 0.02 + GAP);
  }

  // 5. skirting board along the back wall (in pieces between kept-free ranges) and the left wall
  const sk = matte("#f4efe6", 0.5);
  const cuts = [-W / 2 + 0.3, ...p.clear.flat().sort((a, b) => a - b), W / 2].sort((a, b) => a - b);
  for (let i = 0; i + 1 < cuts.length; i += 1) {
    const a = cuts[i], b = cuts[i + 1], mid = (a + b) / 2;
    if (b - a < 0.4 || !free(mid - 0.01, mid + 0.01)) continue;
    add(new THREE.BoxGeometry(b - a, 0.45, 0.12), sk, mid, 0.225 + GAP, BZ + 0.06);
  }
  add(new THREE.BoxGeometry(0.12, 0.45, D * 1.2), sk, LX + 0.06, 0.225 + GAP, D * 0.1 - 0.05);

  // 5b. crown moulding under the ceiling along the whole back and left wall (above any door sign), so even a
  //     kept-free stretch of wall has a finished edge in the frame
  const crown = glossy("#fbf6ee", 0.4);
  add(new THREE.BoxGeometry(W, 0.5, 0.3), crown, 0, H - 0.25 - GAP, BZ + 0.15);
  add(new THREE.BoxGeometry(0.3, 0.5, D * 1.2), crown, LX + 0.15, H - 0.25 - GAP * 2, D * 0.1 - 0.05);

  // 6. left wall: curtains beside the window, a radiator under it, a tall plant in the corner toward the camera
  const { z: wz, width: ww, y0: wy0, y1: wy1 } = p.window;
  const curtain = glossy("#e86a5a", 0.7);
  for (const s of [-1, 1]) {
    add(rbox(0.3, wy1 - wy0 + 1.6, 1.2, 0.12), curtain, LX + 0.4, (wy0 + wy1) / 2 - 0.3, wz + s * (ww / 2 + 0.45));
  }
  add(new THREE.CylinderGeometry(0.08, 0.08, ww + 2.6, 10).rotateX(Math.PI / 2), glossy("#c89a62"), LX + 0.35, wy1 + 0.6, wz);
  add(rbox(0.5, 1.8, ww - 0.6, 0.12), glossy("#f4f4f4", 0.3), LX + 0.35, 2.2, wz);
  add(new THREE.CylinderGeometry(0.75, 0.55, 1.4, 18), glossy("#3a8ae0"), LX + 1.2, 0.7 + GAP, 4.0);
  [[0, 2.4, 0, 0.9], [-0.3, 1.9, 0.5, 0.7], [0.4, 2.0, -0.4, 0.72], [0.1, 3.0, 0.1, 0.6]].forEach(([dx, dy, dz, r]) => add(new THREE.SphereGeometry(r, 14, 10), glossy("#3a9a4a", 0.5), LX + 1.2 + dx, dy, 4.0 + dz));

  // 7. a round rug in the middle of the floor and a warm pendant lamp
  const { canvas: rc, ctx: rg } = makeCanvas(256);
  ["#e8604a", "#f2c230", "#3a8ae0", "#f6efe0", "#e8604a"].forEach((c, i) => { rg.fillStyle = c; rg.beginPath(); rg.arc(128, 128, 126 - i * 24, 0, Math.PI * 2); rg.fill(); });
  const rug = add(new THREE.CylinderGeometry(4.2, 4.2, 0.04, 48), new THREE.MeshStandardMaterial({ map: toTexture(rc), roughness: 0.95 }), -2.5, 0.02 + GAP, 0.5);
  rug.receiveShadow = true;
  add(new THREE.CylinderGeometry(0.04, 0.04, 2.0, 8), matte("#2a2a30"), -3.0, H - 1.0, -1.5);
  const lampMat = new THREE.MeshStandardMaterial({ color: "#f2c230", roughness: 0.4, side: THREE.DoubleSide });
  add(new THREE.ConeGeometry(1.0, 0.9, 24, 1, true), lampMat, -3.0, H - 2.3, -1.5);
  add(new THREE.SphereGeometry(0.3, 14, 10), new THREE.MeshBasicMaterial({ color: "#fff2c8" }), -3.0, H - 2.65, -1.5);
  const bulb = new THREE.PointLight("#ffd9a0", 6, 22, 1.6); bulb.position.set(-3.0, H - 2.9, -1.5); root.add(bulb);

  root.traverse((o) => { if ((o as THREE.Mesh).isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  rug.castShadow = false;
  scene.add(root);
};

/** wooden plank floor: warm boards with seams and grain (replaces bare concrete in a home) */
export const plankCanvas = (light: string, dark: string) => {
  const S = 512, { canvas, ctx } = makeCanvas(S);
  const a = new THREE.Color(dark), b = new THREE.Color(light), c = new THREE.Color();
  const rows = 8, h = S / rows;
  for (let r = 0; r < rows; r++) {
    let x = -((r * 97) % 180);
    while (x < S) {
      const w = 160 + ((r * 31 + x) % 90);
      c.copy(a).lerp(b, 0.45 + (((r * 13 + x) % 7) / 7) * 0.55);
      ctx.fillStyle = "#" + c.getHexString(); ctx.fillRect(x, r * h, w, h);
      ctx.strokeStyle = "rgba(60,30,10,0.12)"; ctx.lineWidth = 2;
      for (let k = 1; k < 4; k++) { ctx.beginPath(); ctx.moveTo(x, r * h + k * h / 4 + ((x + k) % 5)); ctx.bezierCurveTo(x + w / 3, r * h + k * h / 4 - 4, x + 2 * w / 3, r * h + k * h / 4 + 4, x + w, r * h + k * h / 4); ctx.stroke(); }
      ctx.fillStyle = "rgba(50,25,10,0.55)"; ctx.fillRect(x, r * h, 3, h);
      x += w;
    }
    ctx.fillStyle = "rgba(50,25,10,0.55)"; ctx.fillRect(0, r * h, S, 3);
  }
  return canvas;
};
