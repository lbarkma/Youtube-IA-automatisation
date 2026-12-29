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
//                 "jambes": [[0, "droit"], [1, "choc"]],   // posture (JAMBES) ; absente = déduite du geste et de l'expression ; false = corps droit
//                 "dort": [[0, 2.3]],                      // yeux fermés + « z » qui montent
//                 "coule": [[3, 6]],                       // peinture du front qui dégouline (héros déguisé en robot)
//                 "marche": 1.6, "marche_t": [[0, 2]],     // pas par seconde ; ≥ 2,5 = course (la carte est déplacée dans Blender)
//                 "applaudit": [[0.8, 3]], "joue": [[0, 4]] } ] }   // applaudit ; joue du piano / tape au clavier
//   "orient": [[k, dos], …]  une valeur par image, écrite par Cartes.orienter() (cartes_toi.py) : le perso est dessiné
//                             tourné vers ce qu'il regarde, à DROITE de l'image (Blender retourne la carte si c'est à gauche) ;
//                             remplace "corps" et "regard". Auteur : bras_d = bras du côté de la cible (montre, filme…).
//   "rythme": 104            la musique fait bouger la tête et rebondir le corps (spectateurs) ; "yeux": décalage des yeux sans orient.
// Objets dessinés dans le gant (tient) : phone, pen, coin, cafe, journal, sac, valise, bouquet, glace, croissant, billet, gateau, part, cadeau, console, skis, liasse, facture, yaourt, loto, piment, verre, coupe, basket, pain, bonbon, cine, portefeuille, gouter, cle, dino, frites, effaceur.
// phone → toujours droit : bras en pose « filme » = écran allumé vers nous (ce qu'il filme + point rouge), sinon le dos (bloc photo en haut).
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const POSES = {   // [coude x, coude y, main x, main y] en hauteurs de tête depuis l'épaule (x vers l'extérieur)
  repos: [0.14, 0.46, 0.17, 0.88], poing_bas: [0.22, 0.42, 0.26, 0.80], salut: [0.42, 0.30, 0.40, -0.22], montre: [0.58, 0.06, 1.08, -0.02],
  telephone: [0.20, 0.50, 0.08, 0.30], filme: [0.42, 0.06, 0.80, -0.12], hanche: [0.45, 0.40, 0.18, 0.62],
  poing: [0.40, 0.25, 0.20, -0.30], paume: [0.30, 0.40, 0.42, 0.30], joue: [0.30, 0.30, 0.08, -0.55],
  boit: [0.32, 0.34, 0.04, -0.42], gobelet: [0.24, 0.48, 0.20, 0.30], lit: [0.30, 0.46, 0.12, 0.16], porte: [0.12, 0.48, 0.26, 0.92],
  clap_a: [0.36, 0.40, 0.14, 0.12], clap_b: [0.26, 0.44, -0.22, 0.14], bras_haut: [0.40, -0.15, 0.48, -0.75],
  // 21/12 bibliothèque façon TOI (x < 0 = vers le milieu du corps ; la tête est vers y ≈ -0,64, la bouche vers -0,42)
  bouche: [0.22, 0.20, -0.36, -0.36], croise_a: [0.14, 0.40, -0.52, 0.30], croise_b: [0.16, 0.44, -0.48, 0.40],
  gratte: [0.62, -0.30, 0.02, -1.02], menton: [0.18, 0.44, -0.34, -0.20], victoire: [0.30, -0.42, 0.36, -1.08],
  hausse: [0.40, 0.30, 0.66, 0.06], pointe: [0.56, 0.04, 1.06, -0.04], pouce: [0.40, 0.36, 0.52, 0.02],
  v: [0.38, -0.02, 0.44, -0.58], coeur: [0.18, 0.44, -0.28, 0.26], visiere: [0.48, -0.22, -0.18, -0.80],
  supplie: [0.24, 0.42, -0.40, 0.10], facepalm: [0.24, 0.10, -0.40, -0.62], chut: [-0.30, 0.56, -0.44, 0.06],
  frotte: [0.20, 0.46, -0.36, 0.28], oreille: [0.58, -0.10, 0.10, -0.70], sangle: [0.12, 0.32, 0.00, 0.10],
  index_haut: [0.40, 0.10, 0.44, -0.62], dos: [0.10, 0.50, -0.10, 0.70], tend: [0.36, 0.26, 0.78, 0.20],
  danse_a: [0.46, -0.10, 0.70, -0.62], danse_b: [0.40, 0.30, 0.66, 0.00], sur_tete: [0.62, -0.42, -0.14, -1.12], efface: [0.60, -0.40, -0.10, -1.30],
};
// forme de la main et poing pour une pose (le reste : main ouverte)
const FORMES = { poing: ['', 1], poing_bas: ['', 1], hanche: ['', 1], victoire: ['', 1], pointe: ['point', 1], pouce: ['pouce', 1], v: ['v', 0],
  chut: ['point', 1], index_haut: ['point', 1], sangle: ['', 1], menton: ['', 1], dos: ['', 1, 0] };   // 3e valeur 0 = bras DERRIÈRE le corps
// gestes à deux bras : "geste": [[t, "bras_croises"], …] remplace bras_g / bras_d (bras gauche, bras droit de l'IMAGE)
const GESTES = { bras_croises: ['croise_a', 'croise_b'], mains_hanches: ['hanche', 'hanche'], mains_bouche: ['bouche', 'bouche'],
  victoire: ['victoire', 'victoire'], hausse: ['hausse', 'hausse'], supplie: ['supplie', 'supplie'], joues: ['joue', 'joue'],
  frotte: ['frotte', 'frotte'], dos: ['dos', 'dos'], repos: ['repos', 'repos'], danse: ['danse_a', 'danse_b'],
  reflechit: ['croise_a', 'menton'], gratte: ['repos', 'gratte'], pouce: ['repos', 'pouce'], v: ['repos', 'v'],
  facepalm: ['repos', 'facepalm'], chut: ['repos', 'chut'], coeur: ['repos', 'coeur'], visiere: ['repos', 'visiere'],
  oreille: ['repos', 'oreille'], pointe: ['repos', 'pointe'], index_haut: ['repos', 'index_haut'], coucou: ['repos', 'salut'],
  deux_pouces: ['pouce', 'pouce'], cache_tete: ['sur_tete', 'sur_tete'], efface: ['repos', 'efface'] };   // cache_tete : les deux mains sur le crâne ; efface : frotte au-dessus de sa tête

// 21/12 corps souple (TOI « grand-mère » : genoux qui plient, buste qui se penche ou recule, poids sur une jambe, sauts).
// [plie 0..1, penche en degrés (+ = vers ce qu'il regarde), décalage des hanches px, écart des pieds]
// "jambes": [[t, "choc"], …] l'impose ; sinon la posture est DÉDUITE du geste et de l'expression. "jambes": false = ancien corps droit.
const JAMBES = { droit: [0.05, 0, 0, 1.05], hanche: [0.12, 2, 16, 1.2], choc: [0.42, -9, -14, 1.45], penche: [0.26, 9, 12, 1.4], fier: [0.03, -4, 0, 1.35],
  effort: [0.6, -16, -30, 1.7], fatigue: [0.2, 7, 6, 1.0], accroupi: [1, 12, 0, 1.5], saute: [0.12, 0, 0, 1.3], danse: [0.3, 0, 0, 1.45] };
const DEDUIT = { saute: ['victoire'], danse: ['danse'], penche: ['tend', 'montre', 'pointe', 'visiere', 'filme'], hanche: ['hanche', 'mains_hanches', 'index_haut', 'menton', 'reflechit', 'gratte', 'pouce'] };
const DEDUIT_EXPR = { choc: ['shock', 'scared', 'fear', 'panic'], fatigue: ['tired', 'sad', 'sleepy'] };

