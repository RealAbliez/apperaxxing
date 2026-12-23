#!/usr/bin/env node
/** Writes src/core/asset-sizes.json, so the loading screen knows the whole download from the first byte. Run before a production build: node tools/sizes.mjs */
import { readdirSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..'), base = join(root, 'public/assets'), out = {};
const walk = (dir) => { for (const e of readdirSync(dir, { withFileTypes: true }).sort((a, b) => (a.name < b.name ? -1 : 1))) { const p = join(dir, e.name); if (e.isDirectory()) { if (relative(base, p) !== 'test') walk(p); } else out[relative(base, p)] = statSync(p).size; } };
walk(base);
writeFileSync(join(root, 'src/core/asset-sizes.json'), `${JSON.stringify(out, null, 1)}\n`);
console.log(`${Object.keys(out).length} files, ${(Object.values(out).reduce((a, b) => a + b, 0) / 1048576).toFixed(1)} MB`);
