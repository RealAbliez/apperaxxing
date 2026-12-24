/** step 7: false until the soundtrack exists. The page then offers no sound button and says so */
export const HAS_SOUND: boolean = false;
/** agent 8 replaces this */
export async function renderSoundtrack(sampleRate = 48000): Promise<AudioBuffer> { return new OfflineAudioContext(2, 30 * sampleRate, sampleRate).startRendering(); }
