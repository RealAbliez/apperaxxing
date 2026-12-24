/**
 * THE LIGHT TABLES. One file per shot (shot1.ts .. shot5.ts) holds every number that decides how that shot is lit. This file says what the numbers mean.
 * Colours are linear RGB. Distances in metres. Radiance and power use the units of docs/ARCHITECTURE.md.
 */
import type { CityLight, PostParams, RGB, ShotId, V3 } from '../core/types';
import { PALETTE, lin } from '../core/canon';

/** a named light of ours. `at` may move with film time */
export interface NamedLight extends Omit<CityLight, 'shots' | 'pos' | 'update' | 'color'> { name: string; pos: V3; color: RGB; at?(t: number): V3; aim?: V3; /** cone: full brightness inside, nothing outside, degrees from the axis */ cone?: [number, number]; /** power multiplier over time */ dim?(t: number): number }
/** rebalance lights that other modules registered, by name (regular expression; '' = lights without a name) */
export interface Adjust { match: string; gain?: number; fog?: number; radius?: number; /** only those within r metres of x, y, z */ at?: [x: number, y: number, z: number, r: number]; /** only those that pass */ test?(l: CityLight): boolean;
  /** fixed for all shots when the city is built. `key`: evaluated in every pass, so that its glow in the mist is sampled finely: a strong lamp in fog that gets two or three visits a frame shows as a ball with a rim */ key?: boolean; /** new cone, degrees: fully lit inside, dark outside */ cone?: [number, number] }
/** big soft moonlit-cloud lights far outside the city are `key` without shadow and fog 0 */
/** a local bank of steam or mist baked into the shot's fog map: x, z, radius, amount 0..1 */
export type Puff = [x: number, z: number, r: number, k: number];
/** a colourist's window: a flat lit thing in the world (a sign that shouts) held down in the grade. It follows the camera. Middle, half its width and half its height as vectors in metres */
export interface Window { at: V3; right: V3; up: V3; gain: number; /** the tube beyond this point (-1 left .. 1 right) is weaker by this factor */ weak: [from: number, gain: number]; /** 0..1 dirt along the lower edge and in the corners */ stain: number }
export interface ShotLook {
  post: PostParams;
  moon: { /** degrees clockwise from north, degrees above the horizon */ az: number; el: number; color: RGB; /** irradiance */ power: number; /** radians: softness of its shadows */ size: number };
  /** the sky as a light. 1 = its true radiance */ dome: number;
  sky: { zenith: RGB; horizon: RGB; /** radiance of the bright patch round the veiled moon */ halo: number; haloColor: RGB; /** where the patch stands, if not at the light's own direction [az, el] */ haloAt?: [number, number]; /** 0 clear .. 1 closed */ cover: number; /** moonlit cloud radiance */ cloud: RGB; /** glow of the city on the underside of the cloud, strongest low down */ city: RGB; /** broad, soft, bright bank of cloud used as a fill for the city: direction [az, el], radiance, how tight */ bank: [number, number]; bankColor: RGB; bankTight: number };
  fog: {
    /** street mist: extinction per metre at the ground, height over which it falls to 37 %, and the height of the ground */ sigma: number; fall: number; ground: number;
    /** a second layer with a definite top: extinction, height of its top, softness of the top, how far noise pushes the top up and down */ layer: number; top: number; soft: number; billow: number;
    /** thin haze everywhere: extinction at sea level, scale height */ air: number; airFall: number;
    /** noise: metres per tile (horizontal, vertical), how far it thins and thickens the mist (0..1), wind m/s */ tile: [number, number]; lumpy: number; wind: V3;
    /** steam: extinction at full strength, height of its foot, fall-off height, places */ steam: number; steamY: number; steamFall: number; puffs: Puff[];
    /** phase function: forward lobe g, its share, backward lobe g */ g1: number; share: number; g2: number;
  };
  /** light that has already bounced around inside the mist */
  haze: { /** radiance the city's own lamps put into the mist at street level where it is busiest, and the height over which it fades */ glow: RGB; glowFall: number; /** same everywhere, however dark the street */ base: RGB; /** moonlit from above: radiance above the mist */ sky: RGB; skyFrom: number; skyTo: number; /** extra toward the moon */ moon: number; /** colour that distance turns it into, and over how many metres */ far: RGB; farDist: number; /** airlight that grows with distance from the lens and has no lamp in it: each plane of houses stands a step paler and bluer than the one before. Colour near and far (radiance), from and to metres, full up to `top` metres above the ground, then fading over `fall` */ deep?: { near: RGB; far: RGB; from: number; to: number; top: number; fall: number; /** how much thicker the mist gets over that stretch */ thick: number } };
  /** a broad pool of coloured light in the mist with no lamp in it: middle, radius on the ground, half height, radiance at the middle, how much of the amber glow it pushes aside. Smooth however lumpy the mist; a point lamp in lumpy mist draws ragged edges */
  pool?: { at(t: number): V3; r: number; h: number; color: RGB; hold: number };
  /** the mist's own light, corrected place by place (at most 4), each fading out softly over `r` on the ground and `h` in height: `color` adds light, `hold` pushes the amber glow aside, `dim` takes away a share of everything */
  airs?: { name: string; at: V3; r: number; h: number; color?: RGB; hold?: number; dim?: number }[];
  grade: { /** saturation left in the shadows before they are tinted (1 = all): lets the tint win over warm spill */ shadowSat?: number; contrast: number; /** white point: exposed radiance that reaches 1 */ white: number; toe: number; sat: number; shadow: RGB; mid: RGB; high: RGB; /** share of colour bled between channels before the curve: how pale bright lamps burn */ bleed: number };
  /** area of the baked maps on the ground: x0, z0, x1, z1; blur of the glow in metres */ map: [number, number, number, number]; blur: [number, number]; /** below 1 lifts the quieter streets toward the busy ones */ glowGamma: number;
  adjust: Adjust[];
  window?: Window;
  /** a soft patch of ground whose cool reflections are printed brighter: `gain` per colour channel; anything darker than `from` (linear, exposed) or warm stays as it is */
  wet?: { at: V3; right: V3; up: V3; gain: RGB; from: number };
  lights: NamedLight[];
}
export const SODIUM = lin(PALETTE.sodium), TUNGSTEN = lin(PALETTE.tungsten), GOLD = lin(PALETTE.gold), CORAL = lin(PALETTE.coral), EMBER = lin(PALETTE.ember), MOON = lin(PALETTE.moon), WHALE = lin(PALETTE.whale);
/** unit-luminance version of a colour, times k: lets a table say "how bright" and "what colour" apart */
export const tone = (c: RGB, k: number): RGB => { const l = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]; return [c[0] / l * k, c[1] / l * k, c[2] / l * k]; };
export const hex = (h: string, k: number): RGB => tone(lin(h), k);
export const dirOf = (az: number, el: number): V3 => { const a = az * Math.PI / 180, e = el * Math.PI / 180; return [Math.sin(a) * Math.cos(e), Math.sin(e), -Math.cos(a) * Math.cos(e)]; };
export type Tables = Record<ShotId, ShotLook>;
