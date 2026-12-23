// Films a baked toy: node film.cjs TOY_DIR [px] [fps] [background]  ->  out/film.mp4 and out/poster.jpg
const fs = require('fs'), path = require('path'), { spawn } = require('child_process'), { chromium } = require('playwright');
(async () => {
  const [dir, px = 640, fps = 24, bg] = process.argv.slice(2), out = path.join(dir, 'out'), meta = JSON.parse(fs.readFileSync(path.join(dir, 'toy.json'), 'utf8')), t0 = Date.now();
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage();
  p.on('pageerror', e => console.log('PAGE ERROR', e.message)); await p.setContent('<body></body>'); await p.addScriptTag({ path: path.join(__dirname, 'sheet.bundle.js') });
  const s = await p.evaluate(([g, c, n, k]) => window.filmStart(g, c, n, k), [fs.readFileSync(path.join(out, 'model.glb')).toString('base64'), meta.camera || {}, +px, bg || '#efece6']);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', fps, '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-pix_fmt', 'yuv420p', '-threads', '2', '-movflags', '+faststart', path.join(out, 'film.mp4')], { stdio: ['pipe', 'inherit', 'inherit'] });
  const n = Math.round(s * fps); for (let i = 0; i < n; i++) if (!ff.stdin.write(Buffer.from(await p.evaluate(t => window.filmFrame(t), i / fps), 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
  fs.writeFileSync(path.join(out, 'poster.jpg'), Buffer.from(await p.evaluate(t => window.filmFrame(t), meta.camera?.hero ?? s * .3), 'base64'));
  fs.writeFileSync(path.join(out, 'still.webp'), Buffer.from(await p.evaluate(t => window.filmStill(t), meta.camera?.hero ?? s * .3), 'base64'));
  ff.stdin.end(); const code = await new Promise(r => ff.on('close', r)); await b.close(); if (code) throw Error('ffmpeg ' + code);
  console.log(`Film: ${path.join(out, 'film.mp4')} ${n} frames, ${s.toFixed(1)} s, ${Math.round(fs.statSync(path.join(out, 'film.mp4')).size / 1024)} KB, took ${((Date.now() - t0) / 1000).toFixed(0)} s`);
})().catch(e => { console.error(String(e)); process.exit(1); });
