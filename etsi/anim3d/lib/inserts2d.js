// Inserts dessinés plein écran (11/12, calibrage TOI) : gros plans de mains et d'objets que la 3D rend mal
// (fermeture éclair, petite pièce…). Même trait que les persos (encre indigo, gants blancs à 4 doigts).
// Utilisation : un plan { "framing": "insert", "insert2d": "zip_coin", "insert_color": "#5b3fc4", "sleeve": "#2f5fe0" }.
import { glove } from './toi2d.js';
import { drawFlag } from './overlay.js';

const INK = '#2b1f5c';
const sm = (k) => { k = Math.max(0, Math.min(1, k)); return k * k * (3 - 2 * k); };
const lerp = (a, b, k) => a + (b - a) * k;
function mix(c1, c2, k) {
  const p = (c) => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)), a = p(c1), b = p(c2);
  return '#' + a.map((v, i) => Math.round(v + (b[i] - v) * k).toString(16).padStart(2, '0')).join('');
}
function rr(g, x0, y0, x1, y1, r) { g.beginPath(); g.moveTo(x0 + r, y0); g.arcTo(x1, y0, x1, y1, r); g.arcTo(x1, y1, x0, y1, r); g.arcTo(x0, y1, x0, y0, r); g.arcTo(x0, y0, x1, y0, r); g.closePath(); }
function fillInk(g, fill, lw) { g.fillStyle = fill; g.fill(); if (lw) { g.lineWidth = lw; g.strokeStyle = INK; g.lineJoin = 'round'; g.stroke(); } }

/** Table en bois floutée (fond des inserts). */
function deskBg(g, W, H, u) {
  const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#b98c58'); gr.addColorStop(1, '#a5784a'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
  g.save(); g.filter = `blur(${6 * u}px)`; g.globalAlpha = 0.35;
  for (let i = 0; i < 26; i++) { const y = (i / 26) * H + Math.sin(i * 7.1) * 20 * u; g.strokeStyle = i % 3 ? '#8a5e34' : '#d6aa72'; g.lineWidth = (3 + (i % 4) * 2) * u;
    g.beginPath(); g.moveTo(-50, y); for (let x = 0; x <= W + 50; x += 80 * u) g.lineTo(x, y + Math.sin(x / (210 * u) + i) * 14 * u); g.stroke(); }
  g.restore();
  // coin d'un cahier et d'un stylo hors de la zone nette
  g.save(); g.filter = `blur(${5 * u}px)`; rr(g, W * 0.74, H * 0.64, W * 1.05, H * 1.1, 10 * u); fillInk(g, '#f4f2ea'); g.fillStyle = '#3a7ad8'; g.fillRect(W * 0.74, H * 0.64, W * 0.31, 26 * u); g.restore();
}

