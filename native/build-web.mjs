// Copia l'app web in native/www per l'app iOS: three.js e il font diventano file locali,
// così l'app funziona anche senza rete (niente CDN).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '..');
const www = path.join(here, 'www');
const nm = path.join(here, 'node_modules');

fs.rmSync(www, { recursive: true, force: true });
fs.mkdirSync(www, { recursive: true });
for (const f of ['index.html', 'manifest.webmanifest', 'icon.png']) fs.copyFileSync(path.join(root, f), path.join(www, f));
fs.cpSync(path.join(root, 'assets'), path.join(www, 'assets'), { recursive: true });

// three.js: solo i file che servono davvero (i moduli importati e le loro dipendenze relative)
const T = path.join(nm, 'three');
const out = path.join(www, 'vendor', 'three');
const seen = new Set();
function take(rel) {
  if (seen.has(rel)) return;
  seen.add(rel);
  const src = path.join(T, rel);
  const dst = path.join(out, rel);
  fs.mkdirSync(path.dirname(dst), { recursive: true });
  fs.copyFileSync(src, dst);
  const code = fs.readFileSync(src, 'utf8');
  for (const m of code.matchAll(/(?:from|import)\s*\(?\s*['"](\.{1,2}\/[^'"]+)['"]/g)) {
    take(path.relative(T, path.resolve(path.dirname(src), m[1])).split(path.sep).join('/'));
  }
}
let html = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
take('build/three.module.js');
for (const m of html.matchAll(/import\('three\/addons\/([^']+)'\)/g)) take('examples/jsm/' + m[1]);
html = html.replace(
  /<script type="importmap">[^<]*<\/script>/,
  '<script type="importmap">{"imports":{"three":"./vendor/three/build/three.module.js","three/addons/":"./vendor/three/examples/jsm/"}}</script>'
);

// font Outfit in locale
const F = path.join(nm, '@fontsource', 'outfit', 'files');
fs.mkdirSync(path.join(www, 'vendor', 'fonts'), { recursive: true });
let faces = '';
for (const w of [300, 500, 800]) {
  const n = `outfit-latin-${w}-normal.woff2`;
  fs.copyFileSync(path.join(F, n), path.join(www, 'vendor', 'fonts', n));
  faces += `@font-face{font-family:'Outfit';font-style:normal;font-weight:${w};font-display:swap;src:url(vendor/fonts/${n}) format('woff2')}`;
}
html = html
  .replace(/<link rel="preconnect"[^>]*>\s*/g, '')
  .replace(/<link href="https:\/\/fonts\.googleapis\.com[^>]*>/, `<style>${faces}</style>`);

if (html.includes('cdn.jsdelivr.net') || html.includes('fonts.googleapis.com')) throw new Error('Restano link esterni in index.html');
fs.writeFileSync(path.join(www, 'index.html'), html);
console.log(`www pronto: ${seen.size} moduli three.js`);
