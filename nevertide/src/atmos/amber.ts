/** the glow maps hold a few yellow lamps; water and mist show city light as amber, never as yellow-green */
export const AMBER_GLSL = /* glsl */`vec3 toAmber(vec3 c){float w=smoothstep(.85,.35,c.b/max(c.g,1e-6));c.g=mix(c.g,min(c.g,c.r*.58),w);return c;}`;
