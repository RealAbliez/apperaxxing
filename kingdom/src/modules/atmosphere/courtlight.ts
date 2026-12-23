/**
 * Small light in the castle yard, one 3D texture made at start-up: an amber pool around every wall lantern, and the warm light that
 * the sunlit lane throws back onto the feet of the shaded walls. Strong at the ground, gone at about six metres, so the violet shade above stays.
 */
import { ClampToEdgeWrapping, Color, Data3DTexture, LinearFilter, RGBAFormat, UnsignedByteType, Vector3 } from 'three';
import type { BakedLight, Ctx } from '../../core/types';
import { hex } from '../../core/uniforms';

export const COURT_RANGE = 3;
export interface Lane { middle: number; half: number; east: number; lowest: number }
/** Across the sun's direction: the fountain lies at 33.1, the roundel before the gate at about 47. */
export const LANE: Lane = { middle: 41.5, half: 8.0, east: -25, lowest: 299 };

const MIN = [-62, 299, 8], SIZE = [114, 21, 68], CELL = 0.6;

const inside = (poly: [number, number][], x: number, z: number): boolean => {
  let c = false; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) { const [a, b] = poly[i], [p, q] = poly[j]; if (b > z !== q > z && x < ((p - a) * (z - b)) / (q - b) + a) c = !c; } return c;
};

export function courtLight(ctx: Ctx, lights: BakedLight[]): { map: Data3DTexture; min: Vector3; size: Vector3 } {
  const [nx, ny, nz] = SIZE.map((s) => Math.ceil(s / CELL)), rgb = new Float32Array(nx * ny * nz * 3), out = new Uint8Array(nx * ny * nz * 4);
  const poly = ctx.layout.heroCastle.walls.flatMap((w) => [w.from, w.to] as [number, number][]).sort((a, b) => Math.atan2(a[1] - 5, a[0]) - Math.atan2(b[1] - 5, b[0]));
  const yard = new Uint8Array(nx * nz); for (let z = 0; z < nz; z++) for (let x = 0; x < nx; x++) yard[z * nx + x] = inside(poly, MIN[0] + (x + 0.5) * CELL, MIN[2] + (z + 0.5) * CELL) ? 1 : 0;
  // ---- lanterns: a clear pool of about three metres with a faint tail. Yellower than below: orange light on lilac shade turns pink
  const amber = hex('#FFB454');
  for (const l of lights) {
    const p = l.position, R = Math.min(l.radius, 7.5), deep = l.intensity > 2 ? 0.45 : 1, side = inside(poly, p.x, p.z) ? 1 : 0, gate = Math.abs(p.x + 20) < 4.5 && p.z > 62.5 && p.z < 69.5;
    if (p.y < 299 || p.y > 322 || p.x < MIN[0] - R || p.x > MIN[0] + SIZE[0] + R || p.z < MIN[2] - R || p.z > MIN[2] + SIZE[2] + R) continue;
    const lo = [p.x, p.y, p.z].map((v, i) => Math.max(0, Math.floor((v - R - MIN[i]) / CELL))), hi = [p.x, p.y, p.z].map((v, i) => Math.min([nx, ny, nz][i] - 1, Math.ceil((v + R - MIN[i]) / CELL)));
    for (let z = lo[2]; z <= hi[2]; z++) for (let y = lo[1]; y <= hi[1]; y++) for (let x = lo[0]; x <= hi[0]; x++) {
      if (!gate && yard[z * nx + x] !== side) continue;
      const d = Math.hypot(p.x - MIN[0] - (x + 0.5) * CELL, p.y - MIN[1] - (y + 0.5) * CELL, p.z - MIN[2] - (z + 0.5) * CELL); if (d >= R) continue;
      const f = 1 - (d / R) ** 2, w = f * f * l.intensity * deep * 3.4 / (0.9 + d * d * 0.42), i = ((z * ny + y) * nx + x) * 3;
      rgb[i] += amber.r * w; rgb[i + 1] += amber.g * w; rgb[i + 2] += amber.b * w;
    }
  }
  // ---- light thrown back by the sunlit lane
  const s = ctx.U.uSunDir.value, flat = Math.hypot(s.x, s.z), ax = -s.x / flat, az = -s.z / flat, sx = Math.abs(az), sz = Math.abs(ax), lane: [number, number][] = [];
  for (let k = -28; k <= 60; k += 3) { const x = LANE.middle * sx + ax * k, z = LANE.middle * sz + az * k; if (inside(poly, x, z)) lane.push([x, z]); }
  const warm = hex('#E0B27C'), c = new Color();
  for (let z = 0; z < nz; z++) for (let x = 0; x < nx; x++) {
    if (!yard[z * nx + x]) continue;
    const px = MIN[0] + (x + 0.5) * CELL, pz = MIN[2] + (z + 0.5) * CELL; let e = 0; for (const [a, b] of lane) e += 1 / ((px - a) ** 2 + (pz - b) ** 2 + 26);
    e = 0.04 + 0.36 * Math.min(1, e * 1.7);
    // the west wall stands across the sun: the lawn in front of it throws the evening back. The gate front takes a taller, calmer share, so it stays the lightest wall
    const off = (px + 36) * 0.878 - (pz - 57) * 0.479, west = Math.min(1, Math.max(0, (7 - off) / 5)), front = Math.min(1, Math.max(0, (pz - 57) / 4)) * Math.min(1, Math.max(0, (px + 31) / 4)) * Math.min(1, Math.max(0, (-4 - px) / 4));
    for (let y = 0; y < ny; y++) {
      const h = Math.max(0, MIN[1] + (y + 0.5) * CELL - 300), k = e * Math.exp(-((h / 4.6) ** 1.6)) + west * 0.15 * Math.exp(-((h / 5.4) ** 1.7)) + front * 0.30 * Math.exp(-((h / 13) ** 2)); if (k < 0.002) break;
      c.copy(warm).multiplyScalar(k); const i = ((z * ny + y) * nx + x) * 3; rgb[i] += c.r; rgb[i + 1] += c.g; rgb[i + 2] += c.b;
    }
  }
  for (let i = 0; i < nx * ny * nz; i++) { for (let k = 0; k < 3; k++) out[i * 4 + k] = 255 * Math.sqrt(Math.min(1, rgb[i * 3 + k] / COURT_RANGE)) + 0.5; out[i * 4 + 3] = 255; }
  const t = new Data3DTexture(out, nx, ny, nz); t.format = RGBAFormat; t.type = UnsignedByteType; t.minFilter = t.magFilter = LinearFilter; t.wrapS = t.wrapT = t.wrapR = ClampToEdgeWrapping; t.unpackAlignment = 1; t.needsUpdate = true;
  return { map: t, min: new Vector3(...MIN), size: new Vector3(nx * CELL, ny * CELL, nz * CELL) };
}
