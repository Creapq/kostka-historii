// A speed dial at the belt ("pokretlo" film, 21.12.2026): in that town everyone wears a round dial from 1 to 10 at the
// belt. A dark belt round the waist, a chunky knob ring and a white face with one big number, readable in a close-up.
// The number can change on given local frames ("click": the knob turns a notch with a small bounce). "rust" paints a
// stuck, rusty dial. Pure function of the frame, like every other effect.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { makeCanvas } from "../tex/textures";
import type { Avatar } from "./build";

export type DialSpec = { v: number; changes?: { f: number; v: number; rust?: boolean }[]; rust?: boolean; size?: number };

/** colour of the ring by speed: 1 slow blue-green ... 10 hot red */
export const dialColor = (v: number) => new THREE.Color().setHSL(0.47 - 0.47 * Math.min(1, Math.max(0, (v - 1) / 9)), 0.78, 0.5);

const FACES = new Map<string, THREE.Texture>();
/** the dial face: white (or rusty) disc, tick marks round the edge and the number large in the middle */
export const dialFace = (v: number, rust = false) => {
  const key = v + (rust ? "r" : "");
  const hit = FACES.get(key);
  if (hit) return hit;
  const S = 256, { canvas, ctx: g } = makeCanvas(S);
  g.clearRect(0, 0, S, S);
  g.fillStyle = rust ? "#c9a27a" : "#fbf8f0"; g.beginPath(); g.arc(S / 2, S / 2, S / 2 - 2, 0, Math.PI * 2); g.fill();
  if (rust) { // rust blotches
    let s = 7;
    const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
    for (let i = 0; i < 22; i++) { g.fillStyle = i % 3 ? "rgba(150,70,30,0.55)" : "rgba(110,50,20,0.6)"; g.beginPath(); g.arc(30 + r() * 196, 30 + r() * 196, 8 + r() * 22, 0, Math.PI * 2); g.fill(); }
  }
  g.strokeStyle = rust ? "#5a2a14" : "#3a3440"; g.lineWidth = 7; g.lineCap = "round";
  for (let i = 0; i < 10; i++) { // ten ticks, the active one coloured
    const a = -Math.PI * 0.75 + (i / 9) * Math.PI * 1.5, r0 = S * 0.4, r1 = S * 0.47;
    g.strokeStyle = i + 1 === v ? `#${dialColor(v).getHexString()}` : rust ? "#6a3a1e" : "#9a94a0";
    g.beginPath(); g.moveTo(S / 2 + Math.sin(a) * r0, S / 2 - Math.cos(a) * r0); g.lineTo(S / 2 + Math.sin(a) * r1, S / 2 - Math.cos(a) * r1); g.stroke();
  }
  g.fillStyle = rust ? "#4a1e0e" : "#1e1a24"; g.textAlign = "center"; g.textBaseline = "middle";
  g.font = `900 ${v >= 10 ? 128 : 160}px Arial, Helvetica, sans-serif`;
  g.fillText(String(v), S / 2, S / 2 + 10);
  const t = new THREE.CanvasTexture(canvas);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  FACES.set(key, t);
  return t;
};

const BELT = new RoundedBoxGeometry(2.06, 0.26, 1.06, 2, 0.06);
const KNOB = new THREE.CylinderGeometry(1, 1, 1, 36);
const FACE = new THREE.CircleGeometry(1, 36);

