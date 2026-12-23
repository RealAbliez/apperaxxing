/** Trees, ivy, grass, flowers and wind. Owned by the flora agent. Everything green is baked into card files by tools/flora; this module draws them. */
import { DoubleSide, GLSL3, Group, LinearFilter, LinearMipmapLinearFilter, ShaderMaterial, SRGBColorSpace, Vector4, type Texture, type Vector3 } from 'three';
import { K_COMMON, K_UNIFORMS, K_WIND } from '../../core/glsl';
import type { QualitySettings } from '../../core/quality';
import type { Ctx, KingdomModule } from '../../core/types';
import { buildChunks, parseCards, type CardFile, type Chunk } from './cards';
import { LEAF_FRAG, LEAF_SHADOW_FRAG, LEAF_SHADOW_VERT, LEAF_VERT, LOOKS } from './shader';

const FILES = ['trees', 'ivy', 'ground', 'lees'];
/** Trunks, limbs and roots, modelled in Blender. */
const MODELS = ['flora/tree_gate.glb', 'flora/trees_small.glb'];
/** Wood whose shadow nobody would miss. */
const QUIET = ['flora/ivy_stems.glb', 'flora/trees_far.glb'];
/** Per look: distance where thinning starts and ends, share of cards that is left. */
const LOD: Record<string, [number, number, number]> = { canopy: [90, 420, 0.3], far: [2000, 4000, 1], ivy: [10, 60, 0.2], mass: [900, 2000, 0.5], clump: [900, 2000, 0.5], hang: [40, 160, 0.4], ground: [14, 70, 0.14], drift: [70, 420, 0.5] };
/** Farther away than this nothing of it can be seen any more. */
const REACH: Record<string, number> = { ground: 230, drift: 420, hang: 240, ivy: 98, mass: 900 };
/** Single ivy leaves vanish from here on, big clumps in three values take their place. Metres, not scaled by the quality level. */
const SWAP = 48;
const CASTS = new Set(['canopy']);

/**
 * The 14 m walls hide one side from the other. Returns the zone that cannot be seen from here: 1 = the court (from outside, low enough),
 * 2 = the lawn outside (from inside the court), 0 = none. Plants in the line of the gate belong to neither, see zone() in tools/flora/cards.py.
 */
function hiddenZone(p: Vector3): number {
  const y = p.y - 300, x = p.x, z = p.z;
  if (y < -1) return 0;
  if (z > 70) return y < 14 + 0.18 * (z - 66) ? 1 : 0;
  return y < 11.5 && z < 60 && z > 12 && x > -36 && x < 44 && z < 63 - Math.max(0, x + 6) * 0.15 && x > -58 + z * 0.45 ? 2 : 0;
}

export class Flora implements KingdomModule {
  readonly name = 'flora' as const;
  private readonly root = new Group();
  private files: CardFile[] = [];
  private leaves!: Texture;
  private chunks: Chunk[] = [];
  private materials: Record<string, ShaderMaterial> = {};
  private readonly lod: Record<string, { value: Vector4 }> = {};
  private readonly uCut = { value: 0.5 };

  async load(ctx: Ctx): Promise<void> {
    const [leaves, ...bins] = await Promise.all([ctx.assets.texture('flora/leaves.ktx2'), ...FILES.map((f) => ctx.assets.bytes(`flora/${f}.bin`))]);
    this.leaves = leaves; this.files = bins.map(parseCards);
    leaves.colorSpace = SRGBColorSpace; leaves.magFilter = LinearFilter; leaves.minFilter = LinearMipmapLinearFilter;
    leaves.anisotropy = Math.min(ctx.quality.anisotropy, ctx.renderer.capabilities.getMaxAnisotropy()); leaves.needsUpdate = true;
  }

