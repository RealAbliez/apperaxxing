/**
 * Film export. Every frame is rendered to the end, however long that takes, encoded with WebCodecs, and each finished shot is saved in IndexedDB
 * as encoded packets. join() only copies packets into one MP4 and adds the soundtrack. A shot that was interrupted is rendered again from its first frame.
 */
import * as THREE from 'three';
import { AudioBufferSource, BufferTarget, canEncodeAudio, EncodedPacket, EncodedVideoPacketSource, Mp4OutputFormat, Output } from 'mediabunny';
import type { City } from '../core/city'; import type { FilmRendererAPI, ShotId } from '../core/types';
import { FPS, FRAMES } from '../core/canon';
import { SHOTS } from '../layout/shots';
export interface ExportOpts { height: 804 | 1608; passes: 64 | 128 | 256; shots: ShotId[] }
export interface ExportProgress { stage: 'render' | 'sound' | 'join'; shot: ShotId; frame: number; frames: number; pass: number; passes: number; secPerFrame: number; etaSec: number; /** something the viewer should know, such as a browser that cannot store anything */ note?: string }
/** for tests only: a tiny film with other sizes, passes and shot lengths */
export interface ExportOverride { width: number; height: number; passes: number; bitrate: number; build: string; range: Partial<Record<ShotId, [number, number]>> }
type Codec = 'avc' | 'hevc' | 'vp9' | 'av1';
interface Meta { id: string; build: string; shot: ShotId; codec: Codec; config: VideoDecoderConfig; width: number; height: number; frames: number; /** frame number inside the shot, byte length, key frame; in decoding order */ packets: [number, number, boolean][]; savedAt: number }
interface Saved { meta: Meta; data: Blob }

const GOP = 48, BT709 = { primaries: 'bt709', transfer: 'bt709', matrix: 'bt709', fullRange: false } as const;
/** most compatible first. Levels: 4.1 for 1920 x 804, 5.1 for 3840 x 1608 (high tier where 40 or 110 Mbit/s needs it) */
const CODECS: [Codec, string, string[], string[]][] = [
  ['avc', 'H.264', ['avc1.640029', 'avc1.640033', 'avc1.4d0029', 'avc1.4d0033'], ['avc1.640033', 'avc1.640034', 'avc1.4d0033']],
  ['hevc', 'HEVC', ['hvc1.1.6.H123.B0', 'hvc1.1.6.L153.B0'], ['hvc1.1.6.H153.B0', 'hvc1.1.6.L153.B0']],
  ['vp9', 'VP9', ['vp09.00.41.08.01.01.01.01.00', 'vp09.00.51.08'], ['vp09.00.51.08.01.01.01.01.00', 'vp09.00.51.08']],
  ['av1', 'AV1', ['av01.0.09H.08', 'av01.0.09M.08', 'av01.0.13M.08'], ['av01.0.13H.08', 'av01.0.13M.08']],
];
const why = (e: unknown) => (e as Error)?.message || (e as Error)?.name || String(e);

// ---------- storage ----------
const req = <T>(r: IDBRequest<T>) => new Promise<T>((ok, no) => { r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); });
class Store {
  private db: Promise<IDBDatabase> | null = null;
  private open() {
    return this.db ??= new Promise<IDBDatabase>((ok, no) => {
      const r = indexedDB.open('nevertide-film', 1); r.onupgradeneeded = () => { r.result.createObjectStore('meta', { keyPath: 'id' }); r.result.createObjectStore('data'); };
      r.onsuccess = () => { r.result.onversionchange = () => { r.result.close(); this.db = null; }; r.result.onclose = () => { this.db = null; }; ok(r.result); }; r.onerror = () => no(r.error); r.onblocked = () => no(new Error('another tab is holding the storage open'));
    }).catch(e => { this.db = null; throw e; });
  }
  private async tx<T>(mode: IDBTransactionMode, fn: (meta: IDBObjectStore, data: IDBObjectStore) => Promise<T> | T): Promise<T> {
    const t = (await this.open()).transaction(['meta', 'data'], mode), end = new Promise<void>((ok, no) => { t.oncomplete = () => ok(); t.onabort = () => no(t.error ?? new Error('the write was cancelled')); t.onerror = () => no(t.error); });
    end.catch(() => {}); let r: T; try { r = await fn(t.objectStore('meta'), t.objectStore('data')); } catch (e) { try { t.abort(); } catch { /* already over */ } throw e; } await end; return r;
  }
  metas() { return this.tx('readonly', m => req(m.getAll() as IDBRequest<Meta[]>)); }
  /** packets and their table go in together or not at all */
  put(s: Saved) { return this.tx('readwrite', async (m, d) => { m.put(s.meta); await req(d.put(s.data, s.meta.id)); }); }
  get(id: string) { return this.tx('readonly', async (m, d) => { const meta = await req(m.get(id) as IDBRequest<Meta | undefined>), data = await req(d.get(id) as IDBRequest<Blob | undefined>); return meta && data ? { meta, data } : null; }); }
  remove(ids: string[]) { return ids.length ? this.tx('readwrite', (m, d) => { for (const i of ids) { m.delete(i); d.delete(i); } }) : Promise.resolve(); }
}

