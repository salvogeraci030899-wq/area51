// Cache offline: dopo la prima apertura motore 3D, modelli e pagina restano sul telefono.
const CACHE = 'area51-v96';
const TH = 'https://cdn.jsdelivr.net/npm/three@0.160.0/';
const CORE = ['./', './index.html', './manifest.webmanifest', './icon.png',
  './assets/idle.glb', './assets/ufo.glb', './assets/ddj.glb',
  './assets/linearray.glb', './assets/stage.glb', './assets/rock.glb', './assets/beam.glb', './assets/wash.glb', './assets/dances.glb', './assets/sky.jpg', './assets/mj.glb',
  // Arena 51 (Battaglia): pagina del gioco, alieni, armi e i due moduli 3D che usa solo lui
  './arena.html', './assets/alien.glb', './assets/weapons/shotgun.glb', './assets/weapons/doppietta.glb', './assets/weapons/plasma.glb', './assets/weapons/razzi.glb',
  // motore 3D (three.js e i suoi moduli) già alla prima apertura: rave e gioco partono anche senza rete
  TH + 'build/three.module.js', ...['loaders/GLTFLoader.js', 'objects/Lensflare.js', 'objects/Reflector.js', 'postprocessing/AfterimagePass.js', 'postprocessing/EffectComposer.js', 'postprocessing/MaskPass.js', 'postprocessing/OutputPass.js', 'postprocessing/Pass.js', 'postprocessing/RenderPass.js', 'postprocessing/SMAAPass.js', 'postprocessing/ShaderPass.js', 'postprocessing/UnrealBloomPass.js', 'shaders/AfterimageShader.js', 'shaders/CopyShader.js', 'shaders/LuminosityHighPassShader.js', 'shaders/OutputShader.js', 'shaders/SMAAShader.js', 'utils/BufferGeometryUtils.js', 'utils/SkeletonUtils.js'].map(f => TH + 'examples/jsm/' + f)];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => Promise.allSettled(CORE.map(u => c.add(u)))).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});

// Cache-first per modelli, librerie e font; rete-prima per la pagina, così gli aggiornamenti arrivano.
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const isPage = req.mode === 'navigate' || url.pathname.endsWith('/index.html');
  if (isPage) {
    e.respondWith(fetch(req).then(r => { const cp = r.clone(); caches.open(CACHE).then(c => c.put(req, cp)); return r; })
      .catch(() => caches.match(req, { ignoreSearch: true }).then(r => r || caches.match('./index.html'))));
    return;
  }
  e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(r => {
    if (r.ok || r.type === 'opaque') { const cp = r.clone(); caches.open(CACHE).then(c => c.put(req, cp)); }
    return r;
  })));
});
