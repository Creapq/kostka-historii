// Comic marks that pop up beside a head when the feeling changes: "!" on a shock, sweat drops on worry, a red vein on
// anger, stars on joy, dots on a blank stare. Drawn in code, billboards, about 0.8 s long. Actor "emote": false = none.
import * as THREE from "three";
import { ease } from "../core/ease";
import { hash01 } from "../core/rng";
import { EMOTION, type Emotion } from "../anim/life";

type Mark = "bang" | "sweat" | "vein" | "stars" | "dots";
const MARK: Partial<Record<Emotion, Mark>> = { shock: "bang", worry: "sweat", anger: "vein", joy: "stars", laugh: "stars" };
const LEN = 24, cache = new Map<Mark, THREE.Texture>();

const draw = (m: Mark) => {
  const old = cache.get(m); if (old) return old;
  const c = document.createElement("canvas"); c.width = c.height = 256;
  const g = c.getContext("2d")!;
  g.lineJoin = g.lineCap = "round"; g.strokeStyle = "#1a1420"; g.lineWidth = 16;
  const paint = (fill: string) => { g.stroke(); g.fillStyle = fill; g.fill(); };
  const star = (x: number, y: number, r: number, fill: string) => {
    g.beginPath();
    for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + (i * Math.PI) / 5, q = i % 2 ? r * 0.48 : r; g[i ? "lineTo" : "moveTo"](x + Math.cos(a) * q, y + Math.sin(a) * q); }
    g.closePath(); paint(fill);
  };
  const drop = (x: number, y: number, r: number) => { g.beginPath(); g.moveTo(x, y - r * 1.9); g.quadraticCurveTo(x + r * 1.1, y - r * 0.3, x + r, y + r * 0.2); g.arc(x, y + r * 0.2, r, 0, Math.PI); g.quadraticCurveTo(x - r * 1.1, y - r * 0.3, x, y - r * 1.9); g.closePath(); paint("#5cc8ff"); g.fillStyle = "#eafaff"; g.beginPath(); g.arc(x - r * 0.35, y + r * 0.2, r * 0.24, 0, 7); g.fill(); };
  if (m === "bang") { g.beginPath(); g.moveTo(96, 34); g.lineTo(160, 34); g.lineTo(144, 158); g.lineTo(112, 158); g.closePath(); paint("#ffd91f"); g.beginPath(); g.arc(128, 208, 22, 0, 7); paint("#ffd91f"); }
  if (m === "sweat") { drop(92, 110, 32); drop(170, 178, 24); }
  if (m === "stars") { star(100, 108, 66, "#ffd91f"); star(194, 190, 36, "#ff8ad0"); }
  if (m === "vein") {
    for (const [stroke, w] of [["#1a1420", 40], ["#ff3b3b", 22]] as const) {
      g.strokeStyle = stroke; g.lineWidth = w;
      for (let k = 0; k < 4; k++) { g.save(); g.translate(128, 128); g.rotate((k * Math.PI) / 2); g.beginPath(); g.moveTo(24, 84); g.quadraticCurveTo(26, 26, 84, 24); g.stroke(); g.restore(); }
    }
  }
  if (m === "dots") for (const x of [60, 128, 196]) { g.beginPath(); g.arc(x, 140, 22, 0, 7); paint("#ffffff"); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  cache.set(m, t); return t;
};

/** the marks of one actor: update(f, face point in the world, camera, figure scale) */
export const buildEmotes = (faces: { f: number; v: string }[], frames: number, seed: number) => {
  const object = new THREE.Group(), marks: { at: number; sp: THREE.Sprite; side: number; m: Mark }[] = [];
  let last = -99;
  faces.forEach((k, i) => {
    const at = Math.max(k.f, 0) + (i === 0 ? 4 : 1), m = MARK[EMOTION[k.v] ?? "calm"] ?? (k.v === "blank" ? "dots" : undefined);
    if (!m || at - last < 40 || frames - at < 12 || (i === 0 && hash01(i + 3, seed) < 0.5)) return;
    last = at;
    // toneMapped/bloom: kept just under the bloom threshold so the marks stay crisp
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: draw(m), transparent: true, depthTest: false, depthWrite: false, fog: false, color: "#f2f2f2" }));
    sp.renderOrder = 20; sp.visible = false; object.add(sp);
    marks.push({ at, sp, side: hash01(i * 7 + 1, seed) < 0.5 ? -1 : 1, m });
  });
  const right = new THREE.Vector3();
  const update = (f: number, face: THREE.Vector3, camera: THREE.Camera, scale: number) => {
    right.setFromMatrixColumn(camera.matrixWorld, 0);
    for (const k of marks) {
      const t = f - k.at;
      k.sp.visible = t >= 0 && t < LEN;
      if (!k.sp.visible) continue;
      const s = (t < 5 ? 0.2 + 0.95 * ease("backOut", t / 5) : t > LEN - 6 ? 1 - ease("easeInQuad", (t - LEN + 6) / 6) : 1.05) * Math.max(0.8, scale) * 1.25;
      k.sp.scale.set(s, s, 1);
      k.sp.material.rotation = -k.side * 0.2 + 0.1 * Math.sin(t * 0.9);
      k.sp.position.copy(face).addScaledVector(right, k.side * (0.55 + 0.6 * scale)); k.sp.position.y += (0.75 + t * 0.012) * scale;
    }
  };
  return { object, update, any: marks.length > 0 };
};