function coin(g, x, y, r) {
  g.beginPath(); g.arc(x, y, r, 0, 7); fillInk(g, '#e8b84a', r * 0.16);
  g.beginPath(); g.arc(x, y, r * 0.66, 0, 7); g.fillStyle = '#d8dce6'; g.fill();
  g.fillStyle = '#2a2a3a'; g.font = `900 ${r * 0.8}px sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('1', x, y + r * 0.04);
}

/** Bras (manche) + gant, à l'échelle de l'insert. */
function arm(g, u, wrist, elbow, sleeve, held, fist) {
  g.save(); g.lineCap = 'round'; g.lineJoin = 'round';
  g.beginPath(); g.moveTo(...elbow); g.lineTo(...wrist); g.lineWidth = 150 * u + 18 * u; g.strokeStyle = INK; g.stroke();
  g.lineWidth = 150 * u; g.strokeStyle = sleeve; g.stroke();
  // revers de manche
  const a = Math.atan2(wrist[1] - elbow[1], wrist[0] - elbow[0]); g.translate(...wrist); g.rotate(a);
  g.beginPath(); g.ellipse(-10 * u, 0, 26 * u, 80 * u, 0, 0, 7); fillInk(g, mix(sleeve, '#000000', 0.18), 9 * u); g.restore();
  g.save(); g.translate(...wrist); g.scale(u * 2.6, u * 2.6);
  const e = [(elbow[0] - wrist[0]) / (u * 2.6), (elbow[1] - wrist[1]) / (u * 2.6)];
  glove(g, 0, 0, e, 1, 1, '#ffffff', fist, held); g.restore();
}

/** Trousse violette : la main ouvre la fermeture éclair puis sort une pièce. k = avancement 0..1. */
function zipCoin(g, W, H, k, t, o) {
  const u = H / 1080, col = o.color || '#5b3fc4', sleeve = o.sleeve || '#2f5fe0';
  const b3 = !!o.bg3d;   // 12/12 Bryan : décor et trousse en VRAIE 3D (comme TOI) : on ne dessine que la fermeture, l'ouverture et la main
  const z = b3 ? 1 : 1 + 0.04 * k; g.save(); g.translate(W / 2, H / 2); g.scale(z, z); g.translate(-W / 2, -H / 2);
  if (!b3) deskBg(g, W, H, u);
  const X0 = W * 0.12, X1 = W * 0.86, Y0 = H * 0.2, Y1 = H * 0.86;
  if (!b3) {
  // ombre portée
  g.save(); g.filter = `blur(${22 * u}px)`; rr(g, X0 + 20 * u, Y0 + 60 * u, X1 + 30 * u, Y1 + 50 * u, 230 * u); g.fillStyle = 'rgba(40,20,10,0.45)'; g.fill(); g.restore();
  // corps de la trousse
  rr(g, X0, Y0, X1, Y1, 230 * u); const gr = g.createLinearGradient(0, Y0, 0, Y1); gr.addColorStop(0, mix(col, '#ffffff', 0.12)); gr.addColorStop(1, mix(col, '#000000', 0.28)); fillInk(g, gr, 10 * u);
  g.save(); rr(g, X0, Y0, X1, Y1, 230 * u); g.clip(); g.fillStyle = 'rgba(255,255,255,0.13)'; g.fillRect(X0, Y0 + 20 * u, X1 - X0, 70 * u); g.restore();
  // couture
  g.save(); g.setLineDash([22 * u, 16 * u]); g.lineWidth = 5 * u; g.strokeStyle = mix(col, '#ffffff', 0.35); rr(g, X0 + 40 * u, Y0 + 40 * u, X1 - 40 * u, Y1 - 40 * u, 190 * u); g.stroke(); g.restore();
  }
  // fermeture éclair sur toute la longueur
  const zy = H * 0.47, zx0 = W * 0.2, zx1 = W * 0.78;
  const kz = sm(k / 0.42), sx = lerp(zx0 + 40 * u, zx1 - 50 * u, kz);
  const gap = Math.min(1, (sx - zx0) / (W * 0.25)) * 64 * u;
  // ouverture : intérieur sombre + pièces
  if (sx > zx0 + 50 * u) {
    g.save(); g.beginPath(); g.moveTo(zx0, zy); g.quadraticCurveTo((zx0 + sx) / 2, zy - gap * 1.1, sx, zy); g.quadraticCurveTo((zx0 + sx) / 2, zy + gap * 1.5, zx0, zy); g.closePath();
    fillInk(g, '#170f2e', 8 * u); g.clip();
    const cx = (zx0 + sx) / 2; for (const [dx, dy, r] of [[-0.12, 0.5, 46], [0.02, 0.8, 50], [0.16, 0.55, 44]]) if (!(k > 0.56 && dx === 0.02)) coin(g, cx + dx * W, zy + dy * gap, r * u);
    g.restore();
  }
  // rails (dents) de chaque côté de l'ouverture, puis fermés après le curseur
  for (let x = zx0; x < zx1; x += 15 * u) {
    const open = x < sx, off = open ? Math.sin(((x - zx0) / Math.max(1, sx - zx0)) * Math.PI) * gap : 0;
    g.fillStyle = '#d9dbe4'; g.strokeStyle = INK; g.lineWidth = 2.5 * u;
    for (const sd of open ? [-1, 1] : [0]) { const yy = zy + sd * (off * (sd < 0 ? 1.0 : 1.35)) - 7 * u; g.beginPath(); g.rect(x, yy, 10 * u, 14 * u); g.fill(); g.stroke(); }
  }
  // ruban de la fermeture côté fermé
  g.fillStyle = '#2a2440'; g.fillRect(sx, zy - 13 * u, zx1 - sx, 4 * u); g.fillRect(sx, zy + 9 * u, zx1 - sx, 4 * u);
  // curseur + tirette
  g.save(); g.translate(sx, zy); rr(g, -34 * u, -24 * u, 34 * u, 24 * u, 10 * u); fillInk(g, '#c8ccd8', 6 * u);
  const sw = Math.sin(t * 9) * 0.15 * (1 - kz); g.rotate(sw); rr(g, -14 * u, 14 * u, 14 * u, 96 * u, 12 * u); fillInk(g, '#b8bccb', 6 * u);
  g.beginPath(); g.ellipse(0, 72 * u, 6 * u, 12 * u, 0, 0, 7); g.fillStyle = INK; g.fill(); g.restore();
  // main : tire le curseur (0..0.42), plonge dans la poche (0.42..0.62), ressort la pièce (0.62..1)
  let wrist, held = null, fist = false;
  if (k < 0.42) { wrist = [sx + 40 * u, zy + 130 * u]; fist = true; }
  else if (k < 0.56) { const q = sm((k - 0.42) / 0.14), cx = (zx0 + sx) / 2 + 0.02 * W; wrist = [lerp(sx + 40 * u, cx + 30 * u, q), lerp(zy + 130 * u, zy + 20 * u, q)]; }   // doigts ouverts qui plongent vers la pièce
  else if (k < 0.66) { const cx = (zx0 + sx) / 2 + 0.02 * W; wrist = [cx + 30 * u, zy + 20 * u - sm((k - 0.56) / 0.1) * 12 * u]; held = 'coin'; fist = k > 0.6; }   // 12/12 les doigts se referment SUR la pièce (pas d'apparition)
  else { const q = sm((k - 0.66) / 0.34), cx = (zx0 + sx) / 2 + 0.02 * W; wrist = [lerp(cx + 30 * u, cx + 140 * u, q), lerp(zy + 8 * u, zy - 260 * u, q)]; held = 'coin'; fist = true; }
  const elbow = [W * 1.08, H * 1.25];
  arm(g, u, wrist, elbow, sleeve, held, fist);
  g.restore();
  // vignette
  if (!b3) { const vg = g.createRadialGradient(W / 2, H / 2, H * 0.4, W / 2, H / 2, H); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.35)'); g.fillStyle = vg; g.fillRect(0, 0, W, H); }
}

/** Vue subjective (TOI 2:22) : ta main pose la pièce sur le bureau de la prof et la pousse vers elle ; sa main attend à gauche. */
function coinDesk(g, W, H, k, t, o) {
  const u = H / 1080, sleeve = o.sleeve || '#2f5fe0', other = o.other_sleeve || '#16757a';
  const b3 = !!o.bg3d;
  const z = b3 ? 1 : 1 + 0.035 * k; g.save(); g.translate(W / 2, H / 2); g.scale(z, z); g.translate(-W / 2, -H / 2);
  if (!b3) deskBg(g, W, H, u);
  if (!b3) {
  // pile de cahiers (rouge sur bleu) + pot à crayons, au fond du bureau
  g.save(); g.filter = `blur(${2 * u}px)`;
  rr(g, W * 0.42, H * 0.12, W * 0.68, H * 0.3, 12 * u); fillInk(g, '#2c4f9a', 6 * u);
  rr(g, W * 0.44, H * 0.07, W * 0.66, H * 0.22, 12 * u); fillInk(g, '#c8402e', 6 * u);
  rr(g, W * 0.76, H * 0.0, W * 0.86, H * 0.16, 10 * u); fillInk(g, '#d8dce6', 6 * u);
  for (const [i, c] of ['#e8603a', '#3a8ae8', '#f2c230'].entries()) { g.fillStyle = c; g.fillRect(W * (0.785 + i * 0.022), -H * 0.06, 12 * u, H * 0.1); }
  g.restore(); }
  // main de la prof (manche verte + badge au poignet), posée sur le bureau à gauche
  const pw = [W * 0.19 + Math.sin(t * 2) * 4 * u, H * 0.5 - sm((k - 0.7) / 0.3) * 30 * u];
  arm(g, u * 0.9, pw, [-W * 0.08, H * 0.12], other, null, false);
  g.save(); g.translate(pw[0] - 130 * u, pw[1] - 105 * u); g.rotate(-0.5); g.scale(1.5, 1.5); rr(g, -62 * u, -26 * u, 62 * u, 26 * u, 22 * u); fillInk(g, '#2a2f4e', 5 * u);
  g.fillStyle = '#fff'; g.font = `800 ${30 * u}px DejaVu Sans, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(o.badge || '1 209', 0, 2 * u); g.restore();
  // ta main : arrive avec la pièce (0..0.45), la pose, puis la pousse vers la prof (0.45..1)
  const q1 = sm(k / 0.45), q2 = sm((k - 0.45) / 0.55);
  const cx = lerp(W * 0.62, W * 0.46, q2), cy = lerp(H * 0.64, H * 0.58, q2);
  const elbow = [W * 1.15, H * 1.3], wrist = k < 0.45 ? [lerp(W * 0.95, W * 0.7, q1), lerp(H * 1.0, H * 0.72, q1)] : [cx + 160 * u, cy + 120 * u];
  arm(g, u, wrist, elbow, sleeve, k < 0.45 ? 'coin' : null, false);
  if (k >= 0.45) {   // pièce posée à plat sous le bout des doigts, poussée vers la prof
    const dx = wrist[0] - elbow[0], dy = wrist[1] - elbow[1], L = Math.hypot(dx, dy), px = wrist[0] + dx / L * 165 * u, py = wrist[1] + dy / L * 165 * u;
    g.save(); g.filter = `blur(${8 * u}px)`; g.translate(px + 10 * u, py + 16 * u); g.scale(1, 0.5); g.beginPath(); g.arc(0, 0, 74 * u, 0, 7); g.fillStyle = 'rgba(40,20,10,0.35)'; g.fill(); g.restore();
    g.save(); g.translate(px, py); g.scale(1, 0.62); coin(g, 0, 0, 72 * u); g.restore(); }
  g.restore();
  if (!b3) { const vg = g.createRadialGradient(W / 2, H / 2, H * 0.4, W / 2, H / 2, H); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.35)'); g.fillStyle = vg; g.fillRect(0, 0, W, H); }
}

