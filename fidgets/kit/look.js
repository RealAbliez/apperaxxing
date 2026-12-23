// The one look shared by previews, films and the gallery.
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
export { THREE };

export function makeRenderer(canvas, opts = {}) {
  const r = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: !!opts.keep });
  r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = 1.0; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.setClearColor(0, 0);
  const pm = new THREE.PMREMGenerator(r); r.userEnv = pm.fromScene(new RoomEnvironment(), 0.05).texture; return r;
}

const loader = new GLTFLoader(); loader.setMeshoptDecoder(MeshoptDecoder);
export async function loadToy(buffer) { const g = await loader.parseAsync(buffer, ''); return g; }

// A ghost fingertip is solid at the pad and dissolves up the finger, so it never hides the toy.
function fade(g) { if (g.attributes.color) return; const p = g.attributes.position, c = new Float32Array(p.count * 4).fill(1); for (let i = 0; i < p.count; i++) { const u = Math.min(1, Math.max(0, (p.getZ(i) - 5) / 21)); c[i * 4 + 3] = (1 - u) ** 1.5; } g.setAttribute('color', new THREE.BufferAttribute(c, 4)); }

// Builds a scene round a baked toy: framed for its whole motion, lit, on a floor that only takes shadow.
export function stage(gltf, renderer, cam = {}, opts = {}) {
  const scene = new THREE.Scene(), root = gltf.scene; scene.environment = renderer.userEnv; scene.environmentIntensity = 0.62; scene.add(root);
  const fingers = [], bodies = [];
  root.traverse(o => { if (!o.isMesh) return; o.frustumCulled = false; const f = o.name.startsWith('finger') || o.parent?.name.startsWith('finger');
    if (f) { fingers.push(o); fade(o.geometry); o.material = new THREE.MeshPhysicalMaterial({ color: '#b9b4d6', vertexColors: true, transparent: true, opacity: .6, roughness: .55, depthWrite: true }); o.renderOrder = 5; o.castShadow = false; }
    else { bodies.push(o); o.castShadow = o.receiveShadow = true; } });
  const mixer = new THREE.AnimationMixer(root), clip = gltf.animations[0]; if (clip) mixer.clipAction(clip).play();
  const seconds = clip ? clip.duration : 1, box = new THREE.Box3(), all = new THREE.Box3(), at = t => { mixer.setTime(Math.min(Math.max(t, 0), seconds - 1e-4)); root.updateMatrixWorld(true); };
  // Morphs don't move an object's box, so widen it by each target's own bounds.
  const grow = (o, b) => { box.copy(o.geometry.boundingBox || (o.geometry.computeBoundingBox(), o.geometry.boundingBox)).applyMatrix4(o.matrixWorld); b.union(box); };
  let floor = Infinity; for (let i = 0; i <= 16; i++) { at(seconds * i / 16); for (const o of bodies) grow(o, all); } floor = all.min.y;
  const c = all.getCenter(new THREE.Vector3()), size = all.getSize(new THREE.Vector3()), rad = size.length() / 2, az = (cam.az ?? 35) * Math.PI / 180, el = (cam.el ?? 28) * Math.PI / 180, fov = 24;
  const camera = new THREE.PerspectiveCamera(fov, 1, rad * .05, rad * 40), dist = rad / Math.sin(fov * Math.PI / 360) * .92 / (cam.zoom ?? 1);
  // az is degrees round from the CAD's front (-Y), as in the CAD's own views; the glb is Y up.
  camera.position.set(c.x + dist * Math.cos(el) * Math.sin(az), c.y + dist * Math.sin(el), c.z + dist * Math.cos(el) * Math.cos(az)); camera.lookAt(c);
  const key = new THREE.DirectionalLight('#fff4e6', 2.3); key.position.set(c.x - rad * 1.6, c.y + rad * 3.2, c.z + rad * 1.7); key.target.position.copy(c); key.castShadow = true; key.shadow.mapSize.set(opts.shadow || 1024, opts.shadow || 1024); key.shadow.radius = 7; key.shadow.blurSamples = 16; key.shadow.bias = -.0002; key.shadow.normalBias = rad * .004;
  const s = key.shadow.camera; s.left = s.bottom = -rad * 1.5; s.right = s.top = rad * 1.5; s.near = rad * .5; s.far = rad * 8; scene.add(key, key.target);
  const rim = new THREE.DirectionalLight('#cfe0ff', .9); rim.position.set(c.x + rad * 2, c.y + rad * 1.2, c.z - rad * 2.4); rim.target.position.copy(c); scene.add(rim, rim.target);
  const ground = new THREE.Mesh(new THREE.CircleGeometry(rad * 5, 48), new THREE.ShadowMaterial({ opacity: .2, color: '#1a1430' })); ground.rotation.x = -Math.PI / 2; ground.position.set(c.x, floor - rad * .002, c.z); ground.receiveShadow = true; if (cam.floor !== false) scene.add(ground);
  return { scene, camera, at, seconds, center: c, radius: rad, dist, fingers, bodies, mixer, root, showFingers: v => fingers.forEach(f => f.visible = v) };
}
