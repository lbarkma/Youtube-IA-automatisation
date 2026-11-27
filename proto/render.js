// Rend proto/scene.html image par image (30 i/s) puis assemble avec ffmpeg.
// Usage : node proto/render.js <durée_s> <words.json|-> <sortie.mp4> [voix.mp3]
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');

(async () => {
  const [dur = '9', wordsFile = '-', out = 'proto/out/proto.mp4', audio] = process.argv.slice(2);
  const fps = 30, n = Math.round(parseFloat(dur) * fps);
  const words = wordsFile !== '-' && fs.existsSync(wordsFile) ? JSON.parse(fs.readFileSync(wordsFile, 'utf8')) : [];
  const dir = fs.mkdtempSync('/tmp/frames-');
  const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
  const page = await browser.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2 });
  await page.addInitScript(([w, T]) => { window.WORDS = w; if (T) window.T = T; }, [words, process.env.SHOTS ? JSON.parse(process.env.SHOTS) : null]);
  await page.goto('file://' + path.resolve(__dirname, 'scene.html'));
  await page.evaluate(() => document.fonts.ready);
  for (let i = 0; i < n; i++) {
    await page.evaluate(t => window.render(t), i / fps);
    await page.screenshot({ path: `${dir}/f${String(i).padStart(5, '0')}.png` });
  }
  await browser.close();
  const args = ['-y', '-loglevel', 'error', '-framerate', String(fps), '-i', `${dir}/f%05d.png`];
  if (audio) args.push('-i', audio, '-c:a', 'aac', '-shortest');
  args.push('-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', out);
  execFileSync('ffmpeg', args, { stdio: 'inherit' });
  fs.rmSync(dir, { recursive: true });
  console.log('OK', out, n, 'images');
})();
