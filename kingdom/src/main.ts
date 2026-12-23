import { App } from './core/app';

const host = document.getElementById('app')!;
const loading = document.getElementById('loading');
const bar = document.getElementById('bar');

const app = new App(host);
app.start((f) => { if (bar) bar.style.transform = `scaleX(${f.toFixed(3)})`; }).then(async () => {
  loading?.remove();
  if (new URLSearchParams(location.search).has('bench')) await (await import('./core/bench')).runBench(app);
});
