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
import { buildHouses, type House } from "../sets/domy";

type V3 = [number, number, number];
const NOISE3 = /* glsl */ `
  float h3(vec3 p) { p = fract(p * 0.3183 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
  float n3(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f); return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y), mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
  float fbm(vec3 p) { return n3(p) * 0.52 + n3(p * 2.1) * 0.27 + n3(p * 4.3) * 0.14 + n3(p * 8.7) * 0.07; }
  /* craters: distance to the nearest seed of a cell grid, as a height (rim up, floor down) */
  float crater(vec3 p) { vec3 i = floor(p), f = fract(p); float o = 0.0; for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++) { vec3 g = vec3(float(x), float(y), float(z)); vec3 c = g + vec3(h3(i + g), h3(i + g + 7.3), h3(i + g + 13.7)) * 0.8; float r = 0.18 + 0.3 * h3(i + g + 3.1); float d = length(f - c) / r; o += smoothstep(1.25, 1.0, d) * smoothstep(0.72, 1.0, d) - 0.7 * smoothstep(0.95, 0.6, d); } return o; }
  float moonH(vec3 p) { return crater(p * 2.6) * 0.9 + crater(p * 6.1 + 4.0) * 0.45 + fbm(p * 3.0) * 0.5; }`;

const EYE = /* glsl */ `
  /* the lids and the eye of the moon over its surface colour c; n = point of the unit sphere, z toward the viewer of the eye */
  vec3 moonEye(vec3 c, vec3 n, float uO, float uL, float uT, vec3 uI, float shade) {
    float ax = abs(n.x) / 0.82, arch = ax < 1.0 ? pow(1.0 - ax * ax, 0.8) : 0.0, lid = arch * 0.52 * uO, d = lid - abs(n.y + 0.05 * n.x);
    c *= 1.0 - 0.75 * smoothstep(0.20, 0.0, abs(d)) * step(0.001, arch) * smoothstep(0.0, 0.08, uO);
    float open = smoothstep(0.0, 0.015, d) * step(0.004, uO); vec2 ev = vec2(n.x - uL * 0.26, n.y); float er = length(ev), a = atan(ev.y, ev.x);
    vec3 white = vec3(0.92, 0.86, 0.80) * (0.35 + 0.65 * shade); float vein = smoothstep(0.62, 0.72, n3(vec3(a * 7.0, er * 9.0, 3.0))) * smoothstep(0.3, 0.7, er); white = mix(white, vec3(0.75, 0.08, 0.06), vein * 0.8);
    float rays = 0.35 + 0.65 * n3(vec3(a * 11.0, er * 7.0 - uT, 1.0)); vec3 iris = uI * (0.35 + 1.25 * rays) + vec3(1.0, 0.75, 0.3) * smoothstep(0.24, 0.14, er) * 0.9;
    vec3 eye = mix(white, iris, smoothstep(0.40, 0.375, er)); eye *= 1.0 - 0.85 * smoothstep(0.035, 0.0, abs(er - 0.39));
    float slit = smoothstep(0.0, 0.02, abs(ev.x) - 0.06 * sqrt(max(0.0, 1.0 - pow(ev.y / 0.36, 2.0)))); eye *= mix(slit, 1.0, step(0.36, abs(ev.y))); eye += vec3(1.0) * smoothstep(0.05, 0.02, length(ev - vec2(-0.13, 0.15)));
    eye *= 0.45 + 0.55 * smoothstep(0.0, 0.14, d); return mix(c, eye, open); }`;

