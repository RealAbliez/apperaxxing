/**
 * The cloud sea: one sculpted shell with a torn opening over the undercity, dressed with a few hundred painted cloud heads.
 * The textures carry form, not colour (tools/atmosphere/paint_sea.py, paint_puffs.py); the light is mixed here from four painter's values.
 */
import {
  BufferAttribute, BufferGeometry, CustomBlending, DoubleSide, DynamicDrawUsage, Group, InstancedBufferAttribute, InstancedBufferGeometry, LinearFilter,
  LinearMipmapLinearFilter, Mesh, NoColorSpace, OneFactor, OneMinusSrcAlphaFactor, RepeatWrapping, Vector3, ZeroFactor, ClampToEdgeWrapping,
  type PerspectiveCamera, type ShaderMaterial, type Texture,
} from 'three';
import type { Ctx } from '../../core/types';
import type { Layout } from '../../core/layout';
import type { QualitySettings } from '../../core/quality';
import { K_CLOUD } from './cloudglsl';

const NEAR = 360, FAR = 1160, NEAR_RISE = 40, FAR_RISE = 100, SHIFT = 0.37;   // must match K_CLOUD
const FAR_FROM = 420, FAR_TO = 950;
const TAU = Math.PI * 2;

const sat = (x: number): number => Math.min(1, Math.max(0, x));
const smooth = (a: number, b: number, x: number): number => { const t = sat((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const lerp = (a: number, b: number, t: number): number => a + (b - a) * t;
function random(seed: number): () => number {
  return () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

export interface CloudAssets { puffs: Texture; sea: Texture; height: Uint8Array }

export async function loadClouds(ctx: Ctx): Promise<CloudAssets> {
  const [puffs, sea, h] = await Promise.all([ctx.assets.texture('atmosphere/puffs.ktx2'), ctx.assets.texture('atmosphere/sea.ktx2'), ctx.assets.bytes('atmosphere/sea_height.bin')]);
  for (const t of [puffs, sea]) { t.colorSpace = NoColorSpace; t.magFilter = LinearFilter; t.minFilter = LinearMipmapLinearFilter; t.anisotropy = 4; t.needsUpdate = true; }
  sea.wrapS = sea.wrapT = RepeatWrapping; puffs.wrapS = puffs.wrapT = ClampToEdgeWrapping;
  return { puffs, sea, height: new Uint8Array(h) };
}

/** Shape of the cloud sea as plain functions, shared by the shell, the heads and anyone who wants to know where the clouds are. */
export class CloudField {
  readonly cx: number; readonly cz: number; readonly radius: number; readonly top: number;
  private readonly waves: [number, number, number][];
  private readonly shadows: { x: number; y: number; z: number; rx: number; rz: number }[] = [];
  private readonly sunDir = new Vector3();
  private heroAt = 0; private heroReach = 0;

  constructor(layout: Layout, private readonly h: Uint8Array) {
    const { cloudHole, cloudTop } = layout.levels;
    [this.cx, this.cz] = cloudHole.center; this.radius = cloudHole.radius; this.top = cloudTop;
    this.sunDir.fromArray(layout.sun.toSun).normalize();
    this.waves = [[2, 0.085, 0.6], [3, 0.075, 2.1], [5, 0.06, 4.4], [8, 0.045, 1.3], [13, 0.03, 5.2], [21, 0.02, 0.4]];
    const hero = layout.islands.find((i) => i.id === 'hero') ?? layout.islands[0];
    this.heroAt = this.angle(hero.pos[0], hero.pos[2]); this.heroReach = Math.hypot(hero.pos[0] - this.cx, hero.pos[2] - this.cz) + 52;
    // every island throws a long evening shadow over the clouds: castle, plateau and tapering rock as three discs
    for (const i of layout.islands) for (const [dy, k] of [[52, 0.34], [2, 0.96], [-0.35 * i.depth, 0.66], [-0.7 * i.depth, 0.3]] as const) {
      this.shadows.push({ x: i.pos[0], y: i.pos[1] + dy, z: i.pos[2], rx: i.radius[0] * k, rz: i.radius[1] * k });
    }
  }

  private tile(u: number, v: number): number {
    const n = 256, x = (u - Math.floor(u)) * n - 0.5, y = (v - Math.floor(v)) * n - 0.5, i = Math.floor(x), j = Math.floor(y), a = x - i, b = y - j, h = this.h;
    const at = (p: number, q: number): number => h[((q + n) % n) * n + ((p + n) % n)];
    return ((at(i, j) * (1 - a) + at(i + 1, j) * a) * (1 - b) + (at(i, j + 1) * (1 - a) + at(i + 1, j + 1) * a) * b) / 255;
  }

  /** Radius of the opening towards angle t (0 = south, a quarter turn = east). It reaches north under the hero island, so the rock hangs in the gap. */
  edge(t: number): number {
    let s = 1; for (const [k, a, p] of this.waves) s += a * Math.sin(t * k + p);
    const d = (Math.abs(Math.atan2(Math.sin(t - this.heroAt), Math.cos(t - this.heroAt)))) / 0.62;
    return lerp(this.radius * s, this.heroReach * (0.94 + 0.12 * Math.sin(t * 9 + 1) + 0.06 * Math.sin(t * 17)), Math.exp(-(d ** 4)));
  }
  angle(x: number, z: number): number { return Math.atan2(x - this.cx, z - this.cz); }
  /** Metres from the edge of the opening, negative inside it. */
  inland(x: number, z: number): number { return Math.hypot(x - this.cx, z - this.cz) - this.edge(this.angle(x, z)); }

  height(x: number, z: number): number {
    const r = Math.hypot(x - this.cx, z - this.cz), f = smooth(FAR_FROM, FAR_TO, r);
    let y = this.top - 6;
    if (f < 1) y += (1 - f) * NEAR_RISE * (this.tile(x / NEAR, z / NEAR) - 0.5);
    if (f > 0) y += f * FAR_RISE * (this.tile(x / FAR + SHIFT, z / FAR + SHIFT) - 0.42);
    return y;
  }

  /** Sunlight that gets past the islands, 0..1, very soft. */
  sun(x: number, y: number, z: number): number {
    const d = this.sunDir; let s = 1;
    for (const o of this.shadows) {
      const t = (o.y - y) / d.y; if (t < 0) continue;
      const q = Math.hypot((x + d.x * t - o.x) / o.rx, (z + d.z * t - o.z) / o.rz), soft = Math.min(0.6, (10 + t * 0.035) / Math.min(o.rx, o.rz));
      s *= smooth(1 - soft, 1 + soft, q);
    }
    // broad calm zones in the shade of clouds behind us; the one behind the castle keeps the sea quieter than the stone
    const n = this.tile(x / 2600 + 0.21, z / 2600 + 0.64), r = Math.hypot(x - this.cx, z - this.cz);
    let calm = smooth(0.60, 0.40, n) * smooth(60, 260, r - this.radius);
    calm = Math.max(calm, 0.9 * (1 - smooth(0.55, 1.15, Math.hypot((x - 110) / 620, (z + 620) / 420))));
    // and the bank in the east, seen past the gate tower: single lit crests between dark ones would read as white dashes
    const east = Math.abs(Math.atan2(x - this.cx, this.cz - z) * 180 / Math.PI - 80) / 26;
    calm = Math.max(calm, 0.86 * (1 - smooth(0.6, 1.1, east)) * smooth(150, 420, r - this.radius));
    return (0.10 + 0.90 * s) * (1 - 0.84 * calm);
  }

  bump(u: number, v: number): number { return this.tile(u, v); }
}

// ------------------------------------------------------------------ shell

interface Ring { (t: number, out: Vector3): void }

/** Skin a list of rings (outermost first) into a surface with smooth normals. from..to = part of the circle. */
function skin(field: CloudField, rings: Ring[], from: number, to: number, seg: number, flip: boolean, edge: (j: number) => number): BufferGeometry {
  const w = seg + 3, n = rings.length, P = new Float32Array(w * n * 3), p = new Vector3();
  for (let j = 0; j < n; j++) for (let i = 0; i < w; i++) { rings[j](from + (to - from) * (i - 1) / seg, p); p.toArray(P, (j * w + i) * 3); }
  const cols = seg + 1, pos = new Float32Array(cols * n * 3), nor = new Float32Array(cols * n * 3), ex = new Float32Array(cols * n * 2);
  const a = new Vector3(), b = new Vector3(), at = (j: number, i: number, o: Vector3): Vector3 => o.fromArray(P, (Math.min(n - 1, Math.max(0, j)) * w + i) * 3), q = new Vector3();
  for (let j = 0; j < n; j++) for (let i = 0; i < cols; i++) {
    const k = j * cols + i; at(j, i + 1, p); p.toArray(pos, k * 3);
    a.copy(at(j, i + 2, a)).sub(at(j, i, q)); b.copy(at(j + 1, i + 1, b)).sub(at(j - 1, i + 1, q)); a.cross(b).normalize(); if (flip) a.negate();
    a.toArray(nor, k * 3); ex[k * 2] = field.sun(p.x, p.y, p.z); ex[k * 2 + 1] = edge(j);
  }
  const idx = new Uint32Array(seg * (n - 1) * 6); let m = 0;
  for (let j = 0; j < n - 1; j++) for (let i = 0; i < seg; i++) { const k = j * cols + i; idx.set([k, k + 1, k + cols, k + 1, k + cols + 1, k + cols], m); m += 6; }
  const g = new BufferGeometry();
  g.setAttribute('position', new BufferAttribute(pos, 3)); g.setAttribute('normal', new BufferAttribute(nor, 3)); g.setAttribute('aEx', new BufferAttribute(ex, 2)); g.setIndex(new BufferAttribute(idx, 1));
  g.computeBoundingSphere(); return g;
}

function shell(field: CloudField, seg: number): { top: BufferGeometry[]; under: BufferGeometry } {
  const { cx, cz } = field, lip = (t: number): number => 17 + 9 * Math.sin(t * 7 + 1) + 5 * Math.sin(t * 17), thick = (t: number): number => 12 + 4 * Math.sin(t * 5 + 2);
  const place = (t: number, r: number, y: number, o: Vector3): void => { o.set(cx + Math.sin(t) * r, y, cz + Math.cos(t) * r); };
  // height where the flat top meets the rounded edge, slightly raised so the opening has a swollen lip
  const shoulder = (t: number): { r: number; y: number } => { const r = field.edge(t) + lip(t); return { r, y: lerp(field.top + 2, field.height(cx + Math.sin(t) * r, cz + Math.cos(t) * r), 0.6) }; };
  const onTop = (d: number): Ring => (t, o) => { const s = shoulder(t), r = s.r + d, x = cx + Math.sin(t) * r, z = cz + Math.cos(t) * r; place(t, r, lerp(s.y, field.height(x, z), smooth(0, 46, d)) + 5 * Math.exp(-(((d - 12) / 22) ** 2)), o); };
  const round = (a: number): Ring => (t, o) => { const s = shoulder(t), k = 0.72 + 0.6 * field.bump(t * 1.9, a * 0.11), u = Math.sin(a), v = Math.cos(a); place(t, s.r - lip(t) * u * k, s.y + 5 * Math.exp(-0.3) * Math.max(0, v) - thick(t) * (1 - v), o); };
  const below = (d: number): Ring => (t, o) => {
    const s = shoulder(t), r = s.r + d, x = cx + Math.sin(t) * r, z = cz + Math.cos(t) * r;
    place(t, r, s.y - thick(t) * 2 - smooth(0, 60, d) * (6 + 22 * field.bump(x / 250, z / 250)) - 0.02 * d, o);
  };
  const ds: number[] = []; for (let d = 5600; d > 1.5; d -= Math.max(3, (d + 132) * (TAU / seg) * 1.05)) ds.push(d);
  const arc = [0.0, 0.35, 0.7, 1.05, 1.4, 1.75, 2.1, 2.45];
  const topRings = [...ds.map(onTop), ...arc.map(round)], sectors = 8, top: BufferGeometry[] = [];
  const edgeTop = (j: number): number => (j < ds.length ? ds[j] : -arc[j - ds.length]);
  for (let s = 0; s < sectors; s++) top.push(skin(field, topRings, TAU * s / sectors, TAU * (s + 1) / sectors, seg / sectors, false, edgeTop));
  const out: number[] = []; for (let d = 2; d < 900; d += Math.max(4, (d + 132) * (TAU / 160))) out.push(d);
  const lowArc = [0.9, 1.3, 1.7, 2.1, 2.5, 2.85, Math.PI], lowRings = [...lowArc.map(round), ...out.map(below)];
  return { top, under: skin(field, lowRings, 0, TAU, 160, false, (j) => (j < lowArc.length ? -1 : out[j - lowArc.length])) };
}

// ------------------------------------------------------------------ painted heads

/** Rim: a head that also shows from the side. Veil: mist in the opening that is only there when you fall through it. */
const enum Kind { Mound = 0, Head = 1, Wisp = 2, Free = 3, Rim = 4, Veil = 5 }
interface Puff { x: number; y: number; z: number; w: number; kind: Kind; cell: number; turn: number; sun: number; alpha: number; drift: number; d: number }

function dress(field: CloudField, layout: Layout, density: number): Puff[] {
  const rnd = random(77), puffs: Puff[] = [], { cx, cz } = field;
  const between = (a: number, b: number): number => a + (b - a) * rnd();
  const add = (kind: Kind, x: number, y: number, z: number, w: number, alpha = 1, drift = 0): void => {
    puffs.push({ x, y, z, w, kind, cell: Math.floor(rnd() * (kind === Kind.Wisp || kind === Kind.Veil ? 4 : 8)), turn: kind === Kind.Head || kind === Kind.Rim ? between(-0.5, 0.5) : rnd() < 0.5 ? 1 : 0, sun: field.sun(x, y + w * 0.15, z), alpha, drift, d: 0 });
  };
  /** A mound for flat views and a round head for steep ones, at the same place. */
  const both = (x: number, z: number, w: number, lift = 0): void => {
    const y = field.height(x, z); add(Kind.Mound, x, y - w * 0.10 + lift, z, w); add(Kind.Head, x, y + w * 0.02 + lift, z, w * 0.62);
  };
  // on the crests, larger with distance
  const taken: [number, number, number][] = [];
  const free = (x: number, z: number, w: number): boolean => taken.every(([a, b, c]) => Math.hypot(a - x, b - z) > (w + c) * 0.30);
  for (let r = field.radius + 30; r < 4300; r *= 1.17) {
    const n = Math.round(TAU / 0.19 * density);
    for (let i = 0; i < n; i++) {
      const t = (i + between(0.1, 0.9)) / n * TAU, q = r * between(0.93, 1.08); let x = cx + Math.sin(t) * q, z = cz + Math.cos(t) * q;
      const step = r * 0.03; for (let k = 0; k < 5; k++) for (const [a, b] of [[step, 0], [-step, 0], [0, step], [0, -step]]) if (field.height(x + a, z + b) > field.height(x, z)) { x += a; z += b; }
      const w = Math.min(640, 26 + r * 0.17) * between(0.7, 1.35);
      if (field.inland(x, z) < w * 0.2 || !free(x, z, w)) continue;
      taken.push([x, z, w]); both(x, z, w);
    }
  }
  // the lip of the opening: a few broad banks that melt into each other, with thinner ones torn off and hanging in the gap
  const rim = Math.round(84 * Math.sqrt(density)), banks = Math.round(30 * Math.sqrt(density));
  for (let i = 0; i < rim; i++) {
    const t = (i + between(0, 0.8)) / rim * TAU, off = between(-9, 24), r = field.edge(t) + off, x = cx + Math.sin(t) * r, z = cz + Math.cos(t) * r, w = between(30, 88);
    add(Kind.Mound, x, field.top - between(-3, 15) - w * 0.12, z, w);
  }
  for (let i = 0; i < banks; i++) {
    const t = (i + between(0, 0.7)) / banks * TAU, w = between(78, 150), r = field.edge(t) + w * between(0.12, 0.34);
    add(Kind.Rim, cx + Math.sin(t) * r, field.top - between(0, 12), cz + Math.cos(t) * r, w);
  }
  for (let i = 0; i < banks * 0.7; i++) {
    const t = rnd() * TAU, w = between(34, 70), r = field.edge(t) - between(0, 14);
    add(Kind.Rim, cx + Math.sin(t) * r, field.top - between(8, 26), cz + Math.cos(t) * r, w, 0.72);
  }
  // torn vapour along the lip, so the opening frays into mist
  for (let i = 0; i < rim * 0.8; i++) { const t = (i + rnd()) / (rim * 0.8) * TAU, r = field.edge(t) - between(-10, 16); add(Kind.Wisp, cx + Math.sin(t) * r, field.top - between(-6, 20), cz + Math.cos(t) * r, between(60, 140), between(0.35, 0.75), between(0.05, 0.2)); puffs[puffs.length - 1].cell += 4; }
  // clouds lap around every rock that reaches down to them
  for (const s of layout.islands) {
    const f = (s.pos[1] - field.top) / s.depth; if (f > 1.04) continue;
    const k = Math.max(0.12, 0.82 * (1 - f)), n = Math.max(5, Math.round(TAU * s.radius[0] * k / 11 * density));
    for (let i = 0; i < n; i++) {
      const t = (i + rnd()) / n * TAU, q = between(0.9, 1.5), x = s.pos[0] + Math.sin(t) * s.radius[0] * k * q, z = s.pos[2] + Math.cos(t) * s.radius[1] * k * q, w = between(24, 52);
      if (field.inland(x, z) > 2) both(x, z, w, between(-3, 2));
    }
  }
  // free clouds and wisps in the air, drifting at their own speed
  for (let i = 0; i < 26 * density; i++) { const t = rnd() * TAU, r = between(2200, 4600); add(Kind.Free, cx + Math.sin(t) * r, between(360, 1000), cz + Math.cos(t) * r, between(260, 620), 0.92, between(1.2, 2.4)); }
  for (let i = 0; i < 16; i++) { const t = rnd() * TAU, r = between(420, 1200); add(Kind.Wisp, cx + Math.sin(t) * r, between(212, 330), cz + Math.cos(t) * r, between(120, 330), between(0.16, 0.34), between(2.5, 5)); }
  for (let i = 0; i < 9; i++) { const t = rnd() * TAU, r = field.edge(t) * between(0.72, 1.02); add(Kind.Wisp, cx + Math.sin(t) * r, field.top - between(-8, 30), cz + Math.cos(t) * r, between(50, 110), between(0.14, 0.3), between(0.5, 1.2)); puffs[puffs.length - 1].cell += 4; }
  for (let i = 0; i < 26; i++) { const t = rnd() * TAU, r = field.radius * 0.7 * Math.sqrt(rnd()); add(Kind.Veil, cx + Math.sin(t) * r, field.top - between(-12, 34), cz + Math.cos(t) * r, between(36, 90), between(0.35, 0.7), between(0.3, 0.9)); }
  return puffs;
}

// ------------------------------------------------------------------ the whole thing

/** Premultiplied painting over the picture; alpha keeps what is left of the solid things behind. */
function over(m: ShaderMaterial): void { m.blending = CustomBlending; m.blendSrc = OneFactor; m.blendDst = OneMinusSrcAlphaFactor; m.blendSrcAlpha = ZeroFactor; m.blendDstAlpha = OneMinusSrcAlphaFactor; }

export class CloudSea {
  readonly group = new Group();
  readonly field: CloudField;
  private readonly tops: Mesh[] = [];
  private readonly under: Mesh;
  private readonly heads: Mesh;
  private puffs: Puff[] = [];
  private readonly last = new Vector3(1e9, 0, 0); private lastTime = -1e9;
  private pos = new InstancedBufferAttribute(new Float32Array(4), 4); private data = new InstancedBufferAttribute(new Float32Array(4), 4);

  constructor(ctx: Ctx, tex: CloudAssets, copyDepth: () => void) {
    this.field = new CloudField(ctx.layout, tex.height); this.group.name = 'cloud-sea';
    const mat = (name: string, vertex: string, fragment: string, uniforms: Record<string, { value: unknown }>): ShaderMaterial => ctx.materials.createShader({ name, vertex, fragment: `${K_CLOUD}\n${fragment}`, uniforms, transparent: name !== 'cloud-top', depthWrite: name !== 'cloud-heads' });
    const vert = /* glsl */ `in vec2 aEx; centroid out vec3 vWP, vN; centroid out vec2 vEx;
      void main() { vWP = position; vN = normal; vEx = aEx; gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.0); }`;
    const topMat = mat('cloud-top', vert, /* glsl */ `
      centroid in vec3 vWP, vN; centroid in vec2 vEx; layout(location = 0) out vec4 outColor;
      void main() {
        float open; vec3 n = kSeaForm(vWP.xz, open), N = normalize(normalize(vN) + (n - vec3(0.0, 1.0, 0.0)) * 1.15);
        float dist = distance(vWP, cameraPosition); vec4 br = kBrush(vWP.xz * 0.30, dist);
        if (vEx.y < 0.0 && -vEx.y > 0.55 + 2.0 * kNoise3(vWP * 0.055)) discard;       // the lip is torn, not cut
        float L = kCloudLight(N, open, vEx.x) + (1.0 - smoothstep(-2.0, 9.0, vEx.y)) * 0.13;              // thin edge, light comes through
        L = mix(L, 0.16 + 0.30 * L, smoothstep(700.0, 1700.0, dist) * (1.0 - smoothstep(0.10, 0.22, abs(vWP.y - cameraPosition.y) / dist)));   // far crests stay quiet, or they turn into white dashes
        L += (br.r - 0.5) * 0.20 * (1.0 - smoothstep(500.0, 1800.0, dist));                              // strokes break the borders of the light
        outColor = vec4(kFog(kCloudPaint(L, vWP), vWP), 0.0);
      }`, { tSea: { value: tex.sea } });
    const underMat = mat('cloud-under', vert, /* glsl */ `
      centroid in vec3 vWP, vN; centroid in vec2 vEx; layout(location = 0) out vec4 outColor;
      void main() {
        // the rim is mist: it frays in big lobes and lets the evening through
        float frame = distance(vWP.xz, uGap.xy), lobes = kNoise2(vWP.xz * 0.030 + 3.0) * 0.6 + kNoise2(vWP.xz * 0.085) * 0.28 + kNoise2(vWP.xz * 0.24 + 11.0) * 0.12;
        float a = mix(1.0, smoothstep(-1.0, 1.0, (vEx.y - 3.0 - 34.0 * lobes * lobes) / 6.0), smoothstep(6.0, 40.0, vWP.y - cameraPosition.y));
        if (a < 0.01) discard;
        outColor = vec4(kFog(kCeiling(vWP, normalize(vN), vEx.y - 30.0 * lobes * lobes), vWP) * a, a);
      }`, { tSea: { value: tex.sea } });
    over(underMat);
    const seg = ctx.quality.level === 'high' ? 320 : ctx.quality.level === 'medium' ? 256 : 192, s = shell(this.field, seg);
    for (const g of s.top) { const m = new Mesh(g, topMat); m.renderOrder = 90; m.matrixAutoUpdate = false; this.tops.push(m); this.group.add(m); }
    this.under = new Mesh(s.under, underMat); this.under.renderOrder = -60; this.under.matrixAutoUpdate = false; this.group.add(this.under);
    underMat.side = topMat.side = DoubleSide;

    const heads = mat('cloud-heads', HEAD_VERT, HEAD_FRAG, { tPuffs: { value: tex.puffs } });
    // premultiplied; alpha keeps what is left of the solid picture behind, so contact shadows never print through a cloud
    over(heads);
    const quad = new InstancedBufferGeometry();
    quad.setAttribute('position', new BufferAttribute(new Float32Array([-0.5, 0, 0, 0.5, 0, 0, 0.5, 1, 0, -0.5, 1, 0]), 3)); quad.setIndex([0, 1, 2, 0, 2, 3]);
    this.heads = new Mesh(quad, heads); this.heads.frustumCulled = false; this.heads.renderOrder = -50; this.heads.matrixAutoUpdate = false;
    this.heads.onBeforeRender = copyDepth;
    this.group.add(this.heads); this.setQuality(ctx);
  }

  setQuality(ctx: Ctx): void {
    const q: QualitySettings = ctx.quality; this.puffs = dress(this.field, ctx.layout, q.level === 'high' ? 1 : q.level === 'medium' ? 0.8 : 0.55);
    const n = this.puffs.length, g = this.heads.geometry as InstancedBufferGeometry;
    this.pos = new InstancedBufferAttribute(new Float32Array(n * 4), 4); this.data = new InstancedBufferAttribute(new Float32Array(n * 4), 4);
    this.pos.setUsage(DynamicDrawUsage); this.data.setUsage(DynamicDrawUsage);
    g.setAttribute('aPos', this.pos); g.setAttribute('aData', this.data); g.instanceCount = n; this.last.x = 1e9;
  }

  update(camera: PerspectiveCamera, t: number): void {
    const c = camera.position, above = c.y > this.field.top - 34, below = c.y < this.field.top + 14;
    for (const m of this.tops) m.visible = above; this.under.visible = below;
    if (c.distanceToSquared(this.last) < 1 && Math.abs(t - this.lastTime) < 1) return;
    this.last.copy(c); this.lastTime = t;
    const { cx, cz } = this.field, P = this.pos.array as Float32Array, D = this.data.array as Float32Array, spot = new Map<Puff, [number, number]>();
    for (const p of this.puffs) {
      let { x, z } = p;
      if (p.drift) { const r = Math.hypot(x - cx, z - cz), a = Math.atan2(x - cx, z - cz) + p.drift * t / r; x = cx + Math.sin(a) * r; z = cz + Math.cos(a) * r; spot.set(p, [x, z]); }
      p.d = (x - c.x) ** 2 + (p.y - c.y) ** 2 + (z - c.z) ** 2;
    }
    this.puffs.sort((a, b) => b.d - a.d);
    let i = 0;
    for (const p of this.puffs) {
      const s = spot.get(p); P[i] = s ? s[0] : p.x; P[i + 1] = p.y; P[i + 2] = s ? s[1] : p.z; P[i + 3] = p.w;
      D[i] = p.kind * 8 + p.cell; D[i + 1] = p.turn; D[i + 2] = p.sun; D[i + 3] = p.alpha; i += 4;
    }
    this.pos.needsUpdate = this.data.needsUpdate = true;
  }
}

const HEAD_VERT = /* glsl */ `
in vec4 aPos;    // foot or centre, width
in vec4 aData;   // kind * 8 + picture, turn, sunlight, opacity
uniform vec4 uGap;
out vec3 vWP; out vec2 vUv, vQ; flat out float vFringe; flat out vec3 vR, vU, vF; flat out vec4 vD; flat out vec2 vZ;
void main() {
  float kind = floor(aData.x / 8.0 + 0.001), cell = aData.x - kind * 8.0, w = aPos.w, fringe = kind > 1.5 && kind < 2.5 && cell > 3.5 ? 1.0 : 0.0;
  vec3 c = aPos.xyz, F = normalize(cameraPosition - c); float steep = abs(F.y);
  // mounds for flat views, round heads for steep ones
  float k = kind < 0.5 ? 1.0 - smoothstep(0.36, 0.66, steep) : kind < 1.5 ? smoothstep(0.24, 0.52, steep) : 1.0;
  float far = distance(cameraPosition, c); if (kind > 4.5) k = (1.0 - smoothstep(45.0, 120.0, far)) * smoothstep(10.0, 48.0, far) * 0.75;
  k *= aData.w * (kind > 4.5 ? 1.0 : kind > 1.5 && kind < 2.5 ? smoothstep(0.5, 2.6, far / w) : smoothstep(0.15, 0.9, far / w));   // vapour thins out as we fall towards it
  bool round_ = (kind > 0.5 && kind < 1.5) || (kind > 3.5 && kind < 4.5);
  if ((abs(kind - 2.0) > 0.5 || fringe > 0.5) && kind < 4.5) k *= smoothstep(uGap.w - 34.0, uGap.w - 8.0, cameraPosition.y);   // from below the shell alone is the ceiling
  if (k < 0.01) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); return; }
  vec3 up = kind < 0.5 ? vec3(0.0, 1.0, 0.0) : normalize(vec3(0.0, 1.0, -0.4));
  vec3 G = kind < 0.5 ? normalize(vec3(F.x, F.y * 0.55, F.z)) : F;
  vec3 R = normalize(cross(up, G)), U = cross(G, R);
  float flip = 1.0; vec2 q = position.xy, size = vec2(w, w * 0.5), org, ext;
  if (round_) {
    float s = sin(aData.y), o = cos(aData.y); vec3 r = R * o + U * s; U = U * o - R * s; R = r;
    size = vec2(w); q.y -= 0.5; org = vec2(cell / 8.0, 0.5); ext = vec2(0.125, 0.25);
  } else {
    flip = aData.y > 0.5 ? -1.0 : 1.0; float row = kind > 4.5 || (kind > 1.5 && kind < 2.5) ? 3.0 : floor(cell / 4.0);
    if (kind > 1.5) q.y -= 0.5; org = vec2(mod(cell, 4.0) / 4.0, row / 4.0); ext = vec2(0.25, 0.25);
  }
  vWP = c + R * q.x * size.x + U * q.y * size.y;
  vQ = vec2(position.x * 2.0, position.y);
  vec2 e = vec2(position.x * flip + 0.5, 1.0 - position.y); vUv = org + ext * (e * 0.99 + 0.005);
  vFringe = fringe; vR = R * flip; vU = U; vF = G; vD = vec4(kind, w, aData.z, k); vZ = vec2(projectionMatrix[2][2], projectionMatrix[3][2]);
  gl_Position = projectionMatrix * viewMatrix * vec4(vWP, 1.0);
}`;

const HEAD_FRAG = /* glsl */ `
in vec3 vWP; in vec2 vUv, vQ; flat in float vFringe; flat in vec3 vR, vU, vF; flat in vec4 vD; flat in vec2 vZ;
layout(location = 0) out vec4 outColor;
uniform sampler2D tPuffs;
void main() {
  float kind = vD.x, w = vD.y; vec2 rimUv = smoothstep(vec2(0.0), vec2(0.03), 0.5 - abs(vec2(vQ.x * 0.5, vQ.y - 0.5))), uv = vUv;
  if (kind > 3.5 && kind < 4.5) {                                          // the banks around the opening: outlines wander, no two are round
    vec2 p = vWP.xz / w + w; vec2 d = vec2(kNoise2(p * 3.1), kNoise2(p * 3.1 + 19.0)) - 0.5 + (vec2(kNoise2(p * 11.0 + 5.0), kNoise2(p * 11.0 + 31.0)) - 0.5) * 0.34;
    uv += d * vec2(0.125, 0.25) * 0.42 * smoothstep(vec2(0.0), vec2(0.22), 0.5 - abs(vec2(vQ.x * 0.5, vQ.y - 0.5)));
  }
  vec4 t = texture(tPuffs, uv); float a = t.a * vD.w;
  if (kind < 0.5) a *= smoothstep(0.02, 0.34, vQ.y);                      // the foot dissolves into the sea
  else if (kind > 2.5 && kind < 3.5) a *= smoothstep(0.04, 0.42, vQ.y);
  a *= rimUv.x * rimUv.y;   // never touch the neighbour in the atlas
  if (kind > 0.5 && kind < 4.5 && abs(kind - 2.0) > 0.5) {                 // round heads melt into each other: the brush frays their outline
    float soft = textureLod(tPuffs, uv, 5.0).a, fray = kNoise2(vWP.xz * (5.5 / w) + w) * 0.5 + kNoise2(vWP.xz * (15.0 / w)) * 0.22;
    fray += kNoise2(vWP.xz * (38.0 / w) + 7.0) * 0.12;
    float st = kBrush(vWP.xz * (13.0 / w) * mat2(0.8, 0.6, -0.6, 0.8), 5.0).r - 0.5;                   // the edge is laid down in strokes, not sprayed
    a *= smoothstep(0.40, 0.72, soft * 1.22 - fray * 0.52 + 0.08 + st * 0.55);
    a *= smoothstep(0.10, 0.36, min(soft, textureLod(tPuffs, vUv, 5.0).a));  // no loose islands beside the outline
    vec4 wide = texture(tPuffs, uv, 1.5); t.rgb = mix(t.rgb, wide.rgb, 0.45);   // from above: broad forms, no small lumps
  }
  if (kind > 4.5 || (kind > 1.5 && kind < 2.5)) a *= smoothstep(0.0, 0.42, 1.0 - abs(vQ.x));                              // no loose dabs at the ends
  if (a < 0.004) discard;
  a *= kSoft(vZ, kind < 1.5 || kind > 3.5 ? min(w * 0.10, 9.0) : w * 0.06);
  vec2 n = t.rg * 2.0 - 1.0; float nz = sqrt(max(1.0 - dot(n, n), 0.03));
  vec3 N = normalize(vR * n.x + vU * n.y + vF * nz);
  if (kind > 0.5 && kind < 4.5) N = normalize(N - vec3(0.0, 0.30 * smoothstep(0.3, 0.8, vF.y), 0.0));                 // from above, let one side fall into shade
  float L = kCloudLight(N, t.b * (kind < 0.5 ? 0.72 + 0.28 * smoothstep(0.1, 0.6, vQ.y) : 1.0), vD.z);
  if (kind > 4.5) L = 0.20 + 0.34 * L;                                     // mist in the opening: lilac, never a cream slab
  if (kind > 1.5 && kind < 2.5) L = mix(0.30 + 0.62 * L, 0.15 + 0.13 * L, vFringe);                       // vapour is never dark
  else if (kind > 0.5 && kind < 4.5) {                                     // neighbours share one large light, so they read as one bank, not as a heap of balls
    float open; vec3 S = kSeaForm(vWP.xz * 0.8 + 31.0, open);
    L = mix(L, kCloudLight(normalize(S + vec3(vR.x, 0.0, vR.z) * n.x * 0.5), 0.55 + 0.45 * open, vD.z), 0.52);
  }
  L += kCloudRim(nz, t.a, normalize(vWP - cameraPosition)) * vD.z;
  float thin = (1.0 - smoothstep(0.22, 0.72, nz)) * smoothstep(0.30, 0.75, t.a) + (1.0 - smoothstep(0.35, 0.9, t.a)) * 0.6;
  vec3 c = kCloudHead(L, N, vWP, thin);
  c = mix(c, kOnScreen(mix(vec3(0.50, 0.50, 0.66), vec3(0.74, 0.64, 0.74), kSat(L * 1.6))), 0.85 * vFringe);   // lilac, so thin vapour over teal never turns khaki
  outColor = vec4(kFog(c, vWP) * a, a);
}`;
