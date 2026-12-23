import type { Material, Object3D, ShaderMaterial, Texture } from 'three';

/**
 * Painted hard surfaces. All of them are drawn by ONE material: the layer index picks the painting from a
 * texture array, so whole buildings merge into a single draw call. Blender materials use these exact names.
 */
export const SURFACE_LAYERS = {
  stone_ivory: 0,     // large pale ashlar blocks: castle walls and towers
  stone_trim: 1,      // smooth carved ivory: mouldings, sills, corbels, ribs, balustrades
  stone_frieze: 2,    // carved ornament band, U runs along the band, V 0..1 m across it
  paving_ivory: 3,    // flagstones: bridges, courtyards, steps
  slate_teal: 4,      // scalloped roof slates, V runs down the slope
  gold_aged: 5,       // gold trim, finials
  rock_cliff: 6,      // island rock (tri-planar in the shader)
  turf: 7,            // painted grass ground
  bark: 8,            // V runs along the branch
  cloth_royal: 9,     // banners: U,V 0..1 over the whole banner
  stone_ruin: 10,     // old-kingdom blocks, cool grey-teal
  cobble_wet: 11,     // undercity streets
  mud: 12,
  wood_plank: 13,     // U runs along the plank
  wood_beam: 14,      // U runs along the beam
  metal_rust: 15,     // patched sheets with rivets
  metal_dark: 16,     // iron, pipes, chains
  plaster_grime: 17,
  shingle_scrap: 18,  // undercity roofs, V runs down the slope
  cloth_patch: 19,    // laundry, awnings; colour comes from Tint
  rope: 20,
  moss: 21,
  door_royal: 22,     // studded timber doors, U along the plank
  bone_plaster: 23,   // the Bearer and other statues: smooth, weathered, monumental
  sign_atlas: 24,     // undercity picture signs: 4 x 4 cells of 0.5 m, no letters
  glass_stained: 25,  // castle windows: U,V 0..1 over the whole window, painted leading, glows softly
  brick_soot: 26,     // sooty brick: chimneys, alchemy shops
  copper_green: 27,   // copper with verdigris: pipes, stills, tanks, domes
  glass_window: 28,   // undercity panes: U,V 0..1 over the window; Tint = light colour, dark Tint = unlit
} as const;

/** Layers that glow. Everything else reflects light only. */
export const GLOWING_LAYERS: readonly SurfaceId[] = ['glass_stained', 'glass_window'];

export type SurfaceId = keyof typeof SURFACE_LAYERS;

/** Everything that needs its own shader. Not merged into the surface material. */
export type SpecialId =
  | 'glow'            // emissive bulbs, tubes, vats: Tint is the colour
  | 'leaf_canopy' | 'leaf_ivy' | 'leaf_fern' | 'leaf_flower' | 'grass'
  | 'water';

export interface MaterialLibrary {
  /** The one shared opaque painted material. */
  readonly surface: ShaderMaterial;
  /** Same painting, double sided and with cloth sway driven by Paint alpha. */
  readonly cloth: ShaderMaterial;
  get(id: SurfaceId | SpecialId): Material;
  /** Swap the materials of a loaded object for library materials, by material name. */
  assign(object: Object3D): void;
  /** Base for custom shaders: shared uniforms plus the GLSL library (see docs/CONTRACT.md). */
  createShader(options: {
    name: string;
    vertex: string;
    fragment: string;
    uniforms?: Record<string, { value: unknown }>;
    defines?: Record<string, string | number | boolean>;
    transparent?: boolean;
    additive?: boolean;
    doubleSided?: boolean;
    depthWrite?: boolean;
    alphaToCoverage?: boolean;
  }): ShaderMaterial;
  setTextures(textures: { albedo?: Texture; data?: Texture; brush?: Texture }): void;
}

/** Per-vertex data. See docs/CONTRACT.md for how Blender writes it. */
export const ATTRIBUTES = {
  /** COLOR_0 from Blender attribute "Paint": R ambient occlusion, G edge highlight, B random per part, A overgrowth: moss above, grime below (sway weight for cloth and leaves) */
  paint: 'aPaint',
  /** COLOR_1 from Blender attribute "Tint": RGB multiplies the albedo, A = surface layer / 255 (written by the packer) */
  tint: 'aTint',
} as const;