// ------------------------------------------------------------------ 13/12 écrans plein cadre (relevé TOI « toutes les langues »)
// TOI montre souvent l'écran lui-même en plein cadre (conversation, jeu en ligne, direct) au lieu d'un perso qui regarde son téléphone.
function wrapLines(g, text, maxW) {
  const out = []; let cur = '';
  for (const w of String(text).split(' ')) { const tryL = cur ? cur + ' ' + w : w; if (g.measureText(tryL).width > maxW && cur) { out.push(cur); cur = w; } else cur = tryL; }
  if (cur) out.push(cur); return out;
}
function bokehBg(g, W, H, u, base) {
  const gr = g.createLinearGradient(0, 0, W, H); gr.addColorStop(0, mix(base, '#ffffff', 0.15)); gr.addColorStop(1, mix(base, '#000000', 0.35)); g.fillStyle = gr; g.fillRect(0, 0, W, H);
  g.save(); g.filter = `blur(${18 * u}px)`;
  for (let i = 0; i < 14; i++) { g.globalAlpha = 0.18 + (i % 3) * 0.06; g.beginPath(); g.arc((Math.sin(i * 3.7) * 0.5 + 0.5) * W, (Math.cos(i * 2.3) * 0.5 + 0.5) * H, (60 + (i % 4) * 40) * u, 0, 7);
    g.fillStyle = ['#ffd98a', '#ffffff', '#ffb070'][i % 3]; g.fill(); }
  g.restore();
}

/** Conversation sur téléphone, tenu par un gant : les messages arrivent un par un (« … » avant chaque réponse de l'autre).
 *  opts : name (contact), msgs [{me, text}] (ou "texte" = l'autre / ">texte" = moi), color (fond flou), sleeve, avatar (couleur). */
function phoneChat(g, W, H, k, t, o) {
  const u = H / 1080, sleeve = o.sleeve || '#2f5fe0';
  const msgs = (o.msgs || [{ me: false, text: 'T\'es où ???' }, { me: true, text: 'J\'arrive' }]).map(m => typeof m === 'string' ? (m[0] === '>' ? { me: true, text: m.slice(1).trim() } : { me: false, text: m }) : m);
  if (!o.bg3d) bokehBg(g, W, H, u, o.color || '#6a4a8a');
  // léger mouvement de main + rapprochement (la caméra ne reste jamais figée)
  const z = 1 + 0.05 * k, sw = Math.sin(t * 1.7) * 6 * u, sh = Math.cos(t * 1.3) * 4 * u;
  g.save(); g.translate(W / 2 + sw, H / 2 + sh); g.scale(z, z); g.rotate(-0.04 + 0.02 * Math.sin(t * 0.9)); g.translate(-W / 2, -H / 2);
  const PW = H * 0.8, PH = H * 1.3, X0 = W / 2 - PW / 2, Y0 = H * 0.04, X1 = X0 + PW, Y1 = Y0 + PH;
  g.save(); g.filter = `blur(${26 * u}px)`; rr(g, X0 + 30 * u, Y0 + 40 * u, X1 + 30 * u, Y1 + 40 * u, 70 * u); g.fillStyle = 'rgba(0,0,0,0.45)'; g.fill(); g.restore();
  arm(g, u * 1.15, [X1 + 30 * u, H * 0.78], [W * 1.02, H * 1.5], sleeve, null, false);   // main DERRIÈRE le téléphone : les doigts dépassent du bord
  rr(g, X0, Y0, X1, Y1, 70 * u); fillInk(g, '#1d1f2c', 10 * u);
  const sx0 = X0 + 22 * u, sy0 = Y0 + 22 * u, sx1 = X1 - 22 * u, sy1 = Y1 - 22 * u;
  g.save(); rr(g, sx0, sy0, sx1, sy1, 52 * u); g.clip();
  g.fillStyle = '#f3f1fa'; g.fillRect(sx0, sy0, sx1 - sx0, sy1 - sy0);
  // en-tête : avatar + nom
  g.fillStyle = '#ffffff'; g.fillRect(sx0, sy0, sx1 - sx0, 150 * u); g.fillStyle = '#dcd8ea'; g.fillRect(sx0, sy0 + 150 * u, sx1 - sx0, 3 * u);
  g.beginPath(); g.arc(sx0 + 90 * u, sy0 + 92 * u, 38 * u, 0, 7); fillInk(g, o.avatar || '#f0a040', 5 * u);
  g.fillStyle = INK; g.font = `800 ${54 * u}px DejaVu Sans, sans-serif`; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(o.name || 'Maman', sx0 + 148 * u, sy0 + 76 * u);
  g.fillStyle = '#3fae5a'; g.font = `600 ${30 * u}px DejaVu Sans, sans-serif`; g.fillText('en ligne', sx0 + 148 * u, sy0 + 116 * u);
  // messages : chacun a sa fenêtre d'apparition, l'autre « écrit… » juste avant
  const n = msgs.length, slot = 0.9 / n; g.font = `700 ${50 * u}px DejaVu Sans, sans-serif`;
  const items = []; let y = sy0 + 200 * u;
  msgs.forEach((m, i) => {
    const a0 = 0.04 + i * slot, typing = !m.me ? 0.4 * slot : 0, appear = sm((k - a0 - typing) / 0.08);
    const lines = wrapLines(g, m.text, (sx1 - sx0) * 0.7), bh = (lines.length * 62 + 40) * u, bw = Math.max(...lines.map(l => g.measureText(l).width)) + 56 * u;
    if (k > a0 && k < a0 + typing) items.push({ typing: true, y, m });
    if (appear > 0) items.push({ m, y, lines, bh, bw, appear });
    if (appear > 0 || k > a0) y += (appear > 0 ? bh : 70 * u) + 22 * u;
  });
  const over = Math.max(0, y - (sy1 - 40 * u));   // la conversation remonte quand l'écran est plein
  for (const it of items) {
    const yy = it.y - over;
    if (it.typing) { rr(g, sx0 + 30 * u, yy, sx0 + 160 * u, yy + 64 * u, 32 * u); fillInk(g, '#ffffff', 0);
      for (let d = 0; d < 3; d++) { g.beginPath(); g.arc(sx0 + 66 * u + d * 30 * u, yy + 32 * u - Math.max(0, Math.sin(t * 9 - d)) * 8 * u, 9 * u, 0, 7); g.fillStyle = '#9a96b0'; g.fill(); } continue; }
    const { m, lines, bh, bw, appear } = it, x0 = m.me ? sx1 - 30 * u - bw : sx0 + 30 * u;
    g.save(); g.globalAlpha = appear; g.translate(x0 + (m.me ? bw : 0), yy + bh); g.scale(0.7 + 0.3 * appear, 0.7 + 0.3 * appear); g.translate(-(x0 + (m.me ? bw : 0)), -(yy + bh));
    rr(g, x0, yy, x0 + bw, yy + bh, 30 * u); fillInk(g, m.me ? '#3a7ad8' : '#ffffff', 0);
    g.fillStyle = m.me ? '#ffffff' : '#222033'; g.textAlign = 'left'; g.textBaseline = 'top';
    lines.forEach((l, j) => g.fillText(l, x0 + 28 * u, yy + 20 * u + j * 62 * u)); g.restore();
  }
  g.restore();
  g.restore();
}

/** Interface de DIRECT par-dessus le plan 3D (bg3d) : « EN DIRECT », spectateurs qui montent, commentaires qui défilent, cœurs.
 *  opts : viewers [de, à], comments ["pseudo: texte", ...], title. */
