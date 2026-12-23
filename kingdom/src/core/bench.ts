/** ?bench=1: measures the review cameras at 1920 x 1080 on this computer and shows a table. Nothing is sent anywhere. */
import { Vector3 } from 'three';
import type { App } from './app';
import type { QualityLevel } from './quality';

interface Row { view: string; quality: QualityLevel; fps: number; low: number; gpu: number | null; calls: number; mtris: number }
interface TimerExt { TIME_ELAPSED_EXT: number; GPU_DISJOINT_EXT: number }

const VIEWS = ['s_hero', 's_bridge', 's_court', 's_down', 's_alley', 's_up'];
/** ?bench=quick only checks that the test itself works. */
const QUICK = new URLSearchParams(location.search).get('bench') === 'quick';
const WARM = QUICK ? 1 : 45, SECONDS = QUICK ? 0 : 3;
const nextFrame = () => new Promise<number>((r) => requestAnimationFrame(r));

export async function runBench(app: App): Promise<void> {
  const { ctx } = app, gl = ctx.renderer.getContext() as WebGL2RenderingContext;
  const ext = gl.getExtension('EXT_disjoint_timer_query_webgl2') as TimerExt | null;
  const dbg = gl.getExtension('WEBGL_debug_renderer_info');
  const gpuName = String(gl.getParameter(dbg ? dbg.UNMASKED_RENDERER_WEBGL : gl.RENDERER));
  const rows: Row[] = [], look = new Vector3(), panel = makePanel();
  app.stop(); app.fixedSize = QUICK ? [320, 180] : [1920, 1080];
  for (const quality of QUICK ? (['low'] as const) : (['high', 'medium', 'low'] as const)) {
    app.applyQuality(quality);
    for (const view of QUICK ? VIEWS.slice(0, 2) : VIEWS) {
      const c = ctx.layout.cameras[view]; if (!c) continue;
      panel.note(`Measuring ${quality}, ${c.label}`);
      const deltas: number[] = [], gpu: number[] = [], open: WebGLQuery[] = [];
      let last = await nextFrame(), t = 20; const start = last; let n = 0;
      while (n < WARM + 2 || last - start < SECONDS * 1000 + (QUICK ? 0 : 700)) {
        const now = await nextFrame(), dt = now - last; last = now; t += dt / 1000; n++;
        // walk a small circle, so cached shadows and culling have to work as they do in the game
        const a = t * 0.8; ctx.camera.fov = c.fov; ctx.camera.position.set(c.pos[0] + Math.cos(a) * 0.5, c.pos[1], c.pos[2] + Math.sin(a) * 0.5);
        ctx.camera.updateProjectionMatrix(); ctx.camera.lookAt(look.set(c.look[0], c.look[1], c.look[2]));
        const q = ext && open.length < 6 ? gl.createQuery() : null;
        if (q && ext) gl.beginQuery(ext.TIME_ELAPSED_EXT, q);
        app.step(Math.min(dt / 1000, 0.1), t);
        if (q && ext) { gl.endQuery(ext.TIME_ELAPSED_EXT); open.push(q); }
        while (ext && open.length && gl.getQueryParameter(open[0], gl.QUERY_RESULT_AVAILABLE)) {
          const done = open.shift()!; if (n > WARM && !gl.getParameter(ext.GPU_DISJOINT_EXT)) gpu.push(Number(gl.getQueryParameter(done, gl.QUERY_RESULT)) / 1e6); gl.deleteQuery(done);
        }
        if (n > WARM) deltas.push(dt);
      }
      open.forEach((q) => gl.deleteQuery(q));
      const s = [...deltas].sort((x, y) => x - y), mean = s.reduce((x, y) => x + y, 0) / s.length, worst = s.slice(Math.floor(s.length * 0.99));
      gpu.sort((x, y) => x - y);
      rows.push({ view: c.label, quality, fps: 1000 / mean, low: 1000 / (worst.reduce((x, y) => x + y, 0) / worst.length), gpu: gpu.length ? gpu[Math.floor(gpu.length / 2)] : null, calls: ctx.renderer.info.render.calls, mtris: ctx.renderer.info.render.triangles / 1e6 });
      panel.table(rows);
    }
  }
  const text = [`Caelhold speed test, ${app.fixedSize?.join(' x ')}`, `Graphics: ${gpuName}`, `Screen refresh limits FPS (usually 60 or 144). GPU ms shows the real load: 16.7 ms = 60 FPS.`, '',
    ...rows.map((r) => `${r.quality.padEnd(7)} ${r.view.padEnd(46)} ${r.fps.toFixed(0).padStart(4)} FPS  1% low ${r.low.toFixed(0).padStart(4)}  GPU ${r.gpu === null ? 'n/a' : r.gpu.toFixed(1) + ' ms'}  ${r.calls} draw calls  ${r.mtris.toFixed(2)} M triangles`)].join('\n');
  console.info(text);
  (window as unknown as Record<string, unknown>).__bench = { gpuName, rows };
  panel.done(gpuName, text);
  app.fixedSize = null; app.applyQuality('high'); app.resume();
}

function makePanel() {
  const el = document.createElement('div');
  el.style.cssText = 'position:fixed;left:24px;top:24px;z-index:5;max-width:760px;padding:18px 22px;background:#12262ce6;color:#efe2c4;font:14px/1.5 Georgia,serif;border:1px solid #d9ac5266;border-radius:4px';
  const note = document.createElement('div'), body = document.createElement('div'); el.append(note, body); document.body.append(el);
  const cell = 'padding:3px 12px 3px 0;text-align:left;white-space:nowrap';
  return {
    note: (s: string) => { note.textContent = s; },
    table: (rows: Row[]) => {
      body.innerHTML = `<table style="margin-top:10px;border-collapse:collapse"><tr>${['Quality', 'View', 'FPS', '1% low', 'GPU ms', 'Draw calls', 'Triangles'].map((h) => `<th style="${cell};color:#d9ac52;font-weight:normal">${h}</th>`).join('')}</tr>${
        rows.map((r) => `<tr>${[r.quality, r.view, r.fps.toFixed(0), r.low.toFixed(0), r.gpu === null ? 'n/a' : r.gpu.toFixed(1), String(r.calls), r.mtris.toFixed(2) + ' M'].map((v) => `<td style="${cell}">${v}</td>`).join('')}</tr>`).join('')}</table>`;
    },
    done: (gpu: string, text: string) => {
      note.textContent = `Finished on ${gpu}. The screen's refresh rate limits FPS; 16.7 GPU ms equals 60 FPS.`;
      const b = document.createElement('button'); b.textContent = 'Copy results'; b.style.cssText = 'margin-top:12px;padding:8px 16px;background:#d9ac52;color:#12262c;border:0;border-radius:3px;font:inherit;cursor:pointer';
      b.onclick = () => { void navigator.clipboard.writeText(text).then(() => { b.textContent = 'Copied'; }); }; el.append(b);
    },
  };
}
