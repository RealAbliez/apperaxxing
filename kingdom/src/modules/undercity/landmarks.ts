/** The Bearer, the old nave and the city that fills the basin. */
import {
  BufferAttribute, BufferGeometry, Color, DynamicDrawUsage, Euler, Float32BufferAttribute, InstancedBufferAttribute, InstancedBufferGeometry, InstancedMesh, Matrix4, Mesh, Object3D,
  Quaternion, Vector3, type ShaderMaterial,
} from 'three';
import { LIGHT_COLORS } from '../../core/lights';
import type { Ctx } from '../../core/types';
import { FromAbove, TOWN_GLSL } from './above';

/** GLBs authored in place, relative to the undercity anchor (0, 0, 0). */
const MODELS: string[] = ['undercity/land_bearer.glb', 'undercity/land_ground.glb', 'undercity/land_street.glb', 'undercity/land_nave.glb', 'undercity/land_spire.glb', 'undercity/land_ruins.glb'];
const HOUSES = 'undercity/land_houses.glb', PLAN = 'undercity/land_city.json', POOLS = 'undercity/land_pools.json';
/** Houses closer than this are drawn with beams, frames and stairs (metres, times lodScale). */
const NEAR = 68;

type LightName = 'amber' | 'green' | 'magenta';
interface CityPlan {
  /** variant, x, y, z, yaw, scale */
  houses: [number, number, number, number, number, number][];
  floors: number[];
  /** x, y, z, colour, strength, radius, yaw */
  lamps: [number, number, number, LightName, number, number, number][];
  windows: [number, number, number, LightName][];
  /** x, y, z, size, colour index, brightness, 0 = lamp, 1 = window, 2 = glow of a street (far away only) */
  sprites: number[][];
}

const GLOW_VERT = /* glsl */ `
in vec4 aSpot;
in vec4 aLook;
out vec2 vQ;
out vec3 vC;
out vec3 vWP;
flat out float vWide;
void main() {
  vec3 p = aSpot.xyz; vWide = step(1.5, aLook.z);
  float d = distance(cameraPosition, p);
  float px = aSpot.w * projectionMatrix[1][1] * 0.5 * uResolution.y / max(d, 1.0);
  float high = smoothstep(120.0, 175.0, cameraPosition.y);
  float want = max(px, mix(2.4, 5.0, high) * max(uResolution.y / 1080.0, 0.7));   // never smaller than a few pixels, so the town glitters instead of flickering
  float keep = pow(min(px / want, 1.0), 0.75);
  float close = mix(smoothstep(10.0, 90.0, d) * 0.7 + 0.1, smoothstep(50.0, 130.0, d), min(aLook.z, 1.0));
  // from the island light lies in pools (see above.ts): few single lamps stay, and a soft breath of warm air stands over each pool
  if (aLook.z > 1.5) close = high;
  else close *= mix(1.0, aLook.w < mix(0.42, 0.13, min(aLook.z, 1.0)) ? 3.4 : 0.0, high);
  if (close < 0.002) { gl_Position = vec4(2.0, 2.0, 2.0, 1.0); vQ = vec2(0.0); vC = vec3(0.0); vWP = p; return; }
  float beat = 0.88 + 0.12 * sin(uTime * (1.3 + 2.4 * aLook.w) + aLook.w * 60.0) * sin(uTime * 0.7 + aLook.w * 23.0);
  vec3 cols[3] = vec3[3](vec3(1.0, 0.42, 0.10), vec3(0.16, 0.95, 0.32), vec3(1.0, 0.16, 0.55));
  vec3 col = cols[int(aLook.x + 0.5)]; if (aLook.x < 0.5) col = mix(col, vec3(1.0, 0.62, 0.27), fract(aLook.w * 7.3) * 0.8);   // from ember to candle
  vC = col * aLook.y * keep * close * beat;
  vec4 v = viewMatrix * vec4(p, 1.0);
  v.xy += position.xy * aSpot.w * want / max(px, 1e-3);
  v.z += min(0.6, d * 0.02);
  vQ = position.xy; vWP = p;
  gl_Position = projectionMatrix * v;
}`;
const GLOW_FRAG = /* glsl */ `
in vec2 vQ; in vec3 vC; in vec3 vWP; flat in float vWide;
layout(location = 0) out vec4 outColor;
uniform float uGlowGain;
void main() {
  float r = length(vQ) * 2.0;
  if (r > 1.0) discard;
  float core = exp(-r * r * 22.0), halo = (1.0 - r) * (1.0 - r);
  vec3 c = vWide > 0.5 ? vC * pow(1.0 - r, 1.6) * (0.75 + 0.5 * kNoise2(vWP.xz * 0.2 + vQ * 3.0)) : vC * (halo * 0.34 + core * 1.25) + vec3(0.9, 0.75, 0.45) * core * 0.5 * kLuma(vC);
  vec3 through = kFog(vec3(1.0), vWP) - kFog(vec3(0.0), vWP);   // only what the haze lets pass: the haze itself is painted by the surfaces behind
  outColor = vec4(c * uGlowGain * pow(kSat(through.g), 0.7), 1.0);
}`;

