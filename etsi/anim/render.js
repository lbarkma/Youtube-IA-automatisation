// Rend une vidéo à partir d'un SPEC JSON avec le moteur engine.html.
// Usage : node render.js spec.json sortie.mp4 [fps] [pages_en_parallèle] [image_début image_fin]
// (image_début/fin : ne rend qu'une tranche, pour répartir une longue vidéo sur plusieurs machines)
// Chaque page rend une tranche continue d'images, envoyée en JPEG à son propre ffmpeg ; les tranches sont ensuite collées.
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const os = require('os');

(async () => {
  const [specFile, out, fpsArg = '30', parArg, fromArg, toArg] = process.argv.slice(2);
  const spec = JSON.parse(fs.readFileSync(specFile, 'utf8'));
  const fps = parseInt(fpsArg, 10);
  const frames = Math.ceil(spec.duration * fps);
  const first = fromArg ? Math.max(0, parseInt(fromArg, 10)) : 0;
  const last = toArg ? Math.min(frames, parseInt(toArg, 10)) : frames;
  const total = last - first;
  const par = Math.max(1, Math.min(parseInt(parArg || String(Math.max(1, os.cpus().length)), 10), 8));
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'anim-'));
  const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
  const engine = 'file://' + path.resolve(__dirname, 'engine.html');
  const per = Math.ceil(total / par);
  const started = Date.now();
  let done = 0;
  const parts = await Promise.all(Array.from({ length: par }, async (_, k) => {
    const from = first + k * per, to = Math.min(last, from + per);
    if (from >= to) return null;
    const page = await browser.newPage({ viewport: { width: spec.W / 2, height: spec.H / 2 }, deviceScaleFactor: 2 });
    await page.addInitScript(s => { window.SPEC = s; }, spec);
    await page.goto(engine);
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(300);
    const seg = path.join(dir, `part${String(k).padStart(2, '0')}.mp4`);
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', String(fps), seg], { stdio: ['pipe', 'inherit', 'inherit'] });
    const closed = new Promise((res, rej) => ff.on('close', c => c === 0 ? res() : rej(new Error('ffmpeg ' + c))));
    for (let i = from; i < to; i++) {
      await page.evaluate(t => window.render(t), i / fps);
      const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      done++;
      if (done % 300 === 0) console.log(`  ${done}/${total} images (${((Date.now() - started) / 1000).toFixed(0)} s)`);
    }
    ff.stdin.end();
    await closed;
    await page.close();
    return seg;
  }));
  await browser.close();
  const list = path.join(dir, 'list.txt');
  fs.writeFileSync(list, parts.filter(Boolean).map(p => `file '${p}'`).join('\n'));
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', out], { stdio: 'inherit' });
  fs.rmSync(dir, { recursive: true, force: true });
  console.log(`OK ${out} : ${total} images en ${((Date.now() - started) / 1000).toFixed(0)} s`);
})().catch(e => { console.error(e); process.exit(1); });
