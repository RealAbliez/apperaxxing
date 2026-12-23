/** One fullscreen step of the frame. */
import { BufferAttribute, BufferGeometry, GLSL3, Mesh, NoBlending, OrthographicCamera, Scene, ShaderMaterial, type WebGLRenderer, type WebGLRenderTarget } from 'three';

const QUAD_VERT = 'out vec2 vUv; void main() { vUv = position.xy * 0.5 + 0.5; gl_Position = vec4(position.xy, 0.0, 1.0); }';

export class Pass {
  readonly material: ShaderMaterial;
  private readonly scene = new Scene();
  private static readonly camera = new OrthographicCamera(-1, 1, 1, -1, 0, 1);
  constructor(name: string, fragment: string, uniforms: Record<string, { value: unknown }>, defines: Record<string, string | number> = {}) {
    this.material = new ShaderMaterial({
      name, glslVersion: GLSL3, uniforms: uniforms as ShaderMaterial['uniforms'], defines, vertexShader: QUAD_VERT,
      fragmentShader: `in vec2 vUv; layout(location = 0) out vec4 outColor;\n${fragment}`, depthTest: false, depthWrite: false, blending: NoBlending,
    });
    const g = new BufferGeometry();
    g.setAttribute('position', new BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
    const m = new Mesh(g, this.material);
    m.frustumCulled = false;
    this.scene.add(m);
  }
  render(r: WebGLRenderer, target: WebGLRenderTarget | null): void { r.setRenderTarget(target); r.render(this.scene, Pass.camera); }
}

/** View-space position from the depth buffer. */
export const DEPTH_FUNCS = /* glsl */ `
uniform highp sampler2D tDepth; uniform mat4 uInvProj; uniform vec2 uTexel;
vec3 viewPos(vec2 uv) {
  float d = texture(tDepth, uv).r;
  #ifdef USE_REVERSED_DEPTH_BUFFER
    float z = d;
  #else
    float z = d * 2.0 - 1.0;
  #endif
  vec4 p = uInvProj * vec4(uv * 2.0 - 1.0, z, 1.0); return p.xyz / p.w;
}`;
