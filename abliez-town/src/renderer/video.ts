/** Contract stub (see docs/ARCHITECTURE.md). Agent 1 implements it after the renderer is proven. */
import type * as THREE from 'three'; import type { City } from '../core/city'; import type { FilmRendererAPI, ShotId } from '../core/types';
export interface ExportOpts { height: 804 | 1608; passes: 64 | 128 | 256; shots: ShotId[] }
export interface ExportProgress { stage: 'render' | 'sound' | 'join'; shot: ShotId; frame: number; frames: number; pass: number; passes: number; secPerFrame: number; etaSec: number }
export class FilmExporter {
  constructor(public gl: THREE.WebGLRenderer, public canvas: HTMLCanvasElement, public city: City, public film: FilmRendererAPI) {}
  async codecs(): Promise<{ video: string | null; audio: string | null }> { return { video: null, audio: null }; }
  async saved(o: ExportOpts): Promise<ShotId[]> { return []; }
  async run(o: ExportOpts, onProgress: (p: ExportProgress) => void, signal: AbortSignal): Promise<void> { throw new Error('not built'); }
  async join(o: ExportOpts, onProgress: (p: ExportProgress) => void): Promise<Blob> { throw new Error('not built'); }
  async clear(o?: ExportOpts): Promise<void> {}
}