const WATER_VERT = /* glsl */ `
out vec3 vWP;
void main() { vec4 w = modelMatrix * vec4(position, 1.0); vWP = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`;
const WATER_FRAG = /* glsl */ `
in vec3 vWP;
layout(location = 0) out vec4 outColor;
void main() {
  float dist = distance(cameraPosition, vWP);
  if (cameraPosition.y > 128.0) {   // from the island: dark ribbons that hold the lamps beside them as long soft strokes
    vec4 b = kBrush(vWP.xz, dist); vec2 w = (b.ba - 0.5) * 3.0; float n = kNoise2(vWP.xz * 0.35 + uTime * 0.05);
    vec3 c = vec3(0.012, 0.034, 0.042) + vec3(0.022, 0.056, 0.062) * smoothstep(0.52, 0.72, n * 0.6 + b.r * 0.4) + townLamp(vWP.xz + w, 2.2) * (0.25 + 0.5 * smoothstep(0.4, 0.7, n)) + vec3(1.0, 0.76, 0.43) * townSun(vWP, 0.0) * 0.16;
    outColor = vec4(townAir(c, vWP), 1.0); return;
  }
  vec2 q = vWP.xz * 0.5;
  float a = kNoise2(q + vec2(uTime * 0.10, uTime * 0.05)), b = kNoise2(q * 2.3 - vec2(uTime * 0.13, -uTime * 0.09)), flat_ = 1.0 / (1.0 + dist * 0.03);
  vec4 brush = kBrush(vWP.xz + vec2(a, b) * 0.4, dist);
  KSurface s;
  s.albedo = mix(vec3(0.004, 0.010, 0.013), vec3(0.008, 0.024, 0.026), smoothstep(0.35, 0.75, a));
  s.Ng = vec3(0.0, 1.0, 0.0);
  s.N = normalize(vec3((a - 0.5) * 0.5 * flat_ + (brush.b - 0.5) * 0.04, 1.0, (b - 0.5) * 0.5 * flat_ + (brush.a - 0.5) * 0.04));
  s.ao = 1.0; s.gloss = 0.92; s.metal = 0.0; s.translucency = 0.0;
  float line = smoothstep(0.66, 0.72, a * 0.55 + b * 0.45 + (brush.r - 0.5) * 0.12);
  // the dark sky mirrors at a flat angle, thin ripples catch it
  float rim = pow(1.0 - max(normalize(cameraPosition - vWP).y, 0.0), 4.0);
  s.emissive = uLoSky * (line * 0.16 + rim * 0.22);
  vec3 c = kPaintLight(s, vWP, brush, dist) * mix(0.42, 0.75, rim);
  // lamps on the quays stand in the water as long broken strokes
  vec3 away = normalize(vec3(vWP.x - cameraPosition.x, 0.0, vWP.z - cameraPosition.z)), dir; float glint = 0.0; vec3 lamp = vec3(0.0);
  for (int i = 0; i < 4; i++) { vec4 v = kVolume(vWP + away * (float(i) * 1.6 + 0.4) + vec3(0.0, 1.8 + 0.4 * float(i), 0.0), s.Ng, dir); lamp += v.rgb * 0.25; }
  glint = smoothstep(0.50, 0.62, kNoise2(vec2(dot(vWP.xz, vec2(-away.z, away.x)) * 0.32, dot(vWP.xz, away.xz) * 2.4) + uTime * 0.15) * 0.7 + brush.r * 0.3);
  c += lamp * (0.05 + 0.34 * glint);
  outColor = vec4(kFog(c, vWP), 1.0);
}`;

