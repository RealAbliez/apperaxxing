/** Frame pipeline: HDR scene with depth, ambient occlusion, bloom, one grading and tone-mapping step, anti-aliasing. */
import {
  DepthFormat, DepthTexture, FloatType, HalfFloatType, LinearFilter, LinearSRGBColorSpace, Matrix4, NearestFilter, NoToneMapping, PerspectiveCamera,
  RGBAFormat, Scene, UnsignedByteType, Vector2, Vector3, Vector4, WebGLRenderTarget, type WebGLRenderer,
} from 'three';
import type { QualitySettings } from '../../core/quality';
import type { SharedUniforms } from '../../core/uniforms';
import { hex } from '../../core/uniforms';
import { ATMO2 } from './glsl';
import { K_TONE } from './look';
import { AirMarch } from './march';
import { DEPTH_FUNCS, Pass } from './pass';

/** To compare: ?brush=0 without the brush step, ?aa=old with the short edge smoothing, ?rim=0 without light on silhouettes. */
const AA_OLD = new URLSearchParams(location.search).get('aa') === 'old', AA_OFF = new URLSearchParams(location.search).get('aa') === 'off', RIM_OFF = new URLSearchParams(location.search).get('rim') === '0';
const BRUSH_OFF = new URLSearchParams(location.search).get('brush') === '0';

export class FramePipeline {
  private main!: WebGLRenderTarget; private ao!: WebGLRenderTarget; private aoB!: WebGLRenderTarget; private ldr!: WebGLRenderTarget; private brushed: WebGLRenderTarget | null = null;
  private readonly down: WebGLRenderTarget[] = []; private readonly up: WebGLRenderTarget[] = [];
  private readonly aoPass: Pass; private readonly aoBlur: Pass; private readonly downPass: Pass; private readonly upPass: Pass;
  private readonly composite: Pass; private readonly aa: Pass; private readonly edges: Pass; private readonly brush: Pass;
  readonly march: AirMarch;
  private size = new Vector2(1, 1); private msaa = -1; private readonly invProj = { value: new Matrix4() };
  private readonly black: WebGLRenderTarget; private depthCopy!: WebGLRenderTarget;
  readonly grade = {
    uExposure: { value: 1 },
    uLift: { value: new Vector3(0.012, 0.012, 0.022) }, uGamma: { value: new Vector3(1, 1, 1) }, uGain: { value: new Vector3(1, 1, 1) },
    uSaturation: { value: 1.08 }, uContrast: { value: 1.04 }, uVignette: { value: 0.28 }, uBloom: { value: 0.16 }, uAoTint: { value: hex('#5A4A78') }, uAoAmount: { value: 0.85 },
    /** Colour and strength of the picture's corners. */
    uCorner: { value: new Vector4(0.18, 0.145, 0.286, 0) },
  };

  /** Thin light along silhouettes: direction on the screen, width in pixels at 1080 lines, strength; and its colour. */
  readonly rim = { uRim: { value: new Vector4(0, 1, 2.5, 0) }, uRimCol: { value: new Vector3() } };

