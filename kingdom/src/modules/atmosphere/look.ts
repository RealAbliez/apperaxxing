/** The picture's constants in one place: tone curve, exposure, light and air colours of both worlds. */
import { Color, Vector3 } from 'three';
import { hex } from '../../core/uniforms';

/**
 * Tone curve. Straight up to KNEE, so painted colours reach the screen as painted, then a soft shoulder that never clips.
 * The sky is a finished painting: its shader runs the curve backwards (kUntone) before the frame runs it forwards.
 */
export const KNEE = 0.7;
export const EXPOSURE = { up: 1.0, low: 1.55 };

export const K_TONE = /* glsl */ `
const float K_KNEE = ${KNEE.toFixed(3)};
vec3 kTone(vec3 x) {
  float p = max(x.r, max(x.g, max(x.b, 1e-5))), q = max(p - K_KNEE, 0.0);
  float t = min(p, K_KNEE) + (1.0 - K_KNEE) * q / (q + 1.0 - K_KNEE);
  vec3 r = x / p;
  return mix(r, vec3(1.0), smoothstep(1.6, 14.0, p) * 0.8) * t;  // very bright light bleaches, like paint running out of pigment
}
vec3 kUntone(vec3 c) {
  float m = max(c.r, max(c.g, max(c.b, 1e-5))), k = min((max(m, K_KNEE) - K_KNEE) / (1.0 - K_KNEE), 0.82);
  return c * ((min(m, K_KNEE) + (1.0 - K_KNEE) * k / (1.0 - k)) / m);
}
`;

/** The same backwards curve for colours prepared on the CPU. */
export function untone(c: Color): Color {
  const m = Math.max(c.r, c.g, c.b, 1e-5), k = Math.min((Math.max(m, KNEE) - KNEE) / (1 - KNEE), 0.82);
  return c.multiplyScalar((Math.min(m, KNEE) + (1 - KNEE) * k / (1 - k)) / m);
}

export const LOOK = {
  up: {
    key: new Color(1.09, 0.885, 0.455),                 // low sun. Ivory in full light lands on about 235, 215, 180, in shade on 150, 135, 150
    sky: new Color(0.50, 0.59, 0.76), side: new Color(0.410, 0.392, 0.545), bounce: new Color(0.36, 0.27, 0.235),
    shade: hex('#6D6C9A'),
    fogDensity: 0.0015,
  },
  low: {
    key: hex('#7FBFC4', 0.32), keyDir: new Vector3(-0.32, 0.86, 0.40).normalize(),
    sky: hex('#5E9EA0', 0.56), side: hex('#376A7E', 0.52), bounce: hex('#54427A', 0.46),
    shade: hex('#1D3A48'), shaft: hex('#FFD894', 2.4),
  },
} as const;
