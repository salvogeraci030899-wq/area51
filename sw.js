// Cache offline in due parti:
// - PAGE (cambia a ogni versione): solo le pagine, piccole, così l'aggiornamento è immediato anche con poca rete;
// - STATIC (resta tra un aggiornamento e l'altro): modelli, immagini e motore 3D. Non si riscarica a ogni versione:
//   cambia nome solo quando cambiano davvero i file dentro.
// I file pesanti si salvano mentre l'app li usa, e quelli che mancano (es. il gioco) si scaricano piano piano
// dopo l'avvio, quando la pagina lo chiede: l'avvio non deve mai aspettare il download completo.
const PAGE = 'area51-v98';
const STATIC = 'a51-static-1';
const TH = 'https://cdn.jsdelivr.net/npm/three@0.160.0/';
const PAGES = ['./', './index.html', './arena.html', './manifest.webmanifest', './icon.png'];
const ASSETS = [
  TH + 'build/three.module.js', ...['loaders/GLTFLoader.js', 'objects/Lensflare.js', 'objects/Reflector.js', 'postprocessing/AfterimagePass.js', 'postprocessing/EffectComposer.js', 'postprocessing/MaskPass.js', 'postprocessing/OutputPass.js', 'postprocessing/Pass.js', 'postprocessing/RenderPass.js', 'postprocessing/SMAAPass.js', 'postprocessing/ShaderPass.js', 'postprocessing/UnrealBloomPass.js', 'shaders/AfterimageShader.js', 'shaders/CopyShader.js', 'shaders/LuminosityHighPassShader.js', 'shaders/OutputShader.js', 'shaders/SMAAShader.js', 'utils/BufferGeometryUtils.js', 'utils/SkeletonUtils.js'].map(f => TH + 'examples/jsm/' + f),
  './assets/idle.glb', './assets/ufo.glb', './assets/ddj.glb', './assets/linearray.glb', './assets/stage.glb', './assets/rock.glb', './assets/beam.glb', './assets/wash.glb', './assets/dances.glb', './assets/sky.jpg', './assets/mj.glb',
  './assets/alien.glb', './assets/weapons/shotgun.glb', './assets/weapons/doppietta.glb', './assets/weapons/plasma.glb', './assets/weapons/razzi.glb'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(PAGE).then(c => Promise.allSettled(PAGES.map(u => c.add(u)))).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== PAGE && k !== STATIC).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});

// la pagina, a app avviata, chiede di completare la scorta offline: un file alla volta, solo quelli che mancano
let warming = false;
self.addEventListener('message', e => {
  if (!e.data || e.data.a51 !== 'warm' || warming) return;
  warming = true;
  e.waitUntil((async () => {
    const c = await caches.open(STATIC);
    for (const u of ASSETS) {
      try { if (!(await caches.match(u))) { const r = await fetch(u); if (r.ok) await c.put(u, r); } } catch (err) { }
    }
    warming = false;
  })());
});

// pagine: rete prima (così gli aggiornamenti arrivano), con un limite di attesa; il resto: cache prima
self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin === location.origin && url.pathname.endsWith('/sw.js')) return;
  const isPage = req.mode === 'navigate' || /\/(index|arena)\.html$/.test(url.pathname);
  if (isPage) {
    const cached = () => caches.match(req, { ignoreSearch: true }).then(r => r || (/arena\.html$/.test(url.pathname) ? caches.match('./arena.html') : caches.match('./index.html')));
    e.respondWith(new Promise(res => {
      let done = false;
      // rete lenta: dopo 6 secondi uso la copia sul telefono, se c'è
      const t = setTimeout(() => cached().then(r => { if (r && !done) { done = true; res(r) } }), 6000);
      fetch(req).then(r => {
        if (r.ok) { const cp = r.clone(); caches.open(PAGE).then(c => c.put(req, cp)); }
        if (!done) { done = true; clearTimeout(t); res(r) }
      }).catch(() => cached().then(r => { if (!done) { done = true; clearTimeout(t); res(r || Response.error()) } }));
    }));
    return;
  }
  e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(r => {
    if (r.ok || r.type === 'opaque') { const cp = r.clone(); caches.open(STATIC).then(c => c.put(req, cp)); }
    return r;
  })));
});
