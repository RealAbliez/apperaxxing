#!/usr/bin/env node
/**
 * .build/paint/raw/*.png -> public/assets/paint/*.ktx2      node tools/paint/encode.mjs [--layers a,b] [--jobs 2] [--out dir] [--only a|d] [--level 1] [--rdo 0]
 * Albedo: UASTC 1024 (becomes BC7 or ASTC). ETC1S was six times smaller but gives every 4 x 4 block one hue, which shows in calm stone.
 * Data: plain RGBA8 at half size, same GPU memory as 1024 in BC7. Four unrelated channels fall apart in block compression, and the light shows it.
 * Brush: plain RGBA8. All files of one array must have the same size and mode.
 */
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads';
import { existsSync, mkdirSync, readFileSync, readdirSync, renameSync, statSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');

/** Pages load these files all the time: never let one see half a file. */
function swapIn(dst, bytes) { writeFileSync(`${dst}.part`, bytes); renameSync(`${dst}.part`, dst); }

/** Plain RGBA8 with Zstandard. half: average 2 x 2 first. mips: write the whole chain, otherwise the GPU makes it. */
async function encodeRaw({ src, dst, half, mips }) {
  const sharp = (await import('sharp')).default, { createDefaultContainer, write } = await import('ktx-parse'), { zstdCompressSync, constants } = await import('node:zlib');
  const t0 = Date.now(), { data, info } = await sharp(src).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
  const halve = (px, n) => {
    const h = n >> 1, q = new Uint8Array(h * h * 4);
    for (let y = 0; y < h; y++) for (let x = 0; x < h; x++) for (let k = 0; k < 4; k++) {
      const o = (y * 2 * n + x * 2) * 4 + k, r = n * 4;
      q[(y * h + x) * 4 + k] = (px[o] + px[o + 4] + px[o + r] + px[o + r + 4] + 2) >> 2;
    }
    return q;
  };
  let px = new Uint8Array(data), n = info.width;
  if (half) { px = halve(px, n); n >>= 1; }
  const c = createDefaultContainer(), levels = [], size = n;
  for (;;) {
    levels.push({ levelData: new Uint8Array(zstdCompressSync(px, { params: { [constants.ZSTD_c_compressionLevel]: 19 } })), uncompressedByteLength: px.length });
    if (n === 1 || !mips) break;
    px = halve(px, n); n >>= 1;
  }
  Object.assign(c, { vkFormat: 37, typeSize: 1, pixelWidth: size, pixelHeight: size, levelCount: levels.length, supercompressionScheme: 2, levels });
  const sample = (channelType, bitOffset) => ({ bitOffset, bitLength: 7, channelType, channelID: channelType, samplePosition: [0, 0, 0, 0], sampleLower: 0, sampleUpper: 255 });
  Object.assign(c.dataFormatDescriptor[0], { colorModel: 1, colorPrimaries: 1, transferFunction: 1, texelBlockDimension: [0, 0, 0, 0], bytesPlane: [4, 0, 0, 0, 0, 0, 0, 0], samples: [sample(0, 0), sample(1, 8), sample(2, 16), sample(15, 24)] });
  const out = write(c); swapIn(dst, out);
  return `${dst.split('/').pop()}  ${(out.length / 1024).toFixed(0)} KB  ${((Date.now() - t0) / 1000).toFixed(1)}s (raw ${size})`;
}

async function encode({ src, dst, srgb, mode, rdo, quality, level, half, mips }) {
  if (mode === 'raw') return encodeRaw({ src, dst, half, mips });
  const sharp = (await import('sharp')).default, { encodeToKTX2 } = await import('ktx2-encoder');
  const imageDecoder = async (b) => { const { data, info } = await sharp(b).ensureAlpha().raw().toBuffer({ resolveWithObject: true }); return { width: info.width, height: info.height, data: new Uint8Array(data) }; };
  const uastc = mode === 'uastc', t0 = Date.now();
  const out = await encodeToKTX2(new Uint8Array(readFileSync(src)), {
    isUASTC: uastc, generateMipmap: true, imageDecoder, isPerceptual: srgb, isSetKTX2SRGBTransferFunc: srgb,
    ...(uastc ? { needSupercompression: true, uastcLDRQualityLevel: level, enableRDO: rdo > 0, rdoQualityLevel: rdo } : { qualityLevel: quality, compressionLevel: 2 }),
  });
  swapIn(dst, out);
  return `${dst.split('/').pop()}  ${(out.length / 1024).toFixed(0)} KB  ${((Date.now() - t0) / 1000).toFixed(1)}s`;
}

if (!isMainThread) {
  console.log = () => {}; // the encoder is chatty
  parentPort.on('message', async (job) => { try { parentPort.postMessage({ line: await encode(job) }); } catch (e) { parentPort.postMessage({ error: `${job.src}: ${e.message}` }); } });
} else {
  const a = {}; for (let i = 2; i < process.argv.length; i += 2) a[process.argv[i].replace(/^--/, '')] = process.argv[i + 1];
  const raw = `${root}/.build/paint/raw`, out = resolve(a.out ?? `${root}/public/assets/paint`); mkdirSync(out, { recursive: true });
  const names = a.layers && a.layers !== 'all' ? a.layers.split(',') : [...new Set(readdirSync(raw).map((f) => f.replace(/(_[ad])?\.png$/, '')))];
  const jobs = [];
  for (const n of names) for (const s of n === 'brush' ? [''] : a.only ? [`_${a.only}`] : ['_a', '_d']) {
    const src = `${raw}/${n}${s}.png`; if (!existsSync(src)) { console.error(`missing ${src}`); continue; }
    const albedo = s === '_a';
    jobs.push({ src, dst: `${out}/${n}${s}.ktx2`, srgb: albedo, mode: albedo ? a.mode ?? 'uastc' : 'raw', half: s === '_d', mips: n === 'brush', rdo: Number(a.rdo ?? 0), level: Number(a.level ?? 1), quality: Number(a.quality ?? 240) });
  }
  const t0 = Date.now(); let failed = 0;
  await Promise.all(Array.from({ length: Math.min(Number(a.jobs ?? 2), jobs.length) }, () => new Promise((done) => {
    const w = new Worker(fileURLToPath(import.meta.url)); const next = () => { const j = jobs.shift(); if (j) w.postMessage(j); else { w.terminate(); done(); } };
    w.on('message', (m) => { if (m.error) { failed++; console.error(`FAILED ${m.error}`); } else console.log(m.line); next(); }); w.on('error', (e) => { failed++; console.error(e.message); done(); }); next();
  })));
  const total = readdirSync(out).filter((f) => f.endsWith('.ktx2')).reduce((s, f) => s + statSync(`${out}/${f}`).size, 0);
  console.log(`encoded in ${((Date.now() - t0) / 1000).toFixed(0)}s, folder now ${(total / 1048576).toFixed(1)} MB`); process.exit(failed ? 1 : 0);
}
