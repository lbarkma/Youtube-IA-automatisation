// Persos 2D façon TOI pour les scènes Blender (20/12) : dessine chaque perso image par image avec etsi/anim3d/lib/toi2d.js
// (tête blanche, contour indigo, gants à 4 doigts, objets dessinés DANS le gant) et écrit une suite de PNG transparents
// que scripts/blender/cartes_toi.py plaque sur une carte posée dans le décor 3D (comme TOI : des dessins plats dans la 3D).
//
// Animation POSE À POSE (relevé TOI « revenir 60 secondes ») : chaque geste atteint sa pose en 4 images avec un léger
// dépassement, puis la pose TIENT avec de petits mouvements (doigts, respiration, tête) ; tout le monde bouge tout le temps
// (tête qui se balance, clignement toutes les ~2,3 s, bouche qui bat quand il parle).
//
// Usage : node scripts/blender/cartes_toi.js persos.json dossier_sortie
// persos.json :
// { "fps": 24, "duree": 2.5, "echelle": 2,
//   "persos": [ { "nom": "hero", "o": {"jacket": "#2f9a4a", "pants": "#2a2f45"}, "x": {"strings": "#e8f4e8"},
//                 "opts": {"white": true}, "mode": "stand|sit", "dos": false,
//                 "bras_g": [[0, "repos"], [0.25, "salut"], [0.8, "repos"], [1.8, "montre"]],    // bras gauche de l'IMAGE
//                 "bras_d": [[0, [0.20, 0.50, 0.08, 0.30]]],                                     // ou [coude x, y, main x, y] en têtes
//                 "tient": [null, "phone"], "regard": [[0, -0.45], [1.1, -0.15]], "corps": -0.2,
//                 "expr": [[0, "smile"], [1.1, "talk"]], "parle": [[0.3, 0.75], [1.05, 1.7]], "sourcils": [[1.15, 1.4]],
//                 "marche": 1.6, "marche_t": [[0, 2]],     // pas par seconde (la carte est déplacée dans Blender)
//                 "applaudit": [[0.8, 3]], "joue": [[0, 4]] } ] }   // applaudit ; joue du piano / tape au clavier
//   "orient": [[k, dos], …]  une valeur par image, écrite par Cartes.orienter() (cartes_toi.py) : le perso est dessiné
//                             tourné vers ce qu'il regarde, à DROITE de l'image (Blender retourne la carte si c'est à gauche) ;
//                             remplace "corps" et "regard". Auteur : bras_d = bras du côté de la cible (montre, filme…).
//   "rythme": 104            la musique fait bouger la tête et rebondir le corps (spectateurs) ; "yeux": décalage des yeux sans orient.
// Objets dessinés dans le gant (tient) : phone, pen, coin, cafe, journal, sac, valise, bouquet, glace, croissant, billet.
// phone → toujours droit : bras en pose « filme » = écran allumé vers nous (ce qu'il filme + point rouge), sinon le dos (bloc photo en haut).
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const POSES = {   // [coude x, coude y, main x, main y] en hauteurs de tête depuis l'épaule (x vers l'extérieur)
  repos: [0.14, 0.46, 0.17, 0.88], salut: [0.42, 0.30, 0.40, -0.22], montre: [0.58, 0.06, 1.08, -0.02],
  telephone: [0.20, 0.50, 0.08, 0.30], filme: [0.42, 0.06, 0.80, -0.12], hanche: [0.45, 0.40, 0.18, 0.62],
  poing: [0.40, 0.25, 0.20, -0.30], paume: [0.30, 0.40, 0.42, 0.30], joue: [0.30, 0.30, 0.08, -0.55],
  boit: [0.32, 0.34, 0.04, -0.42], gobelet: [0.24, 0.48, 0.20, 0.30], lit: [0.30, 0.46, 0.12, 0.16], porte: [0.12, 0.48, 0.26, 0.92],
  clap_a: [0.36, 0.40, 0.14, 0.12], clap_b: [0.26, 0.44, -0.22, 0.14], bras_haut: [0.40, -0.15, 0.48, -0.75],
};