// ---------- picture to YUV ----------
/** bottom-up RGBA to I420, BT.709, video range, chroma sited left as players expect. Done here because browsers disagree about the matrix they use for a canvas */
export function toI420(px: Uint8Array, w: number, h: number, out: Uint8Array) {
  const cw = w >> 1, Y = w * h, U = Y, V = Y + cw * (h >> 1);
  for (let y = 0; y < h; y++) { let s = (h - 1 - y) * w * 4, d = y * w; for (let x = 0; x < w; x++, s += 4) out[d++] = (px[s] * 11966 + px[s + 1] * 40254 + px[s + 2] * 4064 + 1081344) >> 16; }
  for (let y = 0; y < h >> 1; y++) {
    const a = (h - 1 - 2 * y) * w * 4, b = a - w * 4; for (let x = 0; x < cw; x++) {
      const c = x * 8, l = x ? c - 4 : c, r = c + 4; const R = px[a + l] + px[b + l] + 2 * (px[a + c] + px[b + c]) + px[a + r] + px[b + r], G = px[a + l + 1] + px[b + l + 1] + 2 * (px[a + c + 1] + px[b + c + 1]) + px[a + r + 1] + px[b + r + 1], B = px[a + l + 2] + px[b + l + 2] + 2 * (px[a + c + 2] + px[b + c + 2]) + px[a + r + 2] + px[b + r + 2];
      const i = y * cw + x; out[U + i] = (-6596 * R - 22189 * G + 28785 * B + 67371008) >> 19; out[V + i] = (28785 * R - 26145 * G - 2640 * B + 67371008) >> 19;
    }
  }
}

