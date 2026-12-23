#!/usr/bin/env node
/**
 * .build/flora/mips/*.png -> public/assets/flora/leaves.ktx2     node tools/flora/encode.mjs [--level 1]
 * The mip levels are painted by atlas.py, so that leaves keep their coverage in the distance. Each one is encoded alone (UASTC, becomes BC7 or ASTC)
 * and then joined into one KTX2 file with Zstandard on top.
 */
import { readFileSync, readdirSync, writeFileSync, mkdirSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { zstdCompressSync, constants } from 'node:zlib';
import { read, write } from 'ktx-parse';
import sharp from 'sharp';
import { encodeToKTX2 } from 'ktx2-encoder';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..'), dir = `${root}/.build/flora/mips`;
const quality = Number(process.argv[process.argv.indexOf('--level') + 1]) || 1;
const imageDecoder = async (b) => { const { data, info } = await sharp(b).ensureAlpha().raw().toBuffer({ resolveWithObject: true }); return { width: info.width, height: info.height, data: new Uint8Array(data) }; };
const log = console.log; const t0 = Date.now();
let first = null; const levels = [];
for (const f of readdirSync(dir).filter((n) => n.endsWith('.png')).sort()) {
  console.log = () => {};                                    // the encoder is chatty
  const out = await encodeToKTX2(new Uint8Array(readFileSync(`${dir}/${f}`)), { isUASTC: true, generateMipmap: false, needSupercompression: false, imageDecoder, isPerceptual: true, isSetKTX2SRGBTransferFunc: true, uastcLDRQualityLevel: quality });
  console.log = log;
  const c = read(new Uint8Array(out)), raw = c.levels[0].levelData; first ??= c;
  levels.push({ levelData: new Uint8Array(zstdCompressSync(raw, { params: { [constants.ZSTD_c_compressionLevel]: 19 } })), uncompressedByteLength: raw.length });
}
first.levels = levels; first.levelCount = levels.length; first.supercompressionScheme = 2;
mkdirSync(`${root}/public/assets/flora`, { recursive: true });
const out = write(first); writeFileSync(`${root}/public/assets/flora/leaves.ktx2`, out);
log(`leaves.ktx2  ${levels.length} levels  ${(out.length / 1048576).toFixed(2)} MB  ${((Date.now() - t0) / 1000).toFixed(1)}s`);
process.exit(0);
