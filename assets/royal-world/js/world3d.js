/* ==========================================================================
   ROYAL CHRISTMAS WORLD 2026 · Vila 3D (Fase C)
   Módulo ES carregado sob demanda quando a pessoa ativa “Vila 3D”.
   Modelo: assets/royal-world/models/vila_royal_v3.glb (vila v3 em blocos, detalhada,
   texturizada e animada, feita no Blender por blender/scripts/vila_royal_v3.py). WebGL é aprimoramento progressivo: qualquer
   falha volta para o mapa 2D, que continua sendo a navegação acessível.
   ========================================================================== */
import * as THREE from 'three';
import { GLTFLoader } from '../vendor/three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from '../vendor/three/addons/controls/OrbitControls.js';
import { MeshoptDecoder } from '../vendor/three/addons/libs/meshopt_decoder.module.js';

const MODEL = '/assets/royal-world/models/vila_royal_v3.glb?v=2026.12.12';
const HOME = { pos: new THREE.Vector3(0, 17.5, 25), target: new THREE.Vector3(0, 1.0, 0.8) };

export function webglAvailable() {
  try {
    const c = document.createElement('canvas');
    return !!(window.WebGL2RenderingContext && c.getContext('webgl2')) || !!c.getContext('webgl');
  } catch { return false; }
}

/**
 * Monta a vila em `host`. Devolve { dispose, reset, rotate, zoom, select }.
 * opts: onSelect(area), onProgress(fração|null), onLost(), quality: 'auto'|'economico'|'alta', reduced
 */
