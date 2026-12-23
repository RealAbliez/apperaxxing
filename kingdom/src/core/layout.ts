import raw from '../world/layout.json';

export type Vec3 = [number, number, number];
export type Vec2 = [number, number];

export interface IslandDef { id: string; name: string; pos: Vec3; radius: Vec2; depth: number; tips: number; seed: number; rough?: number; far?: boolean }
export interface BridgeDef { id: string; from: Vec3; to: Vec3; width: number; arch: number; spans: number; gap?: { at: number; size: number; stones?: number } }
export type TowerTop = 'witch' | 'needle' | 'helm' | 'ogee' | 'crown' | 'garden' | 'broken';
export interface TowerDef { id: string; pos: Vec3; r: number; h: number; roof: number; lean: number; top: TowerTop; note?: string }
export interface ShotDef { label: string; pos: Vec3; look: Vec3; fov: number }

export interface Layout {
  sun: { toSun: Vec3 };
  levels: { upper: number; lower: number; cloudTop: number; cloudHole: { center: Vec2; radius: number }; blendHigh: number; blendLow: number };
  anchors: Record<'hero' | 'lees', Vec3>;
  islands: IslandDef[];
  castles: { id: string; island: string }[];
  ledge: { pos: Vec3; radius: Vec2; depth: number };
  bridges: BridgeDef[];
  heroCastle: {
    terraces: { y: number; poly: Vec2[] }[];
    towers: TowerDef[];
    hall: { pos: Vec3; size: Vec3; roof: number };
    walls: { from: Vec2; to: Vec2; h: number }[];
    gate: { pos: Vec3; width: number; height: number; depth: number; top: number };
    stairs: { x: number; z0: number; z1: number; y: number; rise: number; width: number }[];
    fountain: { pos: Vec3; radius: number };
    portal: { pos: Vec3; width: number; height: number };
  };
  tree: { id: string; pos: Vec3; height: number; canopy: number; lean: Vec2 };
  undercity: {
    street: { points: Vec2[]; width: number };
    naveArches: { z: number; x: number; broken: 'none' | 'left' | 'right' | 'top'; halfSpan?: number; height?: number }[];
    arch: { halfSpan: number; height: number; pier: number };
    bearer: { pos: Vec3; height: number; plazaRadius: number; yaw: number; palm: Vec2; thumbReach: number };
    alley: { name: string; points: Vec2[]; width: number };
    pool: { name: string; pos: Vec3; radius: number };
    fallenSpire: { pos: Vec3; height: number; tilt: number };
    basin: { center: Vec2; inner: number; outer: number; rim: number };
  };
  chains: { from: Vec3; to: Vec3; sag: number }[];
  waterfalls: { id: string; top: Vec3; width: number; drop: number }[];
  shafts: { top: Vec3; bottom: Vec3; r0: number; r1: number }[];
  spawn: Record<'upper' | 'lower', { pos: Vec3; yaw: number }>;
  cameras: Record<string, ShotDef>;
}

export const layout = raw as unknown as Layout;

export function island(id: string): IslandDef {
  const found = layout.islands.find((i) => i.id === id);
  if (!found) throw new Error(`Unknown island "${id}"`);
  return found;
}
