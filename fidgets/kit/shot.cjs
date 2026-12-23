const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
(async () => {
  const [glb, out, cam] = process.argv.slice(2), b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: 2200, height: 740 } });
  p.on('pageerror', e => console.log('PAGE ERROR', e.message)); await p.setContent('<body style="margin:0"><canvas id=o></canvas>'); await p.addScriptTag({ path: path.join(__dirname, 'sheet.bundle.js') });
  const i = await p.evaluate(([g, c]) => window.sheet(g, c), [fs.readFileSync(glb).toString('base64'), JSON.parse(cam || '{}')]); await p.locator('#o').screenshot({ path: out }); console.log('Sheet:', out, JSON.stringify(i)); await b.close();
})().catch(e => { console.error(String(e)); process.exit(1); });
