#!/usr/bin/env node
/** Contact sheet: node tools/sheet.mjs out.jpg [--cols 2] [--width 960] a.png b.png ... */
import sharp from 'sharp';
import { basename } from 'node:path';
const argv = process.argv.slice(2), out = argv.shift(); let cols = 2, cw = 960; const files = [];
for (let i = 0; i < argv.length; i++) { if (argv[i] === '--cols') cols = +argv[++i]; else if (argv[i] === '--width') cw = +argv[++i]; else files.push(argv[i]); }
const metas = await Promise.all(files.map((f) => sharp(f).metadata())); const ch = Math.round(cw * metas[0].height / metas[0].width), pad = 6, bar = 22;
const rows = Math.ceil(files.length / cols);
const items = (await Promise.all(files.map(async (f, i) => { const x = (i % cols) * (cw + pad), y = Math.floor(i / cols) * (ch + pad + bar);
  const label = Buffer.from(`<svg width="${cw}" height="${bar}"><rect width="100%" height="100%" fill="#111"/><text x="6" y="16" font-family="sans-serif" font-size="14" fill="#eee">${basename(f)}</text></svg>`);
  return [{ input: label, left: x, top: y }, { input: await sharp(f).resize(cw, ch).toBuffer(), left: x, top: y + bar }]; }))).flat();
await sharp({ create: { width: cols * (cw + pad) - pad, height: rows * (ch + pad + bar) - pad, channels: 3, background: '#000' } }).composite(items).jpeg({ quality: 90 }).toFile(out);
console.log(out);
