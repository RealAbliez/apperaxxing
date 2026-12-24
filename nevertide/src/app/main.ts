/** The page: PREVIEW plays live, STILL refines one frame, RENDER VIDEO exports. Film content never reads a clock: only the player does. */
import * as THREE from 'three';
import { City } from '../core/city'; import { MODULES } from '../core/registry'; import { FPS, FRAMES, DURATION } from '../core/canon';
import { SHOTS, shotAt } from '../layout/shots'; import type { FilmRendererAPI, ShotId } from '../core/types';
import type { ExportOpts, FilmExporter } from '../renderer/video';
import { STILLS } from './stills';
const $ = <T extends HTMLElement = HTMLElement>(id: string) => document.getElementById(id) as T; const val = (id: string) => $<HTMLSelectElement>(id).value;
const canvas = $<HTMLCanvasElement>('view'), hud = $('hud'), note = (id: string, s: string) => { $(id).textContent = s; };
let mode = 'preview' as 'preview' | 'still' | 'render', frame = 0, playing = false, ready = false; let city: City, film: FilmRendererAPI, gl: THREE.WebGLRenderer, exporter: FilmExporter | null = null;
let audio: { ctx: AudioContext; buf: AudioBuffer; src?: AudioBufferSourceNode; gain: GainNode } | null = null, soundOn = true, job: AbortController | null = null, busy: Promise<void> = Promise.resolve(), pngReady = false, mp4: Blob | null = null;
const hm = (s: number) => { s = Math.max(0, Math.round(s)); const h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60); return h ? `${h} h ${m} min` : m ? `${m} min ${s % 60} s` : `${s} s`; };
/** one user of the GPU at a time, strictly in turn: a new job cancels the current one and starts only when that has really stopped. A job that was overtaken while it waited never starts */
function own<T>(fn: (signal: AbortSignal) => Promise<T>): Promise<T | undefined> {
  job?.abort(); const c = job = new AbortController();
  const run = busy.then(async () => { if (c.signal.aborted) return undefined; try { return await fn(c.signal); } catch (e) { if (!c.signal.aborted) { console.error(e); hud.textContent = 'Something went wrong: ' + ((e as Error)?.message ?? e); } return undefined; } finally { if (job === c) job = null; } });
  busy = run.then(() => { }); return run;
}

// ---------- timeline ----------
$('shots').append(...SHOTS.map(s => { const b = document.createElement('button'); b.style.flex = String(s.end - s.start); b.tabIndex = -1; b.dataset.id = String(s.id); b.textContent = s.name[0] + s.name.slice(1).toLowerCase(); const t = document.createElement('span'); t.textContent = `${s.start}–${s.end} s`; b.append(t); return b; }));
function showFrame() { const s = shotAt(frame / FPS); $('head').style.left = `${(frame + 0.5) / FRAMES * 100}%`; $('timeline').setAttribute('aria-valuenow', String(frame)); for (const b of $('shots').children) b.classList.toggle('on', (b as HTMLElement).dataset.id === String(s.id)); }
function seek(f: number) { frame = Math.max(0, Math.min(FRAMES - 1, Math.round(f))); pngReady = false; $<HTMLButtonElement>('save-png').disabled = true; showFrame(); if (!ready) return; if (playing) startClock(); else if (mode !== 'render') draft(); }
const tl = $('timeline'); const at = (e: PointerEvent) => { const r = tl.getBoundingClientRect(); return (e.clientX - r.left) / r.width * FRAMES; }; let downX = 0;
tl.addEventListener('pointerdown', e => { if (mode === 'render' && job) return; tl.setPointerCapture(e.pointerId); downX = e.clientX; });
tl.addEventListener('pointermove', e => { if (tl.hasPointerCapture(e.pointerId) && Math.abs(e.clientX - downX) > 3) seek(at(e)); });
tl.addEventListener('pointerup', e => { if (!tl.hasPointerCapture(e.pointerId)) return; const f = at(e); if (Math.abs(e.clientX - downX) <= 3) { const s = shotAt(Math.min(DURATION - 1e-3, f / FPS)); seek(e.clientY - tl.getBoundingClientRect().top < 34 ? s.start * FPS : f); } else seek(f); });
addEventListener('keydown', e => { if ((e.target as HTMLElement).matches('select,input')) return; if (mode === 'render' && job) return; const k = e.key; if (k === ' ' && !(e.target as HTMLElement).matches('button')) { e.preventDefault(); if (mode === 'preview') toggle(); } else if (k === 'ArrowRight') seek(frame + (e.shiftKey ? FPS : 1)); else if (k === 'ArrowLeft') seek(frame - (e.shiftKey ? FPS : 1)); else if (k >= '1' && k <= '5') seek(SHOTS[+k - 1].start * FPS); });

