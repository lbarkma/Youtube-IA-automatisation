// Inserts façon TOI (21/12) : très gros plans de MAINS dessinées en grand par-dessus un fond 3D flou, et la vue à travers
// un téléphone (le téléphone remplit l'image, tenu par deux mains, l'écran montre ce qu'il filme).
// Relevé TOI « grand-mère » 0-60 s : une main de bébé qui attrape un doigt, une main qui tient un doudou, un téléphone plein
// cadre tenu à deux mains avec la barre de lecture : des gants blancs énormes (4 doigts, revers, couture), trait indigo,
// ombre en aplat, sur un décor très flou.
//
// Usage : node scripts/blender/inserts_toi.js insert.json dossier_sortie   → PNG transparents 0001.png… (1920 × 1080)
// insert.json = { "type": "touches" | "piece" | "telephone" | "toque" | "poignee" | "planter" | "bague" | "recu" | "etiquette" | "craie", "fps": 24, "duree": 1.0, "manche": "#a0522d",
//                 "bpm": 104,                                    // touches : les doigts tapent en rythme
//                 "lache": 0.35, "chute": [x, y0, y1],           // piece : instant où la main s'ouvre, chute de la pièce (px)
//                 "objet": "graine" | "argent", "lache": 0.4,     // planter : la main lâche l'objet dans le trou
//                 "appel": "Mamie", "chrono": 2,                  // telephone : interface d'appel vidéo (nom, durée, raccrocher)
//                 "ecran": [x0, y0, x1, y1], "rec": true }       // telephone : rectangle de l'écran (laissé TRANSPARENT)
// Le montage met ensuite : fond 3D flou, puis (telephone) la vidéo filmée dans le rectangle « ecran », puis ces PNG.
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const DESSIN = `
const INK = '#2b2470';
const mul = (c, k) => { const n = parseInt(c.slice(1), 16); const f = (v) => Math.max(0, Math.min(255, Math.round(v * k)));
  return '#' + [f(n >> 16), f((n >> 8) & 255), f(n & 255)].map(v => v.toString(16).padStart(2, '0')).join(''); };
function forme(g, build, fill, lw) { g.beginPath(); build(g); if (fill) { g.fillStyle = fill; g.fill(); } if (lw) { g.lineWidth = lw; g.strokeStyle = INK; g.lineJoin = 'round'; g.lineCap = 'round'; g.stroke(); } }
// 21/12 relief façon TOI : bords qui tournent en lavande fondue (flou par ombre portée d'un tracé hors champ, rapide)
function flou(g, sigma, col, alpha, draw) { const m = g.getTransform(), sc = Math.hypot(m.a, m.b) || 1, D = 30000;
  g.save(); g.setTransform(m.a, m.b, m.c, m.d, m.e + D, m.f); g.shadowColor = col; g.shadowBlur = sigma * sc * 2; g.shadowOffsetX = -D;
  g.globalAlpha = alpha; g.fillStyle = '#000'; g.strokeStyle = '#000'; draw(); g.restore(); }
function relief(g, build, col, r) { g.save(); g.beginPath(); build(g); g.clip();
  flou(g, r * 0.6, col, 0.95, () => { g.translate(r * 0.5, r * 0.55); g.beginPath(); build(g); g.lineWidth = r * 2; g.stroke(); }); g.restore(); }
function pli(g, x0, y0, cx, cy, x1, y1, w, col) { g.beginPath(); g.moveTo(x0, y0); g.quadraticCurveTo(cx, cy, x1, y1); g.lineWidth = w; g.strokeStyle = col; g.lineCap = 'round'; g.stroke(); }
const capsule = (c, x0, y0, x1, y1, r) => { c.roundRect(Math.min(x0, x1) - r, Math.min(y0, y1), Math.abs(x1 - x0) + 2 * r, Math.abs(y1 - y0), r); };
// Grande main gantée (TOI) : poignet en bas (0, 0), doigts vers le haut (-y). s = échelle (1 ≈ main de 420 px de haut).
// o = { manche, doigts: [plié 0..1 ×4 (index → auriculaire)], pouce: angle, cote: 1 main droite / -1 main gauche, pince: 0..1 }
function grandeMain(g, x, y, ang, s, o) {
  const cote = o.cote || 1, lw = 11, blanc = '#fdfcff', ombre = '#c9c1ec', trait = '#b8b0de';
  g.save(); g.translate(x, y); g.rotate(ang); g.scale(s * cote, s);
  const pouce = () => { const pa = o.pouce ?? 0.75; g.save(); g.translate(-112, -40); g.rotate(-pa);
    const P = c => c.roundRect(-30, -150, 60, 170, 30);
    forme(g, P, blanc, 0); relief(g, P, ombre, 15); pli(g, -14, -70, -2, -64, 12, -70, 4, trait); forme(g, P, null, lw); g.restore(); };
  if (o.seulPouce) { pouce(); g.restore(); return; }
  // manche (part hors champ) : tissu ombré sur les bords + poignet côtelé (TOI)
  const man = o.manche || '#3f6fb5', M = c => c.roundRect(-120, 40, 240, 700, 40), R = c => c.roundRect(-112, 10, 224, 64, 26);
  forme(g, M, man, 0); relief(g, M, mul(man, 0.62), 44); forme(g, M, null, lw);
  pli(g, -60, 120, -20, 150, 30, 130, 5, mul(man, 0.7)); pli(g, 20, 200, 60, 230, 90, 215, 5, mul(man, 0.7));
  forme(g, R, mul(man, 0.92), 0); relief(g, R, mul(man, 0.62), 18);
  for (let xx = -92; xx <= 92; xx += 23) pli(g, xx, 16, xx + 1, 42, xx, 68, 4, mul(man, 0.68));
  forme(g, R, null, lw);
  // doigts (derrière la paume) : index, majeur, annulaire, auriculaire, avec les plis des articulations
  const D = [[-62, 175, -0.10], [-8, 195, -0.02], [44, 182, 0.06], [92, 140, 0.16]], pl = o.doigts || [0, 0, 0, 0];
  D.forEach(([dx, L, r], i) => { const k = pl[i] || 0, l = L * (1 - 0.55 * k);
    g.save(); g.translate(dx, -170); g.rotate(r + 0.35 * k * (i < 2 ? -0.3 : 0.3));
    const F = c => c.roundRect(-27, -l, 54, l + 30, 27);
    forme(g, F, blanc, 0); relief(g, F, ombre, 14);
    if (k > 0.3) forme(g, c => c.ellipse(0, -l + 22, 22, 12, 0, 0, 7), ombre, 0);   // bout plié : on voit l'ongle du gant
    else for (const f of [0.42, 0.7]) pli(g, -14, -l * f, 0, -l * f + 6, 14, -l * f, 4, trait);
    forme(g, F, null, lw); g.restore(); });
  // paume : centre clair, bords lavande fondus, quelques plis comme les mains de TOI
  const paume = c => { c.moveTo(-118, -150); c.quadraticCurveTo(-130, -40, -96, 20); c.lineTo(96, 20); c.quadraticCurveTo(132, -40, 120, -160); c.quadraticCurveTo(0, -200, -118, -150); c.closePath(); };
  forme(g, paume, blanc, 0); relief(g, paume, ombre, 24);
  for (const xx of [-40, 8, 56]) pli(g, xx, -150, xx + 6, -100, xx + 2, -60, 4, trait);   // tendons / coutures du gant
  pli(g, -70, -10, -20, -22, 30, -8, 4, trait); pli(g, -50, 6, -10, -2, 20, 8, 3, trait);   // plis du poignet
  forme(g, paume, null, lw);
  if (!o.sansPouce) pouce();
  g.restore();
}
function piece(g, x, y, r, tourne) {   // pièce dorée qui tourne en tombant (ellipse qui s'écrase), reflet et tranche
  const k = Math.max(0.14, Math.abs(Math.cos(tourne)));
  g.save(); g.translate(x, y);
  forme(g, c => c.ellipse(0, 0, r * k, r, 0, 0, 7), '#e9a92a', 8);
  if (k > 0.3) { forme(g, c => c.ellipse(0, 0, r * 0.72 * k, r * 0.72, 0, 0, 7), '#ffd65c', 5);
    forme(g, c => c.ellipse(-r * 0.25 * k, -r * 0.3, r * 0.16 * k, r * 0.26, -0.4, 0, 7), '#fff3c4', 0); }
  g.restore();
}
window.dessine = (P, f) => {
  const cv = document.getElementById('c'), g = cv.getContext('2d'), W = cv.width, H = cv.height;
  g.clearRect(0, 0, W, H); const t = f / P.fps, d = P.duree;
  if (P.type === 'touches') {   // gros plan clavier : touches en perspective + deux mains dont les doigts appuient en rythme
    const b = 60 / (P.bpm || 104), ph = t / (b / 2), yf = H * 0.47, yn = H * 1.08, wf = W * 1.25, wn = W * 1.75, n = 13;
    const X = (u, y) => { const k = (y - yf) / (yn - yf); return W / 2 + (u - 0.5) * (wf + (wn - wf) * k); };
    const mains = [-1, 1].map(cote => { const dip = (i) => Math.max(0, Math.sin(ph * Math.PI + i * 1.7 + (cote > 0 ? 1.1 : 0)));
      return { cote, pl: [0, 1, 2, 3].map(i => 0.3 + 0.55 * dip(i)), x: W / 2 + cote * (400 + 40 * Math.sin(t * 2.2 + cote)), y: H * 1.17 + 16 * Math.sin(ph * Math.PI) }; });
    const yt = H * 0.62, enf = new Set();   // touches enfoncées : sous chaque doigt bien plié
    for (const m of mains) [-62, -8, 44, 92].forEach((dx, i) => { if (m.pl[i] > 0.7) { const xt = m.x + m.cote * dx * 2.0 * 0.95;
      const k = (yt - yf) / (yn - yf), u = (xt - W / 2) / (wf + (wn - wf) * k) + 0.5; enf.add(Math.floor(u * n)); } });
    forme(g, c => c.rect(-20, yf - H * 0.12, W + 40, H * 0.12), '#4a2c1c', 10);                        // corps du piano au fond
    forme(g, c => c.rect(-20, yf - 26, W + 40, 26), '#2e1a10', 0);
    for (let i = 0; i < n; i++) { const u0 = i / n, u1 = (i + 1) / n;
      forme(g, c => { c.moveTo(X(u0, yf), yf); c.lineTo(X(u1, yf), yf); c.lineTo(X(u1, yn), yn); c.lineTo(X(u0, yn), yn); c.closePath(); }, enf.has(i) ? '#d6d3ea' : '#fbfaff', 8); }
    for (let i = 0; i < n - 1; i++) { if ([2, 6].includes(i % 7)) continue;   // touches noires (2 puis 3)
      const uc = (i + 1) / n, hw = 0.3 / n, ye = yf + (yn - yf) * 0.42;
      forme(g, c => { c.moveTo(X(uc - hw, yf), yf); c.lineTo(X(uc + hw, yf), yf); c.lineTo(X(uc + hw, ye), ye); c.lineTo(X(uc - hw, ye), ye); c.closePath(); }, '#262338', 6);
      forme(g, c => { c.moveTo(X(uc - hw * 0.5, yf), yf); c.lineTo(X(uc + hw * 0.1, yf), yf); c.lineTo(X(uc + hw * 0.1, ye - 8), ye - 8); c.lineTo(X(uc - hw * 0.5, ye - 8), ye - 8); c.closePath(); }, '#4a4766', 0); }
    for (const m of mains) grandeMain(g, m.x, m.y, m.cote * -0.12, 2.0, { manche: P.manche, cote: -m.cote, doigts: m.pl, pouce: 0.5 });
  }
  if (P.type === 'piece') {   // une main arrive d'en haut, pince la pièce, s'ouvre au-dessus du bocal, la pièce tombe dedans
    const L = P.lache ?? 0.35, arr = Math.min(1, t / 0.18), e = 1 - Math.pow(1 - arr, 3);
    const [cx, y0, y1] = P.chute || [W * 0.52, H * 0.38, H * 0.78];
    const ouvre = Math.max(0, Math.min(1, (t - L) / 0.1));
    // poignet placé pour que le bout des doigts pliés (majeur plié à 0,8) tombe pile sur la pièce en y0
    const hy = y0 - 1.75 * (170 + 195 * (1 - 0.55 * 0.8)) - (1 - e) * 700 - Math.max(0, t - L - 0.15) * 320;
    const tc = t - L - 0.05, yc = y0 + 0.5 * 5200 * Math.max(0, tc) ** 2;
    grandeMain(g, cx + 14, hy, Math.PI, 1.75, { manche: P.manche, cote: 1, doigts: [0.85 - 0.8 * ouvre, 0.8 - 0.75 * ouvre, 0.6, 0.5], pouce: 1.15 - 0.5 * ouvre });
    if (tc < 0) piece(g, cx, hy + 1.75 * (170 + 195 * 0.56) + 10, 78, 0.25 + t * 2);   // tenue au bout des doigts, devant
    else if (yc < y1) piece(g, cx, y0 + 10 + (yc - y0), 78, tc * 22);   // lâchée : elle tombe
  }
  if (P.type === 'telephone') {   // vue « à travers le téléphone » : écran transparent (la vidéo filmée passe dessous)
    const [x0, y0, x1, y1] = P.ecran || [W * 0.12, H * 0.13, W * 0.88, H * 0.87], bz = 34;
    const by = Math.sin(t * 2.3) * 6, bx = Math.sin(t * 1.7) * 5;   // tenu à la main : il vit un peu
    g.save(); g.translate(bx, by);
    forme(g, c => { c.roundRect(x0 - bz, y0 - bz, x1 - x0 + 2 * bz, y1 - y0 + 2 * bz, 70); c.roundRect(x1, y0, x0 - x1, y1 - y0, 26); }, '#1c1f30', 12);
    g.globalCompositeOperation = 'destination-out'; g.beginPath(); g.roundRect(x0, y0, x1 - x0, y1 - y0, 26); g.fill(); g.globalCompositeOperation = 'source-over';
    if (y1 - y0 > x1 - x0) forme(g, c => c.roundRect((x0 + x1) / 2 - 90, y0 + 22, 180, 44, 22), '#1c1f30', 0);   // encoche en haut (téléphone tenu debout, 9:16)
    else forme(g, c => c.roundRect(x0 - bz * 0.62, (y0 + y1) / 2 - 70, 14, 140, 7), '#3a3f5a', 0);   // encoche caméra (paysage)
    if (P.appel) {   // appel vidéo : nom, durée, bouton rouge pour raccrocher
      g.textAlign = 'center'; g.fillStyle = '#ffffff'; g.strokeStyle = 'rgba(20,16,50,0.75)'; g.lineWidth = 9; g.lineJoin = 'round';
      const ec = (s, y, f) => { g.font = f; g.strokeText(s, (x0 + x1) / 2, y); g.fillText(s, (x0 + x1) / 2, y); };
      ec(P.appel, y1 - 250, '700 62px Fredoka, sans-serif'); ec('00:' + String(Math.floor(t + (P.chrono || 0))).padStart(2, '0'), y1 - 196, '600 40px Fredoka, sans-serif');
      forme(g, c => c.arc((x0 + x1) / 2, y1 - 96, 62, 0, 7), '#ff2f45', 0);
      g.save(); g.translate((x0 + x1) / 2, y1 - 92); forme(g, c => { c.roundRect(-36, -12, 72, 18, 9); c.roundRect(-38, -8, 22, 26, 7); c.roundRect(16, -8, 22, 26, 7); }, '#ffffff', 0); g.restore(); g.textAlign = 'left'; }
    if (P.rec) {   // interface d'enregistrement : point rouge qui clignote, chrono, gros bouton
      const on = Math.floor(t * 2) % 2 === 0, sec = Math.floor(t + (P.chrono || 0));
      if (on) forme(g, c => c.arc(x0 + 70, y0 + 64, 20, 0, 7), '#ff2a3a', 0);
      g.font = '700 46px sans-serif'; g.fillStyle = '#ffffff'; g.strokeStyle = 'rgba(0,0,0,0.45)'; g.lineWidth = 6;
      const txt = '00:' + String(sec).padStart(2, '0'); g.strokeText(txt, x0 + 108, y0 + 80); g.fillText(txt, x0 + 108, y0 + 80);
      forme(g, c => c.arc(x1 - 90, (y0 + y1) / 2, 52, 0, 7), 'rgba(255,255,255,0.9)', 0);
      forme(g, c => c.roundRect(x1 - 112, (y0 + y1) / 2 - 22, 44, 44, 8), '#ff2a3a', 0);
    }
    // deux mains qui tiennent les bouts : paume et manche visibles HORS du téléphone (jamais dans l'écran), pouces devant sur le bord
    const bord = c => c.roundRect(x0 - bz, y0 - bz, x1 - x0 + 2 * bz, y1 - y0 + 2 * bz, 70);
    g.save(); g.beginPath(); g.rect(-W, -H, 3 * W, 3 * H); bord(g); g.clip('evenodd');
    for (const cote of [-1, 1]) grandeMain(g, cote < 0 ? x0 - bz + 40 : x1 + bz - 40, y1 + 250, cote * -0.42, 1.9, { manche: P.manche, cote: -cote, doigts: [0.2, 0.25, 0.3, 0.35], sansPouce: true });
    g.restore();
    for (const cote of [-1, 1]) {   // pouce posé sur le bord de l'écran
      const px = cote < 0 ? x0 - bz * 0.5 : x1 + bz * 0.5, py = y1 - 40;
      g.save(); g.translate(px, py); g.rotate(cote * -0.62);
      forme(g, c => c.roundRect(-34, -190, 68, 250, 34), '#ffffff', 11);
      forme(g, c => c.roundRect(cote < 0 ? 6 : -24, -176, 18, 200, 9), '#d9d8f2', 0);
      forme(g, c => c.ellipse(0, -150, 20, 26, 0, 0, 7), '#eceaf8', 0);   // bout du pouce
      g.restore(); }
    g.restore();
  }
  if (P.type === 'craie') {   // 31/12 la main écrit un chiffre à la craie, plein cadre : P.chiffre '0' | '1' | '6', P.couleur, P.de → P.a = durée du trait, P.x = centre, P.taille = hauteur (px)
    const T = { '0': Array.from({ length: 49 }, (_, i) => { const q = -Math.PI / 2 - 0.25 - i / 48 * 6.5; return [0.33 * Math.cos(q), 0.5 * Math.sin(q)]; }), '1': [[-0.20, -0.28], [0.02, -0.5], [0.02, 0], [0.0, 0.5]],
      '6': Array.from({ length: 60 }, (_, i) => { const k = i / 59; if (k < 0.4) { const q = k / 0.4; return [0.26 - 0.56 * Math.sin(q * 1.45), -0.5 + 0.68 * q]; } const q = Math.PI - (k - 0.4) / 0.6 * 6.4; return [0.30 * Math.cos(q), 0.20 + 0.30 * Math.sin(q)]; }) }[P.chiffre || '0'];
    const X = P.x ?? W * 0.5, Y = P.y ?? H * 0.47, h = P.taille || 640, pts = []; for (let i = 1; i < T.length; i++) for (let j = 0; j < 24; j++) { const u = j / 24; pts.push([X + h * (T[i - 1][0] * (1 - u) + T[i][0] * u), Y + h * (T[i - 1][1] * (1 - u) + T[i][1] * u)]); }
    const k = Math.max(0, Math.min(1, (t - (P.de || 0)) / ((P.a ?? 0.6) - (P.de || 0)))), e = k * k * (3 - 2 * k), L_ = [0]; for (let i = 1; i < pts.length; i++) L_.push(L_[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    const fin = e * L_[L_.length - 1], r0 = (n) => { const v = Math.sin(n * 127.1 + 3.7) * 43758.5; return v - Math.floor(v); }, col = P.couleur || '#ffe27a'; let bout = pts[0];
    for (let i = 0; i < pts.length && L_[i] <= fin; i++) { bout = pts[i]; for (let m = 0; m < 5; m++) { const a = r0(i * 7 + m) * 6.3, d = 30 * Math.sqrt(r0(i * 11 + m * 3)); g.globalAlpha = 0.45 + 0.5 * r0(i * 5 + m); forme(g, c => c.arc(bout[0] + Math.cos(a) * d, bout[1] + Math.sin(a) * d, 9 + 9 * r0(i * 3 + m), 0, 7), m ? col : mul(col, 0.93), 0); } }
    g.globalAlpha = 1; if (k > 0 && k < 1) for (let i = 0; i < 7; i++) { const u = (t * 2.3 + r0(i)) % 1; g.globalAlpha = 0.8 * (1 - u); forme(g, c => c.arc(bout[0] + (r0(i + 40) - 0.5) * 120, bout[1] + 20 + 190 * u, 7 * (1 - u) + 2, 0, 7), col, 0); } g.globalAlpha = 1;   // poussière de craie
    const parti = Math.max(0, t - (P.a ?? 0.6) - 0.05), ang = -0.52 + 0.05 * Math.sin(t * 21) * (k < 1 ? 1 : 0), s = 1.75, lx = -74 * s, ly = -330 * s, ca = Math.cos(ang), sa = Math.sin(ang), px = bout[0] + parti * 900, py = bout[1] + parti * 700;   // la main suit le trait, puis s'écarte
    g.save(); g.translate(px, py); g.rotate(ang); g.translate(0, 0); const C = c => c.roundRect(-24, -6, 48, 190, 12); forme(g, C, col, 0); relief(g, C, mul(col, 0.72), 12); forme(g, C, null, 10); g.restore();
    grandeMain(g, px - (lx * ca - ly * sa), py - (lx * sa + ly * ca) + 34, ang, s, { manche: P.manche, cote: 1, doigts: [0.30, 0.95, 0.95, 0.95], pouce: 0.12 });
  }
  if (P.type === 'toque') {   // 21/12 deux petits coups sur la table (code de la famille « je suis là ») : le poing tombe d'en haut
    const yt = H * 0.5, coups = P.coups || [0.35, 0.75];
    forme(g, c => { c.moveTo(-20, yt); c.lineTo(W + 20, yt); c.lineTo(W + 20, H + 20); c.lineTo(-20, H + 20); c.closePath(); }, '#c8844a', 10);   // plateau
    for (const yy of [yt + 90, yt + 220, yt + 380]) pli(g, -20, yy, W / 2, yy + 16, W + 20, yy - 8, 6, '#a8683a');                           // veines
    forme(g, c => c.rect(-20, yt - 10, W + 40, 18), '#e0a060', 0);
    let lev = 1;   // 1 = poing levé, 0 = poing sur la table
    for (const tc of coups) { const k = (t - tc) / 0.14; if (k > -1 && k < 1.8) lev = Math.min(lev, k < 0 ? -k : Math.min(1, k / 1.8)); }
    const hx = W * 0.5 + (P.x || 0), s = 1.7, bout = s * (170 + 195 * (1 - 0.55 * 0.95));   // bout des doigts pliés (jointures)
    const yImpact = yt + 140, hy = yImpact - bout - lev * 300;
    forme(g, c => c.ellipse(hx, yImpact + 30, 260 - lev * 80, 50 - lev * 14, 0, 0, 7), 'rgba(90,40,20,0.35)', 0);   // ombre du poing
    grandeMain(g, hx, hy, Math.PI, s, { manche: P.manche, cote: 1, doigts: [0.95, 0.95, 0.95, 0.95], pouce: 0.15 });   // pouce rentré contre le poing (1,3 = pouce tendu : on aurait dit une tape, pas un coup)
    for (const tc of coups) { const k = (t - tc) / 0.24; if (k >= 0 && k < 1) {   // traits d'impact « toc »
      g.save(); g.globalAlpha = 1 - k; g.strokeStyle = INK; g.lineWidth = 14; g.lineCap = 'round';
      for (const a of [-2.7, -2.2, -0.95, -0.45]) { const r = 300 + 140 * k;
        g.beginPath(); g.moveTo(hx + Math.cos(a) * r * 0.8, yImpact + Math.sin(a) * r * 0.4); g.lineTo(hx + Math.cos(a) * r * 1.1, yImpact + Math.sin(a) * r * 0.55); g.stroke(); }
      g.restore(); } }
  }
  if (P.type === 'planter') {   // 21/12 la main géante lâche une graine (ou un billet) dans un trou de terre, la terre l'avale
    const L = P.lache ?? 0.4, e = 1 - Math.pow(1 - Math.min(1, t / 0.2), 3), ouvre = Math.max(0, Math.min(1, (t - L) / 0.1)), cx = W * 0.5, yt = H * 0.80, u = Math.min(W, H) / 1080;
    const bosse = (c, k) => { c.moveTo(-40, H + 40); c.lineTo(-40, yt + 60 * k); c.bezierCurveTo(W * 0.18, yt - 90 * k, W * 0.30, yt - 60 * k, cx, yt - 40 * k); c.bezierCurveTo(W * 0.70, yt - 70 * k, W * 0.86, yt - 80 * k, W + 40, yt + 70 * k); c.lineTo(W + 40, H + 40); c.closePath(); };
    forme(g, c => bosse(c, 1), '#8a5432', 12); relief(g, c => bosse(c, 1), '#5a3220', 60);
    const r0 = (n) => { const v = Math.sin(n * 127.1) * 43758.5; return v - Math.floor(v); };
    for (let i = 0; i < 46; i++) { const x = r0(i) * W, y = yt + 50 + r0(i + 99) * (H - yt - 60), r = 10 + 22 * r0(i + 7);
      forme(g, c => c.ellipse(x, y, r * 1.3, r, r0(i) * 3, 0, 7), i % 3 ? '#6e3f24' : '#a56a42', 0); forme(g, c => c.ellipse(x - r * 0.3, y - r * 0.35, r * 0.6, r * 0.35, 0, 0, 7), i % 3 ? '#8a5432' : '#c48a5c', 0); }
    const tx = 230 * u, ty = 70 * u, tyc = yt + 46 * u;
    forme(g, c => c.ellipse(cx, tyc, tx * 1.18, ty * 1.35, 0, 0, 7), '#a56a42', 10); forme(g, c => c.ellipse(cx, tyc, tx, ty, 0, 0, 7), '#341a10', 8);
    const s = 1.75 * u, y0 = yt - 210 * u, hy = y0 - s * (170 + 195 * 0.56) - (1 - e) * 700 - Math.max(0, t - L - 0.12) * 900, tc = Math.max(0, t - L - 0.04), yo = y0 + (P.objet === 'argent' ? 30 : -14) * u - (1 - e) * 700 + 0.5 * 4200 * u * tc * tc;   // tenu : il arrive AVEC la main
    const objet = () => { g.save(); g.beginPath(); g.rect(0, 0, W, tyc); g.ellipse(cx, tyc, tx, ty, 0, 0, Math.PI); g.clip(); g.translate(cx, yo); g.scale(u, u);
      if (P.objet === 'argent') { g.rotate(Math.PI / 2 - 0.12 + Math.sin(tc * 14) * 0.25); forme(g, c => c.roundRect(-190, -88, 380, 176, 14), '#7fd08a', 11); g.lineWidth = 6; g.strokeStyle = '#2f8a4c'; g.strokeRect(-168, -66, 336, 132);
        forme(g, c => c.arc(0, 0, 56, 0, 7), '#f7f3d6', 7); g.fillStyle = '#1f6a3a'; g.font = '900 58px sans-serif'; g.textAlign = 'center'; g.fillText('100', 0, 21); g.font = '900 36px sans-serif'; g.fillText('100', -118, 54); g.fillText('100', 118, -28); }
      else { g.rotate(0.35 + tc * 9); forme(g, c => { c.moveTo(0, -86); c.quadraticCurveTo(58, -10, 40, 48); c.quadraticCurveTo(0, 92, -40, 48); c.quadraticCurveTo(-58, -10, 0, -86); c.closePath(); }, '#3a3348', 10);
        for (const x of [-18, 2, 20]) pli(g, x * 0.4, -60, x * 1.3, 0, x * 0.8, 58, 7, '#f4efe2'); }
      g.restore(); };
    if (ouvre < 0.5) { objet(); }
    grandeMain(g, cx + 14 * u, hy, Math.PI, s, { manche: P.manche, cote: 1, doigts: [0.85 - 0.8 * ouvre, 0.8 - 0.75 * ouvre, 0.6, 0.5], pouce: 1.15 - 0.5 * ouvre });
    if (ouvre >= 0.5 && yo < tyc + 320 * u) objet();
    forme(g, c => c.ellipse(cx, tyc, tx, ty, 0, 0.12, Math.PI - 0.12), null, 8);
    const k = (yo - tyc) / (260 * u); if (k > 0 && k < 1.6) for (let i = 0; i < 9; i++) { const a = -Math.PI * (0.12 + 0.76 * i / 8), R = (150 + 190 * Math.min(1, k)) * u;   // mottes qui sautent
      forme(g, c => c.arc(cx + Math.cos(a) * R * 1.25, tyc + Math.sin(a) * R * 0.75 + 120 * k * k * u, (12 + 9 * r0(i)) * u * (1.4 - k * 0.7), 0, 7), '#8a5432', 6); }
  }
  if (P.type === 'poignee') {   // 21/12 la main se referme sur la poignée numérotée (plaque émaillée bleue au-dessus)
    const yb = H * 0.62, serre = Math.max(0, Math.min(1, (t - (P.serre ?? 0.25)) / 0.12)), arr = Math.min(1, t / 0.22), e = 1 - Math.pow(1 - arr, 3);
    const pw = 360, ph = 250, px = W * 0.5 - pw / 2, py = H * 0.08;                                        // plaque « 47 »
    forme(g, c => c.roundRect(px, py, pw, ph, 30), '#1f3fa0', 12);
    g.strokeStyle = '#ffffff'; g.lineWidth = 10; g.beginPath(); g.roundRect(px + 20, py + 20, pw - 40, ph - 40, 20); g.stroke();
    g.fillStyle = '#ffffff'; g.font = '800 170px sans-serif'; g.textAlign = 'center'; g.fillText(String(P.num || 47), W * 0.5, py + 190);
    for (const x of [W * 0.16, W * 0.84]) forme(g, c => c.roundRect(x - 34, yb - 70, 68, 140, 20), '#c8901a', 10);   // pieds de la poignée
    const s = 1.6, hx = W * 0.52, hy = yb + 300 + (1 - e) * 520;
    const ferme = serre > 0.2 && e > 0.95;
    g.save(); if (ferme) { g.beginPath(); g.rect(0, yb - 6, W, H); g.clip(); }   // doigts refermés : on ne voit plus que les bouts, par-dessus la barre
    grandeMain(g, hx, hy, -0.04, s, { manche: P.manche, cote: -1, doigts: [0.2 + 0.7 * serre, 0.2 + 0.7 * serre, 0.25 + 0.65 * serre, 0.3 + 0.6 * serre], pouce: 0.45 + 0.6 * serre });
    g.restore();
    forme(g, c => c.roundRect(W * 0.14, yb - 34, W * 0.72, 68, 34), '#e8b030', 10);                          // barre, DEVANT la paume
    forme(g, c => c.roundRect(W * 0.18, yb - 22, W * 0.64, 14, 7), '#fff0b0', 0);
    if (ferme) for (const dx of [-62, -8, 44, 92]) {   // bouts des doigts refermés PAR-DESSUS la barre (jointures arrondies)
      const x = hx - dx * s, h = 70 + 50 * serre, w = 50 * s;
      forme(g, c => c.roundRect(x - w / 2, yb - 62, w, h, w / 2), '#fdfcff', 11);
      forme(g, c => c.ellipse(x, yb - 62 + h - 20, w * 0.3, 11, 0, 0, 7), '#c9c1ec', 0); }
  }
  if (P.type === 'bague') {   // 22/12 la main sans sa bague : la bague dorée s'efface, il reste sa trace en pointillés
    const u = Math.min(W, H) / 1080, e = 1 - Math.pow(1 - Math.min(1, t / 0.22), 3), s = 2.55 * u, hx = W * 0.47 + 6 * Math.sin(t * 2), hy = H * 0.66 + (1 - e) * 900 + 5 * Math.sin(t * 2.6), an = -0.05;
    grandeMain(g, hx, hy, an, s, { manche: P.manche, cote: 1, doigts: [0.02, 0, 0.02, 0.04], pouce: 0.7 });
    const dx = 48 * s, dy = -238 * s, rx = hx + dx * Math.cos(an) - dy * Math.sin(an), ry = hy + dx * Math.sin(an) + dy * Math.cos(an), k = Math.max(0, Math.min(1, (t - (P.efface ?? 0.35)) / 0.45));   // bas de l'annulaire
    g.save(); g.translate(rx, ry); g.rotate(an + 0.06); const lw = 34 * s, lh = 13 * s;
    g.globalAlpha = 1; forme(g, c => c.ellipse(0, 0, lw * 0.80, lh * 0.9, 0, 0, 7), 'rgba(255,170,190,0.75)', 0);   // marque rose laissée sur le doigt
    if (k < 1) { g.globalAlpha = e * (1 - k); g.translate(0, -k * 120 * u); forme(g, c => c.roundRect(-lw, -lh, lw * 2, lh * 2, lh), '#ffc02a', 9 * u); forme(g, c => c.roundRect(-lw * 0.7, -lh * 0.6, lw * 1.1, lh * 0.5, 6), '#fff0b0', 0);
      forme(g, c => { c.moveTo(-26 * s, -lh); c.lineTo(-15 * s, -lh - 26 * s); c.lineTo(15 * s, -lh - 26 * s); c.lineTo(26 * s, -lh); c.lineTo(0, lh * 0.3); c.closePath(); }, '#b8f0ff', 9 * u); g.translate(0, k * 120 * u); }
    if (k > 0.25) { g.globalAlpha = Math.min(1, (k - 0.25) * 2) * (0.7 + 0.3 * Math.sin(t * 9)); g.setLineDash([20 * u, 14 * u]); g.lineWidth = 11 * u; g.strokeStyle = '#ff2f45'; g.beginPath(); g.ellipse(0, -6 * s, lw * 1.5, lw * 1.35, 0, 0, 7); g.stroke(); g.setLineDash([]); }
    g.restore(); }
  if (P.type === 'recu') {   // 22/12 une main sort un reçu : trois lignes, lisibles en une seconde
    const u = Math.min(W, H) / 1080, e = 1 - Math.pow(1 - Math.min(1, t / 0.24), 3), L = P.lignes || ['BIJOUTERIE', '1 bague en or', 'VENDUE', '400 €'], w = 700 * u, h = 900 * u, x = W / 2, y = H * 0.40 + (1 - e) * 1300;
    grandeMain(g, x + 290 * u, y + h * 0.5 + 350 * u, -0.10, 1.75 * u, { manche: P.manche, cote: 1, doigts: [0.5, 0.55, 0.6, 0.65], sansPouce: true });
    g.save(); g.translate(x, y); g.rotate(-0.045 + 0.012 * Math.sin(t * 2.4));
    const papier = c => { c.moveTo(-w / 2, -h / 2); for (let i = 0; i < 14; i++) c.lineTo(-w / 2 + (i + 0.5) * w / 14, -h / 2 + (i % 2 ? 0 : 20 * u)); c.lineTo(w / 2, -h / 2); c.lineTo(w / 2, h / 2); for (let i = 13; i >= 0; i--) c.lineTo(-w / 2 + (i + 0.5) * w / 14, h / 2 + (i % 2 ? 0 : 20 * u)); c.lineTo(-w / 2, h / 2); c.closePath(); };
    forme(g, papier, '#fffdf4', 12 * u); relief(g, papier, '#d8d2ea', 26 * u); g.textAlign = 'center'; g.textBaseline = 'middle';
    const ec = (tx, yy, n, col) => { g.fillStyle = col; g.font = '700 ' + n * u + 'px Fredoka, sans-serif'; g.fillText(tx, 0, yy * u); };
    ec(L[0], -340, 92, INK); g.setLineDash([22 * u, 14 * u]); g.lineWidth = 7 * u; g.strokeStyle = '#b8b0de'; for (const yy of [-262, 120]) { g.beginPath(); g.moveTo(-w * 0.42, yy * u); g.lineTo(w * 0.42, yy * u); g.stroke(); } g.setLineDash([]);
    ec(L[1], -160, 84, INK); const kv = Math.max(0, Math.min(1, (t - (P.tampon ?? 0.35)) / 0.12)); if (kv > 0) { g.save(); g.translate(0, 0); g.rotate(-0.10); g.scale(2 - kv, 2 - kv); g.globalAlpha = kv; g.lineWidth = 12 * u; g.strokeStyle = '#e8203a'; g.beginPath(); g.roundRect(-235 * u, -72 * u, 470 * u, 144 * u, 20 * u); g.stroke(); ec(L[2], 4, 112, '#e8203a'); g.restore(); }
    ec(L[3], 270, 190, '#e8203a'); g.restore();
    g.save(); g.translate(x + 285 * u, y + h * 0.5 - 10 * u); g.rotate(-0.5); const po = c => c.roundRect(-50 * u, -130 * u, 100 * u, 300 * u, 50 * u); forme(g, po, '#fdfcff', 0); relief(g, po, '#c9c1ec', 22 * u); forme(g, po, null, 14 * u); g.restore(); }
  if (P.type === 'etiquette') {   // 22/12 l'étiquette du magasin qui pend encore du pull « tricoté main » (plein cadre)
    const u = Math.min(W, H) / 1080, c1 = P.laine || '#c8323a', m = 46 * u; g.fillStyle = mul(c1, 0.8); g.fillRect(0, 0, W, H);
    const motif = (i, j) => { const b = Math.floor(j / 9) % 2, y = j % 9, x = ((i % 10) + 10) % 10 - 5; if (y === 0) return '#ffffff'; return b ? (Math.abs(x) + Math.abs(y - 4) === 3 || (x === 0 && y === 4) ? '#ffffff' : null) : ((x + y) % 5 === 0 && y > 2 && y < 7 ? '#ffd23a' : null); };
    for (let j = -1; j < H / (m * 0.8) + 1; j++) for (let i = -1; i < W / m + 1; i++) { const cl = motif(i, j + 40) || c1, x = i * m + m / 2, y = j * m * 0.8;   // mailles en V
      for (const s of [-1, 1]) { g.save(); g.translate(x + s * m * 0.23, y); g.rotate(-s * 0.42); g.beginPath(); g.ellipse(0, 0, m * 0.24, m * 0.52, 0, 0, 7); g.fillStyle = s < 0 ? cl : mul(cl, 0.9); g.fill(); g.lineWidth = 2.5 * u; g.strokeStyle = mul(c1, 0.6); g.stroke(); g.restore(); } }
    const a = 0.10 + 0.20 * Math.exp(-t * 1.6) * Math.cos(t * 9), px = W * 0.5, py = H * 0.17; g.save(); g.translate(px, py); g.rotate(a); g.lineWidth = 12 * u; g.strokeStyle = '#ffffff'; g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(-26 * u, 80 * u, 0, 170 * u); g.stroke();
    const tag = c => { c.moveTo(-110 * u, 130 * u); c.lineTo(110 * u, 130 * u); c.lineTo(300 * u, 300 * u); c.lineTo(300 * u, 860 * u); c.lineTo(-300 * u, 860 * u); c.lineTo(-300 * u, 300 * u); c.closePath(); };
    g.save(); g.translate(26 * u, 30 * u); forme(g, tag, 'rgba(60,10,40,0.35)', 0); g.restore(); forme(g, tag, '#fffaf0', 13 * u); relief(g, tag, '#d8d2ea', 24 * u); forme(g, c => c.arc(0, 190 * u, 26 * u, 0, 7), mul(c1, 0.8), 9 * u);
    const T_ = P.lignes || ['SUPERMARCHÉ', 'PULL', '19,99 €']; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#3f7ac8'; g.fillRect(-294 * u, 330 * u, 588 * u, 120 * u); g.fillStyle = '#ffffff'; g.font = '700 ' + 78 * u + 'px Fredoka, sans-serif'; g.fillText(T_[0], 0, 394 * u);
    g.fillStyle = INK; g.font = '700 ' + 120 * u + 'px Fredoka, sans-serif'; g.fillText(T_[1], 0, 540 * u); g.fillStyle = '#e8203a'; g.font = '700 ' + 150 * u + 'px Fredoka, sans-serif'; g.fillText(T_[2], 0, 700 * u); for (let i = 0; i < 22; i++) { g.fillStyle = INK; g.fillRect((-200 + i * 18.5) * u, 780 * u, (i % 3 ? 6 : 11) * u, 54 * u); } g.restore(); }
  return cv.toDataURL('image/png');
};`;

