// The blocky avatar: six rigid parts, measured on the reference (reconstruction report B, section 1).
// Units are studs. Feet at y = 0, facing +Z. "L" = the left of the character = +X.
//   legs 1x2x1 (y 0..2), torso 2x2x1 (y 2..4), arms 1x2x1 hanging from the torso top corners,
//   head = rounded cylinder r 0.6, 1.2 tall, sitting on the torso with no neck. Box edges are softly rounded.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import type { CharacterDef } from "../../schema/cast";
import type { Pose } from "../anim/clips";
import { faceKey, type FaceOpts } from "./faces";
import { buildHair } from "./hair";
import { armSide, headTexture, legSide, torsoFront, torsoSide } from "./outfits";

const HEAD_PROFILE: [number, number][] = [[0, 0], [0.36, 0], [0.52, 0.06], [0.59, 0.18], [0.6, 0.3], [0.6, 0.92], [0.57, 1.06], [0.48, 1.16], [0.32, 1.2], [0, 1.2]];
let HEAD: THREE.BufferGeometry | null = null;
export const headGeometry = () => {
  if (HEAD) return HEAD;
  // phiStart = -PI puts u = 0.5 at the front (+Z); v is remapped to be linear in height
  HEAD = new THREE.LatheGeometry(HEAD_PROFILE.map(([r, y]) => new THREE.Vector2(r, y)), 40, -Math.PI, Math.PI * 2);
  const pos = HEAD.getAttribute("position"), uv = HEAD.getAttribute("uv");
  for (let i = 0; i < uv.count; i++) uv.setY(i, pos.getY(i) / 1.2);
  HEAD.computeVertexNormals();
  return HEAD;
};
// Rounded edges (Michał 15.12: "mniej kanciate"): same proportions, softly bevelled. RoundedBoxGeometry keeps the
// per-face material groups and box-style UVs, so the outfit textures still map onto each face.
const LIMB = new RoundedBoxGeometry(1, 2, 1, 4, 0.14);
const LEG = new RoundedBoxGeometry(0.975, 2, 1, 4, 0.14); // the two legs touch; a hairline gap reads as the seam
const TORSO = new RoundedBoxGeometry(2, 2, 1, 4, 0.16);
// Glossy toy plastic (Michał 15.12, thumbnail style): low roughness plus a clear coat gives soft sky reflections and
// bright specular highlights from the sun while the colour stays saturated.
const ROUGH = 0.38;
const mat = (o: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial({ roughness: ROUGH, metalness: 0, clearcoat: 0.55, clearcoatRoughness: 0.18, ...o });
const d2r = Math.PI / 180;

export class Avatar {
  readonly root = new THREE.Group(); // place and yaw this
  private lean = new THREE.Group(); // torsoPitch + rootY
  private head = new THREE.Group();
  private shoulder: Record<"L" | "R", THREE.Group> = { L: new THREE.Group(), R: new THREE.Group() };
  private hip: Record<"L" | "R", THREE.Group> = { L: new THREE.Group(), R: new THREE.Group() };
  private headMat: THREE.MeshStandardMaterial;
  private expression = "";
  private gear = "";

  constructor(readonly def: CharacterDef, expression = "neutralTalk") {
    const { skin, outfit } = def;
    const W = def.width ?? 1;
    this.gear = [def.gear?.moustache ? "m" + def.gear.moustache : "", def.gear?.glasses ? "g" + def.gear.glasses : "", def.gear?.lashes ? "l1" : ""].filter(Boolean).join("|");
    this.root.add(this.lean);
    const shadow = (m: THREE.Mesh) => { m.castShadow = true; m.receiveShadow = true; return m; };

    // torso material order: +x, -x, +y, -y, +z (front), -z
    const side = mat({ map: torsoSide(outfit.torso) }), top = mat({ color: outfit.torso.color });
    const torso = shadow(new THREE.Mesh(TORSO, [side, side, top, top, mat({ map: torsoFront(outfit.torso) }), side]));
    torso.position.y = 3; torso.scale.x = W;
    this.lean.add(torso);

    const armM = mat({ map: armSide(outfit, skin) }), armTop = mat({ color: outfit.sleeves?.color ?? outfit.torso.color }), hand = mat({ color: skin });
    const legM = mat({ map: legSide(outfit, skin) }), legTop = mat({ color: outfit.legs.color }), sole = mat({ color: outfit.legs.shoes ?? "#0c0a0e" });
    for (const s of ["L", "R"] as const) {
      const sx = s === "L" ? 1 : -1;
      // shoulder pivot at the top corner of the torso; the arm box hangs outside it
      this.shoulder[s].position.set(sx * W, 4, 0);
      this.shoulder[s].rotation.order = "ZXY";
      const arm = shadow(new THREE.Mesh(LIMB, [armM, armM, armTop, hand, armM, armM]));
      arm.position.set(sx * 0.5, -1, 0);
      if (def.gear?.ink && s === "R") { const ink = new THREE.MeshStandardMaterial({ color: def.gear.ink, roughness: 0.6 }); const b1 = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.5, 0.04), ink); b1.position.set(0, -0.72, 0.51); const b2 = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.45, 0.6), ink); b2.position.set(-0.51, -0.74, 0); arm.add(b1, b2); }
      this.shoulder[s].add(arm);
      this.lean.add(this.shoulder[s]);
      this.hip[s].position.set(sx * 0.5, 2, 0);
      const leg = shadow(new THREE.Mesh(LEG, [legM, legM, legTop, sole, legM, legM]));
      leg.position.y = -1;
      if (def.gear?.laces) { // untied laces trailing in front of the shoe
        const lm = new THREE.MeshStandardMaterial({ color: def.gear.laces, roughness: 0.8 });
        for (const [dx, ry, ln] of [[-0.18, 0.35, 1.0], [0.2, -0.3, 0.75]] as const) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.07, ln), lm); l.position.set(dx, -0.96, 0.5 + ln / 2); l.rotation.y = ry; leg.add(l); }
      }
      this.hip[s].add(leg);
      this.lean.add(this.hip[s]);
    }

    if (def.gear?.whistle) { // a cord in a V from the shoulders and a small whistle on the chest
      const cm = new THREE.MeshStandardMaterial({ color: "#2a2a30", roughness: 0.8 });
      for (const sx of [-1, 1]) { const c = new THREE.Mesh(new THREE.BoxGeometry(0.07, 1.25, 0.05), cm); c.position.set(sx * 0.33, 3.45, 0.53); c.rotation.z = sx * 0.4; this.lean.add(c); }
      const w = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.17, 0.5, 12), mat({ color: def.gear.whistle })); w.position.set(0, 2.85, 0.6); w.rotation.z = Math.PI / 2; this.lean.add(w);
    }
    if (def.gear?.stain) { // a splash of ketchup on the shirt front: a blob and two drips, a hair in front of the torso
      const sm = new THREE.MeshPhysicalMaterial({ color: def.gear.stain, roughness: 0.25, clearcoat: 0.8 });
      for (const [x, y, sx, sy] of [[0.32, 3.35, 0.62, 0.46], [0.1, 3.1, 0.22, 0.4], [0.5, 3.05, 0.18, 0.3], [-0.05, 3.55, 0.2, 0.18]] as const) {
        const b = new THREE.Mesh(new THREE.CircleGeometry(0.5, 20), sm); b.scale.set(sx, sy, 1); b.position.set(x * W, y, 0.515); this.lean.add(b);
      }
    }
    if (def.gear?.scarf) { // a knitted scarf: a thick ring round the neck and one long end down the chest
      const sm = mat({ color: def.gear.scarf, roughness: 0.85 });
      const ring = shadow(new THREE.Mesh(new RoundedBoxGeometry(2.2 * W, 0.42, 1.2, 3, 0.12), sm)); ring.position.set(0, 4.02, 0); this.lean.add(ring);
      const tail = shadow(new THREE.Mesh(new RoundedBoxGeometry(0.55, 1.35, 0.14, 3, 0.05), sm)); tail.position.set(0.42 * W, 3.25, 0.6); tail.rotation.z = 0.06; this.lean.add(tail);
    }
    this.head.position.set(0, 3.96, 0);
    this.headMat = mat({ roughness: 0.55, clearcoat: 0.15, clearcoatRoughness: 0.4 }); // skin: softer sheen so the face never blows out
    this.head.add(shadow(new THREE.Mesh(headGeometry(), this.headMat)));
    if (def.gear?.muffle) { // a scarf wound up over mouth and nose: eyes and brows stay free (wulkan, hoarse grandfather)
      const mm = mat({ color: def.gear.muffle, roughness: 0.85 });
      const wrap = shadow(new THREE.Mesh(new THREE.CylinderGeometry(0.68, 0.7, 0.6, 32), mm)); wrap.position.set(0, 0.26, 0); this.head.add(wrap);
      const fold = shadow(new THREE.Mesh(new RoundedBoxGeometry(0.9, 0.2, 0.36, 3, 0.08), mm)); fold.position.set(0, 0.55, 0.52); this.head.add(fold);
    }
    this.head.add(buildHair(def.hair.style, def.hair.color));
    if (def.gear?.flower) { // a pansy stuck on top of the head (pokretlo: Mr Wiesio after landing in the flower bed)
      const fl = new THREE.Group(), pm = mat({ color: def.gear.flower, roughness: 0.6 }), cm = mat({ color: "#f6d02a", roughness: 0.5 });
      for (let k = 0; k < 5; k++) { const a = (k / 5) * Math.PI * 2; const p = new THREE.Mesh(new THREE.SphereGeometry(0.2, 12, 8), pm); p.scale.set(1, 0.35, 1); p.position.set(Math.cos(a) * 0.2, 0, Math.sin(a) * 0.2); fl.add(p); }
      const ctr = new THREE.Mesh(new THREE.SphereGeometry(0.1, 10, 8), cm); ctr.position.y = 0.06; fl.add(ctr);
      const lf = new THREE.Mesh(new THREE.SphereGeometry(0.16, 10, 6), mat({ color: "#3d8a36" })); lf.scale.set(1.4, 0.25, 0.6); lf.position.set(0.25, -0.05, -0.15); fl.add(lf);
      fl.position.set(0.12, 1.42, 0.05); fl.rotation.z = -0.25;
      this.head.add(fl);
    }
    this.lean.add(this.head);
    this.setExpression(expression);
  }

  /** hide everything but the head (used by the expression sheet) */
  showOnlyHead() {
    for (const c of this.lean.children) c.visible = c === this.head;
  }

  /** swap the whole face decal (instant, as in the reference) */
  setExpression(name: string, opts0?: FaceOpts) {
    const opts = this.gear ? { ...opts0, gear: this.gear } : opts0;
    const key = faceKey(name, opts);
    if (key === this.expression) return;
    this.expression = key;
    this.headMat.map = headTexture(this.def.skin, name, opts);
    this.headMat.needsUpdate = true;
  }

  /** apply a pose (degrees). Missing channels are 0 = rest. */
  setPose(p: Pose) {
    const v = (k: string) => p[k] ?? 0;
    for (const s of ["L", "R"] as const) {
      const sx = s === "L" ? 1 : -1;
      const pitch = v(`${s}.shoulderPitch`), roll = v(`${s}.shoulderRoll`);
      // roll always opens the arm outward, whether it hangs down or points up
      this.shoulder[s].rotation.set(-pitch * d2r, 0, sx * roll * d2r * (Math.cos(pitch * d2r) >= 0 ? 1 : -1));
      this.hip[s].rotation.set(-v(`${s}.hipPitch`) * d2r, 0, 0);
    }
    this.head.rotation.set(v("headPitch") * d2r, v("headYaw") * d2r, v("headRoll") * d2r, "YXZ");
    this.lean.rotation.x = v("torsoPitch") * d2r;
    this.lean.position.y = v("rootY");
  }

  /** attachment point on the torso (moves with the lean), e.g. light leaking from a pocket */
  torsoAnchor() {
    const a = new THREE.Object3D();
    this.lean.add(a);
    return a;
  }

  /** attachment point at the end of an arm (for held props and hand VFX) */
  handAnchor(s: "L" | "R") {
    const a = new THREE.Object3D();
    a.position.set((s === "L" ? 1 : -1) * 0.5, -2, 0);
    this.shoulder[s].add(a);
    return a;
  }
}
