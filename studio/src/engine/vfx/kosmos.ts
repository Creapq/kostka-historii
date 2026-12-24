// Film "pierwszy" (24.12.2026, third part of "zero"): what the fight needs outside the square.
//   ksiezyc:   the moon as a shaded disc turned to the camera, and the eye in it: pos, size (diameter), open [{f, v}] 0..1, look [{f, v}] -1..1
//              (the pupil slides), iris (color), gain, halo (0 = none).
//   planeta:   a globe: pos (centre), r, kind "ziemia" (seas, land, city lights, a rim of air) or "luna" (grey, cratered), spin, sun [x,y,z], lights, gain, detail (larger = finer land, for a camera near the ground), air (thickness of the air, share of r).
//   dzielnica: a block of town torn out of the ground, a slab of rock with houses: pos, w, d, n (houses), seed, keys { x y z tipX tipZ yaw: [{f, v, ease}] },
//              hole [x0, z0, x1, z1] (kept free of houses), lit [{f, v}] (the windows, default 1).
//   wanna:     a bathtub full of foam: pos, yaw, bubbles; a figure stands in it (scale it with `s`), pos y = the ground it stands on.
import * as THREE from "three";
import { evalTrack, type Key } from "../core/ease";
import { hash01, rng } from "../core/rng";
import type { Registry } from "../core/registry";
import type { VfxBuilder } from "./index";

type V3 = [number, number, number];
const NOISE3 = /* glsl */ `
  float h3(vec3 p) { p = fract(p * 0.3183 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
  float n3(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f); return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y), mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
  float fbm(vec3 p) { return n3(p) * 0.52 + n3(p * 2.1) * 0.27 + n3(p * 4.3) * 0.14 + n3(p * 8.7) * 0.07; }
  /* craters: distance to the nearest seed of a cell grid, as a height (rim up, floor down) */
  float crater(vec3 p) { vec3 i = floor(p), f = fract(p); float o = 0.0; for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++) { vec3 g = vec3(float(x), float(y), float(z)); vec3 c = g + vec3(h3(i + g), h3(i + g + 7.3), h3(i + g + 13.7)) * 0.8; float r = 0.18 + 0.3 * h3(i + g + 3.1); float d = length(f - c) / r; o += smoothstep(1.25, 1.0, d) * smoothstep(0.72, 1.0, d) - 0.7 * smoothstep(0.95, 0.6, d); } return o; }
  float moonH(vec3 p) { return crater(p * 2.6) * 0.9 + crater(p * 6.1 + 4.0) * 0.45 + fbm(p * 3.0) * 0.5; }`;

