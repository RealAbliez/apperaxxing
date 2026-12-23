import { App } from './core/app';

const host = document.getElementById('app')!;
const loading = document.getElementById('loading');
const bar = document.getElementById('bar');

const app = new App(host);
app.start((f) => { if (bar) bar.style.transform = `scaleX(${f.toFixed(3)})`; }).then(async () => {
  loading?.remove();
  // Hosted pages may drop the query string, so views and the speed test also work as #s_alley or #bench.
  const bench = async () => (await import('./core/bench')).runBench(app);
  addEventListener('hashchange', () => { if (location.hash === '#bench') void bench(); else app.goTo(location.hash.slice(1)); });
  if (new URLSearchParams(location.search).has('bench') || location.hash === '#bench') await bench();
});
