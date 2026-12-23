/** Cascaded key-light shadows. Distant cascades are cached and only redrawn when the camera has moved far enough. */
import {
  Color, DepthFormat, DepthTexture, DoubleSide, FloatType, GLSL3, GreaterEqualCompare, InstancedMesh, LessEqualCompare, LinearFilter,
  Matrix4, Mesh, NearestFilter, OrthographicCamera, PerspectiveCamera, RedFormat, Scene, ShaderMaterial, UnsignedByteType,
  Vector3, WebGLRenderTarget, type Object3D, type Texture, type WebGLRenderer,
} from 'three';
import { K_COMMON, K_UNIFORMS, K_WIND } from '../../core/glsl';
import type { ShadowRegistry } from '../../core/types';
import { MAX_CASCADES, type SharedUniforms } from '../../core/uniforms';

const DEPTH_VERT = /* glsl */ `
in vec4 aPaint;
void main() {
  mat4 M = modelMatrix;
  #ifdef USE_INSTANCING
    M = modelMatrix * instanceMatrix;
  #endif
  vec4 wp = M * vec4(position, 1.0);
  #ifdef KINGDOM_CLOTH
    wp.xyz += kWind(wp.xyz, aPaint.a, 0.6, fract(dot(M[3].xyz, vec3(0.137, 0.071, 0.193)) + aPaint.b));
  #endif
  gl_Position = projectionMatrix * viewMatrix * wp;
}`;

export class KeyShadows implements ShadowRegistry {
  private readonly scene = new Scene();
  private readonly cameras: OrthographicCamera[] = [];
  private targets: WebGLRenderTarget[] = [];
  private readonly lastCenter: Vector3[] = [];
  private readonly lastDir = new Vector3();
  private dirty = true;
  private frame = 0;
  private readonly plain: ShaderMaterial;
  private readonly swaying: ShaderMaterial;
  /** View distance where each cascade ends, in metres. */
  private splits = [26, 110, 620];
  count = MAX_CASCADES;

  constructor(private readonly renderer: WebGLRenderer, private readonly U: SharedUniforms) {
    this.scene.matrixWorldAutoUpdate = true;
    const make = (cloth: boolean) => new ShaderMaterial({
      name: cloth ? 'shadow-sway' : 'shadow', glslVersion: GLSL3, side: DoubleSide, defines: cloth ? { KINGDOM_CLOTH: 1 } : {},
      uniforms: U as unknown as ShaderMaterial['uniforms'],
      vertexShader: `${K_UNIFORMS}\n${K_COMMON}\n${K_WIND}\n${DEPTH_VERT}`,
      fragmentShader: 'layout(location = 0) out vec4 o; void main() { o = vec4(1.0); }',
      polygonOffset: true, polygonOffsetFactor: 1.6, polygonOffsetUnits: 2,
    });
    this.plain = make(false);
    this.swaying = make(true);
    for (let i = 0; i < MAX_CASCADES; i++) {
      this.cameras.push(new OrthographicCamera(-1, 1, 1, -1, 0, 1));
      this.lastCenter.push(new Vector3(1e9, 0, 0));
    }
  }

  setSize(size: number, count: number): void {
    this.targets.forEach((t) => { t.depthTexture?.dispose(); t.dispose(); });
    const reversed = this.renderer.capabilities.reversedDepthBuffer;
    this.count = count;
    this.splits = count >= 3 ? [26, 110, 620] : count === 2 ? [44, 420, 420] : [300, 300, 300];   // two maps must still reach the far towers
    this.targets = Array.from({ length: count }, (_, i) => {
      const t = new WebGLRenderTarget(size, size, { format: RedFormat, type: UnsignedByteType, minFilter: NearestFilter, magFilter: NearestFilter });
      const d = new DepthTexture(size, size, FloatType);
      d.format = DepthFormat; d.name = `key-shadow-${i}`;
      d.compareFunction = reversed ? GreaterEqualCompare : LessEqualCompare;
      d.minFilter = d.magFilter = LinearFilter;
      t.depthTexture = d;
      return t;
    });
    for (let i = 0; i < MAX_CASCADES; i++) {
      this.U.uShadowMap.value[i] = (this.targets[Math.min(i, count - 1)].depthTexture as Texture) ?? null;
      this.U.uShadowInfo.value[i].w = i < count ? 1 : 0;
    }
    this.U.uShadowTexel.value = 1 / size;
    this.dirty = true;
  }

