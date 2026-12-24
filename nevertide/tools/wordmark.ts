// prints the page's wordmark as inline SVG, in the lettering of the film's own title. npx rolldown tools/wordmark.ts --file out/wm.mjs --platform node && node out/wm.mjs
import { strokeText, TITLE_FONT } from '../src/materials/font'; import { TITLE } from '../src/layout/plan';
const T = strokeText(TITLE.text, { font: TITLE_FONT, height: 100, outlines: true, res: 60 } as Parameters<typeof strokeText>[1]), P = T.outlines.flatMap(o => [o.outer, ...o.holes]), xs = P.flat().map(p => p[0]), ys = P.flat().map(p => p[1]);
const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys), n = (v: number) => +v.toFixed(1), d = P.map(r => 'M' + r.map(p => `${n(p[0] - x0)} ${n(y1 - p[1])}`).join('L') + 'Z').join('');
console.log(`<svg viewBox="0 0 ${n(x1 - x0)} ${n(y1 - y0)}" role="img" aria-label="Nevertide"><path fill="currentColor" fill-rule="evenodd" d="${d}"/></svg>`);
