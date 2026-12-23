/**
 * The town as it looks from the island, three hundred metres up: roofs, walls and streets in clear planes, light that lies in the
 * streets instead of a net of sparks, and the shadow of the Bearer in the one big patch of evening sun.
 * The light is baked by blender/undercity/land_above.py. Close by, the shared painted surface takes over again.
 */
import { LinearFilter, LinearMipmapLinearFilter, Mesh, NoColorSpace, Texture, Vector4, Box3, Vector3, type Material, type Object3D, type ShaderMaterial } from 'three';
import type { Ctx } from '../../core/types';

/** Camera height where the change happens: inside the cloud layer nobody can see it. */
const HIGH = 128;
const LIGHT = 'undercity/land_above.png', SUN = 'undercity/land_sun.png';

/** Shared by everything of the town that is seen from above. */
export const TOWN_GLSL = /* glsl */ `
uniform sampler2D uTownLight, uTownSun; uniform vec4 uTownBox;
vec2 townUv(vec2 xz) { return (xz - uTownBox.xy) / uTownBox.zw; }
/** 1 on the painted map, 0 outside of it: its edge pixels must not run on over the empty slopes. */
float townMap(vec2 xz) { vec2 e = min(townUv(xz), 1.0 - townUv(xz)); return smoothstep(0.0, 0.02, min(e.x, e.y)); }
vec3 townLamp(vec2 xz, float lod) { vec3 v = textureLod(uTownLight, townUv(xz), lod).rgb * townMap(xz); v *= v * 4.0; return v / (1.0 + 0.55 * kLuma(v)); }
/** Sun at a point: follow the ray down to the ground, where the shadow of the hand was painted. */
float townSun(vec3 wp, float lod) { vec2 q = wp.xz + vec2(0.08, -1.35) * wp.y; return textureLod(uTownSun, townUv(q), lod).r * townMap(q); }
/** 1 while the camera is inside the cloud layer: there the town keeps no window of clear air, the full mist closes over it. */
float townCloud() { return smoothstep(140.0, 160.0, cameraPosition.y) * (1.0 - smoothstep(208.0, 232.0, cameraPosition.y)); }
/** Less haze over the middle of the town than elsewhere. The rest, sheets of mist and cloud included, is the shared air. */
vec3 townAir(vec3 c, vec3 wp) {
  vec3 full = kFog(c, wp), air = kFog(vec3(0.0), wp), pass = max(kFog(vec3(1.0), wp) - air, 0.0);
  float near = (1.0 - smoothstep(80.0, 160.0, distance(wp.xz, vec2(0.0, 112.0)))) * (1.0 - townCloud());
  air *= min(1.0, 0.030 / max(kLuma(air), 1e-4)) * 0.8 + 0.12;     // a veil, never a lid: roofs and streets stay readable whatever the weather does
  return mix(full, c * min(pass * 1.7, vec3(2.1)) + air, near);
}
`;

const VERT = /* glsl */ `
in vec4 aPaint; in vec4 aTint; in float aHouse;
out vec3 vWP; centroid out vec3 vN; out vec2 vUvM; centroid out vec4 vPaint; centroid out vec3 vTint; flat out int vLayer; flat out vec2 vHouse;
void main() {
  mat4 M = modelMatrix; vHouse = vec2(step(0.001, aHouse), aHouse);
  #ifdef USE_INSTANCING
    M = modelMatrix * instanceMatrix; vHouse = vec2(1.0, fract(dot(M[3].xz, vec2(0.317, 0.173))));
  #endif
  vec4 wp = M * vec4(position, 1.0); mat3 R = mat3(M); vec3 inv = 1.0 / max(vec3(dot(R[0], R[0]), dot(R[1], R[1]), dot(R[2], R[2])), vec3(1e-8));
  vN = normalize(R * (normal * inv)); vWP = wp.xyz; vUvM = uv; vPaint = aPaint; vTint = aTint.rgb; vLayer = int(aTint.a * 255.0 + 0.5);
  gl_Position = projectionMatrix * viewMatrix * wp;
}`;

