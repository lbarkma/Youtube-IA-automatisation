// Animaux dessinés façon TOI pour les scènes Blender (23/12) : même convention que cartes_toi.js (une suite de PNG par animal,
// 1000 px de haut, pattes à y = 975, dessiné tourné vers la DROITE), donc Cartes.carte(nom, dossier, pos) le pose tel quel.
//
// Usage : node animaux_toi.js animaux.json dossier_sortie      (IMAGES=50,51,… : seulement ces images)
// { "fps": 24, "duree": 3, "animaux": [ { "nom": "biscuit", "couleurs": {"poil": "#e8a85a", "tache": "#a8602e", "clair": "#fff0d6", "collier": "#e8203a"},
//     "pose": [[0, "assis"], [2, "debout"]],            assis | debout (dressé sur ses pattes arrière, pattes avant posées à droite, haut ≈ 1,45 m)
//     "expr": [[0, "juge"], [2, "leche"]],              content (langue, yeux ronds) | juge (paupières mi-closes) | triste (oreilles basses, yeux humides) | joie (yeux fermés, langue) | leche (grande langue qui lèche) | mord (gueule ouverte, dents)
//     "queue": [[0, 0], [2, 5]] } ] }                   battements par seconde
// "espece": "pigeon" (31/12) : Gérard. expr juge | rond | dort | fier | triste | indigne ; "gonfle", "toque", "vole", "regard", "haut" ; "bec": "crochu" = perroquet. À poser à l'échelle ~.36.
// "espece": "chat" (27/12) : chat assis, de face, tête à y ≈ 545-770 → ob['tete'] = (545, 770). expr : juge (blasé, paupières lourdes) | content
//     (yeux fermés, ronronne) | baille (gueule grande ouverte) | rond (yeux grands ouverts) | dort ; "regard": [[t, -1 à 1], …] où vont les pupilles ; queue lente (0,3 à 0,6).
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
  if (e === 'mord') { forme(g, () => { g.beginPath(); g.moveTo(30, 58); g.lineTo(108, 52); g.quadraticCurveTo(112, 92, 76, 98); g.quadraticCurveTo(40, 98, 30, 58); g.closePath(); }, '#a83a5a', 6); g.save(); g.fillStyle = '#ffffff'; g.strokeStyle = INK; g.lineWidth = 4; for (let i = 0; i < 5; i++) { const X = 34 + i * 15; g.beginPath(); g.moveTo(X, 58 - i * 1.2); g.lineTo(X + 13, 57 - i * 1.2); g.lineTo(X + 6.5, 76 - i); g.closePath(); g.fill(); g.stroke(); } g.restore(); }
  g.save(); g.strokeStyle = INK; g.lineWidth = 7; g.lineCap = 'round'; g.beginPath();   // gueule
  if (e === 'juge') { g.moveTo(26, 64); g.quadraticCurveTo(54, 56, 86, 62); } else if (bas) { g.moveTo(26, 72); g.quadraticCurveTo(54, 52, 84, 72); } else if (e !== 'mord') { g.moveTo(16, 56); g.quadraticCurveTo(34, 80, 55, 58); g.quadraticCurveTo(74, 80, 96, 54); }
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
function teteChat(g, x, y, e, t, c, look) {
  g.save(); g.translate(x, y); g.rotate(Math.sin(t * 1.3) * .035);
  for (const s of [-1, 1]) {   // oreilles pointues, l'une frémit
    g.save(); g.translate(s * 66, -62); g.rotate(s * .16 + (s > 0 && t % 2.3 < .22 ? Math.sin(t * 60) * .10 : 0));
    const tri = (k) => () => { g.beginPath(); g.moveTo(-44 * k, 22 * k); g.quadraticCurveTo(-s * 4 - 22 * k * (s > 0 ? .4 : 1), -58 * k, s * 14, -84 * k); g.quadraticCurveTo(s * 14 + 26 * k * (s > 0 ? 1 : .4), -46 * k, 44 * k, 22 * k); g.closePath(); };
    forme(g, tri(1), c.poil); g.save(); g.translate(s * 2, 4); tri(.55)(); g.fillStyle = c.rose; g.fill(); g.restore(); g.restore();
  }
  const crane = () => { g.beginPath(); g.moveTo(-122, 6); g.bezierCurveTo(-122, -66, -66, -96, 0, -96); g.bezierCurveTo(66, -96, 122, -66, 122, 6); g.bezierCurveTo(122, 66, 66, 92, 0, 92); g.bezierCurveTo(-66, 92, -122, 66, -122, 6); g.closePath(); };
  forme(g, crane, c.poil); g.save(); crane(); g.clip(); g.fillStyle = c.tache;   // rayures du front et des joues
  for (const [a, w, h] of [[-30, 15, 40], [0, 17, 52], [30, 15, 40]]) { g.beginPath(); g.moveTo(a - w / 2, -100); g.lineTo(a + w / 2, -100); g.quadraticCurveTo(a + w * .3, -100 + h * .7, a * .8, -100 + h); g.quadraticCurveTo(a - w * .3, -100 + h * .7, a - w / 2, -100); g.fill(); }
  for (const s of [-1, 1]) for (const k of [0, 1]) { g.beginPath(); g.moveTo(s * 126, 6 + 26 * k); g.lineTo(s * 126, 20 + 26 * k); g.quadraticCurveTo(s * 100, 14 + 26 * k, s * 84, 10 + 24 * k); g.closePath(); g.fill(); }
  g.fillStyle = c.clair; g.beginPath(); g.ellipse(-22, 46, 32, 26, 0, 0, TAU); g.ellipse(22, 46, 32, 26, 0, 0, TAU); g.ellipse(0, 66, 26, 22, 0, 0, TAU); g.fill(); g.restore();
  g.save(); g.strokeStyle = INK; g.lineCap = g.lineJoin = 'round'; g.lineWidth = 6; g.beginPath();   // museau : nez rose, bouche en w (à l'envers quand il juge)
  if (e === 'juge') { g.moveTo(-24, 62); g.quadraticCurveTo(-10, 50, 0, 50); g.quadraticCurveTo(10, 50, 24, 62); } else { g.moveTo(-26, 50); g.quadraticCurveTo(-12, 66, 0, 48); g.quadraticCurveTo(12, 66, 26, 50); }
  g.stroke(); g.lineWidth = 4.5; for (const s of [-1, 1]) for (const k of [-1, 0, 1]) { g.beginPath(); g.moveTo(s * 58, 40 + 9 * k); g.quadraticCurveTo(s * 100, 34 + 14 * k, s * 146, 36 + 22 * k + 2 * Math.sin(t * 2 + k)); g.stroke(); } g.restore();
  forme(g, () => { g.beginPath(); g.moveTo(-13, 24); g.quadraticCurveTo(0, 18, 13, 24); g.quadraticCurveTo(8, 38, 0, 40); g.quadraticCurveTo(-8, 38, -13, 24); g.closePath(); }, c.rose, 5);
  if (e === 'baille') { const o = 30 + 3 * Math.sin(t * 9); forme(g, () => { g.beginPath(); g.ellipse(0, 58 + o * .55, 27, o, 0, 0, TAU); }, '#8a1f3a', 7); forme(g, () => { g.beginPath(); g.ellipse(0, 72 + o * .75, 16, 13, 0, 0, TAU); }, '#ff8fa8', 4); g.fillStyle = '#ffffff'; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(s * 17, 40); g.lineTo(s * 9, 38); g.lineTo(s * 12, 52); g.closePath(); g.fill(); } }
  const cl = (t + .4) % 3.4 < .20;
  for (const s of [-1, 1]) {
    const X = s * 50, Y = -4; g.save(); g.strokeStyle = INK; g.lineCap = 'round';
    if (e === 'content' || e === 'dort' || e === 'baille' || cl) { g.lineWidth = 8; g.beginPath(); e === 'content' && !cl ? g.arc(X, Y + 14, 22, Math.PI * 1.12, Math.PI * 1.88) : g.arc(X, Y - 10, 22, Math.PI * .15, Math.PI * .85); g.stroke(); }
    else {
      g.beginPath(); g.ellipse(X, Y, 29, 30, 0, 0, TAU); g.save(); g.fillStyle = c.oeil; g.fill(); g.clip(); g.fillStyle = INK; g.beginPath(); g.ellipse(X + look * 11, Y + 3, e === 'rond' ? 17 : 11, 23, 0, 0, TAU); g.fill();
      g.fillStyle = '#fff'; g.beginPath(); g.ellipse(X + look * 11 - 6, Y - 6, 6, 8, 0, 0, TAU); g.fill();
      if (e === 'juge') { g.fillStyle = c.poil; g.beginPath(); g.moveTo(X - 40, Y - 44); g.lineTo(X + 40, Y - 44); g.lineTo(X + 40, Y - 2 - s * 4); g.lineTo(X - 40, Y - 2 + s * 4); g.closePath(); g.fill(); g.lineWidth = 9; g.beginPath(); g.moveTo(X - 34, Y - 2 + s * 4); g.lineTo(X + 34, Y - 2 - s * 4); g.stroke(); }
      g.restore(); g.lineWidth = 7; g.beginPath(); g.ellipse(X, Y, 29, 30, 0, 0, TAU); g.stroke();
    }
    g.restore();
  }
  g.restore();
}
function pigeon(g, P, t, e, c) {   // 31/12 Gérard : gros pigeon de trois quarts, tourné vers la droite ; tête à y ≈ 560. "gonfle": [[t, 0 à 1]], "toque": [[t0, t1], …] (coups de bec), "vole": [[t0, t1]] ; "bec": "crochu" = perroquet (huppe, longue queue)
  const perro = P.bec === 'crochu', G = at(P.gonfle, t, 0), vole = (P.vole || []).some(([a, b]) => a <= t && t < b), tq = (P.toque || []).find(([a, b]) => a <= t && t < b), k = tq ? Math.max(0, Math.sin((t - tq[0]) / Math.max(.05, tq[1] - tq[0]) * Math.PI)) : 0, r = Math.sin(t * 2.6) * 4, L = 1 + .16 * G;
  if (!vole) for (const x of [250, 330]) { tube(g, [[x, 890], [x + 4, 950]], 15, c.pattes); for (const d of [-26, 4, 34]) tube(g, [[x + 4, 952], [x + 4 + d, 966]], 11, c.pattes); }
  forme(g, () => { g.beginPath(); g.moveTo(150, 800); g.lineTo(perro ? 20 : 34, perro ? 962 : 846); g.lineTo(perro ? 62 : 48, perro ? 975 : 902); g.lineTo(200, 890); g.closePath(); }, c.aile);
  forme(g, () => { g.beginPath(); g.moveTo(330, 610 + r); g.bezierCurveTo(430 * L, 640 + r, 470 * L, 800, 396 * L, 872); g.bezierCurveTo(330, 930, 190, 922, 140 / L, 846); g.bezierCurveTo(110 / L, 770, 180, 650 + r, 330, 610 + r); g.closePath(); }, c.corps);
  g.save(); g.beginPath(); g.ellipse(372, 770, 52 * L, 88, -.12, 0, TAU); g.fillStyle = c.clair; g.globalAlpha = .55; g.fill(); g.restore();
  if (vole) { const w = Math.sin(t * 34) * .9; for (const s of [0, 1]) { g.save(); g.translate(250 + 40 * s, 730); g.rotate(-.5 - w - s * .25); forme(g, () => { g.beginPath(); g.moveTo(0, 0); g.bezierCurveTo(-60, -140, -170, -240, -290, -250); g.lineTo(-250, -190); g.lineTo(-250, -130); g.lineTo(-190, -90); g.lineTo(-180, -30); g.bezierCurveTo(-110, 20, -50, 40, 0, 0); g.closePath(); }, s ? c.aile : c.corps); g.restore(); } }
  else { forme(g, () => { g.beginPath(); g.moveTo(286, 706); g.bezierCurveTo(330, 770, 290, 868, 206, 880); g.lineTo(80, 884); g.bezierCurveTo(130, 810, 180, 712, 286, 706); g.closePath(); }, c.aile); g.save(); g.strokeStyle = c.raie; g.lineWidth = 17; g.lineCap = 'round'; for (const d of [0, 42]) { g.beginPath(); g.moveTo(262 - d, 764); g.quadraticCurveTo(266 - d, 820, 224 - d, 858); g.stroke(); } g.restore(); }
  g.save(); g.translate(352 + 46 * k, 610 + r + 34 * k); g.rotate((e === 'juge' ? .03 : e === 'triste' ? .18 : e === 'fier' ? -.10 : 0) + .42 * k + Math.sin(t * 1.7) * .03);
  forme(g, () => { g.beginPath(); g.moveTo(-92, 86); g.bezierCurveTo(-96, 20, -80, -20, -70, -50); g.lineTo(66, -50); g.bezierCurveTo(74, 0, 96, 40, 92, 96); g.bezierCurveTo(40, 128, -50, 122, -92, 86); g.closePath(); }, c.cou); g.save(); g.globalAlpha = .75; g.fillStyle = c.cou2; g.beginPath(); g.ellipse(0, 78, 74, 26, .05, 0, TAU); g.fill(); g.restore();
  if (perro) for (const a of [-.9, -.45, 0]) { g.save(); g.translate(-10, -150); g.rotate(a); forme(g, ell(g, 0, -34, 17, 46), a ? c.raie : c.clair); g.restore(); }
  forme(g, () => { g.beginPath(); g.moveTo(-104, -76); g.bezierCurveTo(-104, -152, -50, -178, 4, -178); g.bezierCurveTo(66, -178, 108, -140, 108, -74); g.bezierCurveTo(108, -14, 60, 14, 2, 14); g.bezierCurveTo(-60, 14, -104, -14, -104, -76); g.closePath(); }, c.tete);
  if (perro) { forme(g, () => { g.beginPath(); g.moveTo(64, -86); g.bezierCurveTo(128, -98, 160, -50, 132, 14); g.bezierCurveTo(122, -16, 96, -22, 66, -20); g.closePath(); }, c.bec); }
  else { const o = e === 'indigne' || k > .3 ? 13 : 0; forme(g, () => { g.beginPath(); g.moveTo(74, -34 + o * .4); g.lineTo(134, -20 + o); g.lineTo(76, -8 + o); g.closePath(); }, c.bec, 7); forme(g, () => { g.beginPath(); g.moveTo(70, -58); g.quadraticCurveTo(128, -60, 158, -28); g.lineTo(74, -26); g.closePath(); }, c.bec, 7); forme(g, ell(g, 84, -60, 21, 14, -.15), '#fffaf0', 6); }
  const cl = ((t + 1.1) % 3.1) < .11, dort = e === 'dort' || e === 'fier';
  for (const X of [-30, 44]) { const Y = -86, R = e === 'rond' || e === 'indigne' ? 37 : 33; g.save(); g.strokeStyle = INK; g.lineCap = 'round';
    if (dort || cl) { g.lineWidth = 9; g.beginPath(); e === 'fier' ? g.arc(X, Y + 12, 22, Math.PI * 1.1, Math.PI * 1.9) : g.arc(X, Y - 8, 24, Math.PI * .12, Math.PI * .88); g.stroke(); }
    else { ell(g, X, Y, R, R + 3)(); g.fillStyle = '#ffffff'; g.fill(); g.save(); g.clip(); const u = at(P.regard, t, .35), v = at(P.haut, t, 0); g.fillStyle = c.oeil; ell(g, X + 13 * u, Y - 10 * v + 3, 23, 25)(); g.fill(); g.fillStyle = INK; ell(g, X + 14 * u, Y - 10 * v + 3, 14, 16)(); g.fill(); g.fillStyle = '#fff'; ell(g, X + 14 * u - 5, Y - 10 * v - 5, 5, 6)(); g.fill();
      if (e === 'juge' || e === 'indigne') { g.fillStyle = c.tete; g.save(); g.translate(X, Y); g.rotate(e === 'indigne' ? (X < 0 ? .32 : -.32) : 0); g.fillRect(-60, -70, 120, e === 'indigne' ? 48 : 66); g.lineWidth = 9; g.beginPath(); g.moveTo(-44, e === 'indigne' ? -22 : -4); g.lineTo(44, e === 'indigne' ? -22 : -4); g.stroke(); g.restore(); } g.restore();
      g.lineWidth = 7; ell(g, X, Y, R, R + 3)(); g.stroke(); if (e === 'triste') { g.lineWidth = 8; g.beginPath(); const s = X < 0 ? 1 : -1; g.moveTo(X - 24, Y - 46 + 10 * s); g.lineTo(X + 24, Y - 46 - 10 * s); g.stroke(); } }
    g.restore(); }
  g.restore();
}
function chat(g, P, t, e, q, c) {   // assis de face, la queue enroulée dont le bout bat
  const r = Math.sin(t * 2.6) * 3, b = Math.sin(t * q * TAU), look = at(P.regard, t, 0);
  tube(g, [[388, 930], [478, 936], [506, 868 - 10 * b], [470 + 26 * b, 800 - 12 * b]], 34, c.poil); tube(g, [[486 + 8 * b, 836 - 11 * b], [470 + 26 * b, 798 - 12 * b]], 32, c.tache);
  const corps = () => { g.beginPath(); g.moveTo(236, 730 + r); g.bezierCurveTo(196, 800, 168, 890, 190, 940); g.bezierCurveTo(214, 976, 386, 976, 410, 940); g.bezierCurveTo(432, 890, 404, 800, 364, 730 + r); g.closePath(); };
  forme(g, corps, c.poil); g.save(); corps(); g.clip(); g.fillStyle = c.tache; for (const s of [-1, 1]) for (const k of [0, 1, 2]) { g.beginPath(); g.ellipse(300 + s * 122, 830 + 40 * k, 34, 8, s * .35, 0, TAU); g.fill(); }
  g.fillStyle = c.clair; g.beginPath(); g.ellipse(300, 822, 46, 76, 0, 0, TAU); g.fill(); g.restore();
  for (const s of [-1, 1]) { tube(g, [[300 + s * 30, 850], [300 + s * 34, 940]], 40, c.poil); forme(g, ell(g, 300 + s * 36, 952, 36, 21), c.clair); g.save(); g.strokeStyle = INK; g.lineWidth = 4.5; g.lineCap = 'round'; for (const k of [-10, 6]) { g.beginPath(); g.moveTo(300 + s * 36 + k, 950); g.lineTo(300 + s * 36 + k + 1, 962); g.stroke(); } g.restore(); }
  collier(g, 300, 760 + r, 62, c); teteChat(g, 300, 662 + r, e, t, c, look);
}
window.render = (P, f, fps, K, M) => {
  const cv = document.getElementById('c'), g = cv.getContext('2d'), t = f / fps, e = at(P.expr, t, 'content'), pose = at(P.pose, t, 'assis'), q = at(P.queue, t, 2), c = Object.assign({ poil: '#eeb066', tache: '#a8602e', clair: '#fff0d6', collier: '#e8203a' }, P.couleurs);
  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cv.width, cv.height); g.setTransform(K, 0, 0, K, M * K, 0);
  if (P.espece === 'pigeon') { pigeon(g, P, t, e, Object.assign({ corps: '#93a3c8', aile: '#7482b0', clair: '#d5ddf2', raie: '#4a5488', tete: '#6f7db2', cou: '#43b79a', cou2: '#a46ad8', bec: '#ffb347', pattes: '#ff7a5c', oeil: '#ff8a2a' }, P.couleurs)); return cv.toDataURL('image/png'); }
  if (P.espece === 'chat') { chat(g, P, t, e, q, Object.assign({ poil: '#8f96bd', tache: '#5d6394', clair: '#ffffff', rose: '#ff9db4', oeil: '#ffe36a', collier: '#e8203a' }, P.couleurs)); return cv.toDataURL('image/png'); }
  const wag = Math.sin(t * q * TAU) * (q ? .42 : 0), r = Math.sin(t * 3.4) * 3;
  if (pose === 'mort') {   // 28/12 couché sur le dos, quatre pattes en l'air, la tête à droite ; un œil surveille ("regard" : [[t, -1 à 1]])
    const v = Math.sin(t * 11) * (q ? 3 : 1), a = 2.55;
    queue(g, 120, 900, -.9 + wag * .3, c);
    for (const [x, d, col] of [[196, -30, c.tache], [350, 20, c.tache]]) { tube(g, [[x, 830], [x + d, 740], [x + d + 34 + v, 690]], 44, col); forme(g, ell(g, x + d + 44 + v, 676, 32, 25, -.5), c.clair); }
    forme(g, () => { g.beginPath(); g.moveTo(96, 900); g.bezierCurveTo(90, 800 + r, 190, 776 + r, 300, 784 + r); g.bezierCurveTo(400, 790 + r, 452, 830, 450, 900); g.bezierCurveTo(446, 968, 380, 976, 280, 976); g.bezierCurveTo(170, 976, 100, 968, 96, 900); g.closePath(); }, c.poil);
    g.save(); g.beginPath(); g.ellipse(262, 836 + r, 118, 34, .02, 0, TAU); g.fillStyle = c.clair; g.fill(); g.restore();
    for (const [x, d] of [[168, -20], [336, 34]]) { tube(g, [[x, 850], [x + d, 752], [x + d + 30 - v, 700]], 46, c.poil); forme(g, ell(g, x + d + 40 - v, 684, 34, 27, -.5), c.clair); }
    tete(g, 500, 848, 'joie', t, c, a); const o = at(P.oeil, t, 0);
    if (o) { g.save(); g.translate(500, 848); g.rotate(a); g.fillStyle = '#ffffff'; g.strokeStyle = INK; g.lineWidth = 8; ell(g, -26, -30, 30, 33)(); g.fill(); g.stroke(); g.fillStyle = INK; ell(g, -26 - 13 * at(P.regard, t, 0), -30, 13, 15)(); g.fill(); g.restore(); }
  } else if (pose === 'debout') {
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
