/* ==========================================================================
   ROYAL CHRISTMAS WORLD 2026 · Câmara dos Tesouros 3D (área Lucky Blocks)
   Módulo ES carregado só quando a pessoa clica em “Ver em 3D”.
   Modelo: assets/royal-world/models/lucky_block.glb (blender/scripts/lucky_block.py).
   A linha do tempo do Blender tem dois trechos, recortados aqui:
     quadros 1–120  → “parado” (loop)      quadros 121–240 → “abrir” (uma vez)
   A abertura é uma DEMONSTRAÇÃO: não sorteia, não abre bloco e não muda chances.
   ========================================================================== */
import * as THREE from 'three';
import { GLTFLoader } from '../vendor/three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from '../vendor/three/addons/controls/OrbitControls.js';
import { MeshoptDecoder } from '../vendor/three/addons/libs/meshopt_decoder.module.js';

const MODEL = '/assets/royal-world/models/lucky_block.glb?v=2026.12.20';
const FPS = 24;
const HOME = { pos: new THREE.Vector3(2.2, 3.0, 6.0), target: new THREE.Vector3(0, 1.35, -0.4) };

export async function mountLucky(host, opts = {}) {
  const reduced = opts.reduced ?? (matchMedia('(prefers-reduced-motion: reduce)').matches || document.documentElement.classList.contains('rw-reduce'));
  const alta = opts.quality === 'alta';
  const light = opts.quality === 'economico' || (!alta && matchMedia('(max-width: 720px)').matches);
  const renderer = new THREE.WebGLRenderer({ antialias: !light, alpha: false, powerPreference: light ? 'low-power' : 'default' });
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, light ? 1 : alta ? 2 : 1.5));
  renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
  const canvas = renderer.domElement; canvas.className = 'rw-lucky3d__canvas';
  canvas.setAttribute('role', 'img'); canvas.setAttribute('aria-label', 'Câmara dos Tesouros em 3D: a Lucky Block dourada sobre um pedestal, cercada de moedas e baús');
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#1a120b'); scene.fog = new THREE.Fog('#1a120b', 9, 18);
  const camera = new THREE.PerspectiveCamera(38, 16 / 9, 0.1, 60); camera.position.copy(HOME.pos);
  scene.add(new THREE.HemisphereLight('#ffe9c4', '#2a1d12', 1.3));
  const sun = new THREE.DirectionalLight('#ffe2b0', 2.0); sun.position.set(-3, 7, 5); scene.add(sun);
  const glow = new THREE.PointLight('#ffc46a', 18, 7, 2); glow.position.set(0, 2.6, 1.2); scene.add(glow);
  try { // ambiente leve para o ouro refletir
    const env = new THREE.Scene(); const geo = new THREE.SphereGeometry(10, 24, 12); const cols = [];
    const p = geo.attributes.position; const top = new THREE.Color('#fff1d6'), bot = new THREE.Color('#3a2410');
    for (let i = 0; i < p.count; i++) { const t = THREE.MathUtils.clamp(p.getY(i) / 20 + 0.5, 0, 1); const c = bot.clone().lerp(top, t); cols.push(c.r, c.g, c.b); }
    geo.setAttribute('color', new THREE.Float32BufferAttribute(cols, 3));
    env.add(new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ side: THREE.BackSide, vertexColors: true })));
    const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(env, 0.04).texture; scene.environmentIntensity = 0.6; pm.dispose(); geo.dispose();
  } catch { /* só as luzes */ }
  const controls = new OrbitControls(camera, canvas);
  controls.target.copy(HOME.target); controls.enablePan = false; controls.enableDamping = !reduced;
  controls.minDistance = 4; controls.maxDistance = 9; controls.minPolarAngle = 0.6; controls.maxPolarAngle = 1.42;
  controls.minAzimuthAngle = -0.95; controls.maxAzimuthAngle = 0.95; controls.update();

  let disposed = false;
  const onLost = (e) => { e.preventDefault(); if (!disposed) opts.onError?.(new Error('contexto perdido')); };
  canvas.addEventListener('webglcontextlost', onLost);
  const gltf = await new Promise((resolve, reject) => {
    const t = setTimeout(() => reject(new Error('tempo esgotado')), 20000);
    new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).load(MODEL, (g) => { clearTimeout(t); resolve(g); }, undefined, (err) => { clearTimeout(t); reject(err); });
  }).catch((err) => { renderer.dispose(); throw err; });
  if (disposed) return null;
  scene.add(gltf.scene);
  host.querySelector('.rw-lucky3d__poster')?.setAttribute('hidden', '');
  host.append(canvas);

  // ---------------------------------------------------------- animações
  const mixer = new THREE.AnimationMixer(gltf.scene);
  const parado = [], abrir = [];
  for (const clip of gltf.animations) {
    const p = THREE.AnimationUtils.subclip(clip, `${clip.name}·parado`, 0, 119, FPS);
    const a = THREE.AnimationUtils.subclip(clip, `${clip.name}·abrir`, 120, 239, FPS);
    const ap = mixer.clipAction(p); ap.setLoop(THREE.LoopRepeat, Infinity); parado.push(ap);
    const aa = mixer.clipAction(a); aa.setLoop(THREE.LoopOnce, 1); aa.clampWhenFinished = false; abrir.push(aa);
  }
  const startIdle = () => { abrir.forEach((a) => a.stop()); parado.forEach((a) => { a.reset(); if (!reduced) a.play(); }); mixer.setTime(0); };
  startIdle();
  let busy = false, pending = 0;
  mixer.addEventListener('finished', (e) => {
    if (!abrir.includes(e.action)) return;
    pending -= 1;
    if (pending <= 0 && busy) { busy = false; startIdle(); opts.onOpenEnd?.(); }
  });

  // --------------------------------------------------------- renderização
  function resize() {
    const w = host.clientWidth || 640, h = host.clientHeight || 360;
    renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
  }
  resize(); const ro = new ResizeObserver(resize); ro.observe(host);
  let visible = true, raf = 0; const clock = new THREE.Clock();
  const io = new IntersectionObserver(([e]) => { visible = e.isIntersecting; if (visible) loop(); }, { threshold: 0.05 }); io.observe(host);
  function frame() {
    raf = 0; if (disposed || !visible || document.hidden) return;
    const dt = Math.min(clock.getDelta(), 0.1); mixer.update(dt); controls.update(); renderer.render(scene, camera);
    if (!reduced || busy) loop(); else raf = 0;
  }
  function loop() { if (!raf && !disposed) raf = requestAnimationFrame(frame); }
  controls.addEventListener('change', loop); document.addEventListener('visibilitychange', loop);
  loop();

  return {
    abrir() {
      if (busy) return false;
      busy = true; pending = abrir.length;
      parado.forEach((a) => a.stop()); abrir.forEach((a) => { a.reset(); a.play(); });
      clock.getDelta(); loop(); return true;
    },
    reset() { camera.position.copy(HOME.pos); controls.target.copy(HOME.target); controls.update(); loop(); },
    info: () => ({ clipes: gltf.animations.length, calls: renderer.info.render.calls, triangles: renderer.info.render.triangles, abrindo: busy }),
    dispose() {
      disposed = true; cancelAnimationFrame(raf); ro.disconnect(); io.disconnect(); controls.dispose(); mixer.stopAllAction();
      document.removeEventListener('visibilitychange', loop); canvas.removeEventListener('webglcontextlost', onLost);
      scene.traverse((o) => { if (o.isMesh) { o.geometry.dispose(); [].concat(o.material).forEach((m) => { Object.values(m).forEach((v) => v?.isTexture && v.dispose()); m.dispose(); }); } });
      renderer.dispose(); renderer.forceContextLoss?.(); canvas.remove(); host.querySelector('.rw-lucky3d__poster')?.removeAttribute('hidden');
    },
  };
}
