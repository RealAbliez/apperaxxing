// node peek.cjs SITE OUT: looks at the gallery the way a visitor would, serving the CDN from node_modules
const fs = require('fs'), http = require('http'), path = require('path'), { chromium } = require('playwright');
const [site, out, slug] = process.argv.slice(2), nm = '/home/user/apperaxxing/fidgets/kit/node_modules/three/', T = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.webp': 'image/webp', '.glb': 'model/gltf-binary' };
(async () => {
  const sv = http.createServer((q, r) => { const f = path.join(site, q.url.split('?')[0].replace(/\/$/, '/index.html')); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); r.end(fs.readFileSync(f)); }).listen(0), base = 'http://localhost:' + sv.address().port + '/';
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const go = async (name, w, h, hash, wait, scheme = 'light', act) => { const p = await b.newPage({ viewport: { width: w, height: h }, colorScheme: scheme }); p.on('pageerror', e => console.log(name, 'ERROR', e.message)); p.on('console', m => /warn|error/.test(m.type()) && !/GPU stall|fonts/.test(m.text()) && console.log(name, m.text().slice(0, 200)));
    await p.route('https://cdn.jsdelivr.net/**', r => r.fulfill({ path: nm + r.request().url().split('three@0.187.0/')[1], contentType: 'text/javascript' })); await p.route('https://fonts.*/**', r => r.abort());
    await p.goto(base + (hash ? '#' + hash : '')); await p.waitForTimeout(wait); if (act) await act(p); await p.screenshot({ path: path.join(out, name + '.png') }); const o = await p.evaluate(() => ({ over: document.documentElement.scrollWidth - innerWidth, live: document.querySelectorAll('.tile.live').length })); console.log(name, JSON.stringify(o)); await p.close(); };
  const jobs = { wall: () => go('wall', 1280, 900, '', 6000), dark: () => go('dark', 1280, 900, '', 6000, 'dark'), phone: () => go('phone', 390, 844, '', 5000), one: () => go('one', 1280, 860, slug, 6000), apart: () => go('apart', 1280, 860, slug, 4000, 'dark', async p => { await p.click('#xray'); await p.fill('#apart', '1'); await p.waitForTimeout(3000); }), onephone: () => go('onephone', 390, 844, slug, 5000) };
  await Promise.all([jobs.wall(), jobs.one()]); await Promise.all([jobs.dark(), jobs.apart()]); await Promise.all([jobs.phone(), jobs.onephone()]);
  await b.close(); sv.close();
})().catch(e => { console.error(e); process.exit(1); });
