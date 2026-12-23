#!/usr/bin/env node
/** Objective look at pictures: node tools/values.mjs a.png b.png ...
 *  black = pixels too dark to read (must stay under 1 %), blown = pixels without any drawing left in the light, spread = distance between the 5 % darkest and 5 % lightest. */
import sharp from 'sharp';
import { basename } from 'node:path';

const pct = (n) => `${(n * 100).toFixed(1)} %`.padStart(7);
console.log('picture'.padEnd(26), ' black  blown   dark/mid/light share      median  spread  colour');
for (const file of process.argv.slice(2)) {
  const { data, info } = await sharp(file).removeAlpha().resize({ width: 960, withoutEnlargement: true }).raw().toBuffer({ resolveWithObject: true });
  const n = info.width * info.height, L = new Float32Array(n); let black = 0, blown = 0, lo = 0, hi = 0, sat = 0;
  for (let i = 0; i < n; i++) {
    const r = data[i * 3] / 255, g = data[i * 3 + 1] / 255, b = data[i * 3 + 2] / 255, l = (L[i] = 0.2126 * r + 0.7152 * g + 0.0722 * b), m = Math.max(r, g, b);
    if (m < 0.055) black++; if (Math.min(r, g, b) > 0.965) blown++; if (l < 0.25) lo++; else if (l > 0.65) hi++; sat += m > 0 ? (m - Math.min(r, g, b)) / m : 0;
  }
  L.sort(); const q = (f) => L[Math.floor(f * (n - 1))];
  console.log(basename(file).padEnd(26), pct(black / n), pct(blown / n), ` ${pct(lo / n)} ${pct(1 - (lo + hi) / n)} ${pct(hi / n)}`, `  ${q(0.5).toFixed(2)}    ${(q(0.95) - q(0.05)).toFixed(2)}   ${(sat / n).toFixed(2)}`);
}