/** the moon as a real ball (the head of the Last): the eye looks along +z. set(frame, open, look, stone, glow) */
export const moonBall = (p: { r: number; iris?: string }) => {
  const m = new THREE.ShaderMaterial({ fog: false, uniforms: { uO: { value: 1 }, uL: { value: 0 }, uT: { value: 0 }, uK: { value: 0 }, uG: { value: 1 }, uI: { value: new THREE.Color(p.iris ?? "#ff2a1a") }, uS: { value: new THREE.Vector3(-0.45, 0.5, 0.75).normalize() } },
    vertexShader: `varying vec3 vO, vN, vV; void main() { vO = normalize(position); vN = normalize(mat3(modelMatrix) * normal); vec4 w = modelMatrix * vec4(position, 1.0); vV = normalize(cameraPosition - w.xyz); gl_Position = projectionMatrix * viewMatrix * w; }`,
    fragmentShader: `varying vec3 vO, vN, vV; uniform float uO, uL, uT, uK, uG; uniform vec3 uI, uS; ${NOISE3} ${EYE}
      void main() { vec3 q = vO + 5.0; float e = 0.014, h = moonH(q); vec3 gr = vec3(moonH(q + vec3(e, 0, 0)) - h, moonH(q + vec3(0, e, 0)) - h, moonH(q + vec3(0, 0, e)) - h) / e;
        float sh = clamp(dot(vN, uS), 0.0, 1.0), l = clamp(dot(normalize(vN - gr * 0.11), uS), 0.0, 1.0); vec3 c = mix(vec3(0.42, 0.44, 0.56), vec3(0.97, 0.95, 0.90), fbm(vO * 2.2 + 9.0)) * (0.12 + 1.0 * l);
        if (vO.z > 0.0) c = moonEye(c, vO, uO, uL, uT, uI, sh);
        float rim = pow(1.0 - max(0.0, dot(vN, vV)), 3.0); c += uI * rim * 0.9 * uO * uG; c = mix(c, vec3(dot(c, vec3(0.33))) * vec3(0.72, 0.75, 0.82), uK); gl_FragColor = vec4(c, 1.0); }` });
  const object = new THREE.Mesh(new THREE.SphereGeometry(p.r, 64, 44), m); object.castShadow = true; object.frustumCulled = false;
  return { object, set: (f: number, open: number, look: number, stone: number, glow: number) => { m.uniforms.uT.value = f / 30; m.uniforms.uO.value = open; m.uniforms.uL.value = look; m.uniforms.uK.value = stone; m.uniforms.uG.value = glow; } };
};

