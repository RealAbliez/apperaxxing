/** Player module. Version 0: free-fly camera only. Walking, collision and sound belong to the player agent. */
import { Euler, Vector3 } from 'three';
import type { Ctx, KingdomModule } from '../../core/types';

/** Keys 1 to 6. */
const VIEWS = ['s_hero', 's_bridge', 's_court', 's_down', 's_alley', 's_up'];

export class Player implements KingdomModule {
  readonly name = 'player' as const;
  private readonly keys = new Set<string>();
  private readonly look = new Euler(0, 0, 0, 'YXZ');
  private readonly velocity = new Vector3();

  init(ctx: Ctx): void {
    if (ctx.shotMode) return;
    const el = ctx.renderer.domElement;
    el.addEventListener('click', () => { void el.requestPointerLock(); });
    addEventListener('keydown', (e) => {
      this.keys.add(e.code);
      const c = ctx.layout.cameras[VIEWS[Number(e.code.replace('Digit', '')) - 1]];
      if (!c) return;
      ctx.camera.fov = c.fov; ctx.camera.updateProjectionMatrix(); ctx.camera.position.fromArray(c.pos); ctx.camera.lookAt(c.look[0], c.look[1], c.look[2]); this.velocity.set(0, 0, 0);
    });
    addEventListener('keyup', (e) => this.keys.delete(e.code));
    addEventListener('mousemove', (e) => {
      if (document.pointerLockElement !== el) return;
      this.look.setFromQuaternion(ctx.camera.quaternion);
      this.look.y -= e.movementX * 0.0021;
      this.look.x = Math.max(-1.55, Math.min(1.55, this.look.x - e.movementY * 0.0021));
      ctx.camera.quaternion.setFromEuler(this.look);
    });
  }

  update(ctx: Ctx, dt: number): void {
    if (ctx.shotMode) return;
    const k = this.keys, on = (c: string) => (k.has(c) ? 1 : 0);
    const want = new Vector3(on('KeyD') - on('KeyA'), 0, on('KeyS') - on('KeyW')).applyQuaternion(ctx.camera.quaternion);
    want.y += on('Space') - on('ControlLeft');
    if (want.lengthSq() > 0) want.normalize().multiplyScalar(k.has('ShiftLeft') ? 90 : 18);
    this.velocity.lerp(want, 1 - Math.exp(-dt * 7));
    ctx.camera.position.addScaledVector(this.velocity, dt);
  }
}
