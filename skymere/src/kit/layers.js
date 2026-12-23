// Texture-array layers. size = metres covered by one texture repeat, mean = linear average of the albedo
// (so vertex colour becomes the real average colour), metal = metalness.
export const LAYERS = [
  ['stone', 4.2, .50, 0, 'coursed castle blocks'],
  ['rubble', 4.4, .38, 0, 'rough fieldstone, for plinths and foundations'],
  ['brick', 2.6, .42, 0, 'small bricks'],
  ['marble', 6.0, .68, 0, 'polished veined slabs'],
  ['plaster', 4.6, .66, 0, 'hand-trowelled wall render'],
  ['planks', 2.6, .36, 0, 'boards, grain along v'],
  ['timber', 1.5, .36, 0, 'solid beams, grain along v'],
  ['scales', 3.2, .36, 0, 'fish-scale roof slates'],
  ['shingles', 3.2, .36, 0, 'split square roof tiles'],
  ['thatch', 4.0, .42, 0, 'straw roof'],
  ['cobble', 3.8, .36, 0, 'rounded paving'],
  ['rock', 13., .34, 0, 'cliff rock'],
  ['grass', 7.0, .40, 0, 'meadow'],
  ['dirt', 6.0, .42, 0, 'path earth'],
  ['bark', 2.4, .32, 0, 'tree bark, ridges along v'],
  ['metal', 2.2, .62, 1, 'hammered metal'],
  ['filigree', 1.8, .50, 1, 'raised gold scrollwork on a dark bed'],
  ['cloth', 2.4, .56, 0, 'woven fabric'],
  ['crystal', 3.0, .50, 0, 'glowing crystal'],
  ['glass', 2.0, .44, 0, 'leaded window glass, lit from inside'],
  ['stained', 2.6, .42, 0, 'stained glass, lit from inside'],
  ['lava', 5.0, .20, 0, 'cracked crust over molten rock'],
  ['plain', 5.0, .62, 0, 'smooth painted surface'],
  ['leaf', 1.0, .44, 0, 'foliage cards (cut out)'],
].map(([name, size, mean, metal, note], index) => ({ name, size, mean, metal, note, index }));
export const LAYER = Object.fromEntries(LAYERS.map(l => [l.name, l]));
export const FILE = { stone: 'stone' };