/** The green water in the palm: slow light in the pool, streaks that run down the trickles. */
const PALM_VERT = /* glsl */ `
in vec4 aTint; out vec3 vWP; out vec3 vT; out vec2 vQ; out vec3 vN;
void main() { vec4 w = modelMatrix * vec4(position, 1.0); vWP = w.xyz; vT = aTint.rgb; vQ = uv; vN = normal; gl_Position = projectionMatrix * viewMatrix * w; }`;
const PALM_FRAG = /* glsl */ `
in vec3 vWP; in vec3 vT; in vec2 vQ; in vec3 vN;
layout(location = 0) out vec4 outColor;
void main() {
  vec2 q = vWP.xz * 1.3;
  float a = kNoise2(q + uTime * vec2(0.13, 0.07)), b = kNoise2(q * 2.1 + a * 1.5 - uTime * vec2(0.09, 0.16));
  float s = kNoise2(vec2(vQ.x * 7.0, vWP.y * 0.9 + uTime * 1.6)), t = kNoise2(vec2(vQ.x * 3.0, vWP.y * 2.2 + uTime * 2.3));
  float pool = 0.35 + 0.55 * smoothstep(0.35, 0.62, a) + 0.8 * smoothstep(0.60, 0.66, b), fall = 0.35 + 0.9 * smoothstep(0.42, 0.60, s) * (0.5 + t);
  float k = abs(vN.y) > 0.9 ? pool : fall;
  vec3 c = vT * k * 1.5 + vec3(0.25, 0.6, 0.12) * vT.g * smoothstep(1.0, 1.7, k);
  outColor = vec4(kFog(c, vWP), 1.0);
}`;

export class Landmarks {
  private plan!: CityPlan;
  /** x, z, width, strength, colour */
  private pools!: [number, number, number, number, LightName][];
  private readonly above = new FromAbove();
  private readonly near: InstancedMesh[] = [];
  /** All houses in their simple form: one mesh, whose index list is written new whenever the camera has moved. */
  private far!: Mesh;
  private farIndex!: Uint32Array;
  /** first index and length per house */
  private farPart!: Uint32Array;
  private readonly mats: Matrix4[] = [];
  private readonly centre: Vector3[] = [];
  private readonly lastPos = new Vector3(1e9, 0, 0);
  private readonly lastDir = new Vector3();
  private readonly dir = new Vector3();
  private lod = 1;
  private started = false;

  async load(ctx: Ctx): Promise<void> {
    const [bytes, pools] = await Promise.all([ctx.assets.bytes(PLAN), ctx.assets.bytes(POOLS), ctx.assets.model(HOUSES), this.above.load(ctx, [0, 130]), ...MODELS.map((m) => ctx.assets.model(m))]);
    this.plan = JSON.parse(new TextDecoder().decode(bytes)) as CityPlan;
    this.pools = JSON.parse(new TextDecoder().decode(pools)) as typeof this.pools;
  }

  async init(ctx: Ctx): Promise<void> {
    const water = ctx.materials.createShader({ name: 'canal', vertex: WATER_VERT, fragment: `${TOWN_GLSL}\n${WATER_FRAG}`, uniforms: this.above.uniforms });
    const palm = ctx.materials.createShader({ name: 'palm-water', vertex: PALM_VERT, fragment: PALM_FRAG });
    for (const m of MODELS) {
      const { root } = await ctx.place(m, 'lees', { shadow: m !== MODELS[1] });
      for (const [name, mat] of [['UND_Canal', water], ['UND_BearerPool', palm]] as const)
        root.traverse((o) => { if (o.name.startsWith(name)) o.traverse((c) => { if ((c as Mesh).isMesh) (c as Mesh).material = mat; }); });
    }
    await this.city(ctx);
    await this.lamps(ctx);
    this.sprites(ctx);
  }

  private async city(ctx: Ctx): Promise<void> {
    const { root } = await ctx.assets.model(HOUSES), { houses, floors } = this.plan, up = new Vector3(0, 1, 0), q = new Quaternion();
    for (const [, x, y, z, yaw, s] of houses) {
      this.mats.push(new Matrix4().compose(new Vector3(x, y, z), q.setFromAxisAngle(up, yaw), new Vector3(s, s, s)));
      this.centre.push(new Vector3(x, y + 4, z));
    }
    floors.forEach((_, v) => {
      const mine = houses.map((h, i) => (h[0] === v ? i : -1)).filter((i) => i >= 0), name = `H${String(v).padStart(2, '0')}`;
      const m = new InstancedMesh(findMesh(root, name).geometry, ctx.materials.surface, Math.max(1, mine.length));
      m.name = `UND_City_${name}`; m.frustumCulled = false; m.count = 0; m.userData.mine = mine; this.near.push(m); ctx.scene.add(m);
    });
    const simple = floors.map((_, v) => findMesh(root, `H${String(v).padStart(2, '0')}_FAR`).geometry), all = this.join(simple);
    this.far = new Mesh(all, ctx.materials.surface); this.far.name = 'UND_City_Far'; this.far.frustumCulled = false; ctx.scene.add(this.far);
    const cast = new Mesh(all.clone(), ctx.materials.surface); cast.name = 'UND_City_Shadow'; ctx.shadows.add(cast);
  }

