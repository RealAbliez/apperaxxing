// every primitive: triangle winding must agree with its vertex normals, no NaN, no degenerate normals
import { GeoBuilder } from '../../src/core/kit';
import * as THREE from 'three';
const T: Record<string, (b: GeoBuilder) => void> = {
  box: b => b.box([1, 2, 3], [2, 4, 1]), bevelBox: b => b.box([1, 2, 3], [2, 4, 1], { bevel: 0.1 }), bevelOmit: b => b.box([0, 0, 0], [2, 4, 1], { bevel: 0.1, omit: 'yZ' }),
  cyl: b => b.cyl([0, 0, 0], [1, 3, 0.5], 1, 0.6, 12, { bevel: 0.1 }), cylUp: b => b.cyl([0, 0, 0], [0, 3, 0], 1, 1), cylDown: b => b.cyl([0, 3, 0], [0, 0, 0], 1, 1),
  tube: b => b.tube([[0, 0, 0], [0, 1, 0], [1, 2, 0], [2, 2, 1]], 0.2, 8, { caps: true }), pipe: b => b.pipe([[0, 0, 0], [0, 3, 0], [3, 3, 0], [3, 3, 4]], 0.2, { flangeEvery: 1 }), cable: b => b.cable([0, 5, 0], [9, 5, 1], 1),
  extrude: b => b.extrude([[0, 0], [3, 0], [3, 1], [1, 1], [1, 3], [0, 3]], 0.5, { bevel: 0.05, back: true }), extrudeHole: b => b.extrude([[0, 0], [3, 0], [3, 3], [0, 3]], 0.5, { back: true, holes: [[[1, 1], [2, 1], [2, 2], [1, 2]]] }),
  loft: b => b.loft([0, 1, 2].map(y => Array.from({ length: 8 }, (_, k) => { const a = -k / 8 * 6.2832; return [Math.cos(a) * (1 + y * 0.1), y, Math.sin(a)] as [number, number, number]; })), { capStart: true, capEnd: true }),
  ellipsoid: b => b.ellipsoid([0, 0, 0], [1, 2, 1.5]), stairs: b => b.stairs([0, 0, 0], [0, 3, 5], 1.2), railing: b => b.railing([0, 0, 0], [4, 0, 1]), ladder: b => b.ladder([0, 0, 0], 4),
  quad: b => b.quad([0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]), window: b => b.window([0, 0, 0], [1, 0, 0], [0, 1, 0], 2, 1), facade: b => b.facade([0, 0, 0], [0, 0, -1], [0, 1, 0], 20, 40),
  turned: b => b.at([5, 1, 2], () => b.box([0, 0, 0], [1, 2, 3], { bevel: 0.1 }), 0.7, 0.3, 0.2),
};
let bad = 0;
for (const [name, f] of Object.entries(T)) {
  const b = new GeoBuilder(1); f(b); let flip = 0, nan = 0, tot = 0;
  for (const k of b.buckets.values()) for (let i = 0; i < k.ni; i += 3) {
    const p = [0, 1, 2].map(j => new THREE.Vector3().fromArray(k.pos, k.idx[i + j] * 3)), n = new THREE.Vector3(); for (let j = 0; j < 3; j++) n.add(new THREE.Vector3(k.nor[k.idx[i + j] * 4], k.nor[k.idx[i + j] * 4 + 1], k.nor[k.idx[i + j] * 4 + 2]));
    const g = p[1].clone().sub(p[0]).cross(p[2].clone().sub(p[0])); tot++; if (![...p[0].toArray(), n.x].every(Number.isFinite) || n.length() < 1) nan++; else if (g.length() > 1e-9 && g.dot(n) < 0) flip++;
  }
  if (flip || nan) bad++; console.log((flip || nan ? 'FAIL ' : 'ok   ') + name.padEnd(12), tot, 'tris', flip, 'flipped', nan, 'bad');
}
console.log(bad ? bad + ' FAILED' : 'ALL OK');
