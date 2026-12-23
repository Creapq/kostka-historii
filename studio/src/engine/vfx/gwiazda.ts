// Film "gwiazdka" (23.12.2026, Christmas Eve: you point at the first star with a finger and it falls at your feet).
//   gwiazda: a glowing five-pointed star. pos or path [{f, pos, ease}], size (default 1.2), spin (radians a frame), red [{f, v}] 0..1
//            (turns red and angry), lit [{f, v}] (glow, default 1), halo (halo size times size, default 4), trail (ghost copies along
//            the path, default 0), trailLag (frames between copies), on / off (frames), light (a point light, 0 = none).
//   rysy:    cracks across the sky like broken ice: pos (far away), size, k [{f, v}] 0..1 (how far they ran from the centre; back to 0 =
//            the sky heals), color, seed. Always turned to the camera.
//   lampki:  a string of fairy lights from `from` to `to`: n, sag, colors, out (frame the bulbs start to go out), sweep (frames from
//            the first bulb to the last), back (frame they light again), backSweep. Lights go out from `from` to `to`.
import * as THREE from "three";
import { evalTrack, type Key } from "../core/ease";
import { rng } from "../core/rng";
import type { Registry } from "../core/registry";
import { softDiscTexture } from "../tex/textures";
import type { VfxBuilder } from "./index";

type V3 = [number, number, number];
type PathKey = { f: number; pos: V3; ease?: Key["ease"] };
let DISC: THREE.Texture | null = null;
const disc = () => (DISC ??= softDiscTexture(128, 0.02));
const halo = (color: THREE.Color) => new THREE.Sprite(new THREE.SpriteMaterial({ map: disc(), color, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, transparent: true }));
const tracks = (path: PathKey[]) => [0, 1, 2].map((i) => path.map((k) => ({ f: k.f, v: k.pos[i], ease: k.ease ?? "easeInOutSine" })) as Key[]);
const starShape = (r: number, ri: number) => {
  const s = new THREE.Shape();
  for (let i = 0; i < 10; i++) { const a = Math.PI / 2 + (i * Math.PI) / 5, q = i % 2 ? ri : r; if (i) s.lineTo(Math.cos(a) * q, Math.sin(a) * q); else s.moveTo(Math.cos(a) * q, Math.sin(a) * q); }
  s.closePath(); return s;
};

