/** Vertex and fragment programs of the shared painted surface. Owned by the paint agent. */
export const SURFACE_VERT = /* glsl */ `
in vec4 aPaint;
in vec4 aTint;
out vec3 vWP;
out vec3 vN;
out vec2 vUvM;
out vec4 vPaint;
out vec3 vTint;
flat out int vLayer;

void main() {
  mat4 M = modelMatrix;
  #ifdef USE_INSTANCING
    M = modelMatrix * instanceMatrix;
  #endif
  vec4 wp = M * vec4(position, 1.0);
  mat3 R = mat3(M);
  vec3 inv = 1.0 / max(vec3(dot(R[0], R[0]), dot(R[1], R[1]), dot(R[2], R[2])), vec3(1e-8));
  vN = normalize(R * (normal * inv));
  #ifdef KINGDOM_CLOTH
    float phase = fract(dot(M[3].xyz, vec3(0.137, 0.071, 0.193)) + aPaint.b);
    wp.xyz += kWind(wp.xyz, aPaint.a, 0.6, phase);
  #endif
  vWP = wp.xyz;
  vUvM = uv;
  vPaint = aPaint;
  vTint = aTint.rgb;
  vLayer = int(aTint.a * 255.0 + 0.5);
  gl_Position = projectionMatrix * viewMatrix * wp;
}
`;

