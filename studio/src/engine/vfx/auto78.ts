// Film "sylwester78" (30.12.2026): auto = a seventies car that drives. from, to [x, z], f0, f1, yaw (degrees; 0 = front to +z), taxi, color; bobs a little on snow.
import * as THREE from "three";
import type { Registry } from "../core/registry";
import { Kit } from "../sets/placeKit";
import { car } from "../sets/placeProps";
import type { VfxBuilder } from "./index";

export const registerAuto = (vfx: Registry<VfxBuilder>) => {
  vfx.add("auto", (p) => {
    const k = new Kit(); k.place().surface("gloss"); car(k, p.color ?? "#e8dcc0", p.taxi ?? false, false);
    const g = k.bake(), a = p.from as [number, number], b = (p.to ?? p.from) as [number, number], f0 = p.f0 ?? 0, f1 = p.f1 ?? 60; g.rotation.order = "YXZ"; g.rotation.y = THREE.MathUtils.degToRad(p.yaw ?? 0);
    return { object: g, update: (f) => {
      const u = THREE.MathUtils.clamp((f - f0) / (f1 - f0), 0, 1), e = p.brake ? 1 - (1 - u) ** 2.4 : u, run = u > 0 && u < 1 ? 1 : 0;
      g.position.set(a[0] + (b[0] - a[0]) * e, 0.05 * run * Math.abs(Math.sin(f * 0.5)), a[1] + (b[1] - a[1]) * e);
      g.rotation.x = p.brake ? 0.05 * Math.max(0, Math.sin(Math.min(1, Math.max(0, (f - f1 + 10) / 20)) * Math.PI)) : 0;
    } };
  });
};
