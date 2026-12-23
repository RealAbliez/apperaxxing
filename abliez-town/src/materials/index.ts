import type * as THREE from 'three';
import type { MaterialLib } from '../core/types';
import { stubMaterials } from '../core/baseline';
/** agent 5 replaces this */
export async function createMaterials(gl: THREE.WebGLRenderer): Promise<MaterialLib> { return stubMaterials(); }
