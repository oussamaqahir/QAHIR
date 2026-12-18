const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const root = path.join(__dirname, 'web');
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { r.statusCode = 404; return r.end(); } r.setHeader('Content-Type', f.endsWith('.js') ? 'text/javascript' : 'text/html'); r.end(d); }); }).listen(0);
(async () => {
  const [, , id, dur, outdir, fpsArg, only] = process.argv; const fps = +(fpsArg || 30);
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('console', m => console.log('page:', m.text())); p.on('pageerror', e => console.log('ERR', e.message));
  await p.goto('http://localhost:' + srv.address().port + '/' + (process.env.PAGE || 'index.html')); await p.waitForFunction('window.ready === true', null, { timeout: 30000 });
  fs.mkdirSync(outdir, { recursive: true });
  const n = Math.round(+dur * fps);
  for (let i = 0; i < n; i++) {
    if (only && i != +only) continue;
    await p.evaluate(([id, t, d]) => window.renderFrame(id, t, d), [id, i / fps, +dur]);
    await p.screenshot({ path: path.join(outdir, `f${String(i).padStart(4, '0')}.jpg`), type: 'jpeg', quality: 93 });
  }
  await b.close(); srv.close();
})();
