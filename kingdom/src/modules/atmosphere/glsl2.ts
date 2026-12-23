/** Owned by the atmosphere agent. Shadows, ambient, baked light volume, shafts, point lights and fog. */
export const K_ATMOSPHERE_2 = /* glsl */ `
uniform highp sampler2DShadow uShadowMap[3];
uniform highp sampler3D uLightVol;
uniform highp sampler3D uLightVolDir;
uniform highp sampler3D uBakeVol, uBakeDir;   // the offline bake with occlusion
uniform vec3 uBakeMin, uBakeSize;
uniform float uBakeOn;
uniform highp sampler3D uCourtVol;   // lanterns and bounce light of the castle yard
uniform vec4 uCourtMin; uniform vec3 uCourtSize; uniform vec4 uLaneLine; uniform float uLaneHalf;   // w: range, 0 = off; line: a point and the direction of the sunlit lane
uniform sampler2D uAirMap;        // colour of the air per direction, from the painted sky
uniform vec4 uGap;                // opening in the clouds: centre x, z, radius, height of the cloud tops
uniform float uCloudFog;          // extra density while the camera is inside the cloud layer
uniform vec3 uFogLoCorner;        // violet in the low corners of the undercity
uniform vec3 uFogGold;            // sunlit air in the opening, seen from below

const vec2 K_TAPS[8] = vec2[8](
  vec2(-0.326, -0.406), vec2(-0.840, -0.074), vec2(-0.696, 0.457), vec2(-0.203, 0.621),
  vec2(0.962, -0.195), vec2(0.473, -0.480), vec2(0.519, 0.767), vec2(0.185, -0.893));

float kCascade(highp sampler2DShadow map, int i, vec3 wp, vec3 n, float softness) {
  vec4 info = uShadowInfo[i];
  vec3 c = (uShadowMat[i] * vec4(wp + n * info.y * 1.8, 1.0)).xyz;
  #ifdef USE_REVERSED_DEPTH_BUFFER
    c.z += info.z;
  #else
    c.z -= info.z;
  #endif
  if (any(lessThan(c, vec3(0.0))) || any(greaterThan(c, vec3(1.0)))) return 1.0;
  float r = clamp(softness / info.y, 1.0, 5.0) * uShadowTexel;
  float s = 0.0;
  for (int k = 0; k < 8; k++) s += texture(map, vec3(c.xy + K_TAPS[k] * r, c.z));
  return s * 0.125;
}

/** Key-light shadow, 0 = in shadow. n = geometric normal, softness in metres. */
float kKeyShadow(vec3 wp, vec3 n, float viewDist, float softness) {
  float s = 1.0, deep = 1.0;
  if (wp.y < 298.0 && uWorldMix < 0.5) deep = mix(mix(0.22, 1.0, smoothstep(264.0, 299.0, wp.y)), 1.0, smoothstep(105.0, 150.0, distance(wp.xz, vec2(-4.0, 40.0))));   // the evening drains out of the hero rock towards its foot, so the castle keeps the light
  if (viewDist < uShadowInfo[0].x && uShadowInfo[0].w > 0.5) {
    s = kCascade(uShadowMap[0], 0, wp, n, softness);
    float f = smoothstep(uShadowInfo[0].x * 0.86, uShadowInfo[0].x, viewDist);
    if (f > 0.0 && uShadowInfo[1].w > 0.5) s = mix(s, kCascade(uShadowMap[1], 1, wp, n, softness), f);
  } else if (viewDist < uShadowInfo[1].x && uShadowInfo[1].w > 0.5) {
    s = kCascade(uShadowMap[1], 1, wp, n, softness);
    float f = smoothstep(uShadowInfo[1].x * 0.86, uShadowInfo[1].x, viewDist);
    if (f > 0.0) s = mix(s, uShadowInfo[2].w > 0.5 ? kCascade(uShadowMap[2], 2, wp, n, softness) : 1.0, f);
  } else if (viewDist < uShadowInfo[2].x && uShadowInfo[2].w > 0.5) {
    s = kCascade(uShadowMap[2], 2, wp, n, softness);
    s = mix(s, 1.0, smoothstep(uShadowInfo[2].x * 0.8, uShadowInfo[2].x, viewDist));
  }
  return s * deep;
}

/** Three-way ambient: sky from above, coloured sides, bounce from below. */
vec3 kAmbient(vec3 n, float low) {
  float up = max(n.y, 0.0), dn = max(-n.y, 0.0), side = 1.0 - abs(n.y);
  float toSun = dot(normalize(n.xz + 1e-4), normalize(uSunDir.xz)) * 0.5 + 0.5;
  vec3 upperSide = mix(uUpSide * 0.88, uUpBounce * 1.35, toSun * 0.62);   // walls that look west catch the evening, walls that look east stay cool
  vec3 a = uUpSky * up + upperSide * side + uUpBounce * dn;
  vec3 b = uLoSky * up + uLoSide * side + uLoBounce * dn;
  if (uWorldMix < 0.99 && low > 0.0) {   // looking down on the Lees: the gap lights the roofs, one slope more than the other, and leaves the lanes dark
    float slope = 0.5 + 0.5 * dot(n, vec3(-0.80, 0.0, 0.60));
    b *= mix(mix(0.42, 1.0, smoothstep(0.25, 0.85, up)) * mix(0.55, 1.75, slope), 1.0, uWorldMix);
  }
  return mix(a, b, low);
}

/** One of the two light volumes. q = 0..1 inside its box. */
float kInBox(vec3 q) { vec3 e = smoothstep(vec3(0.0), vec3(0.03), q) * smoothstep(vec3(0.0), vec3(0.03), 1.0 - q); return e.x * e.y * e.z; }

/** Baked light from every lantern, window and vat. rgb = light, a = how much of the sky gap is visible. */
vec4 kVolume(vec3 wp, vec3 n, out vec3 dir) {
  dir = vec3(0.0); vec4 r = vec4(0.0, 0.0, 0.0, 1.0);
  if (wp.y > 90.0) {
    if (uCourtMin.w <= 0.0) return r;
    vec3 q = (wp + n * 0.45 - uCourtMin.xyz) / uCourtSize; if (any(lessThan(q, vec3(0.0))) || any(greaterThan(q, vec3(1.0)))) return r;
    vec3 v = texture(uCourtVol, q).rgb; r.rgb = v * v * uCourtMin.w;
    vec2 d = uLaneLine.xy + uLaneLine.zw * dot(wp.xz - uLaneLine.xy, uLaneLine.zw) - wp.xz; dir = normalize(vec3(d.x, 300.5 - wp.y, d.y) + 1e-3) * 0.5;   // bounce comes from the lane
    float lane = (1.0 - smoothstep(uLaneHalf, uLaneHalf + 1.5, length(d))) * smoothstep(0.35, 0.80, n.y) * step(-46.0, wp.x);
    if (lane > 0.0) r.rgb += uSunColor * vec3(1.18, 1.0, 0.72) * lane * kKeyShadow(wp + n * 0.06, n, distance(wp, cameraPosition), 0.14);   // low sun only grazes the ground; a painter lets the lane glow
    return r;
  }
  if (uBakeOn > 0.5) {
    vec3 q = (wp + n * 0.34 - uBakeMin) / uBakeSize; float k = kInBox(q);
    if (k > 0.0) { vec4 v = texture(uBakeVol, q); r = vec4(v.rgb * v.rgb * 6.0 * k, mix(1.0, v.a, k)); dir = (texture(uBakeDir, q).xyz * 2.0 - 1.0) * k; }
  }
  if (uLightVolScale > 0.0) {   // lights without a bake
    vec3 q = (wp + n * 0.3 - uLightVolMin) / uLightVolSize; float k = kInBox(q);
    if (k > 0.0) {
      vec3 v = texture(uLightVol, q).rgb; v *= v * uLightVolScale * k; float a = kLuma(r.rgb), b = kLuma(v);
      if (b > 0.001) dir = (dir * a + (texture(uLightVolDir, q).xyz * 2.0 - 1.0) * b) / (a + b);
      r.rgb += v;
    }
  }
  // pools with darkness between them: faint light falls away faster than nature allows, and where many lamps meet the eye closes a little
  r.a = mix(0.34, 1.0, r.a);           // even the narrowest lane keeps a readable teal shade
  float lum = kLuma(r.rgb); r.rgb *= 2.5 * pow(lum + 1e-4, 0.38) / (1.0 + 0.55 * lum);
  return r;
}

/** Sun shafts in the undercity: returns light arriving at wp, already including the shaft's soft edge. */
float kShaft(vec3 wp, vec3 n, float jitter) {
  float s = 0.0;
  for (int i = 0; i < 4; i++) {
    vec4 a = uShaftTop[i], b = uShaftBottom[i];
    if (a.w <= 0.0) continue;
    vec3 ax = b.xyz - a.xyz; float len = length(ax); ax /= len;
    float h = clamp(dot(wp - a.xyz, ax) / len, 0.0, 1.15);
    float r = mix(a.w, b.w, h);
    float d = length(wp - a.xyz - ax * h * len);
    s += (1.0 - smoothstep(r * 0.62, r, d + jitter * r * 0.3)) * kSat(dot(n, -ax) * 1.2 + 0.1);
  }
  return s * mix(0.09, 1.0, uWorldMix);   // from the bridges the landing light is a hint, not a white disc
}

/** Colour of the air in direction v (scene-linear). Must match air.ts. */
vec3 kAir(vec3 v) { return texture(uAirMap, 0.5 + 0.5 * v.xz / sqrt(max(2.0 * (1.0 + v.y), 1e-4))).rgb; }

/** Fraction of light lost in the golden air above the clouds: thick just over the cloud sea, thin up at the spires. */
float kHighHaze(vec3 a, vec3 b) {
  const float H = 62.0;
  float base = uGap.w - 12.0, ya = a.y - base, yb = b.y - base, hi = max(ya, yb), lo = min(ya, yb);
  if (hi <= 0.0) return 0.0;
  float dist = distance(a, b) * hi / max(hi - min(lo, 0.0), 1e-3), dy = hi - max(lo, 0.0);   // only the part of the way above the clouds
  float el = exp(-max(lo, 0.0) / H), eh = exp(-hi / H), mean = dy < 1.0 ? 0.5 * (el + eh) : (el - eh) * H / dy;
  return 1.0 - exp(-uFogUpDensity * (mean + 0.09) * dist);
}

/** Fraction of light lost in the undercity's haze: a dense layer in the streets, a thin veil up to the clouds. */
float kLowHaze(vec3 a, vec3 b) {
  const float H = 15.0;
  float dist = distance(a, b), dy = b.y - a.y, w = uFogLoSoft;
  float ya = (uFogLoTop - a.y) / w, yb = (uFogLoTop - b.y) / w, ea = exp(-max(a.y, 0.0) / H), eb = exp(-max(b.y, 0.0) / H);
  float veil, street;
  if (abs(dy) < 0.5) {
    veil = 1.0 / (1.0 + exp(-clamp(0.5 * (ya + yb), -20.0, 20.0))); street = 0.5 * (ea + eb);
  } else {
    // softplus is the integral of the logistic density profile
    float sa = ya > 20.0 ? ya : log(1.0 + exp(max(ya, -20.0)));
    float sb = yb > 20.0 ? yb : log(1.0 + exp(max(yb, -20.0)));
    veil = kSat(w * (sa - sb) / dy); street = kSat((ea - eb) * H / dy);
  }
  return 1.0 - exp(-uFogLoDensity * (0.38 * veil + 0.75 * street) * dist);
}

/** The air over the Lees as you look down into it: teal, lighter where the evening falls in at the rim, deep in the middle, with sheets of mist drifting at two heights. */
vec3 kDeepAir(vec3 color, vec3 wp, vec3 v, float fl) {
  float r = distance(wp.xz, uGap.xy) / uGap.z;
  vec3 hz = mix(vec3(0.024, 0.090, 0.106), vec3(0.088, 0.222, 0.258), smoothstep(0.15, 1.35, r));
  float up = kSat(wp.y / 120.0), m = 0.0;
  if (v.y < -0.05) {
    vec2 a = (cameraPosition + v * max((cameraPosition.y - 34.0) / -v.y, 0.0)).xz, b = (cameraPosition + v * max((cameraPosition.y - 92.0) / -v.y, 0.0)).xz;
    float s1 = kNoise2(a * 0.017 + uTime * 0.004) * 0.65 + kNoise2(a * 0.052 - uTime * 0.007) * 0.35, s2 = kNoise2(b * 0.012 - uTime * 0.005) * 0.7 + kNoise2(b * 0.040) * 0.3;
    m = smoothstep(0.48, 0.80, s1) * 0.20 * (1.0 - smoothstep(20.0, 40.0, wp.y)) + smoothstep(0.50, 0.82, s2) * 0.22 * (1.0 - smoothstep(75.0, 100.0, wp.y));
  }
  float clear = 1.0 - smoothstep(0.62, 1.0, r);                                                            // the air over the city itself is thin
  float torn = v.y < -0.05 ? kNoise2(wp.xz * 0.021 + 5.0) - 0.5 : 0.0, outer = smoothstep(0.74, 1.22, r + torn * 0.42) * (1.0 - up);
  hz *= 1.0 + torn * 0.55 * outer;
  m *= mix(1.75, 0.45, clear);
  color *= mix(mix(7.4, 1.6, smoothstep(0.62, 0.98, r)), 1.0, up);
  { float l = kLuma(color); color *= mix(1.0, min(1.0, (0.55 + 0.95 * (1.0 - exp(-max(l - 0.55, 0.0) / 1.3))) / max(l, 1e-3)), step(0.55, l) * (1.0 - up)); }                                      // plazas and sunbeams glow, they do not burn out                                        // eyes used to the sunset still see the lamps and roofs down there
  color = mix(color, hz, max(kSat(fl * mix(0.74, 0.38, clear)), 0.92 * outer));   // the empty ground outside the city sinks into mist
  return mix(color, hz * 1.55 + vec3(0.012, 0.012, 0.010), m);
}

vec3 kFog(vec3 color, vec3 wp) {
  vec3 ray = wp - cameraPosition;
  float dist = length(ray);
  vec3 v = ray / max(dist, 1e-3);
  float below = kLow(cameraPosition.y), low = kLow(wp.y);

  // ---- above: far things take the colour of the sky behind them
  vec3 air = kAir(v);
  float fu = kHighHaze(cameraPosition, wp) * (1.0 - low);

  // ---- below: teal under the opening, violet in the far corners
  float fl = kLowHaze(cameraPosition, wp);
  float under = 1.0 - smoothstep(0.35, 1.25, distance(wp.xz, uGap.xy) / uGap.z);
  vec3 lo = mix(uFogLoNear, uFogLoFar, kSat(dist / 150.0) * kSat(0.45 + wp.y / 110.0)) * mix(0.55, 1.1, under);
  lo = mix(lo, uFogLoCorner, (1.0 - under) * (1.0 - kSat(wp.y / 45.0)) * 0.7);

  vec3 fromAbove = mix(color, lo, fl);
  if (low > 0.0 && below < 1.0) fromAbove = mix(fromAbove, kDeepAir(color, wp, v, fl), low);
  fromAbove = mix(fromAbove, air, fu);
  vec3 fromBelow = mix(mix(color, uFogGold, fu * 0.8), lo, fl);
  vec3 c = mix(fromAbove, fromBelow, below);
  // ---- inside the cloud layer
  if (uCloudFog > 1e-4) c = mix(c, mix(air * vec3(0.92, 0.88, 0.95), lo * 2.2 + uFogGold * 0.05 * kSat(v.y + 0.3), below), 1.0 - exp(-uCloudFog * dist));
  return c;
}
`;
