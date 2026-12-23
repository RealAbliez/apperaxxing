/** Cascaded key-light shadows. Distant cascades are cached and only redrawn when the camera has moved far enough. */
import {
  Box3, Color, DepthFormat, DepthTexture, DoubleSide, FloatType, GLSL3, GreaterEqualCompare, InstancedMesh, LessEqualCompare, LinearFilter,
  Matrix4, Mesh, NearestFilter, OrthographicCamera, PerspectiveCamera, RedFormat, Scene, ShaderMaterial, UnsignedByteType,
  Vector3, Vector4, WebGLRenderTarget, type Object3D, type Texture, type WebGLRenderer,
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

/**
 * A lane of evening sun through the courtyard. The west wall is too high for the low sun, so casters west of uLane.z drop out of the
 * shadow maps inside one lane across the sun's direction, as if tall windows stood there. Nothing visible changes. The edge is torn and two thin bars stay.
 * uLane: middle and half width across the sun (metres), east limit of the casters, lowest height. uLaneAxis: across and up, seen from the sun.
 */
const LANE = /* glsl */ `
uniform mat4 uLaneInv; uniform vec4 uLane; uniform vec3 uLaneSide, uLaneUp; uniform float uLaneTexel;
float laneHash(float i) { return fract(sin(i * 12.9898) * 43758.5453); }
float laneNoise(float x) { float i = floor(x), f = x - i; f *= f * (3.0 - 2.0 * f); return mix(laneHash(i), laneHash(i + 1.0), f) - 0.5; }
bool sunLane() {
  if (uLane.y <= 0.0) return false;
  vec3 p = (uLaneInv * vec4(gl_FragCoord.xy * uLaneTexel, gl_FragCoord.z, 1.0)).xyz;
  if (p.x > uLane.z || p.y < uLane.w) return false;
  float u = dot(p, uLaneSide) - uLane.x, v = dot(p, uLaneUp), s = sign(u);
  float torn = laneNoise(v * 0.55 + s * 17.0) * 1.5 + laneNoise(v * 2.1 + s * 5.0) * 0.55, bow = laneNoise(v * 0.8 + 3.0) * 0.25;
  if (abs(u) > uLane.y + torn) return false;
  return abs(abs(u + bow) - uLane.y * 0.36) > 0.24;
}`;
const withLane = (fragment: string): string => fragment.replace('void main() {', `${LANE}\nvoid main() {\n  if (sunLane()) discard;`);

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
  private readonly plainLane: ShaderMaterial;
  private readonly lane = { uLaneInv: { value: new Matrix4() }, uLane: { value: new Vector4() }, uLaneSide: { value: new Vector3(1, 0, 0) }, uLaneUp: { value: new Vector3(0, 1, 0) }, uLaneTexel: { value: 1 / 2048 } };
  /** View distance where each cascade ends, in metres. */
  private splits = [26, 110, 620];
  count = MAX_CASCADES;

  constructor(private readonly renderer: WebGLRenderer, private readonly U: SharedUniforms) {
    this.scene.matrixWorldAutoUpdate = true;
    const make = (cloth: boolean, lane = cloth) => new ShaderMaterial({
      name: cloth ? 'shadow-sway' : 'shadow', glslVersion: GLSL3, side: DoubleSide, defines: cloth ? { KINGDOM_CLOTH: 1 } : {},
      uniforms: (lane ? { ...U, ...this.lane } : U) as unknown as ShaderMaterial['uniforms'],
      vertexShader: `${K_UNIFORMS}\n${K_COMMON}\n${K_WIND}\n${DEPTH_VERT}`,
      fragmentShader: lane ? withLane('layout(location = 0) out vec4 o;\nvoid main() { o = vec4(1.0); }') : 'layout(location = 0) out vec4 o; void main() { o = vec4(1.0); }',
      polygonOffset: true, polygonOffsetFactor: 1.6, polygonOffsetUnits: 2,
    });
    this.plain = make(false);
    this.swaying = make(true); this.plainLane = make(false, true);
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

  /** Opens the lane. middle, half: metres across the sun; east: casters east of this x keep their shadow. */
  setLane(middle: number, half: number, east: number, lowest: number): void {
    const l = this.lane, sun = this.U.uSunDir.value;
    l.uLaneSide.value.set(-sun.z, 0, sun.x).normalize(); if (l.uLaneSide.value.z < 0) l.uLaneSide.value.negate();
    l.uLaneUp.value.crossVectors(sun, l.uLaneSide.value).normalize(); if (l.uLaneUp.value.y < 0) l.uLaneUp.value.negate();
    l.uLane.value.set(middle, half, east, lowest); this.dirty = true;
  }

  add(object: Object3D, options: { wind?: boolean } = {}): void {
    object.updateWorldMatrix(true, true);
    object.traverse((o) => {
      const mesh = o as Mesh;
      if (!mesh.isMesh || !mesh.visible) return;
      const mat = Array.isArray(mesh.material) ? mesh.material[0] : mesh.material;
      if (mat.transparent || mat.name === 'glow') return;
      const inst = mesh as InstancedMesh, own = mat.userData.shadowMaterial as ShaderMaterial | undefined;
      if (own && !own.uniforms.uLane) { Object.assign(own.uniforms, this.lane); own.fragmentShader = withLane(own.fragmentShader); own.needsUpdate = true; }
      let west = inst.isInstancedMesh === true;
      if (!west) { if (!mesh.geometry.boundingBox) mesh.geometry.computeBoundingBox(); const b = new Box3().copy(mesh.geometry.boundingBox!).applyMatrix4(mesh.matrixWorld); west = b.min.x < -24 && b.max.x > -80 && b.max.y > 300; }
      const depth = own ?? (options.wind || mat.name === 'cloth' ? this.swaying : west ? this.plainLane : this.plain);
      let proxy: Mesh;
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
      if (reversed && !cam.reversedDepth) (cam as unknown as { _reversedDepth: boolean })._reversedDepth = true;   // the renderer would do this at the first draw, too late for the matrices below
      cam.updateProjectionMatrix();
      // clip space to texture space; with a reversed depth buffer z is already 0..1
      if (reversed) tmp.bias.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 1, 0, 0, 0, 0, 1);
      else tmp.bias.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1);
      U.uShadowMat.value[i].multiplyMatrices(tmp.bias, tmp.m.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
      this.lane.uLaneInv.value.copy(U.uShadowMat.value[i]).invert(); this.lane.uLaneTexel.value = 1 / size;
      this.renderer.autoClear = true;
      this.renderer.setClearColor(0xffffff, 1);
      this.renderer.setRenderTarget(this.targets[i]);
      this.renderer.render(this.scene, cam);
      rendered = true;
      U.uShadowInfo.value[i].set(far, texel, (0.02 + texel * 0.9) / cam.far, 1);
    }
    this.dirty = false;
    this.frame++;
    this.renderer.setRenderTarget(prevTarget);
    this.renderer.autoClear = prevAuto;
    if (rendered) this.renderer.setClearColor(prevClear, prevAlpha);
  }
}
