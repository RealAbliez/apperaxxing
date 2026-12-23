import { BufferGeometry, CatmullRomCurve3, Float32BufferAttribute, TorusGeometry, Vector3 } from 'three';
import type { Layout, Vec2 } from '../core/layout';
import { Builder, rng } from './builder';
import { gable, towerShape } from './upper';

const AMBER = '#FF9A3C', GREEN = '#4CF07A', MAGENTA = '#F0409C';
const dist2seg = (px: number, pz: number, a: Vec2, b: Vec2) => {
  const dx = b[0] - a[0], dz = b[1] - a[1], t = Math.max(0, Math.min(1, ((px - a[0]) * dx + (pz - a[1]) * dz) / (dx * dx + dz * dz)));
  return Math.hypot(px - a[0] - dx * t, pz - a[1] - dz * t);
};
export const distPath = (x: number, z: number, pts: Vec2[]) => { let d = 1e9; for (let i = 0; i < pts.length - 1; i++) d = Math.min(d, dist2seg(x, z, pts[i], pts[i + 1])); return d; };

export function groundHeight(L: Layout, x: number, z: number): number {
  const u = L.undercity, r = Math.hypot(x - u.basin.center[0], z - u.basin.center[1]);
  const t = Math.max(0, Math.min(1, (r - u.basin.inner) / (u.basin.outer - u.basin.inner)));
  const lane = Math.min(distPath(x, z, u.street.points) - 5, distPath(x, z, u.alley.points) - 3, Math.hypot(x - u.bearer.pos[0], z - u.bearer.pos[2]) - u.bearer.plazaRadius);
  return t * t * (3 - 2 * t) * u.basin.rim + Math.max(0, Math.min(1, lane / 14)) * (Math.sin(x * 0.11) * Math.cos(z * 0.09) * 1.6 + 1.2);
}

export function ground(b: Builder, L: Layout): void {
  const R = 420, n = 110, pos: number[] = [], [cx, cz] = L.undercity.basin.center;
  const P = (i: number, j: number) => { const x = cx + Math.sign(i - n / 2) * Math.pow(Math.abs((i / n) * 2 - 1), 1.6) * R, z = cz + Math.sign(j - n / 2) * Math.pow(Math.abs((j / n) * 2 - 1), 1.6) * R; return [x, groundHeight(L, x, z), z]; };
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const a = P(i, j), c = P(i + 1, j), d = P(i, j + 1), e = P(i + 1, j + 1); pos.push(...a, ...d, ...c, ...c, ...d, ...e); }
  const g = new BufferGeometry(); g.setAttribute('position', new Float32BufferAttribute(pos, 3)); g.computeVertexNormals();
  b.add(g, 'mud');
  for (const [pts, w, y] of [[L.undercity.street.points, L.undercity.street.width, 0.06], [L.undercity.alley.points, L.undercity.alley.width, 0.05]] as const) {
    const c = new CatmullRomCurve3(pts.map((p) => new Vector3(p[0], y, p[1]))), q: number[] = [], m = 60;
    for (let i = 0; i < m; i++) {
      const p0 = c.getPointAt(i / m), p1 = c.getPointAt((i + 1) / m), t0 = c.getTangentAt(i / m), t1 = c.getTangentAt((i + 1) / m);
      const a = [p0.x - t0.z * w / 2, y, p0.z + t0.x * w / 2], d = [p0.x + t0.z * w / 2, y, p0.z - t0.x * w / 2], e = [p1.x - t1.z * w / 2, y, p1.z + t1.x * w / 2], f = [p1.x + t1.z * w / 2, y, p1.z - t1.x * w / 2];
      q.push(...a, ...d, ...e, ...d, ...f, ...e);
    }
    const s = new BufferGeometry(); s.setAttribute('position', new Float32BufferAttribute(q, 3)); s.computeVertexNormals(); b.add(s, 'cobble_wet');
  }
  const { bearer, pool } = L.undercity;
  b.cyl(bearer.plazaRadius, bearer.plazaRadius, 0.3, 40, 'cobble_wet', { at: [bearer.pos[0], -0.22, bearer.pos[2]] });
  b.cyl(pool.radius, pool.radius, 0.4, 32, 'metal_dark', { at: [pool.pos[0], -0.3, pool.pos[2]] }, '#7fd6c8');
}

