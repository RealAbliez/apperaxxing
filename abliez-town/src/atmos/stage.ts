/** Small helpers shared by the shot files: objects that can only be made once every lamp of the city exists, and one lamp bank per shot. */
import * as THREE from 'three';
import type { CityContext, ShotId } from '../core/types';
import { LightBank } from './lights';

/** make() runs once, before the first pass that shows one of `shots`: by then every module has added its lamps. Same result whenever that happens */
export function late(ctx: CityContext, shot: ShotId, make: (bank: LightBank) => { obj: THREE.Object3D; reflect?: boolean }[], update?: (t: number) => void) {
  const G = new THREE.Group(), H = new THREE.Group(); G.name = 'atmos/a' + shot; H.name = 'atmos/b' + shot; ctx.addForward(G, { shots: [shot] }); ctx.addForward(H, { shots: [shot], reflect: false }); let bank: LightBank | null = null;
  ctx.onUpdate((t, s) => { if (s !== shot) return; if (!bank) { bank = new LightBank(ctx, shot); for (const { obj, reflect } of make(bank)) { const g = reflect ?? true ? G : H; obj.layers.mask = g.layers.mask; obj.traverse(o => { o.layers.mask = g.layers.mask; }); g.add(obj); } } bank.refresh(t); update?.(t); }, [shot]);
}
