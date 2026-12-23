/**
 * WIND: one breeze for the whole city, the same formula in TypeScript and GLSL, so cloth, cables, rain and steam lean together.
 * wind(p, t) = metres per second at world position p, film time t. It comes over the Wall (north-west), is weak and channelled along the street in the Drop,
 * and grows with height. Sums of sines only: smooth, pure, no state, no noise lookups.
 */
import type { V3 } from '../core/types';
import { smoothstep } from '../core/rng';

export function wind(p: V3, t: number): V3 {
  const [x, y, z] = p, up = smoothstep(20, 320, y), can = 1 - smoothstep(110, 190, y); // can: inside the canyon
  const g = 0.5 + 0.28 * Math.sin(t * 0.61 + x * 0.021 + z * 0.034) + 0.22 * Math.sin(t * 1.13 + 1.7 - z * 0.071 + y * 0.05); // gusts travelling down the street
  const e = Math.sin(t * 0.83 + z * 0.19 + 0.6) * 0.6 + Math.sin(t * 1.9 + z * 0.43 + y * 0.31 + x * 0.27) * 0.4; // eddies across it
  const s = 0.25 + 0.55 * g + up * (3.2 + 2.6 * g);
  return [s * (0.10 * can + 0.52 * (1 - can)) + 0.22 * e * (1 + up), 0.05 * e, s * (0.92 * can + 0.72 * (1 - can))];
}
export const WIND_GLSL = /* glsl */`
#ifndef WIND_GLSL
#define WIND_GLSL
vec3 wind(vec3 p,float t){
  float up=smoothstep(20.,320.,p.y),can=1.-smoothstep(110.,190.,p.y);
  float g=.5+.28*sin(t*.61+p.x*.021+p.z*.034)+.22*sin(t*1.13+1.7-p.z*.071+p.y*.05),e=sin(t*.83+p.z*.19+.6)*.6+sin(t*1.9+p.z*.43+p.y*.31+p.x*.27)*.4,s=.25+.55*g+up*(3.2+2.6*g);
  return vec3(s*(.10*can+.52*(1.-can))+.22*e*(1.+up),.05*e,s*(.92*can+.72*(1.-can)));
}
#endif
`;
