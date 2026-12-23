import { App } from './core/app';

const host = document.getElementById('app')!;
const loading = document.getElementById('loading');
const bar = document.getElementById('bar');

const app = new App(host);
app.start((f) => { if (bar) bar.style.transform = `scaleX(${f.toFixed(3)})`; }).then(() => { loading?.remove(); });
