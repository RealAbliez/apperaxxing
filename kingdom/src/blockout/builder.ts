/** Collects simple shapes into one merged mesh. Blockout only: every shape here is replaced by a Blender model later. */
import {
  BoxGeometry, BufferAttribute, BufferGeometry, CatmullRomCurve3, Color, ConeGeometry, CylinderGeometry, ExtrudeGeometry, IcosahedronGeometry,
  LatheGeometry, Matrix4, Mesh, Path, Quaternion, Shape, TubeGeometry, Vector2, Vector3, Euler,
} from 'three';
import { SURFACE_LAYERS, type SurfaceId } from '../core/materials';
import type { Material } from 'three';

export function rng(seed: number): () => number {
  let s = (seed * 2654435761) >>> 0 || 1;
  return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; };
}

export interface Place { at?: [number, number, number]; rot?: [number, number, number]; scale?: number | [number, number, number] }

export class Builder {
  private pos: number[] = []; private nor: number[] = []; private uv: number[] = []; private paint: number[] = []; private tint: number[] = [];
  readonly rnd = rng(1234);
  /** Centre and colour of everything added, used to seed baked lights from glow shapes. */
  readonly spots: { at: [number, number, number]; tint: string }[] = [];

  add(g: BufferGeometry, layer: SurfaceId, p: Place = {}, tint: string | Color = '#ffffff', ao = 1): this {
    const s = p.scale ?? 1;
    if (typeof tint === 'string') this.spots.push({ at: p.at ?? [0, 0, 0], tint });
    const m = new Matrix4().compose(
      new Vector3(...(p.at ?? [0, 0, 0])), new Quaternion().setFromEuler(new Euler(...(p.rot ?? [0, 0, 0]), 'YXZ')),
      Array.isArray(s) ? new Vector3(...s) : new Vector3(s, s, s));
    const q = g.index ? g.toNonIndexed() : g;
    q.applyMatrix4(m);
    const P = q.getAttribute('position'), N = q.getAttribute('normal');
    const c = new Color(tint), L = SURFACE_LAYERS[layer], r = this.rnd();
    for (let i = 0; i < P.count; i++) {
      this.pos.push(P.getX(i), P.getY(i), P.getZ(i));
      const nx = N.getX(i), ny = N.getY(i), nz = N.getZ(i);
      this.nor.push(nx, ny, nz);
      const ax = Math.abs(nx), ay = Math.abs(ny), az = Math.abs(nz);
      if (ay > ax && ay > az) this.uv.push(P.getX(i), P.getZ(i)); else if (ax > az) this.uv.push(P.getZ(i), P.getY(i)); else this.uv.push(P.getX(i), P.getY(i));
      this.paint.push(ao, 0, r, 0);
      this.tint.push(c.r, c.g, c.b, L / 255);
    }
    return this;
  }

  box(w: number, h: number, d: number, layer: SurfaceId, p: Place, tint?: string, taper = 1): this {
    const g = new BoxGeometry(w, h, d);
    g.translate(0, h / 2, 0);
    if (taper !== 1) {
      const P = g.getAttribute('position');
      for (let i = 0; i < P.count; i++) if (P.getY(i) > h * 0.5) { P.setX(i, P.getX(i) * taper); P.setZ(i, P.getZ(i) * taper); }
      g.computeVertexNormals();
    }
    return this.add(g, layer, p, tint);
  }

  lathe(profile: [number, number][], seg: number, layer: SurfaceId, p: Place, tint?: string): this {
    return this.add(new LatheGeometry(profile.map(([x, y]) => new Vector2(x, y)), seg), layer, p, tint);
  }

  cone(r: number, h: number, seg: number, layer: SurfaceId, p: Place, tint?: string): this {
    const g = new ConeGeometry(r, h, seg); g.translate(0, h / 2, 0); return this.add(g, layer, p, tint);
  }

  cyl(r0: number, r1: number, h: number, seg: number, layer: SurfaceId, p: Place, tint?: string): this {
    const g = new CylinderGeometry(r1, r0, h, seg); g.translate(0, h / 2, 0); return this.add(g, layer, p, tint);
  }

  tube(points: Vector3[], r: number, seg: number, layer: SurfaceId, tint?: string, taperEnd = 1): this {
    const c = new CatmullRomCurve3(points), n = Math.max(6, points.length * 5);
    const g = new TubeGeometry(c, n, r, seg);
    if (taperEnd !== 1) {
      const P = g.getAttribute('position'), v = new Vector3();
      for (let i = 0; i <= n; i++) {
        const k = 1 + (taperEnd - 1) * (i / n), o = c.getPointAt(i / n);
        for (let j = 0; j <= seg; j++) { const q = i * (seg + 1) + j; v.fromBufferAttribute(P, q).sub(o).multiplyScalar(k).add(o); P.setXYZ(q, v.x, v.y, v.z); }
      }
      g.computeVertexNormals();
    }
    return this.add(g, layer, {}, tint);
  }

  blob(r: number, layer: SurfaceId, p: Place, tint?: string, rough = 0.18, seed = 1): this {
    const g = new IcosahedronGeometry(r, 3), P = g.getAttribute('position'), v = new Vector3();
    for (let i = 0; i < P.count; i++) {
      v.fromBufferAttribute(P, i);
      const k = 1 + rough * (Math.sin(v.x * 1.9 / r * 2 + seed) * Math.cos(v.y * 2.3 / r * 2 + seed * 2.1) + Math.sin(v.z * 3.1 / r * 1.6 + seed * 0.7) * 0.6);
      P.setXYZ(i, v.x * k, v.y * k, v.z * k);
    }
    g.computeVertexNormals();
    return this.add(g, layer, p, tint);
  }

  /** Wall with a pointed-arch opening, centred on x, standing on y = 0. */
  arch(width: number, height: number, depth: number, open: number, spring: number, layer: SurfaceId, p: Place, tint?: string): this {
    const s = new Shape();
    s.moveTo(-width / 2, 0); s.lineTo(width / 2, 0); s.lineTo(width / 2, height); s.lineTo(-width / 2, height); s.closePath();
    const h = new Path(), a = open / 2, R = open * 0.92;
    h.moveTo(-a, 0); h.lineTo(-a, spring);
    const peak = Math.sqrt(R * R - (R - a) * (R - a));
    h.quadraticCurveTo(-a * 0.96, spring + peak * 0.66, 0, spring + peak); h.quadraticCurveTo(a * 0.96, spring + peak * 0.66, a, spring); h.lineTo(a, 0); h.closePath();
    s.holes.push(h);
    const g = new ExtrudeGeometry(s, { depth, bevelEnabled: false, curveSegments: 8 });
    g.translate(0, 0, -depth / 2);
    return this.add(g, layer, p, tint);
  }

  build(material: Material, name: string): Mesh {
    const g = new BufferGeometry();
    g.setAttribute('position', new BufferAttribute(new Float32Array(this.pos), 3));
    g.setAttribute('normal', new BufferAttribute(new Float32Array(this.nor), 3));
    g.setAttribute('uv', new BufferAttribute(new Float32Array(this.uv), 2));
    g.setAttribute('aPaint', new BufferAttribute(new Uint8Array(this.paint.map((v) => Math.round(v * 255))), 4, true));
    g.setAttribute('aTint', new BufferAttribute(new Uint8Array(this.tint.map((v) => Math.min(255, Math.round(v * 255)))), 4, true));
    const m = new Mesh(g, material); m.name = name; return m;
  }
}