  constructor(private readonly renderer: WebGLRenderer, private readonly U: SharedUniforms) {
    renderer.toneMapping = NoToneMapping;             // the single tone-mapping step lives in the composite pass
    renderer.outputColorSpace = LinearSRGBColorSpace; // the composite pass encodes to sRGB itself, exactly once
    this.black = new WebGLRenderTarget(1, 1);
    const texel = { value: new Vector2() };
    this.aoPass = new Pass('ao', /* glsl */ `${DEPTH_FUNCS}
      uniform mat4 uProj;
      float ign(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715)))); }
      void main() {
        vec3 p = viewPos(vUv); if (-p.z > 900.0) { outColor = vec4(1.0); return; }
        vec3 r1 = viewPos(vUv + vec2(uTexel.x, 0.0)) - p, r2 = p - viewPos(vUv - vec2(uTexel.x, 0.0));
        vec3 u1 = viewPos(vUv + vec2(0.0, uTexel.y)) - p, u2 = p - viewPos(vUv - vec2(0.0, uTexel.y));
        vec3 dx = abs(r1.z) < abs(r2.z) ? r1 : r2, dy = abs(u1.z) < abs(u2.z) ? u1 : u2;
        vec3 n = normalize(cross(dx, dy));
        float R = clamp(-p.z * 0.045, 0.35, 3.2);               // world radius grows with distance: painterly, broad occlusion
        float rs = R * uProj[1][1] / -p.z * 0.5;
        float a0 = ign(gl_FragCoord.xy) * 6.2831853, occ = 0.0;
        for (int i = 0; i < 12; i++) {
          float f = (float(i) + 0.5) / 12.0, a = a0 + float(i) * 2.3999632;
          vec2 o = vec2(cos(a) * uTexel.x / uTexel.y, sin(a)) * sqrt(f) * rs;
          vec3 q = viewPos(vUv + o) - p;
          float d = length(q);
          occ += max(dot(n, q / max(d, 1e-4)) - 0.12, 0.0) * smoothstep(R * 1.4, R * 0.25, d);
        }
        outColor = vec4(clamp(1.0 - occ / 12.0 * 2.6, 0.0, 1.0), clamp(-p.z / 900.0, 0.0, 1.0), 0.0, 1.0);
      }`, { tDepth: { value: null }, uInvProj: this.invProj, uProj: { value: new Matrix4() }, uTexel: texel });
    this.aoBlur = new Pass('ao-blur', /* glsl */ `
      uniform sampler2D tAO; uniform vec2 uDir;
      void main() {
        vec2 c = texture(tAO, vUv).rg; float s = c.r, w = 1.0;
        for (int i = -3; i <= 3; i++) { if (i == 0) continue; vec2 q = texture(tAO, vUv + uDir * float(i)).rg; float k = exp(-float(i * i) * 0.12) * step(abs(q.g - c.g), 0.0015 + c.g * 0.05); s += q.r * k; w += k; }
        outColor = vec4(s / w, c.g, 0.0, 1.0);
      }`, { tAO: { value: null }, uDir: { value: new Vector2() } });
    this.downPass = new Pass('bloom-down', /* glsl */ `
      uniform sampler2D tSrc; uniform vec2 uTexel; uniform float uFirst;
      vec3 s(vec2 o) { vec3 c = texture(tSrc, vUv + o * uTexel).rgb; return min(c, vec3(40.0)); }
      void main() {
        vec3 c = s(vec2(0.0)) * 0.125 + (s(vec2(-2, 2)) + s(vec2(2, 2)) + s(vec2(-2, -2)) + s(vec2(2, -2))) * 0.03125
          + (s(vec2(0, 2)) + s(vec2(-2, 0)) + s(vec2(2, 0)) + s(vec2(0, -2))) * 0.0625 + (s(vec2(-1, 1)) + s(vec2(1, 1)) + s(vec2(-1, -1)) + s(vec2(1, -1))) * 0.125;
        if (uFirst > 0.5) { float l = max(c.r, max(c.g, c.b)); c *= smoothstep(0.9, 2.4, l) ; }
        outColor = vec4(c, 1.0);
      }`, { tSrc: { value: null }, uTexel: { value: new Vector2() }, uFirst: { value: 0 } });
    this.upPass = new Pass('bloom-up', /* glsl */ `
      uniform sampler2D tSrc, tBase; uniform vec2 uTexel;
      void main() {
        vec3 c = vec3(0.0); const vec3 k = vec3(1.0, 2.0, 1.0);
        for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) c += texture(tSrc, vUv + vec2(x, y) * uTexel).rgb * k[x + 1] * k[y + 1];
        outColor = vec4(c / 16.0 + texture(tBase, vUv).rgb, 1.0);
      }`, { tSrc: { value: null }, tBase: { value: null }, uTexel: { value: new Vector2() } });
    this.march = new AirMarch(U);
    this.composite = new Pass('composite', /* glsl */ `
      ${DEPTH_FUNCS} uniform sampler2D tAir; uniform float uAir;
      /** Light in the air, brought up from low resolution without bleeding over silhouettes. */
      vec3 airLight() {
        float z = -viewPos(vUv).z; vec2 size = vec2(textureSize(tAir, 0)), p = vUv * size - 0.5, f = fract(p); ivec2 i = ivec2(floor(p)), hi = ivec2(size) - 1; vec4 s = vec4(0.0);
        for (int k = 0; k < 4; k++) { ivec2 o = ivec2(k & 1, k >> 1); vec4 q = texelFetch(tAir, clamp(i + o, ivec2(0), hi), 0); vec2 b = mix(1.0 - f, f, vec2(o)); float w = b.x * b.y / (0.02 + abs(q.a - z) / z); s += vec4(q.rgb, 1.0) * w; }
        return s.rgb / max(s.a, 1e-5);
      }
      uniform sampler2D tColor, tAO, tBloom; uniform float uExposure, uSaturation, uContrast, uVignette, uBloom, uAoAmount, uWorldMix; uniform vec3 uLift, uGamma, uGain, uAoTint; uniform vec4 uCorner;
      vec3 tone(vec3 x) { // filmic curve with a soft shoulder, hue preserving
        float p = max(x.r, max(x.g, x.b)); vec3 r = x / max(p, 1e-5);
        float t = p * (2.2 * p + 0.34) / (p * (2.05 * p + 0.72) + 0.30);
        r = mix(r, vec3(1.0), pow(clamp((p - 1.2) / 9.0, 0.0, 1.0), 0.7) * 0.75);
        return r * clamp(t, 0.0, 1.0);
      }
      ${K_TONE}
      uniform vec4 uRim; uniform vec3 uRimCol;
      /**
       * 1 on the edge of a thing that stands well in front of what lies behind it, on the side the light comes from. Three steps make a soft slope, because the depth has
       * no smoothed edges. Only broad things take it: bars, posts, poles and single leaves would get an outline, and foliage a row of dots.
       */
      float edgeLight() {
        float z = -viewPos(vUv).z; if (z > 160.0) return 0.0; vec2 o = uRim.xy * uRim.z * uTexel * mix(1.0, 0.65, smoothstep(15.0, 80.0, z));
        float gap = max(1.6, z * 0.12), a = smoothstep(gap, gap * 2.0, -viewPos(vUv + o).z - z); if (a <= 0.0) return 0.0;
        a = (a + smoothstep(gap, gap * 2.0, -viewPos(vUv + o * 0.67).z - z) + smoothstep(gap, gap * 2.0, -viewPos(vUv + o * 0.34).z - z)) / 3.0;
        float broad = min(1.0 - smoothstep(gap * 0.6, gap * 1.2, abs(-viewPos(vUv - o * 3.0).z - z)), 1.0 - smoothstep(gap * 0.6, gap * 1.2, abs(-viewPos(vUv - o * 7.0).z - z)));
        vec3 q = texture(tColor, vUv - o * 2.0).rgb; broad *= 1.0 - smoothstep(0.02, 0.16, (q.g - max(q.r, q.b * 1.15)) / max(q.g, 1e-3));
        return a * a * broad * smoothstep(1.0, 2.5, z) * (1.0 - smoothstep(90.0, 160.0, z));
      }
      void main() {
        vec4 src = texture(tColor, vUv); vec3 c = src.rgb; float ao = texture(tAO, vUv).r;
        float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
        ao = mix(1.0, ao, uAoAmount * (1.0 - smoothstep(1.0, 3.5, l)) * ${ATMO2 ? 'clamp(src.a, 0.0, 1.0)' : '1.0'});   // alpha: how much of the solid picture shows through the clouds
        c *= mix(uAoTint * 1.1, vec3(1.0), ao);
        if (uRim.w > 0.0) { float e = edgeLight() * (1.0 - smoothstep(0.02, 0.20, (c.g - max(c.r, c.b)) / max(c.g, 1e-3))); if (e > 0.0) c += uRimCol * e * uRim.w * (0.35 + 1.3 * min(sqrt(max(dot(c, vec3(0.2126, 0.7152, 0.0722)), 0.0)), 1.0)); }
        if (uAir > 0.0) c += airLight();
        c += texture(tBloom, vUv).rgb * uBloom;
        vec2 q = vUv - 0.5; c *= 1.0 - uVignette * smoothstep(0.12, 0.62, dot(q, q) * 1.35);
        c = ${ATMO2 ? 'kTone' : 'tone'}(c * uExposure);
        c = pow(max(c, 0.0), 1.0 / uGamma) * uGain; c = c + uLift * (1.0 - c);
        float g = dot(c, vec3(0.2126, 0.7152, 0.0722)); c = mix(vec3(g), c, uSaturation); c = clamp(c, 0.0, 1.0);
        // contrast bends around the brightness of lit clouds: shade gets deeper, light gets brighter, nothing is cut off at either end
        float y = max(dot(c, vec3(0.2126, 0.7152, 0.0722)), 1e-4), k = y < 0.42 ? pow(y / 0.42, uContrast) * 0.42 : 1.0 - 0.58 * pow((1.0 - y) / 0.58, uContrast);
        c = clamp(c * (k / y), 0.0, 1.0);
        c = mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c));
        c = mix(c, uCorner.rgb * (0.55 + 0.9 * dot(c, vec3(0.3, 0.59, 0.11))), uCorner.a * smoothstep(0.20, 0.50, dot(q, q)));
        c += (fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))) - 0.5) / 255.0;
        outColor = vec4(c, dot(c, vec3(0.299, 0.587, 0.114)));   // brightness in alpha saves the edge search its sums
      }`, { tColor: { value: null }, tAO: { value: null }, tBloom: { value: null }, tAir: { value: null }, uAir: { value: 0 }, tDepth: { value: null }, uInvProj: this.invProj, uTexel: texel, uWorldMix: U.uWorldMix, ...this.grade, ...this.rim });
    /**
     * Far things as a painter puts them down: every pixel takes the colour of the calmest of the four squares around it (Kuwahara), so joints, leaves and
     * tiles melt into dabs while edges stay. Nothing nearer than 45 m, not the sky. 36 colour reads and one of depth.
     */
    this.brush = new Pass('brush', /* glsl */ `${DEPTH_FUNCS}
      uniform sampler2D tSrc; uniform float uStep;
      void main() {
        vec3 own = texture(tSrc, vUv).rgb; float z = -viewPos(vUv).z, k = smoothstep(45.0, 90.0, z) * (1.0 - step(1500.0, z)) * mix(1.0, 0.35, smoothstep(210.0, 280.0, z));   // beyond that a house is only a few dabs anyway
        if (k <= 0.0) { outColor = vec4(own, dot(own, vec3(0.299, 0.587, 0.114))); return; }
        vec2 px = uTexel * uStep; vec4 sum = vec4(0.0); vec3 M = vec3(0.0), Q = vec3(0.0);
        for (int s = 0; s < 4; s++) {
          vec2 d = vec2(s & 1, s >> 1) * 2.0 - 1.0; vec3 m = vec3(0.0), q = vec3(0.0);
          for (int y = 0; y < 3; y++) for (int x = 0; x < 3; x++) { vec3 c = texture(tSrc, vUv + d * vec2(x, y) * px).rgb; m += c; q += c * c; }
          M += m; Q += q; m /= 9.0; vec3 v = abs(q / 9.0 - m * m); float w = 1.0 / (1e-5 + pow(v.r + v.g + v.b, 2.0)); sum += vec4(m, 1.0) * w;
        }
        M /= 36.0; vec3 V = abs(Q / 36.0 - M * M); float rich = sqrt((V.r + V.g + V.b) / 3.0);   // joints and leaves are faint contrasts and melt; windows, lamps and gold are strong ones and stay
        own = mix(own, sum.rgb / sum.a, k * mix(0.70, 0.10, smoothstep(0.05, 0.13, rich))); outColor = vec4(own, dot(own, vec3(0.299, 0.587, 0.114)));
      }`, { tSrc: { value: null }, tDepth: { value: null }, uInvProj: this.invProj, uTexel: { value: new Vector2() }, uStep: { value: 1 } });
    this.aa = new Pass('fxaa', /* glsl */ `
      uniform sampler2D tSrc; uniform vec2 uTexel;
      float L(vec3 c) { return dot(c, vec3(0.299, 0.587, 0.114)); }
      void main() {
        vec3 m = texture(tSrc, vUv).rgb; float M = L(m);
        float a = L(texture(tSrc, vUv + vec2(-1, -1) * uTexel).rgb), b = L(texture(tSrc, vUv + vec2(1, -1) * uTexel).rgb);
        float c = L(texture(tSrc, vUv + vec2(-1, 1) * uTexel).rgb), d = L(texture(tSrc, vUv + vec2(1, 1) * uTexel).rgb);
        float lo = min(M, min(min(a, b), min(c, d))), hi = max(M, max(max(a, b), max(c, d)));
        if (hi - lo < max(0.05, hi * 0.125)) { outColor = vec4(m, 1.0); return; }
        vec2 dir = vec2(-((a + b) - (c + d)), (a + c) - (b + d));
        dir = clamp(dir / (min(abs(dir.x), abs(dir.y)) + max((a + b + c + d) * 0.03125, 0.0078)), -8.0, 8.0) * uTexel;
        vec3 A = 0.5 * (texture(tSrc, vUv + dir * (1.0 / 3.0 - 0.5)).rgb + texture(tSrc, vUv + dir * (2.0 / 3.0 - 0.5)).rgb);
        vec3 B = A * 0.5 + 0.25 * (texture(tSrc, vUv - dir * 0.5).rgb + texture(tSrc, vUv + dir * 0.5).rgb);
        float lb = L(B); outColor = vec4(lb < lo || lb > hi ? A : B, 1.0);
      }`, { tSrc: { value: null }, uTexel: { value: new Vector2() } });
    /**
     * Edge search (the idea of FXAA 3.11): find the edge a pixel lies on, walk along it both ways to its ends, and move the one colour read by the part of
     * the step that belongs to this pixel. Long, nearly level or upright edges become one clean slope. Calm pixels stop after 5 reads, edge pixels need 14 to 24.
     */
    this.edges = new Pass('edges', /* glsl */ `
      uniform sampler2D tSrc; uniform vec2 uTexel;
      float L(vec2 p) { return textureLod(tSrc, p, 0.0).a; }
      const float STEP[8] = float[8](1.0, 1.0, 1.5, 2.0, 2.0, 2.5, 4.0, 8.0);
      void main() {
        vec4 own = textureLod(tSrc, vUv, 0.0); float M = own.a; vec2 t = uTexel;
        float N = L(vUv + vec2(0.0, t.y)), S = L(vUv - vec2(0.0, t.y)), E = L(vUv + vec2(t.x, 0.0)), W = L(vUv - vec2(t.x, 0.0));
        float hi = max(M, max(max(N, S), max(E, W))), lo = min(M, min(min(N, S), min(E, W))), range = hi - lo;
        #ifdef OFF
        range = 0.0;
        #endif
        if (range < max(0.045, hi * 0.110)) { outColor = vec4(own.rgb, 1.0); return; }
        float NE = L(vUv + t), SW = L(vUv - t), NW = L(vUv + vec2(-t.x, t.y)), SE = L(vUv + vec2(t.x, -t.y));
        float level = abs(NW + SW - 2.0 * W) + 2.0 * abs(N + S - 2.0 * M) + abs(NE + SE - 2.0 * E), upright = abs(NW + NE - 2.0 * N) + 2.0 * abs(W + E - 2.0 * M) + abs(SW + SE - 2.0 * S);
        bool h = level >= upright;
        float a = h ? S : W, b = h ? N : E, ga = abs(a - M), gb = abs(b - M), len = h ? t.y : t.x;
        bool first = ga >= gb; if (first) len = -len;
        float mid = 0.5 * (M + (first ? a : b)), g = 0.25 * max(ga, gb);
        vec2 p = vUv + (h ? vec2(0.0, len * 0.5) : vec2(len * 0.5, 0.0)), along = h ? vec2(t.x, 0.0) : vec2(0.0, t.y), p1 = p - along, p2 = p + along;
        float e1 = L(p1) - mid, e2 = L(p2) - mid; bool d1 = abs(e1) >= g, d2 = abs(e2) >= g;
        for (int i = 1; i < 8 && !(d1 && d2); i++) {
          if (!d1) { p1 -= along * STEP[i]; e1 = L(p1) - mid; d1 = abs(e1) >= g; }
          if (!d2) { p2 += along * STEP[i]; e2 = L(p2) - mid; d2 = abs(e2) >= g; }
        }
        float s1 = h ? vUv.x - p1.x : vUv.y - p1.y, s2 = h ? p2.x - vUv.x : p2.y - vUv.y; bool near = s1 < s2;
        float move = ((near ? e1 : e2) < 0.0) != (M < mid) ? 0.5 - min(s1, s2) / (s1 + s2) : 0.0;
        // single dots, the beads of thin bright lines: melt them into their neighbours
        float mean = (2.0 * (N + S + E + W) + NE + NW + SE + SW) / 12.0, dot_ = clamp(abs(mean - M) / range, 0.0, 1.0); dot_ = dot_ * dot_ * (3.0 - 2.0 * dot_); move = max(move, dot_ * dot_ * 0.62);
        outColor = vec4(textureLod(tSrc, vUv + (h ? vec2(0.0, move * len) : vec2(move * len, 0.0)), 0.0).rgb, 1.0);
      }`, { tSrc: { value: null }, uTexel: { value: new Vector2() } });
  }

