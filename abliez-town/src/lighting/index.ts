import type { CityModule, Look } from '../core/types';
import { MOON_DIR } from '../core/canon';
const mod: CityModule = { name: 'lighting', async build(ctx) { /* agent 6: key + fill lights */ } };
export default mod;
/** placeholder look: agent 6 replaces it */
export function createLook(): Look {
  return {
    glsl: `vec3 skyRadiance(vec3 d){return mix(vec3(.020,.032,.036),vec3(.010,.018,.030),smoothstep(-.05,.5,d.y));}float fogSigma(vec3 p){return .0012*exp(-max(p.y,0.)/140.)+.00005;}vec3 fogAmbient(vec3 p,vec3 v){return mix(vec3(.030,.034,.030),vec3(.012,.022,.034),smoothstep(0.,300.,p.y));}float fogPhase(float c){float g=.55;return (1.-g*g)/(12.566*pow(1.+g*g-2.*g*c,1.5));}`,
    uniforms: {}, apply() {}, moon: () => ({ dir: MOON_DIR, irradiance: [0.17, 0.21, 0.26], angularRadius: 0.012 }), dome: () => 1,
    post: () => ({ exposure: 1, bloom: 0.06, halation: 0.02, distortion: 0.01, aberration: 0.0006, vignette: 0.25, grain: 0.012 }),
    gradeGlsl: `vec3 grade(vec3 c,vec2 uv){return clamp(c*(2.51*c+.03)/(c*(2.43*c+.59)+.14),0.,1.);}`,
  };
}
