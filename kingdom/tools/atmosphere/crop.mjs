/** Crops of pictures on one sheet, and mean colours: node tools/atmosphere/crop.mjs out.jpg scale file:x,y,w,h [file:x,y,w,h ...] (coordinates of the picture itself) */
import sharp from 'sharp';
const [out, scale, ...list] = process.argv.slice(2), k = Number(scale), parts = []; let y = 0, W = 0;
for (const s of list) {
  const i = s.lastIndexOf(':'), [l, t, w, h] = s.slice(i + 1).split(',').map(Number), img = sharp(s.slice(0, i)).removeAlpha().extract({ left: l, top: t, width: w, height: h });
  const cut = await img.clone().png().toBuffer(), st = await sharp(cut).stats(), c = st.channels.map((q) => Math.round(q.mean)), hi = st.channels.map((q) => q.max);
  console.log(s, 'mean', c.join(','), 'max', hi.join(','));
  const b = await img.resize({ width: Math.round(w * k), kernel: 'nearest' }).png().toBuffer(); parts.push({ input: b, left: 0, top: y }); y += Math.round(h * k) + 6; W = Math.max(W, Math.round(w * k));
}
await sharp({ create: { width: W, height: y, channels: 3, background: '#111' } }).composite(parts).jpeg({ quality: 90 }).toFile(out);