export const registerKosmos = (vfx: Registry<VfxBuilder>) => {
  vfx.add("ksiezyc", (p) => {
    const S = p.size ?? 200, m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, fog: false, uniforms: { uO: { value: 0 }, uL: { value: 0 }, uT: { value: 0 }, uG: { value: p.gain ?? 1 }, uH: { value: p.halo ?? 1 }, uB: { value: 0 }, uI: { value: new THREE.Color(p.iris ?? "#ff2a1a") } },
      vertexShader: `varying vec2 vP; void main() { vP = (uv * 2.0 - 1.0) * 1.6; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
      fragmentShader: `varying vec2 vP; uniform float uO, uL, uT, uG, uH, uB; uniform vec3 uI; ${NOISE3}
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
          // a bite: scalloped by the teeth, the broken edge glows
          float bb = vP.x - mix(1.75, 0.02, uB) - 0.10 * abs(sin(vP.y * 8.0)) - 0.05 * vP.y, gone = smoothstep(0.0, 0.02, bb) * step(0.001, uB); hc = mix(hc, hc * 0.4, gone); c = mix(c, vec3(1.0, 0.86, 0.62) * 1.2, smoothstep(0.07, 0.0, abs(bb + 0.02)) * step(0.001, uB)); edge *= 1.0 - gone; halo *= 1.0 - gone * 0.8;
          gl_FragColor = vec4(mix(hc, c, edge), max(edge, halo)); }` });
    const o = new THREE.Mesh(new THREE.PlaneGeometry(S * 1.6, S * 1.6), m); o.position.set(...((p.pos ?? [0, 300, -600]) as V3)); o.renderOrder = -4;
    return { object: o, update: (f, cam) => { o.quaternion.copy(cam.quaternion); m.uniforms.uT.value = f / 30; m.uniforms.uB.value = p.bite ? evalTrack(p.bite as Key[], f) : 0; if (p.keys) { const k = p.keys as Record<string, Key[]>, v = (c: string, d = 0) => (k[c]?.length ? evalTrack(k[c], f) : d), a = (p.pos ?? [0, 300, -600]) as V3; o.position.set(a[0] + v("x"), a[1] + v("y"), a[2] + v("z")); o.scale.setScalar(v("grow", 1)); } m.uniforms.uO.value = p.open ? evalTrack(p.open as Key[], f) : 0; m.uniforms.uL.value = p.look ? evalTrack(p.look as Key[], f) : 0; } };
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
    const rock = [mat("#4a3a34"), mat("#3a2e2c"), mat("#5c4a3c")], win = new THREE.MeshBasicMaterial({ color: new THREE.Color("#ffb648").multiplyScalar(1.15), fog: false });
    add(new THREE.BoxGeometry(W, 1.2, D), mat("#5a5878"), 0, -0.6, 0);
    for (let i = 0; i < 26; i++) { const x = (r() - 0.5) * W * 0.92, z = (r() - 0.5) * D * 0.92, c = 1 - Math.max(Math.abs(x) / W, Math.abs(z) / D) * 1.5, h = 3 + c * W * 0.34 * (0.6 + r() * 0.7), s = 3 + r() * W * 0.13; const o = add(new THREE.ConeGeometry(s, h, 5), rock[i % 3], x, -1 - h / 2, z, r() * 3); o.rotation.x = Math.PI; }
    // streets: rows of houses face each other across the cobbles; trees and lamps stand on the kerb, nothing shares a plot
    const homes: House[] = [], rows: [number, number][] = [], keep = (x: number, z: number, m: number) => !hole || x < hole[0] - m || x > hole[2] + m || z < hole[1] - m || z > hole[3] + m;
    for (let z = 6.6, q = 0; z + 3.6 < D / 2; z += q % 2 ? 13.4 : 8.2, q++) for (const s of [1, -1]) rows.push([s * z, q % 2 ? (s > 0 ? 0 : Math.PI) : s > 0 ? Math.PI : 0]);
    for (const [z, yaw] of rows) for (let x = -W / 2 + 1.2; ; ) { const w = 6 + r() * 3; if (x + w > W / 2 - 1 || homes.length >= n) break; const cx = x + w / 2; x += w + 0.8 + (r() < 0.22 ? 2.6 : r() * 0.6); if (keep(cx, z, w / 2 + 0.6)) homes.push({ x: cx, z, w, h: 8 + r() * 7, d: 6.6, yaw, hip: w < 7.6 && r() < 0.35, lit: 0.62 }); }
    const town = buildHouses(homes, (p.seed ?? seed) + 3, { window: win }); g.add(town.group);
    const road = add(new THREE.BoxGeometry(W * 0.985, 0.12, 6.4), mat("#77738c"), 0, 0.02, 0); road.castShadow = false;
    const leaf = [mat("#2f7a4c"), mat("#3f8a52")], bark = mat("#4a3428"), iron = mat("#26243a"), glow = new THREE.MeshBasicMaterial({ color: new THREE.Color("#ffd488").multiplyScalar(1.4), fog: false });
    for (let i = 0, x = -W / 2 + 4; x < W / 2 - 3; x += 8.5, i++) for (const s of [1, -1]) { if (!keep(x, s * 2.7, 1.2)) continue; if ((i + (s > 0 ? 0 : 1)) % 2) { add(new THREE.CylinderGeometry(0.1, 0.16, 3.6, 8), iron, x, 1.8, s * 2.75); add(new THREE.BoxGeometry(0.55, 0.7, 0.55), glow, x, 3.8, s * 2.75).castShadow = false; } else { add(new THREE.CylinderGeometry(0.16, 0.22, 1.6, 7), bark, x, 0.8, s * 2.75); add(new THREE.IcosahedronGeometry(1.05, 1), leaf[i % 2], x, 2.3, s * 2.75); } }
    return { object: g, update: (f) => { if (p.lit) win.color.set("#ffb648").multiplyScalar(1.15 * evalTrack(p.lit as Key[], f) + 0.02); const v = (c: string) => (k?.[c]?.length ? evalTrack(k[c], f) : 0), q = Math.PI / 180; g.position.set(at[0] + v("x"), at[1] + v("y"), at[2] + v("z")); g.rotation.set(v("tipX") * q, ((p.yaw ?? 0) + v("yaw")) * q, v("tipZ") * q); } };
  });

  vfx.add("wanna", (p, seed) => {
    const g = new THREE.Group(), k = p.keys as Record<string, Key[]> | undefined, at: V3 = p.pos ?? [0, 0, 0], shell = new THREE.MeshStandardMaterial({ color: "#f4f1ff", roughness: 0.25 }), gold = new THREE.MeshStandardMaterial({ color: "#e0a83a", roughness: 0.35, metalness: 0.5 }), foam = new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.6, emissive: new THREE.Color("#8aa0d8"), emissiveIntensity: 0.18 });
    const add = (geo: THREE.BufferGeometry, m: THREE.Material, x: number, y: number, z: number) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; g.add(o); return o; }, W = 6.4, D = 3.8, H = 2.9, T = 0.4;
    add(new THREE.BoxGeometry(W, T, D), shell, 0, 0.75, 0); for (const s of [1, -1]) { add(new THREE.BoxGeometry(W, H, T), shell, 0, 0.55 + H / 2, (s * (D - T)) / 2); add(new THREE.BoxGeometry(T, H, D), shell, (s * (W - T)) / 2, 0.55 + H / 2, 0); add(new THREE.BoxGeometry(W + 0.5, 0.35, 0.65), shell, 0, 0.55 + H, (s * (D - T)) / 2); add(new THREE.BoxGeometry(0.65, 0.35, D + 0.5), shell, (s * (W - T)) / 2, 0.55 + H, 0); for (const q of [1, -1]) add(new THREE.BoxGeometry(0.6, 0.8, 0.6), gold, s * 2.5, 0.4, q * 1.4); }
    add(new THREE.BoxGeometry(0.35, 1.3, 0.35), gold, -W / 2 + 0.1, H + 1.1, 0); add(new THREE.BoxGeometry(1.1, 0.35, 0.35), gold, -W / 2 + 0.5, H + 1.6, 0);
    const water = p.water ? add(new THREE.BoxGeometry(W - 2 * T, 0.1, D - 2 * T), new THREE.MeshPhysicalMaterial({ color: "#2f7fd0", roughness: 0.05, clearcoat: 1, emissive: new THREE.Color("#1a4aa0"), emissiveIntensity: 0.35, transparent: true, opacity: 0.9 }), 0, H + 0.2, 0) : null; void water;
    const blobs = Array.from({ length: p.foam ?? 34 }, (_, i) => { const x = (hash01(i, 3) - 0.5) * (W - 1.2), z = (hash01(i, 5) - 0.5) * (D - 1.0), s = 0.5 + hash01(i, 7) * 0.55; return add(new THREE.IcosahedronGeometry(s, 2), foam, x, H + 0.35 + hash01(i, 9) * 0.35, z); });
    const n = p.bubbles ?? 14, glass = new THREE.MeshPhysicalMaterial({ color: "#d8ecff", roughness: 0.05, transparent: true, opacity: 0.4, emissive: new THREE.Color("#7fb0ff"), emissiveIntensity: 0.25 }), bub = Array.from({ length: n }, (_, i) => add(new THREE.SphereGeometry(0.12 + hash01(i, 13) * 0.2, 16, 12), glass, 0, 0, 0)); bub.forEach((b) => (b.castShadow = false));
    g.scale.setScalar(p.s ?? 1);
    return { object: g, update: (f) => { const v = (c: string) => (k?.[c]?.length ? evalTrack(k[c], f) : 0); g.position.set(at[0] + v("x"), at[1] + v("y"), at[2] + v("z")); g.rotation.set(v("tipX") * Math.PI / 180, ((p.yaw ?? 0) * Math.PI) / 180, v("tipZ") * Math.PI / 180 + Math.sin(f * 0.25 + seed) * 0.02 * (p.rock ?? 1)); blobs.forEach((b, i) => b.scale.setScalar(1 + 0.05 * Math.sin(f * 0.2 + i))); bub.forEach((b, i) => { const u = (f * (0.008 + hash01(i, 15) * 0.008) + hash01(i, 17)) % 1; b.position.set((hash01(i, 19) - 0.5) * W + Math.sin(f * 0.08 + i) * 0.3, H + 0.6 + u * 5, (hash01(i, 21) - 0.5) * D); b.scale.setScalar(Math.max(0.01, Math.sin(Math.PI * u))); }); } };
  });

  /** the ground of the moon: real craters, dust and boulders, the horizon falling away. pos, seed, size, rocks */
  vfx.add("lunaPole", (p, seed) => {
    const g = new THREE.Group(), S = p.size ?? 2600, N = 230, sd = p.seed ?? seed, r = rng(sd), cr: [number, number, number][] = []; g.position.set(...((p.pos ?? [0, 0, 0]) as V3));
    for (let i = 0; i < 900 && cr.length < 190; i++) { const R = 9 + r() ** 3 * 170, x = (r() - 0.5) * S * 1.5, z = (r() - 0.5) * S * 1.5; if (Math.hypot(x, z) < R + (p.flat ?? 60) || cr.some(([a, b, q]) => Math.hypot(a - x, b - z) < (q + R) * 1.12)) continue; cr.push([x, z, R]); }
    const height = (x: number, z: number) => { let h = -((x * x + z * z) / (2 * (p.curve ?? 5200))); for (const [a, b, R] of cr) { const d = Math.hypot(a - x, b - z) / R; if (d < 1.7) h += R * (d < 1 ? 0.17 * (d ** 3 * 1.9 - 0.9) : 0.17 * Math.exp(-((d - 1) ** 2) * 14)); } return h + Math.sin(x * 0.021 + 1) * Math.cos(z * 0.017) * 3; };
    const geo = new THREE.PlaneGeometry(2, 2, N, N).rotateX(-Math.PI / 2), pos = geo.attributes.position as THREE.BufferAttribute, col = new Float32Array(pos.count * 3), warp = (u: number) => Math.sign(u) * (0.35 * Math.abs(u) + 0.65 * u * u) * S;
    for (let i = 0; i < pos.count; i++) { const x = warp(pos.getX(i)), z = warp(pos.getZ(i)), y = height(x, z); pos.setXYZ(i, x, y, z); const k = 0.62 + 0.2 * hash01(i, 3) + 0.14 * Math.sin(x * 0.03) * Math.sin(z * 0.025); col.set([k * 0.96, k * 0.97, k * 1.06], i * 3); }
    geo.setAttribute("color", new THREE.BufferAttribute(col, 3)); geo.computeVertexNormals();
    const o = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.98 })); o.receiveShadow = o.castShadow = true; g.add(o);
    const n = p.rocks ?? 260, rocks = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(1, 0), new THREE.MeshStandardMaterial({ color: "#a9abb8", roughness: 0.95, flatShading: true }), n), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(); rocks.castShadow = rocks.receiveShadow = true; rocks.frustumCulled = false;
    for (let i = 0; i < n; i++) { const a = r() * 6.283, d = 26 + r() ** 1.6 * S * 0.6, x = Math.cos(a) * d, z = Math.sin(a) * d, s = 0.6 + r() ** 4 * 9; rocks.setMatrixAt(i, M.compose(new THREE.Vector3(x, height(x, z) + s * 0.25, z), Q.setFromEuler(E.set(r() * 6, r() * 6, r() * 6)), new THREE.Vector3(s, s * 0.75, s))); } g.add(rocks);
    return { object: g, update: () => {} };
  });

  /** a column of water: from, to, r, on, grow (frames to arrive), off; bends and carries drops along */
  vfx.add("woda", (p, seed) => {
    const A = new THREE.Vector3(...(p.from as V3)), B = new THREE.Vector3(...(p.to as V3)), R = p.r ?? 1, on = p.on ?? 0, grow = p.grow ?? 16, off = p.off ?? 1e9, bend = p.bend ?? 2, g = new THREE.Group(), mid = A.clone().lerp(B, 0.5).add(new THREE.Vector3(bend, 0, bend * 0.3)), curve = new THREE.QuadraticBezierCurve3(A, p.arc ? new THREE.Vector3(...(p.arc as V3)) : mid, B);
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, fog: false, side: THREE.DoubleSide, uniforms: { uT: { value: 0 }, uU: { value: 0 }, uR: { value: R }, uLen: { value: curve.getLength() / R }, uE: { value: 0 } }, vertexShader: `varying vec2 vUv; varying float vF; uniform float uT, uR, uLen; void main() { vUv = uv; vec3 q = position + normal * uR * (0.22 * sin(uv.x * uLen * 1.3 - uT * 9.0) + 0.12 * sin(uv.y * 18.8 + uv.x * uLen * 2.0 - uT * 13.0)); vec4 mv = modelViewMatrix * vec4(q, 1.0); vF = abs(dot(normalize(normalMatrix * normal), normalize(mv.xyz))); gl_Position = projectionMatrix * mv; }`,
      fragmentShader: `varying vec2 vUv; varying float vF; uniform float uT, uU, uLen, uE; ${NOISE3} void main() { if (vUv.x > uU || vUv.x < uE) discard; float s = n3(vec3(vUv.y * 9.0, vUv.x * uLen * 0.9 - uT * 7.0, 1.0)); vec3 c = mix(vec3(0.10, 0.38, 0.85), vec3(0.75, 0.93, 1.0), smoothstep(0.55, 0.85, s) * 0.8 + pow(1.0 - vF, 2.0) * 0.7); gl_FragColor = vec4(c, 0.62 + 0.35 * pow(1.0 - vF, 1.5) + 0.2 * step(0.7, s)); }` });
    g.add(new THREE.Mesh(new THREE.TubeGeometry(curve, 90, R, 18), m)); const n = p.drops ?? 70, drops = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 10, 8), new THREE.MeshPhysicalMaterial({ color: "#7fc4ff", roughness: 0.05, clearcoat: 1, emissive: new THREE.Color("#2f7fe0"), emissiveIntensity: 0.4 }), n); drops.frustumCulled = false; g.add(drops);
    const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), S3 = new THREE.Vector3();
    return { object: g, update: (f) => { const u = Math.max(0, Math.min(1, (f - on) / grow)), e = Math.max(0, Math.min(1, (f - off) / grow)); g.visible = u > 0 && e < 1; m.uniforms.uT.value = f / 30; m.uniforms.uU.value = u; m.uniforms.uE.value = e; for (let i = 0; i < n; i++) { const k = (((f - on) * (0.012 + 0.012 * hash01(i, seed)) + hash01(i, seed + 1)) % 1 + 1) % 1, a = hash01(i, seed + 2) * 6.283 + f * 0.05, q = R * (1.2 + hash01(i, seed + 3) * 1.8), s = k < u && k > e ? R * (0.08 + 0.16 * hash01(i, seed + 4)) : 0; curve.getPoint(k, P); P.x += Math.cos(a) * q; P.z += Math.sin(a) * q; drops.setMatrixAt(i, M.compose(P, Q, S3.setScalar(Math.max(1e-4, s)))); } drops.instanceMatrix.needsUpdate = true; } };
  });

  /** a sheet of water on the ground that mirrors the eye of the moon: pos, w, d, grow [{f,v}] 0..1, open, look, iris, ripple, box (true = a rectangle, the water in a tub), eye (size of the reflection, share of w) */
  vfx.add("lustro", (p) => {
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, fog: false, uniforms: { uO: { value: 0 }, uL: { value: 0 }, uT: { value: 0 }, uK: { value: 1 }, uA: { value: (p.w ?? 20) / (p.d ?? 14) }, uB: { value: p.box ? 1 : 0 }, uE: { value: p.eye ?? 0.6 }, uR: { value: p.ripple ?? 1 }, uI: { value: new THREE.Color(p.iris ?? "#ff2a1a") } },
      vertexShader: `varying vec2 vP; void main() { vP = uv * 2.0 - 1.0; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
      fragmentShader: `varying vec2 vP; uniform float uO, uL, uT, uK, uA, uB, uE, uR; uniform vec3 uI; ${NOISE3} ${EYE}
        void main() { float a = atan(vP.y, vP.x), r = length(vP), rag = 0.80 + 0.16 * n3(vec3(cos(a) * 2.6, sin(a) * 2.6, 2.0)) + 0.05 * n3(vec3(cos(a) * 9.0, sin(a) * 9.0, 5.0)); float in_ = mix(smoothstep(rag * uK, rag * uK - 0.02, r), 1.0, uB); if (in_ < 0.01) discard;
          vec2 q = vec2(vP.x * uA, vP.y); float w1 = sin(length(q) * 26.0 - uT * 7.0) * exp(-length(q) * 0.9); vec2 dq = (normalize(q + 1e-4) * w1 * 0.022 + vec2(n3(vec3(q * 5.0, uT)) - 0.5, n3(vec3(q * 5.0 + 9.0, uT)) - 0.5) * 0.05) * uR; vec2 e = (q + dq) / (uE * uA);
          float er = length(e); vec3 sky = mix(vec3(0.05, 0.08, 0.22), vec3(0.50, 0.06, 0.08), smoothstep(2.0, 0.9, er) * uO); sky += vec3(0.5, 0.75, 1.0) * smoothstep(0.72, 0.8, n3(vec3(q * 9.0, uT * 1.4))) * 0.22; vec3 c = sky;
          if (er < 1.0) { vec3 n = vec3(e, sqrt(1.0 - er * er)); float h = moonH(n + 5.0), l = clamp(dot(n, normalize(vec3(-0.45, 0.45, 0.8))), 0.0, 1.0); vec3 mc = mix(vec3(0.42, 0.44, 0.56), vec3(0.97, 0.95, 0.90), fbm(n * 2.2 + 9.0)) * (0.3 + 0.8 * l) * (0.85 + 0.25 * h); mc = moonEye(mc, n, uO, uL, uT, uI, l); c = mix(c, mc * vec3(0.88, 0.95, 1.08), smoothstep(1.0, 0.97, er)); }
          c += vec3(0.8, 0.92, 1.0) * smoothstep(0.05, 0.0, abs(r - rag * uK + 0.03)) * 0.5 * (1.0 - uB); c += vec3(0.55, 0.75, 1.0) * max(0.0, w1) * 0.12 * uR; gl_FragColor = vec4(c, in_ * 0.96); }` });
    const o = new THREE.Mesh(new THREE.PlaneGeometry(p.w ?? 20, p.d ?? 14), m); o.rotation.set(-Math.PI / 2, 0, ((p.yaw ?? 0) * Math.PI) / 180); o.position.set(...((p.pos ?? [0, 0.08, 0]) as V3)); o.renderOrder = 1; const v = (k: unknown, f: number, d: number) => (k ? evalTrack(k as Key[], f) : d);
    return { object: o, update: (f) => { m.uniforms.uT.value = f / 30; m.uniforms.uO.value = v(p.open, f, 1); m.uniforms.uL.value = v(p.look, f, 0); m.uniforms.uK.value = v(p.grow, f, 1); o.visible = m.uniforms.uK.value > 0.01; } };
  });

  /** the number that did not fit the crystal: a 1 and a file of zeros running off to the horizon. pos (the 1), size, n, step (frames between zeros), on, gap, color, rise, bow, count [{f,v}] (how many are left) */
  vfx.add("cyfry", (p) => {
    const g = new THREE.Group(), n = p.n ?? 46, on = p.on ?? 0, step = p.step ?? 1, at: V3 = p.pos ?? [0, 9, -6], size = p.size ?? 5, tex = (t: string) => { const c = document.createElement("canvas"); c.width = c.height = 256; const x = c.getContext("2d")!; x.textAlign = "center"; x.textBaseline = "middle"; x.font = `900 230px "DejaVu Sans", sans-serif`; x.shadowColor = "#fff"; x.shadowBlur = 22; x.fillStyle = "#fff"; x.fillText(t, 128, 138); x.shadowBlur = 0; x.fillText(t, 128, 138); return new THREE.CanvasTexture(c); }, one = tex("1"), zero = tex("0");
    let z = 0; const list = Array.from({ length: n + 1 }, (_, i) => { const m = new THREE.SpriteMaterial({ map: i ? zero : one, color: new THREE.Color(p.color ?? "#6fc0ff").multiplyScalar(1.5), transparent: true, depthWrite: false, fog: false, blending: THREE.AdditiveBlending }), s = new THREE.Sprite(m); if (i) z -= size * (p.gap ?? 0.8) * 1.035 ** i; const k = i ? 1.02 ** i : 1.25; s.position.set(at[0] + Math.sin(i * 0.16) * (p.bow ?? 14) * Math.min(1, i / 8), at[1] + i * (p.rise ?? 0.5), at[2] + z); s.renderOrder = 8; g.add(s); return { s, k: size * k }; });
    return { object: g, update: (f) => { const left = p.count ? evalTrack(p.count as Key[], f) : 1e9; list.forEach(({ s, k }, i) => { const t = f - on - i * step; s.visible = t >= 0 && i <= left; const pop = 1 + 0.9 * Math.max(0, 1 - t / 6); s.scale.setScalar(k * pop * (1 + 0.04 * Math.sin(f * 0.25 + i))); }); } };
  });

  /** open country for the last shots: meadows, woods, a road running along z and hills at the horizon. pos, seed, road (width), grass, size, far (colour of the hills) */
  vfx.add("kraina", (p, seed) => {
    const g = new THREE.Group(), S = p.size ?? 1500, N = 170, r = rng(p.seed ?? seed), road = p.road ?? 9, wide = p.wide ?? 46; g.position.set(...((p.pos ?? [0, 0, 0]) as V3));
    const bend = (z: number) => Math.sin(z * 0.006) * (p.bend ?? 0), height = (x: number, z: number) => { const d = Math.max(0, Math.abs(x - bend(z)) - wide) / 160, k = Math.min(1, d); return (k * k * (3 - 2 * k)) * (16 + 34 * Math.sin(x * 0.009 + 1.3) * Math.cos(z * 0.0075) + 20 * Math.sin(x * 0.02 + z * 0.013)) + Math.min(1, d) * 10; };
    const geo = new THREE.PlaneGeometry(S * 2, S * 2, N, N).rotateX(-Math.PI / 2), pos = geo.attributes.position as THREE.BufferAttribute, col = new Float32Array(pos.count * 3), a = new THREE.Color(p.grass ?? "#4f8a4a"), b = new THREE.Color(p.grass2 ?? "#8aa04c"), c = new THREE.Color();
    for (let i = 0; i < pos.count; i++) { const x = pos.getX(i), z = pos.getZ(i); pos.setY(i, height(x, z)); c.lerpColors(a, b, 0.5 + 0.5 * Math.sin(x * 0.021 + Math.sin(z * 0.017) * 2)).multiplyScalar(0.85 + 0.3 * hash01(i, 5)); col.set([c.r, c.g, c.b], i * 3); }
    geo.setAttribute("color", new THREE.BufferAttribute(col, 3)); geo.computeVertexNormals(); const land = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1 })); land.receiveShadow = true; g.add(land);
    const pts: number[] = [], idx: number[] = []; for (let i = 0; i <= 160; i++) { const z = -S + (i / 160) * S * 2, x = bend(z); pts.push(x - road / 2, 0.12, z, x + road / 2, 0.12, z); if (i < 160) idx.push(i * 2, i * 2 + 2, i * 2 + 1, i * 2 + 1, i * 2 + 2, i * 2 + 3); }
    const rg = new THREE.BufferGeometry(); rg.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3)); rg.setIndex(idx); rg.computeVertexNormals(); const way = new THREE.Mesh(rg, new THREE.MeshStandardMaterial({ color: p.dust ?? "#c7a277", roughness: 1, side: THREE.DoubleSide })); way.receiveShadow = true; g.add(way);
    const n = p.trees ?? 520, crowns = new THREE.InstancedMesh(new THREE.ConeGeometry(1, 1, 7), new THREE.MeshStandardMaterial({ roughness: 0.9, flatShading: true }), n * 2), trunks = new THREE.InstancedMesh(new THREE.CylinderGeometry(1, 1.2, 1, 6), new THREE.MeshStandardMaterial({ color: "#5a4030", roughness: 1 }), n), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), V = new THREE.Vector3(); crowns.castShadow = trunks.castShadow = true; crowns.frustumCulled = trunks.frustumCulled = false; let k = 0;
    const taken: [number, number][] = []; for (let t = 0; t < 9000 && k < n; t++) { const z = (r() - 0.5) * S * 1.7, x = bend(z) + (r() < 0.5 ? -1 : 1) * (wide + 6 + r() ** 1.6 * S * 0.6), h = 11 + r() * 12; if (Math.sin(x * 0.02) + Math.cos(z * 0.023) < -0.2 || taken.some(([p0, q0]) => Math.abs(p0 - x) < 8 && Math.abs(q0 - z) < 8)) continue; taken.push([x, z]); const y = height(x, z); trunks.setMatrixAt(k, M.compose(P.set(x, y + h * 0.1, z), Q, V.set(h * 0.045, h * 0.24, h * 0.045))); for (let q = 0; q < 2; q++) { crowns.setMatrixAt(k * 2 + q, M.compose(P.set(x, y + h * (0.45 + q * 0.3), z), Q, V.set(h * (0.29 - q * 0.08), h * (0.6 - q * 0.1), h * (0.29 - q * 0.08)))); crowns.setColorAt(k * 2 + q, c.set(["#2f6f48", "#3d8250", "#2a5f4a"][k % 3]).multiplyScalar(0.9 + 0.3 * hash01(k, 9))); } k++; }
    trunks.count = k; crowns.count = k * 2; g.add(trunks, crowns);
    return { object: g, update: () => {} };
  });
};
