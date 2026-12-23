/** Colour of the air in every direction, taken from the painted sky, so distant things melt into exactly the sky behind them. */
import { ClampToEdgeWrapping, Color, DataTexture, DataUtils, HalfFloatType, LinearFilter, RGBAFormat, SRGBColorSpace } from 'three';
import type { Ctx } from '../../core/types';
import { hex } from '../../core/uniforms';
import { untone } from './look';

/** Whole sphere in one small map: Lambert's equal-area projection around the zenith. Must match kAirUv in glsl.ts and air_map() in paint_sky.py. */
function make(size: number, pick: (i: number) => Color): DataTexture {
  const d = new Uint16Array(size * size * 4);
  for (let i = 0; i < size * size; i++) {
    const c = pick(i); d[i * 4] = DataUtils.toHalfFloat(c.r); d[i * 4 + 1] = DataUtils.toHalfFloat(c.g); d[i * 4 + 2] = DataUtils.toHalfFloat(c.b); d[i * 4 + 3] = DataUtils.toHalfFloat(1);
  }
  const t = new DataTexture(d, size, size, RGBAFormat, HalfFloatType);
  t.minFilter = t.magFilter = LinearFilter; t.wrapS = t.wrapT = ClampToEdgeWrapping; t.generateMipmaps = false; t.needsUpdate = true;
  return t;
}

export function plainAir(): DataTexture { const c = hex('#C9B9BC'); return make(2, () => c); }

export async function loadAir(ctx: Ctx): Promise<DataTexture> {
  const px = new Uint8Array(await ctx.assets.bytes('atmosphere/air.bin')), size = Math.round(Math.sqrt(px.length / 3)), c = new Color();
  return make(size, (i) => untone(c.setRGB(px[i * 3] / 255, px[i * 3 + 1] / 255, px[i * 3 + 2] / 255, SRGBColorSpace)));
}