// ---------- encoder ----------
/** One shot's encoder. Raw frames are kept until their packet has arrived, so if the browser takes the encoder away in a long render, a new one carries on without losing a frame. */
class ShotEncoder {
  packets: { f: number; key: boolean; data: Uint8Array }[] = []; config: VideoDecoderConfig | null = null; private enc: VideoEncoder | null = null; private raw = new Map<number, Uint8Array>(); private free: Uint8Array[] = []; private error: unknown = null; private fails = 0; private wake: (() => void) | null = null;
  constructor(private cfg: VideoEncoderConfig, private w: number, private h: number) {}
  private start() {
    const mine = this.enc = new VideoEncoder({
      output: (c, m) => {
        if (mine !== this.enc) return; const f = Math.round(c.timestamp * FPS / 1e6), data = new Uint8Array(c.byteLength); c.copyTo(data); this.packets.push({ f, key: c.type === 'key', data }); if (m?.decoderConfig) this.config ??= { ...m.decoderConfig, colorSpace: BT709 };
        const r = this.raw.get(f); if (r) { this.raw.delete(f); this.free.push(r); } this.fails = 0; this.wake?.();
      }, error: e => { if (mine === this.enc) { this.error = e; this.wake?.(); } },
    }); mine.addEventListener('dequeue', () => this.wake?.()); mine.configure(this.cfg);
  }
  private feed(f: number, key: boolean) { const v = new VideoFrame(this.raw.get(f)! as Uint8Array<ArrayBuffer>, { format: 'I420', codedWidth: this.w, codedHeight: this.h, timestamp: Math.round(f * 1e6 / FPS), duration: Math.round(1e6 / FPS), colorSpace: BT709 }); try { this.enc!.encode(v, { keyFrame: key }); } finally { v.close(); } }
  /** run something on the encoder; if the encoder dies, replace it and send the unfinished frames again */
  private async safe(fn: () => void | Promise<void>) {
    for (let first = true; ; first = false) {
      try { if (this.error) throw this.error; if (!this.enc) this.start(); if (first) await fn(); else { const left = [...this.raw.keys()].sort((a, b) => a - b); left.forEach((f, i) => this.feed(f, i === 0)); await this.settle(); } if (this.error) throw this.error; return; }
      catch (e) {
        this.close(); this.error = null; const next = Math.min(...this.raw.keys()); if (++this.fails > 3 || this.packets.some(p => p.f > next)) throw new Error(`The video encoder stopped working (${why(e)}). Finished shots are saved. Start again to continue, or close other programs that use the graphics card.`); console.warn('video encoder replaced:', why(e));
      }
    }
  }
  private wait(ms: number) { return new Promise<boolean>(ok => { const t = setTimeout(() => { this.wake = null; ok(false); }, ms); this.wake = () => { clearTimeout(t); this.wake = null; ok(true); }; }); }
  /** backpressure: never let more than a couple of frames pile up */
  private async settle() { while (!this.error && this.enc!.encodeQueueSize > 2) if (!await this.wait(60000)) throw new Error('no answer for a minute'); }
  buffer() { return this.free.pop() ?? new Uint8Array(this.w * this.h * 3 / 2); }
  async add(f: number, data: Uint8Array) { this.raw.set(f, data); await this.safe(async () => { this.feed(f, f % GOP === 0); await this.settle(); }); }
  async finish(frames: number) {
    const flush = async () => { let t = 0; try { await Promise.race([this.enc!.flush(), new Promise((_, no) => { t = window.setTimeout(() => no(new Error('no answer for two minutes')), 120000); })]); } finally { clearTimeout(t); } };
    await this.safe(flush); while (this.raw.size && this.fails < 3) { const n = this.raw.size; await this.safe(flush); if (this.raw.size === n) break; }
    const seen = new Set(this.packets.map(p => p.f)); this.close(); if (seen.size !== frames || this.packets.length !== frames) throw new Error(`The video encoder returned ${this.packets.length} of ${frames} frames, so this shot was not saved. Try again, or use another browser.`); if (!this.packets[0].key || !this.config) throw new Error('The video encoder did not start the shot with a key frame.');
  }
  close() { const e = this.enc; this.enc = null; try { if (e && e.state !== 'closed') e.close(); } catch { /* already gone */ } }
}

/** parameter sets of an avcC / hvcC record as length-prefixed units, to repeat them in front of key frames */
function headerUnits(codec: Codec, d: Uint8Array): Uint8Array {
  const out: number[] = [], n = (codec === 'avc' ? d[4] & 3 : d[21] & 3) + 1; let p = 0; const unit = () => { const l = d[p] << 8 | d[p + 1]; for (let i = n - 1; i >= 0; i--) out.push(l >>> 8 * i & 255); for (let i = 0; i < l; i++) out.push(d[p + 2 + i]); p += 2 + l; };
  if (codec === 'avc') { p = 6; for (let i = d[5] & 31; i > 0; i--) unit(); for (let i = d[p++]; i > 0; i--) unit(); } else { p = 23; for (let a = d[22]; a > 0; a--) { p++; const c = d[p] << 8 | d[p + 1]; p += 2; for (let i = 0; i < c; i++) unit(); } } return new Uint8Array(out);
}
const bytes = (b: AllowSharedBufferSource | undefined) => !b ? new Uint8Array(0) : ArrayBuffer.isView(b) ? new Uint8Array(b.buffer, b.byteOffset, b.byteLength) : new Uint8Array(b);
const same = (a: Uint8Array, b: Uint8Array) => a.length === b.length && a.every((v, i) => v === b[i]);