// ---------- preview ----------
let clock0 = 0, width = 960, slow = 0, fast = 0; const now = () => audio && soundOn && audio.ctx.state === 'running' ? audio.ctx.currentTime : performance.now() / 1000;
function stopSound() { try { audio?.src?.stop(); } catch { /* not started */ } if (audio) audio.src = undefined; }
function startClock() { stopSound(); if (audio && soundOn && playing) { const s = audio.ctx.createBufferSource(); s.buffer = audio.buf; s.connect(audio.gain); s.start(0, frame / FPS); audio.src = s; } clock0 = now() - frame / FPS; }
const size = (w: number) => ({ w: w & ~1, h: Math.round(w * 804 / 1920) & ~1 });
async function loop(signal: AbortSignal) {
  startClock(); while (playing && !signal.aborted) { await new Promise(r => requestAnimationFrame(r)); let t = now() - clock0; if (t >= DURATION) { frame = 0; startClock(); t = 0; } frame = Math.min(FRAMES - 1, Math.floor(t * FPS)); showFrame();
    if (val('pq') !== 'auto') width = +val('pq'); const t0 = performance.now(); await film.renderFrame(city, { shot: shotAt(frame / FPS).id, t: frame / FPS, ...size(width), passes: 2, signal }); const ms = performance.now() - t0;
    if (val('pq') === 'auto') { slow = ms > 55 ? slow + 1 : 0; fast = ms < 18 ? fast + 1 : 0; if (slow > 4 && width > 480) { width -= 160; slow = 0; } if (fast > 40 && width < 1440) { width += 160; fast = 0; } } hud.textContent = `Preview  ${(frame / FPS).toFixed(1)} s  ${width} px wide  ${(1000 / Math.max(1, ms)).toFixed(0)} fps`; }
}
function toggle(on = !playing) { playing = on; note('play', on ? 'Pause' : 'Play'); if (on) own(loop); else { stopSound(); draft(); } }
/** paused: quick clean-up of the current frame so scrubbing stays readable */
const draft = () => own(async signal => { await film.renderFrame(city, { shot: shotAt(frame / FPS).id, t: frame / FPS, ...size(960), passes: 8, signal }); if (!signal.aborted) hud.textContent = `Frame ${frame}  ${(frame / FPS).toFixed(2)} s`; });

// ---------- still ----------
const refine = () => own(async signal => {
  const n = +val('sp'), h = +val('sh'), t0 = performance.now(); pngReady = false; note('refine', 'Stop'); try { await film.begin(city, { shot: shotAt(frame / FPS).id, t: frame / FPS, w: h === 804 ? 1920 : 3840, h, passes: n, signal }); let shown = 0; for (;;) { const r = await film.step(); r.pass = Math.min(r.pass, r.total); if (signal.aborted) return; if (r.done || performance.now() - shown > 250) { film.present(); shown = performance.now(); } $<HTMLProgressElement>('sbar').value = r.pass / r.total; const s = (performance.now() - t0) / 1000; hud.textContent = `Frame ${frame}  pass ${r.pass} of ${r.total}`; note('snote', r.done ? `Finished in ${hm(s)}.` : `About ${hm(s / r.pass * (r.total - r.pass))} left.`); if (r.done) break; } pngReady = true; $<HTMLButtonElement>('save-png').disabled = false; } finally { note('refine', 'Refine this frame'); } });

