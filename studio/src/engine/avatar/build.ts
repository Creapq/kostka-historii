// The blocky avatar: six rigid parts, measured on the reference (reconstruction report B, section 1).
// Units are studs. Feet at y = 0, facing +Z. "L" = the left of the character = +X.
//   legs 1x2x1 (y 0..2), torso 2x2x1 (y 2..4), arms 1x2x1 hanging from the torso top corners,
//   head = rounded cylinder r 0.6, 1.2 tall, sitting on the torso with no neck. Box edges are softly rounded.
// Since 22.12.2026 (Michał: "postacie mają się zachowywać bardziej ludzko") arms bend at the elbow, legs at the knee and the
// upper body at the waist: channels L/R.elbow, L/R.knee (degrees), waistPitch/Yaw/Roll, squash (1 = normal height).
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import type { CharacterDef } from "../../schema/cast";
import type { Pose } from "../anim/clips";
import { faceKey, type FaceOpts } from "./faces";
import { buildCreature, type Creature } from "./creature";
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
/** one half of a limb (upper or lower), its side UVs cut out of the full-length print */
const half = (w: number, upper: boolean, d = 1) => {
  const g = new RoundedBoxGeometry(w, 1.12, d, 4, 0.14), uv = g.getAttribute("uv"), lo = upper ? 0.44 : 0, hi = upper ? 1 : 0.56;
  for (let i = 0; i < uv.count; i++) uv.setY(i, lo + uv.getY(i) * (hi - lo));
  return g;
};
const ARM_U = half(1, true), ARM_L = half(0.97, false, 0.97);
const LEG_U = half(0.975, true), LEG_L = half(0.955, false, 0.98); // the two legs touch; a hairline gap reads as the seam
const TORSO = new RoundedBoxGeometry(2, 2, 1, 4, 0.16);
// Glossy toy plastic (Michał 15.12, thumbnail style): low roughness plus a clear coat gives soft sky reflections and
// bright specular highlights from the sun while the colour stays saturated.
const ROUGH = 0.38;
const mat = (o: THREE.MeshPhysicalMaterialParameters) => new THREE.MeshPhysicalMaterial({ roughness: ROUGH, metalness: 0, clearcoat: 0.55, clearcoatRoughness: 0.18, ...o });
const d2r = Math.PI / 180;

export class Avatar {
  readonly root = new THREE.Group(); // place and yaw this
  private lean = new THREE.Group(); // torsoPitch + rootY
  private waist = new THREE.Group(); // bends at the hips: everything above the legs
  private upper = new THREE.Group(); // same axes as lean (y = 0 at the feet), carried by the waist
  private elbow: Record<"L" | "R", THREE.Group> = { L: new THREE.Group(), R: new THREE.Group() };
  private knee: Record<"L" | "R", THREE.Group> = { L: new THREE.Group(), R: new THREE.Group() };
  private head = new THREE.Group();
  private shoulder: Record<"L" | "R", THREE.Group> = { L: new THREE.Group(), R: new THREE.Group() };
  private hip: Record<"L" | "R", THREE.Group> = { L: new THREE.Group(), R: new THREE.Group() };
  private headMat: THREE.MeshStandardMaterial;
  private expression = "";
  private gear = "";
  private creature: Creature | null = null;
  private cape: THREE.Mesh | null = null;
  private capeRest: Float32Array | null = null;
  private limbs = { arms: { L: [] as THREE.Object3D[], R: [] as THREE.Object3D[] }, legs: { L: [] as THREE.Object3D[], R: [] as THREE.Object3D[] } };

