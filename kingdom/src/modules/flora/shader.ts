/** Vertex and fragment programs of every leaf, blade and flower. One card = one instance, all cards share one painted atlas. */

export interface Look {
  /** 0..1: how far a card turns towards the eye when it would be seen from its edge. */
  turn: number;
  /** Share of the card's own direction in the shading normal; the rest comes from the mass it belongs to. */
  face: number;
  /** Roundness of a single card. */
  puff: number;
  translucency: number;
  /** Metres of sway at the free end in full wind. */
  sway: number;
  flutter: number;
  /** How much single leaves move the border between light and shade. Low = calm masses. */
  leafy: number;
  /** Lifts the light direction for leaves, so crowns get light tops although the sun is low. */
  lift: number;
}

export const LOOKS: Record<string, Look> = {
  canopy: { turn: 0.75, face: 0.16, puff: 0.42, translucency: 0.55, sway: 0.5, flutter: 0.05, leafy: 0.17, lift: 0.60 },
  far: { turn: 0.8, face: 0.12, puff: 0.42, translucency: 0.45, sway: 0.0, flutter: 0.0, leafy: 0.12, lift: 0.45 },
  ivy: { turn: 0.55, face: 0.55, puff: 0.1, translucency: 0.3, sway: 0.03, flutter: 0.05, leafy: 0.3, lift: 0.12 },
  mass: { turn: 0.0, face: 0.2, puff: 0.3, translucency: 0.2, sway: 0.0, flutter: 0.0, leafy: 0.2, lift: 0.14 },
  clump: { turn: 0.3, face: 0.1, puff: 0.35, translucency: 0.2, sway: 0.0, flutter: 0.0, leafy: 0.12, lift: 0.3 },
  hang: { turn: 0.55, face: 0.35, puff: 0.35, translucency: 0.45, sway: 0.22, flutter: 0.03, leafy: 0.3, lift: 0.2 },
  drift: { turn: 0.45, face: 0.12, puff: 0.2, translucency: 0.5, sway: 0.28, flutter: 0.02, leafy: 0.3, lift: 0.3 },
  ground: { turn: 0.35, face: 0.12, puff: 0.15, translucency: 0.5, sway: 0.28, flutter: 0.02, leafy: 0.3, lift: 0.3 },
};

const CARD_VERT = /* glsl */ `
in vec4 iPos;     // place in the chunk's box 0..1, size
in vec4 iAxis;    // growing direction, facing direction (octahedral)
in vec4 iMass;    // normal of the mass (octahedral), open sky, sun through the own crown
in vec4 iTint;    // colour / 2, atlas cell
in vec4 iShape;   // width / 2, bend, fold, rank for thinning
in vec4 iExtra;   // sway weight, way out of the crown towards the sun, autumn, random
uniform vec4 uCells[64];
uniform vec4 uCard;   // max size, max way out, atlas inset
uniform vec4 uLod;    // thinning starts, ends, share that is left, density of the quality level

vec3 octDecode(vec2 e) {
  e = e * 2.0 - 1.0; vec3 v = vec3(e, 1.0 - abs(e.x) - abs(e.y));
  if (v.z < 0.0) v.xy = (1.0 - abs(v.yx)) * vec2(v.x >= 0.0 ? 1.0 : -1.0, v.y >= 0.0 ? 1.0 : -1.0);
  return normalize(v);
}

struct Card { vec3 wp; vec3 face; vec3 normal; vec2 uv; float along; float dist; };

Card placeCard(vec3 toEye, vec3 eye, float ortho) {
  Card c;
  vec3 root = (modelMatrix * vec4(iPos.xyz, 1.0)).xyz;
  vec3 t = octDecode(iAxis.xy), n = octDecode(iAxis.zw);
  n = normalize(n - t * dot(n, t));
  float size = iPos.w * uCard.x;
  vec3 v = mix(normalize(eye - root - t * size * 0.5), toEye, ortho);
  c.dist = distance(cameraPosition, root);

  // fewer but larger cards in the distance; the last ones shrink away, so nothing pops
  float keep = mix(1.0, uLod.z, smoothstep(uLod.x, uLod.y, c.dist)) * uLod.w;
  #ifdef APPEAR
    size *= smoothstep(APPEAR, APPEAR * 1.6, c.dist + iShape.w * 8.0);       // big clumps take over from the single leaves
  #endif
  #ifdef VANISH
    size *= 1.0 - smoothstep(VANISH, VANISH * 1.4, c.dist + iExtra.w * 10.0);
  #endif
  size *= clamp((keep - iShape.w) / (keep * 0.18) , 0.0, 1.0) * inversesqrt(max(keep, 0.02));

  if (TURN > 0.0) {
    float s = dot(n, v); n *= s < 0.0 ? -1.0 : 1.0; s = abs(s);
    n = normalize(mix(n, v, TURN * (1.0 - s * s)));
    vec3 q = t - n * dot(t, n); t = normalize(q + vec3(0.0, 1e-3, 0.0));
  }
  vec4 cell = uCells[int(iTint.w * 255.0 + 0.5)];
  float ph = iExtra.w;
  float shiver = sin(uTime * (3.1 + 2.3 * ph) + ph * 40.0 + dot(root, vec3(0.9, 0.4, 0.7))) * FLUTTER * (0.4 + 0.6 * uWind.z);
  vec3 b = cross(t, n);
  b = normalize(b + n * shiver * 3.0); n = cross(b, t);

  float x = position.x, y = position.y, w = size * iShape.x * 2.0 * cell.z / cell.w;
  float bend = iShape.y * 2.0 - 1.0, fold = iShape.z;
  vec3 p = root + t * (y * size * (1.0 - 0.12 * bend * bend * y * y)) + b * (x * w) - n * (bend * y * y * size * 0.5 + abs(x) * 2.0 * fold * w * 0.34);
  p += kWind(root, iExtra.x * SWAY_ROOT, 0.0, 0.31) * SWAY;
  #ifdef GROUND
    p += kWind(root + t * size, y * iExtra.x, 0.0, ph * 0.35) * SWAY * size;
  #endif
  c.wp = p; c.along = y;
  c.face = normalize(n + t * (bend * y) + b * (sign(x) * fold * 0.75));
  c.normal = normalize(octDecode(iMass.xy) + (b * x * 2.0 + t * (y * 2.0 - 1.0)) * PUFF + c.face * FACE / (1.0 - FACE));
  c.uv = cell.xy + vec2(uv.x, uv.y) * cell.zw + (0.5 - uv) * uCard.z;
  return c;
}
`;