// ---------- saving: Claude's downloads capability when hosted there, a normal download anywhere else ----------
async function save(filename: string, blob: Blob) { const c = (window as any).claude; const d = c?.use ? await c.use('downloads').catch(() => null) : null; if (d) { try { await d.save({ filename, data: blob }); } catch (e: any) { if (e?.code !== 'declined') throw e; } return; } const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = filename; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 60000); }

// ---------- render ----------
const eo = (): ExportOpts => ({ height: +val('rh') as 804 | 1608, passes: +val('rp') as 64 | 128 | 256, shots: SHOTS.map(s => s.id) }); const state = new Map<ShotId, string>();
function list() { $('rlist').replaceChildren(...SHOTS.map(s => { const li = document.createElement('li'), b = document.createElement('b'), st = state.get(s.id) ?? 'Not rendered'; b.textContent = `${s.id}. ${s.name[0] + s.name.slice(1).toLowerCase()}`; li.append(b, st); li.classList.toggle('done', st === 'Saved'); return li; })); }
async function refreshSaved() { if (!exporter) return; state.clear(); const ids = await exporter.saved(eo()); for (const i of ids) state.set(i, 'Saved'); list(); note('go', ids.length === 5 ? 'Join the film' : ids.length ? 'Resume' : 'Render the film'); mp4 = null; $<HTMLButtonElement>('save-mp4').disabled = true; }
const renderFilm = () => own(async signal => {
  const o = eo(), ex = exporter!; for (const id of ['rh', 'rp', 'clear']) $<HTMLSelectElement>(id).disabled = true; note('go', 'Pause'); try {
    const c = await ex.codecs(); if (!c.video) { note('rnote', 'This browser cannot encode video. Use a recent Chrome or Edge on a computer.'); return; }
    await ex.run(o, p => { state.set(p.shot, `Frame ${p.frame} of ${p.frames}`); list(); $<HTMLProgressElement>('rbar').value = (p.frame + p.pass / p.passes) / p.frames; hud.textContent = `Shot ${p.shot}, frame ${p.frame} of ${p.frames}, pass ${p.pass} of ${p.passes}`; note('rnote', `${p.secPerFrame.toFixed(1)} s per frame. About ${hm(p.etaSec)} left for the whole film.${p.note ? ' ' + p.note : ''}`); }, signal);
    if (signal.aborted) { note('rnote', 'Paused. Finished shots are saved in this browser.'); return; } note('rnote', 'Adding sound and joining the shots.'); mp4 = await ex.join(o, () => {}); $<HTMLButtonElement>('save-mp4').disabled = false; note('rnote', `The film is ready: ${(mp4!.size / 1048576).toFixed(1)} MB.`);
  } finally { const m = mp4; await refreshSaved(); mp4 = m; $<HTMLButtonElement>('save-mp4').disabled = !m; for (const id of ['rh', 'rp', 'clear']) $<HTMLSelectElement>(id).disabled = false; } });

