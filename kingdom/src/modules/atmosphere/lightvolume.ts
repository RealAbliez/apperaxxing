/**
 * Baked light volume: hundreds of lanterns, windows and vats become two 3D textures.
 * Every material samples them once, so small lights are free no matter how many there are.
 *   texture 0: rgb = sqrt(light / range), a = sky visibility
 *   texture 1: xyz = dominant light direction * directionality, packed to 0..1
 * The good version, with occlusion and one bounce, comes from tools/atmosphere/bake_lights.py. Lights that are not in that file
 * (new, moved, or grey-box) are added at start-up into a second, coarser volume without occlusion.
 */
import { Box3, ClampToEdgeWrapping, Data3DTexture, LinearFilter, RGBAFormat, UnsignedByteType, Vector3 } from 'three';
import type { BakedLight, Ctx } from '../../core/types';
import type { SharedUniforms } from '../../core/uniforms';

const RANGE = 6;

const volume = (d: Uint8Array<ArrayBuffer>, nx: number, ny: number, nz: number): Data3DTexture => {
  const t = new Data3DTexture(d, nx, ny, nz);
  t.format = RGBAFormat; t.type = UnsignedByteType; t.minFilter = t.magFilter = LinearFilter;
  t.wrapS = t.wrapT = t.wrapR = ClampToEdgeWrapping; t.unpackAlignment = 1; t.needsUpdate = true;
  return t;
};
/** One dark voxel: stands in while there is no bake. */
export const emptyVolume = (): Data3DTexture => volume(new Uint8Array([0, 0, 0, 255]), 1, 1, 1);

export interface LightBake { min: number[]; size: number[]; lights: number[][]; colour: Data3DTexture; dir: Data3DTexture }

/** Reads the file written by bake_lights.py. Null when there is none. */
export async function loadBake(ctx: Ctx): Promise<LightBake | null> {
  const raw = await ctx.assets.bytes('atmosphere/lights.bin').catch(() => null);
  if (!raw || new TextDecoder().decode(new Uint8Array(raw, 0, 4)) !== 'KLIT') return null;
  const n = new DataView(raw).getUint32(4, true), h = JSON.parse(new TextDecoder().decode(new Uint8Array(raw, 8, n))) as { min: number[]; size: number[]; dim: [number, number, number]; range: number; lights: number[][] };
  if (h.range !== RANGE) return null;
  const body = new Uint8Array(await new Response(new Blob([new Uint8Array(raw, 8 + n)]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
  const count = h.dim[0] * h.dim[1] * h.dim[2], dir = new Uint8Array(count * 4);
  for (let i = 0, a = count * 4, b = 0; i < count; i++) { dir[b++] = body[a++]; dir[b++] = body[a++]; dir[b++] = body[a++]; dir[b++] = 255; }
  return { ...h, colour: volume(body.slice(0, count * 4), ...h.dim), dir: volume(dir, ...h.dim) };
}

/** Lights the bake does not know. If many of the baked lights no longer exist, the file is out of date and null is returned. */
export function missingLights(bake: LightBake, lights: BakedLight[]): BakedLight[] | null {
  const near = (p: { x: number; y: number; z: number }, q: number[]): boolean => Math.abs(p.x - q[0]) < 0.25 && Math.abs(p.y - q[1]) < 0.25 && Math.abs(p.z - q[2]) < 0.25;
  const alive = bake.lights.filter((q) => lights.some((l) => near(l.position, q))).length;
  return alive < bake.lights.length * 0.75 ? null : lights.filter((l) => !bake.lights.some((q) => near(l.position, q)));
}

export function buildLightVolume(U: SharedUniforms, lights: BakedLight[], bounds: Box3, cell = 1): void {
  if (!lights.length) { U.uLightVolScale.value = 0; return; }
  const size = bounds.getSize(new Vector3()), nx = Math.ceil(size.x / cell), ny = Math.ceil(size.y / cell), nz = Math.ceil(size.z / cell), n = nx * ny * nz;
  const rgb = new Float32Array(n * 3), dir = new Float32Array(n * 3);
  for (const l of lights) {
    const R = l.radius, p = l.position, c = l.color;
    const x0 = Math.max(0, Math.floor((p.x - R - bounds.min.x) / cell)), x1 = Math.min(nx - 1, Math.ceil((p.x + R - bounds.min.x) / cell));
    const y0 = Math.max(0, Math.floor((p.y - R - bounds.min.y) / cell)), y1 = Math.min(ny - 1, Math.ceil((p.y + R - bounds.min.y) / cell));
    const z0 = Math.max(0, Math.floor((p.z - R - bounds.min.z) / cell)), z1 = Math.min(nz - 1, Math.ceil((p.z + R - bounds.min.z) / cell));
    for (let z = z0; z <= z1; z++) for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
      const dx = p.x - (bounds.min.x + (x + 0.5) * cell), dy = p.y - (bounds.min.y + (y + 0.5) * cell), dz = p.z - (bounds.min.z + (z + 0.5) * cell);
      const d = Math.hypot(dx, dy, dz);
      if (d >= R) continue;
      const fade = 1 - (d / R) ** 2, w = (fade * fade * l.intensity) / (0.6 + d * d * 0.16), i = (z * ny + y) * nx + x, lum = (c.r * 0.3 + c.g * 0.6 + c.b * 0.1) * w / Math.max(d, 0.3);
      rgb[i * 3] += c.r * w; rgb[i * 3 + 1] += c.g * w; rgb[i * 3 + 2] += c.b * w;
      dir[i * 3] += dx * lum; dir[i * 3 + 1] += dy * lum; dir[i * 3 + 2] += dz * lum;
    }
  }
  const a = new Uint8Array(n * 4), b = new Uint8Array(n * 4);
  for (let i = 0; i < n; i++) {
    const L = rgb[i * 3] * 0.3 + rgb[i * 3 + 1] * 0.6 + rgb[i * 3 + 2] * 0.1;
    for (let k = 0; k < 3; k++) { a[i * 4 + k] = 255 * Math.sqrt(Math.min(1, rgb[i * 3 + k] / RANGE)); b[i * 4 + k] = 127.5 + 127.5 * Math.max(-1, Math.min(1, dir[i * 3 + k] / Math.max(L, 1e-4))); }
    a[i * 4 + 3] = 255; b[i * 4 + 3] = 255;
  }
  U.uLightVol.value?.dispose(); U.uLightVolDir.value?.dispose();
  U.uLightVol.value = volume(a, nx, ny, nz); U.uLightVolDir.value = volume(b, nx, ny, nz);
  U.uLightVolMin.value.copy(bounds.min);
  U.uLightVolSize.value.set(nx * cell, ny * cell, nz * cell);
  U.uLightVolScale.value = RANGE;
}