  resize(w: number, h: number, q: QualitySettings): void {
    if (this.size.x === w && this.size.y === h && this.msaa === q.msaa) return;
    this.size.set(w, h); this.msaa = q.msaa;
    [this.main, this.depthCopy, this.ao, this.aoB, this.ldr, this.brushed, ...this.down, ...this.up].forEach((t) => { t?.depthTexture?.dispose(); t?.dispose(); });
    this.down.length = this.up.length = 0;
    const depth = new DepthTexture(w, h, FloatType); depth.format = DepthFormat; depth.minFilter = depth.magFilter = NearestFilter;
    this.main = new WebGLRenderTarget(w, h, { type: HalfFloatType, format: RGBAFormat, samples: q.msaa, depthTexture: depth });
    const copy = new DepthTexture(w, h, FloatType); copy.format = DepthFormat; copy.minFilter = copy.magFilter = NearestFilter;
    this.depthCopy = new WebGLRenderTarget(w, h, { type: UnsignedByteType, depthTexture: copy });
    this.renderer.initRenderTarget(this.depthCopy);
    const shared = this.U as SharedUniforms & { uSceneDepth?: { value: unknown } }; if (shared.uSceneDepth) shared.uSceneDepth.value = copy;
    const hw = Math.max(1, w >> 1), hh = Math.max(1, h >> 1);
    const small = () => new WebGLRenderTarget(hw, hh, { type: HalfFloatType, depthBuffer: false });
    this.ao = small(); this.aoB = small();
    this.ldr = new WebGLRenderTarget(w, h, { type: UnsignedByteType, depthBuffer: false, minFilter: LinearFilter, magFilter: LinearFilter });
    this.brushed = q.level === 'low' || BRUSH_OFF ? null : this.ldr.clone();
    for (let i = 0, x = hw, y = hh; i < 6 && x > 8 && y > 8; i++, x >>= 1, y >>= 1) {
      this.down.push(new WebGLRenderTarget(x, y, { type: HalfFloatType, depthBuffer: false }));
      this.up.push(new WebGLRenderTarget(x, y, { type: HalfFloatType, depthBuffer: false }));
    }
    this.march.resize(w, h, q);
    this.U.uResolution.value.set(w, h);
  }

