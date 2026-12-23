/** How clouds take light: four painter's values, mixed by one number. Shared by shell, heads and ceiling. */
import { K_TONE } from './look';

export const K_CLOUD = /* glsl */ `
${K_TONE}
uniform sampler2D tSea;
uniform highp sampler2D uSceneDepth;
uniform vec3 uCloudCol[4];      // light, half-tone, shade, deep, as they shall look on the screen (sRGB)
uniform vec3 uCloudSun;         // the sun, a little higher than it really is, so the valleys do not drown
uniform float uPaintGain;       // cancels the exposure for painted colours

vec3 kOnScreen(vec3 srgb) { return kUntone(pow(srgb, vec3(2.2))) * uPaintGain; }

/** Painted form of the sea's surface at xz. Tiles, sizes and offset must match CloudField in clouds.ts. */
vec3 kSeaForm(vec2 p, out float open) {
  float f = smoothstep(420.0, 950.0, distance(p, uGap.xy));
  vec4 t = mix(texture(tSea, p / 360.0), texture(tSea, p / 1160.0 + 0.37), f);
  vec2 n = t.rg * 2.0 - 1.0; open = t.b;
  float k = (1.0 - f) * (1.0 - smoothstep(250.0, 700.0, distance(p, cameraPosition.xz)));
  if (k > 0.0) { vec4 d = textureLod(tSea, p / 118.0 + 0.13, 0.0); n += (d.rg * 2.0 - 1.0) * 0.55 * k; open *= mix(1.0, 0.45 + 0.75 * d.b, k); }   // smaller heads close by
  n *= min(1.0, 0.97 / max(length(n), 1e-3));
  return vec3(n.x, sqrt(max(1.0 - dot(n, n), 0.04)), -n.y);
}

/** 0 = deepest crease, 1 = full evening sun. open: light that reaches the spot, sun: shadow of the islands. */
float kCloudLight(vec3 N, float open, float sun) {
  float d = kSat((dot(N, uCloudSun) + 0.12) / 1.12);
  return d * open * sun * 0.98 + 0.14 * (0.5 + 0.5 * N.y) * (0.5 + 0.5 * open);
}

/** Edges burn where we look towards the sun through thin cloud. */
float kCloudRim(float nz, float cover, vec3 view) {
  float toward = pow(kSat(dot(view, uSunDir)), 3.0);
  return (1.0 - smoothstep(0.15, 0.75, nz)) * toward * 0.55 + (1.0 - cover) * toward * 0.25;
}

vec3 kCloudPaint(float L, vec3 wp) {
  L += (kNoise2(wp.xz * 0.011) - 0.5) * 0.05;
  vec3 c = mix(uCloudCol[3], uCloudCol[2], smoothstep(0.05, 0.20, L));
  c = mix(c, uCloudCol[1], smoothstep(0.28, 0.42, L)); c = mix(c, uCloudCol[0], smoothstep(0.50, 0.65, L));
  { float toSun = kSat(dot(normalize(wp.xz - cameraPosition.xz + 1e-3), normalize(uSunDir.xz))); c *= mix(vec3(1.0), vec3(1.03, 0.95, 0.88), toSun * smoothstep(0.30, 0.55, L)); c *= mix(vec3(0.94, 0.93, 0.98), vec3(1.0), smoothstep(0.10, 0.35, L)); }
  c = mix(c, vec3(1.0, 0.945, 0.845), smoothstep(0.78, 0.94, L));   // the last, rare touch of light
  vec2 far = wp.xz - cameraPosition.xz; float d = length(far);
  c *= mix(vec3(1.0), vec3(0.93, 0.93, 0.975), smoothstep(250.0, 900.0, d) * smoothstep(0.35, -0.55, dot(far / max(d, 1e-3), normalize(uSunDir.xz))) * (1.0 - uWorldMix));   // the banks away from the sun stay behind the castle, as in dome.ts (here still sRGB)
  if (d > 250.0) c = mix(c, vec3(0.960, 0.800, 0.715), 0.66 * kNorthMist(wp - cameraPosition));
  return kOnScreen(c);
}

/** The clouds from below: a dark teal ceiling, warm where the city shines on it and golden where it gets thin towards the opening. */
vec3 kCeiling(vec3 wp, vec3 n, float edge) {
  float open; vec3 f = kSeaForm(wp.xz * 1.44 + 70.0, open);
  float relief = kSat(0.55 + 0.45 * f.y - (1.0 - open) * 0.45 + f.x * 0.22);
  vec3 c = mix(vec3(0.055, 0.115, 0.150), vec3(0.135, 0.270, 0.300), relief);
  float city = (1.0 - smoothstep(20.0, 120.0, distance(wp.xz, uGap.xy + vec2(0.0, 6.0)) - uGap.z * 0.6));
  c += vec3(0.16, 0.085, 0.045) * city * (0.4 + 0.6 * relief);
  float look = smoothstep(8.0, 70.0, wp.y - cameraPosition.y);                                  // only when we look up at it
  c = mix(mix(vec3(0.30, 0.31, 0.44), vec3(0.50, 0.44, 0.56), relief), c, max(look, kLow(cameraPosition.y)));
  float e = max(edge, 0.0), west = 0.65 + 0.35 * dot(normalize(wp.xz - uGap.xy), normalize(uSunDir.xz));
  c = mix(c, vec3(0.40, 0.37, 0.42), exp(-e / 26.0) * 0.60 * look * (0.45 + 0.75 * relief));
  c = mix(c, vec3(0.90, 0.70, 0.46), exp(-e / 5.5) * 0.80 * look * west);
  return kOnScreen(c);
}

/** thin: 1 at the ragged outline, where the evening behind the cloud shines through when we look up at it. */
vec3 kCloudHead(float L, vec3 N, vec3 wp, float thin) {
  vec3 above = kCloudPaint(L, wp);
  float below = kLow(cameraPosition.y);
  if (below < 0.01) return above;
  vec2 q = wp.xz - uGap.xy; float gap = 1.0 - smoothstep(uGap.z * 0.8, uGap.z * 1.7, length(q));   // only near the opening
  float form = kSat(0.42 + 0.50 * dot(N, normalize(vec3(uSunDir.x, 0.9, uSunDir.z))) + 0.25 * L);
  vec3 c = mix(vec3(0.050, 0.110, 0.145), vec3(0.150, 0.275, 0.300), smoothstep(0.05, 0.45, form));
  c = mix(c, vec3(0.42, 0.44, 0.40), smoothstep(0.42, 0.70, form) * gap);
  c = mix(c, vec3(1.0, 0.82, 0.54), kSat(thin * gap * 0.70 + smoothstep(0.66, 0.95, form) * 0.85));
  return mix(above, kOnScreen(c), below);
}

/** 0 where a sprite touches something solid, 1 when it is at least fade metres in front of it. */
float kSoft(vec2 proj, float fade) {
  float d = texelFetch(uSceneDepth, ivec2(gl_FragCoord.xy), 0).r;
  #ifdef USE_REVERSED_DEPTH_BUFFER
    float a = d, b = gl_FragCoord.z;
  #else
    float a = d * 2.0 - 1.0, b = gl_FragCoord.z * 2.0 - 1.0;
  #endif
  return kSat((proj.y / (a + proj.x) - proj.y / (b + proj.x)) / fade);
}
`;
