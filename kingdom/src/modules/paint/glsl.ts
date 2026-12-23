/** Owned by the paint agent. Brush sampling and the painterly light model shared by every material. */
export const K_PAINT = /* glsl */ `
uniform highp sampler2DArray uPaintAlbedo;
uniform highp sampler2DArray uPaintData;
uniform sampler2D uBrush;

struct KSurface {
  vec3 albedo;
  vec3 N;        // shading normal (after relief and dab tilt)
  vec3 Ng;       // geometric normal
  float ao;
  float gloss;
  float metal;
  float translucency;  // leaves and cloth: light from behind
  vec3 emissive;
};

/** Strokes grow with distance so that they keep roughly the same size on screen. 1 up to 5 m. */
float kStrokeScale(float viewDist) { return exp2(log2(max(viewDist, 5.0) / 5.0) * 0.8); }

/** Tilt of the single stone we are on (world space). It moves the light border stone by stone. Set by the surface shader. */
vec3 kTilt = vec3(0.0);
/** The next larger strokes, set by kBrush: they shape the border between light and shade. */
vec4 kWide = vec4(0.5);
/** Pigment as it answers to the sun only. Bright stone sits on the shoulder of the tone curve, where paint loses its contrast: here it gets it back. */
vec3 kSunPaint = vec3(1.0);
/** 0..1: far castle walls are painted in fixed zones (light, half-tone, shade, deep shade) with a brushed border. Set by the surface shader for ivory stone. */
float kZone = 0.0;
/** 0..1: a face that is nothing but bevel, so a trim one or two pixels wide: from afar it is a soft accent between light and shade, not a hairline. */
float kTrimmed = 0.0;
/** 0..1: dressed slabs and blocks. Loose dabs of light on a flat stone read as camouflage, so there the brush only works at the borders. */
float kCalm = 0.0;

/**
 * World-anchored brush marks. uvMetres = surface coordinates in metres. R threshold, G value variation, BA dab tilt.
 * One tile is 2 m close by, then 4, 8, 16 m ..., so walls that are a multiple of 8 m around close without a seam.
 */
vec4 kBrushG(vec2 uvMetres, float viewDist, vec2 dx, vec2 dy) {
  float l = log2(max(viewDist, 5.0) / 5.0) * 0.8;
  float i = floor(l), f = smoothstep(0.25, 0.75, l - i);
  float s = 0.5 * exp2(-i);
  vec2 gx = dx * s, gy = dy * s;   // explicit, because the scale jumps from one octave to the next
  vec2 p = uvMetres * s;
  vec4 b = textureGrad(uBrush, p * 0.5 + (i + 1.0) * 0.37, gx * 0.5, gy * 0.5);
  vec4 a = f < 1.0 ? textureGrad(uBrush, p + i * 0.37, gx, gy) : b;
  kWide = f > 0.0 ? mix(b, textureGrad(uBrush, p * 0.25 + (i + 2.0) * 0.37, gx * 0.25, gy * 0.25), f) : b;
  return mix(a, b, f);
}
vec4 kBrush(vec2 uvMetres, float viewDist) { return kBrushG(uvMetres, viewDist, dFdx(uvMetres), dFdy(uvMetres)); }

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
  return smoothstep(-0.08, 0.10, x) * 0.56 + smoothstep(0.34, 0.60, x) * 0.44;
}

/**
 * Light on pigment the way a painter mixes it. A plain product makes warm light on a warm surface far too saturated
 * (amber on rust turns pure red). Here light and pigment of a similar hue meet half-way; opposite hues still multiply.
 */
vec3 kPigment(vec3 albedo, vec3 light) {
  float la = max(kLuma(albedo), 1e-4), ll = max(kLuma(light), 1e-4);
  vec3 ca = albedo / la - 1.0, cl = light / ll - 1.0;
  // neon would paint a whole wall in one hue: green and magenta give way a little, and every light pales near its source
  float neon = kSat(max(-cl.r, -cl.g) * 1.4);
  cl /= 1.0 + length(cl) * (0.10 + 0.42 * neon) + 0.22 * max(ll - 0.4, 0.0);
  light = max(1.0 + cl, 0.0) * ll;
  vec3 m = albedo * light;
  float na = length(ca), nl = length(cl);
  float same = kSat(dot(ca, cl) / max(na * nl, 1e-4)) * smoothstep(0.04, 0.34, na) * smoothstep(0.04, 0.34, nl);
  vec3 meet = (1.0 + 0.5 * (ca + cl)) * kLuma(m);
  return mix(m, max(meet, 0.0), same);
}

vec3 kPaintLight(KSurface s, vec3 wp, vec4 brush, float viewDist) {
  float low = kLow(wp.y);
  vec3 V = normalize(cameraPosition - wp);
  float j = brush.r - 0.5;
  float stroke = kStrokeScale(viewDist);

  // ---- key light. The zone where strokes break the light edge is about one stroke wide, however slowly the surface turns:
  // round towers get one deliberate border of a few broad dabs, and flat walls stay calm.
  float nd0 = dot(s.Ng, uKeyDir);
  float perMetre = length(vec2(dFdx(nd0), dFdy(nd0))) / max(length(vec2(length(dFdx(wp)), length(dFdy(wp)))), 1e-5);
  float turn = min(perMetre * 0.46 * stroke, 0.30);
  float bump = dot(s.N, uKeyDir) - nd0;
  float grain = bump * (1.0 - smoothstep(0.06, 0.22, abs(bump)));   // fine relief shades gently, only joints and edges move the border
  bump *= 1.0 - 0.7 * kCalm;
  float ndl = nd0 + (bump - grain) * 0.75 + dot(kTilt, uKeyDir);
  float broad = mix(kWide.r, brush.r, 0.7 * smoothstep(12.0, 60.0, viewDist)) - 0.5;   // a few broad dabs close by, smaller ones on far towers
  float x = ndl + j * 0.03 + (broad + j * 0.22) * turn;
  float shadow = 1.0;
  if (ndl > -0.25 || s.translucency > 0.0) {
    vec3 t = normalize(abs(s.Ng.y) < 0.92 ? cross(vec3(0, 1, 0), s.Ng) : cross(vec3(1, 0, 0), s.Ng));
    vec2 w = (vec2(brush.g, brush.a) - 0.5) * 0.085 * stroke;      // shift whole dabs along the surface, by about half a stroke
    vec3 lift = s.Ng * (0.02 + 0.09 * (1.0 - kSat(nd0 * 2.5)));   // where light only grazes, a surface must not shade itself
    shadow = kKeyShadow(wp + lift + t * w.x + cross(s.Ng, t) * w.y, s.Ng, viewDist, mix(0.05, 0.16, kSat(viewDist / 40.0)));
    shadow = smoothstep(0.14, 0.86, shadow + (mix(kWide.r - 0.5, j, 0.5)) * 0.34);
  }
  // The key belongs to the world the camera is in; the other world gets it without shadows, dimmed.
  float mine = 1.0 - abs(low - uWorldMix);
  float hit = mix(0.35, shadow, mine);
  float lit = kRamp(x) * hit * (1.0 + grain * 1.6);
  float back = s.translucency * kRamp(-ndl + j * 0.2) * shadow;
  vec3 key = mix(uSunColor, uKeyColor, uWorldMix) * (lit + back * 0.6);
  key *= mix(1.0, step(0.5, uWorldMix), step(0.5, low));

  // ---- a thin, more saturated band exactly where light turns to shade
  float e1 = smoothstep(-0.10, 0.14, x);
  float band = max(4.0 * e1 * (1.0 - e1) * hit, 4.0 * shadow * (1.0 - shadow) * step(0.0, x)) * mine;
  float la = kLuma(s.albedo);
  vec3 rich = s.albedo * s.albedo / max(la, 0.08);

  // ---- ambient with coloured occlusion. In shade the pigment leans towards the shade colour: shadows are colours, not grey.
  vec3 shadeTint = mix(uUpShade, uLoShade, low);
  vec3 dir;
  vec4 vol = kVolume(wp, s.Ng, dir);
  float occ = s.ao * mix(1.0, vol.a, low);
  vec3 shadeHue = shadeTint / max(kLuma(shadeTint), 1e-3);
  vec3 amb = kAmbient(s.N, low);
  float inShade = 1.0 - smoothstep(0.0, 0.45, lit);
  float cold = mix(0.24, 0.40, mix(smoothstep(0.1, 0.9, kWide.g), 0.5, 0.75 * kCalm));   // warm and cool strokes side by side keep large shaded walls alive
  amb = mix(amb, kLuma(amb) * shadeHue, cold * inShade) * mix(shadeTint * 0.62, vec3(1.0), occ);
  // Below, dark timber would sink into black: a painter keeps a little of the air's colour in it, and lets the strokes speak.
  vec3 cool = mix(s.albedo, (la + 0.055 * low) * shadeHue, (0.10 + 0.22 * cold + 0.14 * low) * inShade * (1.0 - s.metal));
  amb *= 1.0 + (brush.g - 0.5) * 0.38 * low * inShade * (1.0 - 0.8 * kCalm);

  // ---- baked small lights
  float vdl = 0.55 + 0.75 * dot(s.N, dir) + j * 0.16 * length(dir) * (1.0 - 0.8 * kCalm);
  vec3 local = vol.rgb * (0.35 + 0.85 * smoothstep(0.1, 0.95, vdl)) * mix(0.45, 1.0, s.ao);

  // ---- real-time small lights
  for (int i = 0; i < 6; i++) {
    float r = uPointPos[i].w;
    if (r <= 0.0) continue;
    vec3 d = uPointPos[i].xyz - wp; float dist = length(d);
    if (dist > r) continue;
    float at = 1.0 - dist / r; at *= at;
    local += uPointColor[i] * at * kRamp(dot(s.N, d / max(dist, 1e-3)) + j * 0.12);
  }

  // ---- sun shafts in the undercity
  if (low > 0.5) key += uShaftColor * kShaft(wp, normalize(s.N + s.Ng), (kWide.r - 0.5) * 0.65 + j * 0.15);

  float body = 1.0 - s.metal * 0.45;
  vec3 c = (kPigment(mix(s.albedo, rich, band * 0.55) * mix(vec3(1.0), kSunPaint, (1.0 - low) * mix(0.45, 1.0, smoothstep(0.50, 0.95, lit))), key + local) + cool * amb) * body;

  // ---- castles from afar: a painter picks four tones for a round tower and lays them side by side
  if (kZone > 0.0) {
    float q = nd0 + (broad + j * 0.35) * turn;                     // strokes break a border only where the wall turns: a flat wall stays one tone
    float clean = smoothstep(0.42, 0.56, hit + 0.24 * (1.0 - smoothstep(0.02, 0.20, nd0)));   // walls that the sun only grazes shade themselves in spots: leave the spots out
    float sunny = smoothstep(-0.02, 0.05, q) * clean, full = smoothstep(0.26, 0.36, q), away = smoothstep(-0.34, -0.44, q);
    vec3 sunSide = mix(vec3(0.74, 0.615, 0.385), vec3(0.93, 0.86, 0.70), full);
    float rise = smoothstep(298.0, 352.0, wp.y);                    // big shaded planes run from a dusky foot to an airy top
    vec3 offSide = mix(vec3(0.350, 0.312, 0.445), vec3(0.235, 0.210, 0.335), away) * mix(vec3(0.86, 0.87, 0.88), vec3(1.12, 1.09, 1.10), rise) * mix(shadeTint * 0.75 + 0.12, vec3(1.0), pow(occ, 0.55));
    sunny = mix(sunny, 0.16 + 0.60 * sunny, kTrimmed); full = mix(full, 0.55, kTrimmed); away *= 1.0 - kTrimmed;
    vec3 z = pow(s.albedo / vec3(0.716, 0.597, 0.392), vec3(0.8)) * mix(offSide, sunSide * mix(0.75, 1.0, s.ao), sunny);
    z *= mix(vec3(1.0), vec3(1.07, 0.95, 0.90), 4.0 * sunny * (1.0 - sunny) * 0.6);
    c = mix(c, z + s.albedo * local, 0.9 * kZone);
  }

  // ---- soft stepped highlight for metal, wet and polished surfaces
  if (s.gloss > 0.02) {
    vec3 H = normalize(uKeyDir + V);
    float sp = smoothstep(0.86, 0.985, dot(s.N, H) + j * 0.05) * lit;
    sp *= 1.0 - 0.7 * smoothstep(25.0, 110.0, viewDist);   // far away a highlight is a touch of light paint, not a spark
    vec3 R = reflect(-V, s.N);
    vec3 env = kAmbient(R, low) * 1.3 + local * 0.6;
    float fr = pow(1.0 - kSat(dot(s.N, V)), 4.0);
    vec3 f0 = mix(vec3(0.06), s.albedo * 1.25, s.metal);
    c += kPigment(f0, sp * key * 1.4 + env * (0.3 + 0.7 * fr) * s.ao) * s.gloss * 1.6;
  }

  // ---- subtle painted rim
  float rim = pow(1.0 - kSat(dot(s.Ng, V)), 3.2);
  rim *= mix(smoothstep(0.35, 0.7, brush.g), 0.45, 0.9 * kCalm) * s.ao;
  vec3 rimCol = mix(uUpSky * 0.9 + uSunColor * 0.16 * kSat(dot(-V, uSunDir) + 0.5), uLoSky * 1.2 + local * 0.5, low);
  c += rimCol * rim * 0.30 * (0.3 + la);

  // ---- darks above stay violet and readable: never below about 12 % brightness on screen
  float lc = kLuma(c), least = 0.032 * (1.0 - smoothstep(0.35, 0.95, low)) * (1.0 - uWorldMix);
  c += shadeHue * least * exp(-1.3 * lc / max(least, 1e-4));

  return c + s.emissive;
}
`;
