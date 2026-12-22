// Hair and hats: smooth, rounded meshes sitting on the head (head: radius 0.6, height 1.2, origin at the chin, front = +Z).
// Everything is smooth-shaded with rounded ends (no faceted cones or hard boxes), so hair reads soft next to the blocky body.
import * as THREE from "three";

export type HairStyle = "sidePart" | "bob" | "long" | "ponytail" | "tufts" | "bun" | "curly" | "spikyTop" | "bald" | "beanie" | "rainHat" | "braid" | "capVisor" | "beanieHigh" | "pigtails" | "pigtailsWild" | "messy";

type V3 = [number, number, number];
const d2r = Math.PI / 180;

/** smooth dome over the top of the head; `cover` = fraction of a hemisphere (1 = down to the equator) */
const dome = (r: number, h: number, cover = 1, seg = 40) => {
  const g = new THREE.SphereGeometry(r, seg, Math.round(seg / 2), 0, Math.PI * 2, 0, (Math.PI / 2) * cover);
  g.scale(1, h / r, 1);
  return g;
};

/** a thick curved sheet of hair around the head: from angle a0 to a1 (degrees, 0 = front, 90 = the character's left),
 *  inner radius rIn, thickness t, height h (bottom at y = 0). Bevelled, so every edge and the hair ends are rounded. */
const shell = (rIn: number, t: number, a0: number, a1: number, h: number, bevel = 0.06) => {
  const s = new THREE.Shape();
  const n = 28, pt = (r: number, a: number) => new THREE.Vector2(r * Math.sin(a * d2r), -r * Math.cos(a * d2r));
  const b = bevel;
  for (let i = 0; i <= n; i++) { const p = pt(rIn + t - b, a0 + ((a1 - a0) * i) / n); i ? s.lineTo(p.x, p.y) : s.moveTo(p.x, p.y); }
  for (let i = n; i >= 0; i--) { const p = pt(rIn + b, a0 + ((a1 - a0) * i) / n); s.lineTo(p.x, p.y); }
  const g = new THREE.ExtrudeGeometry(s, { depth: Math.max(0.01, h - 2 * b), bevelEnabled: true, bevelThickness: b, bevelSize: b * 0.9, bevelSegments: 4, curveSegments: 24 });
  g.rotateX(-Math.PI / 2); // extrusion now goes up +Y, shape angle 0 faces +Z
  g.translate(0, b, 0);
  g.computeVertexNormals();
  return g;
};

const capsule = (r: number, len: number) => new THREE.CapsuleGeometry(r, len, 8, 16);
const ball = (r: number) => new THREE.SphereGeometry(r, 24, 16);