function liveUI(g, W, H, k, t, o) {
  const u = H / 1080, [v0, v1] = o.viewers || [120, 25000], comments = o.comments || ['lucas_08: c\'est vrai ??', 'mimi: TROP FORT', 'kev: refais-le', 'sarah: je partage'];
  if (!o.bg3d) bokehBg(g, W, H, u, o.color || '#3a3a5a');
  // bandeau haut
  rr(g, 40 * u, 36 * u, 250 * u, 96 * u, 14 * u); fillInk(g, '#e8303a', 0);
  g.fillStyle = '#fff'; g.font = `900 ${32 * u}px DejaVu Sans, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('● EN DIRECT', 145 * u, 67 * u);
  const v = Math.round(v0 + (v1 - v0) * sm(k * 1.1)), vs = v.toLocaleString('fr-FR').replace(/ | /g, ' ');
  rr(g, 266 * u, 36 * u, 266 * u + (70 + vs.length * 22) * u, 96 * u, 14 * u); g.fillStyle = 'rgba(0,0,0,0.55)'; g.fill();
  g.fillStyle = '#fff'; g.textAlign = 'left'; g.fillText('👁 ' + vs, 284 * u, 67 * u);
  if (o.title) { g.font = `800 ${30 * u}px DejaVu Sans, sans-serif`; g.fillStyle = '#fff'; g.strokeStyle = 'rgba(0,0,0,0.7)'; g.lineWidth = 6 * u; g.strokeText(o.title, 44 * u, 140 * u); g.fillText(o.title, 44 * u, 140 * u); }
  // commentaires qui montent en bas à gauche (4 visibles)
  const s0 = Math.min(o.shown0 || 0, comments.length - 1), per = 0.9 / Math.max(1, comments.length - s0), shownN = Math.min(comments.length, s0 + Math.floor(k / per) + 1);
  g.font = `700 ${38 * u}px DejaVu Sans, sans-serif`; g.textBaseline = 'middle';
  for (let i = Math.max(0, shownN - 4); i < shownN; i++) {
    const row = shownN - 1 - i, a = i < s0 ? 1 : sm((k - (i - s0) * per) / 0.06), y = H - 100 * u - row * 80 * u + (1 - a) * 30 * u;
    const [who, ...rest] = String(comments[i]).split(':'), txt = rest.join(':').trim();
    g.save(); g.globalAlpha = a * (row > 2 ? 0.55 : 1);
    const w = g.measureText(who + '  ' + txt).width + 40 * u; rr(g, 40 * u, y - 32 * u, 40 * u + w, y + 32 * u, 32 * u); g.fillStyle = 'rgba(0,0,0,0.45)'; g.fill();
    g.fillStyle = '#ffd24a'; g.textAlign = 'left'; g.fillText(who, 60 * u, y); g.fillStyle = '#fff'; g.fillText(txt, 60 * u + g.measureText(who + '  ').width, y);
    g.restore();
  }
  // cœurs qui s'envolent à droite
  for (let i = 0; i < 9; i++) { const ph = (t * 0.55 + i / 9) % 1, x = W - 120 * u + Math.sin(ph * 6 + i) * 34 * u, y = H - 80 * u - ph * H * 0.5;
    g.save(); g.globalAlpha = Math.min(1, (1 - ph) * 1.6); g.translate(x, y); g.scale(1 + ph * 0.4, 1 + ph * 0.4);
    g.fillStyle = ['#ff4d6d', '#ff9f1c', '#ff5fd2'][i % 3]; g.beginPath(); g.moveTo(0, 12 * u); g.bezierCurveTo(-30 * u, -8 * u, -14 * u, -30 * u, 0, -14 * u); g.bezierCurveTo(14 * u, -30 * u, 30 * u, -8 * u, 0, 12 * u); g.fill(); g.restore(); }
}

/** Schéma dessiné plein cadre (TOI explique une idée avec un dessin simple) : cahier quadrillé, titre au feutre,
 *  étapes qui apparaissent une par une reliées par des flèches tracées à la main. opts : title, steps ["🧠 Ton cerveau", "➡️ …"], color (feutre). */
function schema(g, W, H, k, t, o) {
  const u = H / 1080, steps = o.steps || ['🧠 Tu entends', '⚡ Ton cerveau traduit', '😮 Tu comprends'], col = o.color || '#d8302a';
  const z = 1 + 0.04 * k; g.save(); g.translate(W / 2, H / 2); g.scale(z, z); g.translate(-W / 2, -H / 2);
  g.fillStyle = '#fbfaf3'; g.fillRect(0, 0, W, H);
  g.strokeStyle = 'rgba(80,130,200,0.22)'; g.lineWidth = 2 * u;
  for (let x = 0; x < W; x += 54 * u) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, H); g.stroke(); }
  for (let y = 0; y < H; y += 54 * u) { g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); }
  g.strokeStyle = 'rgba(220,60,60,0.45)'; g.lineWidth = 4 * u; g.beginPath(); g.moveTo(170 * u, 0); g.lineTo(170 * u, H); g.stroke();
  const hand = '"Caveat", "Comic Sans MS", cursive';
  if (o.title) { const a = sm(k / 0.12); g.save(); g.globalAlpha = a; g.fillStyle = INK; g.font = `700 ${96 * u}px ${hand}`; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText(o.title, W / 2, 140 * u); g.strokeStyle = col; g.lineWidth = 7 * u; g.lineCap = 'round'; const tw = g.measureText(o.title).width;
    g.beginPath(); g.moveTo(W / 2 - tw / 2, 196 * u); for (let x = 0; x <= tw * sm((k - 0.05) / 0.12); x += 20 * u) g.lineTo(W / 2 - tw / 2 + x, 196 * u + Math.sin(x / (40 * u)) * 4 * u); g.stroke(); g.restore(); }
  const n = steps.length, y0 = o.title ? H * 0.58 : H * 0.5, gap = (W - 340 * u) / n, per = 0.82 / n;
  steps.forEach((st, i) => {
    const a = sm((k - 0.12 - i * per) / (per * 0.5)), x = 240 * u + gap * (i + 0.5);
    if (a <= 0) return;
    const [ico, ...rest] = String(st).split(' '), label = rest.join(' ');
    g.save(); g.globalAlpha = a; g.translate(x, y0); const pop = 0.6 + 0.4 * a + 0.06 * Math.sin(Math.min(1, a) * Math.PI); g.scale(pop, pop);
    g.beginPath(); g.ellipse(0, -40 * u, 150 * u, 140 * u, 0, 0, 7); g.fillStyle = 'rgba(255,215,90,0.35)'; g.fill();
    g.lineWidth = 6 * u; g.strokeStyle = INK; g.beginPath(); for (let q = 0; q <= 64; q++) { const an = q / 64 * Math.PI * 2, r = 1 + 0.03 * Math.sin(an * 5 + i); g.lineTo(Math.cos(an) * 150 * u * r, -40 * u + Math.sin(an) * 140 * u * r); } g.stroke();
    g.font = `${150 * u}px "Noto Color Emoji", sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(ico, 0, -50 * u);
    g.fillStyle = INK; g.font = `700 ${62 * u}px ${hand}`; const ls = wrapLines(g, label, gap * 0.95);
    ls.forEach((l, j) => g.fillText(l, 0, 150 * u + j * 62 * u)); g.restore();
    if (i < n - 1) {   // flèche tracée vers l'étape suivante
      const b = sm((k - 0.12 - i * per - per * 0.55) / (per * 0.4)); if (b <= 0) return;
      const xa = x + 165 * u, xb = x + gap - 165 * u, xm = xa + (xb - xa) * b;
      g.save(); g.strokeStyle = col; g.lineWidth = 9 * u; g.lineCap = 'round'; g.beginPath(); g.moveTo(xa, y0 - 40 * u);
      g.quadraticCurveTo((xa + xm) / 2, y0 - 90 * u * b, xm, y0 - 40 * u); g.stroke();
      if (b > 0.95) { g.beginPath(); g.moveTo(xb - 34 * u, y0 - 70 * u); g.lineTo(xb, y0 - 40 * u); g.lineTo(xb - 38 * u, y0 - 14 * u); g.stroke(); }
      g.restore(); }
  });
  g.restore();
}