function shack(b: Builder, glow: Builder, x: number, z: number, yaw: number, w: number, d: number, floors: number, seed: number, y0: number): void {
  const r = rng(seed), wall = (['wood_plank', 'metal_rust', 'plaster_grime', 'wood_plank'] as const);
  let y = y0 - 0.6, ox = 0, oz = 0, lean = (r() - 0.5) * 0.09;
  const cs = Math.cos(yaw), sn = Math.sin(yaw);
  for (let i = 0; i < floors; i++) {
    const h = 2.7 + r() * 0.35 + (i ? 0 : 0.6), W = w * (0.94 + r() * 0.16) + i * 0.35, D = d * (0.94 + r() * 0.12) + i * 0.3;
    ox += (r() - 0.5) * 0.7; oz += r() * 0.45;
    const at: [number, number, number] = [x + cs * ox + sn * oz, y, z - sn * ox + cs * oz];
    b.box(W, h, D, wall[Math.floor(r() * 4)], { at, rot: [0, yaw + (r() - 0.5) * 0.1, lean] }, undefined, 1.03);
    b.box(W + 0.3, 0.26, D + 0.3, 'wood_beam', { at: [at[0], y + h - 0.12, at[2]], rot: [0, yaw, lean] });
    if (!i) { const lx = (r() - 0.5) * W * 0.5, f = D / 2 + 0.05; b.box(0.95, 2.05, 0.12, 'wood_plank', { at: [at[0] + cs * lx + sn * f, y0, at[2] - sn * lx + cs * f], rot: [0, yaw, 0] }, r() < 0.5 ? '#6f9a94' : '#b06a4c'); }
    const wins = 1 + Math.floor(r() * 2.4);
    for (let k = 0; k < wins; k++) if (r() < 0.62) {
      const lx = ((k + 0.5) / wins - 0.5) * W * 0.8, f = D / 2 + 0.06, c = r() < 0.8 ? AMBER : r() < 0.6 ? GREEN : MAGENTA;
      glow.box(0.75, 0.95, 0.1, 'moss', { at: [at[0] + cs * lx + sn * f, y + 0.95, at[2] - sn * lx + cs * f], rot: [0, yaw, lean] }, c);
    }
    y += h; lean += (r() - 0.5) * 0.05;
  }
  const g = gable(w * 1.25, 1.5 + r() * 1.8, d * 1.3, r() < 0.5);
  b.add(g, r() < 0.4 ? 'metal_rust' : 'shingle_scrap', { at: [x + cs * ox + sn * oz, y - 0.05, z - sn * ox + cs * oz], rot: [(r() - 0.5) * 0.12, yaw, lean + (r() - 0.5) * 0.1] });
  if (r() < 0.6) b.cyl(0.18, 0.18, 2.6, 7, 'metal_dark', { at: [x + cs * w * 0.3, y, z - sn * w * 0.3], rot: [0.06, 0, 0.1] });
}

export function streets(b: Builder, glow: Builder, L: Layout): void {
  const u = L.undercity, r = rng(77), avoid = (x: number, z: number, pad: number) =>
    distPath(x, z, u.street.points) < u.street.width / 2 + pad || distPath(x, z, u.alley.points) < u.alley.width / 2 + pad
    || Math.hypot(x - u.bearer.pos[0], z - u.bearer.pos[2]) < u.bearer.plazaRadius + pad || Math.hypot(x - u.pool.pos[0], z - u.pool.pos[2]) < u.pool.radius + pad
    || Math.hypot(x - u.fallenSpire.pos[0], z - u.fallenSpire.pos[2]) < 8;
  // rows facing the main street and the alley
  for (const [pts, half, minF, maxF] of [[u.street.points, u.street.width / 2, 2, 4], [u.alley.points, u.alley.width / 2, 2, 4]] as const) {
    const c = new CatmullRomCurve3(pts.map((p) => new Vector3(p[0], 0, p[1]))), len = c.getLength();
    for (const side of [-1, 1]) for (let s = 2.4; s < len - 2; ) {
      const w = 4 + r() * 2.6, p = c.getPointAt(Math.min(1, (s + w / 2) / len)), t = c.getTangentAt(Math.min(1, (s + w / 2) / len)), d = 4.4 + r() * 1.6;
      const o = half + d / 2 + 0.35 + r() * 0.5, x = p.x + t.z * o * side, z = p.z - t.x * o * side;
      if (r() > 0.07) shack(b, glow, x, z, Math.atan2(-t.z * side, t.x * side), w, d, minF + Math.floor(r() * (maxF - minF + (s > len * 0.68 ? 0 : 1))) - (s > len * 0.84 ? 1 : 0), Math.floor(r() * 1e6), 0);
      s += w + 0.25 + r() * 0.7;
    }
  }
  // the packed quarter behind, thinning out and climbing the basin walls
  for (let i = 0; i < 1500; i++) {
    const a = r() * 6.283, q = Math.sqrt(r()) * 172, x = u.basin.center[0] + Math.cos(a) * q, z = u.basin.center[1] + Math.sin(a) * q * 0.94;
    if (avoid(x, z, 5.5) || r() < Math.max(0, (q - 80) / 150)) continue;
    const gx = Math.round(x / 6.6) * 6.6 + (r() - 0.5) * 1.5, gz = Math.round(z / 6.6) * 6.6 + (r() - 0.5) * 1.5, key = `${Math.round(x / 6.6)},${Math.round(z / 6.6)}`;
    if (used.has(key) || avoid(gx, gz, 5.2)) continue; used.add(key);
    shack(b, glow, gx, gz, Math.round(r() * 4) * 1.5708 + (r() - 0.5) * 0.5, 4.6 + r() * 2, 4.4 + r() * 1.8, 1 + Math.floor(r() * 3.6), Math.floor(r() * 1e6), groundHeight(L, gx, gz));
  }
}
const used = new Set<string>();

