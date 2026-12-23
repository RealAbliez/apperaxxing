/** Owned by the paint agent. Brush sampling and the painterly light model shared by every material. */
export const K_PAINT = /* glsl */ `
uniform highp sampler2DArray uPaintAlbedo;
uniform highp sampler2DArray uPaintData;
uniform sampler2D uBrush;

struct KSurface {
  vec3 albedo;
  vec3 N;        // shading normal (after dab tilt)
  vec3 Ng;       // geometric normal
  float ao;
  float gloss;
  float metal;
  float translucency;  // leaves and cloth: light from behind
  vec3 emissive;
};

/** World-anchored brush marks whose size on screen stays roughly constant. uvMetres = surface coordinates in metres. */
vec4 kBrush(vec2 uvMetres, float viewDist) {
  float l = log2(max(viewDist, 3.0) / 5.0) * 0.8;
  float i = floor(l), f = smoothstep(0.25, 0.75, l - i);
  vec4 a = texture(uBrush, uvMetres * 0.42 * exp2(-i));
  vec4 b = texture(uBrush, uvMetres * 0.42 * exp2(-i - 1.0) + 0.37);
  return mix(a, b, f);
}

/** Surface coordinates for things without useful UVs: picks the dominant axis. */
vec2 kPlanar(vec3 wp, vec3 n) {
  vec3 a = abs(n);
  return a.y > max(a.x, a.z) ? wp.xz : (a.x > a.z ? wp.zy : wp.xy);
}

/** Tilt the normal per brush dab so light breaks into strokes. */
vec3 kDabNormal(vec3 n, vec4 brush, float amount) {
  vec3 t = normalize(abs(n.y) < 0.92 ? cross(vec3(0, 1, 0), n) : cross(vec3(1, 0, 0), n));
  vec3 b = cross(n, t);
  vec2 d = (brush.ba - 0.5) * 2.0 * amount;
  return normalize(n + t * d.x + b * d.y);
}

/** Three soft steps: shade, half-tone, light. */
float kRamp(float x) {
  return smoothstep(-0.10, 0.10, x) * 0.52 + smoothstep(0.26, 0.52, x) * 0.48;
}

vec3 kPaintLight(KSurface s, vec3 wp, vec4 brush, float viewDist) {
  float low = kLow(wp.y);
  vec3 V = normalize(cameraPosition - wp);
  float j = brush.r - 0.5;

  // ---- key light
  float ndl = dot(s.N, uKeyDir);
  float shadow = 1.0;
  if (ndl > -0.25 || s.translucency > 0.0) {
    vec3 wobble = (vec3(brush.b, brush.a, brush.g) - 0.5) * mix(0.10, 0.9, kSat(viewDist / 90.0));
    shadow = kKeyShadow(wp + wobble, s.Ng, viewDist, mix(0.05, 0.16, kSat(viewDist / 40.0)));
    shadow = smoothstep(0.12, 0.88, shadow + j * 0.5);
  }
  // The key belongs to the world the camera is in; the other world gets it without shadows, dimmed.
  float mine = 1.0 - abs(low - uWorldMix);
  float lit = kRamp(ndl + j * 0.34) * mix(0.35, shadow, mine);
  float back = s.translucency * kRamp(-ndl + j * 0.3) * shadow;
  vec3 key = mix(uSunColor, uKeyColor, uWorldMix) * (lit + back * 0.6);
  key *= mix(1.0, step(0.5, uWorldMix), step(0.5, low));

  // ---- a thin, more saturated band where light turns to shade
  float band = lit * (1.0 - lit) * 4.0;
  vec3 warmAlbedo = s.albedo * s.albedo / max(kLuma(s.albedo), 0.08);

  // ---- ambient with coloured occlusion
  vec3 shadeTint = mix(uUpShade, uLoShade, low);
  vec3 dir;
  vec4 vol = kVolume(wp, s.Ng, dir);
  float occ = s.ao * mix(1.0, vol.a, low);
  vec3 amb = kAmbient(s.N, low) * mix(shadeTint * 0.55, vec3(1.0), occ);

  // ---- baked small lights
  float vdl = 0.55 + 0.75 * dot(s.N, dir) + j * 0.3 * length(dir);
  vec3 local = vol.rgb * (0.35 + 0.85 * smoothstep(0.1, 0.95, vdl)) * mix(0.45, 1.0, s.ao);

  // ---- real-time small lights
  for (int i = 0; i < 6; i++) {
    float r = uPointPos[i].w;
    if (r <= 0.0) continue;
    vec3 d = uPointPos[i].xyz - wp; float dist = length(d);
    if (dist > r) continue;
    float at = 1.0 - dist / r; at *= at;
    local += uPointColor[i] * at * kRamp(dot(s.N, d / max(dist, 1e-3)) + j * 0.3);
  }

  // ---- sun shafts in the undercity
  if (low > 0.5) key += uShaftColor * kShaft(wp, s.N, j);

  vec3 light = key + amb + local;
  vec3 c = mix(s.albedo, warmAlbedo, band * 0.35 * mine) * light * (1.0 - s.metal * 0.45);

  // ---- soft stepped highlight for metal, wet and polished surfaces
  if (s.gloss > 0.02) {
    vec3 H = normalize(uKeyDir + V);
    float sp = smoothstep(0.86, 0.985, dot(s.N, H) + j * 0.05) * lit;
    vec3 R = reflect(-V, s.N);
    vec3 env = kAmbient(R, low) * 1.3 + local * 0.6;
    float fr = pow(1.0 - kSat(dot(s.N, V)), 4.0);
    vec3 f0 = mix(vec3(0.06), s.albedo * 1.25, s.metal);
    c += (sp * key * 1.4 + env * (0.3 + 0.7 * fr) * s.ao) * f0 * s.gloss * 1.6;
  }

  // ---- subtle painted rim
  float rim = pow(1.0 - kSat(dot(s.Ng, V)), 3.2);
  rim *= smoothstep(0.35, 0.7, brush.g) * s.ao;
  vec3 rimCol = mix(uUpSky * 0.9 + uSunColor * 0.16 * kSat(dot(-V, uSunDir) + 0.5), uLoSky * 1.2 + local * 0.5, low);
  c += rimCol * rim * 0.30 * (0.3 + kLuma(s.albedo));

  return c + s.emissive;
}
`;
