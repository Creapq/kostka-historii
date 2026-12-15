// SET S — night battlefield: bare straw-littered soil, a row of dark houses with a few lit windows on the horizon,
// an optional canal strip. Dimensions and colours are parameters so the comparison loop can tune them.
import * as THREE from "three";
import { buildSkyline } from "./skyline";
import { makeRng } from "../tex/pocRng";
import { noiseCanvas, scatterStrokes, toTexture } from "../tex/textures";
import { groundRelief } from "../tex/relief";

export type NightFieldParams = {
  ground: { dark: string; light: string; straw: string; strawCount: number; repeat: number };
  houses: { z: number; count: number; spanX: number; wall: string; roof: string; window: string; windowGain: number; lit: number; seed: number; height: [number, number] };
  canal?: { x: number; width: number };
};
export const NIGHT_FIELD_DEFAULTS: NightFieldParams = {
  ground: { dark: "#1c0c08", light: "#5a3020", straw: "#8a5a3a", strawCount: 900, repeat: 40 },
  houses: { z: -150, count: 22, spanX: 320, wall: "#3a2a24", roof: "#24382c", window: "#ffd9a0", windowGain: 2.2, lit: 0.35, seed: 5, height: [9, 16] },
};

export const buildNightField = (scene: THREE.Scene, p: NightFieldParams) => {
  const c = noiseCanvas({ size: 1024, seed: 21, dark: p.ground.dark, light: p.ground.light, baseCells: 24, octaves: 5, contrast: 1.5, grain: 0.35 });
  scatterStrokes(c, makeRng(9), p.ground.strawCount, p.ground.straw, [30, 110], [1, 2.4], [0.3, 0.8]);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(900, 900), groundRelief(c, 22, { repeat: [p.ground.repeat, p.ground.repeat], strength: 2.2, roughness: 0.95, cells: 64 }));
  ground.rotation.x = -Math.PI / 2;
  ground.receiveShadow = true;
  scene.add(ground);

  // a dense rounded town on the horizon, a few windows lit (Michał 15.12: "więcej zabudowy w tle, mniej kanciate")
  const h = p.houses, wall = new THREE.Color(h.wall);
  scene.add(buildSkyline({
    seed: h.seed,
    rows: [
      { x: [-h.spanX / 2, h.spanX / 2], z: [h.z - 12, h.z + 12], count: h.count + 10, h: h.height, towers: 0.08 },
      { x: [-h.spanX * 0.6, h.spanX * 0.6], z: [h.z - 50, h.z - 20], count: h.count + 6, h: [h.height[0] * 1.4, h.height[1] * 1.9], towers: 0.15 },
    ],
    walls: [h.wall, `#${wall.clone().multiplyScalar(1.25).getHexString()}`, `#${wall.clone().multiplyScalar(0.8).getHexString()}`],
    roofs: [h.roof, `#${new THREE.Color(h.roof).multiplyScalar(1.3).getHexString()}`],
    window: "#120a08", dome: h.roof,
    night: { lit: h.lit, gain: h.windowGain, color: h.window },
  }));
};
