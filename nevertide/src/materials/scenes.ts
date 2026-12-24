/** Lab scenes: node tools/render.mjs --scene matwall | facades | windows | signs | street */
import * as THREE from 'three';
import type { CityContext, CityModule, V3 } from '../core/types';
import { GeoBuilder } from '../core/kit';
import { MAT, PALETTE, lin } from '../core/canon';
import { addSign, type SignOpts } from './signs';
const ALL = [1, 2, 3, 4, 5] as (1 | 2 | 3 | 4 | 5)[];
const lamp = (ctx: CityContext, pos: V3, hex: string, power: number, radius = 0.4, key = true) => ctx.lights.add({ pos, color: lin(hex), power, radius, shots: ALL, key, shadow: key });
const PAINT: Record<string, string> = { paintedMetal: '#2E6B62', corrugated: '#5D7C78', plaster: '#B7A184', tile: '#8FA79A', plastic: '#A35A2C', fabric: '#6B3A2C', hullPlate: '#3E5A60', ceramic: '#D8CFBC', tarp: '#2F5C6E' };
/** tessellated sheet in the xy plane, uv 0..1, top edge at y = 0 */
function sheet(b: GeoBuilder, w: number, h: number, nx: number, ny: number) { const g: number[][] = []; for (let j = 0; j <= ny; j++) { g.push([]); for (let i = 0; i <= nx; i++) g[j].push(b.vert([(i / nx - 0.5) * w, (j / ny - 1) * h, 0], [0, 0, 1], i / nx, j / ny)); } for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { b.tri(g[j][i], g[j][i + 1], g[j + 1][i + 1]); b.tri(g[j][i], g[j + 1][i + 1], g[j + 1][i]); } }
export const SCENES: Record<string, CityModule> = {
  /** every MAT on a bevelled block: left half sheltered and dry, right half in the rain */
  matwall: { name: 'matwall', async build(ctx) {
    const b = new GeoBuilder('matwall'); const names = Object.keys(MAT) as (keyof typeof MAT)[]; b.set({ mat: MAT.concrete, grime: 0.5 }); b.box([0, -0.2, 0], [40, 0.4, 14], { bevel: 0.02 });
    names.forEach((n, i) => { const col = i % 8, row = Math.floor(i / 8), x = (col - 3.5) * 2.3, y = 0.95 + row * 2.05, z = -row * 0.35; for (const s of [0, 1]) b.with({ mat: MAT[n], tint: PAINT[n] ?? '#ffffff', grime: 0.45, flags: s ? 0 : 1 }, () => { b.box([x + (s - 0.5) * 1.04, y, z], [1.02, 1.86, 0.5], { bevel: 0.03 }); if (s) b.cyl([x + 0.5, y - 0.9, z + 0.55], [x + 0.5, y - 0.1, z + 0.55], 0.22, 0.22, 24, { bevel: 0.02 }); }); });
    ctx.add(b.build(ctx.materials, 'matwall')); lamp(ctx, [-9, 8.5, 6], '#FFE2C0', 130, 0.4); lamp(ctx, [10, 7.5, 3], '#C9D6E4', 90, 0.8); lamp(ctx, [0, 3, 14], '#FFF0E0', 60, 1.5, false);
  } },
  /** every facade style: near row on the ground, the same styles far behind as towers */
  facades: { name: 'facades', async build(ctx) {
    const b = new GeoBuilder('facades'), MATS = [MAT.plaster, MAT.concrete, MAT.blackGlass, MAT.paleStone, MAT.brick, MAT.concrete, MAT.plaster, MAT.hullPlate, MAT.stainedConcrete, MAT.stainedConcrete, MAT.tile, MAT.tile, MAT.paintedMetal, MAT.concrete, MAT.paintedMetal, MAT.cableSkin], T = ['#B9A88A', '#ffffff', '#ffffff', '#ffffff', '#ffffff', '#ffffff', '#8FA08F', '#3E5A60', '#ffffff', '#ffffff', '#9DB0A2', '#C9BFA6', '#A9A594', '#ffffff', '#5E6B62', '#ffffff'], BAY = [3.2, 3.6, 3, 3, 3.1, 4.2, 4.2, 2.2, 3, 3.4, 3.6, 3.4, 3.2, 3.6, 3.8, 2.8];
    for (let s = 0; s < 16; s++) { const col = s % 8, row = Math.floor(s / 8), x = (col - 4) * 17, y = row * 15.4; b.with({ mat: MATS[s], tint: T[s], grime: 0.55 }, () => b.facade([x, y, 0], [1, 0, 0], [0, 1, 0], 16.4, 14.4, { style: s, bay: BAY[s], floor: 3.6, seed: 10 + s, lit: s === 9 ? 0.25 : 0.5 }));
      for (let k = 0; k < 3; k++) { const X = (s - 7.5) * 95 + k * 24, Z = -500 - k * 420, hh = 150 + 60 * Math.sin(s * 3 + k); b.with({ mat: MATS[s], tint: T[s], grime: 0.55 }, () => { b.facade([X, 0, Z], [1, 0, 0], [0, 1, 0], 44, hh + 60 * k, { style: s, bay: BAY[s], floor: 3.6, seed: 30 + s + k, lit: 0.35 }); }); } }
    b.with({ mat: MAT.asphalt }, () => b.quad([-90, 0, 40], [90, 0, 40], [90, 0, 0], [-90, 0, 0])); ctx.add(b.build(ctx.materials, 'facades')); for (let i = 0; i < 6; i++) lamp(ctx, [-60 + i * 24, 9, 9], i % 2 ? PALETTE.sodium : PALETTE.moon, 90, 0.6, i < 3);
  } },
  /** close panes: 16 room types, then a second row at random */
  windows: { name: 'windows', async build(ctx) {
    const b = new GeoBuilder('windows'); b.with({ mat: MAT.brick, grime: 0.6 }, () => { const xs = Array.from({ length: 9 }, (_, i) => -9.2 + i * 2.3); for (let r = 0; r < 3; r++) for (let i = 0; i < 8; i++) { const x0 = xs[i], y0 = r * 2.7, w = 2.3, h = 2.7, W = 1.36, H = 1.5, X = x0 + (w - W) / 2, Y = y0 + 0.75, z = -0.16; b.quad([x0, y0, 0], [x0 + w, y0, 0], [x0 + w, Y, 0], [x0, Y, 0], { uv: [x0, y0] }); b.quad([x0, Y + H, 0], [x0 + w, Y + H, 0], [x0 + w, y0 + h, 0], [x0, y0 + h, 0], { uv: [x0, Y + H] }); b.quad([x0, Y, 0], [X, Y, 0], [X, Y + H, 0], [x0, Y + H, 0], { uv: [x0, Y] }); b.quad([X + W, Y, 0], [x0 + w, Y, 0], [x0 + w, Y + H, 0], [X + W, Y + H, 0], { uv: [X + W, Y] });
      b.with({ mat: MAT.concrete, ao: 0.6 }, () => { b.quad([X, Y, 0], [X, Y, z], [X, Y + H, z], [X, Y + H, 0]); b.quad([X + W, Y, z], [X + W, Y, 0], [X + W, Y + H, 0], [X + W, Y + H, z]); b.quad([X, Y + H, z], [X + W, Y + H, z], [X + W, Y + H, 0], [X, Y + H, 0]); }); b.with({ mat: MAT.concrete }, () => b.box([X + W / 2, Y - 0.04, 0.0], [W + 0.16, 0.08, 0.36], { bevel: 0.01 }));
      b.with({ mat: MAT.paintedMetal, tint: ['#6E6A5C', '#2E4A44', '#5A2A20', '#2A2C2C'][(i + r) % 4] }, () => { for (const s of [0, 1]) { b.box([X + s * W + (s ? -1 : 1) * 0.03, Y + H / 2, z + 0.03], [0.06, H, 0.07], { bevel: 0.006 }); b.box([X + W / 2, Y + s * H + (s ? -1 : 1) * 0.03, z + 0.03], [W, 0.06, 0.07], { bevel: 0.006 }); } b.box([X + W / 2, Y + H / 2, z + 0.03], [0.05, H, 0.06], { bevel: 0.006 }); });
      const k = r * 8 + i, ty = r < 2 ? k : 99; b.window([X, Y, z], [1, 0, 0], [0, 1, 0], W, H, { seed: k * 7.3 + 1, lit: r < 2 ? 0.6 : 0.15 + 0.6 * ((i * 37) % 10) / 10, depth: 4, style: ty }); } }); b.with({ mat: MAT.asphalt }, () => b.quad([-12, 0, 10], [12, 0, 10], [12, 0, 0], [-12, 0, 0])); ctx.add(b.build(ctx.materials, 'windows')); lamp(ctx, [-6, 7, 6], PALETTE.moon, 25, 0.6); lamp(ctx, [6, 3, 6], PALETTE.sodium, 16, 0.4);
  } },
  street: { name: 'street', async build(ctx) {
    const b = new GeoBuilder('street'), y = 14; [[-9.5, MAT.asphalt, 0.5], [-3, MAT.tile, 0.45], [3, MAT.concrete, 0.5]].forEach(([x, m, f]) => b.with({ cls: 'street', mat: m, aux: [f, 0, 0, 0], tint: m === MAT.tile ? '#6E7A70' : '#ffffff' }, () => b.quad([x, y, 0], [x + 6.5, y, 0], [x + 6.5, y, -60], [x, y, -60], { uv: [x, 0] })));
    b.with({ mat: MAT.plaster, tint: '#8A7A62', grime: 0.7 }, () => { b.facade([-9.5, y, 0], [0, 0, -1], [0, 1, 0], 60, 14.4, { style: 10, bay: 4, floor: 3.6, seed: 4, lit: 0.6 }); b.facade([9.5, y, -60], [0, 0, 1], [0, 1, 0], 60, 14.4, { style: 4, bay: 3.2, floor: 3.6, seed: 5, lit: 0.5 }); b.facade([-9.5, y, -60], [1, 0, 0], [0, 1, 0], 19, 21.6, { style: 0, seed: 6, lit: 0.5 }); });
    b.at([-9.5, y + 4.2, -9], () => { addSign(b, ctx, { text: 'NINE VALVES TEA', style: 'neon', height: 0.5, color: PALETTE.sodium, shots: ALL }); }, Math.PI / 2); b.at([-9.5, y + 4.6, -20], () => { addSign(b, ctx, { text: 'PAWN', style: 'blade', height: 0.6, color: PALETTE.coral, shots: ALL }); }, Math.PI / 2); b.at([9.5, y + 3.9, -14], () => { addSign(b, ctx, { text: 'KELP KITCHEN', style: 'lightbox', height: 0.5, face: PALETTE.bone, color: '#1F4A45', shots: ALL }); }, -Math.PI / 2);
    for (let i = 0; i < 5; i++) { b.with({ cls: 'tube', tint: PALETTE.tungsten, aux: [9, 0, 0, 0] }, () => b.ellipsoid([i % 2 ? 5.5 : -5.5, y + 3.6, -5 - i * 7], [0.12, 0.16, 0.12])); lamp(ctx, [i % 2 ? 5.5 : -5.5, y + 3.4, -5 - i * 7], PALETTE.tungsten, 26, 0.15, i < 2); }
    for (let i = 0; i < 6; i++) b.at([-4 + i * 1.5, y + 3 + (i % 3) * 0.5, -12 - i], () => b.with({ cls: 'cloth', mat: i % 2 ? MAT.tarp : MAT.fabric, flags: i % 5, tint: ['#8E2F22', '#2E6B62', '#B9A47C', '#6B4A2A'][i % 4], aux: [i * 0.17, 0.08, i * 0.31, i === 3 ? 3 : 0] }, () => sheet(b, 1.2, 1.6, 14, 18)));
    for (let i = 0; i < 160; i++) { const a = b.rng.range(0, 6.28), r = b.rng.range(0, 0.5), t = b.rng.range(0.2, 1.1); b.at([4 + r * Math.cos(a), y + 0.7 + b.rng.range(0, 0.7), -4.5 + r * Math.sin(a)], () => b.with({ cls: 'foliage', flags: i % 5, aux: [b.rng.next(), 0.3, b.rng.next(), 0] }, () => { const s = b.rng.range(0.10, 0.2); b.quad([-s * 0.4, 0, 0], [s * 0.4, 0, 0], [s * 0.4, s, s * 0.3], [-s * 0.4, s, s * 0.3], { uv: [0, 0] }); const B = b.bucket('foliage'); for (let k = 0; k < 4; k++) { B.uv[(B.n - 4 + k) * 2] = k === 1 || k === 2 ? 1 : 0; B.uv[(B.n - 4 + k) * 2 + 1] = k > 1 ? 1 : 0; } }), a, t); }
    b.with({ mat: MAT.ceramic, tint: '#7A3A26' }, () => b.cyl([4, y, -4.5], [4, y + 0.6, -4.5], 0.28, 0.38, 24, { bevel: 0.02 })); ctx.add(b.build(ctx.materials, 'street'));
  } },
  signs: { name: 'signs', async build(ctx) {
    const b = new GeoBuilder('signs'); b.with({ mat: MAT.brick, grime: 0.6 }, () => b.quad([-14, 0, 0], [14, 0, 0], [14, 11, 0], [-14, 11, 0])); b.with({ mat: MAT.asphalt }, () => b.quad([-14, 0, 12], [14, 0, 12], [14, 0, 0], [-14, 0, 0]));
    const S = (p: V3, o: Omit<SignOpts, 'shots'>, ry = 0) => { b.at(p, () => { addSign(b, ctx, { ...o, shots: ALL }); }, ry); };
    S([-9.6, 9.2, 0], { text: 'SAINT VOLTAGE', style: 'neon', height: 0.5, color: PALETTE.sodium, sub: 'REPAIRS & PRAYERS', tidemark: true });
    S([-1.6, 9.3, 0], { text: 'MOTHERBOARD|MOTEL', style: 'channel', height: 0.62, color: PALETTE.coral });
    S([6.6, 9.3, 0], { text: 'LOWTIDE NOODLES', style: 'lightbox', height: 0.5, face: PALETTE.bone, color: '#7A2318', sub: 'HOT BROTH - OPEN LATE', tidemark: true });
    S([-12, 5.2, 0], { text: 'EELS', style: 'blade', height: 0.42, face: '#C9703A', color: '#2A1712', tidemark: true });
    S([-9.2, 6.2, 0], { text: 'PLATFORM 2 > LIFT OUT AGAIN', style: 'led', height: 0.26 });
    S([-3.4, 6.3, 0], { text: 'SECOND SKIN', style: 'painted', height: 0.42, face: '#1F4A45', color: '#D8B27A', sub: 'RAINCOATS & TAILORING', font: 'roman' });
    S([1.8, 6.3, 0], { text: 'MIND THE DRIP', style: 'enamel', height: 0.2, face: '#D8CFBC', color: '#6B2219' });
    S([5.2, 6.4, 0], { text: 'GATE 7', style: 'stencil', height: 0.5, color: '#D8CFBC' });
    S([9.2, 6.2, 0], { text: 'DEAD SIGNAL BAR', style: 'neon', height: 0.36, color: PALETTE.coral, color2: PALETTE.bone, tidemark: true });
    S([-9.6, 3.9, 0], { text: 'TIN MOON PAWN', style: 'lightbox', height: 0.3, color: '#1F4A45', bracket: 'hang' });
    S([-5.4, 3.6, 0], { text: 'LOW RENT|HIGH WATER', style: 'poster', height: 0.2, sub: 'ASK FOR MRS. ILSE' });
    S([-3.2, 3.4, 0], { text: 'NO CREDIT', style: 'sticker', height: 0.07 });
    S([-0.6, 3.6, 0], { text: 'KEYS CUT', style: 'enamel', height: 0.26, face: '#6B2A20', color: '#D8CFBC', bracket: 'wall' });
    S([3, 3.6, 0], { text: 'QUILL & TARN', style: 'channel', height: 0.3, color: PALETTE.gold, font: 'roman' });
    S([7.4, 3.7, 0], { text: 'BARNACLE LOANS', style: 'painted', height: 0.34, panel: false, color: '#CFC3A6', font: 'condensed', sub: 'EST. 0 M ABOVE SEA LEVEL' });
    S([12, 4.4, 0], { text: 'MOTEL', style: 'blade', height: 0.5, color: PALETTE.coral });
    b.with({ mat: MAT.paintedMetal }, () => b.box([0, 1.2, 0.3], [6, 2.4, 0.6], { bevel: 0.02 })); ctx.add(b.build(ctx.materials, 'signs')); lamp(ctx, [-6, 8, 9], PALETTE.tungsten, 50, 0.6); lamp(ctx, [8, 9, 8], PALETTE.moon, 40, 0.6);
  } },
};
void THREE;
