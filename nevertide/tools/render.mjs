#!/usr/bin/env node
/* Headless still renderer.  node tools/render.mjs --shot 2 --t 8.5 --w 960 --passes 16 --out out/x.png
   --modules layout,archLow   only these modules     --scene hello         a scene from src/app/scenes.ts instead of the city
   --cam '{"pos":[..],"target":[..],"focal":35,"fstop":4,"focus":20,"near":0.2,"far":6000}'   --view albedo|normal|depth|...
   --crop x,y,w,h             that window of the full frame, at full resolution (h defaults to w*804/1920)
   --whole                    build all five shots together, as the page and the export do (default: only the shot asked for)
   --renderer baseline|film   --jobs file.json       array of option objects: many images from one page load (much faster) */
import { createRequire } from 'node:module'; const { chromium } = createRequire(import.meta.url)('playwright'); import { createServer } from 'vite'; import fs from 'node:fs'; import path from 'node:path';
const A = {}; for (let i = 2; i < process.argv.length; i++) { const k = process.argv[i]; if (k.startsWith('--')) A[k.slice(2)] = process.argv[i + 1]?.startsWith('--') || process.argv[i + 1] === undefined ? '1' : process.argv[++i]; }
const root = path.resolve(import.meta.dirname, '..'); const out = path.join(root, 'out'); fs.mkdirSync(out, { recursive: true });
const parse = a => { const w = +(a.w ?? 960); const o = { shot: +(a.shot ?? 1), t: +(a.t ?? 0), w, h: +(a.h ?? Math.round(w * 804 / 1920)), passes: +(a.passes ?? 8), renderer: a.renderer ?? process.env.NEVERTIDE_RENDERER ?? 'film', view: a.view, scene: a.scene, whole: !!a.whole && a.whole !== '0', out: a.out }; if (a.modules) o.modules = Array.isArray(a.modules) ? a.modules : a.modules.split(','); if (a.crop) o.crop = Array.isArray(a.crop) ? a.crop : a.crop.split(',').map(Number); if (a.cam) o.cam = typeof a.cam === 'string' ? JSON.parse(a.cam) : a.cam; return o; };
const jobs = A.jobs ? JSON.parse(fs.readFileSync(A.jobs, 'utf8')).map(j => parse({ ...A, ...j })) : [parse(A)];
// queue: at most SLOTS renders at once on this machine, first come first served
const SLOTS = +(process.env.NEVERTIDE_SLOTS ?? 2), dir = path.join(out, '.slots'); fs.mkdirSync(dir, { recursive: true }); let slot = null;
const alive = p => { try { process.kill(p, 0); return true; } catch { return false; } }; const sleep = ms => new Promise(r => setTimeout(r, ms));
const ticket = path.join(dir, `q-${String(Date.now()).padStart(15, '0')}-${process.pid}`); fs.writeFileSync(ticket, '');
const free = () => { try { fs.rmSync(ticket, { force: true }); if (slot) fs.rmSync(slot, { recursive: true, force: true }); } catch {} }; process.on('exit', free); for (const s of ['SIGINT', 'SIGTERM', 'SIGHUP']) process.on(s, () => process.exit(1));
const t0 = Date.now(); for (;;) {
  const q = fs.readdirSync(dir).filter(f => f.startsWith('q-')).sort().filter(f => { const p = +f.split('-')[2]; if (alive(p)) return true; fs.rmSync(path.join(dir, f), { force: true }); return false; });
  if (q[0] === path.basename(ticket)) for (let i = 0; i < SLOTS && !slot; i++) { const s = path.join(dir, 's' + i); try { fs.mkdirSync(s); fs.writeFileSync(path.join(s, 'pid'), '' + process.pid); slot = s; } catch { try { if (!alive(+fs.readFileSync(path.join(s, 'pid'), 'utf8'))) fs.rmSync(s, { recursive: true, force: true }); } catch {} } }
  if (slot) { fs.rmSync(ticket, { force: true }); break; } await sleep(300);
} const waited = ((Date.now() - t0) / 1000).toFixed(0);
let code = 0, server, browser; try {
  server = await createServer({ root, configFile: path.join(root, 'vite.config.ts'), logLevel: 'error', server: { port: 5200 + Math.floor(Math.random() * 3000), strictPort: false, hmr: false, watch: null }, optimizeDeps: { include: ['three'] } }); await server.listen(); const port = server.config.server.port, url = server.resolvedUrls.local[0];
  browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--js-flags=--max-old-space-size=6000'] }); const page = await browser.newPage({ viewport: { width: 640, height: 300 } }); page.setDefaultTimeout(0);
  page.on('console', m => { const s = m.text(); if (m.type() === 'error' || A.log || /^\[build\]|shader|THREE\./i.test(s)) console.log(`  [${m.type()}] ${s.slice(0, 1800)}`); }); page.on('pageerror', e => { console.log('  [pageerror]', String(e.stack ?? e).slice(0, 1800)); });
  await page.goto(url + 'lab.html'); await page.waitForFunction(() => window.lab, null, { timeout: 60000 });
  for (const j of jobs) { const { out: f, ...o } = j; const r = await page.evaluate(o => window.lab.render(o).catch(e => ({ fail: String(e.stack ?? e) })), o); if (r.fail) { console.log('FAILED', r.fail); code = 1; continue; } let file = path.resolve(process.cwd(), f ?? `out/shot${o.shot}_${o.t}.png`); if (r.errors.length) { fs.rmSync(file, { force: true }); file = file.replace(/\.png$/, '.INCOMPLETE.png'); } /* a city with a missing module must never pass for a finished picture */ fs.mkdirSync(path.dirname(file), { recursive: true }); fs.writeFileSync(file, Buffer.from(r.png.split(',')[1], 'base64')); console.log(`${file}  build ${r.buildMs} ms, render ${r.renderMs} ms, queue ${waited} s, tris ${r.stats.tris}, draws ${r.stats.draws}, lights ${r.stats.lights}${r.glError ? ', GL ERROR ' + r.glError : ''}\n  ${r.stats.top}`); if (r.errors.length) { console.log('MODULE ERRORS:\n' + r.errors.join('\n')); code = 1; } }
} catch (e) { console.log('ERROR', e.stack ?? e); code = 1; } finally { await browser?.close().catch(() => {}); await server?.close().catch(() => {}); process.exit(code); }
