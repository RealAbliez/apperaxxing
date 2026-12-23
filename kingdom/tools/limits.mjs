#!/usr/bin/env node
/** Will the shaders run on ordinary graphics cards? Renders a few views and counts what every shader program uses.
 *  node tools/limits.mjs [--shots s_bridge,s_alley] [--query "blockout=all"]
 *  Limits that matter: 16 textures per fragment shader (Direct3D 11 through ANGLE), 224 to 1024 uniform vectors, 15 varyings to be safe on phones, 30 on PCs. */
import { createRequire } from 'node:module';
import { execSync } from 'node:child_process';
const require = createRequire(import.meta.url);
let pw; try { pw = require('playwright'); } catch { pw = require(`${execSync('npm root -g').toString().trim()}/playwright`); }
const arg = (k, d) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d; };
const shots = arg('--shots', 's_bridge,s_alley').split(','), query = arg('--query', 'blockout=all');
const browser = await pw.chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await browser.newPage({ viewport: { width: 256, height: 144 } });
page.on('pageerror', (e) => console.log('page error', String(e)));
await page.goto(`http://127.0.0.1:5173/?shot=1&q=high&${query}`, { waitUntil: 'domcontentloaded' });
await page.waitForFunction(() => window.__kingdom?.shot, null, { timeout: 90000 });
const rows = await page.evaluate((shots) => {
  const K = window.__kingdom, gl = K.ctx.renderer.getContext(); for (const s of shots) K.shot(s, 20);
  const S = new Set([gl.SAMPLER_2D, gl.SAMPLER_3D, gl.SAMPLER_CUBE, gl.SAMPLER_2D_SHADOW, gl.SAMPLER_2D_ARRAY, gl.SAMPLER_2D_ARRAY_SHADOW, gl.INT_SAMPLER_2D, gl.UNSIGNED_INT_SAMPLER_2D, gl.INT_SAMPLER_3D, gl.UNSIGNED_INT_SAMPLER_3D]);
  const VEC = { [gl.FLOAT_MAT3]: 3, [gl.FLOAT_MAT4]: 4 };
  return K.ctx.renderer.info.programs.map((p) => {
    const g = p.program; let tex = 0, vec = 0; const names = [];
    for (let i = 0; i < gl.getProgramParameter(g, gl.ACTIVE_UNIFORMS); i++) { const u = gl.getActiveUniform(g, i); if (S.has(u.type)) { tex += u.size; names.push(u.name.replace('[0]', '') + (u.size > 1 ? `x${u.size}` : '')); } else vec += (VEC[u.type] ?? 1) * u.size; }
    const src = gl.getAttachedShaders(g).map((s) => gl.getShaderSource(s)), frag = src.find((s) => s.includes('gl_FragColor') || s.includes('outColor') || s.includes('FragCoord')) ?? src[1];
    const body = frag.replace(/\/\/.*$/gm, '').replace(/\/\*[\s\S]*?\*\//g, ''), loops = []; let m; const re = /for\s*\([^)]*\)\s*(\{?)/g;
    while ((m = re.exec(body))) { let i = re.lastIndex, d = m[1] ? 1 : 0; const a = i; if (d) while (d && i < body.length) { if (body[i] === '{') d++; else if (body[i] === '}') d--; i++; } else i = body.indexOf(';', i) + 1; const inner = body.slice(a, i); const n = (inner.match(/\btexture\s*\(/g) ?? []).length; if (n && /\b(break|discard|return)\b/.test(inner)) loops.push(`${m[0].slice(0, 60).trim()} has ${n} texture()`); }
    return { name: p.name || p.type, tex, vec, names: names.join(' '), loops, varyings: (body.match(/^\s*(flat |smooth |centroid )?in\s+/gm) ?? []).length, kb: (frag.length / 1024).toFixed(0) };
  });
}, shots);
for (const r of rows.sort((a, b) => b.tex - a.tex)) { console.log(`${r.tex > 16 ? 'TOO MANY' : r.tex > 13 ? 'tight   ' : 'ok      '} ${String(r.name).padEnd(24)} ${String(r.tex).padStart(2)} textures  ${String(r.vec).padStart(4)} uniform vectors  ${r.varyings} varyings  ${r.kb} KB`); if (r.tex > 13) console.log(`           ${r.names}`); for (const l of new Set(r.loops)) console.log(`           loop: ${l} and may stop early (Direct3D wants textureLod or texelFetch there)`); }
await browser.close();