export async function mountWorld(host, opts = {}) {
  const reduced = !!opts.reduced;
  const alta = opts.quality === 'alta';
  const light = opts.quality === 'economico' || (!alta && matchMedia('(max-width: 720px)').matches);
  const renderer = new THREE.WebGLRenderer({ antialias: !light, alpha: false, powerPreference: light ? 'low-power' : 'default' });
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, light ? 1 : alta ? 2 : 1.5));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.98;
  const canvas = renderer.domElement;
  canvas.className = 'rw-3d__canvas'; canvas.setAttribute('aria-hidden', 'true'); // a navegação acessível fica na lista e no painel
  host.append(canvas);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#1B2A4A');
  scene.fog = new THREE.Fog('#1B2A4A', 32, 66);
  const camera = new THREE.PerspectiveCamera(42, 1, 0.5, 120);
  camera.position.copy(HOME.pos);

  scene.add(new THREE.HemisphereLight('#dfe8ff', '#4a5a74', 1.6));
  const moon = new THREE.DirectionalLight('#ffffff', 2.0); moon.position.set(-10, 18, 8); scene.add(moon);
  const warm = new THREE.PointLight('#ffc870', 30, 14, 2); warm.position.set(0, 3, 1.5); scene.add(warm);
  // Neve estendida até a neblina, para a vila não terminar numa borda seca
  const far = new THREE.Mesh(new THREE.CircleGeometry(90, 48), new THREE.MeshLambertMaterial({ color: '#e6edf4' }));
  far.rotation.x = -Math.PI / 2; far.position.y = -0.02; scene.add(far);

  const controls = new OrbitControls(camera, canvas);
  controls.target.copy(HOME.target);
  controls.enableDamping = !reduced; controls.dampingFactor = 0.08;
  controls.enablePan = false;
  controls.minDistance = 11; controls.maxDistance = 38;
  controls.minPolarAngle = 0.45; controls.maxPolarAngle = 1.22;
  controls.minAzimuthAngle = -1.1; controls.maxAzimuthAngle = 1.1;
  controls.update();

  // Neve leve (desligada no modo econômico e com movimento reduzido)
  let snow = null;
  if (!light && !reduced) {
    const n = 420, pos = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { pos[i * 3] = (Math.random() - 0.5) * 40; pos[i * 3 + 1] = Math.random() * 18; pos[i * 3 + 2] = (Math.random() - 0.5) * 34; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    snow = new THREE.Points(g, new THREE.PointsMaterial({ color: '#ffffff', size: 0.09, transparent: true, opacity: 0.75, depthWrite: false }));
    scene.add(snow);
  }

  // Marcador da construção selecionada
  const marker = new THREE.Mesh(new THREE.TorusGeometry(2.4, 0.13, 8, 56), new THREE.MeshBasicMaterial({ color: '#f0c96b', transparent: true, opacity: 0.95, fog: false }));
  marker.rotation.x = -Math.PI / 2; marker.visible = false; scene.add(marker);

  const pickables = []; const byArea = new Map();
  let disposed = false, needsRender = true, raf = 0, last = 0;

  // ---------------------------------------------------------------- modelo
  const gltf = await new Promise((resolve, reject) => {
    const t = setTimeout(() => reject(new Error('timeout')), 20000);
    new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).load(MODEL, (g) => { clearTimeout(t); resolve(g); },
      (e) => opts.onProgress?.(e.lengthComputable && e.total ? e.loaded / e.total : null),
      (err) => { clearTimeout(t); reject(err); });
  }).catch((err) => { cleanup(); throw err; });
  if (disposed) return null;
  const root = gltf.scene; scene.add(root);
  // Animações feitas no Blender (estrela, trenó, fumaça, Lucky Block, luzes…). Com
  // movimento reduzido a vila fica parada na pose inicial.
  const mixer = gltf.animations.length && !reduced ? new THREE.AnimationMixer(root) : null;
  if (mixer) gltf.animations.forEach((clip) => mixer.clipAction(clip).setLoop(THREE.LoopRepeat, Infinity).play());
  const minFrame = light ? 1000 / 30 : 0; // no modo leve, até 30 quadros por segundo
  // Ambiente leve (céu noturno + brilho quente) para o ouro e o bronze refletirem algo.
  try {
    const env = new THREE.Scene(); const geo = new THREE.SphereGeometry(10, 24, 12); const cols = [];
    const pos = geo.attributes.position; const top = new THREE.Color('#fff1d6'), bot = new THREE.Color('#1b2a4a');
    for (let i = 0; i < pos.count; i++) { const t = THREE.MathUtils.clamp(pos.getY(i) / 10 * 0.5 + 0.5, 0, 1); const c = bot.clone().lerp(top, t * t); cols.push(c.r, c.g, c.b); }
    geo.setAttribute('color', new THREE.Float32BufferAttribute(cols, 3));
    env.add(new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ side: THREE.BackSide, vertexColors: true })));
    const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(env, 0.04).texture; scene.environmentIntensity = 0.4; pm.dispose(); geo.dispose();
  } catch { /* sem ambiente, só luzes */ }
  const aniso = Math.min(4, renderer.capabilities.getMaxAnisotropy?.() || 1);
  root.traverse((o) => {
    if (o.isMesh && o.material?.map && !light) { o.material.map.anisotropy = aniso; }
    if (o.name === 'rw_arvore_central') o.userData.rw_area = 'arvore'; // a árvore leva à árvore comunitária
    if (o.userData?.rw_area) { byArea.set(o.userData.rw_area, o); o.traverse((c) => { if (c.isMesh) { c.userData.rwOwner = o; pickables.push(c); } }); }
  });

  // ---------------------------------------------------------------- render
  function resize() {
    const w = host.clientWidth || 640, h = host.clientHeight || 400;
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.fov = camera.aspect < 1 ? 62 : 42; camera.updateProjectionMatrix(); needsRender = true;
  }
  const ro = new ResizeObserver(resize); ro.observe(host); resize();
  controls.addEventListener('change', () => { needsRender = true; });

  function frame(t) {
    raf = requestAnimationFrame(frame);
    if (document.hidden) return;
    if (minFrame && t - last < minFrame) return;
    const dt = Math.min(0.05, (t - last) / 1000 || 0); last = t;
    let moving = controls.update();
    if (mixer) { mixer.update(dt); moving = true; }
    if (snow) {
      const p = snow.geometry.attributes.position;
      for (let i = 0; i < p.count; i++) { let y = p.getY(i) - dt * 1.2; if (y < 0) y = 18; p.setY(i, y); }
      p.needsUpdate = true; moving = true;
    }
    if (marker.visible && !reduced) { marker.material.opacity = 0.65 + Math.sin(t / 300) * 0.25; moving = true; }
    if (moving || needsRender) { renderer.render(scene, camera); needsRender = false; }
  }
  raf = requestAnimationFrame(frame);

  // --------------------------------------------------------------- seleção
  const ray = new THREE.Raycaster(); const ndc = new THREE.Vector2(); let down = null;
  function pick(ev) {
    const r = canvas.getBoundingClientRect();
    ndc.set(((ev.clientX - r.left) / r.width) * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ndc, camera);
    const hit = ray.intersectObjects(pickables, false)[0];
    return hit ? hit.object.userData.rwOwner : null;
  }
  const onDown = (e) => { down = { x: e.clientX, y: e.clientY }; };
  const onUp = (e) => {
    if (!down || Math.hypot(e.clientX - down.x, e.clientY - down.y) > 6) { down = null; return; } // foi um arraste
    down = null; const o = pick(e); if (o) { select(o.userData.rw_area); opts.onSelect?.(o.userData.rw_area); }
  };
  const onMove = (e) => { if (e.pointerType === 'mouse') canvas.style.cursor = pick(e) ? 'pointer' : 'grab'; };
  canvas.addEventListener('pointerdown', onDown); canvas.addEventListener('pointerup', onUp); canvas.addEventListener('pointermove', onMove);

  function select(area) {
    const o = byArea.get(area); if (!o) { marker.visible = false; needsRender = true; return; }
    const box = new THREE.Box3().setFromObject(o); const c = box.getCenter(new THREE.Vector3()); const size = box.getSize(new THREE.Vector3());
    marker.position.set(c.x, 0.08, c.z); marker.scale.setScalar(Math.max(size.x, size.z) / 4.2 + 0.4); marker.visible = true; needsRender = true;
  }

  // ------------------------------------------------------- perda de contexto
  const onLost = (e) => { e.preventDefault(); if (disposed) return; cancelAnimationFrame(raf); opts.onLost?.(); };
  canvas.addEventListener('webglcontextlost', onLost);

  function reset() {
    camera.position.copy(HOME.pos); controls.target.copy(HOME.target); controls.update(); needsRender = true;
  }
  function rotate(step) {
    const off = camera.position.clone().sub(controls.target); const s = new THREE.Spherical().setFromVector3(off);
    s.theta = THREE.MathUtils.clamp(s.theta + step, controls.minAzimuthAngle, controls.maxAzimuthAngle);
    camera.position.copy(controls.target).add(new THREE.Vector3().setFromSpherical(s)); controls.update(); needsRender = true;
  }
  function zoom(f) {
    const off = camera.position.clone().sub(controls.target);
    off.setLength(THREE.MathUtils.clamp(off.length() * f, controls.minDistance, controls.maxDistance));
    camera.position.copy(controls.target).add(off); controls.update(); needsRender = true;
  }

  function cleanup() {
    disposed = true; cancelAnimationFrame(raf);
    try { mixer?.stopAllAction(); } catch { /* ainda não carregado */ }
    try { ro?.disconnect(); } catch { /* */ }
    controls.dispose();
    scene.traverse((o) => {
      o.geometry?.dispose();
      const mats = Array.isArray(o.material) ? o.material : (o.material ? [o.material] : []);
      mats.forEach((m) => { Object.values(m).forEach((v) => { if (v && v.isTexture) v.dispose(); }); m.dispose(); });
    });
    // o descarte intencional não deve ser tratado como perda de contexto
    canvas.removeEventListener('webglcontextlost', onLost);
    renderer.dispose(); renderer.forceContextLoss(); canvas.remove();
  }
  return {
    dispose: cleanup, reset, rotate, zoom, select,
    // posição na tela de uma construção (usada nos testes automatizados)
    screenOf: (area) => {
      const o = byArea.get(area); if (!o) return null;
      const c = new THREE.Box3().setFromObject(o).getCenter(new THREE.Vector3()).project(camera);
      const r = canvas.getBoundingClientRect();
      return { x: r.left + (c.x + 1) / 2 * r.width, y: r.top + (1 - c.y) / 2 * r.height };
    },
    info: () => ({ animacoes: mixer ? mixer._actions.length : 0, calls: renderer.info.render.calls, triangles: renderer.info.render.triangles, geometries: renderer.info.memory.geometries, textures: renderer.info.memory.textures, areas: [...byArea.keys()] }),
  };
}
