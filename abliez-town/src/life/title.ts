/** THE TITLE. Real outlines from our own typeface, held on the focal plane of the shot 5 camera so it stays razor sharp and locked to the frame. */
import * as THREE from 'three';
import type { CityContext } from '../core/types';
import { GATE_H, GATE_W, PALETTE, lin } from '../core/canon';
import { smootherstep } from '../core/rng';
import { makeForwardMaterial } from '../renderer/forward';
import { strokeText, TITLE_FONT } from '../materials/font';
import { TITLE } from '../layout/plan';
import { SHOTS } from '../layout/shots';
export function titleMesh() {
  const T = strokeText(TITLE.text, { font: TITLE_FONT, height: 1, outlines: true, res: 160, grow: 0.0093 } as Parameters<typeof strokeText>[1]), pos: number[] = [], g: number[] = [], idx: number[] = []; const box = T.glyphs.map(q => [q.x, q.x + q.w]);
  let x0 = 1e9, x1 = -1e9; for (const o of T.outlines) { const V = (a: [number, number][]) => a.map(p => new THREE.Vector2(...p)); let pts = V(o.outer); if (THREE.ShapeUtils.area(pts) < 0) pts = pts.reverse(); const holes = o.holes.map(h => { const v = V(h); return THREE.ShapeUtils.area(v) > 0 ? v.reverse() : v; }), all = pts.concat(...holes), base = pos.length / 3; let cx = 0; for (const p of all) { cx += p.x / all.length; x0 = Math.min(x0, p.x); x1 = Math.max(x1, p.x); } let k = 0, best = 1e9; box.forEach(([a, b], i) => { const d = Math.max(a - cx, cx - b, 0) + Math.abs((a + b) / 2 - cx) * 1e-3; if (d < best) { best = d; k = i; } }); for (const p of all) { pos.push(p.x, p.y, 0); g.push(k); } for (const f of THREE.ShapeUtils.triangulateShape(pts, holes)) idx.push(...f.map(i => i + base)); }
  for (let i = 0; i < pos.length; i += 3) pos[i] -= x0; const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('aG', new THREE.Float32BufferAttribute(g, 1)); geo.setIndex(idx);
  const c = lin(PALETTE.bone), U = { uK: { value: 0 }, uSpan: { value: TITLE.t1 - TITLE.t0 }, uC: { value: new THREE.Vector3(...c).multiplyScalar(1.15) } };
  const mat = makeForwardMaterial({ uniforms: U, vertexShader: `in float aG;uniform float uK,uSpan;flat out float vA;void main(){float t=uK-aG*.055;vA=clamp(t/(uSpan*.85),0.,1.);vA=vA*vA*vA*(vA*(vA*6.-15.)+10.);gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.);}`, fragmentShader: `flat in float vA;uniform vec3 uC;void main(){oColor=vec4(uC*vA,vA*.92);}` }); mat.depthTest = false;
  const m = new THREE.Mesh(geo, mat); m.frustumCulled = false; m.renderOrder = 50; m.matrixAutoUpdate = false; m.name = 'life/title'; return { mesh: m, width: x1 - x0, U };
}
export function addTitle(ctx: CityContext) {
  const { mesh, width, U } = titleMesh(), R = TITLE.rect, cam = new THREE.PerspectiveCamera(), O = new THREE.Vector3(), M = new THREE.Matrix4(); ctx.addForward(mesh, { shots: [5], reflect: false });
  ctx.onUpdate(t => {
    U.uK.value = t - TITLE.t0; mesh.visible = t > TITLE.t0; if (!mesh.visible) return; const c = SHOTS[4].camera(t), f = c.focus, W = f * GATE_W / c.focal, H = f * GATE_H / c.focal; cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.target); if (c.roll) cam.rotateZ(c.roll); cam.updateMatrix(); const s = W * R.w / width;
    O.set((R.x - 0.5) * W, (0.5 - (R.y + R.h * 0.5)) * H - s * 0.5, -f); mesh.matrix.copy(cam.matrix).multiply(M.makeTranslation(O.x, O.y, O.z)).multiply(M.makeScale(s, s, s)); mesh.matrixWorldNeedsUpdate = true;
  }, [5]); void smootherstep;
}
