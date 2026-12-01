// Aperçu rapide : images fixes d'un SPEC aux instants donnés (pour vérifier un nouveau décor / perso / objet).
//   node preview3d.js spec.json dossier_sortie t1,t2,t3 [largeur]
const { chromium } = require('playwright');
const http = require('http'); const fs = require('fs'); const path = require('path');
const ROOT = path.resolve(__dirname, '..', '..');
(async () => {
  const [specFile, outDir, times, width = '1280'] = process.argv.slice(2);
  const spec = JSON.parse(fs.readFileSync(specFile, 'utf8'));
  const RW = parseInt(width, 10), RH = Math.round(RW * spec.H / spec.W / 2) * 2;
  const srv = http.createServer((q, r) => { const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': p.endsWith('.html') ? 'text/html' : 'text/javascript' }); fs.createReadStream(p).pipe(r); });
  await new Promise(r => srv.listen(0, '127.0.0.1', r));
  const browser = await chromium.launch({ ...(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {}), args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: RW, height: RH } });
  page.on('pageerror', e => console.error('ERREUR :', e.message)); page.on('console', m => { if (m.type() === 'error' || m.type() === 'warning') console.error('console:', m.text()); });
  await page.addInitScript(([s, w, h]) => { window.SPEC = s; window.RENDER_W = w; window.RENDER_H = h; }, [spec, RW, RH]);
  await page.goto(`http://127.0.0.1:${srv.address().port}/etsi/anim3d/engine3d.html`);
  await page.waitForFunction(() => window.ready === true, null, { timeout: 60000 });
  fs.mkdirSync(outDir, { recursive: true });
  for (const t of times.split(',')) { await page.evaluate(t => window.render(+t), t); await page.screenshot({ path: path.join(outDir, `t${t}.png`) }); }
  const miss = await page.evaluate(() => [...window.MISSING]); if (miss.length) console.log('A AJOUTER : ' + miss.join(', '));
  await browser.close(); srv.close();
})().catch(e => { console.error(e); process.exit(1); });
