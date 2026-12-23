/**
 * THE CITY PLAN. Pure data and pure functions of film time; no three.js. Import from here.
 *   hero.ts    whaleAt, boatAt, figureAt: what the cameras are timed against      tether.ts   the fallen cable, piers, tears, train
 *   drop.ts    frontages, bridges, stalls, puddles, signs, lifts, walkers         lowtide.ts  hulls, stilts, moorings, canals, mouth
 *   routes.ts  traffic lanes, drones, ships, birds, whale spine                   fabric.ts   the lots, the Crown, landmarks, massing
 */
export * from './hero'; export * from './tether'; export * from './drop'; export * from './lowtide'; export * from './routes'; export * from './fabric';
/** Title card of shot 5. Screen rectangle in fractions of the frame (x right, y down): the calm, dark lower-left triangle under the Spindle and the Tether. Fades up t0..t1, holds to 30 */
export const TITLE = { text: 'NEVERTIDE', t0: 26.6, t1: 27.6, /* spans the whale above it and ends clear of the Spindle's foot */ rect: { x: 0.05, y: 0.752, w: 0.25, h: 0.059 } };
