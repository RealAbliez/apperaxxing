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
    || Math.hypot(x - u.fallenSpire.pos[0], z - u.fallenSpire.pos[2]) < 8 || distPath(x, z, u.alley.points) < 10.5;
  // rows facing the main street and the alley
  for (const [pts, half, minF, maxF] of [[u.street.points, u.street.width / 2, 2, 4]] as const) {
    const c = new CatmullRomCurve3(pts.map((p) => new Vector3(p[0], 0, p[1]))), len = c.getLength();
    for (const side of [-1, 1]) for (let s = 2.4; s < len - 2; ) {
      const w = 4 + r() * 2.6, p = c.getPointAt(Math.min(1, (s + w / 2) / len)), t = c.getTangentAt(Math.min(1, (s + w / 2) / len)), d = 4.4 + r() * 1.6;
      const o = half + d / 2 + 0.35 + r() * 0.5, x = p.x + t.z * o * side, z = p.z - t.x * o * side;
      const open = side > 0 ? z > 133 && z < 152 : z > 134 && z < 157, cap = side > 0 ? (z >= 152 && z < 158.5 ? 2 : 9) : z < 122 ? 2 : z <= 134 ? 1 : 9; // low where a roof would hide the hand
      const floors = minF + Math.floor(r() * (maxF - minF + (s > len * 0.68 ? 0 : 1))) - (s > len * 0.84 ? 1 : 0), seed = Math.floor(r() * 1e6);
      if (r() > 0.07 && !open) shack(b, glow, x, z, Math.atan2(-t.z * side, t.x * side), w, d, Math.min(floors, cap), seed, 0);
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
  const { halfSpan, height, pier } = L.undercity.arch, S0 = halfSpan;
  for (const a of L.undercity.naveArches) {
    const S = a.halfSpan ?? halfSpan, H = a.height ?? height, thin = S / halfSpan;
    for (const side of [-1, 1]) {
      const full = a.broken === 'none' || a.broken === 'top' || (a.broken === 'left') !== (side < 0);
      const h = full ? H * 0.52 : H * 0.34, x = a.x + side * S;
      b.box(pier * 1.5, 1.6, pier * 1.5, 'stone_ruin', { at: [x, -0.2, a.z] }); b.box(pier, h, pier, 'stone_ruin', { at: [x, 0, a.z], rot: [0, 0.02 * side, 0] }, undefined, 0.88);
      if (!full) continue;
      b.box(pier * 1.25, 1.2, pier * 1.25, 'stone_ruin', { at: [x, h - 0.6, a.z] });
      const pts: Vector3[] = [], reach = a.broken === 'top' ? 0.7 : 1.0;
      for (let i = 0; i <= 8; i++) { const f = (i / 8) * reach, ang = f * 1.2; pts.push(new Vector3(a.x + side * (S - (1 - Math.cos(ang)) * S * 1.57), h + Math.sin(ang) * (H - h) / Math.sin(1.2), a.z)); }
      b.tube(pts, 0.75 + 0.6 * thin, 6, 'stone_ruin');
    }
  }
  // longitudinal ruin walls behind the rows
  const r = rng(5);
  for (let z = 116; z < 220; z += 9.5) for (const s of [-1, 1]) if (r() < 0.75) b.box(2.2, 7 + r() * 11, 7.6, 'stone_ruin', { at: [s * (S0 + 9 + r() * 3), -0.5, z], rot: [0, (r() - 0.5) * 0.2, (r() - 0.5) * 0.05] }, undefined, 0.8);
}

/** The Bearer: a colossal stone right hand, palm towards the street, reaching for the island. Written in metres for a height of 42. */
export function bearer(b: Builder, glow: Builder, L: Layout): void {
  const { pos: [x, y, z], height, yaw, palm: [W, T], thumbReach } = L.undercity.bearer, s = height / 42, A = (yaw * Math.PI) / 180, ca = Math.cos(A), sa = Math.sin(A);
  const V = (a: number, c: number, d: number) => new Vector3(x + (a * ca + d * sa) * s, y + c * s, z + (d * ca - a * sa) * s);
  const lump = (a: number, c: number, d: number, sx: number, sy: number, sz: number, tilt = 0) => { const p = V(a, c, d); b.blob(1, 'bone_plaster', { at: [p.x, p.y, p.z], scale: [sx * s, sy * s, sz * s], rot: [0, A, tilt] }, undefined, 0.02, 3); };
  b.tube([V(0.8, -4, -1.2), V(0.4, 4, -0.8), V(0, 11, -0.2)], 4.2 * s, 14, 'bone_plaster', undefined, 1.05);
  lump(0, 17, 0, W / 2, 8.6, T / 2); lump(-0.3, 21.6, -0.1, W / 2 - 0.2, 3.6, T / 2 - 0.5); lump(3.9, 13.4, 1.5, 3.2, 5.6, 2.9, 0.35); lump(-3.8, 13, 1.2, 2.9, 5.6, 2.5, -0.12);
  const finger = (pts: [number, number, number][], r: number, end = 0.7) => { b.tube(pts.map((p) => V(...p)), r * s, 10, 'bone_plaster', undefined, end); pts.slice(1, -1).forEach((p) => { const q = V(...p); b.blob(r * s * 1.1, 'bone_plaster', { at: [q.x, q.y, q.z] }, undefined, 0.05, p[0]); }); };
  finger([[-5.1, 21, 0], [-7.4, 28, -0.2], [-8.2, 32.6, 1.2], [-7.6, 36, 3.6]], 1.6);
  finger([[-1.8, 23, -0.4], [-2.6, 31.5, -1.2], [-2.8, 37.4, 0.4], [-2.3, 41.6, 3.2]], 1.85);
  finger([[1.7, 23, -0.5], [2.2, 32, -1.5], [2.7, 38, -0.4], [2.9, 42, 1.8]], 1.9);
  finger([[5, 22, -0.2], [6.9, 29, -0.9], [7.4, 31.6, -0.7]], 1.75, 0.95); // broken off
  finger([[4.2, 12.6, 1.6], [8.6, 17.4, 3.4], [thumbReach - 0.4, 22.6, 4.0], [thumbReach, 26.4, 3.4]], 2.0);
  b.tube([V(13, 1.4, 16), V(18, 1.9, 19), V(21.5, 1.2, 23)], 1.7 * s, 9, 'bone_plaster', undefined, 0.7); // the fallen finger
  const g = V(0.2, 25.4, 2.4); glow.blob(2.2 * s, 'moss', { at: [g.x, g.y, g.z], scale: [1.3, 0.5, 1] }, GREEN, 0.12, 4);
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
    const a = 0.2 + (i / 15) * 6.1, f0 = 0.2 + r() * 0.3, k0 = 0.8 * (f0 < 0.24 ? 0.68 : f0 < 0.38 ? 0.55 : 0.36), y = h.pos[1] - f0 * h.depth, x = h.pos[0] + Math.cos(a) * h.radius[0] * k0, z = h.pos[2] + Math.sin(a) * h.radius[1] * k0, len = i === 4 ? 175 : 35 + r() * 75;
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
  for (const [pts, half, n] of [[u.street.points, u.street.width / 2, 34]] as const) {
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
      if (i % 4 === 0 && f < 0.8 && (p.z > 158 || p.z < 128)) { // washing lines and rope bridges between the rows
        const y = i % 8 ? 4.4 + r() * 1.2 : 9.5 + r() * 2, a = new Vector3(p.x + t.z * (half + 1), y, p.z - t.x * (half + 1)), d = new Vector3(p.x - t.z * (half + 1), y + (r() - 0.5) * 2, p.z + t.x * (half + 1)), m = a.clone().lerp(d, 0.5); m.y -= 0.8;
        b.tube([a, m, d], i % 8 ? 0.04 : 0.16, 4, 'rope');
        for (const k of [0.6, 1.3, 4.7, 5.4]) { const q = a.clone().lerp(d, k / 6); b.box(0.7, 1 + r() * 0.5, 0.05, 'cloth_patch', { at: [q.x, y - 2.1, q.z], rot: [0, yaw + 1.57, 0] }, ['#C98A5A', '#7E9C93', '#A5667A', '#C9B27C', '#5F6F95'][Math.floor(r() * 5)]); }
      }
    }
  }
}