export const buildHair = (style: HairStyle, color: string, hat?: string) => {
  const grp = new THREE.Group();
  if (style === "bald") return grp;
  const mat = new THREE.MeshPhysicalMaterial({ color, roughness: 0.4, metalness: 0, clearcoat: 0.6, clearcoatRoughness: 0.2 }); // glossy plastic hair
  // a slightly darker and a slightly lighter shade for locks and ties, so shapes separate without outlines
  const c = new THREE.Color(color);
  const dark = new THREE.MeshPhysicalMaterial({ color: c.clone().multiplyScalar(0.78), roughness: 0.42, clearcoat: 0.6, clearcoatRoughness: 0.2 });
  const tieMat = new THREE.MeshStandardMaterial({ color: "#d94a4a", roughness: 0.5 });
  const add = (geo: THREE.BufferGeometry, m: THREE.Material, p: V3, rot: V3 = [0, 0, 0], s: V3 = [1, 1, 1]) => {
    const mesh = new THREE.Mesh(geo, m);
    mesh.position.set(...p); mesh.rotation.set(...rot); mesh.scale.set(...s);
    mesh.castShadow = true;
    grp.add(mesh);
    return mesh;
  };
  /** the base hair cap: tilted back a little so the forehead shows */
  const baseCap = (r = 0.665, h = 0.5, y = 0.82, tilt = -0.22) => add(dome(r, h, 0.92), mat, [0, y, -0.03], [tilt, 0, 0]);
  /** a soft fringe of a few overlapping rounded locks across the forehead */
  const fringe = (y = 1.0, sweep = 0) => {
    for (let i = -2; i <= 2; i++) {
      const x = i * 0.2 + sweep * 0.05;
      add(capsule(0.12, 0.16), i % 2 ? dark : mat, [x, y - Math.abs(i) * 0.03, 0.56 - Math.abs(i) * 0.05], [0.25, 0, (sweep + i * 0.25) * 0.35], [1.1, 1, 0.75]);
    }
  };
  /** a chain of rounded segments along points: a lock, ponytail or plait */
  const chain = (pts: V3[], r0: number, r1: number, plait = false) => {
    for (let k = 0; k < pts.length; k++) {
      const f = pts.length > 1 ? k / (pts.length - 1) : 0;
      const r = r0 + (r1 - r0) * f;
      add(ball(r), plait && k % 2 ? dark : mat, pts[k], [0, 0, plait ? (k % 2 ? 0.45 : -0.45) : 0], plait ? [1.05, 1.35, 0.85] : [1, 1.25, 1]);
      if (k + 1 < pts.length) { // fill between segments so the lock reads as one piece
        const a = new THREE.Vector3(...pts[k]), b = new THREE.Vector3(...pts[k + 1]);
        const mid = a.clone().add(b).multiplyScalar(0.5), dir = b.clone().sub(a);
        const link = add(capsule(r * (plait ? 0.7 : 0.92), dir.length() * 0.6), mat, [mid.x, mid.y, mid.z]);
        link.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize());
      }
    }
  };

  switch (style) {
    case "sidePart": { // swept cap low on the forehead, lower on one side, a soft fringe bulge and rounded sideburns
      add(dome(0.71, 0.61, 1), mat, [0, 0.8, -0.05], [-0.3, 0, -0.14], [1, 1, 1.03]);
      add(ball(0.3), mat, [0.2, 1.0, 0.36], [0, 0, -0.35], [1.4, 0.55, 1]); // the swept fringe
      add(ball(0.2), dark, [-0.12, 1.06, 0.42], [0, 0, 0.3], [1.4, 0.5, 0.9]);
      for (const sx of [-1, 1]) add(capsule(0.07, 0.16), mat, [sx * 0.6, 0.7, 0.12], [0, 0, 0], [1, 1, 1.4]);
      break;
    }
    case "bob": // shoulder-length rounded bob with a soft fringe
      baseCap(0.68, 0.52);
      add(shell(0.6, 0.13, 55, 305, 0.68), mat, [0, 0.28, 0]);
      fringe(1.0);
      break;
    case "long": // long layered hair down the back, one thick lock in front of the shoulder
      baseCap(0.69, 0.54);
      add(shell(0.6, 0.15, 60, 300, 1.75), mat, [0, -0.75, 0]);
      chain([[0.58, 0.75, 0.25], [0.66, 0.4, 0.42], [0.7, 0.05, 0.56], [0.7, -0.3, 0.6], [0.68, -0.6, 0.6]], 0.17, 0.12);
      add(ball(0.26), mat, [0.18, 1.02, 0.42], [0, 0, -0.4], [1.5, 0.5, 0.9]); // side-swept fringe
      break;
    case "ponytail": // pulled back, a tie at the back and a soft tapering tail
      baseCap(0.68, 0.5);
      add(new THREE.TorusGeometry(0.12, 0.045, 10, 20), tieMat, [0, 0.92, -0.66], [0, 0, 0]);
      chain([[0, 0.9, -0.74], [0, 0.6, -0.86], [0, 0.25, -0.86], [0.02, -0.08, -0.8], [0.03, -0.38, -0.74]], 0.18, 0.1);
      break;
    case "pigtails": // two side bunches tied high behind the ears, hanging down to the shoulders (never over the face)
    case "pigtailsWild": { // the same, blown out sideways after a fast run, plus a few stray tufts on top
      baseCap(0.68, 0.5);
      fringe(1.0);
      const wild = style === "pigtailsWild";
      for (const sx of [-1, 1]) {
        add(new THREE.TorusGeometry(0.12, 0.045, 10, 20), tieMat, [sx * 0.66, 0.98, -0.2], [0, Math.PI / 2, 0]);
        chain(wild ? [[sx * 0.76, 1.0, -0.22], [sx * 1.02, 1.08, -0.26], [sx * 1.28, 1.2, -0.3], [sx * 1.5, 1.34, -0.32]]
                   : [[sx * 0.74, 0.96, -0.22], [sx * 0.84, 0.66, -0.26], [sx * 0.86, 0.36, -0.26], [sx * 0.82, 0.1, -0.22]], 0.17, 0.1);
      }
      if (wild) for (let i = 0; i < 5; i++) { const a = i * 1.3; add(new THREE.ConeGeometry(0.11, 0.34, 12), i % 2 ? dark : mat, [Math.cos(a) * 0.3, 1.22, Math.sin(a) * 0.3 - 0.06], [Math.sin(a) * 0.6, 0, -Math.cos(a) * 0.6]); }
      break;
    }
    case "messy": // tousled: a full cap with locks sticking out every way (top and sides, never over the eyes)
      baseCap(0.69, 0.52);
      for (let i = 0; i < 11; i++) {
        const a = i * 0.62 + 0.3, rr = 0.26 + (i % 3) * 0.12;
        add(new THREE.ConeGeometry(0.15, 0.42 + (i % 2) * 0.12, 14), i % 2 ? dark : mat, [Math.cos(a) * rr, 1.2 - (i % 3) * 0.04, Math.sin(a) * rr - 0.12], [Math.sin(a) * 0.75, 0, -Math.cos(a) * 0.75]);
      }
      for (const sx of [-1, 1]) add(new THREE.ConeGeometry(0.13, 0.36, 12), mat, [sx * 0.66, 0.98, -0.1], [0, 0, -sx * 1.25]);
      add(ball(0.24), mat, [-0.18, 1.02, 0.42], [0, 0, 0.4], [1.5, 0.5, 0.9]);
      break;
    case "tufts": // short soft tufts
      baseCap(0.66, 0.44);
      for (let i = 0; i < 7; i++) {
        const a = i * 0.9;
        add(new THREE.ConeGeometry(0.15, 0.36, 16), i % 2 ? dark : mat, [Math.cos(a) * 0.32, 1.22, Math.sin(a) * 0.32 - 0.04], [Math.sin(a) * 0.45, 0, -Math.cos(a) * 0.45]);
      }
      break;
    case "bun": // hair pulled up into a round bun with a tie
      baseCap(0.67, 0.5);
      add(ball(0.27), mat, [0, 1.38, -0.2], [0, 0, 0], [1, 0.92, 1]);
      add(new THREE.TorusGeometry(0.2, 0.04, 10, 24), dark, [0, 1.22, -0.16], [Math.PI / 2 - 0.35, 0, 0]);
      for (const sx of [-1, 1]) add(capsule(0.06, 0.18), mat, [sx * 0.6, 0.68, 0.16], [0, 0, sx * 0.1]); // loose strands by the ears
      break;
    case "curly": { // a cloud of round curls over the head and sides (never over the face)
      baseCap(0.66, 0.5);
      const n = 34;
      for (let i = 0; i < n; i++) {
        const y = 1 - (i + 0.5) / n; // fibonacci points on the upper hemisphere
        const r = Math.sqrt(1 - y * y), th = i * 2.39996;
        const x = Math.sin(th) * r, z = Math.cos(th) * r;
        if (z > 0.35 && y < 0.55) continue; // keep the face clear
        add(ball(0.17 + (i % 3) * 0.02), i % 4 ? mat : dark, [x * 0.66, 0.78 + y * 0.6, z * 0.66 - 0.03]);
      }
      break;
    }
    case "spikyTop": // short spiky top, rounded tips
      baseCap(0.66, 0.4);
      for (let i = 0; i < 8; i++) {
        const a = i * 0.8;
        add(new THREE.ConeGeometry(0.14, 0.42, 16), i % 2 ? dark : mat, [Math.cos(a) * 0.28, 1.32, Math.sin(a) * 0.28], [Math.sin(a) * 0.3, 0, -Math.cos(a) * 0.3]);
      }
      break;
    case "rainHat": // a domed hat with a wide rounded brim, lower at the back
      add(dome(0.68, 0.6, 1), mat, [0, 0.8, 0]);
      add(new THREE.TorusGeometry(0.98, 0.05, 12, 48), mat, [0, 0.82, -0.06], [Math.PI / 2 - 0.12, 0, 0]);
      add(new THREE.CylinderGeometry(1.0, 1.0, 0.05, 48), mat, [0, 0.82, -0.06], [-0.12, 0, 0]);
      add(new THREE.TorusGeometry(0.68, 0.05, 10, 40), dark, [0, 0.88, 0], [Math.PI / 2, 0, 0]); // hat band
      break;
    case "braid": { // a cap with a soft fringe and a thick plait over the shoulder
      baseCap(0.68, 0.52);
      add(shell(0.6, 0.12, 62, 298, 0.62), mat, [0, 0.4, 0]); // hair framing the face down to the jaw, gathered at the back
      add(ball(0.24), mat, [0.2, 1.02, 0.42], [0, 0, -0.45], [1.5, 0.5, 0.9]); // side-swept fringe
      const pts: V3[] = [[0.55, 0.68, 0.22], [0.66, 0.42, 0.42]];
      for (let k = 0; k < 6; k++) pts.push([0.72, 0.16 - k * 0.27, 0.62]);
      chain(pts, 0.21, 0.15, true);
      add(new THREE.TorusGeometry(0.11, 0.05, 10, 20), tieMat, [0.72, 0.16 - 6 * 0.27 + 0.06, 0.62], [Math.PI / 2, 0, 0]);
      add(ball(0.13), mat, [0.72, 0.16 - 6 * 0.27 - 0.12, 0.62], [0, 0, 0], [1, 1.5, 0.9]); // the soft tip
      break;
    }
    case "capVisor": // a ball cap worn forward: dome above the eyes, a curved visor above the brows, a button on top
      add(dome(0.68, 0.5, 1), mat, [0, 0.98, 0]);
      add(new THREE.CylinderGeometry(0.52, 0.52, 0.06, 32, 1, false, -Math.PI / 2, Math.PI), mat, [0, 1.0, 0.42], [0.1, 0, 0], [1, 1, 1.05]);
      add(ball(0.07), dark, [0, 1.48, 0]);
      add(new THREE.TorusGeometry(0.68, 0.03, 8, 40), dark, [0, 1.0, 0], [Math.PI / 2, 0, 0]);
      break;
    case "beanieHigh": // a knit hat that stays above the eyes, rolled rim and a pompom
      add(dome(0.66, 0.56, 1), mat, [0, 0.98, 0]);
      add(new THREE.TorusGeometry(0.66, 0.09, 14, 40), dark, [0, 1.02, 0], [Math.PI / 2, 0, 0]);
      add(ball(0.18), mat, [0, 1.58, 0]);
      break;
    case "beanie": // knit hat pulled down, rolled rim
      add(dome(0.66, 0.62, 1), mat, [0, 0.78, 0]);
      add(new THREE.TorusGeometry(0.67, 0.1, 14, 40), dark, [0, 0.84, 0], [Math.PI / 2, 0, 0]);
      break;
  }
  if (hat) { // potrzasanie (22.12.2026): a knit hat with a pompom over the hairdo, sitting above the brows
    const hm = new THREE.MeshPhysicalMaterial({ color: hat, roughness: 0.75, clearcoat: 0.15 }), hd = new THREE.MeshPhysicalMaterial({ color: new THREE.Color(hat).multiplyScalar(0.8), roughness: 0.8 });
    add(dome(0.72, 0.6, 1), hm, [0, 1.06, -0.02]);
    add(new THREE.TorusGeometry(0.72, 0.1, 14, 40), hd, [0, 1.1, -0.02], [Math.PI / 2, 0, 0]);
    add(ball(0.2), hm, [0, 1.7, -0.02]);
  }
  return grp;
};