// Objets DESSINÉS dans le gant (toi2d appelle window.__propSprite.get(nom) → { img, w, h } en mètres).
// Petits objets (h ≤ 0,3 m) : dessinés au-dessus de la main qui les serre ; grands : centrés sur la main (anse en haut).
const SPRITES_JS = `
const INK_ = '#2b2470';
const SPR = {
  cafe: [0.13, (g) => { g.fillStyle = '#f6efe2'; g.beginPath(); g.moveTo(70, 40); g.lineTo(186, 40); g.lineTo(168, 236); g.lineTo(88, 236); g.closePath(); g.fill(); g.stroke();
          g.fillStyle = '#b5582e'; g.fillRect(80, 110, 98, 56); g.strokeRect(80, 110, 98, 56); g.fillStyle = '#4a2a1e'; g.fillRect(60, 20, 136, 26); g.strokeRect(60, 20, 136, 26); }],
  journal: [0.30, (g) => { g.fillStyle = '#f2efe6'; g.fillRect(40, 20, 176, 220); g.strokeRect(40, 20, 176, 220); g.fillStyle = '#2b2b3a'; g.fillRect(56, 34, 144, 26);
          g.fillStyle = '#9aa0b4'; for (let y = 76; y < 220; y += 18) g.fillRect(56, y, y < 140 ? 64 : 144, 7); g.fillStyle = '#d86a3a'; g.fillRect(132, 76, 68, 56); }],
  sac: [0.55, (g) => { g.lineWidth = 12; g.beginPath(); g.moveTo(90, 128); g.quadraticCurveTo(128, 70, 166, 128); g.stroke(); g.lineWidth = 9;
          g.fillStyle = '#c0453a'; g.beginPath(); g.roundRect(36, 128, 184, 112, 26); g.fill(); g.stroke(); g.fillStyle = '#8e2e28'; g.fillRect(36, 170, 184, 14); }],
  valise: [0.55, (g) => { g.lineWidth = 12; g.strokeRect(100, 118, 56, 22); g.lineWidth = 9;
          g.fillStyle = '#2f6fb0'; g.beginPath(); g.roundRect(44, 138, 168, 108, 16); g.fill(); g.stroke(); g.fillStyle = '#e8c03a'; g.fillRect(84, 138, 14, 108); g.fillRect(158, 138, 14, 108); }],
  bouquet: [0.30, (g) => { g.fillStyle = '#4aa050'; g.beginPath(); g.moveTo(100, 140); g.lineTo(156, 140); g.lineTo(136, 240); g.lineTo(120, 240); g.closePath(); g.fill(); g.stroke();
          for (const [x, y, c] of [[96, 96, '#e8506a'], [160, 96, '#f2c040'], [128, 64, '#e8506a'], [118, 118, '#f6f0f0'], [150, 128, '#a05ad0']]) { g.fillStyle = c; g.beginPath(); g.arc(x, y, 26, 0, 7); g.fill(); g.stroke(); } }],
  glace: [0.18, (g) => { g.fillStyle = '#e0a860'; g.beginPath(); g.moveTo(92, 120); g.lineTo(164, 120); g.lineTo(128, 240); g.closePath(); g.fill(); g.stroke();
          g.fillStyle = '#f4a6c0'; g.beginPath(); g.arc(128, 96, 44, 0, 7); g.fill(); g.stroke(); }],
  croissant: [0.12, (g) => { g.fillStyle = '#e8a848'; g.beginPath(); g.ellipse(128, 150, 96, 48, 0, Math.PI, 0); g.closePath(); g.fill(); g.stroke();
          for (const x of [92, 128, 164]) { g.beginPath(); g.moveTo(x, 104); g.lineTo(x - 8, 150); g.stroke(); } }],
  // 20/12 Bryan : « il tient le téléphone à l'envers », « ça ne ressemble pas à un téléphone » → téléphone toujours droit,
  // dos = coque de couleur + bloc photo EN HAUT ; qui filme = on voit l'écran allumé (ce qu'il filme + point rouge)
  tel: [0.16, (g) => { g.fillStyle = '#3d4fa0'; g.beginPath(); g.roundRect(76, 16, 104, 224, 22); g.fill(); g.stroke();
          g.fillStyle = '#2a3270'; g.beginPath(); g.roundRect(88, 30, 50, 58, 14); g.fill(); g.stroke();
          for (const [x, y] of [[103, 47], [123, 71], [103, 71]]) { g.fillStyle = '#111428'; g.beginPath(); g.arc(x, y, 8, 0, 7); g.fill(); g.fillStyle = '#9fb0ff'; g.beginPath(); g.arc(x - 2, y - 2, 2.5, 0, 7); g.fill(); }
          g.fillStyle = '#f2f2f2'; g.beginPath(); g.arc(158, 40, 5, 0, 7); g.fill(); }],
  tel_filme: [0.16, (g) => { g.fillStyle = '#1c1f30'; g.beginPath(); g.roundRect(76, 16, 104, 224, 22); g.fill(); g.stroke();
          const gr = g.createLinearGradient(0, 30, 0, 226); gr.addColorStop(0, '#bfe6ff'); gr.addColorStop(1, '#f6d7a8'); g.fillStyle = gr;
          g.beginPath(); g.roundRect(86, 30, 84, 196, 12); g.fill();
          g.save(); g.lineWidth = 5; g.fillStyle = '#2b2440'; g.fillRect(98, 120, 60, 48); g.fillStyle = '#ffffff'; g.fillRect(100, 150, 56, 10);
          g.fillStyle = '#ffffff'; g.beginPath(); g.arc(128, 104, 13, 0, 7); g.fill(); g.strokeStyle = INK_; g.lineWidth = 4; g.stroke();
          g.fillStyle = '#e8303a'; g.beginPath(); g.arc(152, 48, 9, 0, 7); g.fill(); g.restore();
          g.fillStyle = '#1c1f30'; g.beginPath(); g.roundRect(112, 34, 32, 8, 4); g.fill(); }],
  billet: [0.12, (g) => { g.fillStyle = '#f4f0dc'; g.fillRect(40, 150, 176, 90); g.strokeRect(40, 150, 176, 90); g.fillStyle = '#d85a3a'; g.fillRect(52, 162, 60, 18); g.fillStyle = '#9aa0b4'; g.fillRect(52, 196, 150, 8); g.fillRect(52, 214, 110, 8); }],
};
const CACHE_ = new Map();
window.__propSprite = { has: (n) => n in SPR, get(n) {
  if (CACHE_.has(n)) return CACHE_.get(n); if (!(n in SPR)) return null;
  const cv = document.createElement('canvas'); cv.width = cv.height = 256; const g = cv.getContext('2d');
  g.strokeStyle = INK_; g.lineWidth = 9; g.lineJoin = 'round'; g.lineCap = 'round'; SPR[n][1](g);
  const o = { img: cv, w: SPR[n][0], h: SPR[n][0] }; CACHE_.set(n, o); return o; } };
`;