// Objets DESSINÉS dans le gant (toi2d appelle window.__propSprite.get(nom) → { img, w, h } en mètres).
// Petits objets (h ≤ 0,3 m) : dessinés au-dessus de la main qui les serre ; grands : centrés sur la main (anse en haut).
const SPRITES_JS = `
const INK_ = '#2b2470';
const FEU = (g, k) => { const f = (c, s, w) => { g.save(); g.translate(128, 246); g.scale(s, s); g.fillStyle = c; g.beginPath(); const d = [[-14, 18], [16, -10], [2, 24]][k];
  g.moveTo(-84, 0); g.bezierCurveTo(-112, -70, -70, -96, -62 + d[0], -150); g.bezierCurveTo(-40, -120, -34, -108, -24, -96); g.bezierCurveTo(-22, -150, -10, -186, 10 + d[1], -232); g.bezierCurveTo(22, -170, 44, -150, 46, -104);
  g.bezierCurveTo(56, -118, 62, -132, 66 + d[0] / 2, -160); g.bezierCurveTo(92, -100, 108, -62, 84, 0); g.closePath(); g.fill(); if (w) g.stroke(); g.restore(); }; f('#ff5a1e', 1, 1); f('#ffa21e', 0.72, 0); f('#ffe45a', 0.44, 0); };
const CARAFE = (g, vide) => { g.fillStyle = '#e4f6ff'; g.beginPath(); g.moveTo(92, 30); g.lineTo(164, 30); g.quadraticCurveTo(160, 90, 196, 130); g.quadraticCurveTo(214, 220, 180, 242); g.lineTo(76, 242); g.quadraticCurveTo(42, 220, 60, 130); g.quadraticCurveTo(96, 90, 92, 30); g.closePath(); g.fill();
  g.save(); g.clip(); g.fillStyle = '#4fb4ff'; if (vide) g.fillRect(150, 0, 106, 256); else g.fillRect(0, 118, 256, 140); g.restore(); g.stroke(); g.lineWidth = 13; g.beginPath(); g.moveTo(190, 120); g.quadraticCurveTo(246, 130, 200, 206); g.stroke(); g.lineWidth = 8; g.strokeStyle = '#ffffff'; g.beginPath(); g.moveTo(82, 146); g.lineTo(80, 206); g.stroke(); };
const DETECT = (g, x) => { g.fillStyle = '#3a3478'; g.beginPath(); g.roundRect(56, 128, 40, 104, 12); g.fill(); g.stroke(); g.fillStyle = '#ffc62e'; g.beginPath(); g.roundRect(34, 66, 146, 72, 18); g.fill(); g.stroke();   // pistolet-radar : écran + parabole vers l'avant
  g.fillStyle = x ? '#4a4f68' : '#8ff5b0'; g.beginPath(); g.roundRect(56, 80, 100, 44, 9); g.fill(); g.stroke(); if (!x) { g.lineWidth = 6; g.strokeStyle = '#1f8a4c'; g.beginPath(); g.moveTo(66, 104); g.lineTo(86, 104); g.lineTo(96, 88); g.lineTo(108, 116); g.lineTo(120, 104); g.lineTo(146, 104); g.stroke(); g.strokeStyle = INK_; g.lineWidth = 9; }
  g.fillStyle = '#ff5a6e'; g.beginPath(); g.moveTo(182, 88); g.lineTo(232, 50); g.quadraticCurveTo(252, 102, 232, 154); g.lineTo(182, 116); g.closePath(); g.fill(); g.stroke(); g.beginPath(); g.moveTo(104, 66); g.lineTo(104, 34); g.stroke(); g.fillStyle = x ? '#8a90a8' : '#ff3a4a'; g.beginPath(); g.arc(104, 28, 14, 0, 7); g.fill(); g.stroke(); };
const COMPTEUR = (g, n) => { g.fillStyle = '#3a3478'; g.beginPath(); g.roundRect(106, 186, 44, 64, 12); g.fill(); g.stroke(); g.fillStyle = '#ffc62e'; g.beginPath(); g.roundRect(34, 40, 188, 156, 26); g.fill(); g.stroke();   // machine à compter les humains : gros chiffre, antenne qui tourne
  g.fillStyle = '#16203a'; g.beginPath(); g.roundRect(54, 62, 122, 112, 14); g.fill(); g.stroke(); g.fillStyle = n > 1 ? '#ff5a5a' : '#8ff5b0'; g.font = '900 104px Fredoka, sans-serif'; g.textAlign = 'center'; g.fillText(String(n), 114, 156); for (const [y, c] of [[84, '#ff5a6e'], [118, '#5ac8e8'], [152, '#7ed98a']]) { g.fillStyle = c; g.beginPath(); g.arc(199, y, 10, 0, 7); g.fill(); g.lineWidth = 6; g.stroke(); g.lineWidth = 9; }
  g.beginPath(); g.moveTo(128, 40); g.lineTo(128, 16); g.stroke(); g.fillStyle = '#ff3a4a'; g.beginPath(); g.arc(128, 14, 12, 0, 7); g.fill(); g.stroke(); };
const liasse = (valeur) => (g) => { for (let i = 3; i >= 0; i--) { g.save(); g.translate(128, 200); g.rotate(-0.42 + i * 0.28); g.fillStyle = i % 2 ? '#8fe09a' : '#74cf84'; g.beginPath(); g.roundRect(-44, -178, 88, 178, 8); g.fill(); g.lineWidth = 8; g.stroke();
          g.lineWidth = 4; g.strokeStyle = '#2f8a4c'; g.strokeRect(-32, -166, 64, 150); g.strokeStyle = INK_; g.fillStyle = '#1f6a3a'; g.font = '900 34px sans-serif'; g.textAlign = 'center'; g.fillText(valeur, 0, -132); g.beginPath(); g.fillStyle = '#f7f3d6'; g.arc(0, -86, 20, 0, 7); g.fill(); g.restore(); } };
const SPR = {
  // 29/12 Short « dans le corps de ton PÈRE » : sa liste écrite à la main (la dernière ligne entourée), l'enveloppe « SON VOYAGE », un carton, une pomme
  liste_papa: [0.34, (g) => { g.lineWidth = 7; g.fillStyle = '#fffdf4'; g.beginPath(); g.roundRect(50, 14, 156, 226, 8); g.fill(); g.stroke(); g.lineWidth = 9; g.strokeStyle = '#4a5a9a'; for (const [y, l] of [[56, 104], [96, 116], [136, 88]]) { g.beginPath(); g.moveTo(70, y); g.quadraticCurveTo(70 + l / 2, y - 7, 70 + l, y + 2); g.stroke(); }
    g.beginPath(); g.moveTo(74, 188); g.quadraticCurveTo(128, 180, 180, 190); g.stroke(); g.lineWidth = 8; g.strokeStyle = '#e8182e'; g.beginPath(); g.ellipse(128, 188, 72, 27, -0.05, 0, 7); g.stroke(); }],
  enveloppe_voyage: [0.38, (g) => { for (let i = 0; i < 3; i++) { g.fillStyle = i % 2 ? '#8fe09a' : '#74cf84'; g.beginPath(); g.roundRect(52 + 12 * i, 28 + 9 * i, 140, 70, 6); g.fill(); g.lineWidth = 6; g.stroke(); } g.lineWidth = 8; g.fillStyle = '#f2c98a'; g.beginPath(); g.roundRect(14, 66, 228, 148, 10); g.fill(); g.stroke();
    g.fillStyle = '#2b2470'; g.textAlign = 'center'; g.font = '900 46px Fredoka, sans-serif'; g.fillText('SON', 128, 128); g.fillText('VOYAGE', 128, 184); }, undefined, 0.49],
  carton: [0.62, (g) => { g.lineWidth = 8; g.fillStyle = '#dca868'; g.beginPath(); g.roundRect(20, 62, 216, 168, 8); g.fill(); g.stroke(); g.fillStyle = '#c08a4a'; g.beginPath(); g.moveTo(20, 66); g.lineTo(48, 32); g.lineTo(208, 32); g.lineTo(236, 66); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#f4e2b8'; g.fillRect(110, 34, 36, 74); g.lineWidth = 5; g.strokeRect(110, 34, 36, 74); }],
  pomme: [0.15, (g) => { g.fillStyle = '#e8182e'; g.beginPath(); g.moveTo(128, 92); g.bezierCurveTo(70, 50, 22, 100, 40, 164); g.bezierCurveTo(56, 232, 104, 246, 128, 230); g.bezierCurveTo(152, 246, 200, 232, 216, 164); g.bezierCurveTo(234, 100, 186, 50, 128, 92); g.closePath(); g.fill(); g.lineWidth = 11; g.stroke(); g.beginPath(); g.moveTo(128, 90); g.quadraticCurveTo(128, 60, 140, 40); g.stroke(); g.fillStyle = '#4ab05a'; g.beginPath(); g.ellipse(168, 52, 30, 14, -0.5, 0, 7); g.fill(); g.lineWidth = 7; g.stroke(); g.strokeStyle = '#ffffff'; g.lineWidth = 12; g.beginPath(); g.moveTo(66, 130); g.quadraticCurveTo(62, 160, 72, 182); g.stroke(); }],
  // 28/12 enveloppe sans nom, un petit dinosaure dessiné au feutre (mêmes points que decor_banc.dino)
  enveloppe_dino: [0.62, (g) => { const e = g.lineWidth; g.lineWidth = e * .8; g.fillStyle = '#fffaf0'; g.beginPath(); g.roundRect(14, 50, 228, 156, 10); g.fill(); g.stroke(); g.lineWidth = e * .5; g.strokeStyle = '#c9b8a0'; g.beginPath(); g.moveTo(20, 56); g.lineTo(128, 100); g.lineTo(236, 56); g.stroke(); g.strokeStyle = '#2b2470'; g.lineJoin = 'round';
    const s = 50, P = (L) => { g.beginPath(); L.forEach(([a, b], i) => g[i ? 'lineTo' : 'moveTo'](128 + a * s, 142 + b * s)); }; g.lineWidth = 5;
    g.fillStyle = '#ffc62e'; for (const [a, b, h] of [[-.62, .20, .20], [-.46, -.08, .24], [-.28, -.34, .26], [-.10, -.62, .26], [.08, -.90, .24]]) { P([[a - .10, b + .14], [a - h, b - h * .7], [a + .14, b - .08]]); g.closePath(); g.fill(); g.stroke(); }
    g.fillStyle = '#4fc06a'; P([[-1.15, .72], [-.70, .42], [-.52, .02], [-.30, -.30], [-.12, -.58], [.02, -.92], [.34, -1.06], [.70, -.96], [.84, -.74], [.74, -.52], [.40, -.46], [.34, -.16], [.42, .16], [.40, .52], [.34, .92], [.10, .92], [.08, .66], [-.16, .66], [-.18, .92], [-.44, .92], [-.46, .60], [-.74, .72]]); g.closePath(); g.fill(); g.stroke();
    P([[.32, -.10], [.60, -.02], [.62, .10]]); g.stroke(); g.fillStyle = '#2b2470'; g.beginPath(); g.arc(128 + .40 * s, 142 - .84 * s, 4.5, 0, 7); g.fill(); }, undefined, 0.49],   // tenue au bord : le pouce ne flotte pas sur le papier
  // 28/12 plan de ville déplié (tenu à l'envers par la vieille dame)
  plan: [0.46, (g) => { g.save(); g.translate(128, 128); g.lineWidth = 8; for (let i = 0; i < 4; i++) { const x = -112 + i * 56, u = i % 2 ? 12 : -4, v = i % 2 ? -4 : 12; g.fillStyle = i % 2 ? '#d8ecc8' : '#eef6dc'; g.beginPath(); g.moveTo(x, -78 + u); g.lineTo(x + 56, -78 + v); g.lineTo(x + 56, 78 + v); g.lineTo(x, 78 + u); g.closePath(); g.fill(); g.stroke(); }
          g.lineWidth = 9; g.strokeStyle = '#5aa8ec'; g.beginPath(); g.moveTo(-104, 30); g.bezierCurveTo(-40, 0, 20, 60, 104, 20); g.stroke(); g.strokeStyle = '#f0a040'; g.lineWidth = 6; g.beginPath(); g.moveTo(-60, -66); g.lineTo(-44, 74); g.moveTo(-104, -24); g.lineTo(104, -34); g.moveTo(40, -62); g.lineTo(52, 72); g.stroke(); g.fillStyle = '#ff2f45'; g.beginPath(); g.arc(66, -48, 12, 0, 7); g.fill(); g.restore(); }],
  // 28/12 sac de courses en papier (anses dans le gant) : baguette et poireau qui dépassent
  courses: [0.62, (g) => { g.save(); g.lineWidth = 8; g.fillStyle = '#e8b45a'; g.save(); g.translate(96, 150); g.rotate(-0.22); g.beginPath(); g.roundRect(-15, -92, 30, 120, 15); g.fill(); g.stroke(); g.lineWidth = 5; for (const y of [-68, -44, -20]) { g.beginPath(); g.moveTo(-9, y + 6); g.lineTo(9, y - 6); g.stroke(); } g.restore();
          g.fillStyle = '#4fb050'; for (const a of [0.05, 0.3, 0.55]) { g.save(); g.translate(160, 150); g.rotate(a); g.beginPath(); g.ellipse(0, -52, 12, 44, 0, 0, 7); g.fill(); g.stroke(); g.restore(); }
          g.lineWidth = 9; g.beginPath(); g.moveTo(96, 134); g.quadraticCurveTo(128, 56, 160, 134); g.stroke(); g.fillStyle = '#e8c89a'; g.beginPath(); g.moveTo(64, 128); g.lineTo(192, 128); g.lineTo(184, 246); g.lineTo(72, 246); g.closePath(); g.fill(); g.stroke();
          g.fillStyle = '#e8506a'; g.beginPath(); g.arc(128, 190, 22, 0, 7); g.fill(); g.restore(); }],
  // 28/12 manteau tendu par le col (Mamie qui te rend ton manteau) : doudoune jaune qui pend sous le gant
  manteau: [1.5, (g) => { g.save(); g.lineWidth = 7; g.fillStyle = '#f2a81e'; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(128 + s * 34, 116); g.quadraticCurveTo(128 + s * 74, 128, 128 + s * 78, 206); g.quadraticCurveTo(128 + s * 66, 214, 128 + s * 52, 206); g.lineTo(128 + s * 40, 150); g.closePath(); g.fill(); g.stroke(); }
          g.fillStyle = '#ffc62e'; g.beginPath(); g.moveTo(92, 112); g.quadraticCurveTo(128, 126, 164, 112); g.lineTo(178, 238); g.quadraticCurveTo(128, 252, 78, 238); g.closePath(); g.fill(); g.stroke();
          g.lineWidth = 4; for (const y of [150, 182, 212]) { g.beginPath(); g.moveTo(88 - (y - 150) * 0.1, y); g.quadraticCurveTo(128, y + 12, 168 + (y - 150) * 0.1, y); g.stroke(); } g.beginPath(); g.moveTo(128, 122); g.lineTo(128, 246); g.stroke();
          g.lineWidth = 7; g.fillStyle = '#fff3dc'; g.beginPath(); g.roundRect(98, 98, 60, 24, 11); g.fill(); g.stroke(); g.restore(); }, 400, 0.02],
  // bébé emmailloté (tête à gauche de l'image), guitare en bandoulière (manche vers le haut à gauche, la main gratte la rosace), affiche de concours déchirée
  bebe: [0.40, (g) => { g.save(); g.translate(128, 140); g.rotate(-0.22); g.fillStyle = '#8fd0ff'; g.beginPath(); g.moveTo(-40, -54); g.bezierCurveTo(30, -74, 104, -44, 112, 10); g.bezierCurveTo(104, 58, 20, 76, -44, 58); g.closePath(); g.fill(); g.stroke(); g.lineWidth = 6; g.beginPath(); g.moveTo(-14, 60); g.quadraticCurveTo(34, 20, 30, -62); g.stroke();
          g.fillStyle = '#ffffff'; for (const [x, y] of [[62, -20], [70, 24], [2, 34]]) { g.beginPath(); g.arc(x, y, 7, 0, 7); g.fill(); } g.lineWidth = 9; g.beginPath(); g.ellipse(-52, 0, 56, 52, 0, 0, 7); g.fill(); g.stroke(); g.lineWidth = 8; g.beginPath(); g.moveTo(-60, -50); g.quadraticCurveTo(-40, -84, -28, -60); g.stroke();
          g.lineWidth = 7; for (const x of [-74, -34]) { g.beginPath(); g.arc(x, 0, 10, Math.PI, 2 * Math.PI); g.stroke(); } g.fillStyle = '#ff9ab8'; for (const x of [-88, -20]) { g.beginPath(); g.ellipse(x, 14, 9, 6, 0, 0, 7); g.fill(); } g.beginPath(); g.arc(-54, 14, 11, 0.1, Math.PI - 0.1); g.stroke(); g.restore(); }, 330, 0.01],
  guitare: [0.98, (g) => { g.save(); g.translate(152, 146); g.rotate(-0.95); g.scale(0.80, 0.80); g.lineWidth = 7; g.fillStyle = '#5a2f1c'; g.beginPath(); g.roundRect(-9, -176, 18, 130, 4); g.fill(); g.stroke(); g.fillStyle = '#e8923a'; g.beginPath(); g.roundRect(-15, -206, 30, 38, 7); g.fill(); g.stroke();
          g.beginPath(); g.moveTo(0, -60); g.bezierCurveTo(42, -62, 50, -26, 36, -4); g.bezierCurveTo(74, 14, 72, 78, 0, 80); g.bezierCurveTo(-72, 78, -74, 14, -36, -4); g.bezierCurveTo(-50, -26, -42, -62, 0, -60); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#5a2f1c'; g.beginPath(); g.arc(0, 0, 17, 0, 7); g.fill(); g.lineWidth = 5; g.strokeStyle = '#ffcf7a'; g.stroke();
          g.fillRect(-22, 40, 44, 10); g.strokeStyle = '#fff3dc'; g.lineWidth = 2; for (const x of [-5, 0, 5]) { g.beginPath(); g.moveTo(x, 44); g.lineTo(x, -180); g.stroke(); } g.restore(); }, 580, 0.01],
  affiche: [0.34, (g) => { g.save(); g.translate(128, 128); g.rotate(-0.05); for (const [y0, y1, dx] of [[-116, 14, -3], [22, 116, 5]]) { g.fillStyle = '#ffd23a'; g.beginPath(); g.moveTo(-88 + dx, y0 + (y0 > 0 ? 8 : 0)); if (y0 > 0) for (let i = 1; i <= 8; i++) g.lineTo(-88 + dx + i * 22, y0 + (i % 2 ? -5 : 7)); else g.lineTo(88 + dx, y0); g.lineTo(88 + dx, y1); if (y0 < 0) for (let i = 7; i >= 0; i--) g.lineTo(-88 + dx + i * 22, y1 + (i % 2 ? -7 : 6)); else g.lineTo(-88 + dx, y1); g.closePath(); g.fill(); g.lineWidth = 7; g.stroke(); }
          g.fillStyle = INK_; g.textAlign = 'center'; g.font = '900 25px sans-serif'; g.fillText('CONCOURS', -3, -68); g.fillText('DE CHANT', -3, -36); g.fillStyle = '#ff3a7a'; g.font = '900 28px sans-serif'; g.fillText('CE SOIR', 5, 62); g.font = '900 38px sans-serif'; g.fillText('20 H', 5, 102); g.restore(); }, 330, 0.25],
  place: [0.24, (g) => { g.save(); g.translate(128, 150); g.rotate(-0.12); g.fillStyle = '#ffd23a'; g.beginPath(); g.roundRect(-112, -52, 224, 104, 14); g.fill(); g.stroke(); g.fillStyle = '#ff3a7a'; g.fillRect(-100, -40, 128, 80); g.lineWidth = 5; g.strokeRect(-100, -40, 128, 80);   // place de concert : note de musique + talon détachable
          g.fillStyle = '#ffffff'; for (const x of [-68, -22]) { g.beginPath(); g.ellipse(x, 20, 15, 11, -0.3, 0, 7); g.fill(); } g.fillRect(-58, -26, 7, 46); g.fillRect(-12, -26, 7, 46); g.fillRect(-58, -30, 53, 13); g.setLineDash([9, 8]); g.beginPath(); g.moveTo(48, -50); g.lineTo(48, 50); g.stroke(); g.setLineDash([]);
          g.fillStyle = INK_; for (const y of [-26, -8, 10, 28]) g.fillRect(64, y, 32, 7); g.restore(); }],
  album: [0.36, (g) => { g.fillStyle = '#a83a4a'; g.beginPath(); g.roundRect(8, 60, 240, 150, 12); g.fill(); g.stroke(); g.fillStyle = '#fff6e0'; g.fillRect(20, 70, 104, 128); g.strokeRect(20, 70, 104, 128); g.fillRect(132, 70, 104, 128); g.strokeRect(132, 70, 104, 128);   // album photo ouvert
          for (const [x, y, c] of [[32, 82, '#8fd0ff'], [32, 142, '#ffd0a0'], [146, 82, '#ffd0dc'], [146, 142, '#a8e0a0']]) { g.fillStyle = c; g.fillRect(x, y, 78, 46); g.lineWidth = 5; g.strokeRect(x, y, 78, 46); g.fillStyle = '#2b2470'; g.beginPath(); g.arc(x + 26, y + 20, 8, 0, 7); g.arc(x + 52, y + 24, 6, 0, 7); g.fill(); g.lineWidth = 9; } }],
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
  gros_croissant: [0.27, (g) => { g.fillStyle = '#eda93f'; for (const [x, y, r] of [[34, 172, 22], [222, 172, 22], [68, 146, 34], [188, 146, 34], [104, 126, 42], [152, 126, 42], [128, 118, 48]]) { g.beginPath(); g.ellipse(x, y, r * 0.82, r, 0, 0, 7); g.fill(); g.stroke(); }
          g.strokeStyle = '#ffdc8a'; g.lineWidth = 8; g.lineCap = 'round'; for (const [x, y] of [[118, 92], [84, 122], [166, 104]]) { g.beginPath(); g.moveTo(x, y); g.lineTo(x + 14, y - 5); g.stroke(); } }],
  // 20/12 Bryan : « il tient le téléphone à l'envers », « ça ne ressemble pas à un téléphone » → téléphone toujours droit,
  // dos = coque de couleur + bloc photo EN HAUT ; qui filme = on voit l'écran allumé (ce qu'il filme + point rouge)
  tel: [0.20, (g) => { g.fillStyle = '#3d4fa0'; g.beginPath(); g.roundRect(76, 16, 104, 224, 22); g.fill(); g.stroke();
          g.fillStyle = '#2a3270'; g.beginPath(); g.roundRect(88, 30, 50, 58, 14); g.fill(); g.stroke();
          for (const [x, y] of [[103, 47], [123, 71], [103, 71]]) { g.fillStyle = '#111428'; g.beginPath(); g.arc(x, y, 8, 0, 7); g.fill(); g.fillStyle = '#9fb0ff'; g.beginPath(); g.arc(x - 2, y - 2, 2.5, 0, 7); g.fill(); }
          g.fillStyle = '#f2f2f2'; g.beginPath(); g.arc(158, 40, 5, 0, 7); g.fill(); }],
  tel_filme: [0.20, (g) => { g.fillStyle = '#1c1f30'; g.beginPath(); g.roundRect(70, 10, 116, 236, 24); g.fill(); g.stroke();   // bord noir épais : se lit de loin
          const gr = g.createLinearGradient(0, 28, 0, 228); gr.addColorStop(0, '#7fd0ff'); gr.addColorStop(1, '#3f7fe0'); g.fillStyle = gr;
          g.beginPath(); g.roundRect(86, 30, 84, 196, 10); g.fill();
          g.save(); g.fillStyle = '#2b2440'; g.fillRect(96, 122, 64, 56); g.fillStyle = '#ffffff'; g.fillRect(99, 156, 58, 12);   // le piano filmé
          g.beginPath(); g.arc(128, 104, 15, 0, 7); g.fill(); g.strokeStyle = INK_; g.lineWidth = 4; g.stroke();
          g.fillStyle = '#ff2a3a'; g.beginPath(); g.arc(150, 50, 11, 0, 7); g.fill(); g.restore(); }],
  // 21/12 longue « gravité à minuit » : arrosoir (Madame Garnier), harnais rouge des Gardiens (sur l'épaule), carnet d'amendes
  arrosoir: [0.42, (g) => { g.fillStyle = '#3aa0d8'; g.beginPath(); g.roundRect(56, 120, 120, 112, 14); g.fill(); g.stroke();
          g.beginPath(); g.moveTo(170, 150); g.lineTo(236, 96); g.lineTo(246, 108); g.lineTo(176, 176); g.closePath(); g.fill(); g.stroke();
          g.fillStyle = '#2a7ab0'; g.beginPath(); g.ellipse(240, 100, 14, 22, -0.8, 0, 7); g.fill(); g.stroke();
          g.lineWidth = 12; g.beginPath(); g.moveTo(70, 124); g.quadraticCurveTo(116, 40, 162, 124); g.stroke(); g.lineWidth = 9;
          g.fillStyle = '#7fd0ff'; g.fillRect(70, 136, 92, 14); }],
  // 22/12 : la sangle part du poing (41, 128), passe PAR-DESSUS l'épaule et le harnais pend le long du bras (avant : un H qui flottait à côté de la main)
  harnais: [0.55, (g) => { const tr = (w, c) => { g.lineWidth = w; g.strokeStyle = c; g.beginPath(); g.moveTo(41, 128); g.bezierCurveTo(44, 60, 104, 50, 112, 122); g.stroke();
          g.beginPath(); g.moveTo(112, 118); g.bezierCurveTo(72, 128, 70, 150, 74, 176); g.moveTo(112, 118); g.bezierCurveTo(152, 128, 154, 150, 150, 176); g.moveTo(66, 176); g.lineTo(158, 176); g.stroke();
          for (const x of [86, 138]) { g.beginPath(); g.ellipse(x, 208, 22, 32, 0, 0, 7); g.stroke(); } };   // ceinture + deux tours de cuisse
          tr(26, INK_); tr(15, '#e0302a'); g.strokeStyle = INK_; g.lineWidth = 6; g.fillStyle = '#e8c04a'; g.beginPath(); g.roundRect(97, 162, 30, 28, 6); g.fill(); g.stroke();
          g.beginPath(); g.arc(112, 116, 13, 0, 7); g.lineWidth = 13; g.strokeStyle = INK_; g.stroke(); g.lineWidth = 6; g.strokeStyle = '#d8dce8'; g.stroke(); }],
  gobelet_rouge: [0.15, (g) => { g.fillStyle = '#e8203a'; g.beginPath(); g.moveTo(58, 34); g.lineTo(198, 34); g.lineTo(174, 238); g.lineTo(82, 238); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#ffffff'; g.beginPath(); g.roundRect(48, 20, 160, 34, 14); g.fill(); g.stroke(); g.lineWidth = 7; g.strokeStyle = '#ff8a96'; g.beginPath(); g.moveTo(88, 84); g.lineTo(100, 208); g.stroke(); }],
  dossier: [0.30, (g) => { g.fillStyle = '#4f9ae8'; g.beginPath(); g.roundRect(22, 40, 212, 176, 12); g.fill(); g.stroke(); g.beginPath(); g.roundRect(22, 22, 92, 34, 10); g.fill(); g.stroke(); g.fillStyle = '#fffdf4'; g.fillRect(44, 64, 168, 86); g.strokeRect(44, 64, 168, 86); g.fillStyle = '#2b2470'; g.textAlign = 'center'; g.font = '900 40px Fredoka, sans-serif'; g.fillText('BOURSE', 128, 106); g.fillStyle = '#e8203a'; g.font = '900 27px Fredoka, sans-serif'; g.fillText('CE SOIR', 128, 138); }],
  fiches: [0.30, (g) => { for (const [r, c] of [[-0.20, '#ffd23a'], [0.14, '#8fe0c8'], [-0.02, '#fffdf4']]) { g.save(); g.translate(128, 132); g.rotate(r); g.fillStyle = c; g.beginPath(); g.roundRect(-74, -92, 148, 184, 10); g.fill(); g.stroke(); g.restore(); } g.fillStyle = '#ff5a9a'; g.fillRect(60, 48, 134, 40); g.fillStyle = '#ffffff'; g.textAlign = 'center'; g.font = '900 34px Fredoka, sans-serif'; g.fillText('ORAL', 127, 80); g.fillStyle = '#9aa0b4'; for (const y of [108, 134, 160, 186]) g.fillRect(74, y, 108 - (y % 3) * 14, 9); }],
  carnet: [0.18, (g) => { g.fillStyle = '#f6f2e4'; g.fillRect(56, 40, 144, 196); g.strokeRect(56, 40, 144, 196); g.fillStyle = '#3f5fb0'; g.fillRect(56, 40, 144, 34); g.strokeRect(56, 40, 144, 34);
          g.fillStyle = '#9aa0b4'; for (let y = 96; y < 220; y += 22) g.fillRect(72, y, 112, 6); g.fillStyle = '#d8302a'; g.font = 'bold 40px sans-serif'; g.fillText('15 €', 84, 210); }],
  // liste d'inspection (cases cochées, sans texte : lisible dans les deux sens)
  liste: [0.18, (g) => { g.fillStyle = '#c98a4a'; g.beginPath(); g.roundRect(48, 34, 160, 208, 12); g.fill(); g.stroke(); g.fillStyle = '#fffdf4'; g.fillRect(64, 60, 128, 168); g.fillStyle = '#c8ced8'; g.beginPath(); g.roundRect(94, 22, 68, 34, 8); g.fill(); g.stroke();
          for (let y = 84; y < 220; y += 36) { g.fillStyle = '#9aa0b4'; g.fillRect(108, y, 70, 8); g.save(); g.lineWidth = 9; g.strokeStyle = '#1fae54'; g.beginPath(); g.moveTo(74, y + 2); g.lineTo(83, y + 12); g.lineTo(98, y - 8); g.stroke(); g.restore(); } }],
  // 21/12 extérieur « jardin en une nuit » : arrosoir qui verse (penché, pomme en bas) et billet de banque inventé (soleil + 100)
  arrosoir_verse: [0.50, (g) => { g.translate(128, 128); g.rotate(0.62); g.scale(0.86, 0.86); g.translate(-150, -160); SPR.arrosoir[1](g); }],
  // portefeuille vide grand ouvert, un papillon de nuit s'en échappe (sans texte : lisible dans les deux sens)
  portefeuille: [0.30, (g) => { g.translate(128, 170); const r = (x, y, w, h, c, k = 12) => { g.fillStyle = c; g.beginPath(); g.roundRect(x, y, w, h, k); g.fill(); g.stroke(); };
    r(-66, -30, 132, 92, '#6e3b20'); r(-54, -20, 108, 30, '#2c1710', 6); r(-66, 2, 63, 62, '#a8623a'); r(3, 2, 63, 62, '#a8623a');
    g.fillStyle = '#f6ecd6'; for (const d of [-1, 1]) { g.beginPath(); g.ellipse(d * 22, -98, 22, 16, d * -0.5, 0, 7); g.fill(); g.stroke(); } g.fillStyle = '#8a7660'; g.beginPath(); g.ellipse(0, -94, 7, 17, 0, 0, 7); g.fill(); g.stroke(); }],
  // boîte à goûter vide : couvercle ouvert avec un dinosaure, trois miettes (Short « âge mental »)
  // 27/12 Short PÈRE : la gamelle oubliée (même dessin que CM.gamelle), l'oignon coupé, la scie du magicien
  gamelle: [0.36, (g) => { const b = (x, y, w, h, c, k = 16) => { g.fillStyle = c; g.beginPath(); g.roundRect(x, y, w, h, k); g.fill(); g.stroke(); };
    g.lineWidth = 13; g.beginPath(); g.moveTo(84, 74); g.quadraticCurveTo(128, 18, 172, 74); g.stroke(); g.lineWidth = 9; b(26, 112, 204, 122, '#3f9be8'); b(18, 70, 220, 52, '#ff8a3a'); b(62, 136, 132, 72, '#fff6e0', 10);
    g.fillStyle = '#e8203a'; g.font = '900 50px sans-serif'; g.textAlign = 'center'; g.fillText('PAPA', 128, 190); }],
  // 28/12 Short LARME : combiné rouge du téléphone fixe, ciseaux de coiffeur, mouchoir
  combine: [0.30, (g) => { g.save(); g.translate(128, 128); g.rotate(-0.16); g.strokeStyle = INK_; g.lineWidth = 20; g.beginPath(); for (let i = 0; i < 40; i++) { const u = i / 39; g.lineTo(26 + 10 * Math.sin(u * 32), 92 + 60 * u); } g.stroke(); g.strokeStyle = '#ff6a72'; g.lineWidth = 9; g.stroke();
    g.strokeStyle = INK_; g.lineWidth = 10; g.fillStyle = '#e8303a'; g.beginPath(); g.roundRect(-10, -92, 34, 184, 16); g.fill(); g.stroke(); for (const y of [-104, 48]) { g.beginPath(); g.roundRect(-50, y, 76, 56, 20); g.fill(); g.stroke(); g.fillStyle = '#b81c2c'; g.beginPath(); g.roundRect(-58, y + 8, 18, 40, 8); g.fill(); g.stroke(); g.fillStyle = '#e8303a'; }
    g.strokeStyle = '#ff9aa0'; g.lineWidth = 7; g.beginPath(); g.moveTo(13, -40); g.lineTo(13, 34); g.stroke(); g.restore(); }],
  ciseaux: [0.32, (g) => { g.save(); g.translate(128, 122); g.lineWidth = 9; for (const s of [-1, 1]) { g.save(); g.rotate(s * 0.26); g.fillStyle = '#e4ecf8'; g.beginPath(); g.moveTo(-11, 24); g.lineTo(-9, -96); g.quadraticCurveTo(0, -122, 11, -94); g.lineTo(11, 24); g.closePath(); g.fill(); g.stroke(); g.restore();
      g.lineWidth = 34; g.strokeStyle = INK_; g.beginPath(); g.ellipse(-s * 40, 74, 24, 32, s * 0.3, 0, 7); g.stroke(); g.lineWidth = 17; g.strokeStyle = '#e8407a'; g.stroke(); g.strokeStyle = INK_; g.lineWidth = 9; } g.fillStyle = '#ffc62e'; g.beginPath(); g.arc(0, 6, 12, 0, 7); g.fill(); g.stroke(); g.restore(); }],
  feutre: [0.30, (g) => { g.save(); g.translate(128, 128); g.rotate(-0.35); g.fillStyle = '#e8203a'; g.beginPath(); g.roundRect(-19, -70, 38, 172, 15); g.fill(); g.stroke(); g.fillStyle = '#3a3050'; g.beginPath(); g.moveTo(-14, -70); g.lineTo(-6, -104); g.lineTo(8, -112); g.lineTo(14, -70); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#ff8a94'; g.beginPath(); g.roundRect(-9, -50, 9, 118, 4); g.fill(); g.restore(); }],   // 28/12 gros feutre rouge
  boite_repas: [0.46, (g) => { const b = (x, y, w, h, c, k = 18) => { g.fillStyle = c; g.beginPath(); g.roundRect(x, y, w, h, k); g.fill(); g.stroke(); };   // 29/12 la boîte repas de Maman
    g.lineWidth = 20; g.beginPath(); g.moveTo(84, 66); g.quadraticCurveTo(128, 6, 172, 66); g.stroke(); g.lineWidth = 9; g.strokeStyle = '#ffd23a'; g.beginPath(); g.moveTo(84, 66); g.quadraticCurveTo(128, 6, 172, 66); g.stroke(); g.strokeStyle = INK_;
    b(20, 96, 216, 136, '#ff5a6e', 22); b(10, 62, 236, 56, '#ffd23a', 20); b(112, 98, 32, 36, '#ffffff', 8); g.fillStyle = '#ffffff'; g.beginPath(); g.moveTo(128, 214); g.bezierCurveTo(74, 182, 92, 142, 128, 164); g.bezierCurveTo(164, 142, 182, 182, 128, 214); g.fill(); g.lineWidth = 6; g.stroke(); }, undefined, 0.43],
  carnet_rose: [0.40, (g) => { const b = (x, y, w, h, c, k = 12) => { g.fillStyle = c; g.beginPath(); g.roundRect(x, y, w, h, k); g.fill(); g.stroke(); };   // 29/12 le carnet de Maman, vu par la couverture
    b(48, 26, 172, 212, '#fffaf0', 8); b(36, 18, 172, 212, '#ff7fa6'); g.fillStyle = '#d84a78'; g.fillRect(41, 23, 26, 202); g.fillStyle = '#ffffff'; g.beginPath(); g.moveTo(136, 172); g.bezierCurveTo(70, 132, 92, 84, 136, 110); g.bezierCurveTo(180, 84, 202, 132, 136, 172); g.fill(); g.lineWidth = 6; g.stroke(); }],
  mouchoir: [0.26, (g) => { g.fillStyle = '#ffffff'; g.lineWidth = 9; g.beginPath(); g.moveTo(40, 92); g.quadraticCurveTo(62, 30, 104, 62); g.quadraticCurveTo(132, 12, 162, 58); g.quadraticCurveTo(214, 40, 214, 104); g.quadraticCurveTo(236, 160, 186, 178); g.quadraticCurveTo(150, 232, 118, 190); g.quadraticCurveTo(50, 208, 54, 150); g.quadraticCurveTo(18, 126, 40, 92); g.closePath(); g.fill(); g.stroke();
    g.lineWidth = 5; g.strokeStyle = '#b9c2dc'; for (const [a, b, c, d] of [[96, 82, 124, 130], [160, 76, 140, 128], [78, 150, 116, 140], [176, 150, 142, 146]]) { g.beginPath(); g.moveTo(a, b); g.quadraticCurveTo((a + c) / 2 + 8, (b + d) / 2 - 8, c, d); g.stroke(); } }],
  oignon: [0.30, (g) => { g.lineWidth = 10; g.fillStyle = '#5fc060'; g.beginPath(); g.moveTo(112, 70); g.lineTo(88, 10); g.lineTo(122, 40); g.lineTo(140, 2); g.lineTo(146, 70); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#e8a04a'; g.beginPath(); g.moveTo(128, 52); g.bezierCurveTo(160, 92, 232, 96, 226, 164); g.bezierCurveTo(220, 236, 36, 236, 30, 164); g.bezierCurveTo(24, 96, 96, 92, 128, 52); g.closePath(); g.fill(); g.stroke();
    g.lineWidth = 6; g.strokeStyle = '#a8602a'; for (const k of [-1, 0, 1]) { g.beginPath(); g.moveTo(128, 66); g.bezierCurveTo(128 + k * 66, 110, 128 + k * 74, 170, 128 + k * 22, 214); g.stroke(); } g.strokeStyle = '#ffffff'; g.lineWidth = 9; g.beginPath(); g.moveTo(62, 134); g.quadraticCurveTo(50, 156, 58, 180); g.stroke(); }],
  scie: [0.62, (g) => { g.save(); g.translate(128, 214); g.rotate(0.30); g.lineWidth = 7; g.fillStyle = '#dfe6f4'; g.beginPath(); g.moveTo(-34, -26); g.lineTo(-20, -196); g.lineTo(16, -196); for (let i = 0; i < 10; i++) { g.lineTo(18 + i * 1.8, -186 + i * 16); g.lineTo(28 + i * 1.8, -178 + i * 16); } g.lineTo(34, -26); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#e8703a'; g.beginPath(); g.roundRect(-40, -34, 80, 62, 16); g.fill(); g.stroke(); g.fillStyle = '#ffffff'; g.beginPath(); g.roundRect(-16, -14, 32, 22, 10); g.fill(); g.stroke(); g.restore(); }],
  gouter: [0.30, (g) => { const b = (x, y, w, h, c, k = 16) => { g.fillStyle = c; g.beginPath(); g.roundRect(x, y, w, h, k); g.fill(); g.stroke(); };
    b(36, 26, 184, 120, '#ffb21e'); g.fillStyle = '#3fae5a'; g.beginPath(); g.moveTo(66, 126); g.quadraticCurveTo(76, 84, 116, 80); g.quadraticCurveTo(140, 76, 146, 46); g.quadraticCurveTo(176, 34, 188, 56); g.lineTo(166, 66); g.quadraticCurveTo(170, 100, 156, 126); g.lineTo(142, 126); g.lineTo(138, 108); g.lineTo(112, 108); g.lineTo(108, 126); g.closePath(); g.fill(); g.lineWidth = 6; g.stroke(); g.lineWidth = 9;
    g.fillStyle = '#2b2470'; g.beginPath(); g.arc(163, 52, 5, 0, 7); g.fill(); b(30, 150, 196, 84, '#ff7a3a'); b(48, 160, 160, 34, '#7a2f16', 8); g.fillStyle = '#e0a050'; for (const [x, y] of [[84, 180], [126, 184], [168, 178]]) { g.beginPath(); g.arc(x, y, 7, 0, 7); g.fill(); } }],
  argent: [0.30, (g) => { g.translate(128, 150); g.rotate(-0.10); g.fillStyle = '#7fd08a'; g.beginPath(); g.roundRect(-112, -58, 224, 116, 10); g.fill(); g.stroke();
          g.lineWidth = 5; g.strokeStyle = '#2f8a4c'; g.strokeRect(-98, -44, 196, 88); g.fillStyle = '#f7f3d6'; g.beginPath(); g.arc(0, 0, 36, 0, 7); g.fill(); g.stroke();
          g.fillStyle = '#1f6a3a'; g.font = '900 40px sans-serif'; g.textAlign = 'center'; g.fillText('100', 0, 14); g.font = '900 26px sans-serif'; g.fillText('100', -70, 38); g.fillText('100', 70, -20); }],
  // 21/12 TikTok « combien de fois » : gâteau de Mamie sur son assiette (crème, cerises, bougie)
  gateau: [0.42, (g) => { g.fillStyle = '#f4f7ff'; g.beginPath(); g.ellipse(128, 226, 112, 20, 0, 0, 7); g.fill(); g.stroke();
          g.fillStyle = '#e8a45a'; g.beginPath(); g.roundRect(44, 130, 168, 92, 16); g.fill(); g.stroke(); g.fillStyle = '#ff8fb0'; g.fillRect(48, 168, 160, 14);
          g.fillStyle = '#fff6ea'; g.beginPath(); g.moveTo(40, 150); g.quadraticCurveTo(40, 112, 128, 112); g.quadraticCurveTo(216, 112, 216, 150);
          for (let i = 0; i < 5; i++) g.quadraticCurveTo(198 - i * 35, i % 2 ? 168 : 182, 181 - i * 35, 150); g.closePath(); g.fill(); g.stroke();
          for (const x of [74, 182]) { g.fillStyle = '#e8203a'; g.beginPath(); g.arc(x, 104, 15, 0, 7); g.fill(); g.stroke(); }
          g.fillStyle = '#5ab8ff'; g.fillRect(120, 62, 16, 52); g.strokeRect(120, 62, 16, 52); g.fillStyle = '#ffc02a'; g.beginPath(); g.ellipse(128, 40, 11, 19, 0, 0, 7); g.fill(); g.stroke(); }],
  part: [0.20, (g) => { g.fillStyle = '#f4f7ff'; g.beginPath(); g.ellipse(128, 222, 108, 20, 0, 0, 7); g.fill(); g.stroke();   // part de gâteau sur une assiette
          g.fillStyle = '#e8a45a'; g.beginPath(); g.moveTo(52, 214); g.lineTo(52, 128); g.lineTo(204, 150); g.lineTo(204, 214); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#ff8fb0'; g.fillRect(57, 168, 142, 14);
          g.fillStyle = '#fff6ea'; g.beginPath(); g.moveTo(46, 142); g.lineTo(46, 112); g.lineTo(210, 134); g.lineTo(210, 160); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#e8203a'; g.beginPath(); g.arc(84, 98, 20, 0, 7); g.fill(); g.stroke(); }],
  // 23/12 longue « déteste » : manche en feu (alterner feu1 / feu2 / feu3 toutes les 3 images), carafe d'eau, carafe qui se vide
  feu1: [0.34, (g) => FEU(g, 0)], feu2: [0.34, (g) => FEU(g, 1)], feu3: [0.34, (g) => FEU(g, 2)],
  carafe: [0.30, (g) => CARAFE(g, 0)], carafe_verse: [0.34, (g) => { g.translate(128, 128); g.rotate(1.15); g.scale(0.9, 0.9); g.translate(-128, -128); CARAFE(g, 1); }],
  // pile d'assiettes sales, robe blanche devenue rose par plaques (« lavée avec tes chaussettes »), sac-poubelle noué
  assiettes: [0.32, (g) => { for (let i = 0; i < 5; i++) { const y = 206 - i * 30; g.fillStyle = ['#ffffff', '#ffd9a0', '#ffffff', '#bfe4ff', '#ffffff'][i]; g.beginPath(); g.ellipse(128 + (i % 2 ? 6 : -4), y, 104, 24, 0, 0, 7); g.fill(); g.stroke(); }
          g.fillStyle = '#ff8fb0'; g.beginPath(); g.ellipse(112, 82, 34, 14, 0, 0, 7); g.fill(); g.lineWidth = 11; g.strokeStyle = '#8a92a8'; g.beginPath(); g.moveTo(150, 84); g.lineTo(226, 46); g.stroke(); }],
  robe: [0.62, (g) => { g.lineWidth = 7; g.beginPath(); g.moveTo(128, 30); g.quadraticCurveTo(128, 6, 144, 12); g.stroke(); g.fillStyle = '#ffffff'; const d = () => { g.beginPath(); g.moveTo(92, 34); g.lineTo(112, 28); g.quadraticCurveTo(128, 60, 144, 28); g.lineTo(164, 34); g.lineTo(158, 104); g.bezierCurveTo(176, 150, 206, 190, 216, 236); g.quadraticCurveTo(128, 262, 40, 236); g.bezierCurveTo(50, 190, 80, 150, 98, 104); g.closePath(); };
          d(); g.fill(); g.save(); g.clip(); for (const [x, y, r, c] of [[80, 206, 34, '#ff9ac0'], [160, 150, 28, '#ffb6d2'], [186, 222, 32, '#8fd0ff'], [112, 74, 18, '#ff9ac0'], [120, 180, 22, '#8fd0ff']]) { g.fillStyle = c; g.beginPath(); g.ellipse(x, y, r, r * .8, .4, 0, 7); g.fill(); } g.restore();
          d(); g.lineWidth = 8; g.stroke(); g.fillStyle = '#ffd23a'; g.fillRect(97, 98, 62, 13); g.strokeRect(97, 98, 62, 13); }],
  poubelle: [0.58, (g) => { g.fillStyle = '#4a4f78'; g.beginPath(); g.moveTo(112, 74); g.bezierCurveTo(40, 100, 14, 190, 50, 236); g.quadraticCurveTo(128, 258, 206, 236); g.bezierCurveTo(242, 190, 216, 100, 144, 74); g.closePath(); g.fill(); g.stroke();
          for (const s of [-1, 1]) { g.beginPath(); g.moveTo(128, 74); g.quadraticCurveTo(128 + s * 30, 14, 128 + s * 56, 34); g.quadraticCurveTo(128 + s * 44, 62, 128, 76); g.fill(); g.stroke(); } g.fillStyle = '#e8203a'; g.beginPath(); g.roundRect(108, 66, 40, 16, 7); g.fill(); g.stroke();
          g.strokeStyle = '#8a90c0'; g.lineWidth = 9; g.beginPath(); g.moveTo(68, 176); g.quadraticCurveTo(72, 132, 102, 108); g.stroke(); }],
  // 22/12 réveillon « combien de mensonges » : cadeau emballé, console neuve dans sa boîte, paire de skis, liasse d'économies
  cadeau: [0.34, (g) => { g.fillStyle = '#3f7ac8'; g.beginPath(); g.roundRect(30, 92, 196, 148, 10); g.fill(); g.stroke(); g.fillStyle = '#5a94e0'; g.fillRect(24, 84, 208, 36); g.strokeRect(24, 84, 208, 36);
          g.fillStyle = '#ffd23a'; g.fillRect(112, 84, 32, 156); g.strokeRect(112, 84, 32, 156);
          for (const s of [-1, 1]) { g.beginPath(); g.ellipse(128 + s * 38, 58, 38, 22, s * -0.35, 0, 7); g.fill(); g.stroke(); } g.beginPath(); g.arc(128, 70, 15, 0, 7); g.fill(); g.stroke(); }],
  console: [0.40, (g) => { g.fillStyle = '#ffffff'; g.beginPath(); g.roundRect(14, 60, 228, 176, 12); g.fill(); g.stroke(); g.fillStyle = '#e8203a'; g.fillRect(18, 64, 220, 40);
          g.fillStyle = '#ffffff'; g.font = '900 32px sans-serif'; g.textAlign = 'center'; g.fillText('CONSOLE', 128, 96); g.fillStyle = '#2b2f45'; g.beginPath(); g.roundRect(38, 124, 180, 92, 26); g.fill(); g.stroke();
          g.fillStyle = '#5ad0ff'; g.fillRect(82, 138, 92, 64); g.strokeRect(82, 138, 92, 64); g.fillStyle = '#ffffff'; g.fillRect(52, 164, 24, 8); g.fillRect(60, 156, 8, 24); g.fillStyle = '#ffd23a'; g.beginPath(); g.arc(196, 160, 9, 0, 7); g.fill(); g.fillStyle = '#ff5f8f'; g.beginPath(); g.arc(196, 182, 9, 0, 7); g.fill(); }],
  skis: [1.10, (g) => { for (const [x, c] of [[104, '#ff5f8f'], [144, '#3f8cff']]) { g.fillStyle = c; g.beginPath(); g.moveTo(x - 13, 250); g.lineTo(x - 13, 34); g.quadraticCurveTo(x - 10, 6, x + 4, 6); g.quadraticCurveTo(x + 13, 10, x + 13, 34); g.lineTo(x + 13, 250); g.closePath(); g.fill(); g.lineWidth = 5; g.stroke();
          g.fillStyle = '#ffffff'; g.fillRect(x - 9, 60, 18, 12); g.fillRect(x - 9, 84, 18, 6); g.fillStyle = '#2b2f45'; g.fillRect(x - 14, 132, 28, 34); } }],
  // 24/12 « appel » : le pigeon qui ressemble à Théo (même casquette bleue, même sourire) ; tenu contre la joue ou devant soi
  cle: [0.30, (g) => { g.save(); g.translate(128, 128); g.rotate(0.18); g.fillStyle = '#ffc62e'; g.beginPath(); g.arc(0, -46, 46, 0, 7); g.fill(); g.stroke(); g.fillStyle = '#ffffff'; g.beginPath(); g.arc(0, -56, 15, 0, 7); g.fill(); g.stroke();   // clé d'appartement
    g.fillStyle = '#ffc62e'; g.beginPath(); g.moveTo(-13, -4); g.lineTo(-13, 104); g.lineTo(13, 112); g.lineTo(13, 92); g.lineTo(38, 92); g.lineTo(38, 70); g.lineTo(13, 70); g.lineTo(13, 52); g.lineTo(32, 52); g.lineTo(32, 30); g.lineTo(13, 30); g.lineTo(13, -4); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = '#e8503a'; g.beginPath(); g.moveTo(-100, -10); g.lineTo(-62, -48); g.lineTo(-24, -10); g.lineTo(-34, -10); g.lineTo(-34, 34); g.lineTo(-90, 34); g.lineTo(-90, -10); g.closePath(); g.fill(); g.stroke(); g.restore(); }],
  dino: [0.30, (g) => { g.fillStyle = '#4fc06a'; g.beginPath(); g.moveTo(150, 18); g.quadraticCurveTo(226, 10, 232, 58); g.quadraticCurveTo(232, 92, 186, 92); g.quadraticCurveTo(196, 170, 176, 222); g.lineTo(146, 222); g.lineTo(142, 196); g.lineTo(112, 196); g.lineTo(108, 222); g.lineTo(78, 222); g.quadraticCurveTo(74, 188, 62, 176); g.quadraticCurveTo(30, 178, 10, 130); g.quadraticCurveTo(48, 146, 78, 118); g.quadraticCurveTo(118, 88, 122, 52); g.quadraticCurveTo(126, 22, 150, 18); g.closePath(); g.fill(); g.stroke();   // peluche de dinosaure (Kevin)
    g.fillStyle = '#ffc62e'; for (const [x, y] of [[124, 30], [108, 66], [86, 98], [56, 126]]) { g.beginPath(); g.moveTo(x + 8, y - 6); g.lineTo(x - 24, y - 8); g.lineTo(x - 6, y + 24); g.closePath(); g.fill(); g.stroke(); }
    g.fillStyle = '#d8f5c8'; g.beginPath(); g.ellipse(152, 152, 24, 40, 0, 0, 7); g.fill(); g.fillStyle = INK_; g.beginPath(); g.arc(186, 46, 9, 0, 7); g.fill(); g.lineWidth *= .7; g.beginPath(); g.moveTo(196, 74); g.quadraticCurveTo(212, 78, 224, 66); g.stroke(); }],
  frites: [0.20, (g) => { g.fillStyle = '#ffd23a'; for (const [x, y, a] of [[70, 40, -.16], [98, 20, -.06], [128, 12, .02], [156, 24, .08], [184, 44, .18], [112, 44, -.1], [146, 48, .1]]) { g.save(); g.translate(x, y); g.rotate(a); g.beginPath(); g.rect(-13, 0, 26, 120); g.fill(); g.stroke(); g.restore(); }   // barquette de frites
    g.fillStyle = '#e8203a'; g.beginPath(); g.moveTo(44, 110); g.quadraticCurveTo(128, 146, 212, 110); g.lineTo(188, 238); g.lineTo(68, 238); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#ffffff'; g.beginPath(); g.arc(128, 188, 24, 0, 7); g.fill(); }],
  effaceur: [0.15, (g) => { g.fillStyle = '#c8803f'; g.beginPath(); g.roundRect(24, 60, 208, 70, 20); g.fill(); g.stroke(); g.fillStyle = '#4a4468'; g.beginPath(); g.roundRect(34, 128, 188, 56, 10); g.fill(); g.stroke(); g.fillStyle = '#ffffff'; g.fillRect(46, 168, 164, 12); }],   // effaceur du tableau
  pigeon: [0.40, (g) => { const e = (x, y, a, b, c, r = 0) => { g.fillStyle = c; g.beginPath(); g.ellipse(x, y, a, b, r, 0, 7); g.fill(); g.stroke(); };
          g.strokeStyle = '#ff8a3a'; g.lineWidth = 9; for (const x of [108, 148]) { g.beginPath(); g.moveTo(x, 222); g.lineTo(x, 246); g.stroke(); } g.strokeStyle = INK_;
          e(128, 178, 62, 54, '#8f9cc8'); e(128, 192, 38, 34, '#c4cdec'); e(70, 176, 18, 42, '#6a78ac', 0.25); e(186, 176, 18, 42, '#6a78ac', -0.25); g.fillStyle = '#5fc0a0'; g.beginPath(); g.roundRect(94, 118, 68, 22, 11); g.fill(); g.stroke();
          e(128, 88, 50, 46, '#8f9cc8'); e(108, 86, 14, 17, '#ffffff'); e(148, 86, 14, 17, '#ffffff'); g.fillStyle = INK_; for (const x of [111, 145]) { g.beginPath(); g.arc(x, 88, 7, 0, 7); g.fill(); }
          g.fillStyle = '#ffb21e'; g.beginPath(); g.moveTo(112, 106); g.quadraticCurveTo(128, 98, 144, 106); g.quadraticCurveTo(128, 130, 112, 106); g.closePath(); g.lineWidth = 6; g.fill(); g.stroke(); g.lineWidth = 9;
          g.fillStyle = '#3f7ac8'; g.beginPath(); g.moveTo(80, 62); g.quadraticCurveTo(84, 14, 128, 14); g.quadraticCurveTo(172, 14, 176, 62); g.closePath(); g.fill(); g.stroke(); g.beginPath(); g.roundRect(120, 50, 92, 18, 9); g.fill(); g.stroke(); }],
  facture: [0.30, (g) => { g.fillStyle = '#fffdf4'; g.fillRect(44, 14, 168, 230); g.strokeRect(44, 14, 168, 230); g.fillStyle = '#e8203a'; g.fillRect(49, 19, 158, 48); g.fillStyle = '#ffffff'; g.font = '900 32px sans-serif'; g.textAlign = 'center'; g.fillText('FACTURE', 128, 54);
          g.fillStyle = '#9aa0b4'; for (let y = 88; y < 170; y += 20) g.fillRect(62, y, y % 40 ? 132 : 96, 7); g.fillStyle = '#e8203a'; g.font = '900 44px sans-serif'; g.fillText('312 €', 128, 222); }],
  // 22/12 « secrets » : yaourt entamé avec sa cuillère, ticket de Loto gagnant
  yaourt: [0.22, (g) => { g.strokeStyle = '#8a92a8'; g.lineWidth = 14; g.beginPath(); g.moveTo(150, 120); g.lineTo(204, 18); g.stroke(); g.strokeStyle = INK_; g.lineWidth = 9;
          g.fillStyle = '#ffffff'; g.beginPath(); g.moveTo(52, 84); g.lineTo(204, 84); g.lineTo(186, 242); g.lineTo(70, 242); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#ff6fa0'; g.beginPath(); g.moveTo(58, 134); g.lineTo(198, 134); g.lineTo(190, 200); g.lineTo(66, 200); g.closePath(); g.fill(); g.stroke();
          g.fillStyle = '#ffd6e4'; g.beginPath(); g.ellipse(128, 84, 78, 20, 0, 0, 7); g.fill(); g.stroke(); g.fillStyle = '#e8203a'; g.beginPath(); g.arc(128, 168, 17, 0, 7); g.fill(); }],
  piment: [0.30, (g) => { g.fillStyle = '#e8203a'; g.beginPath(); g.moveTo(108, 238); g.bezierCurveTo(60, 190, 78, 100, 118, 66); g.bezierCurveTo(150, 52, 176, 76, 168, 108); g.bezierCurveTo(156, 160, 158, 200, 108, 238); g.closePath(); g.fill(); g.stroke();
          g.lineWidth = 8; g.strokeStyle = '#ff9aa8'; g.beginPath(); g.moveTo(104, 172); g.quadraticCurveTo(100, 128, 122, 98); g.stroke(); g.strokeStyle = INK_; g.lineWidth = 9; g.fillStyle = '#5cc04a'; g.beginPath(); g.moveTo(100, 78); g.quadraticCurveTo(140, 30, 184, 84); g.quadraticCurveTo(142, 66, 100, 78); g.fill(); g.stroke(); g.lineWidth = 16; g.beginPath(); g.moveTo(146, 52); g.quadraticCurveTo(150, 22, 184, 16); g.stroke(); g.lineWidth = 6; g.strokeStyle = '#5cc04a'; g.stroke(); }],
  bonbon: [0.24, (g) => { g.fillStyle = '#ff5a9a'; for (const k of [-1, 1]) { g.beginPath(); g.moveTo(128 + k * 58, 128); g.lineTo(128 + k * 118, 76); g.lineTo(128 + k * 104, 128); g.lineTo(128 + k * 118, 180); g.closePath(); g.fill(); g.stroke(); }   // 29/12 bonbon
          g.beginPath(); g.arc(128, 128, 68, 0, 7); g.fill(); g.save(); g.clip(); g.strokeStyle = '#ffffff'; g.lineWidth = 17; for (const x of [70, 116, 162, 208]) { g.beginPath(); g.moveTo(x, 40); g.lineTo(x - 40, 216); g.stroke(); } g.restore(); g.strokeStyle = INK_; g.lineWidth = 11; g.beginPath(); g.arc(128, 128, 68, 0, 7); g.stroke(); }],
  cine: [0.40, (g) => { for (const [a, x, y, c] of [[-0.22, 104, 130, '#ffb21e'], [0.16, 150, 124, '#ff5a6e']]) { g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = c; g.beginPath(); g.roundRect(-46, -104, 92, 208, 12); g.fill(); g.stroke();   // 29/12 deux places de cinéma
          g.fillStyle = '#ffffff'; g.beginPath(); g.moveTo(-14, -56); g.lineTo(22, -34); g.lineTo(-14, -12); g.closePath(); g.fill(); g.font = 'bold 34px Fredoka, sans-serif'; g.textAlign = 'center'; g.fillText('CINÉ', 0, 44); g.fillRect(-28, 62, 56, 9); g.restore(); } }],
  // 23/12 longue « dernier humain » : laisse raide avec un collier vide (aucun chien), détecteur d'humains (en marche / en panne), pinceau de peinture grise, passoire
  laisse: [1.15, (g) => { g.lineWidth = 7; g.strokeStyle = INK_; const l = () => { g.beginPath(); g.moveTo(41, 128); g.bezierCurveTo(70, 160, 104, 196, 139, 217); g.stroke(); }; l(); g.lineWidth = 3.6; g.strokeStyle = '#ff4a6a'; l();
          const c = (w, s) => { g.lineWidth = w; g.strokeStyle = s; g.beginPath(); g.ellipse(154, 223, 16, 11, 0.25, 0, 7); g.stroke(); }; c(9, INK_); c(5, '#ff4a6a'); g.lineWidth = 2.2; g.strokeStyle = INK_; g.fillStyle = '#ffd23a'; g.beginPath(); g.arc(158, 239, 5.5, 0, 7); g.fill(); g.stroke(); }, 800],
  detecteur: [0.40, (g) => DETECT(g, 0)], detecteur_x: [0.40, (g) => { DETECT(g, 1); g.fillStyle = '#ffffff'; g.font = '900 25px sans-serif'; g.textAlign = 'center'; g.fillText('PANNE', 106, 111); }],
  pinceau: [0.34, (g) => { g.fillStyle = '#ffb21e'; g.beginPath(); g.roundRect(114, 122, 28, 122, 13); g.fill(); g.stroke(); g.fillStyle = '#e4e9f2'; g.beginPath(); g.roundRect(94, 86, 68, 42, 6); g.fill(); g.stroke();
          g.fillStyle = '#aeb8cc'; g.beginPath(); g.moveTo(94, 88); g.quadraticCurveTo(88, 40, 104, 14); g.lineTo(122, 26); g.lineTo(136, 8); g.lineTo(156, 24); g.quadraticCurveTo(168, 50, 162, 88); g.closePath(); g.fill(); g.stroke(); g.beginPath(); g.ellipse(176, 74, 8, 13, 0, 0, 7); g.fill(); g.stroke(); }],
  passoire: [0.42, (g) => { for (const s of [-1, 1]) { g.lineWidth = 16; g.strokeStyle = INK_; g.beginPath(); g.ellipse(128 + s * 100, 116, 20, 14, 0, 0, 7); g.stroke(); g.lineWidth = 7; g.strokeStyle = '#9aa6bc'; g.stroke(); } g.lineWidth = 9; g.strokeStyle = INK_;
          g.fillStyle = '#b9c4d6'; g.beginPath(); g.moveTo(30, 108); g.bezierCurveTo(34, 250, 222, 250, 226, 108); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#e4eaf4'; g.beginPath(); g.ellipse(128, 108, 98, 22, 0, 0, 7); g.fill(); g.stroke();
          g.fillStyle = '#4c5670'; for (let r = 0; r < 3; r++) for (let i = -3 + (r > 1 ? 1 : 0); i <= 3 - (r > 1 ? 1 : 0); i++) { g.beginPath(); g.arc(128 + i * (24 - r * 2) + (r % 2) * 9, 150 + r * 24, 5.5, 0, 7); g.fill(); } }],
  // 24/12 longue « dernier humain », chapitres 2 à 5 : pile à la fraise, machine à compter (compteur1/2/3), clé, brosse à dents, cahier trempé, tampon, petits pois, réveil, soupe, câble, boulons chauds, rapport
  pile: [0.16, (g) => { g.fillStyle = '#d8dce8'; g.beginPath(); g.roundRect(108, 10, 40, 30, 6); g.fill(); g.stroke(); g.fillStyle = '#ff5a7a'; g.beginPath(); g.roundRect(70, 34, 116, 206, 18); g.fill(); g.stroke(); g.fillStyle = '#2b3350'; g.beginPath(); g.roundRect(70, 146, 116, 94, 18); g.fill(); g.stroke();
          g.fillStyle = '#ffffff'; g.beginPath(); g.moveTo(128, 122); g.bezierCurveTo(88, 98, 100, 62, 128, 74); g.bezierCurveTo(156, 62, 168, 98, 128, 122); g.fill(); g.fillStyle = '#3fae5a'; g.beginPath(); g.ellipse(128, 70, 20, 8, 0, 0, 7); g.fill(); g.fillStyle = '#ffd23a'; g.beginPath(); g.moveTo(136, 158); g.lineTo(108, 198); g.lineTo(126, 198); g.lineTo(118, 230); g.lineTo(150, 188); g.lineTo(131, 188); g.closePath(); g.fill(); }],
  compteur1: [0.42, (g) => COMPTEUR(g, 1), undefined, 0.45], compteur2: [0.42, (g) => COMPTEUR(g, 2), undefined, 0.45], compteur3: [0.42, (g) => COMPTEUR(g, 3), undefined, 0.45],
  cle: [0.18, (g) => { g.lineWidth = 34; g.beginPath(); g.arc(128, 62, 34, 0, 7); g.stroke(); g.lineWidth = 17; g.strokeStyle = '#ffc62e'; g.stroke(); g.strokeStyle = INK_; g.lineWidth = 9; g.fillStyle = '#ffc62e'; g.beginPath(); g.moveTo(118, 100); g.lineTo(138, 100); g.lineTo(138, 178); g.lineTo(168, 178); g.lineTo(168, 198); g.lineTo(138, 198); g.lineTo(138, 212); g.lineTo(162, 212); g.lineTo(162, 232); g.lineTo(118, 232); g.closePath(); g.fill(); g.stroke(); }],
  brosse: [0.30, (g) => { g.fillStyle = '#ff5a8a'; g.beginPath(); g.roundRect(114, 70, 28, 178, 12); g.fill(); g.stroke(); g.beginPath(); g.roundRect(110, 8, 34, 74, 12); g.fill(); g.stroke(); g.fillStyle = '#ffffff'; g.beginPath(); g.roundRect(62, 14, 50, 60, 5); g.fill(); g.stroke(); g.fillStyle = '#8fe0ff'; g.fillRect(66, 34, 42, 20); g.lineWidth = 4; for (const y of [30, 44, 58]) { g.beginPath(); g.moveTo(64, y); g.lineTo(108, y); g.stroke(); } }],
  feuille: [0.30, (g) => { g.fillStyle = '#fffdf4'; g.beginPath(); g.roundRect(44, 16, 168, 224, 8); g.fill(); g.stroke(); g.fillStyle = '#9aa0b4'; for (let y = 52; y < 210; y += 26) g.fillRect(66, y, 124 - (y % 3) * 14, 8); g.fillStyle = '#8f9cba'; for (const [x, y, r] of [[98, 96, 17], [150, 140, 23], [116, 186, 13]]) { g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.beginPath(); g.moveTo(x - r * 0.4, y); g.lineTo(x, y + r * 2.2); g.lineTo(x + r * 0.4, y); g.fill(); } }],
  fiche: [0.30, (g) => { g.fillStyle = '#fffdf4'; g.beginPath(); g.roundRect(44, 16, 168, 224, 8); g.fill(); g.stroke(); g.fillStyle = '#5ac8e8'; g.fillRect(50, 22, 156, 34); g.fillStyle = '#9aa0b4'; for (const y of [76, 100, 124]) g.fillRect(66, y, 124, 8); g.save(); g.translate(128, 182); g.rotate(-0.16); g.strokeStyle = '#e8203a'; g.lineWidth = 9; g.beginPath(); g.roundRect(-66, -28, 132, 56, 8); g.stroke(); g.fillStyle = '#e8203a'; g.font = '900 44px Fredoka, sans-serif'; g.textAlign = 'center'; g.fillText('BON', 0, 16); g.restore(); }],
  tampon: [0.22, (g) => { g.fillStyle = '#8a4e28'; g.beginPath(); g.arc(128, 60, 42, 0, 7); g.fill(); g.stroke(); g.beginPath(); g.moveTo(110, 92); g.lineTo(146, 92); g.lineTo(156, 172); g.lineTo(100, 172); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#2b3350'; g.beginPath(); g.roundRect(56, 170, 144, 44, 10); g.fill(); g.stroke(); g.fillStyle = '#e8203a'; g.fillRect(66, 212, 124, 16); }],
  pois: [0.40, (g) => { g.fillStyle = '#4ab85e'; g.beginPath(); g.moveTo(52, 34); g.quadraticCurveTo(128, 16, 204, 34); g.quadraticCurveTo(222, 140, 206, 238); g.quadraticCurveTo(128, 252, 50, 238); g.quadraticCurveTo(34, 140, 52, 34); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#fffdf2'; g.beginPath(); g.roundRect(62, 62, 132, 66, 12); g.fill(); g.lineWidth = 6; g.stroke(); g.fillStyle = '#1f7a3a'; g.font = '900 40px Fredoka, sans-serif'; g.textAlign = 'center'; g.fillText('POIS', 128, 90 + 20);
          for (const [x, y] of [[92, 164], [128, 156], [164, 166], [108, 196], [146, 200], [180, 200], [78, 204]]) { g.fillStyle = '#b8f07a'; g.beginPath(); g.arc(x, y, 17, 0, 7); g.fill(); g.stroke(); } g.fillStyle = 'rgba(255,255,255,.75)'; for (const [x, y] of [[64, 48], [186, 52], [200, 150], [58, 226]]) { g.beginPath(); g.arc(x, y, 9, 0, 7); g.fill(); } }],
  soupe: [0.32, (g) => { g.fillStyle = '#ffffff'; g.beginPath(); g.moveTo(24, 128); g.quadraticCurveTo(40, 236, 128, 236); g.quadraticCurveTo(216, 236, 232, 128); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#ff9a2e'; g.beginPath(); g.ellipse(128, 128, 104, 26, 0, 0, 7); g.fill(); g.stroke(); g.lineWidth = 9; g.strokeStyle = '#ffffff'; for (const x of [92, 130, 168]) { g.beginPath(); g.moveTo(x, 96); g.bezierCurveTo(x - 18, 74, x + 18, 56, x, 28); g.stroke(); } }],
  cable: [0.34, (g) => { g.lineWidth = 22; g.beginPath(); g.moveTo(128, 96); g.bezierCurveTo(120, 170, 190, 170, 170, 250); g.stroke(); g.lineWidth = 11; g.strokeStyle = '#ffc62e'; g.stroke(); g.strokeStyle = INK_; g.lineWidth = 9; g.fillStyle = '#d8dce8'; for (const x of [106, 138]) { g.fillRect(x, 6, 12, 40); g.strokeRect(x, 6, 12, 40); } g.fillStyle = '#ff7a6a'; g.beginPath(); g.roundRect(84, 40, 88, 64, 18); g.fill(); g.stroke(); }],
  boulons: [0.30, (g) => { g.fillStyle = '#fff6e4'; g.beginPath(); g.moveTo(52, 96); g.lineTo(204, 96); g.lineTo(188, 246); g.lineTo(68, 246); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#e8503a'; g.fillRect(70, 150, 116, 20); for (const [x, y, a, c] of [[92, 78, -0.3, '#b4bdd4'], [160, 74, 0.35, '#ffc62e'], [126, 52, 0.05, '#b4bdd4']]) { g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = c; g.beginPath(); for (let i = 0; i < 6; i++) g[i ? 'lineTo' : 'moveTo'](30 * Math.cos(i * Math.PI / 3), 26 * Math.sin(i * Math.PI / 3)); g.closePath(); g.fill(); g.stroke(); g.fillRect(-10, 24, 20, 34); g.strokeRect(-10, 24, 20, 34); g.restore(); } }],
  billet_train: [0.24, (g) => { g.fillStyle = '#ffd23a'; g.beginPath(); g.roundRect(14, 72, 228, 116, 12); g.fill(); g.stroke(); g.fillStyle = INK_; g.font = '900 34px Fredoka, sans-serif'; g.textAlign = 'center'; g.fillText("N'IMPORTE", 128, 122); g.fillText('OÙ', 128, 162); g.fillStyle = '#ffffff'; for (const x of [14, 242]) { g.beginPath(); g.arc(x, 130, 13, 0, 7); g.fill(); g.stroke(); } }],
  billet_londres: [0.24, (g) => { g.fillStyle = '#ffd23a'; g.beginPath(); g.roundRect(14, 72, 228, 116, 12); g.fill(); g.stroke(); g.fillStyle = INK_; g.font = '900 36px Fredoka, sans-serif'; g.textAlign = 'center'; g.fillText('LONDRES', 128, 122); g.fillText('21 H', 128, 164); g.fillStyle = '#ffffff'; for (const x of [14, 242]) { g.beginPath(); g.arc(x, 130, 13, 0, 7); g.fill(); g.stroke(); } }],   // 27/12 le train du grand frère
  basket: [0.27, (g) => { g.fillStyle = '#ff8a2e'; g.beginPath(); g.arc(128, 128, 104, 0, 7); g.fill(); g.stroke(); g.lineWidth = 8;   // 28/12 ballon de basket
          g.beginPath(); g.moveTo(24, 128); g.lineTo(232, 128); g.moveTo(128, 24); g.lineTo(128, 232); g.stroke();
          for (const k of [-1, 1]) { g.beginPath(); g.moveTo(128 + k * 76, 58); g.quadraticCurveTo(128 + k * 22, 128, 128 + k * 76, 198); g.stroke(); }
          g.fillStyle = 'rgba(255,255,255,.45)'; g.beginPath(); g.ellipse(88, 72, 22, 12, -0.7, 0, 7); g.fill(); g.lineWidth = 9; }],
  pain: [0.52, (g) => { g.fillStyle = '#e8a04a'; g.beginPath(); g.roundRect(100, 8, 52, 176, 26); g.fill(); g.stroke(); g.lineWidth = 8; g.strokeStyle = '#ffe6b0';   // 28/12 baguette dans son sachet
          for (const y of [44, 78, 112]) { g.beginPath(); g.moveTo(112, y + 10); g.lineTo(140, y - 10); g.stroke(); } g.strokeStyle = INK_; g.lineWidth = 9;
          g.fillStyle = '#fff6e4'; g.beginPath(); g.moveTo(86, 128); g.lineTo(166, 128); g.lineTo(158, 246); g.lineTo(94, 246); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#2f8f86'; g.fillRect(96, 172, 62, 26); }],
  coupe: [0.34, (g) => { const or = '#ffc62e', f = '#e09a10';   // 27/12 trophée doré (champion)
          g.lineWidth = 14; for (const k of [-1, 1]) { g.beginPath(); g.moveTo(128 + k * 58, 44); g.bezierCurveTo(128 + k * 122, 40, 128 + k * 112, 122, 128 + k * 40, 120); g.strokeStyle = INK_; g.lineWidth = 22; g.stroke(); g.strokeStyle = or; g.lineWidth = 9; g.stroke(); }
          g.strokeStyle = INK_; g.lineWidth = 9; g.fillStyle = or; g.beginPath(); g.moveTo(64, 24); g.lineTo(192, 24); g.bezierCurveTo(192, 110, 168, 146, 140, 154); g.lineTo(140, 192); g.lineTo(116, 192); g.lineTo(116, 154); g.bezierCurveTo(88, 146, 64, 110, 64, 24); g.closePath(); g.fill(); g.stroke();
          g.fillStyle = f; g.beginPath(); g.roundRect(84, 190, 88, 26, 6); g.fill(); g.stroke(); g.fillStyle = '#8a4e28'; g.beginPath(); g.roundRect(70, 214, 116, 28, 6); g.fill(); g.stroke();
          g.fillStyle = '#fff6d0'; g.fillRect(82, 40, 12, 54); g.fillStyle = '#ffffff'; g.font = 'bold 66px sans-serif'; g.textAlign = 'center'; g.lineWidth = 7; g.strokeText('1', 132, 106); g.fillText('1', 132, 106); g.textAlign = 'left'; }],
  verre: [0.24, (g) => { g.fillStyle = '#e4f6ff'; g.beginPath(); g.moveTo(62, 40); g.lineTo(194, 40); g.lineTo(178, 240); g.lineTo(78, 240); g.closePath(); g.fill(); g.fillStyle = '#4fb4ff'; g.beginPath(); g.moveTo(68, 96); g.quadraticCurveTo(98, 82, 128, 96); g.quadraticCurveTo(158, 110, 189, 96); g.lineTo(178, 240); g.lineTo(78, 240); g.closePath(); g.fill();
          g.beginPath(); g.moveTo(62, 40); g.lineTo(194, 40); g.lineTo(178, 240); g.lineTo(78, 240); g.closePath(); g.stroke(); g.strokeStyle = '#ffffff'; g.lineWidth = 9; g.beginPath(); g.moveTo(88, 66); g.lineTo(98, 200); g.stroke(); }],
  // 29/12 le même verre au sirop de fraise
  sirop: [0.24, (g) => { g.fillStyle = '#ffe4ea'; g.beginPath(); g.moveTo(62, 40); g.lineTo(194, 40); g.lineTo(178, 240); g.lineTo(78, 240); g.closePath(); g.fill(); g.fillStyle = '#ff4a6a'; g.beginPath(); g.moveTo(68, 96); g.quadraticCurveTo(98, 82, 128, 96); g.quadraticCurveTo(158, 110, 189, 96); g.lineTo(178, 240); g.lineTo(78, 240); g.closePath(); g.fill();
          g.beginPath(); g.moveTo(62, 40); g.lineTo(194, 40); g.lineTo(178, 240); g.lineTo(78, 240); g.closePath(); g.stroke(); g.strokeStyle = '#ffffff'; g.lineWidth = 9; g.beginPath(); g.moveTo(88, 66); g.lineTo(98, 200); g.stroke(); }],
  loto: [0.40, (g) => { g.fillStyle = '#fffaf0'; g.beginPath(); g.roundRect(12, 56, 232, 150, 12); g.fill(); g.stroke(); g.fillStyle = '#ffc21e'; g.fillRect(17, 61, 222, 44); g.fillStyle = INK_; g.font = '900 38px sans-serif'; g.textAlign = 'center'; g.fillText('LOTO', 128, 97);
          for (const [i, n] of [7, 12, 25, 31, 49].entries()) { g.lineWidth = 5; g.fillStyle = '#3f8cff'; g.beginPath(); g.arc(44 + i * 42, 134, 18, 0, 7); g.fill(); g.stroke(); g.fillStyle = '#ffffff'; g.font = '900 20px sans-serif'; g.fillText(n, 44 + i * 42, 141); } g.lineWidth = 9;
          g.fillStyle = '#e8203a'; g.font = '900 38px sans-serif'; g.fillText('GAGNÉ !', 128, 194); }],
  liasse: [0.26, liasse('100')], liasse50: [0.26, liasse('50')],   // quatre billets : 400 € ou 200 €
  billet: [0.12, (g) => { g.fillStyle = '#f4f0dc'; g.fillRect(40, 150, 176, 90); g.strokeRect(40, 150, 176, 90); g.fillStyle = '#d85a3a'; g.fillRect(52, 162, 60, 18); g.fillStyle = '#9aa0b4'; g.fillRect(52, 196, 150, 8); g.fillRect(52, 214, 110, 8); }],
};
const CACHE_ = new Map();
const TEXTES = new Set(Object.keys(SPR).filter((k) => ['fillText', 'COMPTEUR('].some((m) => String(SPR[k][1]).includes(m))));
// « nom_m » = même objet dessiné en miroir : à demander quand la carte du perso est retournée (il regarde à gauche), pour que le texte reste lisible.
window.__propSprite = { has: (n) => n.replace(/_m$/, '') in SPR, get(n) {
  if (n.endsWith('_m') && !(n in SPR) && !CACHE_.has(n)) { const b = this.get(n.slice(0, -2)); if (!b) return null; const c = document.createElement('canvas'); c.width = b.img.width; c.height = b.img.height; const h = c.getContext('2d'); h.translate(c.width, 0); h.scale(-1, 1); h.drawImage(b.img, 0, 0); CACHE_.set(n, { ...b, img: c }); }
  if (CACHE_.has(n)) return CACHE_.get(n); if (!(n in SPR)) return null;
  const r = SPR[n][2] ? 4 : 1, cv = document.createElement('canvas'); cv.width = cv.height = 256 * r; const g = cv.getContext('2d'); g.scale(r, r);   // 3e valeur = taille max en px de dessin (objet plus grand que le perso, ex. laisse)
  g.strokeStyle = INK_; g.lineWidth = 9; g.lineJoin = 'round'; g.lineCap = 'round'; SPR[n][1](g);
  const o = { img: cv, w: SPR[n][0], h: SPR[n][0], max: SPR[n][2], bord: SPR[n][3] }; CACHE_.set(n, o); return o; } };
`;

