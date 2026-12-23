/** Gate bridge, its floating stones, and the ground side of the courtyard. */
import { DynamicDrawUsage, InstancedMesh, Matrix4, Quaternion, Vector3, type Mesh, type Object3D } from 'three';
import type { LoadedModel } from '../../core/assets';
import type { Ctx } from '../../core/types';

/** GLBs authored in place, relative to the hero anchor (0, 300, 0). */
const MODELS = ['bridge', 'court_ground', 'court_terrace', 'court_life'].map((n) => `castles/${n}.glb`);
/** Garden things behind the walls: not drawn from further away than this (metres, times the quality's lodScale). A visitor below the top of the
 *  curtain wall sees the garden through the gate only: from the bridge it stops at LIFE_LOW. */
const LIFE = 'castles/court_life.glb', LIFE_RANGE = 130, LIFE_LOW = 62, WALL_TOP = 314, LIFE_CENTRE = new Vector3(-20, 303, 50);
const STONES = 'castles/bridge_stones.glb';

/** One drifting stone: where it rests and how it moves. */
interface Drift { mesh: InstancedMesh; index: number; pos: Vector3; q: Quaternion; axis: Vector3; scale: number; amp: number; rate: number; phase: number; turn: number }

const UP = new Vector3(0, 1, 0), M = new Matrix4(), P = new Vector3(), S = new Vector3(), Q = new Quaternion();

export class Bridge {
  private readonly drifts: Drift[] = [];
  private life?: Object3D;

  async load(ctx: Ctx): Promise<void> { await Promise.all([...MODELS, STONES].map((m) => ctx.assets.model(m))); }

  async init(ctx: Ctx): Promise<void> {
    for (const m of MODELS) { const placed = await ctx.place(m, 'hero'); if (m === LIFE) this.life = placed.root; }
    this.addStones(ctx, await ctx.assets.model(STONES));
  }

  /** The GLB brings every stone once and a socket SKT_stone_<model>_<nn> for every copy. */
  private addStones(ctx: Ctx, model: LoadedModel): void {
    const anchor = new Vector3(...ctx.layout.anchors.hero);
    model.root.traverse((o) => {
      const src = o as Mesh, letter = /^FLT_Stone_(\w)/.exec(o.name)?.[1];
      if (!src.isMesh || !letter) return;
      const spots = model.sockets.filter((s) => s.kind === 'stone' && s.detail === letter);
      const mesh = new InstancedMesh(src.geometry, src.material, spots.length);
      mesh.name = o.name; mesh.instanceMatrix.setUsage(DynamicDrawUsage);
      spots.forEach((s, index) => {
        const right = new Vector3().crossVectors(s.up, s.forward), e = s.extras as Record<string, number>, d: Drift = {
          mesh, index, pos: s.position.clone().add(anchor), q: new Quaternion().setFromRotationMatrix(M.makeBasis(right, s.up, s.forward)),
          axis: new Vector3(Math.sin(e.phase * 40), 1.2, Math.cos(e.phase * 40)).normalize(), scale: s.scale,
          amp: e.amp, rate: (2 * Math.PI) / e.period, phase: e.phase * 2 * Math.PI, turn: (e.turn * Math.PI) / 180,
        };
        this.drifts.push(d); this.pose(d, 0);
      });
      mesh.computeBoundingSphere(); if (mesh.boundingSphere) mesh.boundingSphere.radius += 0.5;
      ctx.scene.add(mesh);      // no shadows: they hang over the void, and six more draw calls per shadow map buy nothing
    });
  }

  private pose(d: Drift, t: number): void {
    const a = d.rate * t + d.phase;
    P.copy(d.pos).addScaledVector(UP, Math.sin(a) * d.amp);
    Q.setFromAxisAngle(d.axis, Math.sin(a * 0.62 + d.phase) * d.turn).multiply(d.q);
    d.mesh.setMatrixAt(d.index, M.compose(P, Q, S.setScalar(d.scale)));
    d.mesh.instanceMatrix.needsUpdate = true;
  }

  update(ctx: Ctx, _dt: number, t: number): void {
    for (const d of this.drifts) this.pose(d, t);
    if (this.life) this.life.visible = ctx.camera.position.distanceTo(LIFE_CENTRE) < (ctx.camera.position.y < WALL_TOP ? LIFE_LOW : LIFE_RANGE * ctx.quality.lodScale);
  }
}
