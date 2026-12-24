// no traffic lane may pass through a Crown tower or the Spindle: prints the smallest gap per lane
import { LANES } from '../../src/layout/plan'; import { CROWN_BUILT } from '../../src/arch-high/crown'; import { SPINDLE } from '../../src/core/canon';
const MIN = 14; let bad = 0;
for (const l of LANES) { let best = 1e9, who = '', at = ''; for (const p of l.path.pts) {
  for (const t of CROWN_BUILT) { if (p[1] > t.h + 60) continue; const c = Math.cos(t.yaw), s = Math.sin(t.yaw), dx = p[0] - t.x, dz = p[2] - t.z, x = dx * c - dz * s, z = dx * s + dz * c, g = Math.hypot(Math.max(0, Math.abs(x) - t.w / 2), Math.max(0, Math.abs(z) - t.d / 2)); if (g < best) { best = g; who = 'T' + t.id; at = p.map(v => v.toFixed(0)).join(); } }
  const g = Math.hypot(p[0] - SPINDLE.x, p[2] - SPINDLE.z) - (SPINDLE.rBase + (SPINDLE.rTop - SPINDLE.rBase) * Math.min(1, p[1] / SPINDLE.height)); if (g < best) { best = g; who = 'Spindle'; at = p.map(v => v.toFixed(0)).join(); } }
  if (best < MIN) bad++; console.log((best < MIN ? 'FAIL ' : 'ok   ') + l.id.padEnd(10), 'gap', best.toFixed(1), 'm to', who, 'at', at); }
if (process.argv.includes('--towers')) for (const t of CROWN_BUILT) console.log('T' + t.id, t.x.toFixed(0), t.z.toFixed(0), t.w, t.d, t.h.toFixed(0)); console.log(bad ? bad + ' FAILED' : 'ALL OK');
