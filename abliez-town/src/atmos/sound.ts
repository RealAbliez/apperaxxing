/** agent 8 replaces this */
export async function renderSoundtrack(sampleRate = 48000): Promise<AudioBuffer> { return new OfflineAudioContext(2, 30 * sampleRate, sampleRate).startRendering(); }