  async init(ctx: Ctx): Promise<void> {
    const file = this.files[0], cells = Array.from({ length: 64 }, (_, i) => new Vector4(...(file.cells[i] ?? [0, 0, 0, 0])));
    const shared = { uLeaves: { value: this.leaves }, uCells: { value: cells }, uCard: { value: new Vector4(file.maxSize, file.maxExit, 3 / 2048, 0) }, uCut: this.uCut };
    for (const [look, o] of Object.entries(LOOKS)) {
      this.lod[look] = { value: new Vector4(...LOD[look], 1) };
      const f = (v: number) => v.toFixed(4);
      const defines: Record<string, string | number> = { TURN: f(o.turn), FACE: f(o.face), PUFF: f(o.puff), TRANSLUCENCY: f(o.translucency), SWAY: f(o.sway), SWAY_ROOT: look === 'canopy' ? '1.0' : '0.0', FLUTTER: f(o.flutter), LIFT: f(o.lift), LEAFY: f(o.leafy), RIM: look === 'canopy' || look === 'far' ? '0.16' : '0.0', CALM: look === 'clump' || look === 'ivy' ? '0.8' : look === 'canopy' || look === 'far' ? '0.55' : '0.25' };
      if (look === 'clump') defines.APPEAR = f(SWAP);
      if (look === 'ivy') defines.VANISH = f(SWAP * 1.2);
      if (look === 'ground' || look === 'drift' || look === 'hang') defines.GROUND = 1;
      const uniforms = { ...shared, uLod: this.lod[look] };
      const m = ctx.materials.createShader({ name: `leaf_${look}`, vertex: LEAF_VERT, fragment: LEAF_FRAG, uniforms, defines, doubleSided: true, alphaToCoverage: true });
      if (CASTS.has(look)) m.userData.shadowMaterial = new ShaderMaterial({
        name: `shadow-${look}`, glslVersion: GLSL3, side: DoubleSide, defines, uniforms: { ...(ctx.U as unknown as Record<string, { value: unknown }>), ...uniforms },
        vertexShader: `${K_UNIFORMS}\n${K_COMMON}\n${K_WIND}\n${LEAF_SHADOW_VERT}`, fragmentShader: LEAF_SHADOW_FRAG, polygonOffset: true, polygonOffsetFactor: 1.6, polygonOffsetUnits: 2,
      });
      this.materials[look] = m;
    }
    for (const f of this.files) this.chunks.push(...buildChunks(f, this.materials));
    for (const c of this.chunks) { this.root.add(c.mesh); if (CASTS.has(c.look)) ctx.shadows.add(c.mesh, { wind: true }); }
    await Promise.all([...MODELS.map((m) => ctx.place(m, 'hero')), ...QUIET.map((m) => ctx.place(m, 'hero', { shadow: false })), ctx.place('flora/fungus.glb', 'lees', { shadow: false })]);
    this.root.name = 'FLO'; ctx.scene.add(this.root);
  }

  setQuality(_ctx: Ctx, q: QualitySettings): void {
    for (const m of Object.values(this.materials)) { if (m.alphaToCoverage !== q.msaa > 0) { m.alphaToCoverage = q.msaa > 0; m.needsUpdate = true; } }
    this.uCut.value = q.msaa > 0 ? 0.02 : 0.5;
    for (const [look, l] of Object.entries(this.lod)) { const [a, b, c] = LOD[look]; l.value.set(a * q.lodScale, b * q.lodScale, c, look === 'mass' || look === 'clump' || look === 'far' || look === 'canopy' ? Math.min(1, 0.2 + 0.8 * q.foliageDensity) : Math.max(0.5, q.foliageDensity)); }
  }

  update(ctx: Ctx): void {
    const p = ctx.camera.position, hidden = hiddenZone(p);
    for (const c of this.chunks) {
      const l = this.lod[c.look].value, d = Math.max(0, c.center.distanceTo(p) - c.radius), s = Math.min(1, Math.max(0, (d - l.x) / (l.y - l.x)));
      c.mesh.visible = (hidden === 0 || c.zone !== hidden) && d < (REACH[c.look] ?? 1e9) && (c.look !== 'clump' || d + 2 * c.radius > SWAP - 8);
      c.geometry.instanceCount = Math.max(1, Math.ceil(c.count * Math.min(1, (1 + (l.z - 1) * s * s * (3 - 2 * s)) * l.w)));
    }
  }
}
