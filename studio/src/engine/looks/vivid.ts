// The channel's vivid look (Michał 22.12.2026: "kolory jaśniejsze, wyraźniejsze, lepsze"). Films set their own light with
// lookOverrides and most of them drifted into warm, dim, brownish pictures. This pass runs on EVERY shot after the overrides:
// more fill light, a cleaner (less orange) sun, a deeper blue sky, a rim light that cuts figures out of the background,
// and a brighter grade with vibrance and a touch of sharpening. Shot "vivid": 0 switches it off, 0.5 halves it.
import * as THREE from "three";
import type { LookPreset } from "./index";

const mix = (a: string, b: string, k: number) => `#${new THREE.Color(a).lerp(new THREE.Color(b), k).getHexString()}`;
const boost = (a: string, ds: number, dl = 0) => { const c = new THREE.Color(a), h = { h: 0, s: 0, l: 0 }; c.getHSL(h); return `#${c.setHSL(h.h, Math.min(1, h.s * (1 + ds)), Math.min(1, h.l + dl)).getHexString()}`; };

export type VividKind = "day" | "indoor" | "dark";
export const vividKind = (name: string): VividKind => (/NIGHT|DUSK|RAIN|FIRE/.test(name) ? "dark" : /INTERIOR/.test(name) ? "indoor" : "day");

export const vivify = (look: LookPreset, name: string, k = 1): LookPreset => {
  if (k <= 0) return look;
  const kind = vividKind(name), day = kind === "day", dark = kind === "dark", l = look.lights, g = look.post.grade;
  const f = dark ? 0.4 * k : day ? k : 0.65 * k; // night and storms keep their mood, only clearer
  return {
    ...look,
    sky: day ? { ...look.sky, top: boost(look.sky.top, 0.12 * f), horizon: mix(look.sky.horizon, "#bfe4ff", 0.45 * f), cloudLight: "#ffffff" } : look.sky,
    fog: { ...look.fog, density: look.fog.density * (1 - 0.45 * f) },
    lights: {
      hemi: { ...l.hemi, sky: mix(l.hemi.sky, "#ffffff", 0.35 * f), ground: mix(l.hemi.ground, "#fff0e0", 0.35 * f), intensity: l.hemi.intensity * (1 + 0.32 * f) },
      key: { ...l.key, color: mix(l.key.color, "#fffaf0", 0.5 * f), intensity: l.key.intensity * (1 + 0.06 * f) },
    },
    post: {
      ...look.post,
      bloom: { ...look.post.bloom, strength: look.post.bloom.strength * (1 - 0.35 * f), threshold: Math.max(look.post.bloom.threshold, 1) },
      grade: {
        ...g, saturation: g.saturation * (1 + 0.04 * f), contrast: 1 + (g.contrast - 1) + 0.05 * f, vignette: g.vignette * (1 - 0.6 * f),
        gain: g.gain.map((v) => 1 + (v - 1) * (1 - 0.5 * f)) as [number, number, number], gamma: g.gamma * (1 + 0.05 * f),
        vibrance: 0.42 * f, sharpen: 0.35 * f,
      },
    },
    env: (look.env ?? 0.3) * (1 + 0.15 * f),
  };
};

/** light from behind the subject as the camera sees it: a bright edge on hair and shoulders. No shadow, so it is cheap */
export const rimLight = (scene: THREE.Scene, camPos: THREE.Vector3, subject: THREE.Vector3, name: string, k = 1) => {
  if (k <= 0) return;
  const kind = vividKind(name), d = subject.clone().sub(camPos).setY(0).normalize();
  const rim = new THREE.DirectionalLight(kind === "dark" ? "#bcd0ff" : "#fff6e2", (kind === "dark" ? 0.7 : kind === "indoor" ? 0.9 : 0.75) * k);
  rim.position.copy(subject).addScaledVector(d, 14).add(new THREE.Vector3(-d.z * 8, 11, d.x * 8));
  rim.target.position.copy(subject);
  scene.add(rim, rim.target);
};