  /** Copies the depth of everything solid while the frame is being drawn, so that clouds and glows can fade softly where they touch it. */
  readonly copyDepth = (): void => {
    const r = this.renderer; if (r.getRenderTarget() !== this.main) return;
    const gl = r.getContext() as WebGL2RenderingContext, get = (t: WebGLRenderTarget) => r.properties.get(t) as { __webglFramebuffer: WebGLFramebuffer; __webglMultisampledFramebuffer?: WebGLFramebuffer };
    const from = get(this.main).__webglMultisampledFramebuffer ?? get(this.main).__webglFramebuffer, { x: w, y: h } = this.size;
    r.state.bindFramebuffer(gl.READ_FRAMEBUFFER, from); r.state.bindFramebuffer(gl.DRAW_FRAMEBUFFER, get(this.depthCopy).__webglFramebuffer);
    gl.blitFramebuffer(0, 0, w, h, 0, 0, w, h, gl.DEPTH_BUFFER_BIT, gl.NEAREST);
    r.state.bindFramebuffer(gl.READ_FRAMEBUFFER, null); r.state.bindFramebuffer(gl.DRAW_FRAMEBUFFER, from);
  };

  render(scene: Scene, camera: PerspectiveCamera, q: QualitySettings): void {
    const r = this.renderer, { x: w, y: h } = this.size;
    r.setRenderTarget(this.main); r.setClearColor(0x000000, 1); r.clear(); r.render(scene, camera);
    this.invProj.value.copy(camera.projectionMatrixInverse);
    const air = ATMO2 ? this.march.render(r, camera, this.main.depthTexture!) : null;
    let aoTex = this.black.texture; let aoAmount = this.grade.uAoAmount.value;
    if (q.ambientOcclusion) {
      const u = this.aoPass.material.uniforms;
      u.uProj.value.copy(camera.projectionMatrix);
      u.tDepth.value = this.main.depthTexture; u.uTexel.value.set(2 / w, 2 / h);
      this.aoPass.render(r, this.ao);
      const b = this.aoBlur.material.uniforms;
      b.tAO.value = this.ao.texture; b.uDir.value.set(2 / w, 0); this.aoBlur.render(r, this.aoB);
      b.tAO.value = this.aoB.texture; b.uDir.value.set(0, 2 / h); this.aoBlur.render(r, this.ao);
      aoTex = this.ao.texture;
    } else aoAmount = 0;
    let bloom = this.black.texture;
    if (q.bloom && this.down.length > 2) {
      const d = this.downPass.material.uniforms; let src = this.main.texture, sx = w, sy = h;
      this.down.forEach((t, i) => { d.tSrc.value = src; d.uTexel.value.set(1 / sx, 1 / sy); d.uFirst.value = i === 0 ? 1 : 0; this.downPass.render(r, t); src = t.texture; sx = t.width; sy = t.height; });
      const u = this.upPass.material.uniforms; let acc = this.down[this.down.length - 1];
      for (let i = this.down.length - 2; i >= 0; i--) { u.tSrc.value = acc.texture; u.tBase.value = this.down[i].texture; u.uTexel.value.set(1 / acc.width, 1 / acc.height); this.upPass.render(r, this.up[i]); acc = this.up[i]; }
      bloom = acc.texture;
    }
    const c = this.composite.material.uniforms; const keep = c.uAoAmount.value;
    c.tColor.value = this.main.texture; c.tAO.value = aoTex; c.tBloom.value = bloom; c.uAoAmount.value = aoAmount;
    this.rim.uRim.value.z = Math.max(2, 3.2 * h / 1080); if (RIM_OFF) this.rim.uRim.value.w = 0;
    c.tAir.value = air ?? this.black.texture; c.uAir.value = air ? 1 : 0; c.tDepth.value = this.main.depthTexture;
    this.composite.render(r, this.ldr); c.uAoAmount.value = keep;
    let picture = this.ldr;
    if (this.brushed) {
      const b = this.brush.material.uniforms; b.tSrc.value = this.ldr.texture; b.tDepth.value = this.main.depthTexture; b.uTexel.value.set(1 / w, 1 / h); b.uStep.value = Math.min(1.5, Math.max(0.6, h / 1080));
      this.brush.render(r, this.brushed); picture = this.brushed;
    }
    const last = q.level === 'low' || AA_OLD ? this.aa : this.edges, a = last.material.uniforms; if (AA_OFF) (last.material.defines.OFF = 1); a.tSrc.value = picture.texture; a.uTexel.value.set(1 / w, 1 / h);
    last.render(r, null);
  }
}