/** changes whenever the site is built again: the entry file carries a hash of everything it loads */
function buildId() { const s = [...document.querySelectorAll<HTMLScriptElement>('script[type=module][src]')].map(x => new URL(x.src, location.href).pathname.split('/').pop()).sort().join('+'); return (globalThis as { NEVERTIDE_BUILD?: string }).NEVERTIDE_BUILD ?? (s || 'inline'); }

export class FilmExporter {
  private store = new Store(); /** shots that could not be stored, kept while the page is open */ private kept = new Map<string, Saved>(); private pick = new Map<string, Promise<{ codec: Codec; name: string; cfg: VideoEncoderConfig } | null>>(); private noStore = '';
  constructor(public gl: THREE.WebGLRenderer, public canvas: HTMLCanvasElement, public city: City, public film: FilmRendererAPI, private test?: ExportOverride) {}
  private size(o: ExportOpts) { const h = this.test?.height ?? o.height, w = this.test?.width ?? Math.round(o.height * 1920 / 804); return { w, h, passes: this.test?.passes ?? o.passes, bitrate: this.test?.bitrate ?? (o.height === 804 ? 40e6 : 110e6) }; }
  private build() { return this.test?.build ?? buildId(); }
  private id(o: ExportOpts, s: ShotId) { const z = this.size(o); return `${this.build()}|${z.w}x${z.h}|${z.passes}|${s}`; }
  private range(s: ShotId): [number, number] { const d = SHOTS[s - 1]; return this.test?.range[s] ?? [Math.round(d.start * FPS), Math.round(d.end * FPS)]; }
  private order(o: ExportOpts) { return [...new Set(o.shots)].sort((a, b) => a - b); }

  private choose(o: ExportOpts) {
    const z = this.size(o), k = `${z.w}x${z.h}`; let p = this.pick.get(k); if (p) return p;
    this.pick.set(k, p = (async () => {
      if (typeof VideoEncoder === 'undefined') return null;
      for (const [codec, name, lo, hi] of CODECS) for (const c of z.h > 900 ? hi : lo) for (const mode of ['variable', undefined] as const) {
        const cfg: VideoEncoderConfig = { codec: c, width: z.w, height: z.h, bitrate: z.bitrate, framerate: FPS, latencyMode: 'quality', ...(mode ? { bitrateMode: mode } : {}), ...(codec === 'avc' ? { avc: { format: 'avc' } } : {}), ...(codec === 'hevc' ? { hevc: { format: 'hevc' } } as object : {}) };
        try { if ((await VideoEncoder.isConfigSupported(cfg)).supported) return { codec, name, cfg }; } catch { /* not a string this browser knows */ }
      } return null;
    })()); return p;
  }
  private async audioCodec(): Promise<'aac' | 'opus' | null> { for (const c of ['aac', 'opus'] as const) try { if (await canEncodeAudio(c, { numberOfChannels: 2, sampleRate: 48000, bitrate: 256000 })) return c; } catch { /* next */ } return null; }
  async codecs(o: ExportOpts = { height: 804, passes: 64, shots: [] }): Promise<{ video: string | null; audio: string | null }> { const a = await this.audioCodec(); return { video: (await this.choose(o))?.name ?? null, audio: a === 'aac' ? 'AAC' : a === 'opus' ? 'Opus' : null }; }

  private async metas(): Promise<Meta[]> { let m: Meta[] = []; try { m = await this.store.metas(); this.noStore = ''; } catch (e) { this.noStore = why(e); } return [...m.filter(x => !this.kept.has(x.id)), ...[...this.kept.values()].map(k => k.meta)]; }
  async saved(o: ExportOpts): Promise<ShotId[]> { const have = new Map((await this.metas()).map(m => [m.id, m])), c = await this.choose(o); return this.order(o).filter(s => { const m = have.get(this.id(o, s)), [a, b] = this.range(s); return !!m && m.frames === b - a && m.packets.length === b - a && (!c || m.codec === c.codec); }); }
  async clear(o?: ExportOpts): Promise<void> { const ids = o ? this.order(o).map(s => this.id(o, s)) : null; for (const k of [...this.kept.keys()]) if (!ids || ids.includes(k)) this.kept.delete(k); try { await this.store.remove(ids ?? (await this.store.metas()).map(m => m.id)); } catch (e) { throw new Error(`The saved shots could not be deleted (${why(e)}). Clear this site's data in the browser settings.`); } }

