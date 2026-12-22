// What a set puts on the ground, as circles the extras must keep out of (Michał 22.12.2026: "żeby nie wchodziły w
// tekstury"): trees, lamps, benches and the café tables, stalls, tubs, bikes and boards of the sunny street, plus how far
// from the middle of the street anybody may stand before touching the houses. Same placement loops as sunnyStreet.ts and
// streetLife.ts; scene_check.py (street_furniture) checks the actors against the same places.
import { footprint, placeItems, PLACES, type PlaceParams } from "./places";
import { decorSpots } from "./streetLife";
import { SUNNY_STREET, type SunnyStreetParams } from "./sunnyStreet";

export type Obstacles = { rounds: { x: number; z: number; r: number }[]; maxX?: number; box?: [number, number, number, number] };

export const obstaclesOf = (set: string, params: Record<string, unknown>): Obstacles => {
  if (PLACES[set]) { const R = PLACES[set].room; return { rounds: placeItems(set, params as PlaceParams).flatMap(footprint), box: R && [R.left + 1.2, R.back + 1.2, R.right - 1.2, R.front - 1.2] }; }
  if (set !== "sunnyStreet") return { rounds: [] };
  const p = { ...SUNNY_STREET, ...(params as Partial<SunnyStreetParams>) }, rounds: Obstacles["rounds"] = [], xs = p.road + 1.3;
  const kept = (cx: number, cz: number, rad: number) => (p.clear ?? []).some(([x0, z0, x1, z1]) => cx + rad > Math.min(x0, x1) && cx - rad < Math.max(x0, x1) && cz + rad > Math.min(z0, z1) && cz - rad < Math.max(z0, z1));
  for (let z = p.z0 - 6, k = 0; z > p.z1; z -= 11, k++) for (const sx of [-1, 1]) {
    const odd = (k + (sx > 0 ? 1 : 0)) % 2 === 0;
    if (kept(sx * xs, z, odd && p.trees ? 2.6 : 0.6)) continue;
    if (p.trees && odd) rounds.push({ x: sx * xs, z, r: 1.6 });
    else if (p.lamps) {
      rounds.push({ x: sx * xs, z, r: 0.4 });
      if (p.benches && k % 3 === 1 && !kept(sx * (xs + 1.6), z - 4, 1.4)) rounds.push({ x: sx * (xs + 1.6), z: z - 4, r: 1.4 });
    }
  }
  if (p.lively !== false) for (const [x, z, kind] of decorSpots(p)) rounds.push({ x, z, r: [1.5, 0.8, 1.2, 1.4, 0.8][kind] });
  return { rounds, maxX: p.road + p.pavement - 1.9 };
};