  add(object: Object3D, options: { wind?: boolean } = {}): void {
    object.updateWorldMatrix(true, true);
    object.traverse((o) => {
      const mesh = o as Mesh;
      if (!mesh.isMesh || !mesh.visible) return;
      const mat = Array.isArray(mesh.material) ? mesh.material[0] : mesh.material;
      if (mat.transparent || mat.name === 'glow') return;
      const depth = (mat.userData.shadowMaterial as ShaderMaterial | undefined) ?? (options.wind || mat.name === 'cloth' ? this.swaying : this.plain);
      let proxy: Mesh;
      const inst = mesh as InstancedMesh;
      if (inst.isInstancedMesh) {
        const p = new InstancedMesh(inst.geometry, depth, 0);
        p.instanceMatrix = inst.instanceMatrix; p.count = inst.count; p.boundingSphere = inst.boundingSphere; proxy = p;
      } else proxy = new Mesh(mesh.geometry, depth);
      proxy.matrixAutoUpdate = false; proxy.matrixWorldAutoUpdate = false;
      proxy.matrixWorld.copy(mesh.matrixWorld);
      proxy.frustumCulled = mesh.frustumCulled;
      proxy.userData.source = mesh;
      this.scene.add(proxy);
    });
    this.dirty = true;
  }

  invalidate(): void { this.dirty = true; }

  private readonly tmp = { c: new Vector3(), f: new Vector3(), bias: new Matrix4(), m: new Matrix4(), right: new Vector3(), up: new Vector3() };

  update(camera: PerspectiveCamera, still: boolean): void {
    const { U, tmp } = this;
    const reversed = this.renderer.capabilities.reversedDepthBuffer;
    const dir = U.uKeyDir.value;
    if (this.lastDir.distanceToSquared(dir) > 1e-6) { this.dirty = true; this.lastDir.copy(dir); }
    camera.getWorldDirection(tmp.f);
    const tan = Math.tan((camera.fov * Math.PI) / 360), aspect = camera.aspect;
    const size = this.targets[0].width;
    const prevTarget = this.renderer.getRenderTarget();
    const prevAuto = this.renderer.autoClear;
    const prevClear = this.renderer.getClearColor(new Color()), prevAlpha = this.renderer.getClearAlpha();
    let rendered = false;
    for (let i = 0; i < this.count; i++) {
      const near = i === 0 ? 0.1 : this.splits[i - 1] * 0.8, far = this.splits[i];
      // bounding sphere of the frustum slice: constant size, so the shadow does not shimmer when turning
      const k = Math.sqrt(1 + aspect * aspect) * tan;
      const zc = Math.min(((far + near) * (1 + k * k)) / 2, far);
      const radius = Math.sqrt((far - zc) ** 2 + (far * k) ** 2);
      tmp.c.copy(camera.position).addScaledVector(tmp.f, zc);
      const cached = i > 0;
      const moved = this.lastCenter[i].distanceTo(tmp.c);
      const due = i === 0 ? true : moved > radius * (i === 1 ? 0.06 : 0.12) || (i === 1 && !still && this.frame % 3 === 0);
      if (!this.dirty && cached && !due) continue;
      this.lastCenter[i].copy(tmp.c);
      const pad = cached ? 1.14 : 1.02;
      const r = radius * pad;
      // light-space axes, snapped to whole texels
      tmp.right.crossVectors(Math.abs(dir.y) > 0.95 ? new Vector3(1, 0, 0) : new Vector3(0, 1, 0), dir).normalize();
      tmp.up.crossVectors(dir, tmp.right);
      const texel = (2 * r) / size;
      const x = tmp.c.dot(tmp.right), y = tmp.c.dot(tmp.up);
      tmp.c.addScaledVector(tmp.right, Math.round(x / texel) * texel - x).addScaledVector(tmp.up, Math.round(y / texel) * texel - y);
      const cam = this.cameras[i];
      const back = Math.max(r, 60) + 260;
      cam.left = -r; cam.right = r; cam.top = r; cam.bottom = -r; cam.near = 0; cam.far = back + r + 40;
      cam.position.copy(tmp.c).addScaledVector(dir, back);
      cam.up.copy(tmp.up); cam.lookAt(tmp.c); cam.updateMatrixWorld();
      cam.updateProjectionMatrix();
      this.renderer.autoClear = true;
      this.renderer.setClearColor(0xffffff, 1);
      this.renderer.setRenderTarget(this.targets[i]);
      this.renderer.render(this.scene, cam);
      rendered = true;
      // clip space to texture space; with a reversed depth buffer z is already 0..1
      if (reversed) tmp.bias.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 1, 0, 0, 0, 0, 1);
      else tmp.bias.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1);
      U.uShadowMat.value[i].multiplyMatrices(tmp.bias, tmp.m.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
      U.uShadowInfo.value[i].set(far, texel, (0.02 + texel * 0.9) / cam.far, 1);
    }
    this.dirty = false;
    this.frame++;
    this.renderer.setRenderTarget(prevTarget);
    this.renderer.autoClear = prevAuto;
    if (rendered) this.renderer.setClearColor(prevClear, prevAlpha);
  }
}
