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
vec3 townLamp(vec2 xz, float lod) { vec3 v = textureLod(uTownLight, townUv(xz), lod).rgb; v *= v * 4.0; return v / (1.0 + 0.55 * kLuma(v)); }
/** Sun at a point: follow the ray down to the ground, where the shadow of the hand was painted. */
float townSun(vec3 wp, float lod) { return textureLod(uTownSun, townUv(wp.xz + vec2(0.08, -1.35) * wp.y), lod).r; }
/** Less haze over the middle of the town than elsewhere. The rest, sheets of mist and cloud included, is the shared air. */
vec3 townAir(vec3 c, vec3 wp) {
  vec3 full = kFog(c, wp), air = kFog(vec3(0.0), wp), pass = max(kFog(vec3(1.0), wp) - air, 0.0);
  float near = 1.0 - smoothstep(80.0, 160.0, distance(wp.xz, vec2(0.0, 112.0)));
  air *= min(1.0, 0.030 / max(kLuma(air), 1e-4)) * 0.8 + 0.12;     // a veil, never a lid: roofs and streets stay readable whatever the weather does
  return mix(full, c * min(pass * 1.7, vec3(2.1)) + air, near);
}
`;

const VERT = /* glsl */ `
in vec4 aPaint; in vec4 aTint;
out vec3 vWP; centroid out vec3 vN; out vec2 vUvM; centroid out vec4 vPaint; centroid out vec3 vTint; flat out int vLayer; flat out vec2 vHouse;
void main() {
  mat4 M = modelMatrix; vHouse = vec2(0.0);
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
const vec3 ROOF = vec3(0.093, 0.122, 0.138), WALL = vec3(0.034, 0.047, 0.060);    // #566268, #343D45
void main() {
  vec4 paint = clamp(vPaint, 0.0, 1.0); vec3 tint = clamp(vTint, 0.0, 4.0), N = normalize(vN); if (!gl_FrontFacing) N = -N; float dist = distance(cameraPosition, vWP);
  bool ground = vLayer == 11 || vLayer == 12, isHouse = vHouse.x > 0.5, stone = vLayer == 10 || vLayer == 23;
  vec4 brush = kBrush(N.y > 0.55 && !isHouse ? vWP.xz : vUvM * vec2(0.6, 1.6), dist);
  vec4 f = uLayerFlat[vLayer]; vec3 alb = f.w > 0.5 ? f.rgb : textureLod(uPaintAlbedo, vec3(vUvM * uLayerInfo[vLayer].x, float(vLayer)), 8.0).rgb; alb *= tint;
  float la = max(kLuma(alb), 0.004), top = smoothstep(0.25, 0.55, N.y);
  if (isHouse) {   // slate, rust and timber keep their hue, but every roof is lighter than every wall
    float own = vHouse.y; vec3 hue = max(mix(vec3(1.0), alb / la, 0.95), 0.25);
    alb = mix(WALL, ROOF * (0.62 + 0.85 * own * own), top) * hue;
  } else if (vLayer == 11) alb = mix(alb, vec3(0.115, 0.135, 0.140), 0.7);      // streets and squares
  else if (vLayer == 12) alb = vec3(0.036, 0.050, 0.054) + alb * 0.3;          // mud between the houses
  else if (stone) alb *= 1.05;
  else if (vLayer == 19) alb = alb * 1.3 + 0.01;                                // awnings are the colour spots of the squares
  alb *= 0.80 + 0.42 * brush.g;

  // cool light from the opening above, in three steps, so that both slopes of a roof differ
  float q = dot(N, normalize(vec3(-0.50, 0.62, 0.60))) + (brush.r - 0.5) * 0.14;
  float tone = 0.34 + 0.36 * smoothstep(0.20, 0.34, q) + 0.46 * smoothstep(0.72, 0.86, q);
  float built = textureLod(uTownSun, townUv(vWP.xz), 0.0).g;
  float ao = mix(0.45, 1.0, paint.r) * (ground ? 1.0 - 0.72 * built : 1.0) * (N.y < 0.3 && isHouse ? 0.75 + 0.05 * min(vWP.y, 9.0) : 1.0);
  vec3 c = alb * vec3(0.62, 0.92, 1.0) * tone * ao * 0.62;

  // lamps: they lie on streets, climb the walls and catch the eaves
  vec2 torn = (brush.ba - 0.5) * 1.6; vec3 lamp;
  if (top < 0.5 && !ground) lamp = townLamp(vWP.xz + normalize(N.xz + 1e-4) * 1.7, 1.0) * exp(-max(vWP.y - 2.5, 0.0) * 0.16) * 1.5;
  else if (isHouse) { vec3 r = max(townLamp(vWP.xz + N.xz * 1.4 + torn * 0.5, 2.4) - 0.02, 0.0); lamp = r * (0.75 + 0.9 * brush.r); }
  else lamp = townLamp(vWP.xz + torn * 0.6, 0.5) * exp(-max(vWP.y - 3.0, 0.0) * 0.12) * (0.62 + 0.76 * brush.g);
  c += (alb * 0.95 + 0.028) * lamp * 2.5 * mix(0.6, 1.0, ao);

  // evening sun: the open hand stands in it and throws its shadow over the square behind
  bool hand = distance(vWP.xz, vec2(-2.0, 80.0)) < 15.0 && vWP.y > 1.2;
  float sun = hand ? smoothstep(6.0, 14.0, vWP.y) * 0.55 : townSun(vWP + vec3(torn.x, 0.0, torn.y) * 0.5, 0.0);
  float ndl = dot(N, normalize(vec3(-0.08, 1.0, 1.25))) + (brush.r - 0.5) * 0.16;
  sun *= smoothstep(0.04, 0.30, ndl) * 0.62 + smoothstep(0.55, 0.78, ndl) * 0.38;
  c += (alb * 0.8 + 0.02) * vec3(1.0, 0.62, 0.27) * sun * 1.35;      // warm and quiet: the main street stays the brightest thing in town

  if (vLayer == 28) c = mix(c, tint * tint * vec3(1.5, 1.2, 0.9), smoothstep(0.10, 0.45, max(tint.r, max(tint.g, tint.b))));
  outColor = vec4(townAir(clamp(c, 0.0, 24.0), vWP), 1.0);
}`;

export class FromAbove {
  readonly uniforms = { uTownLight: { value: new Texture() }, uTownSun: { value: new Texture() }, uTownBox: { value: new Vector4(0, 0, 1, 1) } };
  private material: ShaderMaterial | null = null;
  private cloth: ShaderMaterial | null = null;
  private readonly meshes: Mesh[] = [];
  private readonly low: Material[] = [];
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
    const box = new Box3(), size = new Vector3(), surface = ctx.materials.surface;
    ctx.scene.updateMatrixWorld();
    ctx.scene.traverse((o: Object3D) => {
      const m = o as Mesh; if (!m.isMesh || (m.material !== surface && m.material !== ctx.materials.cloth)) return;
      if (!m.name.startsWith('UND_City') && !m.name.startsWith('UND_Lamp')) { box.setFromObject(m); box.getSize(size); if (box.isEmpty() || box.max.y > 75 || box.min.y > 40) return; }
      this.meshes.push(m); this.low.push(m.material as Material);
    });
  }

  update(ctx: Ctx): void {
    const want = ctx.camera.position.y > HIGH; if (want === this.high || !this.material) return;
    this.high = want; for (let i = 0; i < this.meshes.length; i++) this.meshes[i].material = !want ? this.low[i] : this.low[i] === ctx.materials.cloth ? this.cloth! : this.material;
  }
}