export const LEAF_VERT = /* glsl */ `
${CARD_VERT}
out vec3 vWP; centroid out vec3 vN; centroid out vec2 vUv; centroid out vec3 vTint; centroid out vec4 vLight; out vec4 vMisc;
void main() {
  Card c = placeCard(vec3(0.0), cameraPosition, 0.0);
  vWP = c.wp; vN = c.normal; vUv = c.uv; vTint = iTint.rgb * 2.0;
  vLight = vec4(iMass.zw, iExtra.y * uCard.y, iExtra.z);
  vMisc = vec4(iExtra.w, c.along, c.dist, iPos.w * uCard.x);
  gl_Position = projectionMatrix * viewMatrix * vec4(c.wp, 1.0);
}
`;

export const LEAF_FRAG = /* glsl */ `
in vec3 vWP; centroid in vec3 vN; centroid in vec2 vUv; centroid in vec3 vTint; centroid in vec4 vLight; in vec4 vMisc;
layout(location = 0) out vec4 outColor;
uniform sampler2D uLeaves;
uniform float uCut;      // 0.5 without multisampling: hard edge. Small with it: the samples smooth the edge.
uniform int uDebug;

/**
 * Light on foliage. Same steps, brush marks and shade colours as kPaintLight, but light and occlusion come from the whole crown,
 * and the painted leaf values move the border between light and shade leaf by leaf.
 */
vec3 leafLight(vec3 albedo, vec3 soft, float value, vec3 N, vec3 wp, vec4 brush, float dist) {
  float low = kLow(wp.y), j = brush.r - 0.5, occ = vLight.x;
  vec3 V = normalize(cameraPosition - wp);
  vec3 L = normalize(uKeyDir + vec3(0.0, LIFT, 0.0));
  float mine = 1.0 - abs(low - uWorldMix);

  float away = CALM * smoothstep(12.0, 75.0, dist);                    // from afar a crown is a few masses, not a thousand leaves
  value *= 1.0 - away;
  float nd = dot(N, L), x = nd + j * 0.22 + value * LEAFY + (vMisc.x - 0.5) * 0.16;
  vec3 out_ = wp + uKeyDir * (vLight.z + 0.25);                         // the own crown is in vLight.y, the map only adds what stands outside it
  float cover = kKeyShadow(out_, N, dist, mix(0.08, 0.2, kSat(dist / 40.0)));
  cover = smoothstep(0.12, 0.88, cover + j * 0.3);
  float own = smoothstep(0.06, 0.62, vLight.y + j * 0.16 + value * 0.12);
  float hit = mix(0.35, cover * own, mine);
  float lit = kRamp(x) * hit;
  float through = TRANSLUCENCY * smoothstep(-0.35, 0.75, dot(-V, uKeyDir)) * cover * smoothstep(0.15, 0.8, vLight.y + value * 0.2);
  float back = TRANSLUCENCY * 0.35 * kRamp(-nd) * hit;
  vec3 key = mix(uSunColor, uKeyColor, uWorldMix);
  key *= mix(1.0, step(0.5, uWorldMix), step(0.5, low));

  // in light the leaves turn yellow and keep every stroke, in shade they turn teal and melt together
  float quiet = max((1.0 - kSat(lit * 1.6 + through)) * 0.55, away);
  vec3 pig = mix(albedo, soft, quiet);
  vec3 warmPig = pig * mix(vec3(1.14, 1.06, 0.80), vec3(0.78, 0.88, 0.86), low), coolPig = pig * vec3(0.80, 0.97, 1.10);
  float la = kLuma(pig);
  vec3 shadeTint = mix(uUpShade, uLoShade, low), shadeHue = shadeTint / max(kLuma(shadeTint), 1e-3);
  vec3 dir; vec4 vol = kVolume(wp, N, dir);
  occ *= mix(1.0, vol.a, low);
  vec3 amb = kAmbient(normalize(N + vec3(0.0, 0.25, 0.0)), low);
  amb = mix(amb, kLuma(amb) * shadeHue, 0.30 * (1.0 - 0.5 * lit)) * mix(shadeTint * 0.55, vec3(1.0), occ);
  vec3 cool = mix(coolPig, la * shadeHue, 0.14);
  vec3 local = vol.rgb * (0.35 + 0.85 * smoothstep(0.1, 0.95, 0.55 + 0.75 * dot(N, dir))) * mix(0.45, 1.0, occ);
  for (int i = 0; i < 6; i++) {
    float r = uPointPos[i].w; if (r <= 0.0) continue;
    vec3 d = uPointPos[i].xyz - wp; float l = length(d); if (l > r) continue;
    float at = 1.0 - l / r; local += uPointColor[i] * at * at * kRamp(dot(N, d / max(l, 1e-3)) + j * 0.12);
  }
  local *= mix(1.0, 0.55, low);                                         // below, plants stay quiet: lamps belong to people
  if (low > 0.5) key += uShaftColor * kShaft(wp, N, j * 0.5);

  vec3 c = kPigment(warmPig, key * lit + local) + warmPig * vec3(1.25, 1.15, 0.45) * key * (through * 0.5 + back * 0.5) + cool * amb * (1.0 + value * 0.5);
  // a saturated band where light turns to shade, and a thin rim on the outline of the mass
  float e = kRamp(x) * hit; c = mix(c, c * c / max(kLuma(c), 0.06), 0.35 * 4.0 * e * (1.0 - e) * mine);
  float rim = pow(1.0 - kSat(dot(normalize(vN), V)), 3.0) * smoothstep(0.35, 0.7, brush.g) * occ;
  c += mix(uUpSky * 0.9 + uSunColor * 0.16 * kSat(dot(-V, uSunDir) + 0.5), uLoSky * 1.2 + local * 0.5, low) * rim * 0.22 * (0.3 + la);
  return c;
}

void main() {
  vec4 tex = texture(uLeaves, vUv);
  float a = clamp((tex.a - 0.5) / max(fwidth(tex.a), 1e-4) + 0.5, 0.0, 1.0);
  if (a < uCut) discard;
  vec3 soft = textureLod(uLeaves, vUv, 5.5).rgb;                        // mean colour of this part of the painting
  float value = clamp((kLuma(tex.rgb) - kLuma(soft)) / max(kLuma(soft), 0.02), -1.0, 1.2);
  vec3 N = normalize(vN);
  vec4 brush = kBrush(vUv * 6.0 + vMisc.x * 13.0, vMisc.z);
  vec3 c = leafLight(tex.rgb * vTint, soft * vTint, value, N, vWP, brush, vMisc.z);
  c = kFog(c, vWP);
  if (uDebug == 1) c = tex.rgb * vTint;
  if (uDebug == 2) c = N * 0.5 + 0.5;
  if (uDebug == 3) c = vec3(vLight.x);
  if (uDebug == 4) c = vec3(vLight.y);
  if (uDebug == 7) c = vec3(kKeyShadow(vWP + uKeyDir * (vLight.z + 0.25), N, vMisc.z, 0.1));
  outColor = vec4(c, a);
}
`;

export const LEAF_SHADOW_VERT = /* glsl */ `
${CARD_VERT}
out vec2 vUv;
void main() {
  Card c = placeCard(uKeyDir, vec3(0.0), 1.0);
  vUv = c.uv; gl_Position = projectionMatrix * viewMatrix * vec4(c.wp, 1.0);
}
`;

export const LEAF_SHADOW_FRAG = /* glsl */ `
in vec2 vUv; layout(location = 0) out vec4 o; uniform sampler2D uLeaves;
void main() { if (texture(uLeaves, vUv).a < 0.5) discard; o = vec4(1.0); }
`;
