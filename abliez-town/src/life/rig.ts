/** Skeleton, poses and gait. Figure space: feet at y = 0, facing +Z, the figure's LEFT is +X. All pure functions. */
import type { V3 } from '../core/types';
import { v3 } from '../core/kit';
import { clamp, lerp, noise1, smoothstep } from '../core/rng';
export const D2R = Math.PI / 180;
/** 3x4 rigid matrix, row major: r00 r01 r02 tx ... */
export type M = Float64Array;
export const BONES = ['pelvis', 'waist', 'chest', 'neck', 'head', 'uaL', 'faL', 'haL', 'uaR', 'faR', 'haR', 'thL', 'shL', 'ftL', 'toeL', 'thR', 'shR', 'ftR', 'toeR'] as const;
export type Bone = typeof BONES[number]; export const B = Object.fromEntries(BONES.map((b, i) => [b, i])) as Record<Bone, number>;
export interface Joints { pelvis: V3; waist: V3; chest: V3; neck: V3; head: V3; top: V3; shL: V3; elL: V3; wrL: V3; haL: V3; shR: V3; elR: V3; wrR: V3; haR: V3; hipL: V3; knL: V3; anL: V3; ballL: V3; toeL: V3; heelL: V3; hipR: V3; knR: V3; anR: V3; ballR: V3; toeR: V3; heelR: V3 }
export interface ArmFK { flex: number; abd: number; twist: number; elbow: number; wrist?: number }
export interface Build { H: number; shoulder: number; girth: number; hip: number }
const rotE = (yaw: number, pitch: number, roll: number): number[] => { // Y * X * Z, pitch > 0 bends forward (+Z)
  const a = Math.cos(yaw), b = Math.sin(yaw), c = Math.cos(pitch), d = Math.sin(pitch), e = Math.cos(roll), f = Math.sin(roll);
  return [a * e + b * d * f, -a * f + b * d * e, b * c, c * f, c * e, -d, -b * e + a * d * f, b * f + a * d * e, a * c];
};
export const mul3 = (a: number[], b: number[]) => { const r = new Array(9); for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) r[i * 3 + j] = a[i * 3] * b[j] + a[i * 3 + 1] * b[3 + j] + a[i * 3 + 2] * b[6 + j]; return r as number[]; };
export const app3 = (r: number[], v: V3): V3 => [r[0] * v[0] + r[1] * v[1] + r[2] * v[2], r[3] * v[0] + r[4] * v[1] + r[5] * v[2], r[6] * v[0] + r[7] * v[1] + r[8] * v[2]];
export const T3 = (a: number[]) => [a[0], a[3], a[6], a[1], a[4], a[7], a[2], a[5], a[8]];
/** rotation about posed joint p for a bone whose bind joint is q */
export const bone = (r: number[], p: V3, q: V3): M => { const s = app3(r, q); return Float64Array.of(r[0], r[1], r[2], p[0] - s[0], r[3], r[4], r[5], p[1] - s[1], r[6], r[7], r[8], p[2] - s[2]); };
export const xf = (m: M, v: V3): V3 => [m[0] * v[0] + m[1] * v[1] + m[2] * v[2] + m[3], m[4] * v[0] + m[5] * v[1] + m[6] * v[2] + m[7], m[8] * v[0] + m[9] * v[1] + m[10] * v[2] + m[11]];
export const rotOf = (m: M) => [m[0], m[1], m[2], m[4], m[5], m[6], m[8], m[9], m[10]];
/** orthonormal frame (columns: hinge, dir, side) from limb direction and pole */
const frame = (d: V3, pole: V3): number[] => { const h = v3.norm(v3.cross(pole, d)), s = v3.cross(h, d); return [h[0], d[0], s[0], h[1], d[1], s[1], h[2], d[2], s[2]]; };
/** arm chain from FK angles in the chest frame. side +1 = left */
export function armFK(side: number, a: ArmFK, l1: number, l2: number, l3: number) {
  const cf = Math.cos(a.flex), sf = Math.sin(a.flex), ca = Math.cos(a.abd), sa = Math.sin(a.abd), d: V3 = [side * sa, -ca * cf, ca * sf], f0: V3 = [0, sf, cf], med: V3 = v3.norm([-side * ca, -sa * cf, sa * sf]);
  const f: V3 = v3.norm(v3.add(v3.mul(f0, Math.cos(a.twist)), v3.mul(med, Math.sin(a.twist)))), e = v3.norm(v3.add(v3.mul(d, Math.cos(a.elbow)), v3.mul(f, Math.sin(a.elbow)))), w = a.wrist ?? 0.12, g = v3.norm(v3.sub(v3.mul(f, Math.cos(a.elbow)), v3.mul(d, Math.sin(a.elbow)))), h = v3.norm(v3.add(v3.mul(e, Math.cos(w)), v3.mul(g, Math.sin(w))));
  const el = v3.mul(d, l1), wr = v3.add(el, v3.mul(e, l2)); return { d, e, h, pole: v3.mul(f, -1), /** axis of the elbow hinge, and the little-finger side of the hand: both stay put however far the arm is bent */ hinge: v3.norm(v3.cross(f, d)), back: v3.norm(v3.sub(v3.mul(e, Math.sin(w)), v3.mul(g, Math.cos(w)))), el, wr, ha: v3.add(wr, v3.mul(h, l3)) };
}
export const ARM_REST: ArmFK = { flex: 4 * D2R, abd: 26 * D2R, twist: 0.25, elbow: 12 * D2R };
/** bind joints. Arms may be bound in any FK pose so cloth is modelled near where it will be used */
export function bindJoints(b: Build, armL: ArmFK = ARM_REST, armR: ArmFK = ARM_REST): Joints & { H_: number; l: { ua: number; fa: number; ha: number; th: number; sh: number }; arm: { L: ReturnType<typeof armFK>; R: ReturnType<typeof armFK> } } {
  const k = b.H / 1.72, s = (p: V3): V3 => [p[0] * k, p[1] * k, p[2] * k], l = { ua: 0.285 * k, fa: 0.25 * k, ha: 0.09 * k, th: 0, sh: 0 };
  const sh = (sd: number): V3 => s([sd * 0.172 * b.shoulder, 1.405, -0.022]), leg = (sd: number) => ({ hip: s([sd * 0.088 * b.hip, 0.895, -0.005]), kn: s([sd * 0.092 * b.hip, 0.49, 0.012]), an: s([sd * 0.094 * b.hip, 0.088, -0.022]), ball: s([sd * 0.100 * b.hip, 0.022, 0.108]), toe: s([sd * 0.102 * b.hip, 0.02, 0.185]), heel: s([sd * 0.092 * b.hip, 0, -0.072]) });
  const L = leg(1), R = leg(-1), aL = armFK(1, armL, l.ua, l.fa, l.ha), aR = armFK(-1, armR, l.ua, l.fa, l.ha), SL = sh(1), SR = sh(-1); l.th = v3.len(v3.sub(L.kn, L.hip)); l.sh = v3.len(v3.sub(L.an, L.kn));
  return { H_: b.H, l, arm: { L: aL, R: aR }, pelvis: s([0, 0.93, 0]), waist: s([0, 1.05, 0]), chest: s([0, 1.22, -0.01]), neck: s([0, 1.455, -0.02]), head: s([0, 1.555, -0.004]), top: s([0, 1.72, 0.01]), shL: SL, elL: v3.add(SL, aL.el), wrL: v3.add(SL, aL.wr), haL: v3.add(SL, aL.ha), shR: SR, elR: v3.add(SR, aR.el), wrR: v3.add(SR, aR.wr), haR: v3.add(SR, aR.ha),
    hipL: L.hip, knL: L.kn, anL: L.an, ballL: L.ball, toeL: L.toe, heelL: L.heel, hipR: R.hip, knR: R.kn, anR: R.an, ballR: R.ball, toeR: R.toe, heelR: R.heel };
}
export type Bind = ReturnType<typeof bindJoints>;
type E3 = [yaw: number, pitch: number, roll: number];
export interface FootPose { ankle: V3; pitch: number; yaw: number; toe: number }
/** hand target in chest-bind space (moves with the chest) or, with world = true, in figure space */
export interface ArmIK { hand: V3; pole: V3; world?: boolean; grip?: E3; wrist?: number; /** where the fingers point and where the little finger lies: a fist holds a rod along `edge` (thumb on the far side of it) */ dir?: V3; edge?: V3 }
export interface Pose { pelvis: V3; pelvisR: E3; waist: E3; chest: E3; neck: E3; head: E3; footL: FootPose; footR: FootPose; armL: ArmFK | ArmIK; armR: ArmFK | ArmIK; kneeOut?: number;
  /** skirt dynamics: offsets at the hem and lagging twist, given the depth 0..1 down the skirt */
  cloth?: (s: number) => [number, number, number];
  /** a round seat under the coat: the hem breaks over its edge and hangs outside it */
  stool?: { p: V3; r: number } }
