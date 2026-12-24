import type { CityModule } from './types';
/** build order matters only for lights/shadows bookkeeping; modules must not import each other's internals */
export const MODULES: { name: string; load: () => Promise<CityModule> }[] = [
  { name: 'layout', load: async () => (await import('../layout/index')).default },
  { name: 'archHigh', load: async () => (await import('../arch-high/index')).default },
  { name: 'archLow', load: async () => (await import('../arch-low/index')).default },
  { name: 'life', load: async () => (await import('../life/index')).default },
  { name: 'atmos', load: async () => (await import('../atmos/index')).default },
  { name: 'lighting', load: async () => (await import('../lighting/index')).default },
];