export function nave(b: Builder, L: Layout): void {
  const { halfSpan: S, height: H, pier } = L.undercity.arch;
  for (const a of L.undercity.naveArches) {
    for (const side of [-1, 1]) {
      const full = a.broken === 'none' || a.broken === 'top' || (a.broken === 'left') !== (side < 0);
      const h = full ? H * 0.52 : H * 0.34, x = a.x + side * S;
      b.box(pier * 1.5, 1.6, pier * 1.5, 'stone_ruin', { at: [x, -0.2, a.z] }); b.box(pier, h, pier, 'stone_ruin', { at: [x, 0, a.z], rot: [0, 0.02 * side, 0] }, undefined, 0.88);
      if (!full) continue;
      b.box(pier * 1.25, 1.2, pier * 1.25, 'stone_ruin', { at: [x, h - 0.6, a.z] });
      const pts: Vector3[] = [], reach = a.broken === 'top' ? 0.7 : 1.0;
      for (let i = 0; i <= 8; i++) { const f = (i / 8) * reach, ang = f * 1.2; pts.push(new Vector3(a.x + side * (S - (1 - Math.cos(ang)) * S * 1.57), h + Math.sin(ang) * (H - h) / Math.sin(1.2), a.z)); }
      b.tube(pts, 1.35, 6, 'stone_ruin');
    }
  }
  // longitudinal ruin walls behind the rows
  const r = rng(5);
  for (let z = 116; z < 220; z += 9.5) for (const s of [-1, 1]) if (r() < 0.75) b.box(2.2, 7 + r() * 11, 7.6, 'stone_ruin', { at: [s * (S + 9 + r() * 3), -0.5, z], rot: [0, (r() - 0.5) * 0.2, (r() - 0.5) * 0.05] }, undefined, 0.8);
}

/** The Bearer: a colossal stone hand, palm up, reaching for the island. */
export function bearer(b: Builder, glow: Builder, L: Layout): void {
  const { pos: [x, y, z], height, yaw } = L.undercity.bearer, s = height / 26, A = (yaw * Math.PI) / 180, ca = Math.cos(A), sa = Math.sin(A);
  const V = (a: number, c: number, d: number) => new Vector3(x + (a * ca + d * sa) * s, y + c * s, z + (d * ca - a * sa) * s);
  b.tube([V(1.4, -3, -1.4), V(0.8, 4, -1), V(0, 10, -0.2)], 3.7 * s, 14, 'bone_plaster', undefined, 0.92);
  const palm = V(0, 13.4, 0.2); b.blob(5.2 * s, 'bone_plaster', { at: [palm.x, palm.y, palm.z], scale: [1.16, 0.92, 0.7], rot: [0.12, A, 0] }, undefined, 0.05, 2);
  const finger = (pts: [number, number, number][], r: number, end = 0.7) => { b.tube(pts.map((p) => V(...p)), r * s, 10, 'bone_plaster', undefined, end); pts.slice(1, -1).forEach((p) => { const q = V(...p); b.blob(r * s * 1.1, 'bone_plaster', { at: [q.x, q.y, q.z] }, undefined, 0.05, p[0]); }); };
  finger([[-4.6, 13, 0.2], [-6.6, 18.0, 0.2], [-6.9, 21.6, 1.6], [-5.8, 23.6, 3.0]], 1.65);
  finger([[-1.9, 15.4, -0.4], [-2.9, 20.8, -1.0], [-2.9, 24.6, 0.4], [-2.0, 26.6, 2.0]], 1.85);
  finger([[1.4, 15.6, -0.5], [1.6, 21.2, -1.4], [2.0, 24.9, -0.4], [2.4, 26.6, 1.2]], 1.85);
  finger([[4.2, 14.6, -0.2], [5.9, 18.8, -0.9], [6.2, 20.4, -0.7]], 1.75, 0.95); // broken off
  finger([[4.4, 11.4, 1.4], [8.0, 13.0, 4.0], [9.6, 16.0, 5.2], [9.4, 18.2, 5.4]], 1.95);
  b.tube([V(9, 0.9, 11), V(13, 1.2, 13), V(15.4, 0.8, 16)], 1.7 * s, 9, 'bone_plaster', undefined, 0.7); // the fallen finger
  const g = V(0.2, 16.6, 1.6); glow.blob(1.5 * s, 'moss', { at: [g.x, g.y, g.z], scale: [1.3, 0.5, 1] }, GREEN, 0.12, 4);
}