async function main() {
  const [cfgPath, out] = process.argv.slice(2);
  const P = JSON.parse(fs.readFileSync(cfgPath, 'utf8')); P.fps = P.fps || 24; P.duree = P.duree || 1;
  const b = await chromium.launch(); const p = await b.newPage();
  await p.setContent(`<canvas id=c width=${P.largeur || 1920} height=${P.hauteur || 1080}></canvas>`);
  const po = path.join(__dirname, '..', '..', 'assets', 'fonts', 'Fredoka-Bold.ttf');   // la police du dépôt : une machine neuve ne l'a pas
  if (fs.existsSync(po)) await p.evaluate(async (b64) => { const f = new FontFace('Fredoka', `url(data:font/ttf;base64,${b64})`, { weight: '100 900' }); await f.load(); document.fonts.add(f); }, fs.readFileSync(po).toString('base64'));
  await p.addScriptTag({ content: DESSIN });
  fs.mkdirSync(out, { recursive: true });
  const n = Math.round(P.duree * P.fps);
  for (let f = 0; f < n; f++) {
    const d = await p.evaluate(([P, f]) => window.dessine(P, f), [P, f]);
    fs.writeFileSync(path.join(out, String(f + 1).padStart(4, '0') + '.png'), Buffer.from(d.split(',')[1], 'base64'));
  }
  await b.close(); console.log(P.type, n, 'images');
}
main().catch((e) => { console.error(e); process.exit(1); });