const FRAG = /* glsl */ `
in vec3 vWP; centroid in vec3 vN; in vec2 vUvM; centroid in vec4 vPaint; centroid in vec3 vTint; flat in int vLayer; flat in vec2 vHouse;
layout(location = 0) out vec4 outColor;
uniform vec4 uLayerFlat[32];
const vec3 ROOF_PALE = vec3(0.270, 0.323, 0.300), ROOF_DARK = vec3(0.046, 0.060, 0.076), EDGE = vec3(0.352, 0.202, 0.098);     // #8E9A95, #3D464E, #A07C58
const vec3 WALL = vec3(0.034, 0.047, 0.060);    // #566268, #343D45
void main() {
  vec4 paint = clamp(vPaint, 0.0, 1.0); vec3 tint = clamp(vTint, 0.0, 4.0), N = normalize(vN); if (!gl_FrontFacing) N = -N; float dist = distance(cameraPosition, vWP);
  bool ground = vLayer == 11 || vLayer == 12 || vLayer == 6, isHouse = vHouse.x > 0.5, stone = vLayer == 10 || vLayer == 23;
  vec4 brush = kBrush(N.y > 0.55 && !isHouse ? vWP.xz : vUvM * vec2(0.6, 1.6), dist);
  vec4 f = uLayerFlat[vLayer]; vec3 alb = f.w > 0.5 ? f.rgb : textureLod(uPaintAlbedo, vec3(vUvM * uLayerInfo[vLayer].x, float(vLayer)), 8.0).rgb; alb *= tint;
  float la = max(kLuma(alb), 0.004), top = smoothstep(0.25, 0.55, N.y);
  float warm = 0.0, glint = 0.0; vec3 lit_ = vec3(0.0);
  if (isHouse) {   // slate, rust and timber keep a breath of their hue; every gable has one pale and one dark side
    float own = vHouse.y; vec3 hue = max(mix(vec3(1.0), alb / la, own > 0.80 ? 0.9 : 0.55), 0.25); hue = mix(hue, vec3(1.0), 0.6 * smoothstep(0.93, 0.99, N.y));
    warm = smoothstep(0.10, 0.34, kLuma(townLamp(vWP.xz, 4.2)));                 // a light pool within about eight metres
    float side = smoothstep(-0.03, 0.03, dot(N.xz, vec2(-0.64, 0.77)) + (brush.r - 0.5) * 0.03), lid = smoothstep(0.93, 0.99, N.y);
    vec3 roof = mix(ROOF_DARK, ROOF_PALE, mix(side, 0.42, lid)) * 0.94 * mix(0.75, 1.0, warm) * (0.62 + 0.38 * fract(own * 7.7));
    roof *= mix(vec3(1.07, 0.99, 0.89), vec3(0.94, 1.0, 1.08), fract(own * 3.1));
    float pick = fract(own * 5.77 + 0.13);                                        // every house has its own covering: slate, rusty tin, violet slate, clay, old shingle
    vec3 cover = pick < 0.28 ? vec3(0.74, 1.02, 1.18) : pick < 0.54 ? vec3(1.72, 0.80, 0.50) : pick < 0.69 ? vec3(1.06, 0.84, 1.28) : pick < 0.84 ? vec3(1.42, 0.98, 0.56) : vec3(1.0);
    roof *= mix(cover, vec3(1.0), 0.35 * lid);
    // what a painter puts on a roof: broad courses with loose shadows, sheets in other colours, a broken light ridge, here and there a lit skylight.
    // paint.g runs from 0.9 at the eave to 0 at the ridge, so rise is the way up the slope; everything is held wider than two pixels.
    float rise = 1.0 - paint.g / 0.9, step_ = fwidth(rise), px = 1.0 / max(step_, 1e-4), slope = step(1e-4, step_) * top * smoothstep(4.0, 8.0, px);
    if (slope > 0.0) {
      float rows = own < 0.45 ? 2.0 : 3.0, wave = (brush.r - 0.5) * 0.9 / rows * 0.35, at = clamp(rise + wave, 0.0, 0.999) * rows, row = floor(at), low = fract(at);
      float wide = 1.5 + 1.3 * fract(own * 9.1), u = vUvM.x / wide + own * 17.0 + row * 0.37 + (brush.b - 0.5) * 0.12; vec2 id = vec2(floor(u), row);
      vec3 h = fract(sin(vec3(dot(id, vec2(12.99, 78.23)), dot(id, vec2(39.35, 11.13)), dot(id, vec2(73.16, 52.24))) + own * 41.0) * 4375.5);
      roof *= mix(1.0, 0.74 + 0.50 * h.x, slope);                                                                                           // sheets and rows of tiles, each its own tone
      vec3 patch_ = h.z < 0.35 ? vec3(1.75, 0.86, 0.50) : h.z < 0.65 ? vec3(0.66, 1.12, 1.08) : vec3(1.36, 1.26, 1.04); roof *= mix(vec3(1.0), patch_ / max(cover, vec3(0.4)) * 1.12, step(0.86, h.y) * slope * 0.8);   // mended
      float lip = (1.0 - smoothstep(1.6, 2.6, low / rows * px)) * step(0.5, row) * step(0.34, h.x + (brush.g - 0.5) * 0.6); roof *= 1.0 - 0.58 * lip * slope;     // shadow under the lip of a course, not everywhere
      float ridge = (1.0 - smoothstep(1.5, 2.5, (1.0 - rise) * px)) * smoothstep(0.34, 0.44, kNoise2(vec2(vUvM.x * 0.55 + own * 60.0, own * 9.0))) ; roof = mix(roof, max(roof * 2.3, ROOF_PALE * 0.85), ridge * slope * 0.9);
      float su = fract(vUvM.x / 4.6 + own * 5.3), sid = fract(sin(floor(vUvM.x / 4.6 + own * 5.3) * 7.7 + own * 311.0) * 917.3);                      // skylights: one window of 1.1 m on every eighth bay
      vec2 sky_ = abs(vec2((su - 0.5) * 4.6, (rise - 0.50) * px * length(fwidth(vWP)) * 0.75)) - vec2(0.55, 0.42); float pane_ = max(sky_.x, sky_.y);
      if (sid > 0.88 && slope > 0.5) { roof = mix(roof, ROOF_DARK * 0.45, 1.0 - smoothstep(0.22, 0.42, pane_)); lit_ = vec3(1.0, 0.50, 0.17) * (0.14 + 0.30 * fract(sid * 37.0)) * (0.7 + 0.6 * brush.g) * (1.0 - smoothstep(-0.10, 0.10, pane_)); }
    }
    bool chimney = (vLayer == 26 || vLayer == 16) && N.y > 0.6;
    alb = mix(WALL, roof, top) * hue; alb *= min(1.0, 0.215 / max(kLuma(alb), 1e-3));   // no roof is ever white
    if (vLayer == 27) alb = mix(vec3(0.050, 0.125, 0.112), vec3(0.150, 0.300, 0.255), smoothstep(-0.35, 0.65, dot(N.xz, vec2(-0.64, 0.77)))) * (0.8 + 0.4 * brush.g);   // the copper dome of the bath
    if (chimney || (stone && paint.g > 0.95)) alb = ROOF_PALE * mix(0.52, 0.95, top);
    if (top > 0.5 && kLuma(tint) < 0.05) alb = roof * 0.62;                       // the short shadow of a chimney
    if (stone && top > 0.5) alb = ROOF_PALE * 0.72;                               // ridge stones and lids
    glint = top * smoothstep(0.80, 0.90, paint.g + (brush.g - 0.5) * 0.10);
    alb = mix(alb, mix(ROOF_PALE * 0.9, EDGE, warm), glint * (vLayer == 16 ? 0.0 : 1.0));
  } else if (vLayer == 11) alb = mix(alb, vec3(0.115, 0.135, 0.140), 0.7);      // streets and squares
  else if (vLayer == 6) alb = vec3(0.046, 0.062, 0.068);                        // steep earth beyond the town
  else if (vLayer == 12) alb = vec3(0.036, 0.050, 0.054) + alb * 0.3;          // mud between the houses
  else if (stone) alb *= 1.05;
  else if (vLayer == 19) { alb = mix(alb, vec3(la), 0.25) * mix(0.62, 1.3, smoothstep(0.10, 0.34, kLuma(townLamp(vWP.xz, 4.2)))) + 0.01; alb *= min(1.0, 0.20 / max(kLuma(alb), 1e-3));
    if (N.y > 0.35) { float w = 1.45, e = max(fwidth(vUvM.x) / w, 1e-3), f_ = abs(fract(vUvM.x / w + 0.25) - 0.5) - 0.25; alb = mix(alb, vec3(0.255, 0.215, 0.140) * mix(0.62, 1.0, kLuma(alb) * 5.0), smoothstep(-e, e, f_) * (1.0 - smoothstep(0.28, 0.5, e))); } }                                // awnings are the colour spots of the squares
  else if (vLayer == 21) alb = mix(vec3(0.030, 0.062, 0.050), vec3(0.075, 0.120, 0.062), smoothstep(-0.2, 0.7, N.y - 0.45 * N.x));   // yard trees: dark clumps with a pale cap
  alb *= 0.80 + 0.42 * brush.g;

  // cool light from the opening above, in three steps, so that both slopes of a roof differ
  float q = dot(N, normalize(vec3(-0.50, 0.62, 0.60))) + (brush.r - 0.5) * 0.14;
  float high = textureLod(uTownSun, townUv(vWP.xz), 0.0).b * 20.0 * townMap(vWP.xz), shade = smoothstep(-0.8, 0.5, high - vWP.y + (brush.r - 0.5)) * smoothstep(0.2, 1.2, high);    // the houses to the south-west stand in the light
  float tone = isHouse && top > 0.5 ? 0.86 : 0.34 + 0.36 * smoothstep(0.20, 0.34, q) + 0.46 * smoothstep(0.72, 0.86, q);
  float built = textureLod(uTownSun, townUv(vWP.xz), 0.0).g * townMap(vWP.xz);
  float ao = mix(0.45, 1.0, paint.r) * (ground ? 1.0 - 0.72 * built : 1.0) * (N.y < 0.3 && isHouse ? 0.75 + 0.05 * min(vWP.y, 9.0) : 1.0);
  tone *= 1.0 - 0.46 * shade; vec3 c = alb * vec3(0.62, 0.92, 1.0) * tone * ao * 0.62;

  // lamps: they lie on streets, climb the walls and catch the eaves
  vec2 torn = (brush.ba - 0.5) * 1.6; vec3 lamp;
  if (top < 0.5 && !ground) lamp = townLamp(vWP.xz + normalize(N.xz + 1e-4) * 1.7, 1.0) * exp(-max(vWP.y - 2.5, 0.0) * 0.16) * 1.5;
  else if (isHouse) { vec3 r = max(townLamp(vWP.xz + N.xz * 1.4 + torn * 0.5, 2.4) - 0.02, 0.0); lamp = r * (0.75 + 0.9 * brush.r); }
  else lamp = townLamp(vWP.xz + torn * 0.6, 0.5) * exp(-max(vWP.y - 3.0, 0.0) * 0.12) * (0.62 + 0.76 * brush.g);
  c += (alb * 0.95 + 0.028) * lamp * 2.5 * mix(0.6, 1.0, ao) + lit_;

  // evening sun: the open hand stands in it and throws its shadow over the square behind
  bool hand = distance(vWP.xz, vec2(-2.0, 80.0)) < 15.0 && vWP.y > 1.2;
  float sun = hand ? smoothstep(6.0, 14.0, vWP.y) * 0.55 : townSun(vWP + vec3(torn.x, 0.0, torn.y) * 0.5, 0.0);
  float ndl = dot(N, normalize(vec3(-0.08, 1.0, 1.25))) + (brush.r - 0.5) * 0.16;
  sun *= smoothstep(0.04, 0.30, ndl) * 0.62 + smoothstep(0.55, 0.78, ndl) * 0.38;
  c += (alb * 0.8 + 0.02) * vec3(1.0, 0.62, 0.27) * sun * 1.35;      // warm and quiet: the main street stays the brightest thing in town

  if (vLayer == 28) c = mix(c, tint * tint * vec3(1.5, 1.2, 0.9), smoothstep(0.10, 0.45, max(tint.r, max(tint.g, tint.b))));
  c = townAir(clamp(c, 0.0, 24.0), vWP);
  float away = distance(vWP.xz, vec2(0.0, 150.0));
#ifdef RUIN
  {   // the old city stands in the mist: strongest at its broken crown, gone at its foot; the sides that look at the opening hold a little light
    vec3 mist = kFog(vec3(0.0), vWP), dark = vec3(0.013, 0.019, 0.030); float rise = 1.0 - paint.a, nearby = 1.0 - smoothstep(118.0, 150.0, away);
    float k = mix(0.52, 0.60, nearby) * mix(0.10, 1.0, smoothstep(0.05, 0.62, rise)) * (0.78 + 0.44 * paint.b) * (0.86 + 0.28 * brush.g), lit = smoothstep(0.35, 0.72, q) * mix(0.4, 1.0, paint.r) * (0.7 + 0.6 * paint.b);
    c = mix(mist, dark * (1.0 + 1.2 * paint.g), k) + mist * lit * mix(0.62, 0.85, nearby) * smoothstep(0.0, 0.5, rise) + c * nearby * 0.35;
    c = mix(c, mist + dark * 0.4 * (kFog(vec3(1.0), vWP) - mist), townCloud());
  }
#else
  if (ground) {   // the empty slopes: wide strokes, and violet where no light of the town arrives
    float far = smoothstep(116.0, 170.0, away); vec4 wide = kBrush(vWP.xz * 0.5, dist); float n = kNoise2(vWP.xz * 0.016 + 3.7);
    c *= mix(1.0, 0.80 + 0.26 * n + 0.22 * (wide.g - 0.5), far); c = mix(c, vec3(0.027, 0.019, 0.078) + c * 0.35, far * smoothstep(0.30, 0.80, n * 0.55 + (away - 116.0) / 190.0) * 0.55);
  }
#endif
  outColor = vec4(c, 1.0);
}`;