/** builds a dial group in local space (face towards +z, centre at 0) for a radius r */
export const dialMesh = (r: number, v: number, rust = false) => {
  const g = new THREE.Group();
  const ringMat = new THREE.MeshPhysicalMaterial({ color: rust ? "#7a4a2a" : dialColor(v), roughness: rust ? 0.8 : 0.35, clearcoat: rust ? 0 : 0.6 });
  const ring = new THREE.Mesh(KNOB, ringMat); ring.rotation.x = Math.PI / 2; ring.scale.set(r, 0.2, r); ring.castShadow = true;
  const faceMat = new THREE.MeshStandardMaterial({ map: dialFace(v, rust), color: "#c4c0b8", roughness: 0.9, transparent: true }); // a bit grey: in full sun a white face blooms out and the number is lost
  const face = new THREE.Mesh(FACE, faceMat); face.scale.setScalar(r * 0.86); face.position.z = 0.105;
  const nub = new THREE.Mesh(new RoundedBoxGeometry(0.16, 0.3, 0.1, 2, 0.03), new THREE.MeshStandardMaterial({ color: "#2a2630", roughness: 0.5 }));
  nub.position.set(0, r * 1.02, 0); nub.scale.setScalar(r / 0.45);
  g.add(ring, face, nub);
  return { g, ringMat, faceMat };
};

/** number and rust at local frame f, and frames since the last click */
const dialAt = (d: DialSpec, changes: NonNullable<DialSpec["changes"]>, f: number) => {
  let v = d.v, rust = !!d.rust, since = 1e9;
  for (const c of changes) if (f >= c.f) { v = c.v; since = f - c.f; if (c.rust !== undefined) rust = c.rust; }
  return { v, rust, since };
};
/** the dial animator shared by a worn dial and a free-standing one */
const animator = (d: DialSpec, spin: THREE.Object3D, ringMat: THREE.MeshPhysicalMaterial, faceMat: THREE.MeshStandardMaterial) => {
  const changes = [...(d.changes ?? [])].sort((a, b) => a.f - b.f);
  let shown = `${d.v}${d.rust ? "r" : ""}`;
  return (f: number) => {
    const { v, rust, since } = dialAt(d, changes, f), key = `${v}${rust ? "r" : ""}`;
    if (key !== shown) {
      shown = key; faceMat.map = dialFace(v, rust); faceMat.needsUpdate = true;
      ringMat.color.copy(rust ? new THREE.Color("#7a4a2a") : dialColor(v)); ringMat.roughness = rust ? 0.8 : 0.35; ringMat.clearcoat = rust ? 0 : 0.6;
    }
    // click: a quick notch turn with a bounce, and a little pop in size
    const k = since < 8 ? Math.exp(-since / 2.5) : 0;
    spin.rotation.z = -0.5 * k * Math.cos(since * 1.4) + (rust ? 0.18 : 0); // a rusty dial sits crooked
    spin.scale.setScalar(1 + 0.18 * k);
  };
};

/** a free-standing dial (vfx "dial"): pos [x,y,z], r radius, yaw (deg, 0 = faces +Z), v/rust/changes as on an actor. For close inserts */
export const buildDialProp = (p: Record<string, any>) => {
  const d: DialSpec = { v: p.v ?? 1, rust: p.rust, changes: p.changes };
  const { g, ringMat, faceMat } = dialMesh(p.r ?? 1, d.v, d.rust);
  const spin = new THREE.Group(); spin.add(g);
  const root = new THREE.Group(); root.add(spin);
  root.position.set(...((p.pos ?? [0, 0, 0]) as [number, number, number])); root.rotation.y = THREE.MathUtils.degToRad(p.yaw ?? 0);
  return { object: root as THREE.Object3D, update: animator(d, spin, ringMat, faceMat) };
};

export const attachDial = (av: Avatar, d: DialSpec) => {
  const anchor = av.torsoAnchor(), W = av.def.width ?? 1;
  const belt = new THREE.Mesh(BELT, new THREE.MeshStandardMaterial({ color: "#2a2228", roughness: 0.6 }));
  belt.position.set(0, 2.16, 0); belt.scale.x = W; belt.castShadow = true;
  anchor.add(belt);
  const r = 0.44 * (d.size ?? 1);
  const { g, ringMat, faceMat } = dialMesh(r, d.v, d.rust);
  const spin = new THREE.Group(); spin.add(g);
  spin.position.set(-0.46 * W, 2.42, 0.62);   // the character's right side of the belt, sticking out a little
  anchor.add(spin);
  return animator(d, spin, ringMat, faceMat);
};
