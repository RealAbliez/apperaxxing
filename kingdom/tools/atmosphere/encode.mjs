#!/usr/bin/env node
/**
 * PNG to KTX2 for the sky and cloud paintings.
 *   node tools/atmosphere/encode.mjs in.png out.ktx2 [--mode uastc|etc1s] [--linear] [--level 0..4] [--rdo 1.0] [--q 230] [--crop x,y,w,h]
 * uastc: no visible blocks in smooth gradients (sky). etc1s: a tenth of the size, fine for busy or low-contrast maps.
 */
import { writeFileSync } from 'node:fs';
import sharp from 'sharp';

const argv = process.argv.slice(2), files = [], o = {};
for (let i = 0; i < argv.length; i++) { if (argv[i].startsWith('--')) o[argv[i].slice(2)] = argv[i + 1] === undefined || argv[i + 1].startsWith('--') ? 'true' : argv[++i]; else files.push(argv[i]); }
const [src, out] = files, uastc = (o.mode ?? 'uastc') === 'uastc', linear = !!o.linear;
let img = sharp(src, { limitInputPixels: false });
if (o.crop) { const [left, top, width, height] = o.crop.split(',').map(Number); img = img.extract({ left, top, width, height }); }
const { data, info } = await img.ensureAlpha().raw().toBuffer({ resolveWithObject: true });
const log = console.log; console.log = () => {}; // the encoder is chatty
const { encodeToKTX2 } = await import('ktx2-encoder');
const t = Date.now();
const ktx = await encodeToKTX2(new Uint8Array(4), {
  isUASTC: uastc, uastcLDRQualityLevel: Number(o.level ?? 1), needSupercompression: uastc, enableRDO: uastc && !!o.rdo, rdoQualityLevel: Number(o.rdo ?? 1), qualityLevel: Number(o.q ?? 255), compressionLevel: 2,
  generateMipmap: true, isPerceptual: !linear, isSetKTX2SRGBTransferFunc: !linear,
  imageDecoder: async () => ({ data: new Uint8Array(data), width: info.width, height: info.height }),
});
console.log = log;
writeFileSync(out, ktx);
console.log(`${out}  ${info.width}x${info.height}  ${uastc ? 'uastc' : 'etc1s'}  ${(ktx.length / 1024).toFixed(0)} KB  ${((Date.now() - t) / 1000).toFixed(1)} s`);
