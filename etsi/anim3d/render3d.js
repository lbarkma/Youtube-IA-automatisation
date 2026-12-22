// Rend une vidéo à partir d'un SPEC JSON avec le moteur 3D (engine3d.html), même interface que etsi/anim/render.js :
//   node render3d.js spec.json sortie.mp4 [fps] [pages_en_parallèle] [image_début image_fin]
// Rendu WebGL logiciel (SwiftShader) à RENDER3D_SCALE × la taille du SPEC (0.6667 par défaut → 1280×720 pour du 1080p),
// puis agrandi par ffmpeg. Un petit serveur HTTP local sert le moteur et three.js (les modules ES refusent file://).
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const http = require('http');
const fs = require('fs');
const path = require('path');
const os = require('os');

const ROOT = path.resolve(__dirname, '..', '..');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json' };
function serve() {
  return new Promise(res => {
    const srv = http.createServer((req, rsp) => {
      const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
      if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { rsp.writeHead(404); return rsp.end(); }
      rsp.writeHead(200, { 'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(rsp);
    });
    srv.listen(0, '127.0.0.1', () => res(srv));
  });
}

(async () => {
  const [specFile, out, fpsArg = '24', parArg, fromArg, toArg] = process.argv.slice(2);
  const spec = JSON.parse(fs.readFileSync(specFile, 'utf8'));
  const fps = parseInt(fpsArg, 10);
  const scale = parseFloat(process.env.RENDER3D_SCALE || '0.6667');
  const RW = Math.round(spec.W * scale / 2) * 2, RH = Math.round(spec.H * scale / 2) * 2;
  const frames = Math.ceil(spec.duration * fps);
  const first = fromArg ? Math.max(0, parseInt(fromArg, 10)) : 0;
  const last = toArg ? Math.min(frames, parseInt(toArg, 10)) : frames;
  const total = last - first;
  const par = Math.max(1, Math.min(parseInt(parArg || String(Math.max(1, Math.floor(os.cpus().length / 2))), 10), 8));
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'anim3d-'));
  const srv = await serve();
  const url = `http://127.0.0.1:${srv.address().port}/etsi/anim3d/engine3d.html`;
  // UN navigateur par page : le rendu WebGL logiciel (SwiftShader) passe par le processus GPU du navigateur, qui est
  // unique et plafonne à ~1 cœur. Avec un navigateur par page, chaque page a son propre processus GPU (×2-3 plus rapide).
  // bundled = Chromium de Playwright : secours quand Chrome du runner bloque sur une image (14/12, GitHub seulement)
  const launch = (bundled = false) => chromium.launch({
    ...(process.env.CHROME_PATH && !bundled ? { executablePath: process.env.CHROME_PATH } : {}),
    // 22/12 : canevas 2D dessinés par le processeur. Accélérés, sur GitHub, ils n'étaient plus effacés d'une image à l'autre
    // (panneaux et sous-titres empilés). Essai comparé sur GitHub, mêmes 14 images : sans = défaut, avec = propre et 40 % plus rapide.
    args: ['--disable-accelerated-2d-canvas', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'],
  });
  const browsers = [];
  const per = Math.ceil(total / par);
  const started = Date.now();
  let done = 0;
  const missing = new Set();
  const parts = await Promise.all(Array.from({ length: par }, async (_, k) => {
    const from = first + k * per, to = Math.min(last, from + per);
    if (from >= to) return null;
    // 14/12 : sur GitHub, une page peut rester bloquée sur une image (morceau figé 70 min, deux fois de suite, rien en local).
    // Chaque image a 15 min ; au-delà on relance le navigateur et on reprend à cette image (3 essais).
    let browser, page, onBundled = false;
    const open = async (bundled = false) => {
      if (browser) await browser.close().catch(() => {});
      browser = await launch(bundled); browsers.push(browser); onBundled = bundled;
      page = await browser.newPage({ viewport: { width: RW, height: RH } });
      page.on('pageerror', e => console.error('ERREUR moteur 3D :', e.message));
      page.setDefaultTimeout(600000);   // pleine résolution en logiciel (SwiftShader) : une image peut dépasser 30 s sur une machine GitHub
      await page.addInitScript(([s, w, h]) => { window.SPEC = s; window.RENDER_W = w; window.RENDER_H = h; }, [spec, RW, RH]);
      await page.goto(url);
      await page.waitForFunction(() => window.ready === true, null, { timeout: 600000 });
      await page.evaluate(() => document.fonts.ready);
    };
    await open();
    // 16/12 : 15 min par image (et non plus 4) : sur GitHub certains plans (plateau télé, gros plans très floutés) prennent
    // 3-4 min par image ; les relancer à 4 min ne faisait que perdre le travail et empiler des navigateurs encore occupés.
    const FRAME_MAX = parseInt(process.env.RENDER3D_FRAME_MAX || '900', 10) * 1000;
    const shot = async (t) => {
      for (let essai = 1; ; essai++) {
        let timer;
        // 2e essai : encore plus de temps
        const limite = new Promise((_, rej) => { timer = setTimeout(() => rej(new Error('bloquée')), essai === 2 ? FRAME_MAX * 1.5 : FRAME_MAX); });
        try {
          const buf = await Promise.race([(async () => { await page.evaluate(x => window.render(x), t); await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))); return page.screenshot({ type: 'jpeg', quality: 92 }); })(), limite]);
          clearTimeout(timer);
          if (onBundled) await open();   // image de secours faite : on revient au Chrome du runner pour la suite
          return buf;
        } catch (e) {
          clearTimeout(timer);
          if (essai >= 4) throw e;
          // essai 2 : Chrome relancé ; essais 3-4 : Chromium de Playwright (installé par le workflow). Une image rendue
          // par le secours est notée (SECOURS) pour être revue dans la vidéo finale.
          const bundled = essai >= 3 && !!process.env.CHROME_PATH;
          if (bundled) console.error(`  SECOURS image t = ${t.toFixed(2)} s`);
          console.error(`  image t = ${t.toFixed(2)} s ${e.message} (essai ${essai}) : on relance ${bundled ? 'avec le Chromium de Playwright' : 'le navigateur'}`);
          await open(bundled);
        }
      }
    };
    const seg = path.join(dir, `part${String(k).padStart(2, '0')}.mp4`);
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
      '-vf', `scale=${spec.W}:${spec.H}:flags=lanczos`, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
      '-r', String(fps), seg], { stdio: ['pipe', 'inherit', 'inherit'] });
    const closed = new Promise((res, rej) => ff.on('close', c => c === 0 ? res() : rej(new Error('ffmpeg ' + c))));
    for (let i = from; i < to; i++) {
      const buf = await shot(i / fps);
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      done++;
      if (done % 240 === 0) console.log(`  ${done}/${total} images (${((Date.now() - started) / 1000).toFixed(0)} s)`);
    }
    ff.stdin.end();
    await closed;
    for (const m of await page.evaluate(() => [...window.MISSING])) missing.add(m);
    await page.close();
    return seg;
  }));
  for (const b of browsers) await b.close(); srv.close();
  const list = path.join(dir, 'list.txt');
  fs.writeFileSync(list, parts.filter(Boolean).map(p => `file '${p}'`).join('\n'));
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', out], { stdio: 'inherit' });
  fs.rmSync(dir, { recursive: true, force: true });
  if (missing.size) { console.log('A AJOUTER AU MOTEUR 3D : ' + [...missing].join(', ')); fs.writeFileSync(out + '.missing.txt', [...missing].join('\n')); }
  console.log(`OK ${out} : ${total} images en ${((Date.now() - started) / 1000).toFixed(0)} s`);
})().catch(e => { console.error(e); process.exit(1); });
