/** Reads the card files written by tools/flora/cards.py and turns every chunk into one instanced mesh. */
import { BufferAttribute, BufferGeometry, InstancedBufferAttribute, InstancedBufferGeometry, Mesh, Sphere, Vector3, type ShaderMaterial } from 'three';

export interface ChunkInfo { n: number; at: number; box: number[]; ball: number[] }
export interface GroupInfo { look: string; grid: string; zone?: number; chunks: ChunkInfo[] }
export interface CardFile { cells: number[][]; maxSize: number; maxExit: number; groups: GroupInfo[]; data: ArrayBuffer; start: number }
export interface Chunk { mesh: Mesh; geometry: InstancedBufferGeometry; count: number; center: Vector3; radius: number; look: string; zone: number }

export function parseCards(data: ArrayBuffer): CardFile {
  const head = new DataView(data);
  if (head.getUint32(0, false) !== 0x464c4f31) throw new Error('Not a card file');
  const len = head.getUint32(4, true), info = JSON.parse(new TextDecoder().decode(new Uint8Array(data, 8, len))) as Omit<CardFile, 'data' | 'start'>;
  return { ...info, data, start: 8 + len };
}

/** Columns and rows of the card meshes: more rows bend smoothly, three columns fold along the middle. */
const GRIDS: Record<string, [number, number]> = { quad: [1, 1], card: [1, 2], leaf: [2, 2], fold: [2, 1], long: [1, 5] };
const grids = new Map<string, BufferGeometry>();

function grid(kind: string): BufferGeometry {
  let g = grids.get(kind);
  if (g) return g;
  const [nx, ny] = GRIDS[kind] ?? GRIDS.card, pos: number[] = [], uv: number[] = [], idx: number[] = [];
  for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { pos.push(i / nx - 0.5, j / ny, 0); uv.push(i / nx, j / ny); }
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const a = j * (nx + 1) + i, b = a + nx + 1; idx.push(a, a + 1, b, a + 1, b + 1, b); }
  g = new BufferGeometry();
  g.setAttribute('position', new BufferAttribute(new Float32Array(pos), 3));
  g.setAttribute('uv', new BufferAttribute(new Float32Array(uv), 2));
  g.setIndex(idx);
  grids.set(kind, g);
  return g;
}

export function buildChunks(file: CardFile, materials: Record<string, ShaderMaterial>): Chunk[] {
  const out: Chunk[] = [];
  for (const group of file.groups) {
    const base = grid(group.grid), material = materials[group.look];
    for (const c of group.chunks) {
      const g = new InstancedBufferGeometry(), n = c.n;
      g.setAttribute('position', base.getAttribute('position')); g.setAttribute('uv', base.getAttribute('uv')); g.setIndex(base.getIndex());
      let at = file.start + c.at;
      g.setAttribute('iPos', new InstancedBufferAttribute(new Uint16Array(file.data, at, n * 4), 4, true)); at += n * 8;
      for (const name of ['iAxis', 'iMass', 'iTint', 'iShape', 'iExtra']) { g.setAttribute(name, new InstancedBufferAttribute(new Uint8Array(file.data, at, n * 4), 4, true)); at += n * 4; }
      g.instanceCount = n;
      // the box of the chunk is the mesh matrix, so positions fit into 16 bits; the culling sphere is written in the same space
      const [x, y, z, sx, sy, sz] = c.box, [cx, cy, cz, r] = c.ball, big = Math.max(sx, sy, sz);
      g.boundingSphere = new Sphere(new Vector3((cx - x) / sx, (cy - y) / sy, (cz - z) / sz), r / big);
      const mesh = new Mesh(g, material);
      mesh.name = `FLO_${group.look}`;
      mesh.position.set(x, y, z); mesh.scale.set(sx, sy, sz); mesh.updateMatrixWorld(true); mesh.matrixAutoUpdate = false; mesh.matrixWorldAutoUpdate = false;
      out.push({ mesh, geometry: g, count: n, center: new Vector3(cx, cy, cz), radius: r, look: group.look, zone: group.zone ?? 0 });
    }
  }
  return out;
}