export interface Solved { m: M[]; j: Joints }
const isIK = (a: ArmFK | ArmIK): a is ArmIK => 'hand' in a;
export function ik(S: V3, W: V3, l1: number, l2: number, pole: V3): V3 { const d = v3.sub(W, S), L = clamp(v3.len(d), Math.abs(l1 - l2) + 1e-3, l1 + l2 - 1e-4), u = v3.norm(d), a = (l1 * l1 - l2 * l2 + L * L) / (2 * L), h = Math.sqrt(Math.max(0, l1 * l1 - a * a)), p = v3.norm(v3.sub(pole, v3.mul(u, v3.dot(pole, u)))); return v3.add(S, v3.add(v3.mul(u, a), v3.mul(p, h))); }
export function solve(b: Bind, p: Pose): Solved {
  const m: M[] = new Array(19), R0 = rotE(...p.pelvisR), R1 = mul3(R0, rotE(...p.waist)), R2 = mul3(R1, rotE(...p.chest)), R3 = mul3(R2, rotE(...p.neck)), R4 = mul3(R3, rotE(...p.head));
  m[B.pelvis] = bone(R0, p.pelvis, b.pelvis); const wa = xf(m[0], b.waist); m[1] = bone(R1, wa, b.waist); const ch = xf(m[1], b.chest); m[2] = bone(R2, ch, b.chest); const ne = xf(m[2], b.neck); m[3] = bone(R3, ne, b.neck); const he = xf(m[3], b.head); m[4] = bone(R4, he, b.head);
  const j = { ...b, pelvis: p.pelvis, waist: wa, chest: ch, neck: ne, head: he, top: xf(m[4], b.top) } as Joints;
  const arm = (sd: number, a: ArmFK | ArmIK, S0: V3, ba: Bind['arm']['L'], i: number, el0: V3, wr0: V3) => {
    const S = xf(m[2], S0); let E: V3, W: V3, d: V3, e: V3, hinge: V3, h: V3, RH: number[] | null = null;
    if (isIK(a)) { W = a.world ? a.hand : xf(m[2], a.hand); const pw = a.world ? a.pole : app3(R2, a.pole); E = ik(S, W, b.l.ua, b.l.fa, pw); d = v3.norm(v3.sub(E, S)); e = v3.norm(v3.sub(W, E)); W = v3.add(E, v3.mul(e, b.l.fa)); h = e; if (a.dir) { const D = v3.norm(a.world ? a.dir : app3(R2, a.dir)), G0 = a.world ? a.edge! : app3(R2, a.edge!), G = v3.norm(v3.sub(G0, v3.mul(D, v3.dot(G0, D)))), g0 = ba.back; RH = mul3(frame(D, G), T3(frame(ba.h, g0))); } else if (a.grip) RH = mul3(a.world ? [1, 0, 0, 0, 1, 0, 0, 0, 1] : R2, rotE(...a.grip)); const pd = v3.norm(v3.sub(pw, v3.mul(d, v3.dot(pw, d)))); hinge = v3.cross(d, pd); m[i] = bone(mul3(frame(d, pd), T3(frame(ba.d, ba.pole))), S, S0); }
    else { const f = armFK(sd, a, b.l.ua, b.l.fa, b.l.ha); d = app3(R2, f.d); e = app3(R2, f.e); const pole = app3(R2, f.pole); hinge = app3(R2, f.hinge); h = app3(R2, f.h); E = v3.add(S, v3.mul(d, b.l.ua)); W = v3.add(E, v3.mul(e, b.l.fa)); m[i] = bone(mul3(frame(d, pole), T3(frame(ba.d, ba.pole))), S, S0); }
    m[i + 1] = bone(mul3(frame(e, hinge), T3(frame(ba.e, ba.hinge))), E, el0); m[i + 2] = bone(RH ?? mul3(frame(h, hinge), T3(frame(ba.h, ba.hinge))), W, wr0); return [S, E, W, xf(m[i + 2], v3.add(wr0, v3.mul(ba.h, b.l.ha)))] as V3[];
  };
  [j.shL, j.elL, j.wrL, j.haL] = arm(1, p.armL, b.shL, b.arm.L, B.uaL, b.elL, b.wrL); [j.shR, j.elR, j.wrR, j.haR] = arm(-1, p.armR, b.shR, b.arm.R, B.uaR, b.elR, b.wrR);
  const leg = (sd: number, f: FootPose, hip0: V3, kn0: V3, an0: V3, ball0: V3, i: number) => {
    const S = xf(m[0], hip0), fw: V3 = [Math.sin(f.yaw + sd * (p.kneeOut ?? 0.04)), 0.12, Math.cos(f.yaw + sd * (p.kneeOut ?? 0.04))], K = ik(S, f.ankle, b.l.th, b.l.sh, fw), d = v3.norm(v3.sub(K, S)), e = v3.norm(v3.sub(f.ankle, K)), d0 = v3.norm(v3.sub(kn0, hip0)), e0 = v3.norm(v3.sub(an0, kn0)), F0: V3 = [sd * 0.05, 0, 1], N = (q: V3, u: V3) => v3.norm(v3.sub(q, v3.mul(u, v3.dot(q, u))));
    m[i] = bone(mul3(frame(d, N(fw, d)), T3(frame(d0, N(F0, d0)))), S, hip0); m[i + 1] = bone(mul3(frame(e, N(fw, e)), T3(frame(e0, N(F0, e0)))), K, kn0);
    const RF = rotE(f.yaw, -f.pitch, 0); m[i + 2] = bone(RF, f.ankle, an0); const bl = xf(m[i + 2], ball0); m[i + 3] = bone(mul3(RF, rotE(0, -f.toe, 0)), bl, ball0); return [S, K, f.ankle, bl] as V3[];
  };
  [j.hipL, j.knL, j.anL, j.ballL] = leg(1, p.footL, b.hipL, b.knL, b.anL, b.ballL, B.thL); [j.hipR, j.knR, j.anR, j.ballR] = leg(-1, p.footR, b.hipR, b.knR, b.anR, b.ballR, B.thR);
  return { m, j };
}
// ---------------------------------------------------------------- gait
export interface GaitOpt { speed: number; /** one step, m */ step: number; phase?: number; duty?: number; width?: number; toeOut?: number; lean?: number; hunch?: number; sway?: number; bob?: number; swing?: number; asym?: number; headDown?: number; seed?: number; armL?: ArmFK | ArmIK | ((t: number, c: number) => ArmFK | ArmIK); armR?: ArmFK | ArmIK | ((t: number, c: number) => ArmFK | ArmIK); start?: number }
/** walking along +Z. Returns the pose whose root is at z = start + speed*t. Planted feet do not move */
export function walk(b: Bind, o: GaitOpt, t: number): Pose {
  const k = b.H_ / 1.72, L = o.step, st = 2 * L, duty = o.duty ?? 0.64, dist = o.speed * t, cyc = dist / st + (o.phase ?? 0), root = (o.start ?? 0) + dist, w = (o.width ?? 0.085) * k, TAU = 6.283185307, as = o.asym ?? 0.02;
  const reach = 0.53 * L; // heel strikes this far in front of the pelvis
  const foot = (off: number, sd: number, hipX: number): FootPose => {
    const c0 = cyc + off + (sd > 0 ? as * 0.5 : 0), n = Math.floor(c0), c = c0 - n, base = (o.start ?? 0) + (n - off - (sd > 0 ? as * 0.5 : 0) - (o.phase ?? 0)) * st, plant = base + reach, yaw = sd * (o.toeOut ?? 7 * D2R), x = sd * w + hipX * 0;
    const an: V3 = [0, 0.088 * k, 0], ball: V3 = [0, 0.0, 0.13 * k], heel: V3 = [0, 0, -0.05 * k]; // relative to the point under the ankle
    const pivot = (P: V3, pitch: number): V3 => { const dy = an[1] - P[1], dz = an[2] - P[2], ca = Math.cos(pitch), sa = Math.sin(pitch); return [0, P[1] + dy * ca + dz * sa, P[2] + dz * ca - dy * sa]; };
    const stance = (c: number): { a: V3; pitch: number; toe: number } => {
      const hs = 17 * D2R * (1 - smoothstep(0, 0.085, c)); if (hs > 0.001) return { a: pivot(heel, hs), pitch: hs, toe: 0 };
      const ho = -52 * D2R * smoothstep(0.36, duty + 0.05, c) ** 1.25; return { a: pivot(ball, ho), pitch: ho, toe: Math.min(-ho, 45 * D2R) * smoothstep(0.36, 0.5, c) };
    };
    let a: V3, pitch: number, toe: number, z: number;
    if (c < duty) { const s = stance(c); a = s.a; pitch = s.pitch; toe = s.toe; z = plant; }
    else { const u = (c - duty) / (1 - duty), A = stance(duty), Z = stance(0), e = u * u * (3 - 2 * u), e2 = lerp(u, e, 0.75); a = v3.lerp(A.a, Z.a, e2); z = plant + st * e2; pitch = lerp(A.pitch, Z.pitch, smoothstep(0.05, 0.85, u)) + 0.10 * Math.sin(Math.PI * smoothstep(0.35, 1, u)); toe = A.toe * (1 - smoothstep(0, 0.4, u)); a[1] += 0.035 * k * Math.sin(Math.PI * u) ** 1.2 * (1 - 0.35 * u); }
    const cy = Math.cos(yaw), sy = Math.sin(yaw); return { ankle: [x + sy * a[2] + (c >= duty ? -sd * 0.012 * Math.sin(Math.PI * (c - duty) / (1 - duty)) : 0), a[1], z + a[2] * cy], pitch, yaw, toe };
  };
  // left foot strikes at cyc = 0, right at 0.5
  const sd = o.seed ?? 1, wob = (noise1(t * 0.9, sd) - 0.5), wob2 = (noise1(t * 0.7, sd + 7) - 0.5), ph = TAU * cyc, mid = duty / 2, sway = (o.sway ?? 0.02) * k, bob = (o.bob ?? 0.016) * k;
  const pel: V3 = [sway * Math.cos(ph - TAU * mid) + wob * 0.012, 0.918 * k - 0.043 * k * (L / 0.55 / k) ** 2 * 0.3 + bob * Math.cos(2 * (ph - TAU * mid)), root + 0.012 * Math.sin(2 * ph)];
  const yaw = 5.5 * D2R * Math.cos(ph), roll = 3.2 * D2R * Math.cos(ph - TAU * (mid - 0.09)), lean = o.lean ?? 3 * D2R, hu = o.hunch ?? 4 * D2R, sw = o.swing ?? 1;
  const arm = (g: GaitOpt['armL'], side: number): ArmFK | ArmIK => typeof g === 'function' ? g(t, cyc) : g ?? { flex: (2 + 13 * sw * Math.cos(ph - 0.25 + (side > 0 ? Math.PI : 0))) * D2R, abd: (7 + 1.5 * Math.sin(ph)) * D2R, twist: 0.35, elbow: (16 + 8 * sw * Math.cos(ph - 0.7 + (side > 0 ? Math.PI : 0))) * D2R };
  return { pelvis: pel, pelvisR: [-yaw, lean * 0.5, roll], waist: [yaw * 0.9, lean * 0.3 + hu * 0.3, -roll * 0.8], chest: [yaw * 0.95 + wob2 * 0.05, hu + 0.006 * Math.cos(2 * ph + 0.6), -roll * 0.55], neck: [-yaw * 0.4, -hu * 0.35, 0], head: [-yaw * 0.45 + wob * 0.14, (o.headDown ?? 5 * D2R) - hu * 0.4 + wob2 * 0.05 - 0.012 * Math.cos(2 * ph), roll * 0.15 + wob2 * 0.04],
    footL: foot(0, 1, 0), footR: foot(0.5, -1, 0), armL: arm(o.armL, 1), armR: arm(o.armR, -1),
    cloth: s => { const l = 0.55 * s; return [-0.016 * Math.sin(ph - TAU * mid - l * 2.2) * s, -0.02 * s - 0.010 * Math.sin(2 * ph - l * 3), 0.10 * s * Math.cos(ph - l * 2.2)]; } };
}
export interface StandOpt { weight?: number; lean?: number; hunch?: number; yaw?: number; seed?: number; stance?: number; head?: E3; armL?: ArmFK | ArmIK | ((t: number) => ArmFK | ArmIK); armR?: ArmFK | ArmIK | ((t: number) => ArmFK | ArmIK); turn?: number; footYaw?: [number, number]; footZ?: [number, number]; drop?: number }
/** standing with slow weight shifts, breath and small looks */
export function stand(b: Bind, o: StandOpt, t: number): Pose {
  const k = b.H_ / 1.72, sd = o.seed ?? 3, n = (f: number, q: number) => noise1(t * f + 11.3 * q, sd + q * 13) - 0.5, wt = clamp((o.weight ?? 0) + 1.1 * n(0.16, 1), -1, 1), w = (o.stance ?? 0.11) * k, hu = o.hunch ?? 6 * D2R, le = o.lean ?? 1 * D2R, br = Math.sin(t * 1.5 + sd), A = (g: StandOpt['armL'], side: number) => typeof g === 'function' ? g(t) : g ?? { flex: (4 + 5 * n(0.3, 5 + side)) * D2R, abd: 7 * D2R, twist: 0.4, elbow: (18 + 8 * n(0.25, 8 + side)) * D2R };
  const fy = o.footYaw ?? [0.16, 0.2], fz = o.footZ ?? [0.02, -0.03], relax = Math.abs(wt) * 0.02 * k;
  return { pelvis: [wt * 0.045 * k, 0.922 * k - relax - (o.drop ?? 0), 0.01 * n(0.3, 2)], pelvisR: [(o.turn ?? 0) * 0.3 + 0.06 * n(0.2, 3), le, wt * 4.5 * D2R], waist: [(o.turn ?? 0) * 0.3, le + hu * 0.3, -wt * 3.5 * D2R], chest: [(o.turn ?? 0) * 0.4 + 0.08 * n(0.22, 4), hu + 0.008 * br, -wt * 1.6 * D2R], neck: [0, -hu * 0.2, 0], head: [(o.head?.[0] ?? 0) + 0.35 * n(0.33, 6), (o.head?.[1] ?? 0.08) - hu * 0.25 + 0.12 * n(0.4, 7), (o.head?.[2] ?? 0) + 0.08 * n(0.3, 9)],
    footL: { ankle: [w, 0.088 * k, fz[0]], pitch: 0, yaw: fy[0], toe: 0 }, footR: { ankle: [-w, 0.088 * k, fz[1]], pitch: 0, yaw: -fy[1], toe: 0 }, armL: A(o.armL, 1), armR: A(o.armR, -1), kneeOut: 0.12, cloth: s => [0.012 * n(0.5, 12) * s, 0.008 * n(0.4, 13) * s, 0.02 * n(0.4, 14) * s] };
}