  async run(o: ExportOpts, onProgress: (p: ExportProgress) => void, signal: AbortSignal): Promise<void> {
    const { w, h, passes } = this.size(o), v = await this.choose(o); if (!v) throw new Error(`This browser cannot encode ${w} x ${h} video. Use a recent Chrome or Edge on a computer.`);
    const all = await this.metas(), old = all.filter(m => m.build !== this.build() && !this.kept.has(m.id)).map(m => m.id); if (old.length) await this.store.remove(old).catch(() => {}); // shots of an older version of the film can never be joined to new ones
    let note: string | undefined; if (this.noStore) note = `This browser does not let the page store files (${this.noStore}). Keep this tab open until the film is saved: a reload loses finished shots.`;
    else { for (const k of [...this.kept.values()]) try { await this.store.put(k); this.kept.delete(k.meta.id); } catch { /* still no room */ } await navigator.storage?.persist?.().catch(() => false); }
    const have = new Set(await this.saved(o)), todo = this.order(o).filter(s => !have.has(s)); let left = todo.reduce((n, s) => n + this.range(s)[1] - this.range(s)[0], 0); if (!todo.length || signal.aborted) return;
    const g = this.gl.getContext() as WebGL2RenderingContext, px = new Uint8Array(w * h * 4); let spf = 0; const lock = await (navigator as Navigator & { wakeLock?: { request(t: string): Promise<{ release(): Promise<void> }> } }).wakeLock?.request('screen').catch(() => null);
    const lost = (s: ShotId, f: number) => new Error(`The graphics driver reset in shot ${s}, frame ${f + 1}. Reload the page and start again: finished shots are saved.`);
    try {
      for (const shot of todo) {
        const [a, b] = this.range(shot), frames = b - a, enc = new ShotEncoder(v.cfg, w, h); try {
          for (let f = 0; f < frames; f++) {
            const t0 = performance.now(), say = (pass: number) => { const now = (performance.now() - t0) / 1000, est = spf || (pass ? now * passes / pass : 0); onProgress({ stage: 'render', shot, frame: f, frames, pass, passes, secPerFrame: est, etaSec: Math.max(0, est * left - Math.min(now, est)), note }); };
            if (g.isContextLost()) throw lost(shot, f); await this.film.begin(this.city, { shot, t: (a + f) / FPS, w, h, passes, view: 'beauty', signal }); say(0);
            for (; ;) { if (signal.aborted) return; const r = await this.film.step(); if (g.isContextLost()) throw lost(shot, f); if (signal.aborted) return; say(r.pass); if (r.done) { if (r.pass < passes) throw lost(shot, f); break; } }
            this.film.present(); g.bindFramebuffer(g.READ_FRAMEBUFFER, null); if (g.drawingBufferWidth !== w || g.drawingBufferHeight !== h) throw new Error(`This browser reduced the picture to ${g.drawingBufferWidth} x ${g.drawingBufferHeight}. Free some graphics memory or choose the smaller size.`);
            g.readPixels(0, 0, w, h, g.RGBA, g.UNSIGNED_BYTE, px); const err = g.getError(); if (g.isContextLost()) throw lost(shot, f); if (err === g.OUT_OF_MEMORY) throw new Error('The graphics card ran out of memory. Close other programs or choose the smaller size.');
            const yuv = enc.buffer(); toI420(px, w, h, yuv); await enc.add(f, yuv); left--; const s = (performance.now() - t0) / 1000; spf = spf ? spf * 0.8 + s * 0.2 : s;
          }
          onProgress({ stage: 'render', shot, frame: frames, frames, pass: 0, passes, secPerFrame: spf, etaSec: spf * left, note }); await enc.finish(frames);
          const s: Saved = { meta: { id: this.id(o, shot), build: this.build(), shot, codec: v.codec, config: enc.config!, width: w, height: h, frames, packets: enc.packets.map(p => [p.f, p.data.length, p.key]), savedAt: Date.now() }, data: new Blob(enc.packets.map(p => p.data as Uint8Array<ArrayBuffer>)) };
          if (this.noStore) this.kept.set(s.meta.id, s); else try { await this.store.put(s); } catch (e) { this.kept.set(s.meta.id, s); throw new Error(`Shot ${shot} is finished but could not be stored (${why(e)}). It is kept while this tab stays open. Free some disk space, then start again.`); }
        } finally { enc.close(); }
      }
    } finally { await lock?.release().catch(() => {}); }
  }

