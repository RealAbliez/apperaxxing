import type * as THREE from 'three';
import type { FilmRendererAPI, Look } from '../core/types';
/** agent 1 replaces this */
export async function createRenderer(gl: THREE.WebGLRenderer, look: Look): Promise<FilmRendererAPI> { throw new Error('film renderer not built yet: use --renderer baseline'); }
