/** Vertex and fragment programs of the shared painted surface. Owned by the paint agent. */
export const SURFACE_VERT = /* glsl */ `
in vec4 aPaint;
in vec4 aTint;
out vec3 vWP;
centroid out vec3 vN;
out vec2 vUvM;
centroid out vec4 vPaint;
centroid out vec3 vTint;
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
// centroid + clamp: at bevels thinner than a pixel MSAA reads these outside the triangle, which gave white sparks and black dots
centroid in vec3 vN;
in vec2 vUvM;
centroid in vec4 vPaint;
centroid in vec3 vTint;
flat in int vLayer;
layout(location = 0) out vec4 outColor;
uniform int uDebug;
uniform vec4 uLayerFlat[32];
uniform vec4 uLayerVariety[32];

const int L_IVORY = 0, L_TRIM = 1, L_FRIEZE = 2, L_PLANK = 13, L_BEAM = 14, L_BARK = 8, L_DOOR = 22, L_PAVING = 3, L_RUIN = 10;
const int L_GOLD = 5, L_ROCK = 6, L_TURF = 7, L_MUD = 12, L_IRON = 16, L_MOSS = 21, L_BONE = 23, L_STAINED = 25, L_BRICK = 26, L_COPPER = 27, L_PANE = 28;

/** How the layers of the island rock slope: metres up per metre along x and z. */
const vec2 DIP = vec2(0.115, -0.07);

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
 * one tile wide, with a wandering outline and a border that brush marks tear. t in tiles; returns the number of the region.
 */
vec2 region(vec2 t, vec2 torn) {
  vec2 q = t * vec2(0.80, 0.4619) + (vec2(kNoise2(t * 1.6 + 3.1), kNoise2(t * 1.6 + 19.4)) - 0.5) * vec2(0.62, 0.36) + torn;   // hexagons, bent
  vec2 a = floor(q + 0.5), b = floor(q) + 0.5;
  vec2 da = (q - a) * vec2(1.0, 1.7321), db = (q - b) * vec2(1.0, 1.7321);
  return (dot(da, da) < dot(db, db) ? a : b) * 2.0 + 41.0;
}
vec2 shuffled(vec2 t, vec2 torn) { return t + kHash22(region(t, torn)); }

/** Metres on one of the three planes. Both sides of a ridge read another part of the paint, or it would look mirrored. */
void project(int axis, bool rock, vec3 N, vec3 dpx, vec3 dpy, out vec2 uv, out vec2 dx, out vec2 dy) {
  if (axis == 1) { uv = vWP.xz; dx = dpx.xz; dy = dpy.xz; return; }
  bool x = axis == 0;
  uv = x ? vWP.zy : vWP.xy; dx = x ? dpx.zy : dpx.xy; dy = x ? dpy.zy : dpy.xy;
  uv.x += (x ? N.x : N.z) > 0.0 ? 3.7 : (x ? 1.9 : 0.0);
  if (rock) { uv.y += dot(vWP.xz, DIP); dx.y += dot(dpx.xz, DIP); dy.y += dot(dpy.xz, DIP); }   // all layers of the island dip the same way, also around corners
}

/**
 * Single long strokes side by side, painted down the fall line. p in metres: x across, y along. Every stroke has one random value; its
 * sides wander, its ends are torn by the bristles, half of them are missing (0.5). No texture read.
 */
float laid(vec2 p, float size) {
  p.x += (kNoise2(p * vec2(0.35, 0.11) / size + 5.0) - 0.5) * 1.5 * size;
  float x = p.x / (0.85 * size), col = floor(x), across = x - col;
  float hair = kHash22(vec2(floor(across * 5.0), col)).x;
  vec2 own = kHash22(vec2(col, 17.0));
  float y = p.y / (size * mix(2.6, 4.2, own.y)) + own.x * 13.0 + (hair - 0.5) * 0.28 + 0.12 * across;
  vec2 h = kHash22(vec2(col, floor(y)) + 0.5);
  return h.x < 0.5 ? 0.5 : h.y;
}
/** The same with strokes that grow with distance, two sizes blended. */
float laidFar(vec2 p, float dist) {
  float l = log2(max(dist, 60.0) / 60.0) * 0.7, i = floor(l), f = smoothstep(0.35, 0.65, l - i), s = exp2(i);
  float a = laid(p, s); return f > 0.0 ? mix(a, laid(p + 41.0, 2.0 * s), f) : a;
}
/** Slow drift of tone over 20 m, -0.5 to 0.5. */
float wide_noise(vec3 p) { return kNoise3(p * 0.05 + 7.0) - 0.5; }

void main() {
  vec4 paintIn = clamp(vPaint, 0.0, 1.0);
  vec3 tint = clamp(vTint, 0.0, 4.0);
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
  vec2 uv2 = vec2(0.0), d2x = vec2(0.0), d2y = vec2(0.0); float second = 0.0;
  bool rock = vLayer == L_ROCK, raw3 = rock || vLayer == L_BONE; int axis = 0;
  if (raw3) {
    vec3 n = abs(Ng) + (kNoise3(vWP * 0.9) - 0.5) * 0.22; n.y /= 1.15;         // the seam between projections wanders
    // the order is decided once: comparing computed values for equality picks a random plane per pixel (pepper dots)
    axis = n.y > max(n.x, n.z) ? 1 : (n.x > n.z ? 0 : 2);
    int next = axis == 1 ? (n.x > n.z ? 0 : 2) : axis == 0 ? (n.y > n.z ? 1 : 2) : (n.y > n.x ? 1 : 0);
    second = 0.5 * (1.0 - smoothstep(0.0, 0.30, n[axis] - n[next]));           // near the seam the neighbour fades in, half and half on the seam itself
    project(axis, rock, Ng, dpx, dpy, uvM, dux, duy);
    if (second > 0.01) project(next, rock, Ng, dpx, dpy, uv2, d2x, d2y);
  }
  float k = info.x, layer = float(vLayer);
  const mat2 SLANT = mat2(0.788, 0.616, -0.616, 0.788);                        // big strokes on rock run across its layers
  float cliff = rock ? smoothstep(32.0, 64.0, dist) : 0.0;                     // 1 = the rock is seen from afar and painted at the scale of the picture
  vec4 brush = rock ? kBrushG(SLANT * uvM, dist, SLANT * dux, SLANT * duy) : kBrushG(uvM, dist, dux, duy);
  float mark = 0.5;                                                            // from afar strokes of 2 to 4 m run down the fall line, leaning a little from place to place
  if (cliff > 0.0) { mark = laidFar(axis == 1 ? SLANT * uvM : uvM + vec2(uvM.y * (kNoise2(uvM * 0.018 + 3.0) - 0.5) * 0.5, 0.0), dist); brush.rg = mix(brush.rg, vec2(mark), cliff); }
  if (rock) {
    vec2 cell = region(uvM * k, (kWide.rg - 0.5) * 0.075);
    // the painted facets have a light upper edge and a dark foot, so on faces a region may only lean a little; from above and below any direction is right
    float a = (kHash22(cell + 7.0).x - 0.5) * (axis == 1 ? 6.2832 : 0.95); mat2 turn = mat2(cos(a), sin(a), -sin(a), cos(a));
    if (kHash22(cell + 3.0).y > 0.5) turn = turn * mat2(-1.0, 0.0, 0.0, 1.0);     // half of them mirrored
    uvM = turn * uvM + kHash22(cell) / k; dux = turn * dux; duy = turn * duy;
  } else if (vLayer == L_BONE || vLayer == L_TURF || vLayer == L_MUD || vLayer == L_MOSS || vLayer == L_GOLD || vLayer == L_IRON || vLayer == L_COPPER)
    uvM = shuffled(uvM * k, (brush.rg - 0.5) * 0.10 * k) / k;
  if (rock) { float crisp = mix(1.0, 0.68, smoothstep(25.0, 90.0, dist)); dux *= crisp; duy *= crisp; }   // from afar the facets of the painting stay readable
  // ---- a painted joint is about 2 cm wide. Where that is less than three pixels it is read softer: wide and faint instead of a dotted hairline
  bool dressed = vLayer <= L_PAVING, laidStone = dressed || vLayer == L_RUIN || vLayer == L_BRICK;
  float foot = max(length(dux), length(duy)), soft = laidStone ? smoothstep(0.0050, 0.0135, foot) : 0.0;
  if (soft > 0.0) { float w = exp2(1.25 * soft); dux *= w; duy *= w; }
  vec4 tex = textureGrad(uPaintAlbedo, vec3(uvM * k, layer), dux * k, duy * k);
  vec4 data = textureGrad(uPaintData, vec3(uvM * k, layer), dux * k, duy * k);
  if (second > 0.01) {
    tex = mix(tex, textureGrad(uPaintAlbedo, vec3(uv2 * k, layer), d2x * k, d2y * k), second);
    data = mix(data, vec4(1.0, 0.0, 0.5, 0.5), second);
  }
  vec4 flatCol = uLayerFlat[vLayer];
  if (flatCol.w > 0.5) { tex.rgb = flatCol.rgb; data = vec4(1.0, 0.0, 0.5, 0.5); }

  if (soft > 0.0) {
    tex.rgb = mix(tex.rgb, uLayerFlat[vLayer].rgb * vec3(0.70, 0.66, 0.74), (1.0 - data.r) * 0.62 * soft);
    data.r = mix(data.r, 1.0, 0.55 * soft);
  }
  // the narrow sides of raised flagstones: a step of a few centimetres that looks away from the sun would be a dark dotted line, so it becomes a soft brown one
  float ledge = 0.0;
  if (vLayer == L_PAVING && abs(Ng.y) < 0.75) {
    float metre = max(length(dpx), length(dpy)), slopeG = length(vec2(dFdx(vPaint.g), dFdy(vPaint.g))) / max(metre, 1e-5);
    ledge = smoothstep(2.0, 5.0, slopeG) * smoothstep(0.0050, 0.0130, metre);
    Ng = normalize(mix(Ng, vec3(Ng.x * 0.25, 1.0, Ng.z * 0.25), ledge)); paintIn.r = mix(paintIn.r, max(paintIn.r, 0.62), ledge); paintIn.g *= 1.0 - ledge;
    tex.rgb *= mix(vec3(1.0), vec3(0.72, 0.68, 0.70), ledge);
  }

  // ---- dressed stone from afar: planes first. Joints lose two thirds of their contrast, single blocks merge
  float level = smoothstep(0.45, 0.80, abs(Ng.y));
  kCalm = dressed || vLayer == L_RUIN ? mix(0.35, 1.0, level) : vLayer == L_BONE ? 0.9 * smoothstep(0.55, 0.90, Ng.y) : 0.0;   // plaster is calm where it lies flat (steps, copings)
  float afar = dressed ? smoothstep(34.0, 72.0, dist) * (1.0 - low) : 0.0;
  if (afar > 0.0) { tex.rgb = mix(tex.rgb, textureLod(uPaintAlbedo, vec3(uvM * k, layer), 7.5).rgb, 0.60 * afar); data.r = mix(data.r, 1.0, 0.65 * afar); }
  // ---- a joint thinner than two pixels would break into dashes: it fades to a violet grey instead
  float thin = dressed ? smoothstep(0.35, 0.95, foot / 0.017) : 0.0;
  tex.rgb = mix(tex.rgb, max(tex.rgb, vec3(0.105, 0.091, 0.117)), thin);

  vec3 paint = tex.rgb;
  float cavity = data.r;
  vec2 slope = (data.ba * 2.0 - 1.0) * 2.0;

  // ---- every stone its own tone, warmth and tilt, until stones are only a few pixels big
  vec3 variety = uLayerVariety[vLayer].xyz;
  vec4 own = vec4(0.0);
  if (variety.x > 0.0) {
    variety.xy *= mix(1.75, 1.0, smoothstep(-0.10, 0.20, dot(Ng, uKeyDir)));   // without sun only pigment tells one stone from the next
    float lod = 0.5 * log2(max(max(dot(dux, dux), dot(duy, duy)) * k * k * 262144.0, 1e-6));
    float seen = 1.0 - smoothstep(1.5, 3.4, lod);
    if (seen > 0.0) {
      vec4 h = cellRandom(uvM * k, layer);
      if (vLayer == L_PAVING && h.x >= 0.0) h.x = floor(h.x * 4.0) / 3.0;        // a slab is one tone out of four
      if (h.x >= 0.0) own = (h * 2.0 - 1.0) * seen * (1.0 - 0.6 * afar);
      paint *= 1.0 + own.x * variety.x + own.y * variety.y * vec3(0.85, 0.0, -1.15);
    }
  }

  // ---- overgrowth: moss creeps out of the joints above, soot and damp settle below
  float grown = 0.0;
  #ifndef KINGDOM_CLOTH
  if (paintIn.a > 0.02 && vLayer != L_MOSS && vLayer != L_TURF) {
    float want = paintIn.a * (0.75 + 0.5 * kSat(Ng.y)) + (1.0 - cavity) * 0.45 * smoothstep(0.02, 0.3, paintIn.a);
    // rounded cushions of half a metre with small ones around them; brush marks only fray the rim
    float hold = 0.16 + 0.46 * kNoise2(uvM * 1.25 + 5.0) + 0.22 * kNoise2(uvM * 4.1) + (0.13 * kWide.r + 0.09 * brush.r) * (1.0 - 0.7 * kCalm);
    float rimW = mix(0.045, 0.20, low * (vLayer == L_BONE ? 1.0 : kCalm));                    // soot on a slab is a soft stain, not a map of islands
    grown = smoothstep(hold - rimW, hold + rimW, want);
    float under = smoothstep(hold - 0.17, hold - 0.02, want) * (1.0 - grown) * (1.0 - low);
    paint *= mix(vec3(1.0), vec3(0.66, 0.68, 0.70), under);      // a cushion throws a little shade on the stone around it
    if (grown > 0.0) {
      vec2 mu = shuffled(uvM * 0.4, (brush.rg - 0.5) * 0.05);
      vec3 moss = textureGrad(uPaintAlbedo, vec3(mu, float(L_MOSS)), dux * 0.4, duy * 0.4).rgb;
      vec4 md = textureGrad(uPaintData, vec3(mu, float(L_MOSS)), dux * 0.4, duy * 0.4);
      vec3 grime = mix(paint * vec3(0.42, 0.47, 0.50), vec3(0.030, 0.052, 0.036), 0.45 * brush.g);
      moss *= mix(0.70, 1.12, smoothstep(hold - 0.02, hold + 0.30, want));   // thin and dark at the rim, full and light in the middle
      paint = mix(paint, mix(moss, grime, low), grown * mix(0.96, 0.72 - 0.42 * (vLayer == L_BONE ? 0.8 : kCalm), low));
      slope = mix(slope, (md.ba * 2.0 - 1.0) * 2.0, grown * (1.0 - low));
      cavity = mix(cavity, md.r, grown * (1.0 - low));
    }
  }
  #endif

  float quiet = 1.0;   // how much the distance strokes may show
  // ---- meadows: from afar only broad patches, single tufts would look like fish scales
  if (vLayer == L_TURF) {
    float calm = smoothstep(5.0, 30.0, dist) * 0.85;
    quiet = 1.0 - calm;
    if (calm > 0.0) paint = mix(paint, textureLod(uPaintAlbedo, vec3(uvM * k, layer), 8.6).rgb, calm);
    float patch1 = kNoise2(vWP.xz * 0.16 + 3.0) - 0.5, patch2 = kNoise2(vWP.xz * 0.055 + 17.0) - 0.5;
    paint *= 1.0 + (patch1 * 0.14 + patch2 * 0.42 + (brush.g - 0.5) * 0.10) * vec3(1.10, 0.95, 0.70);
  }

  // ---- rock from afar: the small painting fades out. A plane is one of three tones, chosen by where it looks; strokes only fray the borders
  if (cliff > 0.0) {
    float look = dot(Ng, vec3(-0.60, 0.62, 0.36)) + (kLuma(tint) - 0.85) * 0.5 + wide_noise(vWP) * 0.10 + (mark - 0.5) * 0.11;
    vec3 tone = mix(vec3(0.144, 0.102, 0.114), vec3(0.332, 0.238, 0.174), smoothstep(-0.38, -0.28, look));
    tone = mix(tone, vec3(0.610, 0.479, 0.319), smoothstep(0.17, 0.27, look));
    // seen from below against the sky hundreds of small planes face the eye: there they stand closer together and drift in large masses of light and dark
    tone = mix(tone, vec3(0.335, 0.250, 0.190) * (1.0 + 0.9 * (kNoise3(vWP * 0.030 + 3.0) - 0.5)), 0.42 * uWorldMix * (1.0 - low));
    tone *= 1.0 + (mark - 0.5) * vec3(0.26, 0.25, 0.20);
    paint = mix(paint, mix(tone, paint, grown), cliff); slope *= 1.0 - cliff * (1.0 - grown); cavity = mix(cavity, 1.0, 0.8 * cliff);
  }

  // ---- along a cliff the eye squeezes all strokes into parallel lines: there the plane is one broad tone
  if (rock) {
    // value follows the form: planes that look up and towards the evening are light, planes that look down or away are violet
    float open = smoothstep(-0.45, 0.65, dot(Ng, vec3(-0.52, 0.80, 0.30)));
    vec3 form = mix(vec3(0.76, 0.73, 0.83), vec3(1.20, 1.16, 1.05), open) * mix(vec3(1.04), vec3(1.30, 1.27, 1.20), open);   // facets can only be tinted darker, so the light ones start lighter
    paint *= mix(form, mix(vec3(1.0), form, grown) , cliff);
    float graze = smoothstep(0.62, 0.22, abs(dot(Ng, normalize(cameraPosition - vWP)))) * smoothstep(8.0, 25.0, dist) * (1.0 - cliff);
    quiet = mix(1.35 - 0.70 * graze, 0.35, cliff);
    if (graze > 0.0) { paint = mix(paint, textureLod(uPaintAlbedo, vec3(uvM * k, layer), 6.0).rgb, 0.45 * graze); slope *= 1.0 - graze; cavity = mix(cavity, 1.0, graze); }
  }

  // ---- cliffs: layers of 3 to 9 m with their own tone, so a face still reads as two or three values from far away
  if (vLayer == L_ROCK) {
    float h = vWP.y + dot(vWP.xz, DIP) + (kNoise2(vWP.xz * 0.05) - 0.5) * 5.0 + (brush.r - 0.5) * 0.5;
    float bed = smoothstep(0.38, 0.62, kNoise2(vec2(h * 0.21, 3.7))) - 0.5 + (kNoise2(vec2(h * 0.55, 9.1)) - 0.5) * 0.5;
    bed *= 1.0 - smoothstep(0.55, 0.85, Ng.y);
    paint *= 1.0 + bed * vec3(0.12, 0.13, 0.10) * (1.0 - grown) * (1.0 - 0.45 * cliff);
  }

  // ---- wood above gets light through the pigment: tints can only darken, and timber in violet shade would sink to black
  float woody = vLayer == L_PLANK || vLayer == L_BEAM ? 1.0 : vLayer == L_BARK || vLayer == L_DOOR ? 0.6 : 0.0;
  paint *= mix(vec3(1.0), vec3(1.72, 1.58, 1.42), woody * (1.0 - low) * (1.0 - grown));

  // ---- pale stone in the sun: about a third of the blocks, in loose groups, are half-tones; the rest shows its strokes again
  if (vLayer <= L_FRIEZE && low < 0.99) {
    vec2 w2 = kPlanar(vWP, Ng);
    float g = kNoise2(w2 * vec2(0.24, 0.42) + 11.3) * 0.62 + kNoise2(w2 * vec2(0.62, 1.05) + 4.4) * 0.38;
    g = 0.5 + (g - 0.5) * 0.40 + own.w * 0.24 + (kWide.r - 0.5) * 0.03;             // whole stones, never patches inside a stone
    float half1 = smoothstep(0.59, 0.63, g), half2 = smoothstep(0.685, 0.72, g);
    vec3 mean = uLayerFlat[vLayer].rgb;
    kSunPaint = (vLayer == L_IVORY ? 1.10 : 0.94) * pow(clamp(paint / mean, 0.25, 1.5), vec3(0.65)) * mix(vec3(1.0), vec3(0.88, 0.84, 0.78), half1) * mix(vec3(1.0), vec3(0.86, 0.80, 0.73), half2);
    kZone = afar; kTrimmed = afar * smoothstep(0.22, 0.60, paintIn.g);
    if (afar > 0.0) {   // a painter hints at the masonry in a few places only: loose groups of blocks, the rest of the wall stays calm
      vec2 q = uvM / vec2(1.45, 0.72); q.x += 0.5 * mod(floor(q.y), 2.0);
      float some = smoothstep(0.50, 0.66, kNoise2(uvM * vec2(0.10, 0.13) + 2.7)), tone = kHash22(floor(q) + 9.0).x - 0.5;
      paint *= 1.0 + (tone * mix(0.10, 0.34, some) + (smoothstep(0.60, 0.68, brush.g) - smoothstep(0.40, 0.32, brush.g)) * 0.045) * afar * vec3(0.92, 1.0, 1.12);
    }
    paint *= mix(vec3(1.0), vec3(0.93, 0.915, 0.92), half1);
  }

  vec3 albedo = paint * tint;

  // ---- strokes at every distance: close by the texture's own strokes do the work, far away the big ones take over
  float far = smoothstep(4.0, 60.0, dist);
  vec2 wall = kPlanar(vWP, Ng);
  float wash = kNoise2(wall * 0.11) * 0.65 + kNoise2(wall * 0.031 + 7.7) * 0.35 - 0.5;
  albedo *= 1.0 + (paintIn.b - 0.5) * 0.14 + wash * (dressed || rock ? 0.09 : 0.22) * (1.0 - 0.8 * kZone) + (brush.g - 0.5) * mix(0.05 - 0.035 * kCalm, dressed ? 0.05 : 0.17, far) * quiet;
  albedo = mix(albedo, albedo * vec3(1.06, 0.99, 0.90), kSat(wash * 2.2));
  albedo = mix(albedo, albedo * vec3(0.94, 0.985, 1.09), kSat(-wash * 2.2));

  // ---- painted edge light: broken, warm, 1-2 cm wide close by and never thinner than about a pixel
  float eg = paintIn.g;
  if (eg > 0.05) {
    float spread = kSat(fwidth(eg) * 1.4);
    float line = smoothstep(mix(0.52, 0.10, spread), mix(0.80, 0.55, spread), eg);
    float hairline = (1.0 - low) * smoothstep(0.40, 0.95, spread);               // a bevel of one or two pixels: a faint even line, never dashes
    float raw = vLayer == L_ROCK || vLayer == L_BONE ? 1.0 : 0.0;       // chiselled and grown shapes: fewer, warmer touches than dressed stone
    line *= mix(smoothstep(0.24, 0.50, brush.g * 0.75 + brush.r * 0.25 - raw * 0.13), 0.42, hairline) * (1.0 - grown) * (1.0 - mix(0.65, 0.70, raw) * smoothstep(45.0, 200.0, dist)) * (1.0 - 0.75 * afar);   // far castles: planes first, edges second
    vec3 body = textureLod(uPaintAlbedo, vec3(uvM * k, layer), 6.0).rgb * tint;
    float close = 1.0 - smoothstep(30.0, 48.0, dist);
    vec3 lit = mix(body, vec3(kLuma(body)), 0.10) * (1.42 + 0.12 * close) + mix(vec3(0.040, 0.032, 0.020), vec3(0.075, 0.046, 0.018), raw) * (1.0 - 0.6 * low);
    albedo = mix(albedo, min(lit, vec3(0.92)), line * mix(0.80, 0.94, close));
    cavity = mix(cavity, 1.0, line);
  }

  KSurface s;
  s.albedo = albedo;
  s.Ng = Ng;
  float relief = 1.0 - smoothstep(14.0, 70.0, dist);
  vec3 N = relief > 0.0 ? bumped(Ng, dpx, dpy, dux, duy, slope * relief) : Ng;
  if (own.z != 0.0) kTilt = bumped(Ng, dpx, dpy, dux, duy, own.zw * variety.z) - Ng;
  s.N = kDabNormal(N, brush, info.w * mix(0.45, 1.0, far) * quiet * (1.0 - 0.75 * kCalm));
  s.ao = paintIn.r * mix(0.62, 1.0, cavity);
  s.ao = max(s.ao, 0.52 * thin);
  s.gloss = info.y * (1.0 - grown);
  s.metal = info.z * (1.0 - grown);
  s.translucency = 0.0;
  #ifdef KINGDOM_CLOTH
    s.translucency = 0.5;
  #endif
  s.emissive = vec3(0.0);

  // ---- glass: Tint is the colour of the light behind it, a dark Tint means nobody is home
  if (vLayer == L_PANE || vLayer == L_STAINED) {
    float on = smoothstep(0.10, 0.45, max(tint.r, max(tint.g, tint.b)));
    float glass = smoothstep(0.10, 0.34, kLuma(tex.rgb));
    vec3 lightCol = vLayer == L_PANE ? tex.rgb * tex.rgb * tint * tint * 3.4 : tex.rgb * mix(vec3(1.0), tint, 0.5) * mix(0.55, 1.5, low);
    s.emissive = lightCol * glass * on * (0.86 + 0.28 * brush.g);
    s.albedo = mix(tex.rgb * mix(vec3(0.55), tint, 0.4), vec3(0.028, 0.040, 0.052), glass * (vLayer == L_PANE ? 0.85 : 0.55));
    s.gloss = mix(0.05, 0.75, glass * (1.0 - on * 0.6));
  }

  vec3 c = kPaintLight(s, vWP, brush, dist);
  if (vLayer <= L_FRIEZE) { float top = max(c.r, max(c.g, c.b)); c *= (min(top, 0.80) + 0.42 * (1.0 - exp(-max(top - 0.80, 0.0) / 0.42))) / max(top, 1e-4); }   // lit ivory ends at #F3E4C6
  c = kFog(clamp(c, 0.0, 24.0), vWP);
  if (uDebug == 1) c = albedo;
  if (uDebug == 2) c = s.N * 0.5 + 0.5;
  if (uDebug == 3) c = vec3(paintIn.r);
  if (uDebug == 4) c = vec3(paintIn.g);
  if (uDebug == 5) c = brush.rgb;
  if (uDebug == 6) c = vec3(cavity, own.x * 0.5 + 0.5, paintIn.a);
  if (uDebug == 7) c = vec3(kKeyShadow(vWP, Ng, dist, 0.05));
  if (uDebug == 8) c = vec3(dot(s.N, uKeyDir) * 0.5 + 0.5);
  outColor = vec4(c, 1.0);
}
`;
