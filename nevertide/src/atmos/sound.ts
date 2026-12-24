/** THE SOUNDTRACK: 30 s of stereo made in code, the same every time. The scenes are in ./sound, one file each; kit.ts has the tools, master.ts the last desk. */
import { Kit, LEN } from './sound/kit';
import { master } from './sound/master';
import { reveal } from './sound/reveal';
import { rise } from './sound/rise';
import { score } from './sound/score';
import { crowd, drop, sign, wok } from './sound/street';
import { lowtide } from './sound/water';
import { hush, whale } from './sound/whale';

export const HAS_SOUND: boolean = true;
export const PARTS = { lowtide, drop, crowd, wok, sign, rise, hush, whale, reveal, score };
/** `only`: some parts, as they enter the last desk. For tools/sound.mjs */
export async function renderParts(sampleRate: number, only = Object.keys(PARTS) as (keyof typeof PARTS)[]): Promise<AudioBuffer> {
  const ctx = new OfflineAudioContext(2, Math.round(LEN * sampleRate), sampleRate), k = new Kit(ctx); for (const p of only) { PARTS[p](k); await new Promise(r => setTimeout(r)); /* the page stays alive */ } return ctx.startRendering();
}
export async function renderSoundtrack(sampleRate = 48000): Promise<AudioBuffer> { return master(await renderParts(sampleRate), -17, -1.4); }