/** Tallow Row by hand: one plot per house, so the two alley cameras can be composed before anything is modelled. */
export function tallowRow(b: Builder, glow: Builder, L: Layout): void {
  const c = new CatmullRomCurve3(L.undercity.alley.points.map((p) => new Vector3(p[0], 0, p[1]))), N = 200;
  const at = (z: number) => { let k = 0, m = 1e9; for (let i = 0; i <= N; i++) { const d = Math.abs(c.getPointAt(i / N).z - z); if (d < m) { m = d; k = i / N; } } return { p: c.getPointAt(k), t: c.getTangentAt(k) }; };
  /** side: 1 west, -1 east. out: metres from the centre line to the front. */
  const spot = (side: number, z: number, out: number) => { const { p, t } = at(z); return { x: p.x + t.z * out * side, z: p.z - t.x * out * side, yaw: Math.atan2(-t.z * side, t.x * side) }; };
  const r = rng(31), skins = ['wood_plank', 'metal_rust', 'plaster_grime', 'wood_plank', 'metal_rust'] as const;
  const house = (side: number, z0: number, z1: number, floors: number[], o: { set?: number; turn?: number; over?: number; depth?: number; lean?: number; win?: string[] } = {}): void => {
    const w = z0 - z1, d = o.depth ?? 5, s = spot(side, (z0 + z1) / 2, 2.1 + (o.set ?? 0) + d / 2), yaw = s.yaw + (o.turn ?? 0), cs = Math.cos(yaw), sn = Math.sin(yaw); let y = 0, push = 0;
    floors.forEach((h, i) => {
      const x = s.x + sn * push, z = s.z + cs * push, W = w * (0.98 + r() * 0.05);
      b.box(W, h, d, skins[Math.floor(r() * 5)], { at: [x, y, z], rot: [0, yaw, (o.lean ?? 0) * 0.5] }, undefined, 1.02); b.box(W + 0.3, 0.24, d + 0.3, 'wood_beam', { at: [x, y + h - 0.12, z], rot: [0, yaw, 0] });
      if (o.win?.[i]) for (const q of i % 2 ? [-0.22, 0.24] : [0.1]) glow.box(1.0, 1.1, 0.1, 'moss', { at: [x + cs * q * W + sn * (d / 2 + 0.06), y + 1.0, z - sn * q * W + cs * (d / 2 + 0.06)], rot: [0, yaw, 0] }, o.win[i]);
      y += h; push += (o.over ?? 0.4) * (0.7 + r() * 0.6);
    });
    b.add(gable(w * 1.12, 1.4 + r() * 1.6, d * 1.2, r() < 0.5), r() < 0.5 ? 'metal_rust' : 'shingle_scrap', { at: [s.x + sn * push * 0.8, y - 0.05, s.z + cs * push * 0.8], rot: [0.05, yaw, (r() - 0.5) * 0.14] });
  };
  const A = AMBER, X = '';
  house(1, 192, 183.4, [3, 2.7], { set: 1.0, win: [X, A] }); house(1, 171.6, 163.4, [3, 2.7, 2.7], { win: [X, A, X] }); house(1, 162.6, 154, [2.9, 2.7, 2.6, 2.6], { over: 0.5, win: [X, A, X, A] }); house(1, 148.6, 142.4, [2.7], { set: 0.5, win: [A] }); house(1, 141, 133, [2.4], { set: 0.8 }); house(1, 132, 124, [2.6], { set: 1 });
  house(-1, 192, 183.4, [3, 2.8], { set: 1.0, win: [X, X] }); house(-1, 181.4, 172.8, [3.1, 2.7], { set: 2.2, win: [A, X] }); house(-1, 171.6, 163.8, [3, 2.8, 2.6], { win: [X, X, A] }); house(-1, 163, 154.8, [2.9, 2.8, 2.7, 2.6], { over: 0.5, win: [X, X, MAGENTA, A] });
  house(-1, 138.5, 130.5, [3, 2.4], { set: 0.9 }); house(-1, 129.5, 122, [2.8], { set: 0.9, win: [A] });
  // the stone face with a door in its mouth and a shack for a hat
  const f = spot(1, 176.4, 4.7), F = (a: number, y: number, d: number): [number, number, number] => [f.x + Math.cos(f.yaw) * a + Math.sin(f.yaw) * d, y, f.z - Math.sin(f.yaw) * a + Math.cos(f.yaw) * d];
  b.blob(3.6, 'bone_plaster', { at: F(0, 2.9, 0), scale: [0.94, 1.12, 0.92], rot: [-0.2, f.yaw, 0] }, undefined, 0.03, 3); b.box(0.9, 2.3, 1.2, 'bone_plaster', { at: F(0, 2.7, 2.9), rot: [-0.3, f.yaw, 0] }, undefined, 0.6);
  for (const q of [-1.35, 1.35]) b.box(1.7, 0.5, 0.6, 'bone_plaster', { at: F(q, 4.6, 2.75), rot: [-0.3, f.yaw, q * 0.08] }); glow.box(1.3, 1.9, 0.3, 'moss', { at: F(0, 0.15, 3.05), rot: [0, f.yaw, 0] }, A);
  b.box(4.6, 2.4, 3.4, 'wood_plank', { at: F(0.2, 6.2, -0.4), rot: [0, f.yaw + 0.12, 0.06] }); b.add(gable(5.6, 1.6, 4.2), 'shingle_scrap', { at: F(0.1, 8.5, -0.4), rot: [0, f.yaw + 0.12, 0.05] }); glow.box(0.8, 0.8, 0.1, 'moss', { at: F(0.8, 7, 1.4), rot: [0, f.yaw + 0.12, 0] }, A);
  // market stall
  const m = spot(-1, 177, 2.6); b.box(4.4, 0.95, 1.3, 'wood_plank', { at: [m.x, 0, m.z], rot: [0, m.yaw, 0] }); b.box(5, 0.12, 2.8, 'cloth_patch', { at: [m.x + 0.3, 2.7, m.z], rot: [0.26, m.yaw, 0.03] }, '#A5667A'); for (const q of [-2.1, 2.1]) b.box(0.12, 2.8, 0.12, 'wood_beam', { at: [m.x + Math.cos(m.yaw) * q + Math.sin(m.yaw) * 0.8, 0, m.z - Math.sin(m.yaw) * q + Math.cos(m.yaw) * 0.8] });
  glow.blob(0.2, 'moss', { at: [m.x - 0.3, 2.35, m.z] }, A, 0);
  // the broken arch
  const { p } = at(151.4); for (const q of [-1, 1]) { b.box(3, q < 0 ? 7.4 : 5.6, 3, 'stone_ruin', { at: [p.x + q * 4.3, -0.3, 151.4] }, undefined, 0.9); }
  b.tube([new Vector3(p.x - 4.3, 6.6, 151.4), new Vector3(p.x - 3.7, 9.6, 151.4), new Vector3(p.x - 1.9, 12, 151.4), new Vector3(p.x + 0.4, 13.2, 151.4)], 1.05, 7, 'stone_ruin'); b.tube([new Vector3(p.x + 4.3, 5, 151.4), new Vector3(p.x + 3.9, 7.6, 151.4), new Vector3(p.x + 3.2, 9.2, 151.4)], 1.0, 7, 'stone_ruin');
  b.tube([new Vector3(p.x - 4, 7.2, 153), new Vector3(p.x, 6.4, 153), new Vector3(p.x + 4, 7, 153)], 0.32, 5, 'rope'); for (let i = 0; i < 5; i++) b.box(0.8, 1.2, 0.05, 'cloth_patch', { at: [p.x - 2.6 + i * 1.2, 4.6 + (i % 2) * 0.2, 157.5 - i * 0.2] }, ['#C98A5A', '#7E9C93', '#A5667A', '#C9B27C', '#5F6F95'][i]);
  // alchemy shop: closes the straight part of the alley, round green window, sign, copper still, chimney
  const e = { x: 36.4, z: 143.6 }, ey = -0.3, E = (a: number, y: number, d: number): [number, number, number] => [e.x + Math.cos(ey) * a + Math.sin(ey) * d, y, e.z - Math.sin(ey) * a + Math.cos(ey) * d];
  b.box(8, 4.4, 6, 'plaster_grime', { at: E(0, 0, 0), rot: [0, ey, 0] }, undefined, 1.02); b.box(8.6, 0.26, 6.6, 'wood_beam', { at: E(0, 4.3, 0), rot: [0, ey, 0] }); b.box(6.4, 3, 5.4, 'wood_plank', { at: E(0.5, 4.5, 0.4), rot: [0, ey, 0.04] }); b.add(gable(7.6, 2.6, 6.4), 'metal_rust', { at: E(0.4, 7.4, 0.4), rot: [0, ey, 0.05] });
  glow.cyl(1.35, 1.35, 0.14, 20, 'moss', { at: E(-0.9, 2.5, 3.1), rot: [Math.PI / 2, ey, 0] }, GREEN); glow.box(0.5, 1.1, 0.12, 'moss', { at: E(-3.6, 3.7, 3.7), rot: [0, ey, 0] }, GREEN); b.blob(1.0, 'copper_green', { at: E(2.3, 5.7, 3.6), scale: [1, 1.2, 1] }, undefined, 0); b.box(2.6, 0.2, 1.8, 'wood_beam', { at: E(2.3, 4.4, 3.8), rot: [0, ey, 0] }); b.cyl(0.55, 0.42, 6.4, 9, 'brick_soot', { at: E(3.0, 7, -1.2), rot: [0, 0, 0.09] });
  b.box(1.1, 2.1, 0.14, 'wood_plank', { at: E(1.6, 0, 3.05), rot: [0, ey, 0] }, '#6f9a94');
}
