// Les petits objets dessinés dans les mains des persos (cartes_toi.js), en image seule : pour les poser aussi dans le décor 3D, à l'identique.
//   node images.js pour_lui casquette_facteur …   → images/NOM.png (1024 px, fond transparent)
const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
(async () => {
  const src = fs.readFileSync(path.join(__dirname, '..', '..', 'cartes_toi.js'), 'utf8'), js = eval('`' + src.split('const SPRITES_JS = `')[1].split('\n`;')[0] + '`');
  const b = await chromium.launch(), p = await b.newPage(); await p.setContent('<canvas id=c width=1024 height=1024></canvas>'); await p.addScriptTag({ content: js + ';window.SPR=SPR;window.INK_=INK_' });
  for (const n of process.argv.slice(2)) {
    const d = await p.evaluate((n) => { const c = document.getElementById('c'), g = c.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, 1024, 1024); g.setTransform(4, 0, 0, 4, 0, 0); g.lineWidth = 9; g.strokeStyle = INK_; g.lineJoin = g.lineCap = 'round'; SPR[n][1](g); return c.toDataURL(); }, n);
    fs.writeFileSync(path.join(__dirname, 'images', n + '.png'), Buffer.from(d.split(',')[1], 'base64')); }
  await b.close(); })();
