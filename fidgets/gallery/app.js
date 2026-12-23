// The gallery: one WebGL renderer draws every visible tile in turn and copies it into that tile's own canvas.
const $ = id => document.getElementById(id), esc = s => String(s ?? '').replace(/[&<>"']/g, c => '&#' + c.charCodeAt(0) + ';');
const pad = n => String(n).padStart(2, '0'), calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const NOISE = { silent: 'Silent', soft: 'Soft', click: 'Clicky' };
const toys = await (await fetch('toys.json')).json(), by = Object.fromEntries(toys.map(t => [t.slug.replaceAll('_', '-'), t]));
const pick = { family: '', noise: '', hands: '' }; let still = calm;

/* wall */
const fams = [...new Set(toys.map(t => t.family))];
$('fams').innerHTML = ['', ...fams].map((f, i) => `<button id="fam${i}" data-f="${esc(f)}" aria-pressed="${!i}">${esc(f || 'All fifty')}</button>`).join('');
$('wall').innerHTML = toys.map(t => `<a class="tile" id="tile${t.id}" href="#${t.slug.replaceAll('_', '-')}" style="--f:${esc(t.field)};--fi:${esc(t.field_ink)}"><img src="poster/${pad(t.id)}.webp" alt="" loading="lazy"><canvas></canvas><span><b>${esc(t.name)}</b><small>${esc(t.tagline)}</small></span></a>`).join('') + '<p class="none pad" id="none" hidden>No toy fits all three. Loosen one of the filters.</p>';
const tiles = toys.map(t => ({ t, el: $('tile' + t.id), seen: false, near: false, stage: null, at: (t.camera?.hero ?? 0) }));
const show = () => { let n = 0; for (const q of tiles) { const ok = (!pick.family || q.t.family === pick.family) && (!pick.noise || q.t.noise === pick.noise) && (!pick.hands || String(q.t.hands) === pick.hands); q.el.hidden = !ok; q.el.style.display = ok ? '' : 'none'; n += ok; } $('none').hidden = n > 0; $('count').textContent = n + (n === 1 ? ' toy' : ' toys'); };
$('fams').onclick = e => { const b = e.target.closest('button'); if (!b) return; pick.family = b.dataset.f; for (const x of $('fams').children) x.setAttribute('aria-pressed', x === b); show(); };
$('noise').onchange = $('hands').onchange = e => { pick[e.target.id] = e.target.value; show(); };
const hold = () => { $('still').setAttribute('aria-pressed', still); }; $('still').onclick = () => { still = !still; hold(); }; hold(); show();

/* live 3D; without WebGL the posters stay */
let L, wallR, bigR, wallC; const bytes = new Map();
const glb = t => { if (!bytes.has(t.id)) bytes.set(t.id, fetch(`glb/${pad(t.id)}.glb`).then(r => r.arrayBuffer())); return bytes.get(t.id); };
try { L = await import('./look.js'); wallC = document.createElement('canvas'); wallR = L.makeRenderer(wallC, { keep: true }); } catch (e) { console.warn('No 3D here, showing stills', e); }
const { OrbitControls } = L ? await import('three/examples/jsm/controls/OrbitControls.js') : {};
const drop = s => { s.scene.traverse(o => { o.geometry?.dispose(); for (const m of [o.material].flat()) m?.dispose?.(); o.shadow?.map?.dispose(); o.shadow?.dispose?.(); }); s.mixer.stopAllAction(); };
const LIVE = 16; let use = 0;
async function wake(q) {
  if (q.stage || q.waking || !L) return; q.waking = true;
  try { const g = await L.loadToy((await glb(q.t)).slice(0)); if (q.near) { q.stage = L.stage(g, wallR, q.t.camera, { shadow: 512 }); q.used = ++use; } } catch (e) { console.warn(q.t.name, e); }
  q.waking = false; const on = tiles.filter(x => x.stage && !x.near).sort((a, b) => a.used - b.used); while (on.length && tiles.filter(x => x.stage).length > LIVE) { const x = on.shift(); drop(x.stage); x.stage = null; x.el.classList.remove('live'); }
}
const near = new IntersectionObserver(es => { for (const e of es) { const q = tiles.find(x => x.el === e.target); q.near = e.isIntersecting; if (q.near) wake(q); } }, { rootMargin: '300px' });
const seen = new IntersectionObserver(es => { for (const e of es) tiles.find(x => x.el === e.target).seen = e.isIntersecting; });
if (L) for (const q of tiles) { near.observe(q.el); seen.observe(q.el); }
function paint(q) {
  const c = q.el.querySelector('canvas'), px = Math.min(640, Math.round(c.clientWidth * Math.min(devicePixelRatio, 2))); if (!px) return;
  if (wallC.width !== px) wallR.setSize(px, px, false); if (c.width !== px) c.width = c.height = px;
  q.stage.at(q.at % q.stage.seconds); wallR.render(q.stage.scene, q.stage.camera); const x = c.getContext('2d'); x.clearRect(0, 0, px, px); x.drawImage(wallC, 0, 0); q.el.classList.add('live'); q.used = ++use; q.px = px;
}
let last = performance.now(), turn = 0;
function tick(now) {
  requestAnimationFrame(tick); const dt = Math.min(.1, (now - last) / 1000); last = now;
  if ($('toy').open) return big(dt);
  const on = tiles.filter(q => q.seen && q.stage && !q.el.hidden); if (!still) for (const q of on) q.at += dt;
  for (let i = 0, t0 = performance.now(); i < on.length && performance.now() - t0 < 11; i++) { const q = on[turn++ % on.length]; if (!still || !q.el.classList.contains('live') || q.px !== Math.min(640, Math.round(q.el.clientWidth * Math.min(devicePixelRatio, 2)))) paint(q); }
}

/* one toy, close up */
let B = null; const is = id => $(id).getAttribute('aria-pressed') === 'true', set = (id, v) => $(id).setAttribute('aria-pressed', v);

function fmt(v, unit) { return typeof v === 'number' ? (+v.toPrecision(3)).toLocaleString('en-GB') + (unit ? ' ' + unit : '') : String(v ?? ''); }
function words(t) {
  const o = t.optimum, i = tiles.filter(q => !q.el.hidden).map(q => q.t); let vs = '';
  if (o && typeof o.best === 'number' && typeof o.baseline === 'number') { const m = Math.max(Math.abs(o.best), Math.abs(o.baseline)) || 1; vs = `<div class="vs"><div><span>This toy</span><b>${esc(fmt(o.best, o.unit))}</b><i style="width:${Math.max(2, 100 * Math.abs(o.best) / m)}%"></i></div><div><span>${esc(o.baseline_what || 'Usual proportions')}</span><b>${esc(fmt(o.baseline, o.unit))}</b><i style="width:${Math.max(2, 100 * Math.abs(o.baseline) / m)}%"></i></div></div>`; }
  const facts = [['Noise', NOISE[t.noise] || t.noise], ['Hands', t.hands === 2 ? 'Two' : 'One'], ['Size', t.size_mm && t.size_mm.map(Math.round).join(' × ') + ' mm'], ['Plastic', t.filament_g && 'about ' + Math.round(t.filament_g) + ' g ' + (t.materials || []).join(' and ')], ['Pieces', t.bodies], ['Eyes', t.eyes_free ? 'Not needed' : 'Needed']].filter(f => f[1]);
  $('text').innerHTML = `<div class="bar"><button id="back">All toys</button><span><button id="prev" aria-label="Previous toy">Previous</button><button id="next">Next</button></span></div>
<div><h2 id="t-name">${esc(t.name)}</h2><p class="soft">${esc(t.mechanism)}</p></div><p class="lead">${esc(t.how)}</p><p>${esc(t.feel)}${t.best_for ? ' Good for ' + esc(t.best_for.replace(/^[A-Z](?=[a-z])/, c => c.toLowerCase()).replace(/\.$/, '')) + '.' : ''}</p>
<dl>${facts.map(f => `<div><dt>${esc(f[0])}</dt><dd>${esc(f[1])}</dd></div>`).join('')}</dl>
<section><h3>Why these dimensions</h3>${o ? `<p>${esc(o.objective)}. ${esc((o.candidates || 0).toLocaleString('en-GB'))} designs tried${o.feasible ? ', ' + esc(o.feasible.toLocaleString('en-GB')) + ' met every limit' : ''}.</p>${vs}${vs && o.better === 'lower' ? '<p class="soft">Lower is better here.</p>' : ''}` : ''}<p>${esc(t.why_optimal)}</p>${o?.limits ? `<p class="soft" style="margin-top:8px">Left out of the sums: ${esc(o.limits.replace(/^[A-Z](?=[a-z])/, c => c.toLowerCase()))}</p>` : ''}</section>
<section><h3>Putting it together</h3><p>${esc(t.assembly)}</p></section>
<section id="files" hidden><h3>Print files</h3><p class="soft">Millimetres, already turned to the side that goes on the bed. Not printed or tested yet.</p><div class="dl">${(t.files || []).map((f, k) => `<button id="dl${k}" data-k="${k}">${esc(f.label)}</button>`).join('')}</div><p id="dlmsg" role="status" class="soft"></p></section>`;
  $('back').onclick = shut; const go = d => { const k = i.indexOf(t), n = i[(k + d + i.length) % i.length] || t; location.hash = n.slug.replaceAll('_', '-'); }; $('prev').onclick = () => go(-1); $('next').onclick = () => go(1);
  if (!window.claude && t.files?.length) { $('files').hidden = false; $('files').querySelector('.dl').innerHTML = t.files.map(f => `<a href="${esc(f.path)}" download="${esc(f.name)}">${esc(f.label)}</a>`).join(''); }   // on its own site a plain link does the job
  if (saver && t.files?.length) { $('files').hidden = false; $('files').onclick = async e => { const f = t.files[e.target.dataset?.k]; if (!f) return; $('dlmsg').textContent = 'Fetching ' + f.label; try { await saver.save({ filename: f.name, data: await (await fetch(f.path)).blob() }); $('dlmsg').textContent = 'Saved ' + f.name; } catch (x) { $('dlmsg').textContent = 'Not saved.'; } }; }
}
async function open(t) {
  const d = $('toy'); d.style.setProperty('--f', t.field); d.style.setProperty('--fi', t.field_ink); words(t); if (!d.open) d.showModal(); $('text').scrollTop = 0; d.scrollTop = 0; if (!L) return;
  if (B) { B.orbit.dispose(); drop(B.s); B = null; } bigR ||= L.makeRenderer($('big')); $('apart').value = 0; set('xray', false); set('play', !calm); $('play').textContent = calm ? 'Paused' : 'Playing';
  const g = await L.loadToy((await glb(t)).slice(0)); if (!d.open || location.hash.slice(1) !== t.slug.replaceAll('_', '-')) return;
  const s = L.stage(g, bigR, t.camera, { shadow: 2048 }), orbit = new OrbitControls(s.camera, $('big')); orbit.target.copy(s.center); orbit.enableDamping = true; orbit.enablePan = false; orbit.minDistance = s.dist * .35; orbit.maxDistance = s.dist * 4; orbit.update();
  const parts = []; s.root.traverse(o => { const n = o.userData?.name ?? o.name; if (t.explode?.[n] || t.xray?.includes(n)) parts.push({ o, n }); });
  $('xray').hidden = !(t.xray || []).length; $('apart').parentElement.hidden = !Object.values(t.explode || {}).some(e => e.some(Boolean)); $('tips').hidden = !s.fingers.length; s.showFingers(is('tips'));
  // taking it apart moves the view along, so the pieces stay in the picture
  const home = parts[0]?.o.parent ?? s.root; home.updateWorldMatrix(true, false); const V3 = s.center.constructor, zero = new V3().applyMatrix4(home.matrixWorld), lo = new V3(), hi = new V3();
  for (const e of Object.values(t.explode || {})) { const v = new V3(...e).applyMatrix4(home.matrixWorld).sub(zero); lo.min(v); hi.max(v); }
  const mid = lo.clone().add(hi).multiplyScalar(.5), back = hi.clone().sub(lo).length() * .5 / Math.tan((s.camera.fov || 30) * Math.PI / 360);
  B = { mid, back, t, s, orbit, parts, at: t.camera?.hero ?? 0, apart: 0, base: s.camera.position.distanceTo(s.center) }; look();
}
function look() { if (!B) return; for (const p of B.parts) if (B.t.xray?.includes(p.n)) p.o.traverse(m => { if (!m.isMesh) return; m.userData.solid ||= m.material; m.userData.glass ||= Object.assign(m.material.clone(), { transparent: true, opacity: .2, depthWrite: false }); m.material = is('xray') ? m.userData.glass : m.userData.solid; m.castShadow = !is('xray'); }); }
function big(dt) {
  if (!B) return; const c = $('big'), box = c.parentElement.getBoundingClientRect(), h = box.height - c.nextElementSibling.offsetHeight, w = box.width, r = Math.min(devicePixelRatio, 2);
  if (Math.abs(c.width - Math.floor(w * r)) > 1 || Math.abs(c.height - Math.floor(h * r)) > 1) { bigR.setPixelRatio(r); bigR.setSize(w, h, false); B.s.camera.aspect = w / h; B.s.camera.fov = w < h ? 2 * Math.atan(Math.tan(12 * Math.PI / 180) * h / w) * 180 / Math.PI : 24; B.s.camera.updateProjectionMatrix(); }
  if (is('play')) { B.at = (B.at + dt * (is('slow') ? .25 : 1)) % B.s.seconds; $('time').value = B.at / B.s.seconds; }
  const da = ($('apart').value - B.apart) * Math.min(1, dt * 10); B.apart += da;
  if (Math.abs(da) > 1e-5) { const c = B.s.camera.position, away = c.clone().sub(B.orbit.target).normalize(); B.orbit.target.addScaledVector(B.mid, da); c.addScaledVector(B.mid, da).addScaledVector(away, B.back * da); }
  for (const p of B.parts) if (p.off) { p.o.position.sub(p.off); p.off = null; } B.s.at(B.at);          // the player only writes positions that change, so take last frame's shift off first
  for (const p of B.parts) { const e = B.t.explode?.[p.n]; if (e && B.apart > .001) { p.off = B.mid.clone().set(...e).multiplyScalar(B.apart); p.o.position.x += e[0] * B.apart; p.o.position.y += e[1] * B.apart; p.o.position.z += e[2] * B.apart; } }
  B.s.showFingers(is('tips') && B.apart < .02); B.orbit.update(); bigR.render(B.s.scene, B.s.camera);
}
for (const id of ['play', 'slow', 'tips', 'xray']) $(id).onclick = () => { set(id, !is(id)); if (id === 'play') $('play').textContent = is('play') ? 'Playing' : 'Paused'; look(); };
$('time').oninput = e => { set('play', false); $('play').textContent = 'Paused'; if (B) B.at = Math.min(e.target.value, .9999) * B.s.seconds; };
let from = 0; const shut = () => { history.replaceState(null, '', location.pathname + location.search); route(); };
function route() { const t = by[location.hash.slice(1)], d = $('toy'); if (t) { if (!d.open) from = scrollY; open(t); } else if (d.open) { d.close(); scrollTo(0, from); } }
$('toy').addEventListener('cancel', e => { e.preventDefault(); shut(); }); addEventListener('hashchange', route);
addEventListener('keydown', e => { if (!$('toy').open || e.target.matches('input')) return; if (e.key === 'ArrowRight') $('next').click(); if (e.key === 'ArrowLeft') $('prev').click(); });
let saver = null; window.claude?.use?.('downloads').then(s => { saver = s; if ($('toy').open && by[location.hash.slice(1)]) words(by[location.hash.slice(1)]); });
if (L) requestAnimationFrame(tick); route();
