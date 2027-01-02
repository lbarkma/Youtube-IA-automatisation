// Personnages « style TOI » (09/12, modèle de Bryan : longue TOI « Tu as dormi pendant tous les cours… », 586 k vues).
// Activé par SPEC.look = 'toi'. Même carte 600 × 1000 que chars2d.js (semelles à y = 975, centre x = 300), même interface :
// gestes en hauteur de tête (HH) depuis l'épaule, onArms() renvoie la position des mains pour les objets tenus.
// Ce qui change par rapport à toon2d : grosse tête ronde (≈ 1/3 de la hauteur), contour indigo épais, yeux ovales avec
// PAUPIÈRES et sourcils (le regard blasé / endormi / choqué de la référence), corps trapu en sweat, vrais bras en tube,
// mains-moufles avec pouce, baskets. Ombre franche en aplat (cel) sur la tête et les vêtements.
const INK = '#2b1f5c';
const LW = 8;                      // épaisseur du contour (px de carte)
const HH = 230;                    // « hauteur de tête » des gestes (compatible G de chars2d.js)
const WHITE_HEAD = '#fbfbff';

const hx2 = (c) => c.replace('#', '');
function mul(c, k) {
  const n = parseInt(hx2(c).length === 3 ? hx2(c).split('').map(x => x + x).join('') : hx2(c), 16);
  const r = Math.round(((n >> 16) & 255) * k), g = Math.round(((n >> 8) & 255) * k), b = Math.round((n & 255) * k);
  return `rgb(${Math.min(255, r)},${Math.min(255, g)},${Math.min(255, b)})`;
}
const rnd = (s, k) => { const x = Math.sin(s * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };

// ------------------------------------------------------------------ primitives
// 21/12 RELIEF façon TOI (activé par globalThis.__toiSoft, cartes Blender) : chaque aplat reçoit une ombre DOUCE froide
// (violacée, jamais grise) sur le bord opposé à la lumière (lumière en haut à gauche) : le centre reste clair, les bords
// tournent → les persos et les gants ont du volume au lieu d'être plats. Règle générale : tout ce qui passe par shape(),
// celShade() et tube() est ombré, sans rien changer aux formes ni aux contours ; shape(…, rim) seulement pour les volumes
// (tête, torse, gants, chaussures, col), jamais les yeux, la bouche ou les petits détails qui restent en aplat.
const SOFT = () => typeof globalThis !== 'undefined' && !!globalThis.__toiSoft;
const SHADOW_TINT = [70, 52, 140];
function rgbOf(c) {
  if (c.startsWith('rgb')) return c.match(/[\d.]+/g).slice(0, 3).map(Number);
  const h = hx2(c), n = parseInt(h.length === 3 ? h.split('').map(x => x + x).join('') : h, 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}
function shadeCol(c, k = 0.3) {   // ombre froide : la couleur assombrie et tirée vers le violet (TOI)
  const v = rgbOf(c), L = (v[0] + v[1] + v[2]) / 765;
  return `rgb(${v.map((x, i) => Math.round(x * (1 - k * 0.55) * (1 - k * 0.45) + SHADOW_TINT[i] * k * 0.45 * (0.6 + 0.4 * L))).join(',')})`;
}
const devScale = (g) => { const m = g.getTransform(); return Math.hypot(m.a, m.b) || 1; };
// flou RAPIDE (sigma en unités du dessin) : seule l'ombre floutée d'un tracé déporté hors champ tombe à sa place (ctx.filter = 8× plus lent dans Chromium)
function softDraw(g, sigma, color, alpha, draw) {
  const m = g.getTransform(), sc = Math.hypot(m.a, m.b) || 1, D = 30000;
  g.save(); g.setTransform(m.a, m.b, m.c, m.d, m.e + D, m.f);
  g.shadowColor = color; g.shadowBlur = sigma * sc * 2; g.shadowOffsetX = -D; g.shadowOffsetY = 0; g.globalAlpha = alpha;
  g.fillStyle = '#000'; g.strokeStyle = '#000'; draw(); g.restore();
}
function softRim(g, build, col, r = 16) {   // bande d'ombre floue à l'intérieur du bord, décalée vers le bas à droite
  g.save(); g.beginPath(); build(g); g.clip();
  softDraw(g, r * 0.55, shadeCol(col, 0.42), 0.9, () => { g.translate(r * 0.55, r * 0.7); g.beginPath(); build(g); g.lineWidth = r * 2; g.stroke(); });
  g.restore();
}
let DEF_RIM = 0;   // rim par défaut le temps d'un bloc (cheveux)
let HAIR = null;   // { cx, top, rx, ry, col } le temps du dessin des cheveux : mèches dessinées dans chaque forme de cette couleur
const withRim = (fn, r) => (...a) => { const p = DEF_RIM, ph = HAIR; DEF_RIM = r; const [, H, hc, col] = a; HAIR = H && H.rx ? { cx: H.cx, hc, rx: H.rx, ry: H.ry, col } : null;
  try { return fn(...a); } finally { DEF_RIM = p; HAIR = ph; } };
function strands(g, build, col) {   // 21/12 mèches façon TOI : traits fins plus sombres qui partent du sommet du crâne + un reflet clair
  const { cx, hc, rx, ry } = HAIR, top = hc - ry * 1.02;
  g.save(); g.beginPath(); build(g); g.clip(); g.lineCap = 'round';
  g.strokeStyle = shadeCol(col, 0.5); g.lineWidth = 3;
  for (const f of [-0.82, -0.5, -0.2, 0.1, 0.42, 0.74]) { g.beginPath(); g.moveTo(cx + f * rx * 0.25, top + ry * 0.05);
    g.quadraticCurveTo(cx + f * rx * 0.95, top + ry * 0.35, cx + f * rx * 1.15, hc + ry * (0.15 + 0.7 * Math.abs(f) * Math.abs(f))); g.stroke(); }
  const v = rgbOf(col).map(x => Math.round(x + (255 - x) * 0.35));
  g.strokeStyle = `rgba(${v.join(',')},0.55)`; g.lineWidth = 9; g.beginPath(); g.ellipse(cx - rx * 0.1, hc - ry * 0.12, rx * 0.72, ry * 0.72, 0, Math.PI * 1.12, Math.PI * 1.42); g.stroke();
  g.restore();
}
function shape(g, build, fill, lw = LW, rim = DEF_RIM) {
  g.beginPath(); build(g);
  if (fill) { g.fillStyle = fill; g.fill(); if (rim && SOFT()) { softRim(g, build, fill, rim); if (HAIR && fill === HAIR.col) strands(g, build, fill); g.beginPath(); build(g); } }
  if (lw) { g.lineWidth = lw; g.strokeStyle = INK; g.lineJoin = 'round'; g.lineCap = 'round'; g.stroke(); }
}
const ell = (g, x, y, rx, ry, fill, lw = LW, rot = 0) => shape(g, c => c.ellipse(x, y, rx, ry, rot, 0, Math.PI * 2), fill, lw);
function rrect(c, x0, y0, x1, y1, r) {
  if (x1 < x0) [x0, x1] = [x1, x0]; if (y1 < y0) [y0, y1] = [y1, y0];
  r = Math.min(r, (x1 - x0) / 2, (y1 - y0) / 2);
  c.moveTo(x0 + r, y0); c.arcTo(x1, y0, x1, y1, r); c.arcTo(x1, y1, x0, y1, r); c.arcTo(x0, y1, x0, y0, r); c.arcTo(x0, y0, x1, y0, r); c.closePath();
}
function stroke(g, pts, w, col = INK) {
  g.beginPath(); g.moveTo(...pts[0]); for (const p of pts.slice(1)) g.lineTo(...p);
  g.lineWidth = w; g.strokeStyle = col; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke();
}
function quadStroke(g, a, k, b, w, col = INK) { g.beginPath(); g.moveTo(...a); g.quadraticCurveTo(...k, ...b); g.lineWidth = w; g.strokeStyle = col; g.lineCap = 'round'; g.stroke(); }
// tube (bras, jambe) : trait épais coloré par-dessus un trait plus épais d'encre
function tube(g, pts, w, col) {
  const path = () => { g.beginPath(); g.moveTo(...pts[0]); if (pts.length === 3) g.quadraticCurveTo(...pts[1], ...pts[2]); else for (const p of pts.slice(1)) g.lineTo(...p); };
  g.lineCap = 'round'; g.lineJoin = 'round';
  path(); g.lineWidth = w + LW * 2; g.strokeStyle = INK; g.stroke();
  if (!SOFT()) { path(); g.lineWidth = w; g.strokeStyle = col; g.stroke(); return; }
  // relief : tube dans sa couleur d'ombre, puis cœur clair décalé vers la lumière (haut gauche), bords fondus
  path(); g.lineWidth = w; g.strokeStyle = shadeCol(col, 0.3); g.stroke();
  softDraw(g, w * 0.07, col, 1, () => { g.translate(-w * 0.07, -w * 0.07); path(); g.lineWidth = w * 0.66; g.stroke(); });
}
// ombre cel : on peint une version plus sombre décalée, coupée par la forme
function celShade(g, build, col, dx, dy, base, rim = DEF_RIM) {
  if (SOFT() && base) {   // ombre douce : toute la forme passe à l'ombre, puis la partie éclairée (la forme décalée) revient en fondu
    g.save(); g.beginPath(); build(g); g.clip(); g.globalAlpha = 0.8; g.fillStyle = col; g.fill();
    softDraw(g, Math.hypot(dx, dy) * 0.4, base, 1, () => { g.translate(dx, dy); g.beginPath(); build(g); g.fill(); });
    g.restore();
    if (rim) { softRim(g, build, base, rim); if (HAIR && base === HAIR.col) strands(g, build, base); }   // la partie éclairée recouvre tout : le relief des bords se pose APRÈS
    return; }
  g.save(); g.beginPath(); build(g); g.clip();
  g.beginPath(); g.rect(-5000, -5000, 10000, 10000);
  g.save(); g.translate(dx, dy); build(g); g.restore();
  if (SOFT()) { g.filter = `blur(${(Math.hypot(dx, dy) * 0.4 * devScale(g)).toFixed(1)}px)`; g.globalAlpha = 0.8; }   // ombre douce, pas un aplat découpé
  g.fillStyle = col; g.fill('evenodd'); g.restore();
}

// ------------------------------------------------------------------ visages
// paupière : 0 = œil grand ouvert, 0.5 = blasé (signature de la référence), 1 = fermé
const FACES = {
  neutral: { lid: 0.2, brow: [0, 0], mouth: 'dash' },
  talk: { lid: 0.14, brow: [0, -2], mouth: 'talk' },
  smile: { lid: 0.24, brow: [-2, -2], mouth: 'smile' },
  smile_closed: { lid: 1, happy: true, brow: [-3, -3], mouth: 'smile' },
  grin: { lid: 1, happy: true, brow: [-3, -4], mouth: 'grin' },
  laugh: { lid: 1, happy: true, brow: [-5, -5], mouth: 'laugh' },
  shock: { lid: 0, wide: true, brow: [-14, -12], mouth: 'O' },
  scared: { lid: 0.05, small: true, chute: 6, brow: [-12, 6], mouth: 'wave', sweat: true },
  nervous: { lid: 0.2, small: true, chute: 7, brow: [-8, 4], mouth: 'wave', sweat: true },
  angry: { lid: 0.42, slant: -1, brow: [10, -6], mouth: 'teeth' },
  stern: { lid: 0.5, brow: [8, -3], mouth: 'frown' },
  sad: { lid: 0.45, slant: 1, brow: [-10, 6], mouth: 'frown' },
  cry: { lid: 1, squeeze: true, brow: [-12, 6], mouth: 'wave' },
  cry_open: { lid: 1, squeeze: true, brow: [-12, 6], mouth: 'O' },
  tired: { lid: 0.56, brow: [-3, 4], mouth: 'dash' },
  think: { lid: 0.5, brow: [8, -10], mouth: 'smirk', oneBrow: true },
  whistle: { lid: 1, happy: true, brow: [-3, -5], mouth: 'o' },
  pained: { lid: 1, squeeze: true, brow: [-8, 4], mouth: 'teeth' },
  dazed: { lid: 0.22, brow: [-6, 3], mouth: 'wave' },
  relief: { lid: 1, happy: true, brow: [-4, 2], mouth: 'smile' },
  relief_open: { lid: 1, happy: true, brow: [-4, 2], mouth: 'grin' },
  lick: { lid: 0.25, brow: [0, -2], mouth: 'smile' },
  // 11/12 visages relevés chez TOI
  smug: { lid: 0.42, brow: [4, -12], mouth: 'smirk', oneBrowUp: true },          // sourire en coin, un sourcil levé
  calm: { lid: 0.38, brow: [3, -2], mouth: 'none', lookDown: true },               // paupières lourdes, regard baissé
  content: { lid: 1, happy: true, brow: [-3, -3], mouth: 'smile' },             // yeux fermés heureux, petit sourire
  sly: { lid: 0.42, brow: [2, -4], mouth: 'smile', lookDown: true },
  // 21/12 TikTok « combien de fois » : 'sad' (paupière à 45 %, penchée du même côté sur les deux yeux) se lisait « blasé » avec des cils → vrais yeux tristes, sourcils en accent, larme
  triste: { lid: 0.24, chute: 9, brow: [-16, 14], mouth: 'frown' },
  larme: { lid: 0.24, chute: 10, brow: [-16, 15], mouth: 'wave', tear: true },
  gonfle: { lid: 1, squeeze: true, brow: [6, -4], mouth: 'souffle', puff: true },   // 29/12 il souffle de toutes ses forces : joues énormes, bouche en cul de poule
  suspicious: { lid: 0.62, slant: -0.5, brow: [8, -2], mouth: 'flat' },   // 14/12 yeux plissés, méfiant (manque relevé par le réalisateur)
};

function eyeTOI(g, x, y, side, F, lid, look, headCol) {
  const rx = 19, ry = 22;   // 12/12 mesurés en HD chez TOI : œil ≈ 0,24 du diamètre de la tête, amande sombre
  if (F.happy) { quadStroke(g, [x - 15, y + 6], [x, y - 14], [x + 15, y + 6], 7); return; }
  if (F.squeeze) { stroke(g, [[x + side * 14, y - 12], [x - side * 10, y], [x + side * 14, y + 12]], 7); return; }
  if (lid >= 0.95) { quadStroke(g, [x - 16, y + 2], [x, y + 12], [x + 16, y + 2], 7); return; }   // endormi : ∪
  const lx = x + look * 5; if (F.lookDown) y += 5;
  if (F.wide) {   // choqué : grand blanc + petite pupille
    ell(g, x, y, 22, 25, '#ffffff', 6); ell(g, x + Math.max(-13, Math.min(13, look * 10)), y + 2, 6, 7, INK, 0); return;   // 20/12 la pupille va VERS ce qu'il regarde (Bryan : « impressionné mais il ne regarde même pas le piano »)
  }
  const r = F.small ? 0.7 : 1, Rx = rx * r, Ry = ry * r;
  ell(g, lx, y, Rx, Ry, INK, 0);
  {   // iris presque uni, un peu plus clair en bas (TOI)
    g.save(); g.beginPath(); g.ellipse(lx, y, Rx, Ry, 0, 0, Math.PI * 2); g.clip();
    const gr = g.createLinearGradient(0, y - Ry, 0, y + Ry); gr.addColorStop(0.55, 'rgba(70,50,150,0)'); gr.addColorStop(1, 'rgba(90,70,175,0.7)');
    g.fillStyle = gr; g.fillRect(lx - Rx, y - Ry, Rx * 2, Ry * 2); g.restore(); }
  ell(g, lx - side * 5 - 1, y - Ry * 0.35 + 2, 3.6, 4, 'rgba(255,255,255,0.9)', 0);   // petit reflet
  // paupière : trait courbe épais qui suit le haut de l'iris, prolongé au coin extérieur (TOI)
  const cut = y - Ry + 2 * Ry * Math.max(0.06, lid), tilt = (F.slant || 0) * side * 6, inX = x - side * (Rx + 1), outX = x + side * (Rx + 8);
  const ch = F.chute || 0, yIn = cut + tilt + 1 - ch, yOut = cut - tilt + 3 + ch, arch = 7 * (1 - Math.min(1, lid * 1.4)) + 2;
  g.save(); g.beginPath(); g.ellipse(lx, y, Rx + 2, Ry + 2, 0, 0, Math.PI * 2); g.clip();
  const inF = inX - side * 14, outF = outX + side * 14; g.fillStyle = headCol; g.beginPath(); g.moveTo(inF, y - Ry - 8); g.lineTo(outF, y - Ry - 8); g.lineTo(outF, yOut); g.lineTo(outX, yOut); g.quadraticCurveTo(x, cut - arch, inX, yIn); g.lineTo(inF, yIn); g.closePath(); g.fill(); g.restore();
  quadStroke(g, [inX, yIn], [x, cut - arch], [outX, yOut], 8);
  if (F._lashes) {   // fille : deux petits cils au coin extérieur
    stroke(g, [[outX - side * 2, yOut - 1], [outX + side * 9, yOut - 9]], 5);
    stroke(g, [[outX - side * 9, yOut - 4], [outX - side * 3, yOut - 13]], 5);
  }
}
function mouthTOI(g, kind, x, y, t) {
  switch (kind) {
    case 'dash': stroke(g, [[x - 9, y], [x + 9, y - 1]], 6); break;
    case 'smile': quadStroke(g, [x - 16, y - 4], [x, y + 10], [x + 16, y - 4], 6); break;
    case 'none': quadStroke(g, [x - 10, y + 1], [x, y + 3], [x + 10, y], 6); break;   // 12/12 Bryan : tout le monde a une bouche (TOI)
    case 'smirk': quadStroke(g, [x - 12, y + 2], [x + 4, y + 6], [x + 16, y - 6], 6); break;
    case 'frown': quadStroke(g, [x - 14, y + 6], [x, y - 6], [x + 14, y + 6], 6); break;
    case 'o': ell(g, x + 4, y, 6, 7, '#5a1e3a', 5); break;
    case 'O': ell(g, x, y + 4, 13, 17, '#5a1e3a', 6); ell(g, x, y + 13, 7, 5, '#e8707e', 0); break;
    case 'talk': { const o = 0.5 + 0.5 * Math.sin(t * 16); if (o < 0.3) stroke(g, [[x - 9, y], [x + 9, y]], 6); else { ell(g, x, y + 2, 11, 4 + 8 * o, '#5a1e3a', 5.5); } break; }
    case 'grin': shape(g, c => { c.moveTo(x - 22, y - 4); c.quadraticCurveTo(x, y + 26, x + 22, y - 4); c.closePath(); }, '#5a1e3a', 6);
      shape(g, c => { c.moveTo(x - 18, y - 2); c.lineTo(x + 18, y - 2); c.lineTo(x + 14, y + 4); c.lineTo(x - 14, y + 4); c.closePath(); }, '#ffffff', 0); break;
    case 'laugh': shape(g, c => { c.moveTo(x - 26, y - 6); c.quadraticCurveTo(x, y + 36, x + 26, y - 6); c.closePath(); }, '#5a1e3a', 6);
      ell(g, x + 2, y + 14, 11, 6, '#e8707e', 0); break;
    case 'wave': { const p = []; for (let i = 0; i <= 10; i++) p.push([x - 15 + i * 3, y + 3 * Math.sin(i * 1.4 + t * 6)]); stroke(g, p, 5); break; }
    case 'souffle': ell(g, x, y + 3, 8 + 1.5 * Math.sin(t * 30), 9, '#5a1e3a', 6); stroke(g, [[x - 13, y - 9], [x - 9, y - 4]], 4); stroke(g, [[x + 13, y - 9], [x + 9, y - 4]], 4); break;
    case 'teeth': shape(g, c => rrect(c, x - 18, y - 7, x + 18, y + 8, 5), '#ffffff', 5.5); stroke(g, [[x - 16, y], [x + 16, y]], 3); break;
    default: stroke(g, [[x - 9, y], [x + 9, y]], 6);
  }
}

// ------------------------------------------------------------------ cheveux
const hairBack = withRim(_hairBack, 14), hairFront = withRim(_hairFront, 14);
function _hairBack(g, H, hc, col, x) {
  if (x.longHair || x.pigtails) {
    shape(g, c => { c.moveTo(H.cx - H.rx * 1.08, hc - 10); c.quadraticCurveTo(H.cx - H.rx * 1.25, hc + H.ry * 1.3, H.cx - H.rx * 0.95, hc + H.ry * 1.55);
      c.lineTo(H.cx + H.rx * 0.95, hc + H.ry * 1.55); c.quadraticCurveTo(H.cx + H.rx * 1.25, hc + H.ry * 1.3, H.cx + H.rx * 1.08, hc - 10); c.closePath(); }, col);
  }
  if (x.pigtails) for (const s of [-1, 1]) ell(g, H.cx + s * H.rx * 1.22, hc + H.ry * 0.55, 38, 70, col, LW, s * 0.25);
  if (x.ponytail) {   // queue de cheval : grosse mèche qui dépasse derrière la tête, côté opposé au regard
    const s = H.facing ? -H.facing : 1;
    shape(g, c => { c.moveTo(H.cx + s * H.rx * 0.6, hc - H.ry * 0.7); c.quadraticCurveTo(H.cx + s * H.rx * 1.6, hc - H.ry * 0.4, H.cx + s * H.rx * 1.35, hc + H.ry * 1.05);
      c.quadraticCurveTo(H.cx + s * H.rx * 1.05, hc + H.ry * 0.5, H.cx + s * H.rx * 0.8, hc - H.ry * 0.2); c.closePath(); }, col);
  }
}
function _hairFront(g, H, hc, col, style, x, seed, facing) {
  const { cx, rx, ry } = H, top = hc - ry;
  if (style === 'cap') {
    shape(g, c => { c.moveTo(cx - rx * 1.02, hc - ry * 0.2); c.bezierCurveTo(cx - rx, top - 30, cx + rx, top - 30, cx + rx * 1.02, hc - ry * 0.2); c.closePath(); }, x.cap || '#c83a3a');
    if (x.swimcap) { stroke(g, [[cx - rx * 0.9, hc - ry * 0.24], [cx + rx * 0.9, hc - ry * 0.24]], 6, mul(x.cap || '#2a6ad8', 0.75)); return; }   // 13/12 bonnet de bain : pas de visière
    ell(g, cx + (facing || 0.35) * rx * 0.55, hc - ry * 0.22, rx * 0.72, 17, mul(x.cap || '#c83a3a', 0.8));   // visière
    return;
  }
  if (style === 'curly') {
    for (let i = 0; i < 11; i++) { const a = Math.PI * (1.02 + 0.96 * i / 10); ell(g, cx + Math.cos(a) * rx * 0.98, hc + Math.sin(a) * ry * 0.98 - 4, 34, 30, col, LW); }
    ell(g, cx, top + 18, rx * 0.8, 34, col, 0);
    return;
  }
  if (style === 'bob') {   // carré (prof TOI) : casque de cheveux qui encadre le visage jusqu'au menton + frange droite
    for (const sd of [-1, 1]) shape(g, c => { c.moveTo(cx + sd * rx * 0.55, top + 6); c.quadraticCurveTo(cx + sd * rx * 1.25, hc - ry * 0.4, cx + sd * rx * 1.14, hc + ry * 1.05);
      c.lineTo(cx + sd * rx * 0.74, hc + ry * 1.0); c.quadraticCurveTo(cx + sd * rx * 0.86, hc, cx + sd * rx * 0.45, hc - ry * 0.4); c.closePath(); }, col);
    shape(g, c => { c.moveTo(cx - rx * 1.0, hc - ry * 0.2); c.bezierCurveTo(cx - rx * 1.06, top - 30, cx + rx * 1.06, top - 30, cx + rx * 1.0, hc - ry * 0.2);
      c.lineTo(cx + rx * 0.5, hc - ry * 0.42); c.lineTo(cx + facing * 14 + 8, hc - ry * 0.5); c.lineTo(cx + facing * 14 - 18, hc - ry * 0.3); c.lineTo(cx - rx * 0.55, hc - ry * 0.45); c.closePath(); }, col);
    shape(g, c => { c.moveTo(cx - rx * 0.2, top + 10); c.quadraticCurveTo(cx, top - 6, cx + rx * 0.25, top + 14); }, null, 5);
    return;
  }
  if (style === 'spiky') {   // rouquin TOI : calotte + grosse mèche en virgule au milieu du front
    shape(g, c => { c.moveTo(cx - rx * 1.04, hc - ry * 0.05); c.bezierCurveTo(cx - rx * 1.15, top - 50, cx + rx * 1.15, top - 50, cx + rx * 1.04, hc - ry * 0.05);
      c.lineTo(cx + rx * 0.82, hc - ry * 0.42); c.lineTo(cx + rx * 0.5, hc - ry * 0.38); c.lineTo(cx + rx * 0.2, hc - ry * 0.52); c.lineTo(cx + 6 + facing * 10, hc - ry * 0.12);
      c.lineTo(cx - rx * 0.12, hc - ry * 0.5); c.lineTo(cx - rx * 0.5, hc - ry * 0.4); c.lineTo(cx - rx * 0.85, hc - ry * 0.45); c.closePath(); }, col);
    celShade(g, c => { c.ellipse(cx, top + 30, rx * 0.95, 60, 0, 0, Math.PI * 2); }, mul(col, 0.82), 0, 16, col);
    shape(g, c => { c.moveTo(cx - 20, top - 12); c.quadraticCurveTo(cx + 10, top - 50, cx + 40, top - 30); }, null, 6);
    return;
  }
  if (style === 'bun') ell(g, cx + 6, top - 16, 40, 34, col);
  if (x.lashes) for (const s of [-1, 1]) shape(g, c => { c.moveTo(cx + s * rx * 0.62, hc - ry * 0.7); c.quadraticCurveTo(cx + s * rx * 1.12, hc - ry * 0.2, cx + s * rx * 0.98, hc + ry * 0.55);
    c.quadraticCurveTo(cx + s * rx * 0.86, hc + ry * 0.1, cx + s * rx * 0.7, hc - ry * 0.3); c.closePath(); }, col);   // mèches le long des joues (fille lisible)
  // frange / casque de cheveux : calotte + mèches
  shape(g, c => {
    c.moveTo(cx - rx * 1.03, hc - ry * (x.longHair ? -0.25 : 0.12));
    c.bezierCurveTo(cx - rx * 1.05, top - 34, cx + rx * 1.05, top - 34, cx + rx * 1.03, hc - ry * (x.longHair ? -0.25 : 0.12));
    const n = 6;
    for (let i = n; i >= 0; i--) { const xx = cx - rx + 2 * rx * i / n, yy = hc - ry * (0.32 + 0.12 * rnd(seed, i)) + (i % 2 ? 14 : 0); c.lineTo(xx + facing * 10, yy); }
    c.closePath();
  }, col);
}

// ------------------------------------------------------------------ corps complet
/**
 * Dessine un perso style TOI dans le contexte g (carte 600 × 1000).
 * o : tenue (outfitOf de chars2d), x : détails, P : pose (look() de chars2d), opts : { facing, blink, t, seed, armPose, onArms, white, hairStyle, hoodie }
 */
// 11/12 gant blanc à 4 doigts façon TOI (paume + 3 doigts visibles + pouce, poignet à revers), orienté dans l'axe de l'avant-bras
// forme (21/12, poses façon TOI) : 'point' (index tendu), 'pouce' (pouce levé), 'v' (deux doigts), sinon main ouverte / poing
export function glove(g, hx, hy, elbow, side, S, col, fist, held, forme, pans) {   // pans : un pansement à chaque doigt (30/12)
  const sparadrap = (k, y, w = 21) => { if (!pans) return; g.save(); g.translate(0, y); shape(g, c => rrect(c, -w / 2 * k, -7 * k, w / 2 * k, 7 * k, 3 * k), '#f0a878', 4); shape(g, c => rrect(c, -4 * k, -4 * k, 4 * k, 4 * k, 1.5 * k), '#ffe2c8', 0); g.restore(); };
  if (forme === 'point' || forme === 'pouce' || forme === 'v') fist = true;
  const ang = Math.atan2(hy - elbow[1], hx - elbow[0]);
  g.save(); g.translate(hx, hy); g.rotate(ang - Math.PI / 2); const k = S * 1.4;
  const shade = mul(col, 0.86);
  // revers du gant (poignet)
  shape(g, c => rrect(c, -26 * k, -30 * k, 26 * k, -12 * k, 8 * k), col, 6, 5 * k);
  if (held === 'juice_bottle') {   // 14/12 Bryan : bouteille de jus TENUE (dessinée derrière la main, doigts refermés dessus, toujours droite)
    fist = true; g.save(); g.rotate(-(ang - Math.PI / 2)); const b = k * 1.15;
    shape(g, c => { c.moveTo(-9 * b, -118 * b); c.lineTo(-9 * b, -104 * b); c.quadraticCurveTo(-22 * b, -96 * b, -22 * b, -80 * b); c.lineTo(-22 * b, 40 * b); c.quadraticCurveTo(-22 * b, 46 * b, -16 * b, 46 * b);
      c.lineTo(16 * b, 46 * b); c.quadraticCurveTo(22 * b, 46 * b, 22 * b, 40 * b); c.lineTo(22 * b, -80 * b); c.quadraticCurveTo(22 * b, -96 * b, 9 * b, -104 * b); c.lineTo(9 * b, -118 * b); c.closePath(); }, '#eaf4fa', 5);
    shape(g, c => rrect(c, -19 * b, -74 * b, 19 * b, 43 * b, 4 * b), '#f2c230', 0);   // le jus
    shape(g, c => rrect(c, -22 * b, -30 * b, 22 * b, 14 * b, 0), '#fbf6ea', 3);   // étiquette
    shape(g, c => rrect(c, -22 * b, 4 * b, 22 * b, 12 * b, 0), '#d8262a', 0);
    g.fillStyle = '#d8262a'; g.font = `900 ${9 * b}px "Noto Sans JP", sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('りんご', 0, -19 * b); g.fillText('ジュース', 0, -7 * b);
    shape(g, c => rrect(c, -11 * b, -130 * b, 11 * b, -116 * b, 3 * b), '#2a8a3a', 4);   // bouchon vert
    g.restore();
  }
  if (!fist) {   // doigts (derrière la paume), légèrement écartés
    for (const [dx, len, rot] of [[-17, 34, 0.22], [-2, 40, 0.04], [13, 36, -0.14]]) {
      g.save(); g.translate(dx * k * side, 10 * k); g.rotate(rot * side);
      shape(g, c => rrect(c, -8.5 * k, 0, 8.5 * k, len * k, 8.5 * k), col, 6, 5 * k); sparadrap(k, (len - 11) * k); g.restore(); }
  }
  // paume
  const palm = c => c.ellipse(0, 6 * k, 25 * k, 22 * k, 0, 0, Math.PI * 2);
  if (SOFT()) {   // 21/12 gant façon TOI : blanc lavande, bords qui tournent (ombre douce), plis du dos de la main
    shape(g, palm, col, 0, 9 * k);
    for (const [x0, y0, x1, y1, cxq, cyq] of [[-12, -4, -2, -6, -7, -8], [2, -6, 12, -3, 7, -7], [-15, 14, -4, 18, -10, 19]])
      quadStroke(g, [x0 * k * side, y0 * k], [cxq * k * side, cyq * k], [x1 * k * side, y1 * k], 2.2, shadeCol(col, 0.45));
    shape(g, palm, null, 6);
  } else {
  shape(g, palm, col, 6);
  g.save(); g.beginPath(); palm(g); g.clip();
  g.fillStyle = shade; g.beginPath(); g.ellipse(side * 14 * k, 14 * k, 18 * k, 20 * k, 0, 0, Math.PI * 2); g.fill(); g.restore();
  shape(g, palm, null, 6); }
  if (fist && forme !== 'point' && forme !== 'pouce') for (const dx of [-11, 0, 11]) stroke(g, [[dx * k, 12 * k], [dx * k, 26 * k]], 3, mul(col, 0.6));
  if (fist && pans) for (const dx of [-13, 3]) { g.save(); g.translate(dx * k, 0); sparadrap(k, 17 * k, 14); g.restore(); }
  if (typeof held === 'string' && !['juice_bottle', 'pen', 'phone', 'coin', 'alarm_clock'].includes(held) && typeof window !== 'undefined' && window.__propSprite) {
    const sp = window.__propSprite.get(held);   // 14/12 objet de la bibliothèque dessiné DANS la main (doigts refermés dessus, toujours droit)
    if (sp) { fist = true; g.save(); g.rotate(-(ang - Math.PI / 2)); const u = Math.max(90, Math.min(sp.max || 330, sp.h / 0.00216 * 1.5)) * S;   // un peu plus gros que nature (lisible), jamais minuscule
      if (sp.anse) { g.drawImage(sp.img, -u * sp.anse[0], 16 * k - u * sp.anse[1], u, u); g.restore(); } else {   // 29/12 sac qui PEND : la main serre le nœud ou l'anse, le sac est dessous
      const big = sp.h > 0.3, dx = big ? side * u * (sp.bord || 0.34) : 0;   // sp.bord : objet à écran ou à texte, tenu plus au bord (le pouce ne couvre rien)
        // 16/12 grand objet (poêle) : la main le tient par le bord, il part VERS L'EXTÉRIEUR (jamais devant le visage)
      g.drawImage(sp.img, -u / 2 + dx, -u * (big ? 0.5 : 0.62), u, u); g.restore(); } } }
  if (held === 'pen') {   // stylo tenu (TOI : stylo rose, pointe dorée)
    g.save(); g.translate(0, 10 * k); g.rotate(-side * 1.15); shape(g, c => rrect(c, -5 * k, -62 * k, 5 * k, 40 * k, 4 * k), '#f08ab0', 4);
    shape(g, c => { c.moveTo(-5 * k, 40 * k); c.lineTo(5 * k, 40 * k); c.lineTo(0, 54 * k); c.closePath(); }, '#e8b84a', 4); g.restore(); }
  if (held === 'phone') {   // téléphone tenu (élèves TOI) : on voit le DOS (coque + objectif), l'écran est tourné vers l'élève
    g.save(); g.translate(0, 30 * k); g.rotate(-side * 0.5); shape(g, c => rrect(c, -20 * k, -6 * k, 20 * k, 62 * k, 8 * k), '#3a3f5a', 5);
    shape(g, c => rrect(c, -15 * k, -1 * k, 0, 18 * k, 5 * k), '#23263a', 0); ell(g, -10 * k, 4 * k, 3.5 * k, 3.5 * k, '#7a86b8', 0); ell(g, -5 * k, 12 * k, 3.5 * k, 3.5 * k, '#7a86b8', 0); g.restore(); }
  if (held === 'coin') {   // pièce de 1 € entre les doigts
    ell(g, 0, 44 * k, 27 * k, 27 * k, '#f2c14a', 6); ell(g, 0, 44 * k, 17 * k, 17 * k, '#dfe3ec', 0);
    g.save(); g.fillStyle = '#2a2a3a'; g.font = `900 ${20 * k}px sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('1', 0, 45 * k); g.restore(); }
  if (held === 'alarm_clock') {   // 13/12 réveil rouge à deux cloches, cadran avec la molette des âges (longue « choisir ton âge »)
    const cy = 40 * k;
    for (const s of [-1, 1]) { ell(g, s * 24 * k, cy - 34 * k, 13 * k, 11 * k, '#f2c14a', 5); }
    stroke(g, [[-20 * k, cy + 34 * k], [-28 * k, cy + 46 * k]], 6, '#3a2a2a'); stroke(g, [[20 * k, cy + 34 * k], [28 * k, cy + 46 * k]], 6, '#3a2a2a');
    ell(g, 0, cy, 40 * k, 40 * k, '#d8433a', 6); ell(g, 0, cy, 30 * k, 30 * k, '#fbf6ea', 3);
    g.save(); g.fillStyle = '#2a2a3a'; g.font = `900 ${10 * k}px sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
    for (let i = 0; i < 12; i++) { const an = i / 12 * Math.PI * 2; g.fillRect(Math.sin(an) * 25 * k - 1.2 * k, cy - Math.cos(an) * 25 * k - 1.2 * k, 2.4 * k, 2.4 * k); }
    g.restore(); stroke(g, [[0, cy], [0, cy - 20 * k]], 4, '#2a2a3a'); stroke(g, [[0, cy], [13 * k, cy + 6 * k]], 4, '#2a2a3a');
    ell(g, 0, cy, 4 * k, 4 * k, '#d8433a', 0); shape(g, c => rrect(c, -8 * k, cy - 52 * k, 8 * k, cy - 42 * k, 3 * k), '#9aa0aa', 4); }
  if (forme === 'point') {   // index tendu au BORD de la main, deux doigts repliés à côté, pouce écarté en L (24/12 : au centre du poing, on lisait un doigt d'honneur)
    for (const [dx, len] of [[17, 17], [3, 21]]) shape(g, c => rrect(c, (dx * side - 8) * k, 6 * k, (dx * side + 8) * k, (12 + len) * k, 8 * k), col, 5, 4 * k);
    g.save(); g.translate(-side * 14 * k, 12 * k); shape(g, c => rrect(c, -9.5 * k, 0, 9.5 * k, 58 * k, 9.5 * k), col, 6, 5 * k); g.restore(); }
  if (forme === 'v') {   // deux doigts écartés (V)
    for (const [dx, rot] of [[-12, 0.28], [4, -0.12]]) { g.save(); g.translate(dx * k * side, 14 * k); g.rotate(rot * side);
      shape(g, c => rrect(c, -8.5 * k, 0, 8.5 * k, 44 * k, 8.5 * k), col, 6, 5 * k); g.restore(); } }
  if (forme === 'pouce') {   // pouce levé : toujours vers le HAUT de l'image, quel que soit l'angle du bras
    g.save(); g.rotate(-(ang - Math.PI / 2)); g.save(); g.translate(-side * 9 * k, -8 * k); g.rotate(-side * 0.16);   // 24/12 : pouce épais au bord, doigts repliés à l'horizontale (au centre du poing il se lisait comme un doigt)
    shape(g, c => rrect(c, -11 * k, -36 * k, 11 * k, 12 * k, 11 * k), col, 6, 5 * k); g.restore();
    for (let i = 0; i < 3; i++) { const x0 = (side > 0 ? -12 : -27) * k; shape(g, c => rrect(c, x0, (-9 + 13 * i) * k, x0 + 39 * k, (5 + 13 * i) * k, 7 * k), col, 5, 3 * k); } g.restore();
  } else {   // pouce
    const L = forme === 'point';
    g.save(); g.translate(-side * 22 * k, L ? 4 * k : 0); g.rotate(side * (L ? 1.05 : 0.9));
    shape(g, c => rrect(c, -8 * k, -4 * k, 8 * k, (L ? 29 : 26) * k, 8 * k), col, 6, 5 * k); sparadrap(k, 13 * k, 19); g.restore(); }
  g.restore();
}

// ------------------------------------------------------------------ jambes souples (21/12, TOI « grand-mère »)
// Deux os (cuisse, tibia) qui plient au genou, pantalon avec ourlet et plis, basket avec semelle, bande et lacets.
// top, foot : hanche et cheville ; av : côté où part le genou (-1 | 1) ; kn : part visible du pli (1 de profil, ~0,5 de face)
function jambeSouple(g, top, foot, av, kn, len, S, col, shoe, bande, dir, pitch) {
  const L = len / 2, dx = foot[0] - top[0], dy = foot[1] - top[1], d = Math.hypot(dx, dy) || 1, h = Math.sqrt(Math.max(0, L * L - d * d / 4)) * kn;
  let nx = dy / d, ny = -dx / d; if (nx * av < 0) { nx = -nx; ny = -ny; }
  const mid = [(top[0] + foot[0]) / 2, (top[1] + foot[1]) / 2], knee = [mid[0] + nx * h, mid[1] + ny * h], ctl = [2 * knee[0] - mid[0], 2 * knee[1] - mid[1]];
  // basket (derrière l'ourlet)
  const sg = Math.sign(dir) || 1, f = S * (0.98 + 0.2 * Math.abs(dir));
  g.save(); g.translate(foot[0], foot[1]); g.rotate(pitch * sg); g.scale(sg * f, S * 1.15); g.translate(0, -4);
  if (shoe === 'chaussettes' || shoe === 'chaussettes_trou') {   // 29/12 en chaussettes : rayées, et le gros orteil qui sort du trou
    const cs = c => { c.moveTo(-26, 30); c.quadraticCurveTo(-38, 8, -30, -34); c.lineTo(18, -34); c.quadraticCurveTo(20, -8, 46, -4); c.quadraticCurveTo(72, 4, 66, 30); c.closePath(); };
    shape(g, cs, '#fff3d8', LW * 0.8, 9); g.save(); g.beginPath(); cs(g); g.clip(); for (const x of [-22, 4, 30]) stroke(g, [[x + 8, -20], [x - 2, 34]], 12, '#e0405a'); ell(g, -30, 24, 14, 14, '#e0405a', 0); g.restore(); shape(g, cs, null, LW * 0.8);
    if (shoe === 'chaussettes_trou') { ell(g, 58, 12, 19, 17, '#ffffff', 6); stroke(g, [[66, 0], [73, 6]], 4); }
    g.restore();
  } else {
  const haut = c => { c.moveTo(-35, 24); c.lineTo(-34, -6); c.quadraticCurveTo(-32, -26, -6, -26); c.lineTo(16, -24); c.quadraticCurveTo(28, -4, 48, 0); c.quadraticCurveTo(68, 6, 66, 24); c.closePath(); };
  shape(g, haut, shoe, LW * 0.8, 9);
  stroke(g, [[-14, 18], [2, -4]], 8, bande); stroke(g, [[2, 18], [16, -2]], 8, bande);
  for (const k of [0, 1]) stroke(g, [[22 + k * 10, -8 + k * 5], [30 + k * 10, -14 + k * 6]], 4, INK);
  shape(g, c => rrect(c, -39, 15, 70, 32, 8), '#ffffff', LW * 0.7); stroke(g, [[-30, 25], [60, 25]], 3, '#c3c7dc');
  g.restore();
  }
  const fin = [foot[0] - (foot[0] - ctl[0]) * 0.09, foot[1] - 20 * S];   // le pantalon s'arrête au-dessus de la basket
  { const tx = fin[0] - ctl[0], ty = fin[1] - ctl[1], tl = Math.hypot(tx, ty) || 1; tube(g, [top, ctl, [fin[0] - tx / tl * 30 * S, fin[1] - ty / tl * 30 * S]], 64 * S, col); }   // le bout rond du tube reste caché dans l'ourlet
  // direction du tibia au pied (pour l'ourlet) et plis
  const ex = foot[0] - ctl[0], ey = foot[1] - ctl[1], el = Math.hypot(ex, ey) || 1, a = Math.atan2(ey, ex) - Math.PI / 2, pc = shadeCol(col, 0.55);
  g.save(); g.translate(fin[0], fin[1]); g.rotate(a * 0.95);
  shape(g, c => { c.moveTo(-34 * S, -34 * S); c.lineTo(34 * S, -34 * S); c.quadraticCurveTo(38 * S, -10, 40 * S, 8); c.quadraticCurveTo(0, 17, -40 * S, 8); c.quadraticCurveTo(-38 * S, -10, -34 * S, -34 * S); c.closePath(); }, col, 0, 9);
  for (const k of [-1, 1]) quadStroke(g, [k * 34 * S, -40 * S], [k * 38 * S, -10], [k * 40 * S, 8], LW);
  quadStroke(g, [-40 * S, 8], [0, 17], [40 * S, 8], LW);
  quadStroke(g, [-36 * S, -4], [0, 5], [36 * S, -4], 3, pc);
  quadStroke(g, [-26 * S, -30], [-8, -20], [12 * S, -26], 4, pc); g.restore();
  const pk = Math.min(1, h / 26);   // plis au creux du genou : d'autant plus marqués qu'il est plié
  g.save(); g.globalAlpha = 0.35 + 0.65 * pk; for (const k of [-1, 1]) quadStroke(g, [knee[0] - nx * 24 * S, knee[1] - ny * 24 * S + k * 9], [knee[0] - nx * 8, knee[1] - ny * 8 + k * 5], [knee[0] + nx * 6, knee[1] + ny * 6 + k * 13], 4, pc); g.restore();
}

// ------------------------------------------------------------------ robots et faux robot (23/12, longue « dernier humain »)
// Un robot garde les YEUX, sourcils et bouches des persos (l'émotion se lit pareil) sur une plaque claire ; tout le reste est en métal.
// x.robot = { metal, plaque, gant, forme: 'boite' | 'dome' | 'tv', dessus: 'antenne' | 'helice' | 'couettes' | 'ampoule' | 'ressort' | null,
//             coiffe: 'kepi' | 'toque' | 'melon' | 'paille' | 'casquette' | null, meche: '#…' (cheveux qui dépassent sous la coque), gel: true (givre et glaçons), klaxon: true, moustache: '#…', torse: 'cadran' | 'tablier' | 'manteau', voyant: '#…' }
const boulon = (g, px, py, r, col) => { ell(g, px, py, r, r, mul(col, 1.15), 4); stroke(g, [[px - r * 0.5, py - r * 0.5], [px + r * 0.5, py + r * 0.5]], 3.5, INK); };

function robotBras(g, a, S, col) {   // tuyau annelé : anneaux en travers du bras
  const [q0, q1, q2] = a.pts, L = Math.hypot(q2[0] - q0[0], q2[1] - q0[1]) + 1, pc = mul(col, 0.66);
  const B = (u) => [(1 - u) * (1 - u) * q0[0] + 2 * u * (1 - u) * q1[0] + u * u * q2[0], (1 - u) * (1 - u) * q0[1] + 2 * u * (1 - u) * q1[1] + u * u * q2[1]];
  const n = Math.max(3, Math.round(L / 26));
  for (let i = 1; i < n; i++) { const u = 0.1 + 0.72 * i / n, p = B(u), q = B(u + 0.02), dx = q[0] - p[0], dy = q[1] - p[1], l = Math.hypot(dx, dy) || 1, nx = -dy / l * 21 * S, ny = dx / l * 21 * S;
    quadStroke(g, [p[0] - nx, p[1] - ny], [p[0] + dx / l * 9, p[1] + dy / l * 9], [p[0] + nx, p[1] + ny], 5, pc); }
}

function robotTorse(g, R, { cx, shoulderY, hip, S, bw, tw, jacket, t, seed, back, sit }) {
  const dk = mul(jacket, 0.72), y0 = shoulderY + 34, y1 = hip - 26, w = 66 * S;
  for (const s of [-1, 1]) { boulon(g, cx + s * (tw - 24), shoulderY + 34, 8, jacket); boulon(g, cx + s * (bw - 20), hip - 18, 7, jacket); }
  if (back) { shape(g, c => rrect(c, cx - w * 0.8, y0 + 10, cx + w * 0.8, y1 - 30, 14), dk, 5); for (let i = 0; i < 4; i++) stroke(g, [[cx - w * 0.5, y0 + 40 + i * 26], [cx + w * 0.5, y0 + 40 + i * 26]], 8, INK); return; }
  if (R.torse === 'manteau') {   // grand manteau d'inspecteur : revers, ceinture, badge
    shape(g, c => { c.moveTo(cx - 30, shoulderY + 6); c.lineTo(cx, shoulderY + 96); c.lineTo(cx + 30, shoulderY + 6); c.closePath(); }, '#d6dae6', 5);
    shape(g, c => { c.moveTo(cx - 9, shoulderY + 16); c.lineTo(cx + 9, shoulderY + 16); c.lineTo(cx + 12, shoulderY + 76); c.lineTo(cx, shoulderY + 90); c.lineTo(cx - 12, shoulderY + 76); c.closePath(); }, '#e8203a', 4);
    for (const s of [-1, 1]) shape(g, c => { c.moveTo(cx + s * 30, shoulderY); c.lineTo(cx + s * 72, shoulderY + 20); c.lineTo(cx + s * 56, shoulderY + 58); c.lineTo(cx + s * 66, shoulderY + 72); c.lineTo(cx, shoulderY + 128); c.closePath(); }, mul(jacket, 1.18), 5);
    stroke(g, [[cx, shoulderY + 128], [cx, hip + 6]], 5, dk); shape(g, c => rrect(c, cx - bw - 6, hip - 76, cx + bw + 6, hip - 50, 6), dk, 5); shape(g, c => rrect(c, cx - 20, hip - 82, cx + 20, hip - 44, 6), '#ffc62e', 5);
    shape(g, c => { for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 9 : 20; c[i ? 'lineTo' : 'moveTo'](cx + 62 + r * Math.cos(a), shoulderY + 112 + r * Math.sin(a)); } c.closePath(); }, '#ffc62e', 4); return; }
  if (R.torse === 'tablier') {   // tablier à cœur (Maman nounou)
    for (const s of [-1, 1]) stroke(g, [[cx + s * 46, shoulderY + 4], [cx + s * 50, shoulderY + 66]], 12, INK), stroke(g, [[cx + s * 46, shoulderY + 4], [cx + s * 50, shoulderY + 66]], 6, '#ffffff');
    shape(g, c => { c.moveTo(cx - 62 * S, shoulderY + 58); c.lineTo(cx + 62 * S, shoulderY + 58); c.lineTo(cx + 70 * S, hip - 96); c.lineTo(cx + 92 * S, hip + 4); c.quadraticCurveTo(cx, hip + 30, cx - 92 * S, hip + 4); c.lineTo(cx - 70 * S, hip - 96); c.closePath(); }, '#ffffff', 6, 12);
    const hx = cx, hy = shoulderY + 112, k = 1.35 + 0.08 * Math.sin(t * 6); shape(g, c => { c.moveTo(hx, hy + 24 * k); c.bezierCurveTo(hx - 40 * k, hy - 4 * k, hx - 20 * k, hy - 32 * k, hx, hy - 12 * k); c.bezierCurveTo(hx + 20 * k, hy - 32 * k, hx + 40 * k, hy - 4 * k, hx, hy + 24 * k); c.closePath(); }, '#ff4a6a', 5);
    shape(g, c => rrect(c, cx - 44, hip - 66, cx + 44, hip - 18, 8), '#ffe9f0', 4); return; }
  // cadran : jauge dont l'aiguille tremble, trois voyants, grille
  shape(g, c => rrect(c, cx - w, y0, cx + w, y1, 20), mul(jacket, 1.22), 6, 8); const gy = y0 + 52, an = -Math.PI / 2 + 0.7 * Math.sin(t * 1.9 + seed) + 0.08 * Math.sin(t * 17);
  shape(g, c => c.ellipse(cx - 18, gy, 35, 35, 0, 0, Math.PI * 2), '#fffdf2', 5); for (let i = -2; i <= 2; i++) { const a = -Math.PI / 2 + i * 0.5; stroke(g, [[cx - 18 + 24 * Math.cos(a), gy + 24 * Math.sin(a)], [cx - 18 + 30 * Math.cos(a), gy + 30 * Math.sin(a)]], 4, INK); }
  stroke(g, [[cx - 18, gy + 6], [cx - 18 + 25 * Math.cos(an), gy + 25 * Math.sin(an)]], 6, '#e8203a'); ell(g, cx - 18, gy + 4, 6, 6, INK, 0);
  ['#ff4a5a', '#ffc62e', '#4ad06a'].forEach((c, i) => ell(g, cx + 42, y0 + 26 + i * 27, 10, 10, Math.sin(t * 5 + i * 2.1 + seed) > -0.2 ? c : mul(c, 0.55), 4));
  for (let i = 0; i < 3; i++) if (y0 + 112 + i * 20 < y1 - 10) stroke(g, [[cx - w + 20, y0 + 112 + i * 20], [cx + w - 20, y0 + 112 + i * 20]], 8, dk);
}

function robotForme(R, H, hc, rxH, ryH) {
  const w = rxH * (R.forme === 'tv' ? 1.16 : 1.04), y0 = hc - ryH * (R.forme === 'tv' ? 0.88 : 1), y1 = hc + ryH * 0.98;
  return R.forme === 'dome' ? (c) => { c.moveTo(H.cx - w, y1 - 26); c.lineTo(H.cx - w, hc - 4); c.bezierCurveTo(H.cx - w, y0 - 26, H.cx + w, y0 - 26, H.cx + w, hc - 4); c.lineTo(H.cx + w, y1 - 26); c.quadraticCurveTo(H.cx + w, y1, H.cx + w - 26, y1); c.lineTo(H.cx - w + 26, y1); c.quadraticCurveTo(H.cx - w, y1, H.cx - w, y1 - 26); c.closePath(); }
    : (c) => rrect(c, H.cx - w, y0, H.cx + w, y1, R.forme === 'tv' ? 34 : 46);
}

function robotTete(g, R, { H, hc, rxH, ryH, turn, back }) {
  const m = R.metal, dk = mul(m, 0.74), at = Math.min(1, Math.abs(turn)), ts = Math.sign(turn), w = rxH * (R.forme === 'tv' ? 1.16 : 1.04), yb = hc + ryH * 0.98;
  if (R.meche) for (const s of [-1, 1]) if (!(ts && s === ts && at > 0.5)) shape(g, c => { const a = H.cx + s * w * 0.74; c.moveTo(a - 22, yb - 20); c.bezierCurveTo(a - 20, yb + 24, a + s * 12, yb + 46, a + s * 40, yb + 40); c.bezierCurveTo(a + s * 18, yb + 26, a + 24, yb + 6, a + 24, yb - 20); c.closePath(); }, R.meche, 6);
  for (let i = 0; i < 2; i++) shape(g, c => rrect(c, H.cx - 40 + i * 5, yb - 8 + i * 13, H.cx + 40 - i * 5, yb + 12 + i * 13, 9), i ? mul(m, 0.62) : mul(m, 0.8), 5);   // cou
  for (const s of [-1, 1]) { if (ts && s === ts && at > 0.6) continue; const ex = H.cx + s * (w + 7), ey2 = hc + 10; shape(g, c => rrect(c, ex - 15, ey2 - 30, ex + 15, ey2 + 30, 11), dk, 6); shape(g, c => rrect(c, ex + s * 12 - 8, ey2 - 16, ex + s * 12 + 8, ey2 + 16, 7), R.voyant || '#ffc62e', 5); }   // oreilles rondes
  const f = robotForme(R, H, hc, rxH, ryH); shape(g, f, m, 0, 0); celShade(g, f, dk, -20, -12, m, 9);
  g.save(); g.beginPath(); f(g); g.clip(); g.globalAlpha = 0.55; stroke(g, [[H.cx - w * 0.72, hc - ryH * 0.62], [H.cx - w * 0.42, hc - ryH * 0.88]], 15, '#ffffff'); g.restore();   // reflet du métal
  if (back) { for (let i = 0; i < 4; i++) stroke(g, [[H.cx - 46, hc - 24 + i * 24], [H.cx + 46, hc - 24 + i * 24]], 9, dk); }
  else {   // plaque du visage : elle glisse du côté où il regarde
    const px = H.cx + ts * at * rxH * 0.20, pw = w * (0.80 - 0.10 * at), pl = (c) => rrect(c, px - pw, hc - ryH * 0.58, px + pw, hc + ryH * 0.80, 40);
    shape(g, pl, R.plaque || '#eef6ff', 0, 0); celShade(g, pl, mul(R.plaque || '#eef6ff', 0.88), -14, -10, R.plaque || '#eef6ff', 10); shape(g, pl, null, 6); }
  for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) if (R.forme !== 'dome' || b > 0) boulon(g, H.cx + a * (w - 17), hc + (b < 0 ? -ryH * (R.forme === 'tv' ? 0.70 : 0.80) : ryH * 0.82), 7, m);
  shape(g, f, null, LW + 1);
}

// 28/12 longue « peur à toute la ville » : accessoires des villageois. Écharpe à pompons, sacoche de facteur, moustache fournie, coiffes (képi, casquette, bonnet).
function pompon(g, x, y, r, col) {
  const b = (c) => { for (let i = 0; i <= 18; i++) { const a = i * Math.PI / 9, k = r * (i % 2 ? 0.86 : 1.08); i ? c.lineTo(x + k * Math.cos(a), y + k * Math.sin(a)) : c.moveTo(x + k * Math.cos(a), y + k * Math.sin(a)); } c.closePath(); };
  shape(g, b, col, 5.5, 8);
  for (const [a, k] of [[0.6, 0.45], [2.4, 0.5], [4.2, 0.4], [5.4, 0.55]]) stroke(g, [[x + r * k * Math.cos(a), y + r * k * Math.sin(a)], [x + r * (k + 0.3) * Math.cos(a), y + r * (k + 0.3) * Math.sin(a)]], 3.5, mul(col, 0.72));
}
function echarpe(g, col, { cx, shoulderY, hip, t, seed, back, lean = 0 }) {   // rouleau autour du cou, deux pans, trois pompons au bout de chaque pan ; ils se balancent
  const y = shoulderY + 4, dk = mul(col, 0.8), L = hip - shoulderY;
  const pan = (x0, larg, long, ph, k) => {
    const sw = 7 * Math.sin(t * 2.1 + seed + ph), x1 = x0 + k * 10 + sw, y1 = y + long;
    const b = (c) => { c.moveTo(x0 - larg, y + 6); c.lineTo(x0 + larg, y + 6); c.quadraticCurveTo(x0 + larg + sw * 0.3, (y + y1) / 2, x1 + larg * 1.12, y1); c.lineTo(x1 - larg * 1.12, y1); c.quadraticCurveTo(x0 - larg + sw * 0.3, (y + y1) / 2, x0 - larg, y + 6); c.closePath(); };
    shape(g, b, col, 6, 8);
    for (const u of [0.42, 0.68]) stroke(g, [[x0 + (x1 - x0) * u - larg * 0.9, y + long * u], [x0 + (x1 - x0) * u + larg * 0.9, y + long * u]], 8, dk);
    for (const j of [-1, 0, 1]) pompon(g, x1 + j * larg * 1.05 + sw * 0.4, y1 + 13 + (j ? 0 : 7), 18, j ? '#ffc48a' : col);
  };
  if (!back) { pan(cx + 34, 21, L * 0.80, 0, 1); pan(cx - 24, 21, L * 0.52, 1.7, -1); } else pan(cx - 20, 22, L * 0.62, 0.6, -1);
  const r = (c) => c.ellipse(cx + lean * 0.4, y, 82, 31, 0, 0, Math.PI * 2); shape(g, r, col, 0, 0); celShade(g, r, dk, -8, -12, col, 8); shape(g, r, null, 6.5);
  for (const k of [-0.62, -0.2, 0.22, 0.64]) quadStroke(g, [cx + k * 82 - 8, y - 22 * Math.sqrt(1 - k * k)], [cx + k * 90, y + 4], [cx + k * 82 - 4, y + 25 * Math.sqrt(1 - k * k)], 5, dk);
}
function sacoche(g, col, { cx, shoulderY, hip, S, back }) {   // sacoche jaune de facteur, sangle en travers du buste
  const s = back ? -1 : 1, x = cx + s * 74, y = hip - 44, L = [[cx - s * 52, shoulderY + 4], [cx + s * 62, hip - 26]];
  stroke(g, L, 17, INK); stroke(g, L, 9, mul(col, 0.72)); shape(g, c => rrect(c, x - 52, y, x + 52, y + 84, 14), col, 6.5, 12);
  shape(g, c => { c.moveTo(x - 54, y + 2); c.lineTo(x + 54, y + 2); c.lineTo(x + 46, y + 44); c.quadraticCurveTo(x, y + 58, x - 46, y + 44); c.closePath(); }, mul(col, 1.08), 5.5, 6);
  shape(g, c => rrect(c, x - 10, y + 40, x + 10, y + 62, 4), '#8a4e28', 4.5);
}
function pardessus(g, col, { cx, shoulderY, hip, S, bw, back }) {   // manteau de ville : grand col à revers, chemise au milieu, deux rangs de boutons ; rien de plus (l'étoile de « torse: manteau » fait shérif)
  if (back) { stroke(g, [[cx, shoulderY + 30], [cx, hip - 8]], 4.5, mul(col, 0.7)); shape(g, c => rrect(c, cx - 46, hip - 62, cx + 46, hip - 42, 8), mul(col, 0.9), 5); return; }
  const y = shoulderY + 2, b = shoulderY + (hip - shoulderY) * 0.56;
  shape(g, c => { c.moveTo(cx - 36, y); c.lineTo(cx + 36, y); c.lineTo(cx, b); c.closePath(); }, '#fffaf0', 5);
  stroke(g, [[cx, b], [cx + 3, hip - 4]], 5.5, mul(col, 0.62));
  for (const k of [-1, 1]) shape(g, c => { c.moveTo(cx + k * 30, y - 8); c.lineTo(cx + k * 74, y + 10); c.lineTo(cx + k * 66, y + 50); c.lineTo(cx + k * 78, y + 60); c.lineTo(cx, b + 6); c.closePath(); }, mul(col, 1.12), 6, 8);
  for (const k of [-1, 1]) for (const u of [0.66, 0.84]) ell(g, cx + k * 25, shoulderY + (hip - shoulderY) * u, 8, 8, mul(col, 0.5), 4);
}
function tricolore(g, { cx, shoulderY, hip, back }) {   // l'écharpe du maire, de l'épaule à la hanche : on sait qui il est au premier coup d'œil
  const k = back ? -1 : 1, a = [cx - k * 66, shoulderY + 6], b = [cx + k * 74, hip - 22], dx = b[0] - a[0], dy = b[1] - a[1], n = Math.hypot(dx, dy), nx = -dy / n, ny = dx / n;
  const l = (o, w, c0) => stroke(g, [[a[0] + nx * o, a[1] + ny * o], [b[0] + nx * o, b[1] + ny * o]], w, c0);
  l(0, 50, INK); l(k * 13.5, 14, '#2f5fd0'); l(0, 14, '#ffffff'); l(-k * 13.5, 14, '#e8303a');
}
function robeLongue(g, col, { cx, hip, footY, t, seed }) {   // jupe longue à fleurs, par-dessus les jambes : elle s'évase et se balance
  const sw = 8 * Math.sin(t * 1.7 + seed), y1 = footY - 40, f = (c) => { c.moveTo(cx - 74, hip - 26); c.lineTo(cx + 74, hip - 26); c.quadraticCurveTo(cx + 92, (hip + y1) / 2, cx + 122 + sw, y1); c.quadraticCurveTo(cx + 60 + sw, y1 + 24, cx + sw, y1 + 10); c.quadraticCurveTo(cx - 60 + sw, y1 + 24, cx - 122 + sw, y1); c.quadraticCurveTo(cx - 92, (hip + y1) / 2, cx - 74, hip - 26); c.closePath(); };
  shape(g, f, col, 0, 0); celShade(g, f, mul(col, 0.8), -22, -10, col, 14); g.save(); g.beginPath(); f(g); g.clip();
  for (let i = 0; i < 26; i++) { const u = (i * 0.7549 + 0.3) % 1, v = (i * 0.5698 + 0.07) % 1, x = cx + (u - 0.5) * 2 * (76 + 46 * v) + sw * v, y = hip - 10 + v * (y1 - hip + 8); for (let k = 0; k < 5; k++) { const a = k * 1.257 + i; ell(g, x + 7.5 * Math.cos(a), y + 7.5 * Math.sin(a), 5.5, 5.5, i % 3 ? '#fff6e2' : '#ffd23a', 0); } ell(g, x, y, 4.5, 4.5, i % 3 ? '#ffb02e' : '#e8603a', 0); }
  g.restore(); shape(g, f, null, 7); shape(g, c => rrect(c, cx - 78, hip - 38, cx + 78, hip - 16, 8), mul(col, 0.72), 5.5);
}
function moustacheFournie(g, col, fx, y) {
  shape(g, c => { c.moveTo(fx, y); c.bezierCurveTo(fx - 14, y - 15, fx - 40, y - 12, fx - 52, y + 9); c.bezierCurveTo(fx - 36, y + 15, fx - 18, y + 16, fx, y + 8); c.bezierCurveTo(fx + 18, y + 16, fx + 36, y + 15, fx + 52, y + 9); c.bezierCurveTo(fx + 40, y - 12, fx + 14, y - 15, fx, y); c.closePath(); }, col, 5);
}
function coiffe(g, q, { H, hc, rxH, ryH, turn, back }) {   // q = { type: 'kepi' | 'casquette' | 'bonnet', col }
  const cx = H.cx, top = hc - ryH * 0.86, av = back ? 0 : Math.sign(turn) * Math.min(1, Math.abs(turn)) * 24;
  const bande = (y, w, c0) => { stroke(g, [[cx - rxH * 0.95, y], [cx, y + 17], [cx + rxH * 0.95, y]], w, c0); };
  if (q.type === 'kepi') {
    const c0 = q.col || '#22307a';
    shape(g, c => { c.moveTo(cx - rxH * 0.96, top + 34); c.lineTo(cx - rxH * 0.90, top - 44); c.quadraticCurveTo(cx, top - 66, cx + rxH * 0.90, top - 44); c.lineTo(cx + rxH * 0.96, top + 34); c.quadraticCurveTo(cx, top + 52, cx - rxH * 0.96, top + 34); c.closePath(); }, c0, 7, 10);
    shape(g, c => c.ellipse(cx, top - 46, rxH * 0.9, 15, 0, 0, Math.PI * 2), mul(c0, 1.25), 5.5); bande(top + 18, 12, '#ffc62e');
    if (!back) { shape(g, c => { c.moveTo(cx - rxH * 0.78 + av, top + 34); c.quadraticCurveTo(cx + av, top + 50, cx + rxH * 0.78 + av, top + 34); c.quadraticCurveTo(cx + av * 1.6, top + 88, cx - rxH * 0.78 + av, top + 34); c.closePath(); }, '#171c3c', 6); ell(g, cx + av, top - 12, 15, 17, '#ffc62e', 5); }
  }
  if (q.type === 'casquette') {   // casquette de facteur, une enveloppe brodée devant ; « grande » = elle descend sur les sourcils
    const c0 = q.col || '#2b4fc0', d = q.grande ? 14 : 0;
    shape(g, c => { c.moveTo(cx - rxH * 1.04, top + 36 + d); c.bezierCurveTo(cx - rxH * 1.04, top - 74, cx + rxH * 1.04, top - 74, cx + rxH * 1.04, top + 36 + d); c.quadraticCurveTo(cx, top + 54 + d, cx - rxH * 1.04, top + 36 + d); c.closePath(); }, c0, 7, 12); bande(top + 26 + d, 13, '#ffd23a');
    if (!back) {
      shape(g, c => { c.moveTo(cx - rxH * 0.74 + av, top + 36 + d); c.quadraticCurveTo(cx + av, top + 52 + d, cx + rxH * 0.74 + av, top + 36 + d); c.quadraticCurveTo(cx + av * 1.9, top + 92 + d, cx - rxH * 0.74 + av, top + 36 + d); c.closePath(); }, mul(c0, 0.72), 6);
      g.save(); g.translate(cx + av, top - 6 + d * 0.6); shape(g, c => rrect(c, -26, -18, 26, 18, 5), '#fff8e4', 4.5); stroke(g, [[-24, -15], [0, 4], [24, -15]], 4.5); g.restore();
    }
  }
  if (q.type === 'paille') {   // 31/12 le chapeau de paille du dimanche (Mamie)
    shape(g, c => c.ellipse(cx + av * 0.3, top + 30, rxH * 1.62, 30, 0, 0, Math.PI * 2), '#ffd98a', 7, 8); shape(g, c => { c.moveTo(cx - rxH * 0.86, top + 24); c.bezierCurveTo(cx - rxH * 0.84, top - 78, cx + rxH * 0.84, top - 78, cx + rxH * 0.86, top + 24); c.quadraticCurveTo(cx, top + 46, cx - rxH * 0.86, top + 24); c.closePath(); }, '#ffe2a0', 7, 10);
    stroke(g, [[cx - rxH * 0.84, top + 8], [cx, top + 28], [cx + rxH * 0.84, top + 8]], 18, '#c8566a'); if (!back) { const fx = cx + rxH * 0.56, fy = top + 6; for (let i = 0; i < 5; i++) { const a = i * Math.PI * 2 / 5 + 0.3; ell(g, fx + 17 * Math.cos(a), fy + 17 * Math.sin(a), 12, 12, '#ffffff', 4); } ell(g, fx, fy, 10, 10, '#ffc62e', 4); }
  }
  if (q.type === 'gavroche') {   // 31/12 casquette plate de papi, trop grande pour tout le monde ; « bas » = visière baissée sur les yeux
    const c0 = q.col || '#8a5a34', d = (q.bas ? 58 : 6);
    shape(g, c => { c.moveTo(cx - rxH * 1.05, top + 34 + d); c.bezierCurveTo(cx - rxH * 1.34, top - 34 + d * 0.5, cx - rxH * 0.7, top - 72 + d * 0.5, cx + av * 0.4, top - 64 + d * 0.5); c.bezierCurveTo(cx + rxH * 0.8, top - 72 + d * 0.5, cx + rxH * 1.34, top - 30 + d * 0.5, cx + rxH * 1.05, top + 34 + d); c.quadraticCurveTo(cx, top + 52 + d, cx - rxH * 1.05, top + 34 + d); c.closePath(); }, c0, 7, 12);
    for (const k of [-0.55, 0, 0.55]) quadStroke(g, [cx + k * rxH * 0.3, top - 56 + d * 0.5], [cx + k * rxH * 0.9, top - 26 + d * 0.5], [cx + k * rxH * 1.1, top + 26 + d], 4, mul(c0, 0.78)); ell(g, cx + av * 0.4, top - 63 + d * 0.5, 11, 8, mul(c0, 1.2), 5);
    if (!back) shape(g, c => { c.moveTo(cx - rxH * 0.80 + av, top + 34 + d); c.quadraticCurveTo(cx + av, top + 48 + d, cx + rxH * 0.80 + av, top + 34 + d); c.quadraticCurveTo(cx + av * 1.9, top + 94 + d, cx - rxH * 0.80 + av, top + 34 + d); c.closePath(); }, mul(c0, 0.74), 6);
  }
  if (q.type === 'bonnet') {
    const c0 = q.col || '#4fb4a8';
    shape(g, c => { c.moveTo(cx - rxH * 1.05, top + 46); c.bezierCurveTo(cx - rxH * 1.02, top - 78, cx + rxH * 1.02, top - 78, cx + rxH * 1.05, top + 46); c.quadraticCurveTo(cx, top + 62, cx - rxH * 1.05, top + 46); c.closePath(); }, c0, 7, 12);
    shape(g, c => { c.moveTo(cx - rxH * 1.1, top + 26); c.quadraticCurveTo(cx, top + 46, cx + rxH * 1.1, top + 26); c.lineTo(cx + rxH * 1.1, top + 54); c.quadraticCurveTo(cx, top + 74, cx - rxH * 1.1, top + 54); c.closePath(); }, mul(c0, 1.18), 6, 6);
    for (const k of [-0.8, -0.48, -0.16, 0.16, 0.48, 0.8]) stroke(g, [[cx + k * rxH, top + 34 + 8 * (1 - k * k)], [cx + k * rxH, top + 54 + 8 * (1 - k * k)]], 4, mul(c0, 0.72));
    pompon(g, cx, top - 56, 24, '#fff3dc');
  }
}

function robotCoiffe(g, R, { H, hc, rxH, ryH, t, seed, turn, back }) {
  const m = R.metal, top = hc - ryH * (R.forme === 'tv' ? 0.88 : R.forme === 'dome' ? 0.93 : 1), cx = H.cx, sw = 5 * Math.sin(t * 5 + seed), av = Math.sign(turn) * Math.min(1, Math.abs(turn)) * 16;
  if (R.moustache && !back) { const fx = cx + av * 3.2, y = hc + 44; shape(g, c => { c.moveTo(fx, y); c.bezierCurveTo(fx - 16, y - 16, fx - 44, y - 12, fx - 58, y + 10); c.bezierCurveTo(fx - 40, y + 14, fx - 20, y + 16, fx, y + 8); c.bezierCurveTo(fx + 20, y + 16, fx + 40, y + 14, fx + 58, y + 10); c.bezierCurveTo(fx + 44, y - 12, fx + 16, y - 16, fx, y); c.closePath(); }, R.moustache, 5); }
  if (R.dessus === 'antenne') { stroke(g, [[cx, top + 4], [cx + sw * 0.4, top - 30], [cx + sw, top - 54]], 15, INK); stroke(g, [[cx, top + 4], [cx + sw * 0.4, top - 30], [cx + sw, top - 54]], 6, '#c9d0de'); shape(g, c => rrect(c, cx - 20, top - 10, cx + 20, top + 8, 7), mul(m, 0.74), 5); ell(g, cx + sw, top - 62, 17, 17, R.voyant || '#ff4a5a', 6); ell(g, cx + sw - 5, top - 68, 5, 4, '#ffffff', 0); }
  if (R.dessus === 'ressort') { const n = 5; for (let i = 0; i < n; i++) { const y = top - 4 - i * 10; g.save(); g.lineWidth = 11; g.strokeStyle = INK; g.beginPath(); g.ellipse(cx + sw * i / n, y, 20, 7, 0, 0, Math.PI * 2); g.stroke(); g.lineWidth = 5; g.strokeStyle = '#d6dcea'; g.stroke(); g.restore(); }
    const hx = cx + sw, hy = top - 72, k = 1.05; shape(g, c => { c.moveTo(hx, hy + 24 * k); c.bezierCurveTo(hx - 40 * k, hy - 4 * k, hx - 20 * k, hy - 32 * k, hx, hy - 12 * k); c.bezierCurveTo(hx + 20 * k, hy - 32 * k, hx + 40 * k, hy - 4 * k, hx, hy + 24 * k); c.closePath(); }, '#ff4a6a', 6); }
  if (R.dessus === 'couettes') for (const s of [-1, 1]) { const x0 = cx + s * rxH * 0.72, y0 = hc - ryH * 0.86, x1 = x0 + s * 34 + sw, y1 = y0 - 46; stroke(g, [[x0, y0], [x0 + s * 24, y0 - 14], [x1, y1]], 15, INK); stroke(g, [[x0, y0], [x0 + s * 24, y0 - 14], [x1, y1]], 6, '#d6dcea'); ell(g, x1, y1, 20, 20, R.voyant || '#ff6fa0', 6); ell(g, x1 - 6, y1 - 7, 6, 5, '#ffffff', 0); }
  if (R.dessus === 'ampoule') { shape(g, c => rrect(c, cx - 24, top - 24, cx + 24, top + 6, 8), '#c9d0de', 6); stroke(g, [[cx - 22, top - 10], [cx + 22, top - 10]], 4); shape(g, c => { c.moveTo(cx - 20, top - 24); c.bezierCurveTo(cx - 60, top - 62, cx - 36, top - 112, cx, top - 112); c.bezierCurveTo(cx + 36, top - 112, cx + 60, top - 62, cx + 20, top - 24); c.closePath(); }, '#fff3a0', 6); stroke(g, [[cx - 10, top - 30], [cx - 12, top - 62], [cx, top - 50], [cx + 12, top - 62], [cx + 10, top - 30]], 4, '#e88a1e'); }
  if (R.coiffe === 'paille') {   // chapeau de paille à fleur en plastique ; l'hélice éventuelle est plantée dessus
    shape(g, c => c.ellipse(cx, top + 14, rxH * 1.36, 25, 0, 0, Math.PI * 2), '#ffd98a', 7, 8); shape(g, c => { c.moveTo(cx - rxH * 0.74, top + 10); c.bezierCurveTo(cx - rxH * 0.7, top - 66, cx + rxH * 0.7, top - 66, cx + rxH * 0.74, top + 10); c.quadraticCurveTo(cx, top + 28, cx - rxH * 0.74, top + 10); c.closePath(); }, '#ffe2a0', 7, 10);
    stroke(g, [[cx - rxH * 0.72, top - 2], [cx, top + 14], [cx + rxH * 0.72, top - 2]], 16, '#ff5a8a'); const fx = cx + rxH * 0.5, fy = top - 8; for (let i = 0; i < 5; i++) { const a = i * Math.PI * 2 / 5 + 0.3; ell(g, fx + 17 * Math.cos(a), fy + 17 * Math.sin(a), 12, 12, '#ffffff', 4); } ell(g, fx, fy, 10, 10, '#ffc62e', 4); }
  if (R.dessus === 'helice') { const y = top - (R.coiffe === 'paille' ? 78 : 30), k = Math.cos(t * 13 + seed); stroke(g, [[cx, y + 26], [cx, y]], 14, INK); stroke(g, [[cx, y + 26], [cx, y]], 6, '#c9d0de'); for (const s of [-1, 1]) shape(g, c => c.ellipse(cx + s * 38 * k, y, Math.abs(38 * k) + 5, 11, s * 0.06, 0, Math.PI * 2), s > 0 ? '#ff5a5a' : '#5ad0ff', 5); ell(g, cx, y, 10, 10, '#ffc62e', 5); }
  if (R.coiffe === 'kepi') { shape(g, c => { c.moveTo(cx - rxH * 0.92, top + 22); c.lineTo(cx - rxH * 1.04, top - 40); c.quadraticCurveTo(cx, top - 84, cx + rxH * 1.04, top - 40); c.lineTo(cx + rxH * 0.92, top + 22); c.quadraticCurveTo(cx, top + 40, cx - rxH * 0.92, top + 22); c.closePath(); }, '#2a3a8a', 7, 10);
    stroke(g, [[cx - rxH * 0.92, top + 6], [cx, top + 22], [cx + rxH * 0.92, top + 6]], 15, '#ffc62e'); if (!back) { shape(g, c => { c.moveTo(cx - rxH * 0.8 + av, top + 22); c.quadraticCurveTo(cx + av, top + 38, cx + rxH * 0.8 + av, top + 22); c.quadraticCurveTo(cx + av * 1.5, top + 74, cx - rxH * 0.8 + av, top + 22); c.closePath(); }, '#1c2450', 6); ell(g, cx + av, top - 24, 17, 17, '#ffc62e', 5); }
    const on = Math.sin(t * 14) > 0; shape(g, c => { c.moveTo(cx - 24, top - 60); c.bezierCurveTo(cx - 24, top - 104, cx + 24, top - 104, cx + 24, top - 60); c.closePath(); }, on ? '#5ab8ff' : '#ff4a5a', 6); }
  if (R.coiffe === 'toque') { shape(g, c => { c.moveTo(cx - rxH * 0.72, top + 18); c.lineTo(cx - rxH * 0.72, top - 28); c.bezierCurveTo(cx - rxH * 1.3, top - 40, cx - rxH * 0.95, top - 122, cx - rxH * 0.4, top - 98); c.bezierCurveTo(cx - rxH * 0.2, top - 140, cx + rxH * 0.3, top - 138, cx + rxH * 0.42, top - 98); c.bezierCurveTo(cx + rxH * 1.0, top - 120, cx + rxH * 1.28, top - 40, cx + rxH * 0.72, top - 28); c.lineTo(cx + rxH * 0.72, top + 18); c.quadraticCurveTo(cx, top + 34, cx - rxH * 0.72, top + 18); c.closePath(); }, '#ffffff', 7, 14); quadStroke(g, [cx - rxH * 0.7, top - 22], [cx, top - 8], [cx + rxH * 0.7, top - 22], 5, '#b8bcd8'); for (const k of [-0.3, 0.05, 0.36]) stroke(g, [[cx + k * rxH, top - 34], [cx + k * rxH * 1.15, top - 72]], 5, '#b8bcd8'); }
  if (R.coiffe === 'melon') { shape(g, c => c.ellipse(cx, top + 14, rxH * 1.22, 22, 0, 0, Math.PI * 2), '#23263f', 7, 8); shape(g, c => { c.moveTo(cx - rxH * 0.82, top + 8); c.bezierCurveTo(cx - rxH * 0.84, top - 98, cx + rxH * 0.84, top - 98, cx + rxH * 0.82, top + 8); c.quadraticCurveTo(cx, top + 24, cx - rxH * 0.82, top + 8); c.closePath(); }, '#2d3152', 7, 12); stroke(g, [[cx - rxH * 0.8, top - 6], [cx, top + 9], [cx + rxH * 0.8, top - 6]], 14, '#e8203a'); }
  if (R.coiffe === 'casquette') {   // casquette de mécano : calotte bicolore, clé brodée, visière du côté où il regarde
    const cal = (c) => { c.moveTo(cx - rxH * 1.05, top + 24); c.bezierCurveTo(cx - rxH * 1.02, top - 62, cx + rxH * 1.02, top - 62, cx + rxH * 1.05, top + 24); c.quadraticCurveTo(cx, top + 40, cx - rxH * 1.05, top + 24); c.closePath(); };
    shape(g, cal, '#e8503a', 0, 0); celShade(g, cal, '#b83a2c', -18, -10, '#e8503a', 9); shape(g, cal, null, 7); stroke(g, [[cx, top - 40], [cx, top + 30]], 4, '#b83a2c'); ell(g, cx, top - 42, 10, 7, '#ffc62e', 5);
    if (!back) { shape(g, c => { c.moveTo(cx - rxH * 0.92 + av, top + 20); c.quadraticCurveTo(cx + av, top + 36, cx + rxH * 0.92 + av, top + 20); c.quadraticCurveTo(cx + rxH * 0.9 + av * 2, top + 52, cx + av * 1.6, top + 58); c.quadraticCurveTo(cx - rxH * 0.9 + av * 2, top + 52, cx - rxH * 0.92 + av, top + 20); c.closePath(); }, '#ffc62e', 6, 6); } }
  if (R.gel && !back) { const f = robotForme(R, H, hc, rxH, ryH), w = rxH * 1.04; g.save(); g.beginPath(); f(g); g.clip(); g.globalAlpha = 0.42; g.fillStyle = '#9fdcff'; g.fillRect(cx - w * 1.3, hc - ryH * 1.4, w * 2.6, ryH * 2.8); g.globalAlpha = 0.9;
    shape(g, c => { c.moveTo(cx - w * 1.3, hc - ryH * 1.4); c.lineTo(cx + w * 1.3, hc - ryH * 1.4); for (let i = 0; i <= 8; i++) c.lineTo(cx + w * 1.3 - i * w * 0.325, hc - ryH * (i % 2 ? 0.86 : 0.66)); c.closePath(); }, '#f2fbff', 0, 0); g.restore();
    for (const [a, l] of [[-0.8, 40], [-0.5, 24], [-0.1, 34], [0.35, 22], [0.7, 44]]) shape(g, c => { const x0 = cx + a * w, y0 = hc + ryH * 0.92; c.moveTo(x0 - 11, y0); c.lineTo(x0 + 11, y0); c.lineTo(x0 + 1, y0 + l); c.closePath(); }, '#dff4ff', 5); }
  if (R.klaxon) { const s = turn > 0.3 ? -1 : 1, kx = cx + s * rxH * 1.12, ky = hc - ryH * 0.42; stroke(g, [[kx - s * 6, ky + 6], [kx + s * 34, ky - 12]], 22, INK); stroke(g, [[kx - s * 6, ky + 6], [kx + s * 34, ky - 12]], 12, '#ffc62e'); shape(g, c => { c.moveTo(kx + s * 28, ky - 18); c.lineTo(kx + s * 66, ky - 50); c.quadraticCurveTo(kx + s * 86, ky - 22, kx + s * 74, ky + 14); c.lineTo(kx + s * 32, ky - 2); c.closePath(); }, '#ffc62e', 6); shape(g, c => c.ellipse(kx - s * 10, ky + 12, 17, 15, 0, 0, Math.PI * 2), '#e8203a', 5); }
}

// Le héros déguisé : passoire retournée sur la tête, peinture grise mal étalée, carton sur le ventre avec un cadran au feutre et des capsules.
function peintureTete(g, { H, hc, rxH, ryH, back }) {
  g.save(); g.beginPath(); g.ellipse(H.cx, hc, rxH - 3, ryH - 3, 0, 0, Math.PI * 2); g.clip(); g.fillStyle = WHITE_HEAD; g.beginPath(); g.moveTo(H.cx - rxH * 1.1, hc + ryH * 0.30); const n = 11;   // bas du visage : le blanc dépasse, bord de pinceau
  for (let i = 0; i <= n; i++) { const u = i / n, px = H.cx - rxH + u * rxH * 2, e = Math.abs(u - 0.5) * 2; g.lineTo(px, hc + ryH * (0.94 - 0.50 * e * e) + (i % 2 ? 9 : -8)); }
  g.lineTo(H.cx + rxH * 1.1, hc + ryH * 0.30); g.lineTo(H.cx + rxH * 1.1, hc + ryH * 1.2); g.lineTo(H.cx - rxH * 1.1, hc + ryH * 1.2); g.closePath(); g.fill();
  g.globalAlpha = 0.5; for (const [a, b, l] of [[-0.62, -0.2, 0.4], [-0.72, 0.12, 0.3], [0.45, -0.32, 0.4], [0.58, 0.16, 0.3]]) stroke(g, [[H.cx + a * rxH, hc + b * ryH], [H.cx + (a + l * 0.5) * rxH, hc + (b - 0.05) * ryH]], 6, '#ffffff'); g.restore();   // traces de poils du pinceau
  if (!back) { g.save(); g.fillStyle = 'rgba(255,255,255,0)'; g.restore(); }
}

// La sueur emporte la peinture : les coulures descendent du front, la peau blanche apparaît derrière. u = secondes depuis le début.
function peintureCoule(g, u, col, { H, hc, rxH, ryH, turn = 0 }) {   // jamais sur un œil ni sur la bouche : coulures sur la joue libre, du côté opposé au regard
  g.save(); g.beginPath(); g.ellipse(H.cx, hc, rxH - 3, ryH - 3, 0, 0, Math.PI * 2); g.clip();
  if (u >= 100) {   // tout le visage déteint (miniature) : peau blanche, la peinture ne tient plus qu'au front et sur un côté, et pend en gouttes
    const X = (a) => H.cx + a * rxH, Y = (b) => hc + b * ryH, s = turn < 0 ? -1 : 1, y0 = Y(-0.36);
    const gouttes = [[-0.93, 0.52, 0.15], [-0.60, 0.16, 0.085], [-0.32, -0.08, 0.075], [-0.02, 0.0, 0.08], [0.30, -0.09, 0.075], [0.60, 0.06, 0.085], [0.93, 0.80, 0.16]];
    shape(g, c => c.rect(X(-1.1), Y(-1.1), 2.2 * rxH, 2.2 * ryH), WHITE_HEAD, 0, 0);
    const d = (c) => { c.moveTo(X(-1.15 * s), Y(-1.1)); c.lineTo(X(-1.15 * s), y0); for (const [a, b, w] of gouttes) { const x0 = X((a - w) * s), x1 = X((a + w) * s), r = w * rxH; c.quadraticCurveTo(x0, y0, x0, Math.min(Y(b) - r, y0 + 999)); c.bezierCurveTo(x0, Y(b) + r * 0.7, x1, Y(b) + r * 0.7, x1, Y(b) - r); c.quadraticCurveTo(x1, y0, X((a + w + 0.05) * s), y0); } c.lineTo(X(1.15 * s), y0); c.lineTo(X(1.15 * s), Y(-1.1)); c.closePath(); };
    shape(g, d, col, 7); g.restore(); return;
  }
  for (const [a, l, d, w] of (turn > 0.15 ? [[-0.88, 0.80, 0.1, 19], [-0.62, 1.12, 0, 21], [0.88, 0.34, 0.05, 19]] : turn < -0.15 ? [[0.88, 0.80, 0.1, 19], [0.62, 1.12, 0, 21], [-0.88, 0.34, 0.05, 19]] : [[-0.86, 0.98, 0, 20], [0.86, 0.80, 0.05, 21]])) {
    const k = Math.min(1, Math.max(0, 0.45 + (u - d) / 1.6)), x0 = H.cx + a * rxH, y0 = hc - ryH * 0.48, y1 = y0 + l * k * ryH;
    stroke(g, [[x0, y0], [x0 + 3, (y0 + y1) / 2], [x0, y1]], w, WHITE_HEAD); ell(g, x0, y1 + 3, w * 0.72, w * 0.95, mul(col, 0.86), 5); }
  g.restore();
}

function passoire(g, col, { H, hc, rxH, ryH, turn }) {
  const c0 = col === true ? '#b9c4d6' : col, cx = H.cx, y = hc - ryH * 0.44, w = rxH * 1.13, top = hc - ryH * 1.42, dx = turn * 10;
  for (const s of [-1, 1]) { g.save(); g.lineWidth = 20; g.strokeStyle = INK; g.beginPath(); g.ellipse(cx + s * (w + 8), y - 6, 22, 15, 0, 0, Math.PI * 2); g.stroke(); g.lineWidth = 9; g.strokeStyle = mul(c0, 0.86); g.stroke(); g.restore(); }   // deux anses
  const d = (c) => { c.moveTo(cx - w, y); c.bezierCurveTo(cx - w * 1.0, top - 8, cx + w * 1.0, top - 8, cx + w, y); c.quadraticCurveTo(cx, y + 26, cx - w, y); c.closePath(); };
  shape(g, d, c0, 0, 0); celShade(g, d, mul(c0, 0.78), -20, -12, c0, 8);
  g.save(); g.beginPath(); d(g); g.clip(); for (let r = 0; r < 4; r++) for (let i = -4; i <= 4; i++) { const v = (r + 0.7) / 4.4, k = Math.sin(Math.min(1, v + 0.18) * Math.PI / 2), px = cx + dx + (i + (r % 2) * 0.5) * 30 * k; ell(g, px, top + 14 + v * (y - top - 8) + 8 * Math.cos(i / 4) * v, 6.5, 6.5, mul(c0, 0.42), 0); }
  g.globalAlpha = 0.65; stroke(g, [[cx - w * 0.66, y - 40], [cx - w * 0.36, top + 22]], 13, '#ffffff'); g.restore();
  shape(g, d, null, LW + 1);
  const b = (c) => { c.moveTo(cx - w - 9, y - 12); c.quadraticCurveTo(cx, y + 18, cx + w + 9, y - 12); c.lineTo(cx + w + 9, y + 9); c.quadraticCurveTo(cx, y + 42, cx - w - 9, y + 9); c.closePath(); }; shape(g, b, mul(c0, 1.08), 7, 8);
}

// Au bout d'un cordon : une clé de consigne et son étiquette (collier = '12') ou un gros réveil qui tremble (collier = 'reveil').
function collier(g, q, { cx, shoulderY, t }) {
  const m = /_m$/.test(q); q = q.replace(/_m$/, ''); const fic = q.split('@')[1] || '#e8203a'; q = q.split('@')[0];   // « 13@#3f8cff » : couleur de la ficelle ; « 12_m » : carte retournée, le numéro est écrit en miroir pour se lire à l'endroit
  const y = shoulderY + (q === 'reveil' ? 104 : 74); for (const s of [-1, 1]) { stroke(g, [[cx + s * 44, shoulderY - 2], [cx, y - 14]], 11, INK); stroke(g, [[cx + s * 44, shoulderY - 2], [cx, y - 14]], 5, q === 'reveil' ? '#ff5a6e' : fic); }
  if (q === 'reveil') { const k = 3 * Math.sin(t * 40); g.save(); g.translate(cx + k * 0.5, y); g.rotate(k * 0.012); for (const s of [-1, 1]) { stroke(g, [[s * 26, 38], [s * 38, 56]], 12, INK); shape(g, c => c.ellipse(s * 30, -44, 21, 15, s * 0.6, 0, Math.PI * 2), '#ffc62e', 5); }
    ell(g, 0, 0, 52, 52, '#ff5a6e', 7); ell(g, 0, 0, 39, 39, '#fffdf2', 5); for (let i = 0; i < 12; i += 3) { const a = i * Math.PI / 6; stroke(g, [[28 * Math.cos(a), 28 * Math.sin(a)], [34 * Math.cos(a), 34 * Math.sin(a)]], 5, INK); }
    const a = Math.floor(t * 2) * Math.PI / 6; stroke(g, [[0, 0], [28 * Math.cos(a), 28 * Math.sin(a)]], 5, INK); stroke(g, [[0, 0], [-6, -20]], 7, INK); g.restore(); return; }
  g.save(); g.translate(cx, y); g.rotate(0.10 * Math.sin(t * 2.4)); g.lineWidth = 15; g.strokeStyle = INK; g.beginPath(); g.ellipse(0, 4, 15, 15, 0, 0, Math.PI * 2); g.stroke(); g.lineWidth = 7; g.strokeStyle = '#ffc62e'; g.stroke(); stroke(g, [[0, 18], [0, 58]], 16, INK); stroke(g, [[2, 46], [16, 46]], 15, INK); stroke(g, [[2, 57], [16, 57]], 13, INK); stroke(g, [[0, 18], [0, 58]], 7, '#ffc62e'); stroke(g, [[2, 46], [15, 46]], 6, '#ffc62e'); stroke(g, [[2, 57], [15, 57]], 5, '#ffc62e');
  shape(g, c => rrect(c, -58, 14, -12, 50, 8), '#fff6e4', 5); g.fillStyle = INK; g.font = '900 30px Fredoka, sans-serif'; g.textAlign = 'center'; g.save(); g.translate(-35, 43); if (m) g.scale(-1, 1); g.fillText(q, 0, 0); g.restore(); g.textAlign = 'left'; g.restore();
}

function cartonTorse(g, col, { cx, shoulderY, hip, S, bw, back }) {
  const c0 = col === true ? '#d9a566' : col, w = 101 * S, y0 = shoulderY + 40, y1 = hip + 4, f = '#3a2a6a';
  shape(g, c => rrect(c, cx - w, y0, cx + w, y1, 7), c0, 7, 12); shape(g, c => rrect(c, cx - w, y0, cx + w, y0 + 22, 5), mul(c0, 0.86), 5);   // rabat
  for (const s of [-1, 1]) stroke(g, [[cx + s * 58, y0 + 4], [cx + s * 52, shoulderY + 6]], 16, INK), stroke(g, [[cx + s * 58, y0 + 4], [cx + s * 52, shoulderY + 6]], 9, '#cfd6e4');   // bretelles en ruban adhésif
  if (back) { shape(g, c => rrect(c, cx - 14, y0 + 22, cx + 14, y1, 2), '#e9dcc0', 3); return; }
  const gy = y0 + 74; g.save(); g.lineWidth = 6; g.strokeStyle = f; g.beginPath(); g.ellipse(cx - 34, gy, 35, 33, 0.1, 0, Math.PI * 1.96); g.stroke(); g.restore(); stroke(g, [[cx - 35, gy + 3], [cx - 18, gy - 17]], 6, '#e8203a'); for (const a of [-2.5, -2.0, -1.57, -1.1, -0.6]) stroke(g, [[cx - 34 + 23 * Math.cos(a), gy + 22 * Math.sin(a)], [cx - 34 + 30 * Math.cos(a), gy + 29 * Math.sin(a)]], 4, f);   // cadran au feutre
  ['#e8203a', '#3fae5a', '#3f8cff'].forEach((k, i) => { ell(g, cx + 34 + (i % 2) * 28, y0 + 48 + i * 30, 13, 13, k, 5); ell(g, cx + 34 + (i % 2) * 28, y0 + 48 + i * 30, 6, 6, mul(k, 1.3), 0); });   // capsules
  for (let i = 0; i < 2; i++) stroke(g, [[cx - 68, y0 + 130 + i * 18], [cx - 30, y0 + 126 + i * 18], [cx + 8, y0 + 131 + i * 18]], 5, f);
}

export function drawTOI(g, o, x, P, opts) {
  const t = opts.t || 0, seed = opts.seed || 1, facing = opts.facing || 0;
  const sit = P.mode === 'sit', walk = P.mode === 'stroll' || P.mode === 'march';
  const kid = o.build === 'kid';
  const S = kid ? 0.86 : 1;                                   // un enfant est plus petit, même tête
  const sole = 975;
  const breathe = Math.sin(t * 2.2 + seed) * 2.2;
  const bob = walk ? -Math.abs(Math.sin((P.phase || 0) * Math.PI * 2)) * 10 : 0;
  // repères verticaux
  const legLen = (kid ? 200 : 290) * (sit ? 0 : 1);
  const J = !sit && opts.legs ? opts.legs : null;   // 21/12 jambes souples : { plie 0..1, decal (hanches, px), ecart (pieds) } ; absent = ancien dessin
  const Q4 = J && J.quatre;   // 29/12 à quatre pattes (vu de profil) : buste à l'horizontale, genoux et mains au sol, tête redressée
  const hip = Q4 ? sole - 176 * S - Math.abs(Math.sin((P.phase || 0) * Math.PI * 2)) * 6 : sit ? sole - 205 : sole - 40 - legLen + bob + (J ? (J.plie + (walk ? 0.12 : 0)) * 74 * S : 0);
  const torsoH = (kid ? 230 : 290);
  const shoulderY = hip - torsoH + breathe;
  const rxH = kid ? 118 : 122, ryH = kid ? 112 : 116;
  const R = x.robot || null;   // 23/12 robots (longue « dernier humain ») : { metal, plaque, gant, forme, dessus, coiffe, torse } ; voir robotTete / robotTorse
  const headCol = R ? (R.plaque || '#eef6ff') : x.peinture ? x.peinture : opts.white ? WHITE_HEAD : (o.skin || '#f2caa8');
  const lean = (P.tilt || 0) * 1.8;
  const cx = 300 + lean * 0.4 + (J ? J.decal * S : 0);
  const hc = shoulderY - ryH * 0.92 + (P.headTilt || 0) * 0.6;
  const H = { cx: cx + lean * 0.6, rx: rxH, ry: ryH, facing };
  // 12/12 corps qui tourne vraiment (TOI : profil, 3/4) : bt -1..1 (1 = profil vers la droite de l'image), bend = penché en avant (degrés)
  const bt = Math.max(-1, Math.min(1, opts.bodyTurn || 0)), ba = Math.abs(bt), bs = bt < 0 ? -1 : 1, nar = 1 - 0.42 * ba;
  const bend = (opts.bend || 0) * Math.PI / 180;
  const jacket = o.dress && !sit ? o.dress : (o.jacket || '#3f6fb5');
  const pants = o.pants || '#3b3f52';

  g.save();
  // ---- ombre portée douce au sol
  g.fillStyle = 'rgba(30,20,50,0.0)';
  // ---- cheveux derrière
  g.save(); if (J && bend) { g.translate(cx, hip); g.rotate(bs * bend); g.translate(-cx, -hip); }
  const tete4 = () => { if (Q4) { const a = bs * bend, up = 46 * S; g.translate(H.cx - bs * up * Math.sin(bend), hc - up * Math.cos(bend)); g.rotate(-a * 0.96); g.translate(-H.cx, -hc); } };   // tête droite malgré le buste couché
  tete4(); hairBack(g, H, hc, o.hair || '#3a2416', x); g.restore();
  // ---- jambes
  const legCol = pants, shoe = o.boots && o.boots !== '#4a3426' ? o.boots : '#f4f4f8';
  if (Q4) {
    for (const s of [-bs, bs]) { const loin = s === -bs, pas = walk ? Math.sin(((P.phase || 0) + (loin ? 0.5 : 0)) * Math.PI * 2) * 30 : (loin ? -16 : 10), top = [cx + pas * 0.2, hip - 6], foot = [cx - bs * 142 * S + pas, sole - 34 - (loin ? 9 : 0)];
      jambeSouple(g, top, foot, bs, 1, 316 * (kid ? 0.72 : 1), S, loin ? mul(legCol, 0.82) : legCol, /^chaussettes/.test(shoe) ? (loin ? 'chaussettes' : 'chaussettes_trou') : loin ? mul(o.boots ? shoe : '#e6e9f5', 0.86) : (o.boots ? shoe : '#e6e9f5'), jacket, bs * 0.4, 0.55); }
  } else if (J) {
    for (const s of [-bs, bs]) {
      const an = ((P.phase || 0) + (s > 0 ? 0.5 : 0)) * Math.PI * 2, ph = walk ? Math.sin(an) : 0, sw = walk ? Math.max(0, Math.cos(an)) : 0;
      const pas = ph * (22 + 66 * ba) * (J.foulee || 1) * (ba > 0.3 ? bs : 1), loin = ba > 0.3 && s === -bs;
      const ec = walk ? 1 - 0.6 * ba : J.ecart * (1 - 0.35 * ba);
      const top = [cx + s * 44 * S * (1 - 0.6 * ba), hip - 10], foot = [300 + s * 46 * S * ec + (walk ? pas : 0), sole - 32 - sw * (16 + 20 * ba) * (J.foulee ? J.foulee * 2 : 1) - (loin && !walk ? 7 : 0)];
      jambeSouple(g, top, foot, ba > 0.3 ? bs : s, 0.2 + 0.8 * ba, 316 * (kid ? 0.72 : 1), S, loin ? mul(legCol, 0.82) : legCol, /^chaussettes/.test(shoe) ? (s > 0 ? 'chaussettes_trou' : 'chaussettes') : loin ? mul(o.boots ? shoe : '#e6e9f5', 0.86) : (o.boots ? shoe : '#e6e9f5'), mul(jacket, loin ? 0.8 : 1),
        ba > 0.3 ? bs * (0.4 + 0.6 * ba) : s * 0.3, walk ? -ph * 0.8 * Math.sqrt(sw) * ba : 0);
    }
  } else if (!sit) {
    for (const s of [-bs, bs]) {   // jambe lointaine d'abord ; de profil la marche se fait vers l'avant (pas de côté)
      const ph = walk ? Math.sin(((P.phase || 0) + (s > 0 ? 0.5 : 0)) * Math.PI * 2) : 0;
      const lx = s * 42 * S * (1 - 0.72 * ba), stride = ph * (26 + 44 * ba) * (ba > 0.3 ? bs : 1);
      const top = [cx + lx, hip - 10], foot = [cx + lx * 1.1 + stride, sole - 30 - Math.max(0, walk ? Math.cos(((P.phase || 0) + (s > 0 ? 0.5 : 0)) * Math.PI * 2) : 0) * 22 * ba - Math.max(0, ph) * 16 * (1 - ba)];
      const knee = [(top[0] + foot[0]) / 2 + s * 4 * (1 - ba) + bs * ba * Math.abs(ph) * 14, (top[1] + foot[1]) / 2];
      const lc = ba > 0.3 && s === -bs ? mul(legCol, 0.85) : legCol, sx = s * 10 * (1 - ba) + bs * 18 * ba, sl = 38 * S * (1 + 0.15 * ba);
      tube(g, [top, knee, foot], 62 * S, lc);
      shape(g, c => rrect(c, foot[0] - sl + sx, foot[1] - 8, foot[0] + sl + sx, foot[1] + 32, 16), ba > 0.3 && s === -bs ? mul(shoe, 0.9) : shoe, LW, 10);
      stroke(g, [[foot[0] - sl + 8 + sx, foot[1] + 20], [foot[0] + sl - 8 + sx, foot[1] + 20]], 4, mul(shoe, 0.6));
    }
  } else {
    if (!opts.genoux || opts.back) for (const s of [-bs, bs]) {   // assis, vu de face : genoux en avant, tibias, baskets
      const knee = [cx + s * 50 * S * (1 - 0.6 * ba) + bs * ba * 60, hip + 30], foot = [cx + s * 56 * S * (1 - 0.6 * ba) + bs * ba * 70, sole - 30];
      tube(g, [knee, [knee[0] + s * 2, (knee[1] + foot[1]) / 2], foot], 60 * S, legCol);
      ell(g, knee[0], knee[1], 40 * S, 34, legCol);
      shape(g, c => rrect(c, foot[0] - 36 * S, foot[1] - 8, foot[0] + 36 * S, foot[1] + 32, 16), shoe, LW, 10);
    }
  }
  // ---- bras (calcul) : gestes en HH depuis l'épaule
  g.save(); if (bend) { g.translate(cx, hip); g.rotate(bs * bend); g.translate(-cx, -hip); }   // haut du corps penché (au-dessus d'un bureau, vers quelqu'un)
  const shW = (kid ? 82 : 98) * (ba < 0.75 ? 1 - 0.42 * ba : 0.685 - (ba - 0.75) * 1.4);   // 13/12 Bryan : de 3/4 les épaules restent aussi larges que le torse (sinon un bras disparaît derrière un corps encore de face)
  const sh = (s) => [cx + s * shW + lean * 0.3 + bs * ba * 6, shoulderY + 40 - (ba > 0.3 && s === -bs ? 6 * ba : 0)];
  const ox = (s, v) => v * (s * (1 - ba) + bs * ba);   // de profil, un geste « vers l'extérieur » part vers l'avant
  const armPts = [];
  for (const s of [-1, 1]) {
    let ap = opts.armPose ? opts.armPose(s) : null;
    if (!ap && P.wave !== undefined && s > 0) ap = [0.3, -0.32 - 0.1 * P.wave, 0.4 + 0.15 * P.wave, -0.8];
    if (!ap && sit) ap = [0.16, 0.42, 0.3, 0.72];
    if (Q4) { const k = walk ? Math.sin(((P.phase || 0) + (s === bs ? 0.5 : 0)) * Math.PI * 2) * 0.16 : (s === bs ? -0.05 : 0.06), f = 1 / (ba + s * bs * (1 - ba)); ap = [0.40 * f, 0.02 - k * 0.3 + 0.10, 0.76 * f, 0.02 - k, 1, 0]; }   // les bras descendent jusqu'au sol, l'un après l'autre
    if (!ap) ap = [0.14, 0.46, 0.17 + 0.02 * Math.sin(t * 1.3 + s), 0.88];
    const S0 = sh(s), sway = walk && !Q4 ? Math.sin(((P.phase || 0) + (s > 0 ? 0 : 0.5)) * Math.PI * 2) * 0.12 : 0;
    let e = [S0[0] + ox(s, ap[0]) * HH * S, S0[1] + ap[1] * HH * S], hnd = [S0[0] + ox(s, ap[2]) * HH * S + sway * (40 + 300 * ba) * (ba > 0.3 ? bs : 1), S0[1] + ap[3] * HH * S];
    if (walk && ba > 0.3) e[0] += sway * 150 * ba * bs;   // le coude suit le balancement du bras
    { const wc = Math.max(0, Math.min(1, (-ap[3] - 0.3) / 0.15)) * Math.max(0, Math.min(1, (ap[3] + 0.66) / 0.1)) * Math.max(0, Math.min(1, 1 - Math.abs(ap[2] - 0.08) / 0.04));   // seulement la pose « joues » (pas éventail, bouche, tête)
      if (wc > 0 && !(opts.reach && opts.reach.w > 0 && opts.reach.i === (s < 0 ? 0 : 1))) {   // 16/12 mains sur les joues (TOI) : elles encadrent le VISAGE (qui suit la tête tournée), sous les yeux, jamais par-dessus
        const tn = opts.turn ?? facing * 0.6, atn = Math.min(1, Math.abs(tn)), fcx = H.cx + Math.sign(tn) * Math.min(1.3, atn) * rxH * 0.42;
        const far = Math.sign(tn) === s ? 1 - 0.35 * atn : 1, tgt = [fcx + s * rxH * 0.98 * far, hc + ryH * 0.34];
        hnd = [hnd[0] + (tgt[0] - hnd[0]) * wc, hnd[1] + (tgt[1] - hnd[1]) * wc]; e = [e[0] + s * 18 * wc, e[1]]; } }
    let RC = opts.reach;
    if (RC && bend) { const c = Math.cos(-bs * bend), sn = Math.sin(-bs * bend), dx = RC.x - cx, dy = RC.y - hip; RC = { ...RC, x: cx + dx * c - dy * sn, y: hip + dx * sn + dy * c }; }   // cible ramenée dans le repère penché   // 12/12 main qui va À un point précis (donner / prendre la pièce : les mains se touchent)
    if (RC && RC.w > 0 && RC.i === (s < 0 ? 0 : 1)) {   // 21/12 c'est la PAUME (pas le poignet) qui se pose sur la cible : le gant dépasse de ~24k devant le poignet
      const du = Math.hypot(RC.x - S0[0], RC.y - S0[1]) || 1, kg = S * 1.4 * 24, rx = RC.pose ? RC.x : RC.x - (RC.x - S0[0]) / du * kg, ry = RC.pose ? RC.y - kg : RC.y - (RC.y - S0[1]) / du * kg;   // main posée : le gant pend sous le poignet
      const w = RC.w, tx = hnd[0] + (rx - hnd[0]) * w, ty = hnd[1] + (ry - hnd[1]) * w;
      const L = Math.hypot(tx - S0[0], ty - S0[1]), full = 2 * HH * S * 0.5, mx = (S0[0] + tx) / 2, my = (S0[1] + ty) / 2;
      const bend = Math.sqrt(Math.max(0, full * full - (L / 2) * (L / 2))) * (RC.pose ? 0.32 : 0.6);   // coude plié vers le bas quand la main est proche
      const nx = -(ty - S0[1]) / (L || 1), ny = (tx - S0[0]) / (L || 1), sg = (ny >= 0 ? 1 : -1) * (RC.pose ? -1 : 1);   // main posée : coude AU-DESSUS, le gant pointe vers le bas
      const e2 = [mx + nx * bend * sg, my + ny * bend * sg]; e = [e[0] + (e2[0] - e[0]) * w, e[1] + (e2[1] - e[1]) * w]; hnd = [tx, ty]; }
    armPts.push({ pts: [S0, e, hnd], front: ba > 0.75 ? s === bs : (ap[4] === 1 || ap[3] < 0.3), side: s, fist: ap[5] === 1, heldX: ap[6] || null, forme: ap[7] || null, far: ba > 0.75 && s === -bs });
  }
  const sleeve = jacket;
  const drawArm = (a) => {
    tube(g, [a.pts[0], a.pts[1], a.pts[2]], 50 * S, a.far ? mul(sleeve, 0.85) : sleeve);
    const [hx, hy] = a.pts[2], s = a.side;
    if (J) { const [q0, q1, q2] = a.pts, ux = q0[0] + q2[0] - 2 * q1[0], uy = q0[1] + q2[1] - 2 * q1[1], ul = Math.hypot(ux, uy);   // plis au creux du coude
      if (ul > 40) { const m = [(q0[0] + 2 * q1[0] + q2[0]) / 4, (q0[1] + 2 * q1[1] + q2[1]) / 4], vx = ux / ul, vy = uy / ul, pc = shadeCol(sleeve, 0.5);
        for (const k of [-1, 1]) quadStroke(g, [m[0] + vx * 22 - vy * k * 7, m[1] + vy * 22 + vx * k * 7], [m[0] + vx * 8 - vy * k * 6, m[1] + vy * 8 + vx * k * 6], [m[0] - vx * 4 - vy * k * 13, m[1] - vy * 4 + vx * k * 13], 4, pc); } }
    if (SOFT()) {   // 21/12 poignet de sweat côtelé d'où sort le gant (TOI)
      const dx = hx - a.pts[1][0], dy = hy - a.pts[1][1], L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L, cc = mul(a.far ? mul(sleeve, 0.85) : sleeve, 0.9);
      const c0 = Math.min(62 * S, 0.75 * L), c1 = Math.min(34 * S, 0.45 * L);   // jamais au-delà du coude (avant-bras court, raccourci)
      const p0 = [hx - ux * c0, hy - uy * c0], p1 = [hx - ux * c1, hy - uy * c1];
      if (c0 - c1 > 8 * S) tube(g, [p0, p1], 52 * S, cc);
      if (c0 - c1 > 8 * S) for (const f of [-0.5, -0.17, 0.17, 0.5]) { const ox = -uy * f * 46 * S, oy = ux * f * 46 * S;
        stroke(g, [[p0[0] + ox + ux * 6 * S, p0[1] + oy + uy * 6 * S], [p1[0] + ox - ux * 2 * S, p1[1] + oy - uy * 2 * S]], 2.2, shadeCol(cc, 0.5)); } }
    // moufle + pouce (gant blanc pour la tête blanche, peau sinon)
    if (R) robotBras(g, a, S, a.far ? mul(sleeve, 0.85) : sleeve);
    const hcol = R ? (R.gant || mul(R.metal, 1.12)) : x.gants || (opts.white ? '#ffffff' : headCol);   // x.gants : gants de cuisine de couleur (31/12)
    glove(g, hx, hy, a.pts[1], s, S, hcol, P.fist || a.fist, (opts.held && opts.held[s < 0 ? 0 : 1]) || a.heldX, a.forme, x.pansements);
  };
  const BACK = !!opts.back;   // 11/12 vu de dos (caméra au fond de la classe / vue subjective vers le tableau)
  const armOn = (a) => !(opts.armOff && opts.armOff[a.side < 0 ? 0 : 1]);   // 14/12 bras caché : c'est le bras 3D d'un objet qui joue (la mère verse le jus)
  for (const a of armPts) if ((!a.front || BACK) && armOn(a)) drawArm(a);
  // ---- torse (sweat à capuche) : trapèze arrondi + ombre cel + poche + cordons
  const tw = (kid ? 92 : 108) * nar, bw0 = (kid ? 86 : 100), bw = bw0 * (1 - 0.3 * ba);
  const torso = (c) => { c.moveTo(cx - tw + lean * 0.3, shoulderY + 18); c.quadraticCurveTo(cx + lean * 0.3, shoulderY - 14, cx + tw + lean * 0.3, shoulderY + 18);
    c.quadraticCurveTo(cx + bw + 14, (shoulderY + hip) / 2, cx + bw, hip + 6); c.quadraticCurveTo(cx, hip + 20, cx - bw, hip + 6); c.quadraticCurveTo(cx - bw - 14, (shoulderY + hip) / 2, cx - tw + lean * 0.3, shoulderY + 18); c.closePath(); };
  shape(g, torso, jacket, 0, 0);
  celShade(g, torso, mul(jacket, 0.78), -34, 0, jacket, 26);
  if (x.rayures && !R) { g.save(); g.beginPath(); torso(g); g.clip(); for (let i = -4; i <= 4; i++) quadStroke(g, [cx + i * 27, shoulderY - 20], [cx + i * 29, (shoulderY + hip) / 2], [cx + i * 27, hip + 26], 9, x.rayures); g.restore(); }   // pyjama (30/12)
  shape(g, torso, null);
  if (J && !o.dress && !R) {   // 21/12 bas du sweat côtelé et plis (taille, aisselles) : le tissu vit, ce n'est plus un aplat
    const pc = shadeCol(jacket, 0.5), yb = hip - 18;
    if (!x.topStyle && !x.cardigan) { g.save(); g.beginPath(); torso(g); g.clip();
      quadStroke(g, [cx - bw - 12, yb], [cx, yb + 15], [cx + bw + 12, yb], 5, pc);
      for (let i = -5; i <= 5; i++) { const xx = cx + i * bw * 0.18, k = 14 * (1 - (i / 6) * (i / 6)); stroke(g, [[xx, yb + 4 + k * 0.5], [xx, yb + 24 + k * 0.5]], 3, pc); } g.restore(); }
    for (const k of [-1, 1]) { quadStroke(g, [cx + k * (bw + 2), hip - 40], [cx + k * (bw - 18), hip - 34], [cx + k * (bw - 40), hip - 46], 4, pc);
      quadStroke(g, [cx + k * (tw - 8), shoulderY + 92], [cx + k * (tw - 22), shoulderY + 100], [cx + k * (tw - 34), shoulderY + 92], 4, pc); }
  }
  g.save(); if (ba > 0.02) { g.translate(cx + bs * ba * 34, 0); g.scale(1 - 0.55 * ba, 1); g.translate(-cx, 0); }   // détails du devant (col, cordons, poche) qui glissent vers l'avant quand le corps tourne
  if (R) robotTorse(g, R, { cx, shoulderY, hip, S, bw, tw, jacket, t, seed, back: BACK, sit });
  else if (BACK) {   // capuche dans le dos
    if (!o.dress && !x.tie) { shape(g, c => { c.moveTo(cx - 58 * S, shoulderY + 4); c.quadraticCurveTo(cx, shoulderY - 18, cx + 58 * S, shoulderY + 4); c.quadraticCurveTo(cx + 50 * S, shoulderY + 92, cx, shoulderY + 104); c.quadraticCurveTo(cx - 50 * S, shoulderY + 92, cx - 58 * S, shoulderY + 4); c.closePath(); }, mul(jacket, 0.86), 6);
      stroke(g, [[cx, shoulderY + 104], [cx, hip - 10]], 4, mul(jacket, 0.7)); }
  } else if (x.tie) {   // chemise + cravate (prof, patron)
    shape(g, c => { c.moveTo(cx - 34, shoulderY + 4); c.lineTo(cx, shoulderY + 70); c.lineTo(cx + 34, shoulderY + 4); c.closePath(); }, '#f4f4f4', 5);
    shape(g, c => { c.moveTo(cx - 9, shoulderY + 16); c.lineTo(cx + 9, shoulderY + 16); c.lineTo(cx + 14, shoulderY + 120); c.lineTo(cx, shoulderY + 140); c.lineTo(cx - 14, shoulderY + 120); c.closePath(); }, x.tie, 5);
  } else if (x.plainTop) {   // robe unie (prof TOI) : col rond plus foncé + couture à la taille
    shape(g, c => { c.ellipse(cx + lean * 0.4, shoulderY + 8, 46 * S, 16, 0, 0, Math.PI * 2); }, mul(jacket, 0.8), 5);
  } else if (x.topStyle && !o.dress) {   // 12/12 Bryan : tout le monde ne s'habille pas pareil (TOI : doudoune, blazer d'uniforme, veste zippée, pull, chemise)
    const ts2 = x.topStyle, dk = mul(jacket, 0.78);
    if (ts2 === 'uniform') {   // blazer + chemise blanche + cravate
      shape(g, c => { c.moveTo(cx - 36, shoulderY + 4); c.lineTo(cx, shoulderY + 84); c.lineTo(cx + 36, shoulderY + 4); c.closePath(); }, '#f4f4f4', 5);
      shape(g, c => { c.moveTo(cx - 8, shoulderY + 18); c.lineTo(cx + 8, shoulderY + 18); c.lineTo(cx + 11, shoulderY + 76); c.lineTo(cx, shoulderY + 88); c.lineTo(cx - 11, shoulderY + 76); c.closePath(); }, x.tie2 || '#2a3a7a', 4);
      for (const sd of [-1, 1]) shape(g, c => { c.moveTo(cx + sd * 36, shoulderY + 4); c.lineTo(cx + sd * 8, shoulderY + 90); c.lineTo(cx + sd * 30, shoulderY + 60); c.closePath(); }, dk, 4);
    } else if (ts2 === 'zip') {   // veste zippée ouverte sur un t-shirt
      shape(g, c => { c.moveTo(cx - 26, shoulderY + 8); c.lineTo(cx + 26, shoulderY + 8); c.lineTo(cx + 22, hip + 6); c.lineTo(cx - 22, hip + 6); c.closePath(); }, x.inner || '#f4f4f4', 5);
      for (const sd of [-1, 1]) { stroke(g, [[cx + sd * 26, shoulderY + 10], [cx + sd * 22, hip + 4]], 6, '#d8dae4'); shape(g, c => { c.moveTo(cx + sd * 26, shoulderY + 2); c.lineTo(cx + sd * 58, shoulderY - 2); c.lineTo(cx + sd * 40, shoulderY + 34); c.closePath(); }, dk, 4); }
    } else if (ts2 === 'puffer') {   // doudoune : col montant + boudins horizontaux
      for (let k = 1; k <= 4; k++) quadStroke(g, [cx - bw + 6, shoulderY + k * 34], [cx, shoulderY + k * 34 + 10], [cx + bw - 6, shoulderY + k * 34], 4, dk);
      shape(g, c => { c.ellipse(cx + lean * 0.4, shoulderY + 6, 60 * S, 20, 0, 0, Math.PI * 2); }, mul(jacket, 0.9), 5);
      stroke(g, [[cx, shoulderY + 22], [cx, hip + 2]], 5, dk);
    } else if (ts2 === 'shirt') {   // chemise : col pointu + boutons
      for (const sd of [-1, 1]) shape(g, c => { c.moveTo(cx, shoulderY + 14); c.lineTo(cx + sd * 40, shoulderY - 2); c.lineTo(cx + sd * 30, shoulderY + 30); c.closePath(); }, mul(jacket, 1.12), 4);
      for (let k = 0; k < 4; k++) ell(g, cx, shoulderY + 44 + k * 32, 4, 4, dk, 0);
    } else {   // pull col rond + bande en bas
      shape(g, c => { c.ellipse(cx + lean * 0.4, shoulderY + 8, 46 * S, 16, 0, 0, Math.PI * 2); }, dk, 5);
      stroke(g, [[cx - bw + 4, hip - 6], [cx + bw - 4, hip - 6]], 10, dk);
      if (x.stripe) stroke(g, [[cx - tw + 10, shoulderY + 70], [cx + tw - 10, shoulderY + 70]], 14, x.stripe);
    }
  } else if (!o.dress) {
    // capuche roulée autour du cou + cordons + poche ventrale
    shape(g, c => { c.ellipse(cx + lean * 0.4, shoulderY + 10, 74 * S, 26, 0, 0, Math.PI * 2); }, mul(jacket, 0.88), 6, 10);
    for (const s of [-1, 1]) { stroke(g, [[cx + s * 22, shoulderY + 26], [cx + s * 26, shoulderY + 110]], 9, INK); stroke(g, [[cx + s * 22, shoulderY + 26], [cx + s * 26, shoulderY + 110]], 4, x.strings || '#f4f4f8'); }
    if (!sit) shape(g, c => { c.moveTo(cx - 70 * S, hip - 92); c.lineTo(cx + 70 * S, hip - 92); c.lineTo(cx + 84 * S, hip - 18); c.lineTo(cx - 84 * S, hip - 18); c.closePath(); }, mul(jacket, 0.9), 5);
  }
  if (!BACK && x.neckScarf) {   // 13/12 foulard noué au cou (hôtesse TOI : uniforme marine + foulard rouge)
    shape(g, c => { c.ellipse(cx + lean * 0.4, shoulderY + 6, 40 * S, 13, 0, 0, Math.PI * 2); }, x.neckScarf, 5);
    shape(g, c => { c.moveTo(cx + 6, shoulderY + 10); c.lineTo(cx + 40 * S, shoulderY + 58); c.lineTo(cx + 18 * S, shoulderY + 64); c.closePath(); }, x.neckScarf, 4);
    shape(g, c => { c.moveTo(cx + 2, shoulderY + 10); c.lineTo(cx - 10 * S, shoulderY + 56); c.lineTo(cx + 12 * S, shoulderY + 52); c.closePath(); }, mul(x.neckScarf, 0.85), 4);
    ell(g, cx + 4, shoulderY + 14, 9, 8, mul(x.neckScarf, 0.8), 3);
  }
  if (!BACK && x.cardigan) {   // gilet ouvert sur un haut de couleur (fille TOI : gilet crème sur haut jaune)
    shape(g, c => { c.moveTo(cx - 30, shoulderY + 14); c.lineTo(cx + 30, shoulderY + 14); c.lineTo(cx + 34, hip + 8); c.lineTo(cx - 34, hip + 8); c.closePath(); }, x.top || '#f2b52e', 5);
    for (const sd of [-1, 1]) stroke(g, [[cx + sd * 30, shoulderY + 16], [cx + sd * 34, hip + 6]], 5, mul(jacket, 0.75));
  }
  if (o.longDress && !sit) {   // robe longue (prof) : jupe évasée jusqu'aux chevilles + ceinture
    const bw = bw0 * (1 - 0.5 * ba);
    const sk = (c) => { c.moveTo(cx - bw, hip - 20); c.lineTo(cx + bw, hip - 20); c.quadraticCurveTo(cx + bw + 40, sole - 120, cx + bw + 34, sole - 55); c.lineTo(cx - bw - 34, sole - 55); c.quadraticCurveTo(cx - bw - 40, sole - 120, cx - bw, hip - 20); c.closePath(); };
    shape(g, sk, jacket, 0, 0); celShade(g, sk, mul(jacket, 0.8), -30, 0, jacket, 24); shape(g, sk, null);
    stroke(g, [[cx - bw + 4, hip - 22], [cx + bw - 4, hip - 22]], 7, mul(jacket, 0.6));
  }
  if (!BACK && x.ribbon) { shape(g, c => { c.moveTo(cx - 14, shoulderY + 10); c.lineTo(cx + 14, shoulderY + 10); c.lineTo(cx + 6, shoulderY + 30); c.closePath(); }, x.ribbon, 4);
    for (const sd of [-1, 1]) shape(g, c => { c.moveTo(cx + sd * 2, shoulderY + 28); c.lineTo(cx + sd * 18, shoulderY + 80); c.lineTo(cx + sd * 6, shoulderY + 78); c.closePath(); }, x.ribbon, 4); }
  if (x.backpack) for (const s of [-1, 1]) stroke(g, [[cx + s * 56, shoulderY + 8], [cx + s * 66, shoulderY + 150]], 12, mul(x.backpack, 0.7));
  g.restore();
  if (ba > 0.45 && x.backpack) shape(g, c => rrect(c, cx - bs * (tw + 46), shoulderY + 30, cx - bs * (tw - 6), hip - 20, 22), x.backpack, 6);   // sac à dos visible de profil
  if (opts.extra) opts.extra(g, { cx, shoulderY, hip, S });
  // ---- tête
  g.save();
  if (P.headTilt) { g.translate(H.cx, shoulderY); g.rotate(P.headTilt * Math.PI / 180 * 0.8); g.translate(-H.cx, -shoulderY); }
  const head = (c) => c.ellipse(H.cx, hc, rxH, ryH, 0, 0, Math.PI * 2);
  if (x.carton) cartonTorse(g, x.carton, { cx, shoulderY, hip, S, bw, back: BACK });
  if (!R && x.torse && !BACK) robotTorse(g, { torse: x.torse }, { cx, shoulderY, hip, S, bw, tw, jacket, t, seed, back: false, sit });   // l'inspecteur sans son masque garde son manteau
  if (x.pardessus) pardessus(g, jacket, { cx, shoulderY, hip, S, bw, back: BACK });
  if (x.robe) robeLongue(g, jacket, { cx, hip, footY: sole, t, seed });
  if (x.tricolore) tricolore(g, { cx, shoulderY, hip, back: BACK });
  if (x.sacoche) sacoche(g, x.sacoche === true ? '#ffc62e' : x.sacoche, { cx, shoulderY, hip, S, back: BACK });
  if (x.echarpe) echarpe(g, x.echarpe, { cx, shoulderY, hip, t, seed, back: BACK, lean });
  if (x.collier && !BACK) collier(g, x.collier, { cx, shoulderY, t });
  tete4();
  if (R) { robotTete(g, R, { H, hc, rxH, ryH, turn: BACK ? 0 : (opts.turn ?? facing * 0.6), back: BACK, t, seed, parle: P.talkOpen || 0 }); }
  else {
  shape(g, head, headCol, 0, 0);
  celShade(g, head, opts.white ? (SOFT() ? '#cdc6ea' : '#dcd8ee') : mul(headCol, SOFT() ? 0.8 : 0.86), -26, -14, headCol, 22);
  if (x.peinture) peintureTete(g, { H, hc, rxH, ryH, back: BACK });
  if (x.peinture && x.coule !== undefined && !BACK) peintureCoule(g, x.coule, x.peinture, { H, hc, rxH, ryH, turn: opts.turn ?? facing * 0.6 });
  shape(g, head, null, LW + 1); }
  if (BACK && R) { robotCoiffe(g, R, { H, hc, rxH, ryH, t, seed, turn: 0, back: true });
    g.restore(); g.restore(); g.restore(); if (opts.onArms) opts.onArms(armPts); if (opts.onHead) opts.onHead(H.cx, hc, ryH); return; }
  if (BACK) {   // arrière de la tête : cheveux qui couvrent le crâne (rien pour le héros chauve)
    const hasHair = (!opts.white || opts.hairOnWhite) && o.hat !== null, hcol = o.hat === 'cap' ? (o.cap || '#3a3a5a') : (o.hair || '#3a2416');
    if (hasHair && x.hairStyle === 'bob') {   // 11/12 carré vu de dos (TOI) : casque noir qui descend sous le menton, bas festonné
      const low = ryH * 1.05, hb = (c) => { c.moveTo(H.cx - rxH * 1.08, hc + low * 0.7); c.bezierCurveTo(H.cx - rxH * 1.2, hc - ryH * 1.3, H.cx + rxH * 1.2, hc - ryH * 1.3, H.cx + rxH * 1.08, hc + low * 0.7);
        const n = 7; for (let i = 1; i <= n; i++) { const xa = H.cx + rxH * 1.08 - (i - 0.5) * rxH * 2.16 / n, xb = H.cx + rxH * 1.08 - i * rxH * 2.16 / n; c.quadraticCurveTo(xa, hc + low * (0.95 + 0.05 * (i % 2)), xb, hc + low * 0.72); } c.closePath(); };
      shape(g, hb, hcol, 0); celShade(g, hb, mul(hcol, 0.78), -20, -10, hcol); shape(g, hb, null, LW);
      stroke(g, [[H.cx - rxH * 0.35, hc - ryH * 0.1], [H.cx - rxH * 0.42, hc + ryH * 0.35]], 12, 'rgba(255,255,255,0.28)');   // reflet
    } else if (hasHair) { const low = x.longHair || x.pigtails ? ryH * 1.25 : x.bun ? ryH * 0.8 : ryH * 0.92;   // 21/12 cheveux courts vus de dos : jusqu'à la nuque (à 0,38 le bas blanc ressemblait à un visage sans yeux)
      const hb = (c) => { c.moveTo(H.cx - rxH * 1.03, hc + low * 0.6); c.bezierCurveTo(H.cx - rxH * 1.30, hc - ryH * 1.62, H.cx + rxH * 1.30, hc - ryH * 1.62, H.cx + rxH * 1.03, hc + low * 0.6);   /* 28/12 jusqu'en haut du crâne : plus de liseré blanc */ c.quadraticCurveTo(H.cx, hc + low * 1.1, H.cx - rxH * 1.03, hc + low * 0.6); c.closePath(); };
      shape(g, hb, hcol, 0); celShade(g, hb, mul(hcol, 0.78), -20, -10, hcol); shape(g, hb, null, LW);
      if (!x.curls && o.hat !== 'cap') {   // 31/12 mèches vues de dos, comme de face : sans elles des cheveux blancs ressemblaient à un casque
        const ny = hc + low * 0.62, ty = hc - ryH * (x.bun ? 0.92 : 0.98); g.save(); g.beginPath(); hb(g); g.clip();
        for (const u of [-0.86, -0.56, -0.28, 0, 0.28, 0.56, 0.86]) { g.beginPath(); g.moveTo(H.cx + u * rxH * 0.22, ty); g.bezierCurveTo(H.cx + u * rxH * 1.05, hc - ryH * 0.85, H.cx + u * rxH * 1.22, hc - ryH * 0.1, H.cx + u * rxH * (x.bun ? 0.72 : 1.0), ny + (1 - u * u) * low * 0.26 - (x.bun ? 0 : 14 + 10 * Math.abs(Math.round(u * 10) % 3))); g.lineWidth = 5; g.lineCap = 'round'; g.strokeStyle = mul(hcol, 0.72); g.stroke(); }
        g.beginPath(); g.ellipse(H.cx - rxH * 0.12, hc - ryH * 0.2, rxH * 0.72, ryH * 0.62, 0, Math.PI * 1.12, Math.PI * 1.42); g.lineWidth = 13; g.strokeStyle = 'rgba(255,255,255,0.30)'; g.stroke(); g.restore(); }
      if (x.curls) { for (const [u, v, r] of [[-0.98, 0.1, 25], [0.98, 0.1, 25], [-0.98, -0.42, 27], [0.98, -0.42, 27], [-0.62, -0.86, 29], [0.62, -0.86, 29], [0, -1.02, 31], [-0.62, 0.52, 25], [0.62, 0.52, 25], [0, 0.66, 27], [-0.42, -0.3, 27], [0.42, -0.3, 27], [0, 0.16, 28], [-0.05, -0.62, 27]]) ell(g, H.cx + u * rxH, hc + v * ryH, r, r * 0.94, hcol, 5); }   // boucles vues de dos
      if (x.bun) { ell(g, H.cx, hc - ryH * 0.95, 34, 30, hcol, LW); for (const k of [0.45, 0.8]) { g.beginPath(); g.ellipse(H.cx + 3, hc - ryH * 0.95 + 2, 34 * k * 0.8, 30 * k * 0.8, 0, 0.5, 4.6); g.lineWidth = 4; g.strokeStyle = mul(hcol, 0.72); g.stroke(); } } }
    if (opts.white && !hasHair) for (const [v, w] of [[0.66, 0.30], [0.80, 0.22]]) {   // 02/01 Léo chauve vu de dos : deux plis à la nuque, sinon la boule blanche ressemble à un visage vide
      g.beginPath(); g.moveTo(H.cx - rxH * w, hc + ryH * v); g.quadraticCurveTo(H.cx, hc + ryH * (v + 0.07), H.cx + rxH * w, hc + ryH * v); g.lineWidth = 5; g.lineCap = 'round'; g.strokeStyle = 'rgba(43,30,90,0.45)'; g.stroke(); }
    if (x.passoire) passoire(g, x.passoire, { H, hc, rxH, ryH, turn: 0 });
    if (x.coiffe) coiffe(g, x.coiffe, { H, hc, rxH, ryH, turn: 0, back: true });
    if (opts.extraHead) opts.extraHead(g, { H, hc });
    g.restore(); g.restore(); g.restore(); if (opts.onArms) opts.onArms(armPts); if (opts.onHead) opts.onHead(H.cx, hc, ryH); return;
  }
  if (opts.flush && opts.flush.c === 'blush' && opts.flush.k > 0.01) {   // 14/12 TOI : il rougit de plaisir = ombre rose-violet sous les deux yeux, pas toute la tête
    const k = Math.min(1, opts.flush.k); g.save();
    for (const sd of [-1, 1]) { const bx = H.cx + sd * rxH * 0.38, by = hc + ryH * 0.3, gr = g.createRadialGradient(bx, by, 1, bx, by, rxH * 0.32);
      gr.addColorStop(0, `rgba(196,96,190,${0.8 * k})`); gr.addColorStop(1, 'rgba(196,96,190,0)'); g.fillStyle = gr; g.beginPath(); g.ellipse(bx, by, rxH * 0.34, ryH * 0.16, 0, 0, Math.PI * 2); g.fill(); }
    g.restore(); }
  else if (opts.flush && opts.flush.k > 0.01) {   // 13/12 la tête change de couleur (rougit, pâlit, verdit), sous les yeux et la bouche
    const FL = { red: [234, 76, 60], pink: [255, 120, 150], pale: [190, 210, 235], green: [150, 200, 110], violet: [150, 84, 200] }[opts.flush.c] || [236, 70, 70];
    g.save(); g.globalAlpha = Math.min(0.97, opts.flush.k); g.beginPath(); g.ellipse(H.cx, hc, rxH * 0.985, ryH * 0.985, 0, 0, Math.PI * 2);   // TOI « rouge tomate » : toute la tête
    const gr = g.createRadialGradient(H.cx, hc + ryH * 0.25, rxH * 0.2, H.cx, hc, rxH * 1.05); gr.addColorStop(0, `rgb(${FL})`); gr.addColorStop(1, `rgba(${FL},${0.55 + 0.4 * Math.min(1, opts.flush.k)})`); g.fillStyle = gr; g.fill(); g.restore(); }
  if ((!opts.white || opts.hairOnWhite) && o.hat !== null && !x.petard) hairFront(g, H, hc, o.hair || '#3a2416', o.hat === 'cap' ? 'cap' : (x.hairStyle || (x.curls ? 'curly' : x.bun ? 'bun' : 'short')), { ...x, cap: o.cap }, seed, facing);
  if (opts.headProp === 'crepe') {   // 16/12 « la crêpe retombe… sur la casquette du facteur » : on la VOIT, posée sur le haut de la tête, les bords qui pendent
    const ty = hc - ryH * 0.9, cw = rxH * 1.02; g.save(); g.lineJoin = 'round';
    g.beginPath(); g.moveTo(H.cx - cw, ty + ryH * 0.08);
    g.bezierCurveTo(H.cx - cw * 1.05, ty + ryH * 0.42, H.cx - cw * 0.82, ty + ryH * 0.5, H.cx - cw * 0.7, ty + ryH * 0.2);
    g.quadraticCurveTo(H.cx, ty + ryH * 0.32, H.cx + cw * 0.7, ty + ryH * 0.2);
    g.bezierCurveTo(H.cx + cw * 0.8, ty + ryH * 0.55, H.cx + cw * 1.06, ty + ryH * 0.4, H.cx + cw, ty + ryH * 0.06);
    g.quadraticCurveTo(H.cx, ty - ryH * 0.34, H.cx - cw, ty + ryH * 0.08); g.closePath();
    g.fillStyle = '#efc27a'; g.fill(); g.lineWidth = 6; g.strokeStyle = '#2a1f5c'; g.stroke();
    g.fillStyle = 'rgba(176,112,48,0.75)';
    for (const [dx, dy, r] of [[-0.45, 0.02, 0.07], [0.1, -0.06, 0.09], [0.5, 0.05, 0.06], [-0.1, 0.12, 0.05], [0.32, 0.16, 0.05]]) { g.beginPath(); g.ellipse(H.cx + dx * cw, ty + dy * ryH, r * cw, r * cw * 0.6, 0, 0, Math.PI * 2); g.fill(); }
    g.restore(); }
  // visage
  let F = FACES[P.expr] || FACES.neutral;
  if (P.exprPrev && P.exprK < 1) {   // 11/12 transition douce d'une expression à l'autre (paupières et sourcils glissent)
    const F0 = FACES[P.exprPrev] || FACES.neutral, k = P.exprK, L = (a, b) => a + (b - a) * k;
    F = { ...(k < 0.5 ? F0 : F), lid: L(F0.lid, F.lid), brow: [L(F0.brow[0], F.brow[0]), L(F0.brow[1], F.brow[1])] }; }
  if (P.browLift) F = { ...F, brow: [F.brow[0] + P.browLift, F.brow[1] + P.browLift * 1.3] };   // sourcils qui se lèvent un instant (vie du visage)
  if (!F.happy && !F.squeeze && !F.wide && F.lid > 0.05 && F.lid < 0.95 && (x.lidBias || x.lashes)) F = { ...F, lid: Math.max(0.08, Math.min(0.8, F.lid + (x.lidBias ?? -0.12))) };   // 12/12 filles : yeux plus ouverts ; chacun son regard
  if (x.browArch) F = { ...F, brow: [F.brow[0] + x.browArch * 0.4, F.brow[1] - x.browArch * 0.6] };
  const lid = Math.max(F.lid, opts.blink ? 1 : 0, P.sleep ? 1 : 0);
  const turn = opts.turn ?? facing * 0.6, at = Math.min(1, Math.abs(turn)), ts = Math.sign(turn);   // 11/12 tête de 3/4 continue (TOI : visage décalé, œil lointain écrasé)
  const fx = H.cx + Math.sign(turn) * Math.min(1.3, at) * rxH * 0.42, ey = hc + 12, look = (P.look || 0) + turn * 0.7;
  const prof = Math.max(0, Math.min(1, (Math.abs(turn) - 0.85) / 0.1));   // 12/12 vrai profil (TOI) : un seul œil, près du bord avant
  const eyeX = (s) => fx + s * 40 * (ts && s === ts ? 1 - 0.38 * at : 1 - 0.06 * at) + ts * 38 * prof, eyeK = (s) => (ts && s === ts ? 1 - 0.3 * at : 1);   // œil LOINTAIN = du côté où le visage tourne (écrasé, reste dans la tête)
  const Fe = { ...(P.sleep ? { ...F, happy: false, wide: false, squeeze: false } : F), _lashes: !!x.lashes };
  for (const s of [-1, 1]) {
    const exx = eyeX(s);
    if (ts && s === ts && prof > 0.5) continue;
    g.save(); g.translate(exx, ey); g.scale(eyeK(s), 1); g.translate(-exx, -ey);
    eyeTOI(g, exx, ey, s, Fe, lid, look, headCol); g.restore();
    if (!(F.oneBrow && s < 0)) {   // sourcils épais
      let [dI, dO] = F.brow; const by = ey - 44 + 16 * Math.min(lid, 0.6) + (F.lookDown ? 5 : 0); if (F.oneBrowUp) { if (s < 0) { dI = 2; dO = 2; } else { dI -= 4; dO -= 10; } }   // TOI : sourcils épais, proches de l'œil, qui descendent avec la paupière
      g.save(); g.translate(exx, by); g.scale(eyeK(s), 1); g.translate(-exx, -by); quadStroke(g, [exx - s * 17, by + dI], [exx + s * 4, by + Math.min(dI, dO) - 7], [exx + s * 25, by + dO + 2], 9.5); g.restore();
    } else stroke(g, [[exx - 22, ey - 42], [exx + 26, ey - 44]], 12);
  }
  if (opts.white) for (const sd of [-1, 1]) {   // joues roses (TOI)
    if (ts && sd === ts && at > 0.55) continue; const gx = fx + sd * 58 * (ts && sd === ts ? 0.7 : 1), gy = ey + 40, gr = g.createRadialGradient(gx, gy, 2, gx, gy, 26);
    gr.addColorStop(0, 'rgba(255,130,165,0.16)'); gr.addColorStop(1, 'rgba(255,130,165,0)'); g.fillStyle = gr; g.beginPath(); g.ellipse(gx, gy, 24, 15, 0, 0, Math.PI * 2); g.fill(); }
  if (x.cheekRing && opts.white) { const sd = x.cheekRing < 0 ? -1 : 1; if (!(ts && sd === ts && at > 0.55)) { const gx = fx + sd * 60 * (ts && sd === ts ? 0.7 : 1), gy = ey + 44;   // 13/12 marque du hublot sur la joue (TOI) : anneau rose
    g.save(); g.lineWidth = 7; g.strokeStyle = 'rgba(235,90,120,0.9)'; g.fillStyle = 'rgba(255,170,190,0.45)'; g.beginPath(); g.ellipse(gx, gy, 26, 30, 0, 0, Math.PI * 2); g.fill(); g.stroke(); g.restore(); } }
  if (P.talkOpen > 0.12 && !P.sleep) { const o = P.talkOpen, mx = fx + turn * 14, my = hc + 64;   // 12/12 bouche ouverte au rythme de la voix
    ell(g, mx, my + 3, 10 + 5 * o, 3 + 13 * o, '#5a1e3a', 5.5); if (o > 0.4) ell(g, mx, my + 3 + 7 * o, 5 + 3 * o, 2 + 2.5 * o, '#e0707a', 0); }
  else {
    if (F.puff) for (const sd of [-1, 1]) { const r = 1 + 0.05 * Math.sin(t * 26 + sd), px = fx + turn * 14 + sd * 47, py = hc + 62; ell(g, px, py, 33 * r, 30 * r, headCol, 0); ell(g, px, py, 27 * r, 24 * r, 'rgba(255,110,140,0.55)', 0); g.save(); g.lineWidth = 6; g.strokeStyle = INK; g.beginPath(); g.ellipse(px, py, 33 * r, 30 * r, 0, sd > 0 ? -1.25 : 1.7, sd > 0 ? 1.45 : 4.4); g.stroke(); g.restore(); }   // joues gonflées
    mouthTOI(g, P.sleep ? 'dash' : F.mouth, fx + turn * 14, hc + 64, t); }
  if (x.eyeDots && lid < 0.9) for (const sd of [-1, 1]) for (const [dx, dy] of [[-6, 6], [5, 9], [-1, 14], [7, 2]]) ell(g, eyeX(sd) + dx * eyeK(sd) + look * 5, ey + dy, 2.6, 2.6, '#ff8fb8', 0);   // yeux pailletés (rouquin TOI)
  if (x.clip) { g.save(); g.translate(H.cx - rxH * 0.45, hc - ryH * 0.62); g.rotate(-0.5); shape(g, c => rrect(c, -26, -7, 26, 7, 6), x.clip, 4); g.restore(); }
  if (x.earrings) for (const sd of [-1, 1]) { if (ts && sd === ts && at > 0.35) continue; const ex = H.cx + sd * rxH * (0.98 - (ts && sd === -ts ? 0.22 * at : 0))   /* oreille visible = côté proche (TOI) */, eyy = hc + ryH * 0.32; ell(g, ex, eyy, 7, 7, '#ffffff', 4); shape(g, c => { c.moveTo(ex, eyy + 10); c.lineTo(ex + 7, eyy + 20); c.lineTo(ex, eyy + 30); c.lineTo(ex - 7, eyy + 20); c.closePath(); }, '#ffffff', 4); }
  if (x.bigGlasses) { g.save(); g.lineWidth = 10; g.strokeStyle = x.bigGlasses; for (const s2 of [-1, 1]) { if (ts && s2 === ts && prof > 0.5) continue; g.beginPath(); g.ellipse(eyeX(s2), ey + 2, 38 * eyeK(s2), 36, 0, 0, Math.PI * 2); g.stroke(); }
    if (prof <= 0.5) { g.beginPath(); g.moveTo(eyeX(-1) + 38 * eyeK(-1) - 2, ey - 4); g.lineTo(eyeX(1) - 38 * eyeK(1) + 2, ey - 4); g.stroke(); } g.restore(); }
  if (x.glasses) for (const s of [-1, 1]) { if (ts && s === ts && prof > 0.5) continue; ell(g, eyeX(s), ey, 27 * eyeK(s), 25, x.buee ? 'rgba(246,250,255,0.93)' : 'rgba(220,240,255,0.25)', 6); }
  if (x.glasses && prof <= 0.5) stroke(g, [[fx - 8, ey], [fx + 8, ey]], 6);
  if (x.glassesUp) { const gy = hc - 0.66 * ryH; for (const s of [-1, 1]) { if (ts && s === ts && prof > 0.5) continue; ell(g, eyeX(s), gy, 25 * eyeK(s), 21, 'rgba(220,240,255,0.5)', 6); } if (prof <= 0.5) stroke(g, [[fx - 8, gy], [fx + 8, gy]], 6); }   // 13/12 lunettes relevées sur la tête
  if (x.headband) { const y0 = hc - 0.62 * ryH, y1 = hc - 0.38 * ryH;   // 13/12 bandeau de cuisinier japonais + nœud sur le côté
    shape(g, c => { c.moveTo(H.cx - rxH * 0.97, y1 + 6); c.quadraticCurveTo(H.cx, y1 + 22, H.cx + rxH * 0.97, y1 + 6); c.lineTo(H.cx + rxH * 0.9, y0); c.quadraticCurveTo(H.cx, y0 + 16, H.cx - rxH * 0.9, y0); c.closePath(); }, x.headband, 6);
    ell(g, H.cx + rxH * 0.95, (y0 + y1) / 2 + 6, 16, 14, x.headband, 5); shape(g, c => { c.moveTo(H.cx + rxH * 0.98, (y0 + y1) / 2); c.lineTo(H.cx + rxH * 1.3, y0 - 20); c.lineTo(H.cx + rxH * 1.24, y1 + 10); c.closePath(); }, x.headband, 5); }
  if (F.tear) for (const k of [-1, 1]) { if (ts && k === ts && at > 0.3) continue; const lx = eyeX(k) + k * 6, ly = ey + 26 + ((opts.t || 0) * 0.9 % 1) * 26;   // larme qui coule
    shape(g, c => { c.moveTo(lx, ly - 15); c.quadraticCurveTo(lx + 13, ly + 5, lx, ly + 12); c.quadraticCurveTo(lx - 13, ly + 5, lx, ly - 15); }, '#7fd0ff', 5); }
  if (!R && (F.sweat || P.expr === 'nervous')) shape(g, c => { const sx = H.cx + rxH * 0.78, sy = hc - ryH * 0.55; c.moveTo(sx, sy - 22); c.quadraticCurveTo(sx + 16, sy, sx, sy + 10); c.quadraticCurveTo(sx - 16, sy, sx, sy - 22); }, '#9fd8ff', 5);
  if (P.notes) for (let i = 0; i < 2; i++) { const k = (t * 0.6 + i * 0.5) % 1, nx = H.cx + rxH * (0.6 + 0.3 * i) + Math.sin((t + i) * 3) * 12, ny = hc - ryH * 0.9 - k * 90;   // 14/12 notes de musique (fredonne / joue)
    g.globalAlpha = 1 - k; g.fillStyle = INK; g.strokeStyle = INK; g.lineWidth = 5; g.beginPath(); g.ellipse(nx, ny, 11, 8, -0.4, 0, Math.PI * 2); g.fill();
    g.beginPath(); g.moveTo(nx + 9, ny - 2); g.lineTo(nx + 9, ny - 42); g.lineTo(nx + 24, ny - 32); g.stroke(); g.globalAlpha = 1; }
  if (P.sleep) { g.fillStyle = INK; g.font = 'bold 46px sans-serif'; const k = (t * 0.7) % 1; g.globalAlpha = 1 - k; g.fillText('z', H.cx + rxH * 0.7 + k * 30, hc - ryH * 0.9 - k * 60); g.globalAlpha = 1; }
  if (P.tears) for (const s of [-1, 1]) { const ex2 = fx + s * 34; stroke(g, [[ex2, ey + 18], [ex2 + s * 3, ey + 70 + 8 * Math.sin(t * 6 + s)]], 9, '#7cc8ff'); }
  if (x.bruise) ell(g, fx - 34, ey + 4, 26, 24, 'rgba(120,50,170,0.35)', 0);
  // 13/12 âges (longue « choisir ton âge ») : barbe de 3 jours, moustache, rides, touffes blanches de vieux
  if (x.stubble) { const bc = typeof x.stubble === 'string' ? x.stubble : 'rgba(70,60,80,0.55)';
    for (let i = 0; i < 70; i++) { const a = Math.PI * (0.12 + 0.76 * ((i * 0.618) % 1)), rr = 0.62 + 0.3 * ((i * 0.377) % 1);
      const px = H.cx + turn * rxH * 0.3 + Math.cos(a) * rxH * rr * 0.92, py = hc + Math.sin(a) * ryH * rr * 0.98;
      if (py < hc + ryH * 0.22) continue; ell(g, px, py, 2.4, 2.4, bc, 0); } }
  if (x.mustache) { const mx = fx + turn * 14, my = hc + 50; shape(g, c => { c.moveTo(mx, my - 2); c.quadraticCurveTo(mx - 22, my - 10, mx - 34, my + 8); c.quadraticCurveTo(mx - 16, my + 4, mx, my + 6); c.quadraticCurveTo(mx + 16, my + 4, mx + 34, my + 8); c.quadraticCurveTo(mx + 22, my - 10, mx, my - 2); c.closePath(); }, x.mustache, 4); }
  if (x.wrinkles) { const wc = 'rgba(60,40,90,0.55)';
    for (const k of [0, 1, 2]) quadStroke(g, [fx - 42 + k * 6, hc - ryH * 0.5 - k * 13], [fx, hc - ryH * 0.56 - k * 13 - 6], [fx + 42 - k * 6, hc - ryH * 0.5 - k * 13], 3.5, wc);
    for (const s2 of [-1, 1]) { if (ts && s2 === ts && at > 0.5) continue; const ex3 = eyeX(s2) + s2 * 30; for (const k of [-1, 0, 1]) stroke(g, [[ex3, ey + k * 7], [ex3 + s2 * 14, ey + k * 11]], 3, wc); }
    for (const s2 of [-1, 1]) quadStroke(g, [fx + s2 * 30, hc + 40], [fx + s2 * 42, hc + 58], [fx + s2 * 34, hc + 78], 3.5, wc); }
  if (x.oldHair) for (const s2 of [-1, 1]) { if (ts && s2 === ts && at > 0.6) continue; const hx = H.cx + s2 * rxH * 0.93, hy = hc - ryH * 0.05;
    shape(g, c => { c.moveTo(hx, hy - 40); c.quadraticCurveTo(hx + s2 * 34, hy - 30, hx + s2 * 26, hy + 6); c.quadraticCurveTo(hx + s2 * 36, hy + 14, hx + s2 * 14, hy + 34); c.quadraticCurveTo(hx - s2 * 4, hy + 10, hx, hy - 40); c.closePath(); }, x.oldHair, 5); }
  if (x.bandage) { g.save(); g.translate(H.cx + 40, hc - ryH * 0.62); g.rotate(-0.5); shape(g, c => rrect(c, -40, -12, 40, 12, 6), '#f2cfa6', 5); g.restore(); }
  if (R) robotCoiffe(g, R, { H, hc, rxH, ryH, t, seed, turn: opts.turn ?? facing * 0.6, back: false });
  if (x.petard) {   // cheveux en pétard : douze épis dans tous les sens, une mèche sur le front
    const hcol = o.hair || '#6a5a4a', n = 12, ep = (c) => { c.moveTo(H.cx - rxH * 1.04, hc - ryH * 0.02); for (let i = 0; i < n; i++) { const a = Math.PI * (1.02 + 0.96 * (i + 0.5) / n), b = Math.PI * (1.02 + 0.96 * (i + 1) / n), l = 1.42 + 0.20 * Math.sin(i * 2.7) + 0.02 * Math.sin(t * 3 + i), d = 0.10 * Math.sin(i * 1.9); c.lineTo(H.cx + rxH * l * Math.cos(a + d), hc + ryH * l * Math.sin(a + d)); if (i < n - 1) c.lineTo(H.cx + rxH * 1.04 * Math.cos(b), hc + ryH * 1.04 * Math.sin(b)); }
      c.lineTo(H.cx + rxH * 1.04, hc - ryH * 0.02); c.lineTo(H.cx + rxH * 0.84, hc - ryH * 0.42); c.lineTo(H.cx + rxH * 0.5, hc - ryH * 0.60); c.lineTo(H.cx + rxH * 0.3, hc - ryH * 0.42); c.lineTo(H.cx + rxH * 0.02, hc - ryH * 0.64); c.lineTo(H.cx - rxH * 0.3, hc - ryH * 0.46); c.lineTo(H.cx - rxH * 0.5, hc - ryH * 0.62); c.lineTo(H.cx - rxH * 0.84, hc - ryH * 0.40); c.closePath(); };
    shape(g, ep, hcol, 0, 0); celShade(g, ep, mul(hcol, 0.76), -20, -12, hcol, 10); shape(g, ep, null, LW); }
  if (x.nezRouge) { const at_ = Math.max(-1, Math.min(1, opts.turn ?? facing * 0.6)), nx = H.cx + at_ * rxH * 0.42, ny = hc + ryH * 0.26; ell(g, nx, ny, 22, 15, 'rgba(255,90,90,.35)', 0); ell(g, nx, ny, 12, 9, '#ff7f7a', 3.5); ell(g, nx - 4, ny - 3, 3.5, 2.5, '#ffd8d2', 0); }
  // 31/12 longue « Mamie » : morve: true (petit au nez qui coule), puree: true (bébé barbouillé : nez, joue, menton)
  if (x.morve) { const nx = fx + turn * 14 - 9, ny = hc + 28, l = 25 + 7 * Math.sin(t * 2.4 + seed); shape(g, c => { c.moveTo(nx - 6, ny); c.quadraticCurveTo(nx - 11, ny + l, nx, ny + l + 7); c.quadraticCurveTo(nx + 11, ny + l, nx + 6, ny); c.closePath(); }, '#b4e05a', 4); ell(g, nx - 2, ny + l - 2, 2.6, 4, '#eeffc0', 0); }
  if (x.puree) { const nx = fx + turn * 14, P_ = (dx, dy, r, r2) => { ell(g, nx + dx, hc + dy, r, r2, '#ff9a2e', 4); ell(g, nx + dx - r * 0.3, hc + dy - r2 * 0.35, r * 0.3, r2 * 0.25, '#ffd08a', 0); }; P_(0, 34, 19, 13); P_(-52, 58, 13, 10); P_(46, 74, 10, 8); P_(14, 96, 15, 8); }
  if (x.moustache) moustacheFournie(g, x.moustache, fx + turn * 14, hc + 44);
  if (x.coiffe) coiffe(g, x.coiffe, { H, hc, rxH, ryH, turn: opts.turn ?? facing * 0.6, back: false });
  if (x.passoire) passoire(g, x.passoire, { H, hc, rxH, ryH, turn: opts.turn ?? facing * 0.6 });
  if (opts.extraHead) opts.extraHead(g, { H, hc });
  g.restore();
  // ---- bras devant (gestes)
  for (const a of armPts) if (a.front && armOn(a)) drawArm(a);
  if (sit && opts.tailleur && !BACK) {   // 31/12 assis par terre, en tailleur (sous la table, sur le carrelage)
    for (const s of [bs, -bs]) {
      const kx = cx + s * (rxH + 34 * S), ky = hip + 4 + 2 * Math.sin(t * 1.9 + s), fx_ = cx - s * 34 * S, fy = hip + 34;
      tube(g, [[cx + s * 40 * S, hip - 4], [(cx + s * 40 * S + kx) / 2, hip - 10], [kx, ky]], 70 * S, mul(legCol, 0.92)); tube(g, [[kx, ky + 6], [(kx + fx_) / 2, ky + 34], [fx_, fy]], 58 * S, legCol);
      shape(g, c => rrect(c, fx_ - 46 * S - (s < 0 ? 0 : 14), fy - 20, fx_ + 46 * S + (s < 0 ? 14 : 0), fy + 24, 18), shoe, LW, 10); }
  } else if (sit && opts.genoux && !BACK) {   // 31/12 adulte plié sur une chaise de maternelle : les genoux à la hauteur des oreilles, cuisses devant les bras (genoux = de combien le sol est plus haut que d'habitude, en px)
    for (const s of [-bs, bs]) {
      const kx = cx + s * (rxH + 62 * S) * (1 - 0.35 * ba) + bs * ba * 46, ky = hc + ryH * 0.50 + 3 * Math.sin(t * 1.9 + s), fx_ = cx + s * (rxH + 84 * S) * (1 - 0.4 * ba) + bs * ba * 70, fy = sole - 30 - opts.genoux, hx = cx + s * 44 * S, hy = hip + 2;
      tube(g, [[hx, hy], [(hx + kx) / 2 - s * 4, (hy + ky) / 2 + 12], [kx - s * 6, ky + 6]], 74 * S, mul(legCol, 0.86));
      tube(g, [[kx, ky], [(kx + fx_) / 2 + s * 10, (ky + fy) / 2], [fx_, fy]], 62 * S, legCol);
      const pl = mul(legCol, 0.6); stroke(g, [[kx - s * 26 * S, ky + 26], [kx - s * 6 * S, ky + 34], [kx + s * 14 * S, ky + 30]], 4, pl); stroke(g, [[kx - s * 20 * S, ky + 44], [kx - s * 4 * S, ky + 50]], 4, pl);   // plis du pantalon derrière le genou
      shape(g, c => rrect(c, fx_ - 44 * S, fy - 10, fx_ + 44 * S, fy + 32, 16), shoe, LW, 10); stroke(g, [[fx_ - 34 * S, fy + 20], [fx_ + 34 * S, fy + 20]], 4, mul(shoe, 0.6)); }
  }
  if (P.phone && armPts[1]) { const [px, py] = armPts[1].pts[2]; shape(g, c => rrect(c, px - 20, py - 66, px + 20, py + 4, 8), '#3a3f5a', 5);   // 12/12 Bryan : téléphone tenu = on voit le DOS (l'écran est tourné vers le perso)
    shape(g, c => rrect(c, px - 15, py - 60, px, py - 40, 5), '#23263a', 0); ell(g, px - 10, py - 55, 3.5, 3.5, '#7a86b8', 0); ell(g, px - 5, py - 46, 3.5, 3.5, '#7a86b8', 0); }
  g.restore();
  if (bend) for (const a of armPts) for (const q of a.pts) { const c = Math.cos(bs * bend), sn = Math.sin(bs * bend), dx = q[0] - cx, dy = q[1] - hip; q[0] = cx + dx * c - dy * sn; q[1] = hip + dx * sn + dy * c; }   // mains en coordonnées carte
  g.restore();
  if (opts.onArms) opts.onArms(armPts);
  if (opts.onHead) opts.onHead(H.cx, hc, ryH);   // 14/12 centre de la tête DESSINÉE (bulles : la queue vise la vraie tête)
}

/** Figurant aléatoire (élève de la classe…) : tenue tirée au sort d'après la graine. */
export function extraOutfit(seed) {
  const J = ['#e8503a', '#3a7ad8', '#f2b230', '#4aa86a', '#9a5ad8', '#e87aa8', '#2a3a5a', '#f4f4f4', '#e8823a', '#3ab0b8'];
  const HAIR = ['#2a1a12', '#5a3218', '#e8a030', '#c8501a', '#1a1a22', '#8a5a2a', '#f0d070'];
  const SK = ['#f6d2b4', '#ecc29a', '#d8a47a', '#a8704a', '#7a4e32', '#f9dcc4'];
  const r = (k) => rnd(seed, k);
  const girl = r(1) < 0.5;
  const o = { jacket: J[Math.floor(r(2) * J.length)], pants: ['#3b3f52', '#2a3a6a', '#4a4a4a', '#6a5a4a'][Math.floor(r(3) * 4)], hair: HAIR[Math.floor(r(4) * HAIR.length)],
    skin: SK[Math.floor(r(5) * SK.length)], hat: 'hair', boots: '#f4f4f8', build: 'adult' };
  const x = {};
  if (girl) { x.lashes = true; if (r(6) < 0.4) x.bun = true; else if (r(6) < 0.7) x.longHair = true; else x.pigtails = true; }
  else if (r(7) < 0.3) x.curls = true;
  if (r(8) < 0.18) x.glasses = true;
  { const st = ['hoodie', 'uniform', 'zip', 'puffer', 'shirt', 'sweater', 'cardigan', 'sweater'][Math.floor(r(11) * 8)];   // 12/12 tenues variées (TOI)
    if (st === 'cardigan') { x.cardigan = true; x.top = J[Math.floor(r(12) * J.length)]; } else if (st !== 'hoodie') x.topStyle = st;
    if (st === 'uniform') o.jacket = ['#24305a', '#2a2a3a', '#5a1e2e'][Math.floor(r(13) * 3)];
    if (st === 'zip') x.inner = ['#f4f4f4', '#2a2a3a', '#f2c12e'][Math.floor(r(13) * 3)];
    if (st === 'sweater' && r(14) < 0.4) x.stripe = J[Math.floor(r(15) * J.length)]; }
  { const hc = (((typeof window !== 'undefined' && window.SPEC && window.SPEC.roles) || {}).hero || {}).color;   // 13/12 un figurant ne doit jamais ressembler au héros (même sweat bleu)
    if (hc && !x.topStyle && !x.cardigan && o.jacket.toLowerCase() === '#3a7ad8') o.jacket = '#4aa86a'; if (hc && !x.topStyle && !x.cardigan && /^#2f5fe0$/i.test(o.jacket)) o.jacket = '#e8823a'; }
  x.lidBias = (girl ? -0.14 : 0) + (r(16) - 0.5) * 0.2; x.browArch = (r(17) - 0.5) * 10;   // 12/12 chaque visage a sa personnalité (pas tous le même regard)
  if (!girl && r(9) < 0.15) { o.hat = 'cap'; o.cap = J[Math.floor(r(10) * J.length)]; }
  return { o, x };
}

/** Hauteur (m) du centre de la tête pour le cadrage, selon l'âge et la position (mêmes repères que drawTOI). */
export function toiHeadY(kid, sit) {
  const sole = 975, legLen = sit ? 0 : (kid ? 200 : 290), hip = sit ? sole - 205 : sole - 40 - legLen;
  const shoulderY = hip - (kid ? 230 : 290), hc = shoulderY - (kid ? 112 : 116) * 0.92;
  return (975 - hc) * 0.00216;
}

// ------------------------------------------------------------------ vue subjective (09/12, demande de Bryan)
// Plan « pov » : on voit par les yeux du perso, ses deux mains-moufles et ses manches entrent par le bas de l'image,
// comme dans les longues TOI. Dessiné sur le calque 2D (overlay.js) par-dessus la 3D, en coordonnées écran.
// opts : { jacket, skin, pose, t } ; pose = idle | talk | shock | scared | phone | point | write | angry | wave | think
export function drawPovHands(g, W, H, { jacket = '#3f6fb5', skin = '#f2caa8', pose = 'idle', t = 0 } = {}) {
  const s = H / 1080, lw = 9 * s;
  const sh = (b, fill, w = lw) => { g.beginPath(); b(g); if (fill) { g.fillStyle = fill; g.fill(); } g.lineWidth = w; g.strokeStyle = INK; g.lineJoin = 'round'; g.lineCap = 'round'; g.stroke(); };
  const bob = Math.sin(t * 2.1) * 10 * s, sway = Math.sin(t * 1.3) * 8 * s;
  const P = {   // position des poignets [x, y] en fraction d'écran (gauche, droite), angle de la main
    idle:   [[0.25, 0.93, -0.3], [0.75, 0.93, 0.3]],
    talk:   [[0.3 + 0.03 * Math.sin(t * 5), 0.84 + 0.03 * Math.sin(t * 6), -0.5], [0.7 - 0.04 * Math.sin(t * 4.3 + 1), 0.8 + 0.04 * Math.sin(t * 5.5 + 2), 0.6]],
    shock:  [[0.24, 0.62, -0.15], [0.76, 0.62, 0.15]],
    scared: [[0.27 + 0.006 * Math.sin(t * 40), 0.8, -0.2], [0.73 + 0.006 * Math.sin(t * 43), 0.8, 0.2]],
    phone:  [[0.2, 1.02, -0.3], [0.56, 0.86, 0.05]],
    point:  [[0.2, 1.0, -0.3], [0.64, 0.78, 0.35]],
    write:  [[0.3, 0.95, -1.1], [0.62 + 0.02 * Math.sin(t * 9), 0.9 + 0.01 * Math.sin(t * 13), 0.2]],
    angry:  [[0.3, 0.8, -0.2], [0.7, 0.8, 0.2]],
    wave:   [[0.2, 1.0, -0.3], [0.7, 0.66, 0.3 + 0.35 * Math.sin(t * 9)]],
    think:  [[0.2, 1.0, -0.3], [0.52, 0.9, 0.0]],
  }[pose] || null;
  const hands = P || [[0.27, 0.95, -0.25], [0.73, 0.95, 0.25]];
  const fist = pose === 'angry';
  hands.forEach(([fx, fy, ang], i) => {
    const side = i ? 1 : -1;
    if (pose === 'point' && i) ang = -0.75;   // index vers la personne en face (en diagonale, pouce sorti : jamais un doigt d'honneur)
    const wx = fx * W + sway * (i ? 1 : -1), wy = fy * H + bob * (i ? 1 : 0.7);
    const ex = (i ? 0.97 : 0.03) * W, ey = H + 230 * s;   // coude hors champ, en bas sur le côté
    const mx = (wx + ex) / 2 + side * 30 * s, my = (wy + ey) / 2 + 20 * s;
    const SW = 230 * s;   // largeur de manche
    g.lineCap = 'round';
    for (const [w, col] of [[SW + lw * 2, INK], [SW, jacket]]) { g.beginPath(); g.moveTo(ex, ey); g.quadraticCurveTo(mx, my, wx, wy + 70 * s); g.lineWidth = w; g.strokeStyle = col; g.stroke(); }
    // ombre cel le long de la manche (côté extérieur)
    g.beginPath(); g.moveTo(ex + side * 62 * s, ey); g.quadraticCurveTo(mx + side * 64 * s, my, wx + side * 60 * s, wy + 80 * s); g.lineWidth = 60 * s; g.strokeStyle = mul(jacket, 0.8); g.stroke();
    g.save(); g.translate(wx, wy + 62 * s); g.rotate(ang * 0.7);
    sh(c => c.ellipse(0, 0, 124 * s, 44 * s, 0, 0, Math.PI * 2), mul(jacket, 0.88));   // revers de la manche
    g.restore();
    // main-moufle (grosse, comme les persos) : paume + pouce côté intérieur
    g.save(); g.translate(wx, wy); g.rotate(ang);
    const hc = skin, hs = mul(skin, 0.84);
    const R1 = 118 * s, R2 = fist ? 104 * s : 134 * s;
    const palm = (c) => c.ellipse(0, -R2 * 0.62, R1, R2, 0, 0, Math.PI * 2);
    const thumb = (c) => c.ellipse(-side * R1 * 0.92, -R2 * 0.5, 40 * s, 68 * s, -side * 0.6, 0, Math.PI * 2);
    const shade = () => { g.save(); g.beginPath(); palm(g); g.clip(); g.beginPath(); g.ellipse(side * 46 * s, -R2 * 0.4, R1, R2 * 1.2, 0, 0, Math.PI * 2); g.fillStyle = hs; g.fill(); g.restore(); };
    if (pose === 'point' && i) {
      g.scale(1.35, 1.35);
      const fistP = (c) => c.ellipse(0, -60 * s, 80 * s, 72 * s, 0, 0, Math.PI * 2);
      sh(c => c.ellipse(-4 * s, -168 * s, 28 * s, 74 * s, 0, 0, Math.PI * 2), hc);   // index tendu
      sh(c => c.ellipse(-side * 84 * s, -92 * s, 26 * s, 46 * s, -side * 1.1, 0, Math.PI * 2), hc);   // pouce levé sur le côté
      sh(fistP, hc); g.save(); g.beginPath(); fistP(g); g.clip(); g.beginPath(); g.ellipse(side * 40 * s, -40 * s, 80 * s, 90 * s, 0, 0, Math.PI * 2); g.fillStyle = hs; g.fill(); g.restore(); sh(fistP, null);
      for (let k = 0; k < 2; k++) { g.beginPath(); g.moveTo(8 * s + k * 30 * s, -128 * s); g.quadraticCurveTo(16 * s + k * 30 * s, -112 * s, 10 * s + k * 30 * s, -98 * s); g.lineWidth = 6 * s; g.strokeStyle = INK; g.stroke(); }
    } else {
      sh(thumb, hc);
      sh(palm, hc, 0); shade(); sh(palm, null);
      if (!fist) for (const k of [-1, 1]) { g.beginPath(); g.moveTo(k * 26 * s, -R2 * 1.55); g.quadraticCurveTo(k * 30 * s, -R2 * 1.4, k * 24 * s, -R2 * 1.22); g.lineWidth = 6 * s; g.strokeStyle = INK; g.stroke(); }   // doigts suggérés
      if (fist) for (let k = 0; k < 3; k++) { g.beginPath(); g.moveTo(-40 * s + k * 34 * s, -R2 * 1.25); g.lineTo(-36 * s + k * 34 * s, -R2 * 0.95); g.lineWidth = 6 * s; g.strokeStyle = INK; g.stroke(); }
    }
    g.restore();
    // objets tenus
    if (i === 1 && pose === 'phone') {
      g.save(); g.translate(wx - 20 * s, wy - 150 * s); g.rotate(-0.06);
      sh(c => rrect(c, -78 * s, -150 * s, 78 * s, 150 * s, 22 * s), '#24243a');
      const gr = g.createLinearGradient(0, -130 * s, 0, 130 * s); gr.addColorStop(0, '#8fd0ff'); gr.addColorStop(1, '#4a7ae8');
      g.fillStyle = gr; g.beginPath(); rrect(g, -64 * s, -132 * s, 64 * s, 128 * s, 12 * s); g.fill();
      g.fillStyle = 'rgba(255,255,255,0.85)'; for (let k = 0; k < 4; k++) { g.beginPath(); rrect(g, -50 * s, -110 * s + k * 52 * s, (k % 2 ? 10 : 40) * s, -80 * s + k * 52 * s, 10 * s); g.fill(); }
      g.restore();
      // pouce par-dessus l'écran
      sh(c => c.ellipse(wx - 84 * s, wy - 96 * s, 30 * s, 50 * s, 0.5, 0, Math.PI * 2), skin);
    }
    if (i === 1 && pose === 'write') {
      g.save(); g.translate(wx - 10 * s, wy - 60 * s); g.rotate(-0.6);
      sh(c => rrect(c, -12 * s, -150 * s, 12 * s, 40 * s, 6 * s), '#f2c230');
      sh(c => { c.moveTo(-12 * s, 40 * s); c.lineTo(12 * s, 40 * s); c.lineTo(0, 76 * s); c.closePath(); }, '#f2dcb0', 5 * s);
      g.restore();
    }
  });
}

// 13/12 Bryan : de vrais nageurs (crawl), pas des gens debout dans l'eau.
// Dessin dédié : tête basse avec bonnet + lunettes, dos qui affleure, bras qui sortent de l'eau l'un après l'autre
// (coude haut, la main replonge devant la tête), battements de jambes qui moussent derrière.
// o.side ∈ [-1,1] = part du déplacement qui va vers la droite de l'écran, o.front ∈ [-1,1] = part qui vient vers la caméra.
export function drawSwimmer(g, { t = 0, seed = 1, side = 1, front = 0, wl = 520, cap = '#2a6ad8', white = true } = {}) {
  const a = Math.min(1, Math.abs(side)), dir = side >= 0 ? 1 : -1, face = front > -0.15;
  const L = 205, ph = t * 4.2 + seed, skin = white ? WHITE_HEAD : '#f2caa8';
  const breathe = Math.max(0, Math.sin(ph)) ** 3;                    // la tête tourne pour respirer une fois par cycle
  const lerp = (p, q) => [p[0] + (q[0] - p[0]) * a, p[1] + (q[1] - p[1]) * a];
  // dos qui affleure
  shape(g, c => c.ellipse(300 - dir * 60 * a, wl + 4, 80 + 70 * a, 26, 0, Math.PI, Math.PI * 2), skin, 7);
  // bras : en récupération quand sin > 0 (hors de l'eau), sinon sous l'eau (non dessiné)
  const arms = [0, 1].map(i => {
    const p = ph + i * Math.PI, s = Math.sin(p); if (s <= 0) return null;
    const th = ((p % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);          // 0..π pendant la récupération
    const sd = i === 0 ? -1 : 1;
    const Sside = [300 + dir * 30, wl - 4], Sfront = [300 + sd * 105, wl - 6];
    const hSide = [Sside[0] - dir * L * Math.cos(th), wl - L * 0.85 * Math.sin(th)];
    const hFront = [Sfront[0] + sd * (60 + 70 * Math.sin(th)) - sd * 150 * (th / Math.PI), wl - L * 0.95 * Math.sin(th)];
    const S = lerp(Sfront, Sside), H = lerp(hFront, hSide);
    const M = [(S[0] + H[0]) / 2, (S[1] + H[1]) / 2], up = 0.32 * L * Math.sin(th);
    const E = [M[0] - dir * a * 0.15 * L * Math.cos(th) + sd * (1 - a) * 40, M[1] - up];   // coude haut
    return { S, E, H, sd, th };
  });
  const drawArm = (A) => { if (!A) return; tube(g, [A.S, A.E, A.H], 34, skin); glove(g, A.H[0], A.H[1], A.E, A.sd, 0.95, skin, false); };
  // tête (bonnet + lunettes), basse sur l'eau, qui roule pour respirer
  const hx = 300 + dir * 95 * a, hy = wl - 52 - breathe * 14, rx = 104, ry = 98, rot = dir * a * (0.18 + breathe * 0.35);
  const behind = arms.filter(A => A && (a > 0.5 ? (A.sd === -dir) : !face)), before = arms.filter(A => A && !behind.includes(A));
  behind.forEach(drawArm);
  g.save(); g.translate(hx, hy); g.rotate(rot);
  ell(g, 0, 0, rx, ry, skin);
  // bonnet : moitié haute de la tête
  g.save(); g.beginPath(); g.ellipse(0, 0, rx, ry, 0, 0, Math.PI * 2); g.clip();
  g.fillStyle = cap; g.fillRect(-rx - 10, -ry - 10, 2 * rx + 20, ry * (face || a > 0.4 ? 0.78 : 1.6));
  g.restore(); ell(g, 0, 0, rx, ry, null);
  stroke(g, [[-rx * 0.96, -ry * 0.1], [rx * 0.96, -ry * 0.1]], 5, mul(cap, 0.7));
  if (face || a > 0.4) {   // lunettes (une seule de profil) + bouche ouverte quand il respire
    const lens = (x) => { ell(g, x, 6, 24, 19, '#1b2f55', 6); ell(g, x - 7, 0, 6, 5, 'rgba(255,255,255,0.8)', 0); };
    stroke(g, [[-rx, 4], [rx, 4]], 7, INK);
    if (a > 0.6) lens(dir * rx * 0.55); else { lens(-34); lens(34); }
    if (breathe > 0.25) ell(g, dir * a * 40, 52, 14 + 6 * breathe, 12 + 10 * breathe, '#7a2a3a', 5);
  }
  g.restore();
  before.forEach(drawArm);
  // mousse : battements derrière, gerbe à l'entrée de la main, vague d'étrave devant la tête
  g.save(); g.fillStyle = 'rgba(255,255,255,0.92)';
  const foam = (x, y, r) => { g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill(); };
  for (let k = 0; k < 7; k++) { const kk = Math.sin(t * 11 + k * 1.9 + seed) * 0.5 + 0.5; foam(300 - dir * (190 + k * 22) * a + (1 - a) * (k - 3) * 26, wl - 6 - kk * 26, 10 + kk * 12); }
  for (const A of arms) if (A && A.th > 2.4) for (let k = 0; k < 4; k++) foam(A.H[0] + (k - 1.5) * 16, wl - 8 - k % 2 * 14, 9 + (A.th - 2.4) * 14);
  for (let k = 0; k < 4; k++) foam(hx + dir * a * (rx + 8) + (1 - a) * (k - 1.5) * 50, wl - 4 - (k % 2) * 8, 9);
  g.restore();
}
