#!/usr/bin/env node
/**
 * Deterministic screenshots of the running scene.
 *   node tools/shot.mjs --shots hero,bridge --out shots/blockout --q high --size 1920x1080
 *   node tools/shot.mjs --at "x,y,z,lookx,looky,lookz,fov" --name mycam --out shots/tmp
 *   node tools/shot.mjs --view castles/tower.glb --world upper --orbit "30,10,1.3;-60,25,1.1" --name tower
 *       shows one GLB (or several, comma separated, add --row to line them up) alone in the real light. orbit = azimuth
 *       (0 = front, looking at the -Y side in Blender), elevation, distance factor [, look height 0..1, fov]; several views split by ;
 *       --near "x,y,z,lookx,looky,lookz,fov" is relative to the model origin (three.js axes).
 * Options: --t 20 (scene time)  --only a,b  --hide a,b  --dbg 1..5  --jpg 88 (write JPEG)  --page viewer.html  --query "asset=x.glb"  --port 5173
 * At most two captures run at the same time on this machine; the rest wait their turn.
 */
import { createRequire } from 'node:module';
import { existsSync, mkdirSync, openSync, closeSync, unlinkSync, writeFileSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { tmpdir } from 'node:os';

const args = {};
for (let i = 2; i < process.argv.length; i++) if (process.argv[i].startsWith('--')) args[process.argv[i].slice(2)] = process.argv[i + 1]?.startsWith('--') || process.argv[i + 1] === undefined ? 'true' : process.argv[++i];
const [w, h] = (args.size ?? '1280x720').split('x').map(Number);
const out = resolve(args.out ?? 'shots/tmp');
mkdirSync(out, { recursive: true });

// two slots, released even when we crash
const SLOTS = Number(process.env.SHOT_SLOTS ?? 2);
let slot = null;
const alive = (pid) => { try { process.kill(pid, 0); return true; } catch { return false; } };
async function acquire() {
  for (;;) {
    for (let i = 0; i < SLOTS; i++) {
      const f = `${tmpdir()}/kingdom-shot-${i}.lock`;
      try { const fd = openSync(f, 'wx'); writeFileSync(fd, String(process.pid)); closeSync(fd); slot = f; return; } catch {
        try { const pid = Number(readFileSync(f, 'utf8')); if (pid && !alive(pid)) unlinkSync(f); } catch { /* someone else cleaned it up */ }
      }
    }
    await new Promise((r) => setTimeout(r, 400));
  }
}
const release = () => { if (slot && existsSync(slot)) { try { unlinkSync(slot); } catch { /* gone */ } slot = null; } };
process.on('exit', release);
for (const s of ['SIGINT', 'SIGTERM']) process.on(s, () => { release(); process.exit(1); });

const { chromium } = createRequire(import.meta.url)('playwright');
await acquire();
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
const problems = [];
page.on('console', (m) => { if (['error', 'warning'].includes(m.type()) && !/GPU stall due to ReadPixels|GroupMarkerNotSet/.test(m.text())) problems.push(`${m.type()}: ${m.text().slice(0, 1500)}`); });
page.on('pageerror', (e) => problems.push(`pageerror: ${e.message}`));
const q = new URLSearchParams({ shot: '1', q: args.q ?? 'high' });
for (const k of ['only', 'hide', 'dbg', 'view', 'world', 'row', 'noground', 'sun', 'blockout']) if (args[k]) q.set(k, args[k]);
const url = `http://127.0.0.1:${args.port ?? 5173}/${args.page ?? ''}?${q}${args.query ? `&${args.query}` : ''}`;
let code = 0;
try {
  const t0 = Date.now();
  await page.goto(url, { waitUntil: 'commit', timeout: 60000 });
  await page.waitForFunction('window.__kingdom', null, { timeout: Number(args.timeout ?? 120000), polling: 200 });
  const load = Date.now() - t0;
  const orbit = async () => {
    const b = await page.evaluate(() => window.__kingdom.ctx.viewBounds); if (!b) throw new Error('nothing to view: check the --view path');
    const base = args.name ?? args.view.split(',')[0].replace(/^.*\//, '').replace('.glb', '');
    if (args.near) return args.near.split(';').map((v, i, a) => { const n = v.split(',').map(Number); return [a.length > 1 ? `${base}_n${i + 1}` : base, { pos: [0, 1, 2].map((k) => n[k] + b.origin[k]), look: [3, 4, 5].map((k) => n[k] + b.origin[k - 3]), fov: n[6] ?? 50 }]; });
    return (args.orbit ?? '30,8,1.25').split(';').map((v, i, a) => {
      const [az, el, dist = 1.25, hy = 0.5, fov = 40] = v.split(',').map(Number), A = az * Math.PI / 180, E = el * Math.PI / 180, r = Math.hypot(...b.size) / 2 / Math.tan(fov * Math.PI / 360) * dist * 0.8;
      const look = [b.center[0], b.center[1] + (hy - 0.5) * b.size[1], b.center[2]];
      return [a.length > 1 ? `${base}_${i + 1}` : base, { pos: [look[0] + Math.sin(A) * Math.cos(E) * r, look[1] + Math.sin(E) * r, look[2] + Math.cos(A) * Math.cos(E) * r], look, fov }];
    });
  };
  const list = args.view ? await orbit() : args.at ? args.at.split(';').map((v, i, all) => { const [a, b, c, d, e, f, g] = v.split(',').map(Number); return [`${args.name ?? 'custom'}${all.length > 1 ? `_${i + 1}` : ''}`, { pos: [a, b, c], look: [d, e, f], fov: g ?? 55 }]; })
    : (args.shots ?? 'hero,bridge,courtyard,down,street,up').split(',').map((s) => [s, s]);
  for (const [name, cam] of list) {
    const r = await page.evaluate(([c, t]) => window.__kingdom.shot(c, t), [cam, Number(args.t ?? 20)]);
    const file = `${out}/${name}.${args.jpg ? 'jpg' : 'png'}`;
    let buf = Buffer.from(r.png.split(',')[1], 'base64');
    if (args.jpg) { const sharp = (await import('sharp')).default; buf = await sharp(buf).jpeg({ quality: Number(args.jpg) || 88 }).toBuffer(); }
    writeFileSync(file, buf);
    console.log(`${file}  ${w}x${h}  calls=${r.info.calls} tris=${(r.info.triangles / 1e6).toFixed(2)}M  render=${(r.ms / 1000).toFixed(1)}s  load=${(load / 1000).toFixed(1)}s`);
    if (r.info.errors.length) problems.push(...r.info.errors.map((e) => `app: ${e}`));
  }
} catch (e) { code = 1; console.log(`FAILED: ${String(e.message).slice(0, 600)}`); }
const unique = [...new Set(problems)];
if (unique.length) { console.log(`\n${unique.length} console problem(s):`); unique.slice(0, 12).forEach((p) => console.log(` - ${p}`)); code ||= 2; } else console.log('console clean');
await browser.close();
release();
process.exit(code);