export function links(b: Builder, L: Layout): void {
  for (const c of L.chains) {
    const A = new Vector3(...c.from), B = new Vector3(...c.to), n = Math.round(A.distanceTo(B) / 4.4), d = B.clone().sub(A).normalize();
    b.box(9, 7, 9, 'stone_ruin', { at: [c.from[0], c.from[1] - 1, c.from[2]] }, undefined, 0.75);
    for (let i = 0; i < n; i++) {
      const f = i / n, p = A.clone().lerp(B, f); p.y += 3 - Math.sin(Math.PI * f) * c.sag;
      const g = new TorusGeometry(1.7, 0.45, 6, 12); g.scale(1, 1.62, 1); if (i % 2) g.rotateY(Math.PI / 2);
      const yaw = Math.atan2(d.x, d.z), pitch = Math.acos(d.y);
      g.rotateX(pitch); g.rotateY(yaw); b.add(g, 'metal_dark', { at: [p.x, p.y, p.z] });
    }
  }
  const h = L.islands[0], r = rng(21);
  for (let i = 0; i < 15; i++) {
    const a = 0.2 + (i / 15) * 6.1, R = 42 + r() * 30, x = h.pos[0] + Math.cos(a) * R, z = h.pos[2] + Math.sin(a) * R, y = h.pos[1] - 50 - r() * 50, len = i === 4 ? 175 : 35 + r() * 75;
    const V = (f: number, k: number) => new Vector3(x + Math.sin(f * 7 + i) * k + f * Math.cos(a) * 8, y - len * f, z + Math.cos(f * 6 + i) * k + f * (18 + 12 * Math.sin(a)));
    b.tube([V(-0.1, 1), V(0.2, 3), V(0.45, 4), V(0.7, 3), V(1, 2)], 1.5 + r() * 0.9, 6, 'bark', undefined, 0.16);
  }
}

export function falls(b: Builder, L: Layout): void {
  for (const w of L.waterfalls) {
    const pos: number[] = [], n = 14, [x, y, z] = w.top, out = new Vector3(x - 0, 0, z - 0).normalize();
    for (let i = 0; i < n; i++) {
      const f0 = i / n, f1 = (i + 1) / n, o = (f: number) => 1.5 + 9 * Math.sqrt(f), k = (f: number) => w.width / 2 * (1 + f * 0.9);
      const p = (f: number, s: number) => [x + out.x * o(f) - out.z * k(f) * s, y - w.drop * f, z + out.z * o(f) + out.x * k(f) * s];
      pos.push(...p(f0, -1), ...p(f0, 1), ...p(f1, -1), ...p(f0, 1), ...p(f1, 1), ...p(f1, -1));
    }
    const g = new BufferGeometry(); g.setAttribute('position', new Float32BufferAttribute(pos, 3)); g.computeVertexNormals(); b.add(g, 'cloth_patch', {}, '#dff3f0');
  }
}

