// Reference building: a city-wall watchtower. Shows the level of detail and layering every landmark should reach.
import { C } from '../kit/palette.js';
export const info = { name: 'Watchtower', seed: 7 };

export function build(b) {
  // 1. battered fieldstone foot, growing out of the ground
  b.lathe('rubble', [[5.6, -1.5], [5.2, 0], [4.5, 2.2], [4.35, 2.5]], { sides: 8, color: C.ash });
  b.band('stone', { r: 4.3, sides: 8 }, .5, .35, { color: C.cream, pos: [0, 2.4, 0] });
  // 2. main shaft with a string course and corner shafts
  b.cyl('stone', 4.1, 11, { top: 3.8, sides: 8, color: C.ivory, pos: [0, 2.8, 0] });
  b.ring(8, 3.98, () => b.lathe('stone', [[.34, 0], [.3, 10.6]], { seg: 7, color: C.cream, pos: [0, 2.9, 0] }), { start: Math.PI / 8 });
  b.band('stone', { r: 3.95, sides: 8 }, .4, .28, { color: C.cream, pos: [0, 8.2, 0] });
  // 3. openings: a door with steps, slit windows, one tall traceried light
  const face = 4.1 * Math.cos(Math.PI / 8);
  b.at([0, 2.9, face - .06], () => b.door({ w: 1.5, h: 2.7, style: 'pointed', glow: true }));
  b.at([0, 0, 9.9], () => { b.stairs('stone', 2.4, 2.9, { run: .36, color: C.ash, sides: .35, pos: undefined }); });
  b.ring(8, face - .12, i => { if (i === 0) return; b.at([0, i % 2 ? 5.2 : 4.4, 0], () => b.window({ w: .55, h: 1.7, style: 'pointed', bars: [1, 3], hood: true })); });
  b.ring(8, 3.98 * Math.cos(Math.PI / 8) - .14, i => b.at([0, 9.4, 0], () => b.window({ w: .95, h: 2.5, style: 'pointed', bars: [2, 4], hood: true, tracery: true })), {});
  // 4. overhanging fighting deck on corbels
  b.at([0, 14.2, 0], () => {
    b.corbels('stone', { r: 3.75 }, { n: 24, w: .5, h: 1.1, out: 1.05, color: C.cream });
    b.cyl('stone', 4.95, 1.3, { sides: 8, color: C.ivory });
    b.band('stone', { r: 4.9, sides: 8 }, .35, .22, { color: C.cream, pos: [0, 1.1, 0] });
    b.at([0, 1.42, 0], () => b.crenels('stone', { r: 5.05, sides: 8 }, { w: .9, h: 1.1, d: .5, gap: .62, color: C.ivory }));
  });
  // 5. timber lantern room and swept roof
  b.at([0, 15.4, 0], () => {
    b.cyl('plaster', 3.0, 3.6, { sides: 8, color: C.chalk });
    b.ring(8, 3.02, () => b.box('timber', .34, 3.7, .34), { start: Math.PI / 8 });
    b.ring(8, 3.0 * Math.cos(Math.PI / 8), i => { b.box('timber', 2.3, .28, .2, { pos: [0, 0, 0] }); b.box('timber', 2.3, .24, .2, { pos: [0, 1.0, 0] }); b.at([0, 1.3, -.05], () => b.window({ w: 1.25, h: 1.7, style: 'tudor', frame: 'timber', frameColor: C.timber, bars: [3, 3], rim: .12, sill: false })); });
    b.at([0, 3.6, 0], () => b.spire({ r: 3.2, sides: 8, h: 9, flare: .62, over: 1.05, mat: 'scales', color: C.royal, ribs: { color: C.verdigris, r: .1 } }));
    for (const a of [.4, 2.5, 4.6]) b.at({ pos: [Math.sin(a) * 2.3, 5.1, Math.cos(a) * 2.3], rot: a }, () => { b.box('plaster', 1.1, 1.2, 1.4, { pos: [0, 0, -.2] }); b.at([0, .15, .5], () => b.window({ w: .6, h: .8, frame: 'timber', frameColor: C.timber, rim: .1, bars: [2, 2], sill: false })); b.at([0, 1.15, -.2], () => b.gable(1.1, 1.4, { h: 1.0, over: .25, eave: .22, mat: 'scales', color: C.royal, thick: .1, vergeW: .14 })); });
  });
  b.part([0, 28.4, 0], w => { w.box('metal', 2.2, .06, .06, { color: C.gold, bevel: 0 }); w.extrude('metal', [[0, 0], [.9, .1], [.7, .5], [.2, .35]], .05, { color: C.gold, pos: [-1.1, 0, 0] }); }, (n, t) => { n.rotation.y = Math.sin(t * .4) * 1.2; });
  // 6. life: banners, lanterns, ivy, crates, light strings
  b.ring(4, 5.35, () => b.at([0, 14.2, 0], () => b.banner(1.3, 4.4, { color: C.bannerBlue, emblem: 'tower' })), { start: Math.PI / 4 });
  b.mirror(() => b.at([1.7, 5.0, face], () => b.lantern('wall', { size: .9 })));
  b.ring(8, 4.6, () => b.at([0, 14.1, 0], () => b.lantern('hang', { size: .7 })), { start: Math.PI / 8 });
  b.at({ pos: [-3.1, 2.2, 3.1], rot: -Math.PI / 4 }, () => b.ivy(3.4, 6.5, { flowers: C.blossom }));
  b.at([4.7, 0, 3.4], () => { b.barrel(1); b.at([.95, 0, .3], () => b.crate(.85)); b.at({ pos: [.4, 0, 1.0], rot: .5 }, () => b.sack(.7)); });
  b.at([-5.2, 0, 4.4], () => b.bush(1)); b.at([6.4, 0, -1], () => b.bush(1.2, { color: C.deepLeaf })); b.at([-7.5, 0, 0], () => b.boulder(1.4)); b.at([-8.6, 0, 4], () => b.tree('blossom', 7)); b.at([8.4, 0, -4], () => b.tree('round', 8.5));
}