  constructor(readonly def: CharacterDef, expression = "neutralTalk") {
    const { skin, outfit } = def;
    const W = def.width ?? 1;
    this.gear = [def.gear?.moustache ? "m" + def.gear.moustache : "", def.gear?.glasses ? "g" + def.gear.glasses : "", def.gear?.lashes ? "l1" : "", def.gear?.iris ? "i" + def.gear.iris : "", def.gear?.freckles ? "f" + def.gear.freckles : "", def.gear?.eyeBags ? "b" + def.gear.eyeBags : "", def.gear?.stubble ? "s" + def.gear.stubble : "", def.gear?.redEyes ? "r1" : "", def.gear?.shades ? (def.gear.shadesLow ? "k" : "d") + def.gear.shades : ""].filter(Boolean).join("|");
    this.root.add(this.lean);
    this.waist.position.y = 2; this.waist.rotation.order = "YXZ"; this.upper.position.y = -2;
    this.waist.add(this.upper); this.lean.add(this.waist);
    const shadow = (m: THREE.Mesh) => { m.castShadow = true; m.receiveShadow = true; return m; };

    // torso material order: +x, -x, +y, -y, +z (front), -z
    const side = mat({ map: torsoSide(outfit.torso) }), top = mat({ color: outfit.torso.color });
    const torso = shadow(new THREE.Mesh(TORSO, [side, side, top, top, mat({ map: torsoFront(outfit.torso) }), side]));
    torso.position.y = 3; torso.scale.x = W;
    this.upper.add(torso);

    const armM = mat({ map: armSide(outfit, skin) }), armTop = mat({ color: outfit.sleeves?.color ?? outfit.torso.color }), hand = mat({ color: skin });
    const legM = mat({ map: legSide(outfit, skin) }), legTop = mat({ color: outfit.legs.color }), sole = mat({ color: outfit.legs.shoes ?? "#0c0a0e" });
    for (const s of ["L", "R"] as const) {
      const sx = s === "L" ? 1 : -1;
      // shoulder pivot at the top corner of the torso; the arm box hangs outside it
      this.shoulder[s].position.set(sx * W, 4, 0);
      this.shoulder[s].rotation.order = "ZXY";
      const arm = shadow(new THREE.Mesh(ARM_U, [armM, armM, armTop, armTop, armM, armM]));
      arm.position.set(sx * 0.5, -0.56, 0);
      const fore = shadow(new THREE.Mesh(ARM_L, [armM, armM, armTop, hand, armM, armM]));
      fore.position.y = -0.44;
      this.elbow[s].position.set(sx * 0.5, -1, 0);
      this.elbow[s].add(fore);
      this.shoulder[s].add(this.elbow[s]);
      if (def.gear?.ink && s === "R") { const ink = new THREE.MeshStandardMaterial({ color: def.gear.ink, roughness: 0.6 }); const b1 = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.5, 0.04), ink); b1.position.set(0, -0.28, 0.51); const b2 = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.45, 0.6), ink); b2.position.set(-0.51, -0.3, 0); fore.add(b1, b2); }
      this.shoulder[s].add(arm);
      this.limbs.arms[s] = [arm, fore];
      this.upper.add(this.shoulder[s]);
      this.hip[s].position.set(sx * 0.5, 2, 0);
      const thigh = shadow(new THREE.Mesh(LEG_U, [legM, legM, legTop, legTop, legM, legM]));
      thigh.position.y = -0.56;
      const leg = shadow(new THREE.Mesh(LEG_L, [legM, legM, legTop, sole, legM, legM]));
      leg.position.y = -0.44;
      this.knee[s].position.y = -1;
      this.knee[s].add(leg);
      this.limbs.legs[s] = [thigh, leg];
      if (def.gear?.laces) { // untied laces trailing in front of the shoe
        const lm = new THREE.MeshStandardMaterial({ color: def.gear.laces, roughness: 0.8 });
        for (const [dx, ry, ln] of [[-0.18, 0.35, 1.0], [0.2, -0.3, 0.75]] as const) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.07, ln), lm); l.position.set(dx, -0.52, 0.5 + ln / 2); l.rotation.y = ry; leg.add(l); }
      }
      this.hip[s].add(thigh, this.knee[s]);
      this.lean.add(this.hip[s]);
    }

    if (def.gear?.whistle) { // a cord in a V from the shoulders and a small whistle on the chest
      const cm = new THREE.MeshStandardMaterial({ color: "#2a2a30", roughness: 0.8 });
      for (const sx of [-1, 1]) { const c = new THREE.Mesh(new THREE.BoxGeometry(0.07, 1.25, 0.05), cm); c.position.set(sx * 0.33, 3.45, 0.53); c.rotation.z = sx * 0.4; this.upper.add(c); }
      const w = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.17, 0.5, 12), mat({ color: def.gear.whistle })); w.position.set(0, 2.85, 0.6); w.rotation.z = Math.PI / 2; this.upper.add(w);
    }
    if (def.gear?.stain) { // a splash of ketchup on the shirt front: a blob and two drips, a hair in front of the torso
      const sm = new THREE.MeshPhysicalMaterial({ color: def.gear.stain, roughness: 0.25, clearcoat: 0.8 });
      for (const [x, y, sx, sy] of [[0.32, 3.35, 0.62, 0.46], [0.1, 3.1, 0.22, 0.4], [0.5, 3.05, 0.18, 0.3], [-0.05, 3.55, 0.2, 0.18]] as const) {
        const b = new THREE.Mesh(new THREE.CircleGeometry(0.5, 20), sm); b.scale.set(sx, sy, 1); b.position.set(x * W, y, 0.515); this.upper.add(b);
      }
    }
    if (def.gear?.scarf) { // a knitted scarf: a thick ring round the neck and one long end down the chest
      const sm = mat({ color: def.gear.scarf, roughness: 0.85 });
      const ring = shadow(new THREE.Mesh(new RoundedBoxGeometry(2.2 * W, 0.42, 1.2, 3, 0.12), sm)); ring.position.set(0, 4.02, 0); this.upper.add(ring);
      const tail = shadow(new THREE.Mesh(new RoundedBoxGeometry(0.55, 1.35, 0.14, 3, 0.05), sm)); tail.position.set(0.42 * W, 3.25, 0.6); tail.rotation.z = 0.06; this.upper.add(tail);
    }
    if (def.gear?.backpack) { // gwiazdka (23.12.2026): a big hiking backpack on the back, a rolled mat on top, two straps over the chest
      const bm = mat({ color: def.gear.backpack, roughness: 0.7 }), dk = mat({ color: new THREE.Color(def.gear.backpack).multiplyScalar(0.7), roughness: 0.75 });
      const bag = shadow(new THREE.Mesh(new RoundedBoxGeometry(1.7 * W, 2.1, 0.9, 4, 0.22), bm)); bag.position.set(0, 2.95, -0.98); this.upper.add(bag);
      const pocket = shadow(new THREE.Mesh(new RoundedBoxGeometry(1.1 * W, 0.8, 0.3, 3, 0.1), dk)); pocket.position.set(0, 2.55, -1.5); this.upper.add(pocket);
      const roll = shadow(new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.26, 1.9 * W, 16), mat({ color: "#e2a23a", roughness: 0.8 }))); roll.rotation.z = Math.PI / 2; roll.position.set(0, 4.22, -1.0); this.upper.add(roll);
      for (const sx of [-1, 1]) { const st = new THREE.Mesh(new THREE.BoxGeometry(0.24, 1.7, 0.06), dk); st.position.set(sx * 0.55 * W, 3.15, 0.53); this.upper.add(st); const top = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.06, 1.08), dk); top.position.set(sx * 0.55 * W, 4.03, 0); this.upper.add(top); }
    }
    if (def.gear?.bowtie) { // kac (28.12.2026): a bow tie under the chin, tilted like after a wedding
      const bm = mat({ color: def.gear.bowtie, roughness: 0.45 }), bow = new THREE.Group();
      for (const sx of [-1, 1]) { const w = shadow(new THREE.Mesh(new THREE.ConeGeometry(0.26, 0.5, 4), bm)); w.rotation.z = sx * Math.PI / 2; w.position.x = sx * 0.25; bow.add(w); }
      const knot = shadow(new THREE.Mesh(new RoundedBoxGeometry(0.2, 0.22, 0.16, 2, 0.05), bm)); bow.add(knot);
      bow.position.set(0, 3.82, 0.6); bow.rotation.z = 0.32; bow.scale.z = 0.6; this.upper.add(bow);
    }
    if (def.gear?.pocket) { // a patch pocket on the right hip (bathrobe), its top edge a shade darker
      const pm = mat({ color: def.gear.pocket, roughness: 0.8 });
      const pk = shadow(new THREE.Mesh(new RoundedBoxGeometry(0.72 * W, 0.62, 0.1, 2, 0.04), pm)); pk.position.set(-0.5 * W, 2.42, 0.53); this.upper.add(pk);
      const lip = new THREE.Mesh(new THREE.BoxGeometry(0.74 * W, 0.08, 0.12), mat({ color: new THREE.Color(def.gear.pocket).multiplyScalar(0.7) })); lip.position.set(-0.5 * W, 2.71, 0.545); this.upper.add(lip);
    }
    if (def.gear?.pocketCuke) { // a pickled cucumber sticking out of the coat's right hip pocket
      const cm = mat({ color: "#4a8a2a", roughness: 0.5 });
      const c = shadow(new THREE.Mesh(new THREE.CapsuleGeometry(0.13, 0.6, 4, 10), cm)); c.position.set(-0.55 * W, 2.75, 0.56); c.rotation.z = -0.35; this.upper.add(c);
      for (let k = 0; k < 4; k++) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.03, 6, 4), mat({ color: "#2f6a1a" })); d.position.set(-0.55 * W + 0.05 * Math.sin(k * 2), 2.62 + k * 0.14, 0.69); c.parent!.add(d); }
    }
    this.head.position.set(0, 3.96, 0);
    this.headMat = mat({ roughness: 0.55, clearcoat: 0.15, clearcoatRoughness: 0.4 }); // skin: softer sheen so the face never blows out
    this.headMat.emissive = new THREE.Color("#ffffff"); this.headMat.emissiveIntensity = 0.16; // eyes stay white and the mimika readable in shade
    this.head.add(shadow(new THREE.Mesh(headGeometry(), this.headMat)));
    if (def.gear?.icicles) { // sylwester78: a moustache frozen solid, a row of little icicles hanging from it
      const im = new THREE.MeshPhysicalMaterial({ color: "#d8f0ff", roughness: 0.12, clearcoat: 1, emissive: "#8ac8f0", emissiveIntensity: 0.25 });
      [-0.24, -0.13, -0.02, 0.1, 0.22].forEach((x, i) => { const l = [0.2, 0.3, 0.24, 0.34, 0.2][i], c = new THREE.Mesh(new THREE.ConeGeometry(0.05, l, 8), im); c.rotation.x = Math.PI; c.position.set(x, 0.33 - l / 2, 0.6 - x * x * 0.6); this.head.add(c); });
    }
    if (def.gear?.muffle) { // a scarf wound up over mouth and nose: eyes and brows stay free (wulkan, hoarse grandfather)
      const mm = mat({ color: def.gear.muffle, roughness: 0.85 });
      const wrap = shadow(new THREE.Mesh(new THREE.CylinderGeometry(0.68, 0.7, 0.6, 32), mm)); wrap.position.set(0, 0.26, 0); this.head.add(wrap);
      const fold = shadow(new THREE.Mesh(new RoundedBoxGeometry(0.9, 0.2, 0.36, 3, 0.08), mm)); fold.position.set(0, 0.55, 0.52); this.head.add(fold);
    }
    this.head.add(buildHair(def.hair.style, def.hair.color, def.hair.hat));
    if (def.gear?.flower) { // a pansy stuck on top of the head (pokretlo: Mr Wiesio after landing in the flower bed)
      const fl = new THREE.Group(), pm = mat({ color: def.gear.flower, roughness: 0.6 }), cm = mat({ color: "#f6d02a", roughness: 0.5 });
      for (let k = 0; k < 5; k++) { const a = (k / 5) * Math.PI * 2; const p = new THREE.Mesh(new THREE.SphereGeometry(0.2, 12, 8), pm); p.scale.set(1, 0.35, 1); p.position.set(Math.cos(a) * 0.2, 0, Math.sin(a) * 0.2); fl.add(p); }
      const ctr = new THREE.Mesh(new THREE.SphereGeometry(0.1, 10, 8), cm); ctr.position.y = 0.06; fl.add(ctr);
      const lf = new THREE.Mesh(new THREE.SphereGeometry(0.16, 10, 6), mat({ color: "#3d8a36" })); lf.scale.set(1.4, 0.25, 0.6); lf.position.set(0.25, -0.05, -0.15); fl.add(lf);
      fl.position.set(0.12, 1.42, 0.05); fl.rotation.z = -0.25;
      this.head.add(fl);
    }
    if (def.creature) {
      this.creature = buildCreature(def.creature, skin, { upper: this.upper, waist: this.waist, ...this.limbs, knee: this.knee, torso });
      this.head.clear(); this.head.add(this.creature.head);
    }
    if (def.gear?.glowEyes) { // burning eyes: a slanted sliver of light on each eye and a halo
      const col = new THREE.Color(def.gear.glowEyes), m = new THREE.MeshBasicMaterial({ color: col.clone().multiplyScalar(2.2), side: THREE.DoubleSide, fog: false }), hot = new THREE.MeshBasicMaterial({ color: "#ffffff", side: THREE.DoubleSide, fog: false });
      for (const sx of [-1, 1]) for (const [k, mm, z] of [[1, m, 0], [0.5, hot, 0.012]] as const) {
        const s = new THREE.Shape(); s.moveTo(-0.17 * k, -0.02 * k); s.lineTo(0.0, 0.05 * k); s.lineTo(0.18 * k, 0.1 * k); s.lineTo(0.12 * k, -0.05 * k); s.lineTo(-0.04 * k, -0.075 * k); s.closePath();
        const e = new THREE.Mesh(new THREE.ShapeGeometry(s), mm); e.scale.x = sx; e.position.set(sx * 0.215, 0.665, 0.585 + z); e.rotation.y = sx * 0.36; this.head.add(e);
      }
    }
    if (def.gear?.cape) {
      const g = new THREE.PlaneGeometry(2.5 * W, 3.7, 10, 14).translate(0, -1.85, 0), cm = new THREE.MeshStandardMaterial({ color: def.gear.cape, roughness: 0.8, side: THREE.DoubleSide });
      this.cape = shadow(new THREE.Mesh(g, cm)); this.cape.position.set(0, 3.98, -0.56); this.capeRest = Float32Array.from(g.getAttribute("position").array); this.upper.add(this.cape); this.tick(0);
    }
    this.upper.add(this.head);
    this.setExpression(expression);
  }

  /** things that move by themselves (the cape) at local frame f; wind 1 = a breeze, 3 = a storm */
  tick(f: number, wind = 1.4) {
    if (!this.cape || !this.capeRest) return;
    const pos = this.cape.geometry.getAttribute("position") as THREE.BufferAttribute;
    for (let i = 0; i < pos.count; i++) {
      const x = this.capeRest[i * 3], y = this.capeRest[i * 3 + 1], k = -y / 3.7, lift = k * k * wind;
      pos.setXYZ(i, x * (1 + k * 0.3), y + lift * 0.34, -0.06 - lift * 0.62 - k * 0.12 - Math.sin(f * 0.21 - k * 4.2 + x * 1.1) * 0.24 * k * wind);
    }
    pos.needsUpdate = true; this.cape.geometry.computeVertexNormals();
  }

  /** hide everything but the head (used by the expression sheet) */
  showOnlyHead() {
    for (const s of ["L", "R"] as const) this.hip[s].visible = false;
    for (const c of this.upper.children) c.visible = c === this.head;
  }

  /** swap the whole face decal (instant, as in the reference) */
  setExpression(name: string, opts0?: FaceOpts) {
    const opts = this.gear ? { ...opts0, gear: this.gear } : opts0;
    const key = faceKey(name, opts);
    if (key === this.expression) return;
    this.expression = key;
    if (this.creature) return this.creature.set(name, opts0);
    this.headMat.map = this.headMat.emissiveMap = headTexture(this.def.skin, name, opts);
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
      this.elbow[s].rotation.x = -v(`${s}.elbow`) * d2r;
      this.hip[s].rotation.set(-v(`${s}.hipPitch`) * d2r, 0, 0);
      this.knee[s].rotation.x = v(`${s}.knee`) * d2r;
    }
    this.head.rotation.set(v("headPitch") * d2r, v("headYaw") * d2r, v("headRoll") * d2r, "YXZ");
    this.lean.rotation.x = v("torsoPitch") * d2r;
    this.lean.position.y = v("rootY");
    this.waist.rotation.set(v("waistPitch") * d2r, v("waistYaw") * d2r, v("waistRoll") * d2r);
    const q = p.squash ?? 1; // cartoon squash and stretch, volume kept
    this.lean.scale.set(1 / Math.sqrt(q), q, 1 / Math.sqrt(q));
  }

  /** world position of the middle of the face (for punch-ins and comic marks) */
  facePoint(out = new THREE.Vector3()) {
    this.root.updateWorldMatrix(true, true);
    return this.head.localToWorld(out.set(0, this.creature?.faceY ?? 0.55, 0));
  }

  /** attachment point on the torso (moves with the lean), e.g. light leaking from a pocket */
  torsoAnchor() {
    const a = new THREE.Object3D();
    this.upper.add(a);
    return a;
  }

  /** attachment point at the end of an arm (for held props and hand VFX) */
  handAnchor(s: "L" | "R") {
    const a = new THREE.Object3D();
    a.position.set(0, -1, 0);
    this.elbow[s].add(a);
    return a;
  }
}