export function debris(b: Builder, L: Layout): void {
  const { pos, height, tilt } = L.undercity.fallenSpire, t = new Builder();
  towerShape(t, { r: 5.4, h: height * 0.62, roof: height * 0.55, lean: 0 }, [0, 0, 0]);
  const m = t.build(undefined as never, ''); m.geometry.rotateZ((-tilt * Math.PI) / 180); m.geometry.rotateY(0.7); m.geometry.translate(pos[0], pos[1] - 4, pos[2]);
  (m.geometry as BufferGeometry).setAttribute('uv', m.geometry.getAttribute('uv')); b.add(m.geometry, 'stone_ivory');
  const r = rng(3);
  for (let i = 0; i < 90; i++) { // rocks drifting around the islands
    const h = L.islands[Math.floor(r() * 7)], a = r() * 6.28, R = 1.05 + r() * 0.45, s = 0.8 + Math.pow(r(), 3) * 6;
    b.blob(s, 'rock_cliff', { at: [h.pos[0] + Math.cos(a) * h.radius[0] * R, h.pos[1] - 6 - r() * h.depth * 0.7, h.pos[2] + Math.sin(a) * h.radius[1] * R], scale: [1, 1.5, 0.9], rot: [r(), r() * 6, r()] }, undefined, 0.16, i);
  }
}

/** 1.75 m figures, to judge scale. */
export function people(b: Builder, spots: [number, number, number][]): void {
  for (const [x, y, z] of spots) { b.cyl(0.26, 0.2, 1.42, 8, 'cloth_royal', { at: [x, y, z] }, '#ff9b7a'); b.blob(0.16, 'cloth_royal', { at: [x, y + 1.58, z] }, '#ffd9b0', 0); }
}

export function clutter(b: Builder, glow: Builder, L: Layout): void {
  const r = rng(13), u = L.undercity;
  for (const [pts, half, n] of [[u.street.points, u.street.width / 2, 34], [u.alley.points, u.alley.width / 2, 12]] as const) {
    const c = new CatmullRomCurve3(pts.map((p) => new Vector3(p[0], 0, p[1])));
    for (let i = 0; i < n; i++) {
      const f = (i + 0.5) / n, p = c.getPointAt(f), t = c.getTangentAt(f), s = i % 2 ? 1 : -1;
      const x = p.x + t.z * s * (half - 0.7), z = p.z - t.x * s * (half - 0.7), yaw = Math.atan2(-t.z * s, t.x * s);
      if (i % 7 === 1 || i % 7 === 4) { // stalls push up to 2 m into the street, on alternating sides
        const k = half - 1.3, sx = p.x + t.z * s * k, sz = p.z - t.x * s * k;
        b.box(2.6, 0.95, 1.2, 'wood_plank', { at: [sx, 0, sz], rot: [0, yaw, 0] }); b.box(3, 0.1, 2.2, 'cloth_patch', { at: [sx, 2.4, sz], rot: [0.24, yaw, 0] }, ['#C98A5A', '#7E9C93', '#A5667A', '#C9B27C'][i % 4]);
        for (const q of [-1.3, 1.3]) b.box(0.1, 2.5, 0.1, 'wood_beam', { at: [sx + Math.cos(yaw) * q, 0, sz - Math.sin(yaw) * q] });
      }
      if (i % 7 < 3) { // lamp groups with about 10 m of darkness between them
        const y = 2.8 + r() * 0.9, px = p.x + t.z * s * (half - 0.1), pz = p.z - t.x * s * (half - 0.1);
        b.cyl(0.06, 0.05, y + 0.5, 6, 'metal_dark', { at: [px, 0, pz] }); b.tube([new Vector3(px, y + 0.4, pz), new Vector3((px + x) / 2, y + 0.6, (pz + z) / 2), new Vector3(x, y + 0.3, z)], 0.035, 5, 'metal_dark');
        glow.blob(0.19 + r() * 0.05, 'moss', { at: [x, y, z], scale: [1, 1.25, 1] }, r() < 0.85 ? AMBER : r() < 0.6 ? GREEN : MAGENTA, 0);
      }
      if (i % 4 === 0 && f < 0.8) { // washing lines and rope bridges between the rows
        const y = i % 8 ? 4.4 + r() * 1.2 : 9.5 + r() * 2, a = new Vector3(p.x + t.z * (half + 1), y, p.z - t.x * (half + 1)), d = new Vector3(p.x - t.z * (half + 1), y + (r() - 0.5) * 2, p.z + t.x * (half + 1)), m = a.clone().lerp(d, 0.5); m.y -= 0.8;
        b.tube([a, m, d], i % 8 ? 0.04 : 0.16, 4, 'rope');
        for (const k of [0.6, 1.3, 4.7, 5.4]) { const q = a.clone().lerp(d, k / 6); b.box(0.7, 1 + r() * 0.5, 0.05, 'cloth_patch', { at: [q.x, y - 2.1, q.z], rot: [0, yaw + 1.57, 0] }, ['#C98A5A', '#7E9C93', '#A5667A', '#C9B27C', '#5F6F95'][Math.floor(r() * 5)]); }
      }
    }
  }
}