const LIB = path.join(__dirname, '..', '..', 'etsi', 'anim3d', 'lib', 'toi2d.js');

async function main() {
  const [cfgPath, out] = process.argv.slice(2);
  const cfg = JSON.parse(fs.readFileSync(cfgPath, 'utf8'));
  const fps = cfg.fps || 24, n = Math.round((cfg.duree || 2) * fps), K = cfg.echelle || 2;
  // marge de chaque côté du perso (600 px de dessin) : un bras tendu ou un objet tenu loin ne doit jamais être coupé par le bord de la carte
  const M = cfg.marge ?? 250;
  const src = fs.readFileSync(LIB, 'utf8').replace(/^export /gm, '');
  const b = await chromium.launch(); const p = await b.newPage();
  await p.setContent(`<canvas id=c width=${(600 + 2 * M) * K} height=${1000 * K}></canvas>`);
  await p.addScriptTag({ content: SPRITES_JS + src + `
  const POSES = ${JSON.stringify(POSES)};
  const L = (a, c, k) => a.map((v, i) => v + (c[i] - v) * k);
  const pose = (v) => typeof v === 'string' ? POSES[v] : v;
  // pose à pose : 4 images pour arriver (sortie rapide + petit dépassement), puis la pose tient
  const snap = (t, t0, fps) => { const k = Math.max(0, Math.min(1, (t - t0) / (4 / fps))); return k >= 1 ? 1 : 1 - Math.pow(1 - k, 3) + Math.sin(k * Math.PI) * 0.12; };
  const suite = (keys, t, fps) => { let a = pose(keys[0][1]); for (let i = 1; i < keys.length; i++) a = L(a, pose(keys[i][1]), snap(t, keys[i][0], fps)); return a; };
  const at = (keys, t, def) => { let v = def; for (const [k, x] of keys || []) if (t >= k) v = x; return v; };
  const dans = (rs, t) => (rs || []).some(([a, c]) => t >= a && t < c);
  window.render = (P, f, fps) => {
    const cv = document.getElementById('c'), g = cv.getContext('2d');
    g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cv.width, cv.height); g.setTransform(${K}, 0, 0, ${K}, ${M * K}, 0);
    const t = f / fps, sd = P.graine || 1;
    const micro = (k) => Math.sin(t * 3.1 + k + sd) * 0.012;   // la pose tient mais vit
    const joue = dans(P.joue, t);   // joue du piano / tape au clavier : les mains sautillent vite, chacune à son rythme
    const bras = (keys, k) => { const a = suite(keys || [[0, 'repos']], t, fps);
      const jx = joue ? Math.sin(t * 19 + k * 2.1) * 0.06 : 0, jy = joue ? Math.max(0, Math.sin(t * 23 + k)) * -0.05 : 0;
      return [a[0], a[1] + micro(k), a[2] + micro(k + 1) + jx, a[3] + micro(k + 2) + jy, 1, 0]; };
    let g_ = bras(P.bras_g, 1), d_ = bras(P.bras_d, 4);
    if (dans(P.applaudit, t)) {   // applaudit : les deux mains se rejoignent ~4 fois par seconde
      const k = 0.5 + 0.5 * Math.sin(t * Math.PI * 2 * 3.6 + sd), a = L(POSES.clap_a, POSES.clap_b, k);
      g_ = [a[0], a[1], a[2], a[3], 1, 0]; d_ = [a[0], a[1], a[2], a[3], 1, 0]; }
    const talk = dans(P.parle, t) ? Math.max(0, Math.sin(t * 17 + sd) * 0.6 + Math.sin(t * 7.3) * 0.4) : 0;
    const marche = P.marche && (!P.marche_t || dans(P.marche_t, t));   // pas par seconde (≈ 0,9) ; marche_t = plages de marche
    // orient (calculé dans Blender par Cartes.orienter, une valeur par image) : [k, dos] ; k = 0 face caméra … 1 profil.
    // Le perso est dessiné tourné vers la DROITE de l'image (ce qu'il regarde est à droite) ; Blender retourne la carte
    // quand la cible est à gauche. Le corps suit à 80 %, la tête mène, les yeux vont au bout (TOI : on voit qui regarde quoi).
    const o_ = P.orient ? P.orient[Math.min(f, P.orient.length - 1)] : null;
    const kO = o_ ? o_[0] : 0, dosO = o_ ? !!o_[1] : !!P.dos;
    const bt = o_ ? Math.min(0.85, kO * 0.95) : (P.corps || 0);
    const tn = o_ ? (kO < 0.06 ? 0 : Math.min(1, 0.35 + kO * 0.8)) : at(P.regard, t, 0);
    // rythme (bpm) : la musique du piano fait bouger la tête et rebondir le corps (spectateurs qui vivent la scène)
    const bpm = P.rythme || 0, ph = bpm ? t * bpm / 60 * Math.PI * 2 + sd : 0;
    const bob = bpm ? Math.abs(Math.sin(ph / 2)) * -10 : 0;
    const pose2 = { mode: P.mode === 'sit' ? 'sit' : marche ? 'stroll' : undefined, phase: marche ? t * P.marche : 0, expr: at(P.expr, t, 'neutral'), talkOpen: talk,
      browLift: dans(P.sourcils, t) ? -6 : 0, headTilt: 3 * Math.sin(t * 1.7 + sd) + (bpm ? 7 * Math.sin(ph) : 0), tilt: 1.5 * Math.sin(t * 1.3 + sd * 2) + (bpm ? 1.5 * Math.sin(ph / 2) : 0),
      look: o_ && kO >= 0.06 ? 1 : (P.yeux || 0) };
    if (bob) g.translate(0, bob);
    const cligne = ((t + sd * 0.37) % 2.3) < 0.12;
    // téléphone : qui filme montre l'écran allumé, sinon on voit le dos (bloc photo en haut) ; toujours droit dans le gant
    const tel = (h, keys) => h !== 'phone' ? h : (at(keys, t, 'repos') === 'filme' ? 'tel_filme' : 'tel');
    const held = P.tient ? [tel(P.tient[0], P.bras_g), tel(P.tient[1], P.bras_d)] : [null, null];
    drawTOI(g, P.o || {}, P.x || {}, pose2, Object.assign({ t, seed: sd, white: true, back: dosO, turn: tn,
      bodyTurn: bt, blink: cligne ? 1 : 0, held, armPose: s => s < 0 ? g_ : d_ }, P.opts || {}));
    return cv.toDataURL('image/png');
  };` });
  for (const P of cfg.persos) {
    const dir = path.join(out, P.nom); fs.mkdirSync(dir, { recursive: true });
    for (let f = 0; f < n; f++) {
      const d = await p.evaluate(([P, f, fps]) => window.render(P, f, fps), [P, f, fps]);
      fs.writeFileSync(path.join(dir, String(f + 1).padStart(4, '0') + '.png'), Buffer.from(d.split(',')[1], 'base64'));
      const bord = await p.evaluate(() => { const c = document.getElementById('c'), g = c.getContext('2d'), w = c.width, h = c.height;
        const a = (x, y, W, H) => g.getImageData(x, y, W, H).data.some((v, i) => i % 4 === 3 && v > 8);
        return a(0, 0, 2, h) || a(w - 2, 0, 2, h) || a(0, 0, w, 2); });
      if (bord) console.warn(`ATTENTION ${P.nom} image ${f + 1} : le dessin touche le bord de la carte (augmenter "marge")`);
    }
    console.log(P.nom, n, 'images');
  }
  await b.close();
}
main().catch((e) => { console.error(e); process.exit(1); });
