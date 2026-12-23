/** Finds what lies below a point, so that drips hit the stones and leaves come to rest on them. Only used while loading. */
import { Box3, FrontSide, Matrix4, Ray, Vector3, type Material, type Mesh, type Scene } from 'three';
import { MeshBVH } from 'three-mesh-bvh';

export class Ground {
  private readonly parts: { mesh: Mesh; box: Box3; tree?: MeshBVH; back: Matrix4 }[] = [];
  private readonly ray = new Ray(); private readonly down = new Vector3(); private readonly hit = new Vector3();

  constructor(scene: Scene, solid: Material) {
    scene.updateMatrixWorld(true);
    scene.traverseVisible((o) => {
      const mesh = o as Mesh & { isInstancedMesh?: boolean }; if (!mesh.isMesh || mesh.isInstancedMesh || mesh.material !== solid) return;
      if (!mesh.geometry.boundingBox) mesh.geometry.computeBoundingBox();
      this.parts.push({ mesh, box: mesh.geometry.boundingBox!.clone().applyMatrix4(mesh.matrixWorld), back: mesh.matrixWorld.clone().invert() });
    });
  }

  /** Metres from p straight down to the first surface, or null when there is none within `far`. */
  below(p: Vector3, far: number): number | null {
    let best: number | null = null;
    for (const part of this.parts) {
      const b = part.box; if (p.x < b.min.x || p.x > b.max.x || p.z < b.min.z || p.z > b.max.z || b.min.y > p.y || b.max.y < p.y - far) continue;
      part.tree ??= new MeshBVH(part.mesh.geometry, { indirect: true });
      this.ray.origin.copy(p).applyMatrix4(part.back); this.ray.direction.copy(this.down.set(0, -1, 0)).transformDirection(part.back);
      const h = part.tree.raycastFirst(this.ray, FrontSide); if (!h) continue;
      const d = p.y - this.hit.copy(h.point).applyMatrix4(part.mesh.matrixWorld).y;
      if (d <= far && (best === null || d < best)) best = d;
    }
    return best;
  }
}
