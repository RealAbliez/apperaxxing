// blind pair for the critic: node tools/blind.mjs OLD.png NEW.png OUTDIR KEYFILE. Copies them to X.png / Y.png in random order; the key goes to KEYFILE, away from the critic
import fs from 'node:fs'; import path from 'node:path'; import { randomInt } from 'node:crypto';
const [a, b, out, key] = process.argv.slice(2), swap = randomInt(2) === 1; fs.mkdirSync(out, { recursive: true }); const now = new Date();
for (const [n, f] of [['X', swap ? b : a], ['Y', swap ? a : b]]) { const p = path.join(out, n + '.png'); fs.copyFileSync(f, p); fs.utimesSync(p, now, now); } fs.writeFileSync(key, JSON.stringify({ X: swap ? 'new' : 'old', Y: swap ? 'old' : 'new', a, b })); console.log('pair ready');
