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

void main() {
  vec3 Ng = normalize(vN);
  #ifdef KINGDOM_CLOTH
    if (!gl_FrontFacing) Ng = -Ng;
  #endif
  float dist = distance(cameraPosition, vWP);
  vec4 info = uLayerInfo[vLayer];
  bool planar = vLayer == 6;
  vec2 uvM = planar ? kPlanar(vWP, Ng) : vUvM;
  vec4 tex = texture(uPaintAlbedo, vec3(uvM * info.x, float(vLayer)));
  vec4 data = texture(uPaintData, vec3(uvM * info.x, float(vLayer)));
  vec4 brush = kBrush(uvM, dist);

  vec3 albedo = tex.rgb * vTint;

  // each stone, plank and tile group differs a little; big loose washes break up large walls
  float wash = kNoise2(kPlanar(vWP, Ng) * 0.11) - 0.5;
  albedo *= 1.0 + (vPaint.b - 0.5) * 0.16 + wash * 0.16 + (brush.g - 0.5) * 0.18;
  albedo = mix(albedo, albedo * vec3(1.05, 0.99, 0.92), kSat(wash * 2.0));
  albedo = mix(albedo, albedo * vec3(0.95, 0.99, 1.07), kSat(-wash * 2.0));

  // painted edge light: broken, warm, never a continuous outline
  float edge = smoothstep(0.35, 0.8, vPaint.g) * smoothstep(0.34, 0.62, brush.g + data.g * 0.2);
  albedo = mix(albedo, min(albedo * 1.38 + vec3(0.05, 0.042, 0.03), vec3(0.95)), edge * 0.75);

  // painted crevice colour
  float ao = vPaint.r * mix(0.72, 1.0, data.r);

  KSurface s;
  s.albedo = albedo;
  s.Ng = Ng;
  s.N = kDabNormal(Ng, brush, info.w);
  s.ao = ao;
  s.gloss = info.y;
  s.metal = info.z;
  s.translucency = 0.0;
  #ifdef KINGDOM_CLOTH
    s.translucency = 0.5;
  #endif
  s.emissive = vec3(0.0);

  vec3 c = kPaintLight(s, vWP, brush, dist);
  c = kFog(c, vWP);
  if (uDebug == 1) c = albedo;
  if (uDebug == 2) c = s.N * 0.5 + 0.5;
  if (uDebug == 3) c = vec3(vPaint.r);
  if (uDebug == 4) c = vec3(vPaint.g);
  if (uDebug == 5) c = brush.rgb;
  outColor = vec4(c, 1.0);
}
`;