  async join(o: ExportOpts, onProgress: (p: ExportProgress) => void): Promise<Blob> {
    const list = this.order(o), shots: Saved[] = []; let total = 0; const { passes } = this.size(o);
    for (const s of list) { const id = this.id(o, s), k = this.kept.get(id) ?? await this.store.get(id).catch(e => { throw new Error(`The saved shots cannot be read (${why(e)}).`); }); if (!k) throw new Error(`Shot ${s} is not finished yet.`); if (shots[0] && k.meta.codec !== shots[0].meta.codec) throw new Error('The saved shots use different video formats. Clear them and render again in one browser.'); shots.push(k); total += k.meta.frames; }
    if (!shots.length) throw new Error('There are no shots to join.'); const say = (stage: 'sound' | 'join', shot: ShotId, frame: number) => onProgress({ stage, shot, frame, frames: total, pass: 0, passes, secPerFrame: 0, etaSec: 0 });
    say('sound', list[0], 0); const ac = await this.audioCodec(); let sound: AudioBuffer | null = null; if (ac) { const { renderSoundtrack } = await import('../atmos/sound'); sound = this.cut(await renderSoundtrack(48000), list); } else console.warn('no audio encoder: the film has no sound');
    const first = shots[0].meta, out = new Output({ format: new Mp4OutputFormat({ fastStart: 'in-memory' }), target: new BufferTarget() }), video = new EncodedVideoPacketSource(first.codec); out.addVideoTrack(video, { frameRate: FPS }); const audio = sound && ac ? new AudioBufferSource({ codec: ac, bitrate: 256000 }) : null; if (audio) out.addAudioTrack(audio); out.setMetadataTags({ title: 'Nevertide' });
    try {
      await out.start(); const base = bytes(first.config.description), pics = async () => {
        let at = 0, n = 0; for (const { meta, data } of shots) {
          const buf = new Uint8Array(await data.arrayBuffer()), desc = bytes(meta.config.description), extra = !same(desc, base) && (meta.codec === 'avc' || meta.codec === 'hevc') ? headerUnits(meta.codec, desc) : null; let p = 0;
          for (const [f, len, key] of meta.packets) { let d = buf.subarray(p, p += len); if (key && extra) { const e = new Uint8Array(extra.length + len); e.set(extra); e.set(d, extra.length); d = e; } await video.add(new EncodedPacket(d, key ? 'key' : 'delta', (at + f) / FPS, 1 / FPS), n++ ? undefined : { decoderConfig: first.config }); }
          if (p !== buf.length) throw new Error(`Shot ${meta.shot} is damaged. Clear it and render it again.`); at += meta.frames; say('join', meta.shot, at);
        } video.close();
      };
      await Promise.all([pics(), audio ? audio.add(sound!).then(() => audio.close()) : null]); await out.finalize();
    } catch (e) { await out.cancel().catch(() => {}); throw e; }
    return new Blob([out.target.buffer!], { type: 'video/mp4' });
  }
  /** the soundtrack under the chosen shots only */
  private cut(b: AudioBuffer, list: ShotId[]): AudioBuffer {
    const r = list.map(s => this.range(s)), n = r.reduce((k, [a, e]) => k + e - a, 0); if (n === FRAMES) return b; const k = b.sampleRate / FPS, o = new AudioBuffer({ length: Math.max(1, Math.round(n * k)), numberOfChannels: b.numberOfChannels, sampleRate: b.sampleRate });
    for (let c = 0; c < b.numberOfChannels; c++) { let at = 0; for (const [a, e] of r) { o.copyToChannel(b.getChannelData(c).subarray(Math.round(a * k), Math.round(e * k)) as Float32Array<ArrayBuffer>, c, Math.round(at * k)); at += e - a; } } return o;
  }
}