const LIB = path.join(__dirname, '..', '..', 'etsi', 'anim3d', 'lib', 'toi2d.js');

async function main() {
  const [cfgPath, out] = process.argv.slice(2);
  const cfg = JSON.parse(fs.readFileSync(cfgPath, 'utf8'));
  const fps = cfg.fps || 24, n = Math.round((cfg.duree || 2) * fps), K = cfg.echelle || 2;
  // marge de chaque côté du perso (600 px de dessin) : un bras tendu ou un objet tenu loin ne doit jamais être coupé par le bord de la carte
  // 28/12 un seul doigt levé face caméra peut passer pour un doigt d'honneur avec nos mains : geste interdit ("doigt_ok": true pour refaire un ancien Short)
  for (const P of cfg.persos) { const m = JSON.stringify([P.geste, P.bras_g, P.bras_d] ?? '').match(/"(index_haut|chut)"/);
    if (m && !cfg.doigt_ok) throw new Error(`${P.nom} : geste "${m[1]}" interdit (doigt levé face caméra), prendre "paume", "coeur" ou "hausse"`); }
  const M = cfg.marge ?? 250;
  const src = fs.readFileSync(LIB, 'utf8').replace(/^export /gm, '');
  const b = await chromium.launch(); const p = await b.newPage();
  await p.setContent(`<canvas id=c width=${(600 + 2 * M) * K} height=${1000 * K}></canvas>`);
  // 21/12 relief façon TOI (ombres douces froides, gants qui tournent) ; "relief": false pour l'ancien rendu en aplats
  await p.addScriptTag({ content: `globalThis.__toiSoft = ${cfg.relief !== false};\n` + SPRITES_JS + src + require('./chien_toi.js') + `
  const POSES = ${JSON.stringify(POSES)}; const FORMES = ${JSON.stringify(FORMES)}; const GESTES = ${JSON.stringify(GESTES)};
  const JAMBES = ${JSON.stringify(JAMBES)}; const DEDUIT = ${JSON.stringify(DEDUIT)}; const DEDUIT_EXPR = ${JSON.stringify(DEDUIT_EXPR)};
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
    if (P.type === 'chien') { dessinerChien(g, P, f, fps); return cv.toDataURL('image/png'); }
    const t = f / fps, sd = P.graine || 1;
    const micro = (k) => Math.sin(t * 3.1 + k + sd) * 0.012;   // la pose tient mais vit
    const joue = dans(P.joue, t);   // joue du piano / tape au clavier : les mains sautillent vite, chacune à son rythme
    const bras = (keys, k) => { keys = keys || [[0, 'repos']]; const a = suite(keys, t, fps);
      const jx = joue ? Math.sin(t * 19 + k * 2.1) * 0.06 : 0, jy = joue ? Math.max(0, Math.sin(t * 23 + k)) * -0.05 : 0;
      const nom = at(keys, t, 'repos'), fo = typeof nom === 'string' && FORMES[nom] || ['', 0];
      return [a[0], a[1] + micro(k), a[2] + micro(k + 1) + jx, a[3] + micro(k + 2) + jy, fo[2] ?? 1, fo[1], null, fo[0] || null]; };
    if (P.geste && !P._geste) {   // gestes à deux bras → clés de chaque bras
      P._geste = 1; const duo = (n) => GESTES[n] || (Array.isArray(n) && n.length === 2 ? n : [n, n]);   // ["repos", "gobelet"] ou [[4 nombres], [4 nombres]] = une pose par bras
      P.bras_g = P.geste.map(([t0, n]) => [t0, duo(n)[0]]); P.bras_d = P.geste.map(([t0, n]) => [t0, duo(n)[1]]); }
    if (P.jambes === undefined && !P._jambes) {   // posture déduite : expression forte d'abord, puis le geste
      const ts = [...new Set([0, ...[P.geste, P.bras_g, P.bras_d, P.expr].flatMap(k => (k || []).map(e => e[0]))])].sort((a, c) => a - c);
      const cle = (D, n) => Object.keys(D).find(k => D[k].includes(n));
      P._jambes = ts.map(u => { const gs = [at(P.geste, u), at(P.bras_d, u), at(P.bras_g, u)];
        return [u, cle(DEDUIT_EXPR, at(P.expr, u)) || gs.map(n => cle(DEDUIT, n)).find(Boolean) || 'droit']; }).filter((e, i, a) => !i || a[i - 1][1] !== e[1]); }
    const jk = P.jambes === false ? null : (P.jambes || P._jambes);
    let g_ = bras(P.bras_g, 1), d_ = bras(P.bras_d, 4);
    if (dans(P.applaudit, t)) {   // applaudit : les deux mains se rejoignent ~4 fois par seconde
      const k = 0.5 + 0.5 * Math.sin(t * Math.PI * 2 * 3.6 + sd), a = L(POSES.clap_a, POSES.clap_b, k);
      g_ = [a[0], a[1], a[2], a[3], 1, 0]; d_ = [a[0], a[1], a[2], a[3], 1, 0]; }
    const cours = P.marche >= 2.5 && (!P.marche_t || dans(P.marche_t, t));   // ≥ 2,5 pas/s = il COURT : grandes foulées, buste en avant, coudes pliés qui pompent
    if (cours) { const s_ = Math.sin(t * P.marche * Math.PI * 2), a = (k) => [0.10 + 0.22 * k, 0.40, 0.22 + 0.38 * k, 0.22 - 0.26 * k, 1, 1]; g_ = a(-s_); d_ = a(s_); }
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
      browLift: dans(P.sourcils, t) ? -6 : 0, sleep: dans(P.dort, t), headTilt: 3 * Math.sin(t * 1.7 + sd) + (bpm ? 7 * Math.sin(ph) : 0), tilt: 1.5 * Math.sin(t * 1.3 + sd * 2) + (bpm ? 1.5 * Math.sin(ph / 2) : 0),
      look: o_ && kO >= 0.06 ? 1 : (P.yeux || 0) };
    let legs, bendJ = 0;
    if (jk && P.mode !== 'sit') {
      const v = suite(jk.map(([u, n]) => [u, typeof n === 'string' ? JAMBES[n] || JAMBES.droit : n]), t, fps), nj = at(jk, t, 'droit'), t0 = jk.filter(e => e[0] <= t).slice(-1)[0]?.[0] || 0;
      legs = { plie: Math.max(0, v[0] + 0.03 * Math.sin(t * 2.2 + sd)), decal: v[2] + 5 * Math.sin(t * 0.9 + sd * 2), ecart: v[3] }; bendJ = v[1] + 0.8 * Math.sin(t * 1.4 + sd);
      if (marche) { legs = { plie: 0, decal: 0, ecart: 1 }; bendJ = 5; }
      if (cours) { legs = { plie: 0.22, decal: 0, ecart: 1, foulee: 1.45 }; bendJ = 15; }
      if (nj === 'saute') { const u = ((t - t0) / 0.5) % 1, h = Math.max(0, Math.sin((u - 0.22) / 0.56 * Math.PI)) * (u > 0.22 && u < 0.78 ? 1 : 0);   // saute de joie : s'accroupit, s'envole, retombe en pliant
        legs.plie = h > 0 ? 0.05 : 0.5 * Math.sin(Math.PI * (u >= 0.78 ? (u - 0.78) / 0.44 : 0.5 + u / 0.44)); g.translate(0, -h * 46); }
      if (nj === 'danse') { const w = (t - t0) * Math.PI * 2 * (P.rythme || 110) / 120; legs.decal = 22 * Math.sin(w); legs.plie = 0.18 + 0.16 * Math.abs(Math.cos(w)); bendJ = -5 * Math.sin(w); }
    }
    if (bob) g.translate(0, bob);
    const cligne = ((t + sd * 0.37) % 2.3) < 0.12;
    // téléphone : qui filme montre l'écran allumé, sinon on voit le dos (bloc photo en haut) ; toujours droit dans le gant
    const tel = (h, keys) => h !== 'phone' ? h : (at(keys, t, 'repos') === 'filme' ? 'tel_filme' : 'tel');
    const tient = at(P.tient_t, t, P.tient);   // tient_t : [[t, [g, d]], …] l'objet change de main (passé de main à main)
    // carte retournée (il regarde à gauche) : un objet avec du texte est dessiné en miroir, donc il se lit toujours à l'endroit
    const sens = P.sens ? P.sens[Math.min(f, P.sens.length - 1)] : 0, lisible = (h) => { if (!h || !sens) return h; const b = h.replace(/_m$/, ''); return b !== h || TEXTES.has(b) ? (sens < 0 ? b + '_m' : b) : h; };
    const held = tient ? [lisible(tel(tient[0], P.bras_g)), lisible(tel(tient[1], P.bras_d))] : [null, null];
    const at_ = P.atteint ? P.atteint[Math.min(f, P.atteint.length - 1)] : null;   // Cartes.atteindre : la main va à un point précis
    const reach = at_ ? { i: at_[0], x: at_[1], y: at_[2] - bob, w: at_[3], pose: at_[4] === 1 } : undefined;   // pose : main POSÉE (épaule, bras) : coude levé, doigts qui retombent
    const x_ = P.coule ? Object.assign({}, P.x, { coule: P.coule.filter(([a, c]) => t >= a && t < c).map(([a]) => t - a)[0] }) : Object.assign({}, P.x);   // coule : [[t0, t1]] la peinture du front dégouline
    if (P.x_t) Object.assign(x_, at(P.x_t, t, {}));   // x_t : [[t, {détail: valeur}], …] un détail du dessin change dans le temps (boutons du manteau fermés un par un)
    if (x_.collier && sens < 0) x_.collier = x_.collier.replace(/_m$/, '') + '_m';   // le numéro de la clé se lit toujours à l'endroit
    drawTOI(g, P.o || {}, x_, pose2, Object.assign({ t, seed: sd, white: true, back: dosO, turn: tn,
      bodyTurn: bt, blink: cligne ? 1 : 0, held, reach, legs, bend: bendJ, armPose: s => s < 0 ? g_ : d_ }, P.opts || {}));
    return cv.toDataURL('image/png');
  };` });
  const seules = process.env.IMAGES ? new Set(process.env.IMAGES.split(',').map(Number)) : null;
  for (const P of cfg.persos) for (const [u, n] of P.geste || []) {   // un nom de geste mal écrit : message clair, avant de dessiner
    const bras = Array.isArray(n) ? n : GESTES[n] || [n], faux = bras.filter((b) => typeof b === 'string' && !POSES[b]);
    if (faux.length || (typeof n === 'string' && !GESTES[n] && !POSES[n])) throw new Error(`${P.nom} à ${u} s : geste inconnu ${JSON.stringify(n)} (deux bras : ${Object.keys(GESTES).join(', ')} ; un par bras : ${Object.keys(POSES).join(', ')})`);
  }
  for (const P of cfg.persos) {
    const dir = path.join(out, P.nom); fs.mkdirSync(dir, { recursive: true });
    for (let f = 0; f < n; f++) {
      if (seules && !seules.has(f + 1)) continue;   // IMAGES=50,51,… : une machine de rendu ne dessine que SES images
      const d = await p.evaluate(([P, f, fps]) => window.render(P, f, fps), [P, f, fps]);
      fs.writeFileSync(path.join(dir, String(f + 1).padStart(4, '0') + '.png'), Buffer.from(d.split(',')[1], 'base64'));
      const bord = await p.evaluate(() => { const c = document.getElementById('c'), g = c.getContext('2d'), w = c.width, h = c.height;
        const a = (x, y, W, H) => g.getImageData(x, y, W, H).data.some((v, i) => i % 4 === 3 && v > 8);
        return a(0, 0, 2, h) || a(w - 2, 0, 2, h) || a(0, 0, w, 2); });
      if (bord) console.warn(`ATTENTION ${P.nom} image ${f + 1} : le dessin touche le bord de la carte (augmenter "marge")`);
    }
    console.log(P.nom, seules ? [...seules].filter(f => f <= n).length : n, 'images');
  }
  await b.close();
}
main().catch((e) => { console.error(e); process.exit(1); });