// ---------- wiring ----------
function setMode(m: typeof mode) { if (m === mode) return; mode = m; playing = false; note('play', 'Play'); stopSound(); for (const x of ['preview', 'still', 'render']) { $('p-' + x).hidden = x !== m; $('m-' + x).setAttribute('aria-selected', String(x === m)); } if (!ready) return; if (m === 'render') { own(async () => {}); refreshSaved(); } else draft(); }
document.querySelectorAll<HTMLElement>('[data-mode]').forEach(b => b.onclick = () => setMode(b.dataset.mode as typeof mode));
$('play').onclick = () => { if (ready) { audio?.ctx.resume(); toggle(); } }; $('sound').onclick = () => { soundOn = !soundOn; note('sound', soundOn ? 'Sound on' : 'Sound off'); $('sound').setAttribute('aria-pressed', String(soundOn)); if (playing) startClock(); };
$('refine').onclick = () => { if (!ready) return; if ($('refine').textContent === 'Stop') job?.abort(); else refine(); }; $('prev').onclick = () => seek(frame - 1); $('next').onclick = () => seek(frame + 1);
$('save-png').onclick = () => pngReady && canvas.toBlob(b => b && save(`nevertide-frame-${String(frame).padStart(3, '0')}.png`, b), 'image/png');
$('go').onclick = () => { if (!ready || !exporter) return; if ($('go').textContent === 'Pause') job?.abort(); else renderFilm(); }; $('save-mp4').onclick = () => mp4 && save('nevertide.mp4', mp4); $('clear').onclick = async () => { await exporter?.clear(); refreshSaved(); }; for (const id of ['rh', 'rp']) $(id).onchange = refreshSaved;
$('stills').replaceChildren(...(STILLS.length ? [Object.assign(document.createElement('h2'), { textContent: 'Finished frames' })] : []), ...STILLS.map(s => { const f = document.createElement('figure'), i = new Image(), c = document.createElement('figcaption'); i.src = s.src; i.alt = s.alt; i.width = 1920; i.height = 804; i.loading = 'lazy'; c.textContent = s.caption; f.append(i, c); return f; }));
if (STILLS.length) $('load').style.backgroundImage = `linear-gradient(#05080b99,#05080b99),url(${STILLS[STILLS.length - 1].src})`;
showFrame(); list();
(async () => {
  try { gl = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); } catch { note('load-msg', 'This film needs WebGL 2. Try a recent Chrome, Edge or Firefox on a computer.'); return; }
  if (!gl.getContext().getExtension('EXT_color_buffer_float')) { note('load-msg', 'This graphics chip cannot draw to floating-point images, which the film needs. The finished frames are below.'); return; }
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); job?.abort(); playing = false; hud.textContent = 'The graphics driver reset. Reload the page: finished shots are saved.'; });
  const NAMES: Record<string, string> = { materials: 'Mixing materials', layout: 'Drawing the plan', archHigh: 'Pouring the Wall', archLow: 'Stacking the Drop', life: 'Waking people up', atmos: 'Starting the rain', lighting: 'Switching on the lights', ready: 'Ready' }; const bar = $<HTMLProgressElement>('load-bar'); let k = 0;
  const say = (m: string, v: number) => { if (v >= 0) k = v; bar.value = 0.12 + 0.8 * k; note('load-msg', NAMES[m] ?? 'Building the city'); }; say('materials', 0); await new Promise(r => setTimeout(r, 30));
  const [{ createMaterials }, { createRenderer }, { createLook }] = await Promise.all([import('../materials/index'), import('../renderer/index'), import('../lighting/index')]);
  city = new City(await createMaterials(gl)); city.progress = say; await city.build(MODULES); if (city.errors.length) throw new Error('part of it failed (' + city.errors.map(e => e.split(':')[0]).join(', ') + '). Reload the page to try again.'); film = await createRenderer(gl, createLook());
  try { const { FilmExporter } = await import('../renderer/video'); exporter = new FilmExporter(gl, canvas, city, film); } catch (e) { console.warn('export unavailable', e); }
  try { const { renderSoundtrack, HAS_SOUND } = await import('../atmos/sound'); $('sound').hidden = !HAS_SOUND; $('nosound').hidden = HAS_SOUND; if (HAS_SOUND) { const ctx = new AudioContext(), gain = ctx.createGain(); gain.connect(ctx.destination); audio = { ctx, gain, buf: await renderSoundtrack(ctx.sampleRate) }; } } catch (e) { console.warn('sound unavailable', e); }
  ready = true; bar.value = 1; note('load-msg', ''); bar.hidden = true; $('start').hidden = false; await draft(); $('start').onclick = () => { $('load').hidden = true; audio?.ctx.resume(); toggle(true); }; if (mode !== 'preview') $('load').hidden = true; document.querySelectorAll<HTMLElement>('[data-mode]').forEach(b => b.addEventListener('click', () => { if (b.dataset.mode !== 'preview') $('load').hidden = true; }));
  (window as any).filmReady = true; if (mode === 'render') refreshSaved();
})().catch(e => { console.error(e); note('load-msg', 'The city could not be built: ' + (e?.message ?? e)); });
