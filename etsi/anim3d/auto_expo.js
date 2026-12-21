// 17/12 Exposition automatique de chaque plan (cf. director.js window.autoExposure) : à lancer UNE fois sur le spec avant le rendu.
//   node etsi/anim3d/auto_expo.js spec.json [largeur=480] [t0 t1]   → réécrit spec.json avec shots[i].exp/gam (plans qui touchent [t0, t1[)
// Rendu à 480 px, image du milieu de chaque plan : le résultat ne dépend que du plan, donc deux machines qui se partagent un plan
// trouvent la même valeur. Ne fait rien si le spec n'est pas « real » ou si spec.auto_exposure === false.
const { chromium } = require('playwright');
const http = require('http'); const fs = require('fs'); const path = require('path');
const ROOT = path.resolve(__dirname, '..', '..');
(async () => {
  const [specFile, width = '480', t0 = '0', t1 = 'Infinity'] = process.argv.slice(2);
  const spec = JSON.parse(fs.readFileSync(specFile, 'utf8'));
  if (!spec.real || spec.auto_exposure === false) { console.log('exposition auto : non (spec pas « real » ou désactivée)'); return; }
  const RW = parseInt(width, 10), RH = Math.round(RW * spec.H / spec.W / 2) * 2;
  const srv = http.createServer((q, r) => { const p = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': p.endsWith('.html') ? 'text/html' : 'text/javascript' }); fs.createReadStream(p).pipe(r); });
  await new Promise(r => srv.listen(0, '127.0.0.1', r));
  const browser = await chromium.launch({ ...(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {}), args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: RW, height: RH } });
  page.setDefaultTimeout(0);
  page.on('pageerror', e => console.error('ERREUR :', e.message));
  await page.addInitScript(([s, w, h]) => { window.SPEC = s; window.RENDER_W = w; window.RENDER_H = h; }, [spec, RW, RH]);
  await page.goto(`http://127.0.0.1:${srv.address().port}/etsi/anim3d/engine3d.html`);
  await page.waitForFunction(() => window.ready === true, null, { timeout: 600000 });
  const res = await page.evaluate(([a, b]) => window.autoExposure(a, b), [+t0, +t1]);
  if (process.env.AE_DEBUG) console.log(JSON.stringify(res));
  const exp = await page.evaluate(() => (window.SPEC.shots || []).map(s => [s.exp, s.gam, s.cam_pos, s.refill, s.satm, s.lv, s.warm, s.wb]));
  (spec.shots || []).forEach((s, i) => { if (exp[i][0] != null) { s.exp = exp[i][0]; s.gam = exp[i][1]; if (exp[i][4] != null) s.satm = exp[i][4]; if (exp[i][5]) s.lv = exp[i][5]; if (exp[i][6]) s.warm = exp[i][6]; if (exp[i][7]) s.wb = exp[i][7]; if (exp[i][3]) { s.cam_pos = exp[i][2]; s.refill = exp[i][3]; } } });
  fs.writeFileSync(specFile, JSON.stringify(spec));
  const low = res.filter(r => Math.abs(r[3] - (spec.lum_target ?? 0.70)) > 0.05), hi = [];
  const nf = res.filter(r => r[4]).length;
  console.log(`exposition auto : ${res.length} plans, ${nf} plan(s) vide(s) recadré(s), médiane ×${res.map(r => r[1]).sort((a, b) => a - b)[res.length >> 1] || 1}` + (low.length ? `, ${low.length} plan(s) hors cible (${low.map(r => r[0].toFixed(1)).join(', ')})` : '') + (hi.length ? `, ${hi.length} au minimum` : ''));
  await browser.close(); srv.close();
})().catch(e => { console.error(e); process.exit(1); });
