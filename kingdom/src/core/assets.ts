/** Asset loading with real progress. Every GLB is unpacked the same way: materials by name, sockets, colliders. */
import { BufferAttribute, BufferGeometry, Mesh, Object3D, Quaternion, Vector3, type Material, type Texture, type WebGLRenderer } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { ATTRIBUTES, SURFACE_LAYERS, type MaterialLibrary, type SurfaceId } from './materials';
import type { Socket } from './types';
import sizes from './asset-sizes.json';

export interface LoadedModel {
  root: Object3D;
  sockets: Socket[];
  colliders: Mesh[];
}

/** Resolve a path under public/assets, wherever the site is hosted. */
export const assetUrl = (path: string): string => new URL(`${import.meta.env.BASE_URL}assets/${path}`, document.baseURI).href;

export class AssetStore {
  private readonly gltf = new GLTFLoader();
  private readonly ktx2 = new KTX2Loader();
  private readonly loaded = new Map<string, { got: number; total: number }>();
  private readonly models = new Map<string, Promise<LoadedModel>>();
  /** Materials that a module supplies for everybody ('water', ...), and the meshes waiting for them. */
  private readonly provided = new Map<string, Material>();
  private readonly byMaterial = new Map<string, Mesh[]>();
  /** Everything that will be downloaded, in bytes (tools/sizes.mjs). */
  private readonly expected = Object.values(sizes as Record<string, number>).reduce((a, b) => a + b, 1);
  onProgress: (fraction: number, label: string) => void = () => {};

  constructor(renderer: WebGLRenderer, private readonly library: () => MaterialLibrary) {
    this.ktx2.setWorkerLimit(3).detectSupport(renderer);
    this.gltf.setKTX2Loader(this.ktx2);
    this.gltf.setMeshoptDecoder(MeshoptDecoder);
  }

  private track(key: string, got: number, total: number): void {
    this.loaded.set(key, { got, total: Math.max(total, got, 1) });
    let g = 0, t = 0;
    for (const v of this.loaded.values()) { g += v.got; t += v.total; }
    this.onProgress(g / Math.max(t, this.expected), key);
  }

  /** Fetch bytes with progress. Throws with the path in the message when the file is missing. */
  async bytes(path: string): Promise<ArrayBuffer> {
    const res = await fetch(assetUrl(path));
    const type = res.headers.get('content-type') ?? '';
    if (!res.ok || type.includes('text/html')) throw new Error(`Asset not found: ${path}`);
    const total = Number(res.headers.get('content-length') ?? 0);
    this.track(path, 0, total || 1);
    if (!res.body) return res.arrayBuffer();
    const reader = res.body.getReader();
    const chunks: Uint8Array[] = [];
    let got = 0;
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      chunks.push(value); got += value.length;
      this.track(path, got, Math.max(total, got));
    }
    const out = new Uint8Array(got);
    let o = 0;
    for (const c of chunks) { out.set(c, o); o += c.length; }
    this.track(path, got, got);
    return out.buffer;
  }

  async texture(path: string): Promise<Texture> {
    const data = await this.bytes(path);
    return new Promise((resolve, reject) => this.ktx2.parse(data, (t) => resolve(t as unknown as Texture), reject));
  }

  /** Load a GLB from public/assets. Cached: calling twice returns the same model; clone root to place it again. */
  model(path: string): Promise<LoadedModel> {
    let p = this.models.get(path);
    if (!p) { p = this.loadModel(path); this.models.set(path, p); }
    return p;
  }

  /** Use this material for every mesh whose Blender material is called `name`, in all models loaded before or after. */
  provide(name: string, material: Material): void {
    this.provided.set(name, material);
    this.byMaterial.get(name)?.forEach((m) => { m.material = material; });
  }

  private async loadModel(path: string): Promise<LoadedModel> {
    const data = await this.bytes(path);
    const gltf = await this.gltf.parseAsync(data, '');
    const root = gltf.scene;
    root.name = path;
    root.updateMatrixWorld(true);
    const sockets: Socket[] = [], colliders: Mesh[] = [], named: [Mesh, string][] = [];
    root.traverse((o) => {
      if (o.name.startsWith('SKT_')) sockets.push(readSocket(o, path));
      const mesh = o as Mesh;
      if (!mesh.isMesh) return;
      if (inCollider(o)) { mesh.visible = false; colliders.push(mesh); return; }
      const mat = Array.isArray(mesh.material) ? mesh.material[0] : mesh.material;
      const name = mat.name.replace(/\.\d+$/, '');
      named.push([mesh, name]);
      prepareGeometry(mesh.geometry, name);
    });
    this.library().assign(root);
    for (const [mesh, name] of named) {
      if (name in SURFACE_LAYERS || name === 'surface' || name === 'cloth' || name === 'glow') continue;
      const list = this.byMaterial.get(name) ?? []; list.push(mesh); this.byMaterial.set(name, list);
      const mat = this.provided.get(name); if (mat) mesh.material = mat;
    }
    return { root, sockets, colliders };
  }
}

function inCollider(o: Object3D | null): boolean {
  for (; o; o = o.parent) if (o.name.startsWith('COL_')) return true;
  return false;
}

function readSocket(o: Object3D, source: string): Socket {
  const [, kind = '', ...rest] = o.name.split('_');
  const q = o.getWorldQuaternion(new Quaternion());
  const s = o.getWorldScale(new Vector3());
  return {
    name: o.name, kind, detail: rest.filter((r) => !/^\d+$/.test(r)).join('_'),
    position: o.getWorldPosition(new Vector3()),
    up: new Vector3(0, 1, 0).applyQuaternion(q), forward: new Vector3(0, 0, 1).applyQuaternion(q),
    scale: (s.x + s.y + s.z) / 3, source, extras: { ...o.userData },
  };
}

/** Rename vertex colours to the names our shaders use and make sure the surface layer is stored in Tint alpha. */
export function prepareGeometry(g: BufferGeometry, materialName: string): void {
  const paint = g.getAttribute('color');
  if (paint && !g.getAttribute(ATTRIBUTES.paint)) { g.setAttribute(ATTRIBUTES.paint, paint); g.deleteAttribute('color'); }
  const tint = g.getAttribute('color_1');
  if (tint && !g.getAttribute(ATTRIBUTES.tint)) { g.setAttribute(ATTRIBUTES.tint, tint); g.deleteAttribute('color_1'); }
  const layer = SURFACE_LAYERS[materialName as SurfaceId];
  if (layer !== undefined) setLayer(g, layer);
}

/** Write one surface layer into Tint alpha, creating the attribute when the model has none. */
export function setLayer(g: BufferGeometry, layer: number): void {
  const n = g.getAttribute('position').count;
  const old = g.getAttribute(ATTRIBUTES.tint);
  const out = new Uint8Array(n * 4);
  for (let i = 0; i < n; i++) {
    out[i * 4] = old ? Math.round(old.getX(i) * 255) : 255;
    out[i * 4 + 1] = old ? Math.round(old.getY(i) * 255) : 255;
    out[i * 4 + 2] = old ? Math.round(old.getZ(i) * 255) : 255;
    out[i * 4 + 3] = layer;
  }
  g.setAttribute(ATTRIBUTES.tint, new BufferAttribute(out, 4, true));
}