export const registerGwiazda = (vfx: Registry<VfxBuilder>) => {
  vfx.add("gwiazda", (p) => {
    const size = p.size ?? 1.2, gold = new THREE.Color("#ffd23a"), red = new THREE.Color("#ff3a2a"), on = p.on ?? -1e9, off = p.off ?? 1e9;
    const geo = new THREE.ExtrudeGeometry(starShape(1, 0.45), { depth: 0.28, bevelEnabled: true, bevelThickness: 0.12, bevelSize: 0.1, bevelSegments: 3 }).translate(0, 0, -0.14);
    const mat = new THREE.MeshStandardMaterial({ color: "#ffe07a", emissive: gold.clone(), emissiveIntensity: 1.4, roughness: 0.3, metalness: 0.1 });
    const root = new THREE.Group(), mk = () => { const g = new THREE.Group(), m = new THREE.Mesh(geo, mat); m.scale.setScalar(size); const h = halo(gold.clone().multiplyScalar(0.8)); h.scale.setScalar(size * (p.halo ?? 3)); g.add(m, h); return { g, m, h }; };
    const main = mk(); root.add(main.g);
    const ghosts = Array.from({ length: p.trail ?? 0 }, (_, i) => { const h = halo(gold.clone().multiplyScalar(0.6 * (1 - i / ((p.trail ?? 1) + 1)))); h.scale.setScalar(size * 2.6 * (1 - 0.08 * i)); root.add(h); return h; });
    const light = p.light ? new THREE.PointLight(gold, p.light, 16, 1.6) : null; if (light) main.g.add(light);
    const path = (p.path as PathKey[] | undefined) ?? [{ f: 0, pos: (p.pos ?? [0, 2, 0]) as V3 }], T = tracks(path);
    const at = (f: number, out: THREE.Vector3) => out.set(evalTrack(T[0], f), evalTrack(T[1], f), evalTrack(T[2], f));
    const tmp = new THREE.Vector3();
    return { object: root, update: (f) => {
      root.visible = f >= on && f < off; if (!root.visible) return;
      const r = p.red ? evalTrack(p.red, f) : 0, lit = p.lit ? evalTrack(p.lit, f) : 1, col = gold.clone().lerp(red, r);
      mat.emissive.copy(col); mat.emissiveIntensity = 0.5 + 1.1 * lit; main.h.material.color.copy(col).multiplyScalar(0.8 * lit);
      main.h.scale.setScalar(size * (p.halo ?? 3) * (0.92 + 0.08 * Math.sin(f * 0.5)) * Math.max(0.3, lit));
      at(f, tmp); main.g.position.copy(tmp); main.m.rotation.set(0.12 * Math.sin(f * 0.07), (p.spin ?? 0.04) * f, 0.18 * Math.sin(f * 0.05));
      if (light) { light.color.copy(col); light.intensity = p.light * lit; }
      ghosts.forEach((h, i) => { at(f - (i + 1) * (p.trailLag ?? 1.5), tmp); h.position.copy(tmp); h.material.color.copy(col).multiplyScalar(0.6 * lit * (1 - i / (ghosts.length + 1))); });
    } };
  });

  vfx.add("rysy", (p) => {
    const S = 1024, c = document.createElement("canvas"); c.width = c.height = S; const g = c.getContext("2d")!, r = rng(p.seed ?? 7);
    g.fillStyle = "#000"; g.fillRect(0, 0, S, S); g.lineCap = "round"; g.lineJoin = "round";
    const run = (x: number, y: number, a: number, len: number, w: number) => {
      const pts: [number, number][] = [[x, y]];
      for (let i = 0; i < len; i++) { a += (r() - 0.5) * 0.9; x += Math.cos(a) * 26; y += Math.sin(a) * 26; pts.push([x, y]); if (w > 1.6 && r() < 0.25) run(x, y, a + (r() < 0.5 ? 0.9 : -0.9), len * 0.45, w * 0.6); }
      for (const [lw, al] of [[w * 4, 0.08], [w * 1.8, 0.3], [w * 0.8, 1]] as const) { g.strokeStyle = `rgba(255,255,255,${al})`; g.lineWidth = lw; g.beginPath(); pts.forEach(([px, py], i) => (i ? g.lineTo(px, py) : g.moveTo(px, py))); g.stroke(); }
    };
    for (let i = 0; i < 9; i++) run(S / 2, S / 2, (i / 9) * Math.PI * 2 + r() * 0.5, 14 + r() * 6, 4 + r() * 2);
    const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
    const col = new THREE.Color(p.color ?? "#7fd8ff").multiplyScalar(p.gain ?? 0.8);
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, side: THREE.DoubleSide, uniforms: { uT: { value: tex }, uK: { value: 0 }, uC: { value: col } },
      vertexShader: `varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
      fragmentShader: `varying vec2 vUv; uniform sampler2D uT; uniform float uK; uniform vec3 uC; void main() { float r = length(vUv - 0.5) * 2.0; float m = smoothstep(uK * 1.05, uK * 1.05 - 0.08, r); float t = texture2D(uT, vUv).r; gl_FragColor = vec4(uC * t * m, 1.0); }` });
    const o = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), m); o.scale.setScalar(p.size ?? 200); o.position.set(...((p.pos ?? [0, 80, -200]) as V3)); o.renderOrder = -4; o.frustumCulled = false;
    return { object: o, update: (f, cam) => { const k = p.k ? evalTrack(p.k, f) : 1; m.uniforms.uK.value = k; o.visible = k > 0.005; if (cam) o.quaternion.copy(cam.quaternion); } };
  });

  vfx.add("lampki", (p) => {
    const A = new THREE.Vector3(...(p.from as V3)), B = new THREE.Vector3(...(p.to as V3)), n = p.n ?? 14, sag = p.sag ?? 1.2, cols = (p.colors ?? ["#ff4a4a", "#ffd23a", "#4ad86a", "#4ab4ff", "#ff7ad8"]) as string[];
    const g = new THREE.Group(), pt = (u: number) => A.clone().lerp(B, u).add(new THREE.Vector3(0, -sag * 4 * u * (1 - u), 0));
    const curve = new THREE.CatmullRomCurve3(Array.from({ length: 12 }, (_, i) => pt(i / 11)));
    g.add(new THREE.Mesh(new THREE.TubeGeometry(curve, 40, 0.035, 5), new THREE.MeshStandardMaterial({ color: "#20302a", roughness: 0.8 })));
    const ball = new THREE.SphereGeometry(0.2, 12, 8), dark = new THREE.MeshStandardMaterial({ color: "#8a8aa0", roughness: 0.4 });
    const bulbs = Array.from({ length: n }, (_, i) => {
      const u = (i + 0.5) / n, c = new THREE.Color(cols[i % cols.length]), lit: THREE.Material = new THREE.MeshBasicMaterial({ color: c.clone().multiplyScalar(1.35) }), b = new THREE.Mesh<THREE.BufferGeometry, THREE.Material>(ball, lit), h = halo(c.clone().multiplyScalar(0.45));
      b.position.copy(pt(u)).y -= 0.22; b.scale.set(1, 1.3, 1); h.position.copy(b.position); h.scale.setScalar(0.9); g.add(b, h); return { u, b, h, lit };
    });
    const out = p.out ?? 1e9, sw = Math.max(1, p.sweep ?? 20), back = p.back ?? 1e9, bsw = Math.max(1, p.backSweep ?? 20);
    return { object: g, update: (f) => bulbs.forEach(({ u, b, h, lit }) => {
      const isOn = !(f >= out + u * sw) || f >= back + u * bsw; b.material = isOn ? lit : dark; h.visible = isOn;
    }) };
  });
};