export class FromAbove {
  readonly uniforms = { uTownLight: { value: new Texture() }, uTownSun: { value: new Texture() }, uTownBox: { value: new Vector4(0, 0, 1, 1) } };
  private material: ShaderMaterial | null = null;
  private cloth: ShaderMaterial | null = null;
  private ruin: ShaderMaterial | null = null;
  private readonly meshes: Mesh[] = [];
  private readonly low: Material[] = [];
  private readonly ruins = new Set<Mesh>();
  high = false;

  async load(ctx: Ctx, centre: readonly [number, number]): Promise<void> {
    const read = async (path: string): Promise<Texture> => {
      const bitmap = await createImageBitmap(new Blob([await ctx.assets.bytes(path)], { type: 'image/png' }), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' });
      const t = new Texture(bitmap); t.flipY = false; t.colorSpace = NoColorSpace; t.minFilter = LinearMipmapLinearFilter; t.magFilter = LinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
    };
    [this.uniforms.uTownLight.value, this.uniforms.uTownSun.value] = await Promise.all([read(LIGHT), read(SUN)]);
    this.uniforms.uTownBox.value.set(centre[0] - 150, centre[1] - 150, 300, 300);
  }

  /** Every painted thing that stands in the basin takes part, whoever made it. */
  ready(ctx: Ctx): void {
    this.material = ctx.materials.createShader({ name: 'town-from-above', vertex: VERT, fragment: `${TOWN_GLSL}\n${FRAG}`, uniforms: this.uniforms });
    this.cloth = ctx.materials.createShader({ name: 'town-cloth-from-above', vertex: VERT, fragment: `${TOWN_GLSL}\n${FRAG}`, uniforms: this.uniforms, doubleSided: true });
    this.ruin = ctx.materials.createShader({ name: 'town-ruin-from-above', vertex: VERT, fragment: `#define RUIN 1\n${TOWN_GLSL}\n${FRAG}`, uniforms: this.uniforms });
    const box = new Box3(), size = new Vector3(), surface = ctx.materials.surface;
    ctx.scene.updateMatrixWorld();
    ctx.scene.traverse((o: Object3D) => {
      const m = o as Mesh; if (!m.isMesh || (m.material !== surface && m.material !== ctx.materials.cloth)) return;
      const ruin = m.name.startsWith('UND_Ruin') || !!m.parent?.name.startsWith('UND_Ruin'); if (ruin) this.ruins.add(m);
      if (!ruin && !m.name.startsWith('UND_City') && !m.name.startsWith('UND_Lamp')) { box.setFromObject(m); box.getSize(size); if (box.isEmpty() || box.max.y > 75 || box.min.y > 40) return; }
      this.meshes.push(m); this.low.push(m.material as Material);
    });
  }

  update(ctx: Ctx): void {
    const want = ctx.camera.position.y > HIGH; if (want === this.high || !this.material) return;
    this.high = want; for (let i = 0; i < this.meshes.length; i++) this.meshes[i].material = !want ? this.low[i] : this.low[i] === ctx.materials.cloth ? this.cloth! : this.ruins.has(this.meshes[i]) ? this.ruin! : this.material;
  }
}
