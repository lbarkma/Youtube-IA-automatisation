// Chien 2D façon TOI (24/12), dessiné par cartes_toi.js quand un perso a "type": "chien" (même encre et même relief que les persos).
//   { "nom": "biscuit", "type": "chien", "x": {}, "o": { "poil": "#e39a4a", "clair": "#fff0d8", "collier": "#e8203a" }, "taille": 1,
//     "pose": [[0, "assis"], [2, "debout"], [3, "saute"], [5, "couche"], [6, "patte"]],     // patte = assis, une patte levée
//     "expr": [[0, "content"], [2, "triste"], [4, "surpris"], [5, "dort"], [6, "malin"]], "queue": [[0, 1], [2, 0]],   // queue : 0 = immobile … 2 = très vite
//     "tient_t": [[0, "laisse"], [2, null]],                                                 // dans la gueule : laisse, cle, papier
//     "marche_t": [[1, 2]], "marche": 2, "aboie": [[3, 3.4]] }
// Semelles à y = 975 (comme les persos) ; assis, il fait ≈ 0,75 m de haut avec "taille" 1.
module.exports = `
const dessinerChien = (g, P, f, fps) => {
  const t = f / fps, sd = P.graine || 1, INK = '#2b2470', o = Object.assign({ poil: '#e39a4a', fonce: '#b8692a', clair: '#fff0d8', collier: '#e8203a' }, P.o);
  const at = (keys, u, def) => { let v = def; for (const [k, x] of keys || []) if (u >= k) v = x; return v; }, dans = (rs, u) => (rs || []).some(([a, c]) => u >= a && u < c);
  const depuis = (keys, u) => { let v = 0; for (const [k] of keys || []) if (u >= k) v = k; return u - v; };
  const pose = at(P.pose, t, 'assis'), dt = depuis(P.pose, t), expr = at(P.expr, t, 'content'), vq = at(P.queue, t, expr === 'triste' || expr === 'dort' ? 0 : 1), tient = at(P.tient_t, t, P.tient), marche = P.marche && dans(P.marche_t || [[0, 1e9]], t);
  const O = P.orient ? P.orient[Math.min(f, P.orient.length - 1)] : null, kO = O ? O[0] : 0, tn = kO < .06 ? 0 : Math.min(1, .35 + kO * .8), S = P.taille || 1;
  const cligne = ((t + sd * .53) % 2.7) < .11, aboie = dans(P.aboie, t) ? Math.abs(Math.sin(t * 16)) : 0, res = Math.sin(t * 5 + sd) * 2.5;
  // pose à pose : petit écrasement à l'arrivée
  const e = Math.min(1, dt / .22), rebond = 1 + .07 * Math.sin(e * Math.PI) * (dt < .22 && dt > 0 ? 1 : 0);
  g.translate(300, 975); g.scale(S * (2 - rebond), S * rebond); g.lineJoin = g.lineCap = 'round'; g.strokeStyle = INK;
  const deg = (c, x0, y0, x1, y1, d) => { const q = g.createLinearGradient(x0, y0, x1, y1); q.addColorStop(0, c); q.addColorStop(1, d); return q; };
  const F = (fn, c, w = 9) => { g.beginPath(); fn(g); g.closePath(); g.fillStyle = c; g.fill(); if (w) { g.lineWidth = w; g.strokeStyle = INK; g.stroke(); } };
  const L = (pts, w, c = INK) => { g.beginPath(); g.moveTo(...pts[0]); if (pts.length === 3) g.quadraticCurveTo(...pts[1], ...pts[2]); else for (const p of pts.slice(1)) g.lineTo(...p); g.lineWidth = w; g.strokeStyle = c; g.stroke(); };
  const E = (x, y, a, b, c, w = 9, r = 0) => F(q => q.ellipse(x, y, a, b, r, 0, 7), c, w);
  const membre = (pts, w, c) => { L(pts, w + 18); L(pts, w, c); };            // patte ou queue : trait épais cerné d'encre
  const patte = (x, y, a = 34) => { E(x, y - 17, a, 20, o.clair, 8); for (const k of [-1, 1]) L([[x + k * a * .32, y - 22], [x + k * a * .34, y - 8]], 4.5); };
  const queue = (x, y, s, len = 120) => { const a = vq ? Math.sin(t * (9 + 7 * vq) + sd) * (.30 + .16 * vq) : 0, b = vq ? -1.05 : .75, q = b + a, cx = x + s * Math.cos(q) * len * .55, cy = Math.min(-20, y + Math.sin(q * .7) * len * .55), ex = x + s * Math.cos(q) * len, ey = Math.min(-18, y + Math.sin(q) * len - (vq ? 24 : 0));
    membre([[x, y], [cx, cy], [ex, ey]], 30, o.poil); g.save(); g.beginPath(); g.arc(ex, ey, 26, 0, 7); g.clip(); L([[x, y], [cx, cy], [ex, ey]], 30, o.clair); g.restore(); };
  const tete = (hx, hy, rot = 0) => {
    const dx = tn * 26, bas = expr === 'triste' || expr === 'dort', haut = expr === 'surpris', inc = rot + (expr === 'malin' ? .16 : 0) + .035 * Math.sin(t * 1.9 + sd) + (vq > 1 ? .05 * Math.sin(t * 12) : 0);
    g.save(); g.translate(hx, hy + res * .6); g.rotate(inc);
    const oreille = (s) => { const l = s * (1 - tn * .18 * s), sw = Math.sin(t * 9 + s) * (marche || vq > 1 ? 8 : 2); g.save(); g.translate(l * 92, -62); g.rotate(s * (bas ? .02 : haut ? -.75 : -.22) + sw * .012);
      F(q => { q.moveTo(-s * 22, -14); q.bezierCurveTo(s * 40, -34, s * 74, 18, s * 60, 92); q.bezierCurveTo(s * 52, 124, s * 8, 122, -s * 2, 84); q.bezierCurveTo(-s * 8, 50, -s * 22, 30, -s * 22, -14); }, deg(o.fonce, 0, -20, 0, 120, '#8f4c1e')); g.restore(); };
    if (haut) oreille(-1); if (haut || tn > .1) oreille(1);   // de 3/4, l'oreille du fond passe derrière la tête
    F(q => q.ellipse(0, 0, 118, 106, 0, 0, 7), deg(o.poil, -60, -100, 50, 110, '#cf8236'));
    g.save(); g.beginPath(); g.ellipse(0, 0, 113, 101, 0, 0, 7); g.clip();     // liste claire du front, joues
    F(q => { q.moveTo(dx - 20, -112); q.quadraticCurveTo(dx - 12, -30, dx - 44, 20); q.lineTo(dx + 44, 20); q.quadraticCurveTo(dx + 12, -30, dx + 20, -112); }, o.clair, 0);
    g.fillStyle = 'rgba(255,255,255,.20)'; g.beginPath(); g.ellipse(-52, -62, 42, 20, -.6, 0, 7); g.fill(); g.restore();
    if (!haut) { oreille(-1); if (tn <= .1) oreille(1); }
    // museau, truffe, gueule
    const ouvre = Math.max(aboie, expr === 'content' && !tient ? .55 + .12 * Math.sin(t * 8) : expr === 'surpris' ? .35 : 0);
    if (ouvre > .02) { F(q => { q.moveTo(dx - 34, 44); q.quadraticCurveTo(dx, 44 + 88 * ouvre + 10, dx + 34, 44); q.quadraticCurveTo(dx, 58, dx - 34, 44); }, '#7a1f3a', 7);
      if (expr === 'content') F(q => { q.moveTo(dx - 17, 58); q.lineTo(dx + 17, 58); q.quadraticCurveTo(dx + 21, 58 + 74 * ouvre + 4 * Math.sin(t * 8), dx, 62 + 76 * ouvre + 4 * Math.sin(t * 8)); q.quadraticCurveTo(dx - 21, 58 + 74 * ouvre, dx - 17, 58); }, '#ff7f9c', 6); }
    F(q => { q.moveTo(dx, 4); q.bezierCurveTo(dx + 40, 0, dx + 70, 24, dx + 58, 48); q.bezierCurveTo(dx + 46, 66, dx + 14, 62, dx, 48); q.bezierCurveTo(dx - 14, 62, dx - 46, 66, dx - 58, 48); q.bezierCurveTo(dx - 70, 24, dx - 40, 0, dx, 4); }, o.clair, 7);
    F(q => { q.moveTo(dx - 25, 2); q.quadraticCurveTo(dx, -12, dx + 25, 2); q.quadraticCurveTo(dx + 20, 26, dx, 30); q.quadraticCurveTo(dx - 20, 26, dx - 25, 2); }, '#3a2450', 6); g.fillStyle = '#fff'; g.beginPath(); g.ellipse(dx - 9, 5, 7, 4, -.3, 0, 7); g.fill(); L([[dx, 30], [dx, 48]], 6);
    if (bas) L([[dx - 22, 74], [dx, 62], [dx + 22, 74]], 6);
    // yeux et sourcils
    for (const s of [-1, 1]) { const ex = dx * .9 + s * (46 - tn * 8 * (s > 0 ? 1 : -.3)), ey = -24;
      if (cligne || expr === 'dort') L([[ex - 18, ey + 4], [ex, ey + (expr === 'dort' ? 16 : 8)], [ex + 18, ey + 4]], 8);
      else { E(ex, ey, haut ? 21 : 18, haut ? 27 : 24, '#ffffff', 6); const px = ex + tn * 5, py = ey + (expr === 'triste' ? -4 : 2); E(px, py, 13.5, 18, '#3a2468', 0); g.fillStyle = '#fff'; g.beginPath(); g.arc(px - 4, py - 8, 5.5, 0, 7); g.fill(); g.beginPath(); g.arc(px + 5, py + 7, 3, 0, 7); g.fill(); }
      const a = expr === 'triste' ? 13 : expr === 'malin' ? -8 * s : 0; L([[ex - 17, ey - 41 + (s > 0 ? -a : a) * 1], [ex, ey - 47 - (haut ? 10 : 0)], [ex + 17, ey - 41 + (s > 0 ? a : -a)]], 8, '#8f4c1e'); }
    // ce qu'il porte dans la gueule
    if (tient === 'laisse') { const b = Math.sin(t * 3 + sd) * 8; for (const [w, c] of [[24, INK], [13, o.collier]]) { g.beginPath(); g.moveTo(dx - 62, 56); g.quadraticCurveTo(dx, 74, dx + 62, 56); g.bezierCurveTo(dx + 120, 80 + b, dx + 96, 176, dx + 128 + b, 214); g.lineWidth = w; g.strokeStyle = c; g.stroke(); }
      for (const [w, c] of [[24, INK], [13, o.collier]]) { g.beginPath(); g.moveTo(dx - 62, 56); g.bezierCurveTo(dx - 128, 66, dx - 136 - b, 150, dx - 92, 158); g.bezierCurveTo(dx - 56, 160, dx - 62, 96, dx - 62, 56); g.lineWidth = w; g.strokeStyle = c; g.stroke(); } E(dx + 128 + b, 224, 13, 17, '#ffc62e', 7); }
    if (tient === 'papier') { g.save(); g.translate(dx, 78); g.rotate(-.06); F(q => q.rect(-80, -20, 160, 112), '#fffdf4', 7); for (const y of [4, 26, 48]) L([[-58, y], [y === 48 ? 10 : 58, y]], 6, '#9a93c8'); g.restore(); }
    if (tient === 'cle') { L([[dx, 60], [dx + 4, 120]], 18); L([[dx, 60], [dx + 4, 120]], 8, '#ffc62e'); E(dx + 4, 138, 24, 24, '#ffc62e', 8); E(dx + 4, 138, 9, 9, '#ffffff', 6); }
    g.restore(); };
  const collier = (x, y, a) => { F(q => { q.moveTo(x - a, y - 12); q.quadraticCurveTo(x, y + 22, x + a, y - 12); q.lineTo(x + a - 3, y + 16); q.quadraticCurveTo(x, y + 52, x - a + 3, y + 16); }, o.collier, 8); E(x + 4, y + 42, 18, 18, '#ffc62e', 7); };
  const ventre = () => deg(o.poil, 0, -320, 0, 0, '#c97a30');
  if (pose === 'assis' || pose === 'patte' || pose === 'saute') {
    let up = 0; if (pose === 'saute') { const u = (dt / .46) % 1; up = Math.max(0, Math.sin((u - .18) / .64 * Math.PI)) * (u > .18 && u < .82 ? 1 : 0); const q = up > 0 ? 1 + .05 * up : 1 - .10 * Math.sin(Math.PI * (u >= .82 ? (u - .82) / .36 : .5 + u / .36)); g.translate(0, -up * 92); g.scale(2 - q, q); }
    queue(86, -62, 1); for (const s of [-1, 1]) { E(s * 78, -64, 58, 62, ventre()); patte(s * 100, 0, 42); }
    F(q => { q.moveTo(-62, -286); q.bezierCurveTo(-112, -190, -104, -60, -74, -12); q.lineTo(74, -12); q.bezierCurveTo(104, -60, 112, -190, 62, -286); }, ventre());
    F(q => { q.moveTo(-44, -262); q.bezierCurveTo(-66, -190, -48, -128, 0, -108); q.bezierCurveTo(48, -128, 66, -190, 44, -262); }, o.clair, 0);
    const lev = pose === 'patte' ? 1 : pose === 'saute' ? 1 : 0;
    for (const s of [-1, 1]) if (lev && (s > 0 || pose === 'saute')) { const b = Math.sin(t * 7 + s) * 10; membre([[s * 40, -150], [s * 84, -140], [s * 104, -196 + b]], 40, o.poil); E(s * 106, -208 + b, 30, 26, o.clair, 8); }
      else { membre([[s * 38, -150], [s * 40, -28]], 44, o.poil); patte(s * 40, 0, 36); }
    collier(0, -262, 66); tete(0, -366 - (pose === 'saute' ? 6 * up : 0));
  } else if (pose === 'couche') {
    queue(-168, -40, -1, 100); F(q => { q.moveTo(-190, -10); q.bezierCurveTo(-214, -150, -60, -164, 60, -136); q.bezierCurveTo(130, -120, 150, -50, 150, -8); }, ventre()); E(-128, -52, 66, 50, ventre()); patte(-96, 0, 46);
    for (const s of [0, 1]) { membre([[64 + s * 62, -40], [118 + s * 66, -22]], 38, o.poil); patte(136 + s * 66, 0, 36); }
    g.save(); g.translate(20, -66); g.rotate(-.9); collier(0, 0, 52); g.restore(); tete(112, -112 + res, .05);
  } else {   // debout, de profil : marche ou trotte
    const v = marche ? P.marche : 0, ph = t * v * Math.PI * 2, bond = Math.abs(Math.sin(ph)) * (v > 2.4 ? 26 : 8), jb = (x, k, loin) => { const s = v ? Math.sin(ph + k) : 0, l = v > 2.4 ? 62 : 38, y = v ? Math.max(0, Math.cos(ph + k)) * (v > 2.4 ? 44 : 22) : 0; membre([[x, -130], [x + s * l * .4 + 6, -70 - y * .4], [x + s * l, -26 - y]], 40, loin ? o.fonce : o.poil); g.save(); g.translate(0, -y); patte(x + s * l + 8, 0, 34); g.restore(); };
    g.translate(0, -bond); queue(-150, -205, -1); jb(-104, Math.PI, 1); jb(92, 0, 1);
    F(q => { q.moveTo(-160, -190); q.bezierCurveTo(-170, -262, -60, -252, 40, -262); q.bezierCurveTo(150, -274, 160, -130, 110, -108); q.bezierCurveTo(40, -88, -60, -100, -110, -104); q.bezierCurveTo(-150, -110, -164, -150, -160, -190); }, ventre());
    F(q => { q.moveTo(128, -190); q.bezierCurveTo(138, -130, 100, -96, 50, -100); q.bezierCurveTo(80, -130, 90, -170, 128, -190); }, o.clair, 0);
    jb(-132, 0, 0); jb(64, Math.PI, 0); collier(112, -262, 56); tete(134, -352, v ? .05 * Math.sin(ph * 2) : 0);
  }
};
`;
