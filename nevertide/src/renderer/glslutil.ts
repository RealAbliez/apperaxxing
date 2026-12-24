import { GLSL_COMMON } from '../core/glsl';
const NAMES = [...GLSL_COMMON.matchAll(/^(?:float|vec[234])\s+(\w+)\(/gm)].map(m => m[1]), USES = new RegExp(`\\b(${NAMES.join('|')})\\s*\\(`);
/** Join shader parts so GLSL_COMMON appears exactly once at the top if any part contains or needs it, whoever included it. */
export function assemble(head: string, ...parts: string[]): string {
  let body = parts.join('\n'); const had = body.includes(GLSL_COMMON); if (had) body = body.split(GLSL_COMMON).join('\n');
  return head + '\n' + (had || USES.test(body) ? GLSL_COMMON : '') + body;
}
