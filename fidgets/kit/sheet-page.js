import { THREE, makeRenderer, loadToy, stage } from './look.js';
window.sheet = async (b64, cam) => {
  const buf = Uint8Array.from(atob(b64), c => c.charCodeAt(0)).buffer, c3 = document.createElement('canvas'), r = makeRenderer(c3, { keep: true }), g = await loadToy(buf), s = stage(g, r, cam, { shadow: 1024 });
  const out = document.getElementById('o'), x = out.getContext('2d'), H = 720, S = 360; out.width = H + 4 * S; out.height = H; x.fillStyle = '#efece6'; x.fillRect(0, 0, out.width, H);
  const draw = (t, px, X, Y) => { r.setSize(px, px, false); s.at(t); r.render(s.scene, s.camera); x.drawImage(c3, X, Y); x.fillStyle = '#6a6478'; x.font = '15px sans-serif'; x.fillText(t.toFixed(2) + ' s', X + 10, Y + 22); };
  draw(cam.hero ?? s.seconds * .3, H, 0, 0); for (let i = 0; i < 8; i++) draw(s.seconds * i / 8, S, H + (i % 4) * S, (i >> 3 | (i > 3 ? 1 : 0)) * S);
  return { seconds: s.seconds, meshes: s.bodies.length };
};
// Films: draws frame i and hands it back as a jpeg.
let F; window.filmStart = async (b64, cam, px, bg) => { const c3 = document.createElement('canvas'), r = makeRenderer(c3, { keep: true }); r.setSize(px, px, false); F = { r, c3, bg, px, s: stage(await loadToy(Uint8Array.from(atob(b64), c => c.charCodeAt(0)).buffer), r, cam, { shadow: 1024 }), o: Object.assign(document.createElement('canvas'), { width: px, height: px }) }; return F.s.seconds; };
window.filmFrame = t => { const x = F.o.getContext('2d'); F.s.at(t); F.r.render(F.s.scene, F.s.camera); x.fillStyle = F.bg; x.fillRect(0, 0, F.px, F.px); x.drawImage(F.c3, 0, 0); return F.o.toDataURL('image/jpeg', .93).slice(23); };
// A still with nothing behind it, for the gallery.
window.filmStill = t => { const x = F.o.getContext('2d'); F.s.showFingers(false); F.s.at(t); F.r.render(F.s.scene, F.s.camera); x.clearRect(0, 0, F.px, F.px); x.drawImage(F.c3, 0, 0); F.s.showFingers(true); return F.o.toDataURL('image/webp', .88).slice(23); };
