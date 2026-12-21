// A glowing hand ("promise" film, 21.12.2026): in that town a promise glows on your hand until you keep it.
// A bright cap over the hand (or a patch of light leaking from the hoodie pocket), a soft additive halo and a small
// warm lamp that lights the face. It can light up ("on") or go out ("off") on a given local frame, each with a flash.
// Pure function of the frame, like every other effect.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { softDiscTexture } from "../tex/textures";
import type { Avatar } from "./build";

export type GlowSpec = { hand?: "R" | "L" | "pocket"; on?: number; off?: number; size?: number; light?: number; color?: string };

let DISC: THREE.Texture | null = null;
const disc = () => (DISC ??= softDiscTexture(128, 0.08));

export const attachGlow = (av: Avatar, g: GlowSpec) => {
  const col = new THREE.Color(g.color ?? "#ffd23a"), size = g.size ?? 1;
  const pocket = g.hand === "pocket";
  const anchor = pocket ? av.torsoAnchor() : av.handAnchor(g.hand === "L" ? "L" : "R");
  const root = new THREE.Group();
  anchor.add(root);
  // the hand itself turns into light: a bright cap a hair bigger than the arm's end (no shared faces)
  const coreMat = new THREE.MeshBasicMaterial({ color: col.clone().multiplyScalar(pocket ? 1.25 : 1.5), toneMapped: false });
  const core = pocket
    ? new THREE.Mesh(new RoundedBoxGeometry(0.8, 0.42, 0.06, 2, 0.02), coreMat)
    : new THREE.Mesh(new RoundedBoxGeometry(1.08, 0.56, 1.08, 3, 0.12), coreMat);
  if (pocket) core.position.set(-0.45, 2.42, 0.54); else core.position.set(0, 0.245, 0);
  root.add(core);
  const haloMat = new THREE.SpriteMaterial({ map: disc(), color: col.clone().multiplyScalar(1.25), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, fog: false, toneMapped: false });
  const halo = new THREE.Sprite(haloMat);
  if (pocket) halo.position.set(-0.45, 2.42, 0.8); else halo.position.set(0, 0.1, 0);
  root.add(halo);
  const lamp = new THREE.PointLight(col, 5 * (g.light ?? 1), 9 * Math.max(1, size), 1.6);
  lamp.position.copy(halo.position).add(new THREE.Vector3(0, 0, pocket ? 0.3 : 0.6));
  root.add(lamp);
  const base = (pocket ? 1.1 : 1.7) * size;
  return (f: number) => {
    const before = g.on !== undefined && f < g.on, after = g.off !== undefined && f >= g.off + 9;
    if (before || after) { root.visible = false; return; }
    root.visible = true;
    const pulse = 1 + 0.07 * Math.sin(f * 0.27);
    let k = pulse, op = 0.62, coreOn = true;
    if (g.on !== undefined && f < g.on + 12) k *= 1 + 1.2 * Math.exp(-(f - g.on) / 3);            // lights up with a pop
    if (g.off !== undefined && f >= g.off) { const u = (f - g.off) / 9; k *= 1 + 1.8 * u; op *= 1 - u; coreOn = false; } // goes out with a flash
    core.visible = coreOn;
    halo.scale.setScalar(base * k);
    haloMat.opacity = op;
    lamp.intensity = 5 * (g.light ?? 1) * (coreOn ? 1 : 1 - (f - (g.off ?? 0)) / 9);
  };
};
