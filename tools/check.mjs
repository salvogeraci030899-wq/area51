// Controllo rapido prima di pubblicare: se qualcosa qui fallisce, l'app non va online.
// - ogni <script> di index.html e arena.html deve essere JavaScript valido (un errore blocca l'avvio dell'app);
// - l'importmap deve essere JSON valido;
// - sw.js deve essere valido e i file che mette offline devono esistere davvero.
// Uso: node tools/check.mjs   (nessuna dipendenza)
import { readFileSync, writeFileSync, existsSync, mkdtempSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import vm from 'node:vm';

const ROOT = join(dirname(new URL(import.meta.url).pathname), '..');
const tmp = mkdtempSync(join(tmpdir(), 'a51check-'));
let errors = 0;
const fail = (where, msg) => { errors++; console.error(`✗ ${where}: ${msg}`); };
const ok = where => console.log(`✓ ${where}`);

// riga del file html in cui inizia un pezzo di testo, per messaggi d'errore utili
const lineOf = (src, idx) => src.slice(0, idx).split('\n').length;

function nodeCheck(file, where, offset) {
  try { execFileSync(process.execPath, ['--check', file], { stdio: 'pipe' }); ok(where); }
  catch (e) {
    const out = String(e.stderr || e.message);
    const m = out.match(/:(\d+)\n/);
    const line = m ? ` (riga ${+m[1] + offset - 1} dell'html)` : '';
    fail(where, out.split('\n').filter(l => /Error/.test(l))[0] + line);
    console.error(out.split('\n').slice(0, 6).join('\n'));
  }
}

for (const name of ['index.html', 'arena.html']) {
  const p = join(ROOT, name);
  if (!existsSync(p)) { fail(name, 'file mancante'); continue; }
  const src = readFileSync(p, 'utf8');
  const re = /<script([^>]*)>([\s\S]*?)<\/script>/g;
  let m, n = 0;
  while ((m = re.exec(src))) {
    const attrs = m[1], code = m[2], where = `${name} script #${++n}`;
    if (/\bsrc=/.test(attrs)) continue;
    const start = lineOf(src, m.index + m[0].indexOf('>') + 1);
    if (/type=["']?importmap/.test(attrs)) {
      try { JSON.parse(code); ok(where + ' (importmap)'); } catch (e) { fail(where, 'importmap non valido: ' + e.message); }
    } else if (/type=["']?module/.test(attrs)) {
      const f = join(tmp, `${name}.${n}.mjs`); writeFileSync(f, code); nodeCheck(f, where + ' (module)', start);
    } else {
      try { new vm.Script(code, { filename: where }); ok(where); } catch (e) { fail(where, e.message + ` (vicino alla riga ${start} dell'html)`); }
    }
  }
}

// service worker: sintassi e file locali in elenco
const swp = join(ROOT, 'sw.js');
nodeCheck(swp, 'sw.js', 1);
const sw = readFileSync(swp, 'utf8');
const locals = [...new Set([...sw.matchAll(/'\.\/([^']+)'/g)].map(x => x[1]).filter(x => x && !x.endsWith('/')))];
const missing = locals.filter(f => !existsSync(join(ROOT, f)));
if (missing.length) fail('sw.js', 'file in cache che non esistono: ' + missing.join(', ')); else ok(`sw.js: ${locals.length} file offline presenti`);

if (errors) { console.error(`\n${errors} problemi: non pubblico.`); process.exit(1); }
console.log('\nTutto a posto.');
