/** Owned by the atmosphere agent. Shadows, ambient, baked light volume, shafts and fog for every material. */
import { K_ATMOSPHERE_1 } from './glsl1';
import { K_ATMOSPHERE_2 } from './glsl2';

export const ATMO2 = new URLSearchParams(location.search).get('atmo') !== '1';
export const K_ATMOSPHERE = ATMO2 ? K_ATMOSPHERE_2 : K_ATMOSPHERE_1;
