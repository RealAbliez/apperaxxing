/** Small lights come from sockets: SKT_light_<colour>_<nn>, optional extras radius (m) and intensity (1 = lantern). */
import { Color } from 'three';
import type { BakedLight, Socket } from './types';

/** Falloff colours from the style guide, section 2.2. */
export const LIGHT_COLORS: Record<string, string> = {
  amber: '#FF8E32', green: '#35D06A', magenta: '#D52C8C', violet: '#6B3FD0', window: '#FFB060', fire: '#FF7A28',
};
/** Hot core colours for bulbs, glass and sprites. */
export const LIGHT_CORES: Record<string, string> = {
  amber: '#FFD08A', green: '#C6FF8A', magenta: '#FF9AD0', violet: '#C9A6FF', window: '#FFDCA0', fire: '#FFE0A0',
};

export function bakedLight(s: Socket): BakedLight | null {
  if (s.kind !== 'light') return null;
  const key = s.detail.split('_')[0];
  return {
    position: s.position, color: new Color(LIGHT_COLORS[key] ?? LIGHT_COLORS.amber),
    radius: Number(s.extras.radius ?? 7) * s.scale, intensity: Number(s.extras.intensity ?? 1) * s.scale,
  };
}