export interface SitOpt { /** seat height */ seat: number; /** counter top height and distance in front */ counter?: [y: number, z: number]; seed?: number; lean?: number; hunch?: number; turn?: number; head?: E3; act?: 'eat' | 'drink' | 'talk' | 'rest'; ring?: boolean; /** both feet on the ground, knees apart */ low?: boolean; /** a gesture instead of the usual arm; `up` is 1 while a bite is on its way */ armL?: (t: number, up: number, base: ArmIK) => ArmIK; armR?: (t: number, up: number, base: ArmIK) => ArmIK; stool?: number; /** weight on one side: shoulders tip */ slump?: number }
/** sitting on a stool, seen from behind: one boot on the ring, forearms on the counter, a slow private rhythm */
export function sit(b: Bind, o: SitOpt, t: number): Pose {
  const k = b.H_ / 1.72, sd = o.seed ?? 5, n = (f: number, q: number) => noise1(t * f + 7.7 * q, sd * 1.7 + q * 13) - 0.5, [cy, cz] = o.counter ?? [o.seat + 0.38, 0.42], py = o.seat + 0.085 * k, act = o.act ?? 'eat', per = act === 'drink' ? 8.6 : 4.6 + 0.35 * (sd % 5), c = ((t / per + sd * 0.37) % 1 + 1) % 1, up = act === 'eat' || act === 'drink' ? smoothstep(0.42, 0.56, c) * (1 - smoothstep(0.70, 0.84, c)) : 0, le = (o.lean ?? 0.16) + 0.05 * up, hu = (o.hunch ?? 0.20) + 0.03 * n(0.2, 1), br = Math.sin(t * 1.4 + sd), sg = sd % 2 ? 1 : -1, hy = py + 0.545 * k * Math.cos(le + hu * 0.8), hz = 0.13 + 0.56 * k * Math.sin(le + hu * 0.8);
  const R: ArmIK = { hand: v3.lerp([-0.05 + 0.012 * Math.sin(t * 2.3 + sd), cy + 0.10 + 0.01 * Math.sin(t * 3.1), cz + 0.02], [-0.045, hy - 0.05, hz + 0.05], up), pole: [-0.62, -1, -0.45], world: true, grip: [0.7, -1.1, 0.2] }, L: ArmIK = { hand: [0.13 + 0.01 * n(0.3, 4), cy + 0.055 + 0.02 * n(0.2, 5), cz - 0.02], pole: [0.55, -1, -0.45], world: true, grip: [-0.7, -1.3, 0] };
  const f = (s: number): FootPose => o.low ? { ankle: [s * 0.19 * k, 0.088 * k, 0.30], pitch: 0, yaw: s * 0.3, toe: 0 } : s === sg && (o.ring ?? true) ? { ankle: [s * 0.10 * k, o.seat * 0.38 + 0.085, 0.15], pitch: -0.30, yaw: s * 0.22, toe: 0.2 } : { ankle: [s * 0.15 * k, 0.088 * k, 0.27], pitch: 0, yaw: s * 0.25, toe: 0 };
  return { pelvis: [0.01 * n(0.12, 2), py, -0.02], pelvisR: [(o.turn ?? 0) * 0.2, le * 0.4 - 0.05, 0.03 * sg], waist: [(o.turn ?? 0) * 0.3, le * 0.6 + hu * 0.45, -0.02 * sg], chest: [(o.turn ?? 0) * 0.5 + 0.05 * n(0.2, 6), hu * 0.8 + 0.008 * br, -0.03 * sg + 0.02 * n(0.15, 7) + (o.slump ?? 0)], neck: [(o.head?.[0] ?? 0) * 0.35, 0.06, 0], head: [(o.head?.[0] ?? 0) * 0.65 + 0.25 * n(0.28, 8), (o.head?.[1] ?? 0.14) * (1 - 0.3 * up) + 0.10 * n(0.35, 9) - hu * 0.2, (o.head?.[2] ?? 0) + 0.06 * n(0.25, 10)], footL: f(1), footR: f(-1), stool: o.stool ? { p: [0, o.seat, 0], r: o.stool } : undefined, armL: o.armL ? o.armL(t, up, L) : L, armR: o.armR ? o.armR(t, up, R) : act === 'talk' ? { ...R, hand: [-0.16 + 0.05 * n(0.9, 11), cy + 0.09 + 0.10 * Math.max(0, n(0.7, 12) * 2), cz - 0.02 + 0.05 * n(0.8, 13)] } : R, kneeOut: o.low ? 0.45 : 0.24, cloth: s => [0, 0.01 * n(0.3, 14) * s, 0] };
}