export const SURFACE_FRAG = /* glsl */ `
in vec3 vWP;
in vec3 vN;
in vec2 vUvM;
in vec4 vPaint;
in vec3 vTint;
flat in int vLayer;
layout(location = 0) out vec4 outColor;
uniform int uDebug;
uniform vec4 uLayerFlat[32];
uniform vec4 uLayerVariety[32];

const int L_GOLD = 5, L_ROCK = 6, L_TURF = 7, L_MUD = 12, L_IRON = 16, L_MOSS = 21, L_BONE = 23, L_STAINED = 25, L_COPPER = 27, L_PANE = 28;

/** Turn a slope painted in texture space into a world normal, without stored tangents. */
vec3 bumped(vec3 n, vec3 dpx, vec3 dpy, vec2 dux, vec2 duy, vec2 slope) {
  vec3 a = cross(dpy, n), b = cross(n, dpx);
  vec3 T = a * dux.x + b * duy.x, B = a * dux.y + b * duy.y;
  float k = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-12));
  return normalize(n + (T * slope.x + B * slope.y) * k);
}

/** Four random numbers per painted stone, plank or tile, different in every repeat of the painting. -1 = no cell here. */
vec4 cellRandom(vec2 t, float layer) {
  vec2 tile = floor(t), size = vec2(textureSize(uPaintData, 0).xy);
  float code = floor(texelFetch(uPaintData, ivec3(ivec2((t - tile) * size), int(layer)), 0).g * 255.0 + 0.5) - 1.0;
  if (code < 0.0) return vec4(-1.0);
  float wrapped = floor(code / 63.0);
  vec4 p = fract(vec4(code - wrapped * 63.0, tile - vec2(mod(wrapped, 2.0), floor(wrapped * 0.5)), layer) * vec4(0.1031, 0.1030, 0.0973, 0.1099));
  p += dot(p, p.wzxy + 33.33);
  return fract((p.xxyz + p.yzzw) * p.zywx);
}

/**
 * Paint without joints is taken from another place of the tile in every region, so the repeat never shows. Regions are about
 * one tile wide, with a wandering outline and a border that brush marks tear over a hand's breadth. t and the result in tiles.
 */
vec2 shuffled(vec2 t, vec2 torn) {
  vec2 q = t * vec2(0.80, 0.4619) + (vec2(kNoise2(t * 1.6 + 3.1), kNoise2(t * 1.6 + 19.4)) - 0.5) * vec2(0.62, 0.36) + torn;   // hexagons, bent
  vec2 a = floor(q + 0.5), b = floor(q) + 0.5;
  vec2 da = (q - a) * vec2(1.0, 1.7321), db = (q - b) * vec2(1.0, 1.7321);
  return t + kHash22((dot(da, da) < dot(db, db) ? a : b) * 2.0 + 41.0);
}

void main() {
  vec3 Ng = normalize(vN);
  #ifdef KINGDOM_CLOTH
    if (!gl_FrontFacing) Ng = -Ng;
  #endif
  vec3 dpx = dFdx(vWP), dpy = dFdy(vWP);
  float dist = distance(cameraPosition, vWP);
  float low = kLow(vWP.y);
  vec4 info = uLayerInfo[vLayer];

  // ---- where on the painting are we: metres in U and V. Rock and statues are projected along their dominant axis.
  vec2 uvM = vUvM, dux = dFdx(vUvM), duy = dFdy(vUvM);
  if (vLayer == L_ROCK || vLayer == L_BONE) {
    vec3 n = abs(Ng) + (kNoise3(vWP * 0.9) - 0.5) * 0.22;         // the seam between projections wanders
    if (n.y > max(n.x, n.z) * 1.15) { uvM = vWP.xz; dux = dpx.xz; duy = dpy.xz; }
    else if (n.x > n.z) { uvM = vWP.zy; dux = dpx.zy; duy = dpy.zy; }
    else { uvM = vWP.xy; dux = dpx.xy; duy = dpy.xy; }
  }
  float k = info.x, layer = float(vLayer);
  vec4 brush = kBrush(uvM, dist);
  if (vLayer == L_ROCK || vLayer == L_BONE || vLayer == L_TURF || vLayer == L_MUD || vLayer == L_MOSS || vLayer == L_GOLD || vLayer == L_IRON || vLayer == L_COPPER)
    uvM = shuffled(uvM * k, (brush.rg - 0.5) * 0.10 * k) / k;
  vec4 tex = textureGrad(uPaintAlbedo, vec3(uvM * k, layer), dux * k, duy * k);
  vec4 data = textureGrad(uPaintData, vec3(uvM * k, layer), dux * k, duy * k);
  vec4 flatCol = uLayerFlat[vLayer];
  if (flatCol.w > 0.5) { tex.rgb = flatCol.rgb; data = vec4(1.0, 0.0, 0.5, 0.5); }

  vec3 paint = tex.rgb;
  float cavity = data.r;
  vec2 slope = (data.ba * 2.0 - 1.0) * 2.0;

  // ---- every stone its own tone, warmth and tilt, until stones are only a few pixels big
  vec3 variety = uLayerVariety[vLayer].xyz;
  vec4 own = vec4(0.0);
  if (variety.x > 0.0) {
    float lod = 0.5 * log2(max(max(dot(dux, dux), dot(duy, duy)) * k * k * 262144.0, 1e-6));
    float seen = 1.0 - smoothstep(1.5, 3.4, lod);
    if (seen > 0.0) {
      vec4 h = cellRandom(uvM * k, layer);
      if (h.x >= 0.0) own = (h * 2.0 - 1.0) * seen;
      paint *= 1.0 + own.x * variety.x + own.y * variety.y * vec3(0.85, 0.0, -1.15);
    }
  }

  // ---- overgrowth: moss creeps out of the joints above, soot and damp settle below
  float grown = 0.0;
  #ifndef KINGDOM_CLOTH
  if (vPaint.a > 0.02 && vLayer != L_MOSS && vLayer != L_TURF) {
    float want = vPaint.a * (0.75 + 0.5 * kSat(Ng.y)) + (1.0 - cavity) * 0.45 * smoothstep(0.02, 0.3, vPaint.a);
    float hold = 0.18 + 0.62 * kNoise2(uvM * 2.3) * 0.6 + 0.42 * brush.r;
    grown = smoothstep(hold - 0.05, hold + 0.05, want);
    if (grown > 0.0) {
      vec2 mu = shuffled(uvM * 0.4, (brush.rg - 0.5) * 0.05);
      vec3 moss = textureGrad(uPaintAlbedo, vec3(mu, float(L_MOSS)), dux * 0.4, duy * 0.4).rgb;
      vec4 md = textureGrad(uPaintData, vec3(mu, float(L_MOSS)), dux * 0.4, duy * 0.4);
      vec3 grime = mix(paint * vec3(0.42, 0.47, 0.50), vec3(0.030, 0.052, 0.036), 0.45 * brush.g);
      paint = mix(paint, mix(moss, grime, low), grown * mix(0.96, 0.72, low));
      slope = mix(slope, (md.ba * 2.0 - 1.0) * 2.0, grown * (1.0 - low));
      cavity = mix(cavity, md.r, grown * (1.0 - low));
    }
  }
  #endif

  vec3 albedo = paint * vTint;

  // ---- strokes at every distance: close by the texture's own strokes do the work, far away the big ones take over
  float far = smoothstep(4.0, 60.0, dist);
  vec2 wall = kPlanar(vWP, Ng);
  float wash = kNoise2(wall * 0.11) * 0.65 + kNoise2(wall * 0.031 + 7.7) * 0.35 - 0.5;
  albedo *= 1.0 + (vPaint.b - 0.5) * 0.14 + wash * 0.22 + (brush.g - 0.5) * mix(0.05, 0.17, far);
  albedo = mix(albedo, albedo * vec3(1.06, 0.99, 0.90), kSat(wash * 2.2));
  albedo = mix(albedo, albedo * vec3(0.94, 0.985, 1.09), kSat(-wash * 2.2));

  // ---- painted edge light: broken, warm, 1-2 cm wide close by and never thinner than about a pixel
  float eg = vPaint.g;
  if (eg > 0.05) {
    float spread = kSat(fwidth(eg) * 1.4);
    float line = smoothstep(mix(0.52, 0.10, spread), mix(0.80, 0.55, spread), eg);
    float raw = vLayer == L_ROCK || vLayer == L_BONE ? 1.0 : 0.0;       // chiselled and grown shapes: fewer, warmer touches than dressed stone
    line *= smoothstep(0.24, 0.50, brush.g * 0.75 + brush.r * 0.25 - raw * 0.13) * (1.0 - grown);
    vec3 body = textureLod(uPaintAlbedo, vec3(uvM * k, layer), 6.0).rgb * vTint;
    vec3 lit = mix(body, vec3(kLuma(body)), 0.10) * 1.42 + mix(vec3(0.040, 0.032, 0.020), vec3(0.075, 0.046, 0.018), raw) * (1.0 - 0.6 * low);
    albedo = mix(albedo, min(lit, vec3(0.92)), line * 0.80);
    cavity = mix(cavity, 1.0, line);
  }

  KSurface s;
  s.albedo = albedo;
  s.Ng = Ng;
  float relief = 1.0 - smoothstep(14.0, 70.0, dist);
  vec3 N = relief > 0.0 ? bumped(Ng, dpx, dpy, dux, duy, slope * relief) : Ng;
  if (own.z != 0.0) kTilt = bumped(Ng, dpx, dpy, dux, duy, own.zw * variety.z) - Ng;
  s.N = kDabNormal(N, brush, info.w * mix(0.45, 1.0, far));
  s.ao = vPaint.r * mix(0.62, 1.0, cavity);
  s.gloss = info.y * (1.0 - grown);
  s.metal = info.z * (1.0 - grown);
  s.translucency = 0.0;
  #ifdef KINGDOM_CLOTH
    s.translucency = 0.5;
  #endif
  s.emissive = vec3(0.0);

  // ---- glass: Tint is the colour of the light behind it, a dark Tint means nobody is home
  if (vLayer == L_PANE || vLayer == L_STAINED) {
    float on = smoothstep(0.10, 0.45, max(vTint.r, max(vTint.g, vTint.b)));
    float glass = smoothstep(0.10, 0.34, kLuma(tex.rgb));
    vec3 lightCol = vLayer == L_PANE ? tex.rgb * tex.rgb * vTint * vTint * 3.4 : tex.rgb * mix(vec3(1.0), vTint, 0.5) * mix(0.55, 1.5, low);
    s.emissive = lightCol * glass * on * (0.86 + 0.28 * brush.g);
    s.albedo = mix(tex.rgb * mix(vec3(0.55), vTint, 0.4), vec3(0.028, 0.040, 0.052), glass * (vLayer == L_PANE ? 0.85 : 0.55));
    s.gloss = mix(0.05, 0.75, glass * (1.0 - on * 0.6));
  }

  vec3 c = kPaintLight(s, vWP, brush, dist);
  c = kFog(c, vWP);
  if (uDebug == 1) c = albedo;
  if (uDebug == 2) c = s.N * 0.5 + 0.5;
  if (uDebug == 3) c = vec3(vPaint.r);
  if (uDebug == 4) c = vec3(vPaint.g);
  if (uDebug == 5) c = brush.rgb;
  if (uDebug == 6) c = vec3(cavity, own.x * 0.5 + 0.5, vPaint.a);
  if (uDebug == 7) c = vec3(kKeyShadow(vWP, Ng, dist, 0.05));
  if (uDebug == 8) c = vec3(dot(s.N, uKeyDir) * 0.5 + 0.5);
  outColor = vec4(c, 1.0);
}
`;
