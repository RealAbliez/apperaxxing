#!/usr/bin/env node
/**
 * Turns a raw Blender GLB into a small, fast one:   node tools/pack.mjs in.glb out.glb
 *  - material name -> texture layer, stored in COLOR_1 alpha, so all painted surfaces share one material
 *  - merges everything with the same material class inside each object
 *  - keeps SKT_ sockets (with extras) and COL_ colliders
 *  - 8-bit colours, 16-bit normals, meshopt compression. UVs stay float because they are metres, not 0..1.
 */
import { NodeIO, PropertyType } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions';
import { dedup, joinPrimitives, prune, reorder, quantize, weld } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';
import { readFileSync, statSync } from 'node:fs';
import { Logger, Verbosity } from '@gltf-transform/core';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const [src, dst] = process.argv.slice(2);
if (!src || !dst) { console.error('usage: node tools/pack.mjs in.glb out.glb'); process.exit(1); }
const here = dirname(fileURLToPath(import.meta.url));
const table = readFileSync(resolve(here, '../src/core/materials.ts'), 'utf8');
const LAYERS = Object.fromEntries([...table.split('SURFACE_LAYERS = {')[1].split('} as const')[0].matchAll(/^\s*(\w+):\s*(\d+)/gm)].map((m) => [m[1], Number(m[2])]));

await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
const doc = await io.read(src);
doc.setLogger(new Logger(Verbosity.WARN));
const root = doc.getRoot(), buffer = root.listBuffers()[0] ?? doc.createBuffer();
const shared = new Map(), materialFor = (n) => { if (!shared.has(n)) shared.set(n, doc.createMaterial(n)); return shared.get(n); };
const isCollider = (mesh) => root.listNodes().some((n) => n.getMesh() === mesh && n.getName().startsWith('COL_'));
const stats = { tris: 0, colliders: 0 };

for (const mesh of root.listMeshes()) {
  if (isCollider(mesh)) { stats.colliders++; for (const p of mesh.listPrimitives()) { for (const s of p.listSemantics()) if (s !== 'POSITION') p.setAttribute(s, null); p.setMaterial(null); } continue; }
  const groups = new Map();
  for (const p of mesh.listPrimitives()) {
    const id = (p.getMaterial()?.getName() ?? 'stone_ivory').replace(/\.\d+$/, ''), layer = LAYERS[id];
    const n = p.getAttribute('POSITION').getCount(), c0 = p.getAttribute('COLOR_0'), c1 = p.getAttribute('COLOR_1');
    const paint = new Uint8Array(n * 4), tint = new Uint8Array(n * 4), v = [0, 0, 0, 0], u8 = (x) => Math.max(0, Math.min(255, Math.round(x * 255)));
    for (let i = 0; i < n; i++) {
      if (c0) c0.getElement(i, v); else { v[0] = 1; v[1] = 0; v[2] = 0.5; v[3] = 0; } paint.set([u8(v[0]), u8(v[1]), u8(v[2]), u8(v[3] ?? 0)], i * 4);
      if (c1) c1.getElement(i, v); else v.fill(1); tint.set([u8(v[0]), u8(v[1]), u8(v[2]), layer ?? 0], i * 4);
    }
    for (const s of p.listSemantics()) if (/^(COLOR_|TANGENT|TEXCOORD_[1-9]|_)/.test(s)) p.setAttribute(s, null);
    p.setAttribute('COLOR_0', doc.createAccessor().setType('VEC4').setArray(paint).setNormalized(true).setBuffer(buffer));
    p.setAttribute('COLOR_1', doc.createAccessor().setType('VEC4').setArray(tint).setNormalized(true).setBuffer(buffer));
    if (!p.getAttribute('TEXCOORD_0')) p.setAttribute('TEXCOORD_0', doc.createAccessor().setType('VEC2').setArray(new Float32Array(n * 2)).setBuffer(buffer));
    const cls = layer === undefined ? id : id.startsWith('cloth_') ? 'cloth' : 'surface';
    p.setMaterial(materialFor(cls)); stats.tris += (p.getIndices()?.getCount() ?? n) / 3;
    if (!groups.has(cls)) groups.set(cls, []); groups.get(cls).push(p);
  }
  for (const list of groups.values()) if (list.length > 1) { const j = joinPrimitives(list); list.forEach((p) => mesh.removePrimitive(p)); mesh.addPrimitive(j); }
}
await doc.transform(weld(), reorder({ encoder: MeshoptEncoder, target: 'performance' }), quantize({ pattern: /^(NORMAL|COLOR_\d)$/, quantizeNormal: 10, quantizeColor: 8 }), dedup({ propertyTypes: [PropertyType.ACCESSOR, PropertyType.MESH] }), prune({ keepLeaves: true, keepAttributes: true, keepExtras: true }));
doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
await io.write(dst, doc);
const kb = (f) => `${(statSync(f).size / 1024).toFixed(0)} KB`;
console.log(`[pack] ${dst.split('/assets/')[1] ?? dst}: ${Math.round(stats.tris).toLocaleString('en')} tris, ${root.listMeshes().length - stats.colliders} meshes, ${stats.colliders} colliders, ${root.listNodes().filter((n) => n.getName().startsWith('SKT_')).length} sockets, ${kb(src)} -> ${kb(dst)}`);