  /** Every house in its simple form, moved to its place. `aHouse` is a number between 0 and 1 per house that tells the view from above what is a house. */
  private join(simple: BufferGeometry[]): BufferGeometry {
    const { houses } = this.plan, verts = houses.reduce((n, h) => n + simple[h[0]].attributes.position.count, 0), tris = houses.reduce((n, h) => n + simple[h[0]].index!.count, 0);
    const pos = new Float32Array(verts * 3), nor = new Float32Array(verts * 3), uv = new Float32Array(verts * 2), paint = new Uint8Array(verts * 4), tint = new Uint8Array(verts * 4), own = new Float32Array(verts), p = new Vector3(), q = new Quaternion();
    this.farIndex = new Uint32Array(tris); this.farPart = new Uint32Array(houses.length * 2); let v = 0, t = 0; const byte = (x: number): number => Math.round(Math.min(Math.max(x, 0), 1) * 255);
    houses.forEach((h, i) => {
      const { position: P, normal: N, uv: U, aPaint: A, aTint: T } = simple[h[0]].attributes, ix = simple[h[0]].index!; q.setFromRotationMatrix(this.mats[i].clone().scale(p.set(1 / h[5], 1 / h[5], 1 / h[5])));
      for (let k = 0; k < P.count; k++) {
        p.fromBufferAttribute(P, k).applyMatrix4(this.mats[i]).toArray(pos, (v + k) * 3); p.fromBufferAttribute(N, k).applyQuaternion(q).toArray(nor, (v + k) * 3);
        uv[(v + k) * 2] = U.getX(k); uv[(v + k) * 2 + 1] = U.getY(k); own[v + k] = 0.01 + 0.99 * ((i * 0.618034) % 1);
        paint.set([byte(A.getX(k)), byte(A.getY(k)), byte(A.getZ(k)), byte(A.getW(k))], (v + k) * 4); tint.set([byte(T.getX(k)), byte(T.getY(k)), byte(T.getZ(k)), byte(T.getW(k))], (v + k) * 4);
      }
      this.farPart.set([t, ix.count], i * 2); for (let k = 0; k < ix.count; k++) this.farIndex[t + k] = v + ix.getX(k);
      v += P.count; t += ix.count;
    });
    const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(pos, 3)); g.setAttribute('normal', new BufferAttribute(nor, 3)); g.setAttribute('uv', new BufferAttribute(uv, 2));
    g.setAttribute('aPaint', new BufferAttribute(paint, 4, true)); g.setAttribute('aTint', new BufferAttribute(tint, 4, true)); g.setAttribute('aHouse', new BufferAttribute(own, 1));
    const index = new BufferAttribute(this.farIndex.slice(), 1); index.setUsage(DynamicDrawUsage); g.setIndex(index); g.computeBoundingSphere(); return g;
  }

  /** Near houses in view get the detailed model, all others the simple one. Only redone when the camera has moved or turned. */
  private sort(ctx: Ctx): void {
    const cam = ctx.camera; cam.getWorldDirection(this.dir);
    if (this.lastPos.distanceToSquared(cam.position) < 4 && this.lastDir.dot(this.dir) > 0.995) return;
    this.lastPos.copy(cam.position); this.lastDir.copy(this.dir);
    const reach = NEAR * this.lod, half = Math.atan(Math.tan((cam.fov * Math.PI) / 360) * Math.hypot(1, cam.aspect)) + 0.2, edge = Math.cos(Math.min(half, 3)), { x: px, y: py, z: pz } = cam.position;
    const index = this.far.geometry.index!, list = index.array as Uint32Array; let b = 0;
    for (let v = 0; v < this.near.length; v++) {
      const n = this.near[v], mine = n.userData.mine as number[]; let a = 0;
      for (const h of mine) {
        const c = this.centre[h], dx = c.x - px, dy = c.y - py, dz = c.z - pz, d = Math.sqrt(dx * dx + dy * dy + dz * dz);
        if (d > 14 && (dx * this.dir.x + dy * this.dir.y + dz * this.dir.z) / d < edge - 9 / d) continue;
        if (d < reach) n.setMatrixAt(a++, this.mats[h]); else { const from = this.farPart[h * 2], long = this.farPart[h * 2 + 1]; list.set(this.farIndex.subarray(from, from + long), b); b += long; }
      }
      n.count = a; n.visible = a > 0; if (a) n.instanceMatrix.needsUpdate = true;
    }
    index.needsUpdate = true; this.far.geometry.setDrawRange(0, b);
  }

  private async lamps(ctx: Ctx): Promise<void> {
    const { root } = await ctx.assets.model(HOUSES), { lamps, windows } = this.plan, m = new Matrix4(), q = new Quaternion(), e = new Euler(), one = new Vector3(1, 1, 1);
    const post = new InstancedMesh(findMesh(root, 'LAMP_POST').geometry, ctx.materials.surface, lamps.length); post.name = 'UND_LampPosts';
    const heads = (['amber', 'green', 'magenta'] as const).map((c) => { const h = new InstancedMesh(findMesh(root, `LAMP_${c}`).geometry, ctx.materials.get('glow'), lamps.length); h.name = `UND_Lamps_${c}`; h.count = 0; return h; });
    lamps.forEach(([x, y, z, c, k, r, yaw], i) => {
      m.compose(new Vector3(x, y, z), q.setFromEuler(e.set(Math.sin(i * 7.1) * 0.05, yaw, Math.sin(i * 3.7) * 0.05)), one); post.setMatrixAt(i, m);
      const h = heads[c === 'green' ? 1 : c === 'magenta' ? 2 : 0]; h.setMatrixAt(h.count++, m);
      ctx.lights.add({ position: new Vector3(x + Math.sin(yaw) * 0.55, y + 2.7, z + Math.cos(yaw) * 0.55), color: new Color(LIGHT_COLORS[c]), radius: r, intensity: k });
    });
    for (const [x, y, z, c] of windows) ctx.lights.add({ position: new Vector3(x, y, z), color: new Color(LIGHT_COLORS[c === 'amber' ? 'window' : c]), radius: 5.5, intensity: 0.7 });
    for (const o of [post, ...heads]) { o.computeBoundingSphere(); ctx.scene.add(o); }
  }

  /** One soft additive spot per lamp and lit window: from the island this is what the city is made of. */
  private sprites(ctx: Ctx): void {
    const s = [...this.plan.sprites.filter((q) => q[6] < 1.5), ...this.pools.map(([x, z, w, k, c]) => [x, 5, z, w * 0.62, c === 'green' ? 1 : c === 'magenta' ? 2 : 0, k * (c === 'amber' ? 0.017 : 0.011), 2])], g = new InstancedBufferGeometry(), spot = new Float32Array(s.length * 4), look = new Float32Array(s.length * 4);
    s.forEach(([x, y, z, size, c, k, kind], i) => { spot.set([x, y, z, size * 2.6], i * 4); look.set([c, k, kind, (i * 0.618034) % 1], i * 4); });
    g.setAttribute('position', new Float32BufferAttribute([-0.5, -0.5, 0, 0.5, -0.5, 0, 0.5, 0.5, 0, -0.5, 0.5, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    g.setAttribute('aSpot', new InstancedBufferAttribute(spot, 4)); g.setAttribute('aLook', new InstancedBufferAttribute(look, 4)); g.instanceCount = s.length;
    const mat: ShaderMaterial = ctx.materials.createShader({ name: 'city-glitter', vertex: GLOW_VERT, fragment: GLOW_FRAG, additive: true, uniforms: { uGlowGain: { value: 1.6 } } });
    const mesh = new Mesh(g as BufferGeometry, mat); mesh.name = 'UND_CityGlitter'; mesh.frustumCulled = false; mesh.renderOrder = 5; ctx.scene.add(mesh);
  }

  update(ctx: Ctx, _dt: number, _t: number): void {
    this.lod = ctx.quality.lodScale; if (!this.near.length) return;
    if (!this.started) { this.started = true; this.above.ready(ctx); }
    this.sort(ctx); this.above.update(ctx);
  }
}

function findMesh(root: Object3D, name: string): Mesh {
  let found: Mesh | null = null;
  root.traverse((o) => { if (!found && o.name === name) o.traverse((c) => { if ((c as Mesh).isMesh) found ??= c as Mesh; }); });
  if (!found) throw new Error(`No mesh "${name}" in ${root.name}`);
  return found;
}