export const registerKosmos = (vfx: Registry<VfxBuilder>) => {
  vfx.add("ksiezyc", (p) => {
    const S = p.size ?? 200, m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, fog: false, uniforms: { uO: { value: 0 }, uL: { value: 0 }, uT: { value: 0 }, uG: { value: p.gain ?? 1 }, uH: { value: p.halo ?? 1 }, uI: { value: new THREE.Color(p.iris ?? "#ff2a1a") } },
      vertexShader: `varying vec2 vP; void main() { vP = (uv * 2.0 - 1.0) * 1.6; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
      fragmentShader: `varying vec2 vP; uniform float uO, uL, uT, uG, uH; uniform vec3 uI; ${NOISE3}
        void main() {
          float r = length(vP); vec3 n = vec3(vP, sqrt(max(0.0, 1.0 - r * r))); vec3 q = n + 5.0;
          float e = 0.012, h = moonH(q); vec3 grad = vec3(moonH(q + vec3(e, 0, 0)) - h, moonH(q + vec3(0, e, 0)) - h, 0.0) / e;
          vec3 nn = normalize(n - grad * 0.10); float lit = clamp(dot(nn, normalize(vec3(-0.45, 0.45, 0.8))), 0.0, 1.0);
          vec3 c = mix(vec3(0.42, 0.44, 0.56), vec3(0.97, 0.95, 0.90), fbm(n * 2.2 + 9.0)) * (0.10 + 1.02 * lit) * uG;
          // the lids: a seam of shadow while shut, then the skin of the moon pulls back
          float ax = abs(n.x) / 0.82, arch = ax < 1.0 ? pow(1.0 - ax * ax, 0.8) : 0.0, lid = arch * 0.52 * uO, d = lid - abs(n.y + 0.05 * n.x);
          c *= 1.0 - 0.75 * smoothstep(0.20, 0.0, abs(d)) * step(0.001, arch) * smoothstep(0.0, 0.08, uO);
          float open = smoothstep(0.0, 0.015, d) * step(0.004, uO);
          vec2 ev = vec2(n.x - uL * 0.26, n.y); float er = length(ev), a = atan(ev.y, ev.x);
          vec3 white = vec3(0.92, 0.86, 0.80) * (0.35 + 0.65 * clamp(dot(n, normalize(vec3(-0.45, 0.45, 0.8))), 0.0, 1.0)); float vein = smoothstep(0.62, 0.72, n3(vec3(a * 7.0, er * 9.0, 3.0))) * smoothstep(0.3, 0.7, er); white = mix(white, vec3(0.75, 0.08, 0.06), vein * 0.8);
          float rays = 0.35 + 0.65 * n3(vec3(a * 11.0, er * 7.0 - uT, 1.0)); vec3 iris = uI * (0.35 + 1.25 * rays) + vec3(1.0, 0.75, 0.3) * smoothstep(0.24, 0.14, er) * 0.9;
          vec3 eye = mix(white, iris, smoothstep(0.40, 0.375, er)); eye *= 1.0 - 0.85 * smoothstep(0.035, 0.0, abs(er - 0.39));
          float slit = smoothstep(0.0, 0.02, abs(ev.x) - 0.06 * sqrt(max(0.0, 1.0 - pow(ev.y / 0.36, 2.0)))); eye *= mix(slit, 1.0, step(0.36, abs(ev.y))); eye += vec3(1.0) * smoothstep(0.05, 0.02, length(ev - vec2(-0.13, 0.15)));
          eye *= 0.45 + 0.55 * smoothstep(0.0, 0.14, d); c = mix(c, eye, open);
          float edge = smoothstep(1.0, 0.985, r); vec3 hc = mix(vec3(0.55, 0.62, 1.0), uI, uO); float halo = exp(-max(0.0, r - 1.0) * 5.5) * 0.55 * smoothstep(1.6, 1.15, r) * uH;
          gl_FragColor = vec4(mix(hc, c, edge), max(edge, halo)); }` });
    const o = new THREE.Mesh(new THREE.PlaneGeometry(S * 1.6, S * 1.6), m); o.position.set(...((p.pos ?? [0, 300, -600]) as V3)); o.renderOrder = -4;
    return { object: o, update: (f, cam) => { o.quaternion.copy(cam.quaternion); m.uniforms.uT.value = f / 30; m.uniforms.uO.value = p.open ? evalTrack(p.open as Key[], f) : 0; m.uniforms.uL.value = p.look ? evalTrack(p.look as Key[], f) : 0; } };
  });

  vfx.add("planeta", (p) => {
    const luna = p.kind === "luna", R = p.r ?? 1000, g = new THREE.Group(), sun = new THREE.Vector3(...((p.sun ?? [-0.5, 0.45, 0.75]) as V3)).normalize(); g.position.set(...((p.pos ?? [0, 0, 0]) as V3));
    const vert = `varying vec3 vO, vN, vV; void main() { vO = normalize(position); vN = normalize(mat3(modelMatrix) * normal); vec4 w = modelMatrix * vec4(position, 1.0); vV = normalize(cameraPosition - w.xyz); gl_Position = projectionMatrix * viewMatrix * w; }`;
    const m = new THREE.ShaderMaterial({ fog: false, uniforms: { uS: { value: sun }, uD: { value: p.detail ?? 1 }, uC: { value: p.lights ?? 1 }, uX: { value: p.gain ?? 1 } }, vertexShader: vert, fragmentShader: `varying vec3 vO, vN, vV; uniform vec3 uS; uniform float uD, uC, uX; ${NOISE3} void main() { ${luna
      ? `vec3 q = vO * 6.0 * uD + 5.0; float e = 0.02, h = moonH(q); vec3 gr = vec3(moonH(q + vec3(e, 0, 0)) - h, moonH(q + vec3(0, e, 0)) - h, moonH(q + vec3(0, 0, e)) - h) / e; float l = clamp(dot(normalize(vN - gr * 0.16), uS), 0.0, 1.0); gl_FragColor = vec4(mix(vec3(0.34, 0.35, 0.44), vec3(0.82, 0.81, 0.80), fbm(vO * 5.0)) * (0.07 + l), 1.0);`
      : `vec3 q = vO * 2.4 * uD + 3.0; float land = smoothstep(0.50, 0.54, fbm(q)); float l = dot(vN, uS), day = smoothstep(-0.12, 0.35, l); vec3 c = mix(vec3(0.02, 0.09, 0.30), mix(vec3(0.08, 0.32, 0.12), vec3(0.42, 0.34, 0.17), fbm(q * 3.0)), land) * (0.10 + 1.1 * day); c = mix(c, vec3(0.95, 0.97, 1.0) * (0.12 + day), smoothstep(0.54, 0.74, fbm(vO * 5.0 * uD + 20.0)) * 0.6);
         float town = smoothstep(0.70, 0.86, n3(vO * 90.0 * uD)) * smoothstep(0.45, 0.7, fbm(q * 4.0)) * land; c += vec3(1.0, 0.72, 0.30) * town * (1.0 - day) * 1.6 * uC; float rim = pow(1.0 - max(0.0, dot(vN, vV)), 3.0); c += vec3(0.25, 0.55, 1.0) * rim * (0.35 + 0.9 * day); gl_FragColor = vec4(c * uX, 1.0);`} }` });
    const ball = new THREE.Mesh(new THREE.SphereGeometry(R, 160, 100), m); ball.rotation.set(...((p.rot ?? [0, 0, 0]) as V3)); g.add(ball);
    if (!luna) { const air = new THREE.Mesh(new THREE.SphereGeometry(R * (1 + (p.air ?? 0.05)), 120, 80), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, fog: false, side: THREE.BackSide, blending: THREE.AdditiveBlending, uniforms: { uS: { value: sun } }, vertexShader: vert, fragmentShader: `varying vec3 vO, vN, vV; uniform vec3 uS; void main() { float k = pow(clamp(-dot(vN, vV) * 3.2, 0.0, 1.0), 2.4); gl_FragColor = vec4(vec3(0.28, 0.58, 1.0) * k * (0.35 + 0.9 * smoothstep(-0.3, 0.5, dot(vN, uS))), 1.0); }` })); g.add(air); }
    return { object: g, update: (f) => { ball.rotation.y = ((p.rot ?? [0, 0, 0]) as V3)[1] + f * (p.spin ?? 0); } };
  });

  vfx.add("dzielnica", (p, seed) => {
    const W = p.w ?? 40, D = p.d ?? 24, n = p.n ?? 12, r = rng(p.seed ?? seed), at: V3 = p.pos ?? [0, 0, 0], g = new THREE.Group(), k = p.keys as Record<string, Key[]> | undefined, hole = p.hole as number[] | undefined;
    const mat = (c: string, rough = 0.85) => new THREE.MeshStandardMaterial({ color: c, roughness: rough, flatShading: true }), add = (geo: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number, ry = 0) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.rotation.y = ry; o.castShadow = o.receiveShadow = true; g.add(o); return o; };
    const rock = [mat("#4a3a34"), mat("#3a2e2c"), mat("#5c4a3c")], walls = ["#7a70a8", "#6478a4", "#94809a", "#a07468", "#6a8a98"].map((c) => mat(c)), roofs = ["#463a86", "#8a345c", "#305488", "#5a3f80"].map((c) => mat(c, 0.7)), win = new THREE.MeshBasicMaterial({ color: new THREE.Color("#ffb648").multiplyScalar(1.15), fog: false });
    add(new THREE.BoxGeometry(W, 1.2, D), mat("#5a5878"), 0, -0.6, 0);
    for (let i = 0; i < 26; i++) { const x = (r() - 0.5) * W * 0.92, z = (r() - 0.5) * D * 0.92, c = 1 - Math.max(Math.abs(x) / W, Math.abs(z) / D) * 1.5, h = 3 + c * W * 0.34 * (0.6 + r() * 0.7), s = 3 + r() * W * 0.13; const o = add(new THREE.ConeGeometry(s, h, 5), rock[i % 3], x, -1 - h / 2, z, r() * 3); o.rotation.x = Math.PI; }
    const spots: [number, number, number][] = [];
    for (let t = 0; t < 400 && spots.length < n; t++) { const w = 5.5 + r() * 2.5, x = (r() - 0.5) * (W - w), z = (r() - 0.5) * (D - w); if ((hole && x > hole[0] - w / 2 && x < hole[2] + w / 2 && z > hole[1] - w / 2 && z < hole[3] + w / 2) || spots.some(([a, b, c]) => Math.max(Math.abs(a - x), Math.abs(b - z)) < (c + w) / 2 + 0.3)) continue; spots.push([x, z, w]);
      const h = 7 + r() * 9, i = spots.length; add(new THREE.BoxGeometry(w, h, w), walls[i % 5], x, h / 2, z); add(new THREE.ConeGeometry(w * 0.78, w * 0.95, 4).rotateY(Math.PI / 4), roofs[i % 4], x, h + w * 0.47, z);
      for (let q = 0; q < 6; q++) if (r() < 0.75) for (const [ox, oz, ry] of [[((q % 2) - 0.5) * w * 0.46, w / 2 + 0.05, 0], [w / 2 + 0.05, ((q % 2) - 0.5) * w * 0.46, Math.PI / 2]] as const) { const o = add(new THREE.BoxGeometry(1.0, 1.6, 0.1), win, x + ox, h * (0.25 + Math.floor(q / 2) * 0.26), z + oz, ry); o.castShadow = false; } }
    return { object: g, update: (f) => { if (p.lit) win.color.set("#ffb648").multiplyScalar(1.15 * evalTrack(p.lit as Key[], f) + 0.02); const v = (c: string) => (k?.[c]?.length ? evalTrack(k[c], f) : 0), q = Math.PI / 180; g.position.set(at[0] + v("x"), at[1] + v("y"), at[2] + v("z")); g.rotation.set(v("tipX") * q, ((p.yaw ?? 0) + v("yaw")) * q, v("tipZ") * q); } };
  });

  vfx.add("wanna", (p, seed) => {
    const g = new THREE.Group(), k = p.keys as Record<string, Key[]> | undefined, at: V3 = p.pos ?? [0, 0, 0], shell = new THREE.MeshStandardMaterial({ color: "#f4f1ff", roughness: 0.25 }), gold = new THREE.MeshStandardMaterial({ color: "#e0a83a", roughness: 0.35, metalness: 0.5 }), foam = new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.6, emissive: new THREE.Color("#8aa0d8"), emissiveIntensity: 0.18 });
    const add = (geo: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; g.add(o); return o; }, W = 6.4, D = 3.8, H = 2.9, T = 0.4;
    add(new THREE.BoxGeometry(W, T, D), shell, 0, 0.75, 0); for (const s of [1, -1]) { add(new THREE.BoxGeometry(W, H, T), shell, 0, 0.55 + H / 2, (s * (D - T)) / 2); add(new THREE.BoxGeometry(T, H, D), shell, (s * (W - T)) / 2, 0.55 + H / 2, 0); add(new THREE.BoxGeometry(W + 0.5, 0.35, 0.65), shell, 0, 0.55 + H, (s * (D - T)) / 2); add(new THREE.BoxGeometry(0.65, 0.35, D + 0.5), shell, (s * (W - T)) / 2, 0.55 + H, 0); for (const q of [1, -1]) add(new THREE.BoxGeometry(0.6, 0.8, 0.6), gold, s * 2.5, 0.4, q * 1.4); }
    add(new THREE.BoxGeometry(0.35, 1.3, 0.35), gold, -W / 2 + 0.1, H + 1.1, 0); add(new THREE.BoxGeometry(1.1, 0.35, 0.35), gold, -W / 2 + 0.5, H + 1.6, 0);
    const blobs = Array.from({ length: 34 }, (_, i) => { const x = (hash01(i, 3) - 0.5) * (W - 1.2), z = (hash01(i, 5) - 0.5) * (D - 1.0), s = 0.5 + hash01(i, 7) * 0.55; return add(new THREE.IcosahedronGeometry(s, 2), foam, x, H + 0.35 + hash01(i, 9) * 0.35, z); });
    const n = p.bubbles ?? 14, glass = new THREE.MeshPhysicalMaterial({ color: "#d8ecff", roughness: 0.05, transparent: true, opacity: 0.4, emissive: new THREE.Color("#7fb0ff"), emissiveIntensity: 0.25 }), bub = Array.from({ length: n }, (_, i) => add(new THREE.SphereGeometry(0.12 + hash01(i, 13) * 0.2, 16, 12), glass, 0, 0, 0)); bub.forEach((b) => (b.castShadow = false));
    g.scale.setScalar(p.s ?? 1);
    return { object: g, update: (f) => { const v = (c: string) => (k?.[c]?.length ? evalTrack(k[c], f) : 0); g.position.set(at[0] + v("x"), at[1] + v("y"), at[2] + v("z")); g.rotation.set(0, ((p.yaw ?? 0) * Math.PI) / 180, v("tipZ") * Math.PI / 180 + Math.sin(f * 0.25 + seed) * 0.02 * (p.rock ?? 1)); blobs.forEach((b, i) => b.scale.setScalar(1 + 0.05 * Math.sin(f * 0.2 + i))); bub.forEach((b, i) => { const u = (f * (0.008 + hash01(i, 15) * 0.008) + hash01(i, 17)) % 1; b.position.set((hash01(i, 19) - 0.5) * W + Math.sin(f * 0.08 + i) * 0.3, H + 0.6 + u * 5, (hash01(i, 21) - 0.5) * D); b.scale.setScalar(Math.max(0.01, Math.sin(Math.PI * u))); }); } };
  });
};
