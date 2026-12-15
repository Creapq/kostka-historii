// Thought clouds with a picture, and lightning. Pure functions of the frame.
//   thought: { pos [x,y,z] (centre of the cloud), size (width, studs), icon | icons [{f, icon}], dark 0..1, glow, appear (frame),
//              iconAt (frame), keys [{f, dark, glow}] (linear), iconGain (>1 = neon), tail (3 bubbles toward the head, default true) }
//   bolt:    { x, z, y0, f0 }  a zigzag lightning bolt that flickers at f0..f0+9
import * as THREE from "three";
import { rng } from "../core/rng";
import type { Registry } from "../core/registry";
import { iconTexture } from "../avatar/icons";

type Key = { f: number; dark?: number; glow?: number };
const lerpKeys = (keys: Key[] | undefined, f: number, field: "dark" | "glow", dflt: number) => {
  if (!keys?.length) return dflt;
  let prev = dflt;
  for (let i = 0; i < keys.length; i++) {
    const k = keys[i], v = k[field] ?? prev;
    if (f < k.f) { const a = i ? keys[i - 1] : { f: k.f - 1, [field]: dflt } as Key; const av = a[field] ?? dflt; return av + (v - av) * Math.min(1, Math.max(0, (f - a.f) / Math.max(1, k.f - a.f))); }
    prev = v;
  }
  return prev;
};

export function registerThought(vfx: Registry<any>) {
  vfx.add("thought", (p: Record<string, any>, seed: number) => {
    const at: [number, number, number] = p.pos ?? [0, 8, 0], size = p.size ?? 3.2, appear = p.appear ?? -1000, iconAt = p.iconAt ?? appear;
    const r = rng(seed + 3);
    const outer = new THREE.Group(), g = new THREE.Group();
    outer.position.set(...at); outer.add(g);
    const mat = new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 1, emissive: "#ffffff", emissiveIntensity: p.glow ?? 0.25 });
    const white = new THREE.Color("#fbfcff"), grey = new THREE.Color("#4e5362");
    const h = size * 0.42;
    // puffy ellipse: blobs on a ring plus two in the middle
    const n = Math.round(8 + Math.min(8, size * 0.8));
    for (let i = 0; i < n; i++) {
      const t = (i / n) * Math.PI * 2, rad = h * (0.5 + 0.13 * r());
      const m = new THREE.Mesh(new THREE.IcosahedronGeometry(rad, 2), mat);
      m.position.set(Math.cos(t) * size * 0.4, Math.sin(t) * h * 0.58, (r() - 0.5) * size * 0.1);
      m.scale.set(1.15, 1, 0.8); m.castShadow = true; g.add(m);
    }
    for (const dx of [-0.16, 0.16]) { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(h * 0.85, 2), mat); m.position.set(dx * size, 0, 0); m.scale.set(1.2, 0.9, 0.75); m.castShadow = true; g.add(m); }
    if (p.tail !== false) {
      const td = p.tailDir ?? [-0.22, -0.5];
      [[0.62, 0.15], [0.9, 0.09], [1.15, 0.055]].forEach(([d, s]) => {
        const m = new THREE.Mesh(new THREE.IcosahedronGeometry(size * s, 2), mat);
        m.position.set(td[0] * size * d * 1.4, -h * 0.9 + td[1] * size * d * 0.7, 0.1); g.add(m);
      });
    }
    const list: { f?: number; icon: string }[] = p.icons ?? (p.icon ? [{ f: iconAt, icon: p.icon }] : []);
    const planes = list.map((it) => {
      const pm = new THREE.MeshBasicMaterial({ map: iconTexture(it.icon), transparent: true, depthWrite: false, toneMapped: false });
      const m = new THREE.Mesh(new THREE.PlaneGeometry(size * (p.iconSize ?? 0.62), size * (p.iconSize ?? 0.62)), pm);
      m.position.set(0, size * 0.02, size * 0.34); m.renderOrder = 3; g.add(m); return { m, pm, f: it.f ?? iconAt };
    });
    return {
      object: outer,
      update: (f: number, cam: THREE.PerspectiveCamera) => {
        const a = Math.min(1, Math.max(0, (f - appear) / 6)), s = a <= 0 ? 0 : (a < 1 ? 1.18 * Math.sin(a * Math.PI * 0.5) : 1) * (1 + 0.03 * Math.sin(f * 0.18 + seed));
        g.scale.setScalar(Math.max(0.0001, s)); g.visible = s > 0.001;
        g.position.y = Math.sin(f * 0.07 + seed) * 0.05 * Math.sqrt(size);
        outer.rotation.y = Math.atan2(cam.position.x - at[0], cam.position.z - at[2]);
        const dark = lerpKeys(p.keys, f, "dark", p.dark ?? 0), glow = lerpKeys(p.keys, f, "glow", p.glow ?? 0.25);
        mat.color.copy(white).lerp(grey, dark); mat.emissive.copy(mat.color); mat.emissiveIntensity = glow;
        planes.forEach((q, i) => {
          const next = planes[i + 1]?.f ?? Infinity, on = f >= q.f && f < next && s > 0.5;
          const u = Math.min(1, Math.max(0, (f - q.f) / 5));
          q.m.visible = on; q.m.scale.setScalar(Math.max(0.01, u < 1 ? 1.2 * Math.sin(u * Math.PI * 0.5) : 1));
          const gain = (p.iconGain ?? 1) * (p.pulse ? 1 + 0.35 * Math.sin(f * 0.5) : 1);
          q.pm.color.setScalar(gain);
        });
      },
    };
  });

  vfx.add("bolt", (p: Record<string, any>, seed: number) => {
    const x = p.x ?? 0, z = p.z ?? -6, y0 = p.y0 ?? 26, f0 = p.f0 ?? 0, r = rng(seed + 11);
    const grp = new THREE.Group();
    const mat = new THREE.MeshBasicMaterial({ color: new THREE.Color("#f4f8ff").multiplyScalar(3.2), toneMapped: false, fog: false });
    const pts: [number, number][] = []; const N = 9; let px = x + (p.dx ?? 3);
    for (let i = 0; i <= N; i++) { pts.push([i === N ? x : px, y0 * (1 - i / N)]); px += (r() - 0.5) * 5; }
    for (let i = 0; i < N; i++) {
      const [ax, ay] = pts[i], [bx, by] = pts[i + 1], len = Math.hypot(bx - ax, by - ay);
      const m = new THREE.Mesh(new THREE.BoxGeometry(0.3 * (p.width ?? 1), len, 0.3 * (p.width ?? 1)), mat);
      m.position.set((ax + bx) / 2, (ay + by) / 2, z); m.rotation.z = Math.atan2(bx - ax, by - ay) * -1; grp.add(m);
      if (i % 3 === 1) { const br = new THREE.Mesh(new THREE.BoxGeometry(0.15, len * 0.8, 0.15), mat); br.position.set((ax + bx) / 2 + 1.6, (ay + by) / 2 - 1.2, z); br.rotation.z = -0.7; grp.add(br); }
    }
    const light = new THREE.PointLight("#dfe8ff", 0, 90, 1); light.position.set(x, 10, z + 6); grp.add(light);
    return { object: grp, update: (f: number) => { const k = f - f0, on = (k >= 0 && k < 4) || (k >= 6 && k < 9); grp.children.forEach((c) => { if (c !== light) c.visible = on; }); light.intensity = on ? 900 : k >= 4 && k < 6 ? 180 : 0; } };
  });
}
