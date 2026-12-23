import { App } from './core/app';
import { LoadingScreen } from './core/loading';

const loading = new LoadingScreen();
const app = new App(document.getElementById('app')!);
const params = new URLSearchParams(location.search);

app.start((f, label) => loading.set(f, label)).then(async () => {
  loading.finish();
  // Hosted pages may drop the query string, so views and the speed test also work as #s_alley or #bench.
  const bench = async () => (await import('./core/bench')).runBench(app);
  addEventListener('hashchange', () => { if (location.hash === '#bench') void bench(); else app.goTo(location.hash.slice(1)); });
  if (params.has('bench') || location.hash === '#bench') await bench(); else if (!app.ctx.shotMode) hint();
}).catch((e: unknown) => { console.error(e); loading.fail('This browser could not start the 3D view (WebGL 2 is needed)'); });

/** Tells once how to move, then gets out of the way. */
function hint(): void {
  const el = document.createElement('div'); el.id = 'hint';
  el.textContent = 'Click to look around. W A S D to fly, Shift is faster. Keys 1 to 6 show the views.';
  document.body.append(el);
  const hide = () => { el.style.opacity = '0'; setTimeout(() => el.remove(), 1300); };
  setTimeout(hide, 12000); addEventListener('keydown', hide, { once: true });
}
