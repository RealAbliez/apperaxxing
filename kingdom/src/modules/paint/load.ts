/**
 * Loads the painted layers and joins them into two texture arrays (albedo: block-compressed, data: plain RGBA8) plus the brush map.
 * Called once during loading, before the modules' init. A layer without a file keeps its flat stand-in colour.
 */
import {
  CompressedArrayTexture, DataArrayTexture, LinearFilter, LinearMipmapLinearFilter, NoColorSpace, RepeatWrapping, SRGBColorSpace,
  type CompressedPixelFormat, type CompressedTexture, type PixelFormat, type Texture,
} from 'three';
import { SURFACE_LAYERS, type SurfaceId } from '../../core/materials';
import type { Ctx } from '../../core/types';
import { markPainted } from './index';

interface Level { data: Uint8Array<ArrayBuffer>; width: number; height: number }

const levelsOf = (t: Texture): Level[] => (t as CompressedTexture).mipmaps as unknown as Level[];

export async function loadPaint(ctx: Ctx): Promise<void> {
  const ids = Object.keys(SURFACE_LAYERS) as SurfaceId[];
  const get = (file: string): Promise<Texture | null> => ctx.assets.texture(`paint/${file}.ktx2`).catch(() => null);
  const [brush, albedo, data] = await Promise.all([
    get('brush'), Promise.all(ids.map((id) => get(`${id}_a`))), Promise.all(ids.map((id) => get(`${id}_d`))),
  ]);
  const depth = Math.max(...ids.map((id) => SURFACE_LAYERS[id])) + 1;
  const anisotropy = Math.min(ctx.quality.anisotropy, ctx.renderer.capabilities.getMaxAnisotropy());

  const a = join(ids, albedo, depth), d = join(ids, data, depth);
  if (!a || !d) return; // nothing painted yet: the flat colours stay
  a.texture.colorSpace = SRGBColorSpace;
  d.texture.colorSpace = NoColorSpace;
  for (const t of [a.texture, d.texture]) { t.anisotropy = anisotropy; t.needsUpdate = true; }
  if (brush) {
    brush.wrapS = brush.wrapT = RepeatWrapping;
    brush.magFilter = LinearFilter; brush.minFilter = LinearMipmapLinearFilter;   // plain KTX2 files arrive with nearest filtering
    brush.colorSpace = NoColorSpace;
    brush.anisotropy = Math.min(4, anisotropy);
    brush.needsUpdate = true;
  }
  ctx.materials.setTextures({ albedo: a.texture, data: d.texture, brush: brush ?? undefined });
  markPainted(ids.filter((id) => a.has.has(id) && d.has.has(id)));
}

/** One texture array from single textures of the same size and GPU format. Missing layers stay empty. */
function join(ids: SurfaceId[], parts: (Texture | null)[], depth: number): { texture: CompressedArrayTexture | DataArrayTexture; has: Set<SurfaceId> } | null {
  const first = parts.find((p) => p);
  if (!first) return null;
  const ref = levelsOf(first), has = new Set<SurfaceId>();
  const levels = ref.map((l) => ({ data: new Uint8Array(l.data.length * depth), width: l.width, height: l.height }));
  parts.forEach((p, i) => {
    if (!p) return;
    const own = levelsOf(p);
    if (p.format !== first.format || own.length !== ref.length || own[0].data.length !== ref[0].data.length) {
      console.warn(`[paint] ${ids[i]} has another size or encoding than the other layers, so it keeps its flat colour`);
      return;
    }
    own.forEach((l, k) => levels[k].data.set(l.data, l.data.length * SURFACE_LAYERS[ids[i]]));
    has.add(ids[i]);
    p.dispose();
  });
  let texture: CompressedArrayTexture | DataArrayTexture;
  if ((first as CompressedTexture).isCompressedTexture) {
    texture = new CompressedArrayTexture(levels as unknown as ImageData[], ref[0].width, ref[0].height, depth, first.format as CompressedPixelFormat, first.type);
  } else {
    texture = new DataArrayTexture(levels[0].data, ref[0].width, ref[0].height, depth);
    texture.format = first.format as PixelFormat; texture.type = first.type;
    texture.generateMipmaps = true;
  }
  texture.wrapS = texture.wrapT = RepeatWrapping;
  texture.magFilter = LinearFilter;
  texture.minFilter = LinearMipmapLinearFilter;
  return { texture, has };
}