// 13/12 téléphone tenu face caméra qui montre une PHOTO (TOI : la photo de poule montrée au serveur à Tokyo)
function drawHen(g, cx, cy, s) {
  const L = (pts, fill, lw = 6) => { g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(cx + x * s, cy + y * s) : g.moveTo(cx + x * s, cy + y * s)); g.closePath(); fillInk(g, fill, lw * s); };
  g.strokeStyle = INK; g.lineWidth = 8 * s; for (const dx of [-30, 20]) { g.beginPath(); g.moveTo(cx + dx * s, cy + 90 * s); g.lineTo(cx + dx * s, cy + 150 * s); g.lineTo(cx + (dx + 22) * s, cy + 158 * s); g.stroke(); }
  g.beginPath(); g.ellipse(cx, cy + 20 * s, 150 * s, 100 * s, 0, 0, 7); fillInk(g, '#b8642a', 7 * s);
  L([[-120, -10], [-210, -90], [-190, 10], [-230, 0], [-150, 60]], '#8a4318');   // queue
  g.beginPath(); g.ellipse(cx - 10 * s, cy + 30 * s, 80 * s, 45 * s, -0.2, 0, 7); fillInk(g, '#9a5020', 5 * s);   // aile
  g.beginPath(); g.ellipse(cx + 120 * s, cy - 70 * s, 62 * s, 62 * s, 0, 0, 7); fillInk(g, '#c27032', 7 * s);   // tête
  L([[95, -125], [110, -160], [125, -130], [140, -165], [150, -125]], '#e0302a', 5);   // crête
  L([[178, -78], [222, -64], [178, -52]], '#f2b230', 5);   // bec
  g.beginPath(); g.ellipse(170, 0, 1, 1, 0, 0, 0); g.beginPath(); g.ellipse(cx + 168 * s, cy - 30 * s, 14 * s, 22 * s, 0, 0, 7); fillInk(g, '#e0302a', 4 * s);   // barbillon
  g.beginPath(); g.arc(cx + 138 * s, cy - 84 * s, 9 * s, 0, 7); g.fillStyle = INK; g.fill();
}
function phonePhoto(g, W, H, k, t, o) {
  const u = H / 1080, sleeve = o.sleeve || '#2f5fe0';
  if (!o.bg3d) bokehBg(g, W, H, u, o.color || '#c89a5a');
  const z = 1 + 0.06 * k, sw = Math.sin(t * 1.7) * 6 * u, sh = Math.cos(t * 1.3) * 4 * u;
  g.save(); g.translate(W / 2 + sw, H / 2 + sh); g.scale(z, z); g.rotate(-0.03 + 0.02 * Math.sin(t * 0.9)); g.translate(-W / 2, -H / 2);
  const PW = H * 0.62, PH = H * 1.1, X0 = W / 2 - PW / 2, Y0 = H * 0.1, X1 = X0 + PW, Y1 = Y0 + PH;
  g.save(); g.filter = `blur(${26 * u}px)`; rr(g, X0 + 30 * u, Y0 + 40 * u, X1 + 30 * u, Y1 + 40 * u, 60 * u); g.fillStyle = 'rgba(0,0,0,0.4)'; g.fill(); g.restore();
  rr(g, X0, Y0, X1, Y1, 60 * u); fillInk(g, '#1d1f2c', 10 * u);
  const sx0 = X0 + 20 * u, sy0 = Y0 + 20 * u, sx1 = X1 - 20 * u, sy1 = Y1 - 20 * u;
  g.save(); rr(g, sx0, sy0, sx1, sy1, 44 * u); g.clip();
  const gr = g.createLinearGradient(0, sy0, 0, sy1); gr.addColorStop(0, '#8fd0f6'); gr.addColorStop(0.5, '#c8ecff'); gr.addColorStop(0.52, '#7ac25a'); gr.addColorStop(1, '#4e9a3a'); g.fillStyle = gr; g.fillRect(sx0, sy0, sx1 - sx0, sy1 - sy0);
  g.fillStyle = 'rgba(255,255,255,0.9)'; for (const [x, y, r] of [[0.25, 0.14, 50], [0.4, 0.12, 40], [0.75, 0.2, 46]]) { g.beginPath(); g.arc(sx0 + x * (sx1 - sx0), sy0 + y * (sy1 - sy0), r * u, 0, 7); g.fill(); }
  g.fillStyle = '#6a4a2a'; for (let i = 0; i < 9; i++) g.fillRect(sx0 + i * 70 * u, sy0 + 0.46 * (sy1 - sy0), 10 * u, 90 * u); g.fillRect(sx0, sy0 + 0.49 * (sy1 - sy0), sx1 - sx0, 8 * u);
  drawHen(g, (sx0 + sx1) / 2 - 20 * u, sy0 + 0.66 * (sy1 - sy0), 0.95 * u);
  g.fillStyle = 'rgba(0,0,0,0.35)'; g.fillRect(sx0, sy0, sx1 - sx0, 70 * u); g.fillStyle = '#fff'; g.font = `700 ${34 * u}px DejaVu Sans, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(o.title || 'Photos', (sx0 + sx1) / 2, sy0 + 38 * u);
  g.restore();
  for (const sd of [-1, 1]) arm(g, u * 1.15, [sd < 0 ? X0 - 10 * u : X1 + 10 * u, Y1 - 120 * u], [W / 2 + sd * W * 0.45, H * 1.4], sleeve, null, false);   // les deux mains tiennent le téléphone
  g.restore();
}
// 13/12 schéma en coupe de la cabine (TOI 56 s : le couple allemand deux rangs devant, l'onde de la voix jusqu'à l'oreille du héros)
function planeSide(g, W, H, k, t, o) {
  const u = H / 1080, ink = (lw) => { g.lineWidth = lw * u; g.strokeStyle = INK; g.lineJoin = 'round'; g.stroke(); };
  g.fillStyle = o.frame || '#3a4a9a'; g.fillRect(0, 0, W, H);
  const z = 1 + 0.04 * k; g.save(); g.translate(W / 2, H / 2); g.scale(z, z); g.translate(-W / 2, -H / 2);
  const X0 = W * 0.06, X1 = W * 0.94, Y0 = H * 0.1, Y1 = H * 0.9;
  rr(g, X0, Y0, X1, Y1, 60 * u); g.fillStyle = '#f7e7bd'; g.fill(); ink(10);
  g.save(); rr(g, X0, Y0, X1, Y1, 60 * u); g.clip();
  g.fillStyle = '#fbf5e8'; g.fillRect(X0, Y0, X1 - X0, 120 * u);   // coffres à bagages : boîtes blanches qui dépassent
  for (let x = X0 + 30 * u; x < X1 - 60 * u; x += 400 * u) { rr(g, x, Y0 - 30 * u, x + 380 * u, Y0 + 105 * u, 22 * u); g.fillStyle = '#ffffff'; g.fill(); ink(6); g.beginPath(); g.moveTo(x + 40 * u, Y0 + 75 * u); g.lineTo(x + 340 * u, Y0 + 75 * u); g.lineWidth = 4 * u; g.strokeStyle = '#d8d0c0'; g.stroke(); }
  g.fillStyle = '#efd9a4'; g.fillRect(X0, Y0 + 120 * u, X1 - X0, 12 * u);
  g.restore();
  for (let x = X0 + 120 * u; x < X1 - 60 * u; x += 400 * u) { g.beginPath(); g.ellipse(x, Y0 + 380 * u, 50 * u, 70 * u, 0, 0, 7); g.fillStyle = '#ffffff'; g.fill(); ink(7); g.beginPath(); g.ellipse(x, Y0 + 380 * u, 34 * u, 52 * u, 0, 0, 7); g.fillStyle = '#a9d8f5'; g.fill(); ink(4); g.beginPath(); g.ellipse(x - 10 * u, Y0 + 368 * u, 14 * u, 22 * u, 0.4, 0, 7); g.fillStyle = 'rgba(255,255,255,0.7)'; g.fill(); }   // hublots
  g.fillStyle = '#9a8a74'; g.fillRect(X0 + 8 * u, Y1 - 70 * u, X1 - X0 - 16 * u, 62 * u);   // plancher
  const fy = Y1 - 70 * u;   // plancher
  const seat = (x) => {   // siège de profil tourné vers la droite (avant de l'avion) : pied, assise, dossier incliné, accoudoir
    g.beginPath(); g.moveTo(x + 40 * u, fy); g.lineTo(x + 60 * u, fy - 170 * u); g.lineTo(x + 90 * u, fy - 170 * u); g.lineTo(x + 70 * u, fy); g.closePath(); g.fillStyle = '#9aa0a8'; g.fill(); ink(5);
    rr(g, x - 10 * u, fy - 215 * u, x + 190 * u, fy - 165 * u, 18 * u); g.fillStyle = '#c8ccd2'; g.fill(); ink(6);
    g.save(); g.translate(x - 10 * u, fy - 200 * u); g.rotate(-0.16); rr(g, -45 * u, -430 * u, 15 * u, 10 * u, 22 * u); g.fillStyle = '#c8ccd2'; g.fill(); ink(6); g.fillStyle = '#e8762e'; g.fillRect(-42 * u, -410 * u, 54 * u, 22 * u); g.restore();
    rr(g, x + 10 * u, fy - 300 * u, x + 170 * u, fy - 280 * u, 10 * u); g.fillStyle = '#b8bcc4'; g.fill(); ink(5); };
  const person = (x, o) => {   // passager assis de profil, tête ronde blanche (style TOI), regard vers la droite
    const hx = x + 50 * u, hy = fy - 600 * u, R = 92 * u;
    g.lineCap = 'round';
    g.beginPath(); g.moveTo(x + 30 * u, fy - 235 * u); g.lineTo(x + 200 * u, fy - 235 * u); g.lineTo(x + 205 * u, fy - 20 * u); g.lineWidth = 62 * u; g.strokeStyle = INK; g.stroke(); g.lineWidth = 50 * u; g.strokeStyle = o.pants || '#2a3048'; g.stroke();   // cuisse + jambe
    rr(g, x + 175 * u, fy - 28 * u, x + 260 * u, fy + 4 * u, 14 * u); g.fillStyle = '#f4f4f4'; g.fill(); ink(5);   // chaussure
    rr(g, x - 25 * u, fy - 480 * u, x + 105 * u, fy - 215 * u, 40 * u); g.fillStyle = o.body; g.fill(); ink(7);   // buste
    const arm = o.arm || [x + 110 * u, fy - 300 * u];
    g.beginPath(); g.moveTo(x + 45 * u, fy - 440 * u); g.lineTo(arm[0], arm[1]); g.lineWidth = 46 * u; g.strokeStyle = INK; g.stroke(); g.lineWidth = 34 * u; g.strokeStyle = o.body; g.stroke();
    g.beginPath(); g.arc(arm[0], arm[1], 22 * u, 0, 7); g.fillStyle = '#ffffff'; g.fill(); ink(5);
    g.beginPath(); g.arc(hx, hy, R, 0, 7); g.fillStyle = '#ffffff'; g.fill(); ink(8);
    if (o.hair) { g.beginPath(); g.arc(hx, hy, R + 4 * u, Math.PI * 0.82, Math.PI * 1.78); g.lineTo(hx - 10 * u, hy - 20 * u); g.closePath(); g.fillStyle = o.hair; g.fill(); ink(6); }
    for (const [exf, s0] of [[0.12, 1], [0.6, 0.85]]) {   // visage de 3/4 comme TOI : 2 yeux, paupière lourde, sourcils arqués
      const ex = hx + R * exf, ey = hy - 4 * u, rx = 13 * s0 * u;
      g.beginPath(); g.ellipse(ex, ey + 4 * u, rx, 14 * u, 0, 0, Math.PI); g.fillStyle = INK; g.fill();
      g.beginPath(); g.moveTo(ex - 26 * s0 * u, ey + (o.lid ?? 0) * u); g.quadraticCurveTo(ex, ey - 6 * u, ex + 24 * s0 * u, ey + (o.lid ?? 0) * u); g.lineWidth = 7 * u; g.strokeStyle = INK; g.stroke();
      g.beginPath(); g.moveTo(ex - 22 * s0 * u, ey - 30 * u); g.quadraticCurveTo(ex, ey - 40 * u, ex + 22 * s0 * u, ey - 32 * u); g.lineWidth = 8 * u; g.stroke(); }
    g.beginPath(); g.moveTo(hx + R * 0.22, hy + 46 * u); g.quadraticCurveTo(hx + R * 0.42, hy + 58 * u, hx + R * 0.62, hy + 42 * u); g.lineWidth = 6 * u; g.stroke();   // petit sourire en coin
    if (o.glassesUp) { g.beginPath(); g.ellipse(hx + R * 0.35, hy - R * 0.78, 34 * u, 20 * u, -0.3, 0, 7); g.fillStyle = 'rgba(200,230,255,0.7)'; g.fill(); ink(6); }
    if (o.ear) { g.beginPath(); g.ellipse(hx - R * 0.1, hy + 6 * u, 16 * u, 24 * u, 0, 0, 7); g.fillStyle = '#ffffff'; g.fill(); ink(5); } };
  g.save(); g.translate(W / 2, fy); g.scale(0.84, 0.84); g.translate(-W / 2, -fy);   // persos un peu plus petits : place pour la bulle comme chez TOI
  const xs = [X0 + 300 * u, X0 + 640 * u, X0 + 980 * u, X0 + 1320 * u];
  xs.forEach(seat);
  rr(g, xs[0] + 420 * u, fy - 90 * u, xs[0] + 530 * u, fy - 2 * u, 14 * u); g.fillStyle = '#c87a3a'; g.fill(); ink(6); g.beginPath(); g.arc(xs[0] + 475 * u, fy - 90 * u, 28 * u, Math.PI, 0); g.lineWidth = 8 * u; g.strokeStyle = INK; g.stroke();   // sac
  person(xs[0], { body: '#d8b85a', pants: '#5a4a3a', hair: '#9a8a7a', glassesUp: true });
  person(xs[1], { body: '#2a8a7a', pants: '#3a3a4a', hair: '#f2d27a', lid: -2, arm: [xs[0] + 90 * u, fy - 690 * u] });   // sa femme montre sa tête
  person(xs[3], { body: '#2f5fe0', pants: '#2a3a6a', ear: true });
  const a0 = [xs[1] + 150 * u, fy - 610 * u], a1 = [xs[3] + 30 * u, fy - 600 * u], n = 16, m = Math.floor(n * Math.min(1, k * 1.6));
  g.fillStyle = '#3a6ad8'; for (let i = 0; i <= m; i++) { const q = i / n, x = a0[0] + (a1[0] - a0[0]) * q, y = a0[1] + (a1[1] - a0[1]) * q - Math.sin(q * Math.PI) * 90 * u; g.beginPath(); g.arc(x, y, 7 * u, 0, 7); g.fill(); }
  if (k > 0.5) for (let i = 0; i < 3; i++) { g.beginPath(); g.arc(a1[0] - 70 * u, a1[1], (30 + i * 22) * u, -0.6, 0.6); g.lineWidth = 6 * u; g.strokeStyle = `rgba(58,106,216,${0.9 - i * 0.25})`; g.stroke(); }

  { // 13/12 comme TOI (59-61 s) : les langues défilent au-dessus de sa tête, puis il choisit l'allemand pour répondre
    const hx = xs[3] + 50 * u, hy = fy - 600 * u, L = ['ja', 'de', 'es', 'it', 'fr', 'ru', 'pt'], t0 = o.flags_at ?? 3.0, ts = k * (o.dur ?? 5.4);   // temps dans le plan
    if (ts > t0 && ts < t0 + 1.7) L.forEach((lg, i) => { const ti = ts - t0 - i * 0.12; if (ti < 0) return; const a = -2.6 + i * 0.36, R = 210 * u, p = Math.min(1, ti / 0.2);
      const x = hx + Math.cos(a) * R, y = hy + Math.sin(a) * R * 0.8, w = 70 * u * p, h = 46 * u * p; g.save(); g.lineWidth = 5 * u; g.strokeStyle = INK; drawFlag(g, lg, x - w / 2, y - h / 2, w, h); g.strokeRect(x - w / 2, y - h / 2, w, h); g.restore(); });
    if (ts >= t0 + 1.7) { const p = Math.min(1, (ts - t0 - 1.7) / 0.25), x = hx + 40 * u, y = hy - 200 * u, w = 300 * u * p, h = 70 * u * p;
      g.save(); rr(g, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 34 * u * p); g.fillStyle = '#2b2550'; g.fill(); g.lineWidth = 6 * u; g.strokeStyle = '#ffffff'; g.stroke();
      if (p > 0.6) { drawFlag(g, 'de', x - w / 2 + 22 * u, y - 18 * u, 56 * u, 36 * u); g.fillStyle = '#fff'; g.font = `900 ${34 * u}px "DejaVu Sans", sans-serif`; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText('ALLEMAND', x - w / 2 + 92 * u, y + 2 * u); }
      g.restore(); }
  }
  g.restore();
  g.restore();
}

// 13/12 gros plan bouteille façon TOI (44-48 s) : bouteille droite au centre, étiquette lisible, fond crème flou, main gantée en bas
function bottleLabel(g, W, H, k, t, o) {
  const u = H / 1080, back = o.side === 'back';
  const bg = g.createRadialGradient(W * 0.5, H * 0.45, 50 * u, W * 0.5, H * 0.5, W * 0.7); bg.addColorStop(0, '#f2ead8'); bg.addColorStop(1, '#cfc2a6'); g.fillStyle = bg; g.fillRect(0, 0, W, H);
  g.save(); g.filter = `blur(${40 * u}px)`; for (const [x, y, r, c] of [[0.12, 0.35, 160, '#bcd8ea'], [0.86, 0.3, 200, '#e8d6b0'], [0.8, 0.9, 260, '#b8b4ae'], [0.18, 0.92, 240, '#c4bcb0']]) { g.beginPath(); g.arc(W * x, H * y, r * u, 0, 7); g.fillStyle = c; g.fill(); } g.restore();
  const z = 1 + 0.05 * k; g.save(); g.translate(W / 2, H * 0.55); g.scale(z, z); g.rotate(0.01 * Math.sin(t * 1.3)); g.translate(-W / 2, -H * 0.55);
  g.translate(W * 0.36, H * 0.04); g.scale(1.3, 1.3); g.translate(-W * 0.46, -H * 0.1);   // bouteille grosse et à gauche (place pour la bulle)
  const cx = W * 0.46, bw = 300 * u, top = H * 0.1, y1 = H * 1.05;
  // corps PET : épaule arrondie, goulot, bouchon vert
  g.beginPath(); g.moveTo(cx - 50 * u, top + 80 * u); g.lineTo(cx - 50 * u, top + 110 * u); g.bezierCurveTo(cx - 60 * u, top + 190 * u, cx - bw / 2, top + 200 * u, cx - bw / 2, top + 300 * u);
  g.lineTo(cx - bw / 2, y1); g.lineTo(cx + bw / 2, y1); g.lineTo(cx + bw / 2, top + 300 * u); g.bezierCurveTo(cx + bw / 2, top + 200 * u, cx + 60 * u, top + 190 * u, cx + 50 * u, top + 110 * u); g.lineTo(cx + 50 * u, top + 80 * u); g.closePath();
  fillInk(g, 'rgba(236,244,248,0.88)', 9 * u);
  g.save(); g.clip(); const jy = top + 560 * u; g.fillStyle = '#f2b628'; g.fillRect(cx - bw, jy, bw * 2, y1 - jy); g.fillStyle = 'rgba(255,255,255,0.55)'; g.fillRect(cx - bw, jy, bw * 2, 10 * u);
  g.fillStyle = 'rgba(255,255,255,0.5)'; g.fillRect(cx - bw / 2 + 26 * u, top + 260 * u, 18 * u, y1 - top);   // reflet
  g.restore();
  for (const yy of [top + 112 * u, top + 124 * u]) { g.beginPath(); g.moveTo(cx - 52 * u, yy); g.lineTo(cx + 52 * u, yy); g.lineWidth = 5 * u; g.strokeStyle = INK; g.stroke(); }
  rr(g, cx - 56 * u, top, cx + 56 * u, top + 82 * u, 12 * u); fillInk(g, '#2f9a48', 9 * u);
  g.strokeStyle = 'rgba(0,0,0,0.25)'; g.lineWidth = 4 * u; for (let x = cx - 44 * u; x < cx + 50 * u; x += 14 * u) { g.beginPath(); g.moveTo(x, top + 12 * u); g.lineTo(x, top + 70 * u); g.stroke(); }
  // étiquette
  const ly0 = top + 330 * u, ly1 = top + 640 * u, lx0 = cx - bw / 2 - 2 * u, lx1 = cx + bw / 2 + 2 * u;
  g.beginPath(); g.rect(lx0, ly0, lx1 - lx0, ly1 - ly0); fillInk(g, '#fbf4df', 7 * u);
  g.fillStyle = '#2f8a48'; g.fillRect(lx0 + 4 * u, ly0 + 4 * u, lx1 - lx0 - 8 * u, 16 * u); g.fillRect(lx0 + 4 * u, ly1 - 20 * u, lx1 - lx0 - 8 * u, 16 * u);
  const face = (back) => { g.textAlign = 'center'; g.textBaseline = 'middle';
  if (!back) {
    g.fillStyle = '#d8282a'; g.font = `900 ${86 * u}px "Noto Sans JP", sans-serif`; g.fillText('りんご', cx, ly0 + 95 * u);
    g.fillStyle = '#2f8a48'; g.font = `900 ${62 * u}px "Noto Sans JP", sans-serif`; g.fillText('ジュース', cx, ly0 + 175 * u);
    rr(g, cx - 95 * u, ly0 + 215 * u, cx + 95 * u, ly0 + 262 * u, 24 * u); g.fillStyle = '#d8282a'; g.fill(); g.fillStyle = '#fff'; g.font = `700 ${32 * u}px "Noto Sans JP", sans-serif`; g.fillText('果汁100%', cx, ly0 + 239 * u);
    g.fillStyle = INK; g.font = `600 ${20 * u}px "Noto Sans JP", sans-serif`; g.textAlign = 'right'; g.fillText('500ml', lx1 - 16 * u, ly1 - 36 * u);
    g.beginPath(); g.arc(lx0 + 6 * u, ly0 + 110 * u, 26 * u, -1.4, 1.4); g.fillStyle = '#d8282a'; g.fill();   // pomme qui dépasse du bord
  } else {
    g.textAlign = 'left'; g.fillStyle = '#8a8070'; for (let i = 0; i < 4; i++) g.fillRect(lx0 + 30 * u, ly0 + 50 * u + i * 26 * u, (i % 2 ? 150 : 190) * u, 9 * u);
    for (const [i, txt] of [[0, 'キャップ・ラベルは'], [1, 'プラスチック'], [2, 'ボトルは'], [3, 'ペットボトル']]) {
      const yy = ly0 + 185 * u + i * 34 * u;
      if (i % 2 === 0) { g.beginPath(); g.moveTo(lx0 + 34 * u, yy + 14 * u); g.lineTo(lx0 + 50 * u, yy - 14 * u); g.lineTo(lx0 + 66 * u, yy + 14 * u); g.closePath(); fillInk(g, '#f2c12e', 3 * u); }
      g.fillStyle = INK; g.font = `700 ${25 * u}px "Noto Sans JP", sans-serif`; g.fillText(txt, lx0 + 78 * u, yy); }
  } };
  // 14/12 TOI : on TOURNE la bouteille dans la main pendant le plan (l'avant glisse, l'arrière arrive). opts.spin = [t0, t1] (s)
  if (o.spin) { const p0 = Math.min(1, Math.max(0, ((o.tShot ?? t) - o.spin[0]) / Math.max(0.1, o.spin[1] - o.spin[0]))), pe = p0 * p0 * (3 - 2 * p0), LW = lx1 - lx0;
    g.save(); g.beginPath(); g.rect(lx0 + 6 * u, ly0 + 22 * u, LW - 12 * u, ly1 - ly0 - 44 * u); g.clip();
    g.save(); g.translate(-pe * LW, 0); face(back); g.restore(); g.save(); g.translate((1 - pe) * LW, 0); face(!back); g.restore();
    const sh = g.createLinearGradient(lx0, 0, lx1, 0); sh.addColorStop(0, 'rgba(0,0,0,0.12)'); sh.addColorStop(0.25, 'rgba(0,0,0,0)'); sh.addColorStop(0.75, 'rgba(0,0,0,0)'); sh.addColorStop(1, 'rgba(0,0,0,0.12)'); g.fillStyle = sh; g.fillRect(lx0, ly0, LW, ly1 - ly0);   // arrondi du cylindre
    g.restore(); }
  else face(back);
  // main gantée qui tient la bouteille par le bas (pouce devant)
  const hx = cx - bw / 2 - 30 * u, hy = top + 720 * u;
  g.save(); g.lineCap = 'round';
  g.beginPath(); g.moveTo(hx - 300 * u, H * 1.25); g.lineTo(hx + 10 * u, hy + 40 * u); g.lineWidth = 168 * u; g.strokeStyle = INK; g.stroke(); g.lineWidth = 150 * u; g.strokeStyle = o.sleeve || '#2f5fe0'; g.stroke();
  rr(g, hx - 30 * u, hy - 70 * u, hx + 120 * u, hy + 120 * u, 50 * u); fillInk(g, '#ffffff', 9 * u);
  rr(g, hx + 60 * u, hy - 62 * u, hx + 250 * u, hy - 2 * u, 30 * u); fillInk(g, '#ffffff', 9 * u);   // pouce
  g.beginPath(); g.arc(hx + 220 * u, hy - 32 * u, 14 * u, 0, 7); g.fillStyle = '#d8dde8'; g.fill();
  for (const f of [0, 1]) { rr(g, cx + bw / 2 - 30 * u, hy - 40 * u + f * 62 * u, cx + bw / 2 + 50 * u, hy + 14 * u + f * 62 * u, 26 * u); fillInk(g, '#ffffff', 8 * u); }   // doigts de l'autre côté
  g.restore();
  g.restore();
}
/** 15/12 RÈGLE GÉNÉRALE : un PETIT objet montré (bague, clé, pièce, badge…) = gros plan DESSINÉ de la main qui le tient, plein cadre.
 *  Dans le décor 3D, tenu à bout de bras, il faisait quelques pixels (bague « invisible » du test talent). opts : name, sleeve, color, glow. */
function handObj(g, W, H, k, t, o) {
  const u = H / 1080, sleeve = o.sleeve || '#2f5fe0';
  bokehBg(g, W, H, u, o.color || '#c8804a');
  const z = 1 + 0.05 * sm(k); g.save(); g.translate(W / 2, H / 2); g.scale(z, z); g.translate(-W / 2, -H / 2);
  const wrist = [W * 0.5 + Math.sin(t * 1.7) * 6 * u, H * 0.62 + Math.cos(t * 1.3) * 5 * u], elbow = [W * 0.72, H * 1.45];
  const L0 = Math.hypot(wrist[0] - elbow[0], wrist[1] - elbow[1]), ox = wrist[0] + (wrist[0] - elbow[0]) / L0 * 150 * u, oy = wrist[1] + (wrist[1] - elbow[1]) / L0 * 150 * u;   // centre de l'objet tenu
  if (o.glow !== false) {   // lueur derrière l'objet (il « vit » : bague qui chauffe, objet magique ou précieux)
    const c = [ox, oy], r = (300 + 30 * Math.sin(t * 5)) * u, gr = g.createRadialGradient(c[0], c[1], 0, c[0], c[1], r);
    gr.addColorStop(0, 'rgba(255,236,170,0.85)'); gr.addColorStop(1, 'rgba(255,236,170,0)'); g.fillStyle = gr; g.fillRect(c[0] - r, c[1] - r, 2 * r, 2 * r); }
  arm(g, u * 1.7, wrist, elbow, sleeve, o.name || 'ring', true);
  if (o.glow !== false) for (let i = 0; i < 9; i++) {   // étincelles
    const a = i * 0.7 + t * 1.6, rr0 = (230 + 60 * Math.sin(t * 3 + i)) * u, x = ox + Math.cos(a) * rr0, y = oy + Math.sin(a) * rr0 * 0.7, s0 = (12 + 7 * Math.sin(t * 6 + i)) * u;
    g.save(); g.translate(x, y); g.fillStyle = '#fff6c8'; g.beginPath(); for (let j = 0; j < 8; j++) { const rj = j % 2 ? s0 * 0.35 : s0 * 1.6, aj = j * Math.PI / 4; g.lineTo(Math.cos(aj) * rj, Math.sin(aj) * rj); } g.closePath(); g.fill(); g.restore(); }
  g.restore();
  const vg = g.createRadialGradient(W / 2, H / 2, H * 0.4, W / 2, H / 2, H); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.35)'); g.fillStyle = vg; g.fillRect(0, 0, W, H);
}
export const INSERTS2D = { hand_obj: handObj, bottle_label: bottleLabel, plane_side: planeSide, zip_coin: zipCoin, coin_desk: coinDesk, phone_chat: phoneChat, live: liveUI, schema, phone_photo: phonePhoto };
export function drawInsert2d(g, W, H, name, k, t, opts = {}) { const f = INSERTS2D[name]; if (!f) return false; g.save(); f(g, W, H, k, t, opts); g.restore(); return true; }
