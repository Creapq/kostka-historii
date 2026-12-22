// Building kit for the places in places.ts. Every static piece is baked into a few merged meshes (vertex colours, one
// material per kind of surface), so a set with hundreds of props costs a handful of draw calls.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { makeCanvas, toTexture } from "../tex/textures";

type Surface = "gloss" | "matte" | "glow" | "flat";
const MATERIAL: Record<Surface, () => THREE.Material> = {
  gloss: () => new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.4, clearcoat: 0.45, clearcoatRoughness: 0.25, side: THREE.DoubleSide }),
  matte: () => new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.85, side: THREE.DoubleSide }),
  flat: () => new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.95 }), // ceilings: lit, but let the light in
  glow: () => new THREE.MeshBasicMaterial({ vertexColors: true }),
};
export type V3 = [number, number, number];

export class Kit {
  readonly group = new THREE.Group();
  private parts: Record<Surface, THREE.BufferGeometry[]> = { gloss: [], matte: [], glow: [], flat: [] };
  private frame = new THREE.Matrix4();
  private shiny: Surface = "gloss";
  /** the pieces that follow stand at (x, z), turned by yaw degrees and scaled */
  place(x = 0, z = 0, yaw = 0, scale = 1, y = 0) { this.frame.compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), THREE.MathUtils.degToRad(yaw)), new THREE.Vector3(scale, scale, scale)); return this; }
  surface(s: Surface) { this.shiny = s; return this; }
  add(g: THREE.BufferGeometry, color: string, at: V3, rot: V3 = [0, 0, 0], scale: V3 = [1, 1, 1]) {
    const q = g.index ? g.toNonIndexed() : g.clone(), n = q.attributes.position.count, c = new THREE.Color(color), a = new Float32Array(n * 3);
    for (const k of Object.keys(q.attributes)) if (k !== "position" && k !== "normal") q.deleteAttribute(k);
    for (let i = 0; i < n; i++) a.set([c.r, c.g, c.b], i * 3);
    q.setAttribute("color", new THREE.BufferAttribute(a, 3));
    const m = new THREE.Matrix4().compose(new THREE.Vector3(...at), new THREE.Quaternion().setFromEuler(new THREE.Euler(...rot)), new THREE.Vector3(...scale));
    this.parts[this.shiny].push(q.applyMatrix4(m.premultiply(this.frame)));
    return this;
  }
  box(size: V3, color: string, at: V3, rot?: V3, r = 0.1) { return this.add(new RoundedBoxGeometry(...size, 2, Math.min(r, ...size.map((s) => s / 2 - 0.001))), color, at, rot); }
  cyl(r0: number, r1: number, h: number, color: string, at: V3, rot?: V3, seg = 18) { return this.add(new THREE.CylinderGeometry(r0, r1, h, seg), color, at, rot); }
  ball(r: number, color: string, at: V3, scale?: V3) { return this.add(new THREE.SphereGeometry(r, 18, 12), color, at, undefined, scale); }
  /** a cone or tent roof in alternating stripes */
  striped(r: number, h: number, colors: string[], at: V3, seg = 16, top = 0.001) { for (let i = 0; i < seg; i++) this.add(new THREE.CylinderGeometry(top, r, h, 1, 1, true, (i * 2 * Math.PI) / seg, (2 * Math.PI) / seg), colors[i % colors.length], at); return this; }
  /** a lit board with text or a drawing: draw gets a canvas of w x h px; it faces +z of the current place */
  board(w: number, h: number, at: V3, draw: (g: CanvasRenderingContext2D, W: number, H: number) => void, rot: V3 = [0, 0, 0]) {
    const W = Math.round(w * 96), H = Math.round(h * 96), { canvas, ctx } = makeCanvas(W, H); draw(ctx, W, H);
    const o = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({ map: toTexture(canvas), roughness: 0.6, alphaTest: 0.5 }));
    o.position.set(...at); o.rotation.set(...rot); o.applyMatrix4(this.frame); o.receiveShadow = true; this.group.add(o); return this;
  }
  bake() {
    for (const s of Object.keys(this.parts) as Surface[]) {
      if (!this.parts[s].length) continue;
      const o = new THREE.Mesh(mergeGeometries(this.parts[s])!, MATERIAL[s]()); o.castShadow = s !== "glow" && s !== "flat"; o.receiveShadow = o.castShadow; this.group.add(o); this.parts[s] = [];
    }
    return this.group;
  }
}
/** centred bold text in a rounded panel */
export const label = (text: string, bg: string, fg = "#ffffff") => (g: CanvasRenderingContext2D, W: number, H: number) => {
  g.fillStyle = bg; g.fillRect(0, 0, W, H); g.strokeStyle = fg; g.lineWidth = H * 0.05; g.strokeRect(H * 0.07, H * 0.07, W - H * 0.14, H - H * 0.14);
  let px = H * 0.58; g.font = `900 ${px}px Arial, sans-serif`; while (g.measureText(text).width > W * 0.84) { px *= 0.94; g.font = `900 ${px}px Arial, sans-serif`; }
  g.fillStyle = fg; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(text, W / 2, H * 0.53);
};
