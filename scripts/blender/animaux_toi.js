// Animaux dessinés façon TOI pour les scènes Blender (23/12) : même convention que cartes_toi.js (une suite de PNG par animal,
// 1000 px de haut, pattes à y = 975, dessiné tourné vers la DROITE), donc Cartes.carte(nom, dossier, pos) le pose tel quel.
//
// Usage : node animaux_toi.js animaux.json dossier_sortie      (IMAGES=50,51,… : seulement ces images)
// { "fps": 24, "duree": 3, "animaux": [ { "nom": "biscuit", "couleurs": {"poil": "#e8a85a", "tache": "#a8602e", "clair": "#fff0d6", "collier": "#e8203a"},
//     "pose": [[0, "assis"], [2, "debout"]],            assis | debout (dressé sur ses pattes arrière, pattes avant posées à droite, haut ≈ 1,45 m)
//     "expr": [[0, "juge"], [2, "leche"]],              content (langue, yeux ronds) | juge (paupières mi-closes) | triste (oreilles basses, yeux humides) | joie (yeux fermés, langue) | leche (grande langue qui lèche)
//     "queue": [[0, 0], [2, 5]] } ] }                   battements par seconde
const fs = require('fs'), path = require('path'); const { chromium } = require('playwright');

const DESSIN = `
const INK = '#2b1f5c', TAU = Math.PI * 2;
const at = (k, t, d) => { let v = d; for (const [u, x] of k || []) if (t >= u) v = x; return v; };
const mel = (a, b, k) => { const h = (c) => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)), x = h(a), y = h(b); return 'rgb(' + x.map((v, i) => Math.round(v + (y[i] - v) * k)).join(',') + ')'; };
const lum = (c) => { const v = c[0] === '#' ? [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)) : c.match(/\\d+/g).map(Number); return .3 * v[0] + .6 * v[1] + .1 * v[2]; };
// forme pleine : ombre froide dessous, lumière en haut à gauche, contour indigo (le relief des persos)
function forme(g, chemin, col, lw = 9) {
  g.save(); chemin(); g.fillStyle = col; g.fill(); g.save(); g.clip(); g.filter = 'blur(12px)';
  g.strokeStyle = mel(col, INK, .55); g.lineWidth = 34; g.globalAlpha = lum(col) > 215 ? .22 : .42; g.translate(-9, -11); chemin(); g.stroke(); g.translate(9, 11);
  g.restore(); chemin(); g.lineWidth = lw; g.strokeStyle = INK; g.lineJoin = g.lineCap = 'round'; g.stroke(); g.restore();
}
const ell = (g, x, y, a, b, r = 0) => () => { g.beginPath(); g.ellipse(x, y, a, b, r, 0, TAU); };
function tube(g, pts, w, col) {   // patte : trait épais coloré sur un trait d'encre
  const t = () => { g.beginPath(); g.moveTo(...pts[0]); pts.length > 3 ? g.bezierCurveTo(...pts[1], ...pts[2], ...pts[3]) : pts.length > 2 ? g.quadraticCurveTo(...pts[1], ...pts[2]) : g.lineTo(...pts[1]); };
  g.save(); g.lineCap = 'round'; t(); g.lineWidth = w + 18; g.strokeStyle = INK; g.stroke(); t(); g.lineWidth = w; g.strokeStyle = mel(col, INK, .16); g.stroke(); g.translate(-w * .10, -w * .06); t(); g.lineWidth = w * .66; g.strokeStyle = col; g.stroke(); g.restore();
}
function patte(g, x, y, c) { forme(g, ell(g, x + 8, y, 38, 23), c.clair); g.save(); g.strokeStyle = INK; g.lineWidth = 5; g.lineCap = 'round'; for (const k of [4, 20]) { g.beginPath(); g.moveTo(x + k, y - 4); g.lineTo(x + k + 2, y + 9); g.stroke(); } g.restore(); }
function queue(g, x, y, a, c) { g.save(); g.translate(x, y); g.rotate(a); tube(g, [[0, 0], [-44, -6], [-78, -44], [-70, -104]], 30, c.poil); tube(g, [[-73, -78], [-70, -108]], 26, c.clair); g.restore(); }
function tete(g, x, y, e, t, c, inc) {
  const bas = e === 'triste', joie = e === 'joie', leche = e === 'leche', bat = Math.sin(t * 6.1) * .05;
  g.save(); g.translate(x, y); g.rotate(inc);
  const oreille = (s) => { g.save(); g.translate(s * 88 - 8, -72); g.rotate(s * (bas ? .10 : -.18) + bat * s); forme(g, () => { g.beginPath(); g.moveTo(-s * 26, -16); g.bezierCurveTo(s * 34, -46, s * 78, 20, s * 66, 92); g.bezierCurveTo(s * 58, 142, s * 6, 132, -s * 2, 84); g.bezierCurveTo(-s * 8, 46, -s * 22, 26, -s * 26, -16); g.closePath(); }, c.tache); g.restore(); };
  oreille(1);
  forme(g, () => { g.beginPath(); g.moveTo(-112, 14); g.bezierCurveTo(-116, -76, -62, -120, 4, -120); g.bezierCurveTo(74, -120, 118, -74, 118, 6); g.bezierCurveTo(118, 78, 70, 112, 6, 112); g.bezierCurveTo(-62, 112, -108, 84, -112, 14); g.closePath(); }, c.poil);
  g.save(); g.beginPath(); g.ellipse(-26, -28, 46, 56, .1, 0, TAU); g.fillStyle = c.tache; g.fill(); g.restore();   // tache autour de l'œil
  oreille(-1);
  if (leche) { const u = .5 + .5 * Math.sin(t * 13); forme(g, () => { g.beginPath(); g.moveTo(62, 62); g.bezierCurveTo(120, 78, 150 + 16 * u, 40, 172 + 20 * u, -16 - 34 * u); g.bezierCurveTo(196 + 20 * u, -34 - 34 * u, 214 + 18 * u, 0, 196 + 16 * u, 34); g.bezierCurveTo(170, 98, 110, 124, 60, 96); g.closePath(); }, '#ff7f9f'); }
  if (e === 'content' || joie) { const d = 6 * Math.sin(t * 15); forme(g, () => { g.beginPath(); g.moveTo(30, 66); g.bezierCurveTo(28, 112 + d, 40, 136 + d, 56, 136 + d); g.bezierCurveTo(74, 136 + d, 84, 112 + d, 80, 66); g.closePath(); }, '#ff7f9f'); g.save(); g.strokeStyle = '#c84a70'; g.lineWidth = 5; g.beginPath(); g.moveTo(55, 86); g.lineTo(56, 112 + d); g.stroke(); g.restore(); }
  forme(g, ell(g, 52, 42, 66, 46), c.clair);
  g.save(); g.strokeStyle = INK; g.lineWidth = 7; g.lineCap = 'round'; g.beginPath();   // gueule
  if (e === 'juge') { g.moveTo(26, 64); g.quadraticCurveTo(54, 56, 86, 62); } else if (bas) { g.moveTo(26, 72); g.quadraticCurveTo(54, 52, 84, 72); } else { g.moveTo(16, 56); g.quadraticCurveTo(34, 80, 55, 58); g.quadraticCurveTo(74, 80, 96, 54); }
  g.stroke(); g.restore();
  forme(g, ell(g, 62, 16, 25, 18), '#2b1f45', 5); g.save(); g.fillStyle = 'rgba(255,255,255,.8)'; g.beginPath(); g.ellipse(54, 9, 8, 4.5, -.3, 0, TAU); g.fill(); g.restore();
  const cl = ((t + .7) % 2.7) < .12 && !joie && !leche;
  for (const X of [-22, 78]) {
    const Y = -34, rx = X > 0 ? 20 : 23; g.save(); g.strokeStyle = INK; g.lineCap = 'round';
    if (joie || leche || cl) { g.lineWidth = 9; g.beginPath(); cl ? (g.moveTo(X - 18, Y + 6), g.lineTo(X + 18, Y + 6)) : g.arc(X, Y + 12, 19, Math.PI * 1.12, Math.PI * 1.88); g.stroke(); }
    else {
      g.save(); g.beginPath(); g.ellipse(X, Y, rx, 29, 0, 0, TAU); g.fillStyle = '#ffffff'; g.fill(); g.clip(); g.fillStyle = INK; g.beginPath(); g.ellipse(X + (e === 'juge' ? 6 : 4), Y + (bas ? -4 : 4), rx * .66, 21, 0, 0, TAU); g.fill();
      g.fillStyle = '#fff'; g.beginPath(); g.ellipse(X - 2, Y - 7, 6.5, 8, 0, 0, TAU); g.fill(); if (bas) { g.beginPath(); g.ellipse(X + 8, Y + 10, 5, 5, 0, 0, TAU); g.fill(); }
      if (e === 'juge') { g.fillStyle = X < 0 ? c.tache : c.poil; g.fillRect(X - 40, Y - 40, 80, 38); g.strokeStyle = INK; g.lineWidth = 8; g.beginPath(); g.moveTo(X - 30, Y - 3); g.lineTo(X + 30, Y - 1); g.stroke(); } g.restore();
      g.lineWidth = 7; g.beginPath(); g.ellipse(X, Y, rx, 29, 0, 0, TAU); g.stroke();
    }
    const s = X < 0 ? 1 : -1; g.lineWidth = 9; g.beginPath(); const h = e === 'juge' ? -44 : -52; g.moveTo(X - 17, h + (bas ? 10 * s : e === 'juge' ? -6 * s : 0)); g.quadraticCurveTo(X, h - 6, X + 17, h - (bas ? 10 * s : e === 'juge' ? -6 * s : 0)); g.stroke(); g.restore();
  }
  g.restore();
}
function collier(g, x, y, w, c, a = 0) { g.save(); g.translate(x, y); g.rotate(a); forme(g, () => { g.beginPath(); g.roundRect(-w, -13, 2 * w, 26, 12); }, c.collier, 7); forme(g, ell(g, w * .45, 26, 17, 17), '#ffc62e', 6); g.restore(); }
window.render = (P, f, fps, K, M) => {
  const cv = document.getElementById('c'), g = cv.getContext('2d'), t = f / fps, e = at(P.expr, t, 'content'), pose = at(P.pose, t, 'assis'), q = at(P.queue, t, 2), c = Object.assign({ poil: '#eeb066', tache: '#a8602e', clair: '#fff0d6', collier: '#e8203a' }, P.couleurs);
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cv.width, cv.height); g.setTransform(K, 0, 0, K, M * K, 0);
  const wag = Math.sin(t * q * TAU) * (q ? .42 : 0), r = Math.sin(t * 3.4) * 3;
  if (pose === 'debout') {
    const b = Math.abs(Math.sin(t * 9)) * 7;
    queue(g, 214, 846, -.35 + wag, c); tube(g, [[262, 830], [214, 890], [262, 946]], 46, c.tache); patte(g, 256, 952, c);
    forme(g, () => { g.beginPath(); g.moveTo(206, 850); g.bezierCurveTo(188, 700, 226, 520 - b, 268, 430 - b); g.lineTo(392, 430 - b); g.bezierCurveTo(420, 560 - b, 392, 740, 366, 860); g.bezierCurveTo(340, 936, 218, 930, 206, 850); g.closePath(); }, c.poil);
    g.save(); g.beginPath(); g.ellipse(352, 610, 34, 150, .06, 0, TAU); g.fillStyle = c.clair; g.fill(); g.restore();
    tube(g, [[318, 850], [364, 900], [330, 946]], 50, c.poil); patte(g, 326, 952, c);
    for (const [y, col] of [[520, c.tache], [560, c.poil]]) { tube(g, [[352, y - b], [420, y + 30 - b], [474, y - 34 - b]], 38, col); forme(g, ell(g, 484, y - 42 - b, 30, 24, -.4), c.clair); }
    collier(g, 332, 432 - b, 66, c, .05); tete(g, 330, 318 - b, e, t, c, -.10 + Math.sin(t * 6) * .04);
  } else {
    queue(g, 176, 910, -.15 + wag, c);
    tube(g, [[352, 800], [372, 870], [368, 944]], 42, c.tache); patte(g, 372, 952, c);
    forme(g, () => { g.beginPath(); g.moveTo(232, 700 + r); g.bezierCurveTo(160, 780, 130, 880, 158, 938); g.bezierCurveTo(200, 978, 330, 976, 372, 936); g.bezierCurveTo(398, 860, 398, 770, 372, 700 + r); g.closePath(); }, c.poil);
    g.save(); g.beginPath(); g.ellipse(334, 790, 36, 82, -.05, 0, TAU); g.fillStyle = c.clair; g.fill(); g.restore();
    forme(g, ell(g, 214, 892, 74, 72), c.poil); patte(g, 236, 954, c);
    tube(g, [[296, 800], [314, 870], [306, 944]], 46, c.poil); patte(g, 310, 954, c);
    collier(g, 304, 716 + r, 74, c, .04); tete(g, 304, 600 + r, e, t, c, (e === 'juge' ? .05 : e === 'triste' ? .10 : 0) + Math.sin(t * 1.9) * .05);
  }
  return cv.toDataURL('image/png');
};`;

(async () => {
  const [cfgPath, out] = process.argv.slice(2), cfg = JSON.parse(fs.readFileSync(cfgPath)), fps = cfg.fps || 24, n = Math.round((cfg.duree || 1) * fps), K = cfg.echelle || 2, M = cfg.marge ?? 120;
  const seules = process.env.IMAGES ? new Set(process.env.IMAGES.split(',').map(Number)) : null, b = await chromium.launch(), p = await b.newPage();
  await p.setContent(`<canvas id=c width=${(600 + 2 * M) * K} height=${1000 * K}></canvas>`); await p.addScriptTag({ content: DESSIN });
  for (const P of cfg.animaux) {
    const dir = path.join(out, P.nom); fs.mkdirSync(dir, { recursive: true });
    for (let f = 0; f < n; f++) if (!seules || seules.has(f + 1)) fs.writeFileSync(path.join(dir, String(f + 1).padStart(4, '0') + '.png'), Buffer.from((await p.evaluate(([P, f, fps, K, M]) => window.render(P, f, fps, K, M), [P, f, fps, K, M])).split(',')[1], 'base64'));
  }
  await b.close();
})().catch((e) => { console.error(e); process.exit(1); });
