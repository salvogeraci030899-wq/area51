# Prova di avvio vera prima di pubblicare: apre l'app in un browser senza schermo e controlla che
# - la schermata "Accendo il palco" sparisca (il rave parte) entro 2 minuti,
# - non ci siano errori JavaScript durante l'avvio,
# - il gioco Arena 51 (arena.html?embed=1) si carichi.
# Uso: python3 tools/smoke.py   (serve: pip install playwright && playwright install chromium)
# THREE_LOCAL=/percorso/three.js  per usare una copia locale di three.js invece della rete
import os, sys, subprocess, time, socket
from playwright.sync_api import sync_playwright

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
LOCAL = os.environ.get('THREE_LOCAL')

def free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p

PORT = free_port()
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '-d', ROOT, '--bind', '127.0.0.1'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)

def route(r):
    u = r.request.url
    if LOCAL and 'three@0.160.0/' in u:
        p = os.path.join(LOCAL, u.split('three@0.160.0/')[1])
        if os.path.exists(p):
            return r.fulfill(path=p, content_type='application/javascript', headers={'access-control-allow-origin': '*'})
        return r.fulfill(status=404)
    if LOCAL and not u.startswith(f'http://127.0.0.1:{PORT}'):
        return r.abort()
    return r.continue_()

problems = []
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader',
                                     '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'])
        ctx = b.new_context(viewport={'width': 874, 'height': 402}, service_workers='block')
        ctx.route('**/*', route)

        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        pg.goto(f'http://127.0.0.1:{PORT}/index.html')
        t0 = time.time(); up = False
        while time.time() - t0 < 120:
            if pg.evaluate("document.getElementById('load').hidden"): up = True; break
            pg.wait_for_timeout(1000)
        stage = pg.evaluate("(document.getElementById('lS')||{}).textContent")
        if not up: problems.append(f"index.html: l'avvio resta fermo su «{stage}»")
        else: print(f'✓ index.html: rave partito in {time.time()-t0:.0f}s')
        pg.wait_for_timeout(3000)
        if errs: problems += ['index.html: errore JS: ' + e for e in errs]
        pg.close()

        pg = ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        pg.goto(f'http://127.0.0.1:{PORT}/arena.html?embed=1')
        t0 = time.time(); up = False
        while time.time() - t0 < 90:
            if pg.evaluate('!!window.__ready'): up = True; break
            pg.wait_for_timeout(1000)
        if not up: problems.append('arena.html: il gioco non finisce di caricare')
        else: print(f'✓ arena.html: gioco pronto in {time.time()-t0:.0f}s')
        if errs: problems += ['arena.html: errore JS: ' + e for e in errs]
        b.close()
finally:
    srv.kill()

if problems:
    print('\n'.join('✗ ' + p for p in problems)); print('\nProva di avvio fallita: non pubblico.'); sys.exit(1)
print('\nProva di avvio superata.')
