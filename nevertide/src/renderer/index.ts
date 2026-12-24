/**
 * Accumulation renderer. One frame = N complete deferred renders, each with its own sub-pixel, lens, shutter, light, sky and lobe sample, averaged in linear light.
 *   createRenderer(gl, look) -> begin(city, opts), step() until done, present();  or renderFrame(city, opts).
 * Extras: `config` in opts (Partial<RendererConfig>) overrides config.ts for one call. A scene can carry its own cameras, mirror and shadow region in
 * `ctx.root.userData.shot: Partial<ShotDef>`. `globalThis.NEVERTIDE_PROF = true` (or config.profile) prints ms per stage per pass.
 */
import type * as THREE from 'three';
import type { FilmRendererAPI, Look } from '../core/types';
import { FilmRenderer } from './pipeline';
export { makeForwardMaterial } from './forward';
export type { RendererConfig } from './config';
export async function createRenderer(gl: THREE.WebGLRenderer, look: Look): Promise<FilmRendererAPI> { return new FilmRenderer(gl, look); }
