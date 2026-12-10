// Objets 3D ajoutés pour la série « Le patron tyran » (02/12) : téléphone des 47 messages haineux, mail des 40
// licenciements, lettre froissée de Julien, avis d'expulsion, carton de bureau, photo de famille, dessin de sapin,
// sapin sans cadeaux, cartons de déménagement, SMS du conseil d'administration, montre en or.
// Même convention : (g = groupe, label), posé sur y = 0, taille réelle en mètres, primitives toon détaillées.
import { THREE, toon, basic, glow, mesh, box, cyl, sph, cap, canvasTex, tr } from './core.js';

const T = (c, o) => toon(c, o);
const texCache = new Map();
const tex = (key, w, h, draw) => { if (!texCache.has(key)) texCache.set(key, canvasTex(w, h, draw)); return texCache.get(key); };
const F = 'Montserrat, DejaVu Sans';

function bubble(c, x, y, w, h, col) { c.fillStyle = col; c.beginPath(); c.roundRect(x, y, w, h, 22); c.fill(); }
function wrap(c, text, x, y, maxW, lh) { const words = text.split(' '); let line = ''; for (const w of words) { const t = line ? line + ' ' + w : w; if (c.measureText(t).width > maxW && line) { c.fillText(line, x, y); y += lh; line = w; } else line = t; } if (line) c.fillText(line, x, y); return y; }

// écran : messagerie, 47 non lus, « Ordure. » et la réponse de Marc « Joyeux Noël à toi aussi. »
const hateTex = () => tex('hate_msgs', 300, 600, (c, W, H) => {
  c.fillStyle = '#f2f2f6'; c.fillRect(0, 0, W, H);
  c.fillStyle = '#ffffff'; c.fillRect(0, 0, W, 86); c.fillStyle = '#d8d8de'; c.fillRect(0, 86, W, 2);
  c.fillStyle = '#1a1a22'; c.font = `800 22px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(tr('Thomas (ex-compta)', 'Thomas (ex-accounting)'), W / 2 - 10, 58);
  c.fillStyle = '#5a5a66'; c.font = `600 14px ${F}`; c.fillText(tr('aujourd’hui 00:12', 'today 00:12'), W / 2, 106);
  // pastille rouge « 47 »
  c.fillStyle = '#e8262a'; c.beginPath(); c.arc(W - 30, 24, 20, 0, 7); c.fill(); c.fillStyle = '#fff'; c.font = `900 21px ${F}`; c.fillText('47', W - 30, 25);
  c.textAlign = 'left'; c.textBaseline = 'alphabetic';
  // anciens messages (gris)
  c.font = `600 19px ${F}`;
  bubble(c, 14, 128, 210, 48, '#e2e2e8'); c.fillStyle = '#2a2a33'; c.fillText(tr('14 ans de boîte…', '14 years here…'), 28, 159);
  bubble(c, 14, 186, 190, 48, '#e2e2e8'); c.fillStyle = '#2a2a33'; c.fillText(tr('PAR MAIL ???', 'BY EMAIL ???'), 28, 217);
  // « Ordure. » en gros
  bubble(c, 14, 252, 200, 74, '#e2e2e8'); c.fillStyle = '#c0121a'; c.font = `900 36px ${F}`; c.fillText(tr('Ordure.', 'Scumbag.'), 32, 302);
  // la réponse de Marc (bulle bleue à droite)
  c.font = `800 22px ${F}`; bubble(c, 70, 352, 216, 106, '#1f6bff'); c.fillStyle = '#ffffff'; wrap(c, tr('Joyeux Noël à toi aussi.', 'Merry Christmas to you too.'), 86, 392, 186, 30);
  c.fillStyle = '#7a7a86'; c.font = `600 13px ${F}`; c.textAlign = 'right'; c.fillText(tr('Lu 00:13', 'Read 00:13'), 282, 478);
  // champ de saisie
  c.fillStyle = '#ffffff'; c.fillRect(0, H - 64, W, 64); c.strokeStyle = '#c8c8d0'; c.lineWidth = 2; c.beginPath(); c.roundRect(14, H - 50, W - 70, 38, 19); c.stroke();
  c.fillStyle = '#1f6bff'; c.beginPath(); c.arc(W - 32, H - 31, 18, 0, 7); c.fill();
});
// écran : SMS du conseil d'administration
const boardTex = () => tex('board_sms', 300, 600, (c, W, H) => {
  c.fillStyle = '#101018'; c.fillRect(0, 0, W, H);
  c.fillStyle = '#e8eaf0'; c.font = `700 56px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('23:47', W / 2, 86);
  c.font = `600 16px ${F}`; c.fillStyle = '#a8aab8'; c.fillText(tr('lundi 20 décembre', 'Monday, December 20'), W / 2, 128);
  // notification
  c.fillStyle = 'rgba(240,242,250,0.96)'; c.beginPath(); c.roundRect(12, 170, W - 24, 300, 22); c.fill();
  c.fillStyle = '#c0121a'; c.beginPath(); c.roundRect(28, 186, 34, 34, 8); c.fill(); c.fillStyle = '#fff'; c.font = `900 20px ${F}`; c.fillText('!', 45, 204);
  c.textAlign = 'left'; c.fillStyle = '#1a1a22'; c.font = `900 19px ${F}`; c.fillText(tr("CONSEIL D'ADMIN.", 'BOARD OF DIRECTORS'), 72, 204);
  c.font = `700 21px ${F}`; c.fillStyle = '#1a1a22'; c.textBaseline = 'alphabetic';
  let y = wrap(c, tr('Delorme. Si tu réembauches UN SEUL employé…', 'Delorme. If you rehire ONE single employee…'), 28, 262, W - 56, 30);
  c.fillStyle = '#c0121a'; c.font = `900 22px ${F}`; wrap(c, tr('on te vire et on ferme l’usine.', 'you’re fired and the factory closes.'), 28, y + 44, W - 56, 30);
});
// écran d'ordinateur : le mail des licenciements, 40 destinataires, envoyé à 23:00
const mailTex = () => tex('mail_40', 640, 400, (c, W, H) => {
  c.fillStyle = '#ffffff'; c.fillRect(0, 0, W, H);
  c.fillStyle = '#1f3a6a'; c.fillRect(0, 0, W, 46); c.fillStyle = '#fff'; c.font = `800 22px ${F}`; c.textBaseline = 'middle'; c.fillText(tr('✉ Messagerie · Envoyés', '✉ Mail · Sent'), 18, 24);
  c.fillStyle = '#1a1a22'; c.font = `700 24px ${F}`; c.textBaseline = 'alphabetic';
  c.fillText(tr('À :', 'To:'), 24, 96); c.fillStyle = '#c0121a'; c.font = `900 26px ${F}`; c.fillText(tr('40 destinataires', '40 recipients'), 80, 96);
  c.fillStyle = '#1a1a22'; c.font = `700 24px ${F}`; c.fillText(tr('Objet : Fin de votre contrat', 'Subject: End of your contract'), 24, 140);
  c.fillStyle = '#5a5a66'; c.font = `600 20px ${F}`; c.fillText(tr('Envoyé : 20 déc. · 23:00', 'Sent: Dec 20 · 11:00 PM'), 24, 176);
  c.fillStyle = '#d8d8de'; c.fillRect(24, 196, W - 48, 2);
  c.fillStyle = '#2a2a33'; c.font = `600 22px ${F}`;
  wrap(c, tr('Votre poste est supprimé. Inutile de revenir demain. Ne pas répondre à ce message.', 'Your position has been eliminated. Do not come in tomorrow. Do not reply to this message.'), 24, 236, W - 48, 32);
  c.fillStyle = '#1a1a22'; c.font = `italic 800 22px ${F}`; c.fillText('M. Delorme', 24, 360);
});
// lettre manuscrite de Julien (froissée)
const letterTex = () => tex('julien_letter', 360, 500, (c, W, H) => {
  c.fillStyle = '#fbfaf3'; c.fillRect(0, 0, W, H);
  // plis du papier froissé
  c.strokeStyle = 'rgba(120,110,90,0.35)'; c.lineWidth = 2; for (const [a, b, d, e] of [[0, 90, 360, 150], [0, 300, 360, 250], [120, 0, 80, 500], [260, 0, 300, 500], [0, 420, 360, 460], [40, 0, 0, 200]]) { c.beginPath(); c.moveTo(a, b); c.lineTo((a + d) / 2 + 12, (b + e) / 2 - 8); c.lineTo(d, e); c.stroke(); }
  c.fillStyle = 'rgba(150,140,120,0.12)'; for (let i = 0; i < 6; i++) { c.beginPath(); c.moveTo(i * 70, 0); c.lineTo(i * 70 + 40, 0); c.lineTo(i * 50 + 10, H); c.lineTo(i * 50 - 20, H); c.fill(); }
  c.fillStyle = '#1d3080'; c.font = `italic 700 25px ${F}`; c.textBaseline = 'alphabetic';
  let y = 52; c.fillText(tr('Monsieur Delorme,', 'Mr. Delorme,'), 26, y); y += 50;
  c.font = `italic 600 22px ${F}`;
  y = wrap(c, tr('Ça fait 14 ans que je donne tout pour l’entreprise.', 'I’ve given everything to this company for 14 years.'), 26, y, W - 52, 32) + 46;
  c.fillStyle = '#a0141c'; c.font = `italic 800 23px ${F}`;
  y = wrap(c, tr('Si je perds ce travail, on perd l’appartement.', 'If I lose this job, we lose our home.'), 26, y, W - 52, 32) + 46;
  c.fillStyle = '#1d3080'; c.font = `italic 700 23px ${F}`; y = wrap(c, tr('J’ai deux filles.', 'I have two daughters.'), 26, y, W - 52, 32) + 52;
  c.font = `italic 600 22px ${F}`; c.fillText('Julien Morel', W - 190, y);
  c.strokeStyle = '#1d3080'; c.lineWidth = 2; c.beginPath(); c.moveTo(W - 200, y + 12); c.bezierCurveTo(W - 150, y + 30, W - 90, y - 4, W - 30, y + 16); c.stroke();
});
// avis d'expulsion (document officiel, tampon rouge)
const evictTex = () => tex('eviction', 360, 500, (c, W, H) => {
  c.fillStyle = '#ffffff'; c.fillRect(0, 0, W, H);
  c.fillStyle = '#1a1a22'; c.font = `700 14px ${F}`; c.textBaseline = 'alphabetic'; c.fillText(tr('RÉPUBLIQUE FRANÇAISE · Commissaire de justice', 'COURT BAILIFF · OFFICIAL NOTICE'), 18, 32);
  c.fillStyle = '#c0121a'; c.fillRect(18, 48, W - 36, 72); c.fillStyle = '#fff'; c.font = `900 30px ${F}`; c.textAlign = 'center'; c.fillText(tr("AVIS D'EXPULSION", 'EVICTION NOTICE'), W / 2, 96);
  c.textAlign = 'left'; c.fillStyle = '#2a2a33'; c.font = `600 17px ${F}`;
  let y = wrap(c, tr('M. Julien MOREL et sa famille devront avoir quitté les lieux le :', 'Mr. Julien MOREL and family must vacate the premises on:'), 18, 160, W - 36, 24) + 50;
  c.fillStyle = '#1a1a22'; c.font = `900 34px ${F}`; c.textAlign = 'center'; c.fillText(tr('24 DÉCEMBRE', 'DECEMBER 24'), W / 2, y); c.fillStyle = '#c0121a'; c.fillText(tr('À 12H00', 'AT 12:00 PM'), W / 2, y + 44);
  c.textAlign = 'left'; c.fillStyle = '#8a8a94'; for (let i = 0; i < 6; i++) c.fillRect(18, y + 80 + i * 18, W - 36 - (i % 3) * 40, 6);
  // tampon
  c.save(); c.translate(250, 440); c.rotate(-0.25); c.strokeStyle = 'rgba(200,20,30,0.85)'; c.lineWidth = 5; c.strokeRect(-80, -26, 160, 52); c.fillStyle = 'rgba(200,20,30,0.85)'; c.font = `900 22px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(tr('DÉFINITIF', 'FINAL'), 0, 2); c.restore();
});
// photo de famille : Julien et ses deux filles devant un sapin
const familyTex = () => tex('family_photo', 300, 240, (c, W, H) => {
  const gr = c.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#f4d8a8'); gr.addColorStop(1, '#d8a878'); c.fillStyle = gr; c.fillRect(0, 0, W, H);
  c.fillStyle = '#2a7a3a'; c.beginPath(); c.moveTo(250, 30); c.lineTo(290, 200); c.lineTo(210, 200); c.fill(); c.fillStyle = '#ffd84a'; c.beginPath(); c.arc(250, 30, 8, 0, 7); c.fill();
  for (let i = 0; i < 8; i++) { c.fillStyle = ['#e83a3a', '#3a8aff', '#ffd84a'][i % 3]; c.beginPath(); c.arc(225 + (i * 23) % 55, 80 + i * 14, 5, 0, 7); c.fill(); }
  const pers = (x, y, s, shirt, hair, curly) => { c.fillStyle = shirt; c.beginPath(); c.roundRect(x - 28 * s, y, 56 * s, 90 * s, 18 * s); c.fill(); c.fillStyle = '#f2caa8'; c.beginPath(); c.arc(x, y - 22 * s, 26 * s, 0, 7); c.fill(); c.fillStyle = hair; if (curly) for (let k = 0; k < 7; k++) { c.beginPath(); c.arc(x - 24 * s + k * 8 * s, y - 42 * s + Math.sin(k) * 4 * s, 10 * s, 0, 7); c.fill(); } else { c.beginPath(); c.arc(x, y - 30 * s, 26 * s, Math.PI, 0); c.fill(); }
    c.fillStyle = '#2a1a14'; for (const d of [-9, 9]) { c.beginPath(); c.arc(x + d * s, y - 22 * s, 3 * s, 0, 7); c.fill(); } c.strokeStyle = '#6a2a24'; c.lineWidth = 3 * s; c.beginPath(); c.arc(x, y - 16 * s, 9 * s, 0.2, Math.PI - 0.2); c.stroke(); };
  pers(110, 90, 1.25, '#6a6f78', '#4a3626', false); pers(55, 140, 0.8, '#9a7ae8', '#2a1810', true); pers(165, 150, 0.7, '#f07aa8', '#2a1810', false);
  c.strokeStyle = '#ffffff'; c.lineWidth = 12; c.strokeRect(0, 0, W, H);
});
// dessin d'enfant : le sapin, les cadeaux, « PAPA MAMAN LINA ZOÉ »
const treeDrawTex = () => tex('tree_drawing', 420, 300, (c, W, H) => {
  c.fillStyle = '#fdfcf6'; c.fillRect(0, 0, W, H); c.lineCap = 'round'; c.lineJoin = 'round';
  c.fillStyle = '#2aa84a'; c.beginPath(); c.moveTo(210, 30); c.lineTo(300, 220); c.lineTo(120, 220); c.closePath(); c.fill();
  c.strokeStyle = '#1a7a32'; c.lineWidth = 5; for (const y of [90, 140, 185]) { c.beginPath(); c.moveTo(210 - (y - 30) * 0.45, y); c.lineTo(210 + (y - 30) * 0.45, y + 6); c.stroke(); }
  c.fillStyle = '#8a5a3a'; c.fillRect(196, 220, 28, 30);
  c.fillStyle = '#ffd21a'; c.beginPath(); for (let i = 0; i < 10; i++) { const r = i % 2 ? 10 : 24, a = -Math.PI / 2 + i * Math.PI / 5; c.lineTo(210 + Math.cos(a) * r, 32 + Math.sin(a) * r); } c.fill();
  for (let i = 0; i < 12; i++) { c.fillStyle = ['#e83a3a', '#3a6aff', '#ffd21a', '#e86ad8'][i % 4]; c.beginPath(); c.arc(170 + (i * 37) % 85, 80 + (i * 29) % 130, 7, 0, 7); c.fill(); }
  for (const [x, w, col, rib] of [[70, 60, '#e83a3a', '#ffd21a'], [310, 54, '#3a6aff', '#e83a3a'], [140, 40, '#e86ad8', '#fff']]) { c.fillStyle = col; c.fillRect(x, 270 - w * 0.8, w, w * 0.8); c.fillStyle = rib; c.fillRect(x + w / 2 - 4, 270 - w * 0.8, 8, w * 0.8); c.fillRect(x, 270 - w * 0.45, w, 7); }
  c.fillStyle = '#e83a3a'; c.font = `900 28px ${F}`; c.textAlign = 'center'; c.fillText(tr('JOYEUX NOËL', 'MERRY XMAS'), W / 2, H - 8);
  c.fillStyle = '#3a6aff'; c.font = `800 20px ${F}`; c.textAlign = 'left'; c.fillText('PAPA', 14, 60); c.fillText('MAMAN', 14, 86); c.fillStyle = '#9a3ae8'; c.fillText('LINA', 330, 60); c.fillText('ZOÉ', 340, 86);
});
const boxTex = (label) => tex('box_' + label, 256, 128, (c, W, H) => {
  c.fillStyle = '#c89a5a'; c.fillRect(0, 0, W, H); c.fillStyle = 'rgba(0,0,0,0.06)'; for (let i = 0; i < 40; i++) c.fillRect(0, i * 3.2, W, 1);
  c.fillStyle = '#d8c8a0'; c.fillRect(W / 2 - 18, 0, 36, H * 0.35);
  if (label) { c.fillStyle = '#1a1a22'; c.font = `900 30px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(label, W / 2, H * 0.66); }
});

function phoneBody(g, w = 0.078, h = 0.16, col = '#20222c') {
  mesh(box(w, h, 0.011, 0.012), T(col), g, [0, h / 2, 0]);
  mesh(box(w - 0.008, h - 0.008, 0.002, 0.008), T('#0a0a10', { ov: false }), g, [0, h / 2, 0.0055]);
  mesh(cyl(0.0035, 0.0035, 0.002, 10), T('#3a3a44', { ov: false }), g, [0, h - 0.008, 0.0065], [Math.PI / 2, 0, 0]);
  mesh(box(0.003, 0.02, 0.004), T('#c8a040'), g, [w / 2 + 0.001, h * 0.7, 0]);
}
function paperSheet(g, texFn, crumple = 0) {
  const w = 0.21, h = 0.297, geo = new THREE.PlaneGeometry(w, h, 8, 10);
  if (crumple) { const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i); p.setZ(i, (Math.sin(x * 61 + y * 23) * 0.5 + Math.sin(x * 17 - y * 47) * 0.5) * 0.006 * crumple); } geo.computeVertexNormals(); }
  return mesh(geo, basic('#ffffff', { map: texFn(), side: THREE.DoubleSide }), g, [0, 0.006, 0], [-Math.PI / 2, 0, 0]);
}
function carton(g, w, h, d, label, open = false) {
  const m = T('#c89a5a'); mesh(box(w, h, d, 0.01), m, g, [0, h / 2, 0]);
  mesh(new THREE.PlaneGeometry(w * 0.98, h * 0.98), basic('#ffffff', { map: boxTex(label) }), g, [0, h / 2, d / 2 + 0.002]);
  if (!open) mesh(box(0.08, 0.004, d * 1.01), T('#d8c8a0', { ov: false }), g, [0, h + 0.002, 0]);
  else { for (const s of [-1, 1]) mesh(box(w * 0.5, 0.006, d), m, g, [s * w * 0.48, h + 0.08, 0], [0, 0, s * -1.1]); mesh(box(w * 0.94, 0.01, d * 0.94), T('#5a4028'), g, [0, h - 0.01, 0]); }
}


// écran générique de SMS (08/12) : label « Expéditeur|message|heure » → nom en haut, grosse bulle grise lisible en 9:16.
const smsTex = (label) => tex('sms_' + label, 300, 600, (c, W, H) => {
  const [who, msg, hr] = String(label || 'Papa|…|03:12').split('|');
  c.fillStyle = '#f2f2f6'; c.fillRect(0, 0, W, H);
  c.fillStyle = '#ffffff'; c.fillRect(0, 0, W, 96); c.fillStyle = '#d8d8de'; c.fillRect(0, 96, W, 2);
  c.fillStyle = '#8a8a96'; c.beginPath(); c.arc(W / 2, 34, 22, 0, 7); c.fill();
  c.fillStyle = '#1a1a22'; c.font = `800 24px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(who || '', W / 2, 76);
  c.fillStyle = '#5a5a66'; c.font = `600 16px ${F}`; c.fillText(hr || '', W / 2, 122);
  c.textAlign = 'left'; c.textBaseline = 'alphabetic'; c.font = `900 30px ${F}`;
  const lines = []; let line = ''; for (const w of (msg || '').split(' ')) { const t = line ? line + ' ' + w : w; if (c.measureText(t).width > W - 76 && line) { lines.push(line); line = w; } else line = t; } if (line) lines.push(line);
  const bh = lines.length * 38 + 34; bubble(c, 16, 150, W - 40, bh, '#e2e2e8');
  c.fillStyle = '#1a1a22'; lines.forEach((l, i) => c.fillText(l, 34, 192 + i * 38));
});

export const PROPS6 = {
  // téléphone : SMS générique (label « Expéditeur|message|heure »)
  phone_sms: (g, label) => { phoneBody(g, 0.078, 0.16, '#1a1a1e'); mesh(new THREE.PlaneGeometry(0.068, 0.15), glow('#ffffff', { map: smsTex(label) }), g, [0, 0.08, 0.0068]); },
  // téléphone : 47 messages, « Ordure. » et la réponse de Marc « Joyeux Noël à toi aussi. »
  phone_hate: (g) => { phoneBody(g, 0.078, 0.16, '#1a1a1e'); mesh(new THREE.PlaneGeometry(0.068, 0.15), glow('#ffffff', { map: hateTex() }), g, [0, 0.08, 0.0068]); },
  // téléphone : SMS du conseil d'administration (menace)
  phone_board: (g) => { phoneBody(g, 0.078, 0.16, '#1a1a1e'); mesh(new THREE.PlaneGeometry(0.068, 0.15), glow('#ffffff', { map: boardTex() }), g, [0, 0.08, 0.0068]); },
  // ordinateur portable ouvert : le mail « Fin de votre contrat » à 40 destinataires
  laptop_mail: (g) => {
    mesh(box(0.36, 0.018, 0.25, 0.01), T('#8a8e98'), g, [0, 0.009, 0]); mesh(box(0.3, 0.002, 0.12), T('#2a2c34', { ov: false }), g, [0, 0.019, -0.03]);
    mesh(box(0.1, 0.002, 0.06), T('#6a6e78', { ov: false }), g, [0, 0.019, 0.08]);
    const lid = new THREE.Group(); lid.position.set(0, 0.018, -0.125); lid.rotation.x = -0.25; g.add(lid);
    mesh(box(0.36, 0.24, 0.012, 0.01), T('#8a8e98'), lid, [0, 0.12, 0]); mesh(new THREE.PlaneGeometry(0.33, 0.21), glow('#ffffff', { map: mailTex() }), lid, [0, 0.122, 0.007]);
  },
  // lettre froissée de Julien (manuscrite, plis)
  julien_letter: (g) => { paperSheet(g, letterTex, 1); },
  // avis d'expulsion agrafé (24 décembre, 12h00)
  eviction_notice: (g) => { paperSheet(g, evictTex, 0.3); mesh(box(0.012, 0.003, 0.002), T('#c8c8d0'), g, [-0.09, 0.009, -0.135]); },
  // la lettre ET l'avis agrafés ensemble, l'avis dépasse derrière
  letter_stack: (g) => { const a = new THREE.Group(); a.position.set(0.035, 0, -0.03); a.rotation.y = -0.12; g.add(a); paperSheet(a, evictTex, 0.3); const b = new THREE.Group(); b.position.y = 0.004; g.add(b); paperSheet(b, letterTex, 1); mesh(box(0.014, 0.003, 0.002), T('#c8c8d0'), g, [-0.085, 0.012, -0.13]); },
  // carton de bureau vidé à la hâte : tasse, plante, cadre photo, dossiers
  office_box: (g) => {
    carton(g, 0.42, 0.26, 0.32, '', true);
    mesh(cyl(0.045, 0.04, 0.1, 16), T('#e83a3a'), g, [-0.12, 0.29, 0.05]); mesh(new THREE.TorusGeometry(0.03, 0.008, 6, 12), T('#e83a3a'), g, [-0.17, 0.29, 0.05]);
    mesh(cyl(0.05, 0.04, 0.07, 12), T('#c86a3a'), g, [0.12, 0.28, -0.06]); for (let i = 0; i < 5; i++) mesh(sph(0.04, 8, 6), T('#3a9a4a'), g, [0.12 + Math.cos(i) * 0.04, 0.35 + (i % 2) * 0.03, -0.06 + Math.sin(i) * 0.04]);
    const fr = new THREE.Group(); fr.position.set(0.0, 0.3, 0.1); fr.rotation.x = -0.35; g.add(fr);
    mesh(box(0.2, 0.16, 0.012), T('#3a2a1a'), fr, [0, 0, 0]); mesh(new THREE.PlaneGeometry(0.17, 0.135), basic('#ffffff', { map: familyTex() }), fr, [0, 0, 0.007]);
    for (let i = 0; i < 3; i++) mesh(box(0.24, 0.012, 0.18), T(['#f2c12e', '#5aa8e8', '#e8e8e8'][i]), g, [0.02, 0.24 + i * 0.012, -0.02], [0, 0.1 * i, 0]);
  },
  // photo de famille dans un cadre posé
  family_photo: (g) => { const fr = new THREE.Group(); fr.position.y = 0.12; fr.rotation.x = -0.15; g.add(fr); mesh(box(0.3, 0.24, 0.015), T('#e8e0d0'), fr, [0, 0, 0]); mesh(new THREE.PlaneGeometry(0.26, 0.2), basic('#ffffff', { map: familyTex() }), fr, [0, 0, 0.009]); mesh(box(0.02, 0.16, 0.02), T('#c8c0b0'), g, [0, 0.08, -0.06], [0.45, 0, 0]); },
  // dessin de sapin de Lina
  tree_drawing: (g) => { mesh(new THREE.PlaneGeometry(0.42, 0.3), basic('#ffffff', { map: treeDrawTex(), side: THREE.DoubleSide }), g, [0, 0.003, 0], [-Math.PI / 2, 0, 0]); mesh(box(0.425, 0.002, 0.305), T('#e8e4d8', { ov: false }), g, [0, 0.001, 0]); },
  // sapin décoré, guirlande lumineuse… et AUCUN cadeau en dessous
  xmas_tree_bare: (g) => {
    mesh(cyl(0.2, 0.24, 0.26, 16), T('#c84a3a'), g, [0, 0.13, 0]); mesh(cyl(0.05, 0.05, 0.25, 8), T('#6a4a2a'), g, [0, 0.35, 0]);
    const gm = T('#1f7a3a'), gm2 = T('#2a9a4a');
    [[0.62, 0.7, 0.62], [0.5, 0.62, 1.02], [0.38, 0.52, 1.36], [0.24, 0.42, 1.64]].forEach(([r, h, y], i) => mesh(new THREE.ConeGeometry(r, h, 18), i % 2 ? gm2 : gm, g, [0, y, 0]));
    const cols = ['#ff3a3a', '#ffd84a', '#5ac8ff', '#ff7ae0'];
    for (let i = 0; i < 34; i++) { const t = i / 34, y = 0.6 + t * 1.2, r = (1 - t) * 0.6 + 0.08, a = i * 2.2; mesh(sph(0.03, 8, 6), glow(cols[i % 4]), g, [Math.cos(a) * r, y, Math.sin(a) * r]); }
    for (let i = 0; i < 8; i++) { const t = i / 8, y = 0.65 + t * 1.1, r = (1 - t) * 0.55 + 0.1, a = i * 1.3 + 0.5; mesh(sph(0.055, 12, 10), T(cols[(i + 1) % 4]), g, [Math.cos(a) * r, y, Math.sin(a) * r]); }
    const st = new THREE.Shape(); for (let i = 0; i < 10; i++) { const r = i % 2 ? 0.05 : 0.12, a = Math.PI / 2 + i * Math.PI / 5; st.lineTo(Math.cos(a) * r, Math.sin(a) * r); }
    mesh(new THREE.ExtrudeGeometry(st, { depth: 0.03, bevelEnabled: false }), glow('#ffd21a'), g, [0, 1.95, -0.015]);
    mesh(new THREE.CircleGeometry(0.75, 24), basic('#ffffff', { transparent: true, opacity: 0.08, depthWrite: false }), g, [0, 0.004, 0], [-Math.PI / 2, 0, 0]);   // le tapis vide sous le sapin
  },
  // pile de cartons de déménagement scotchés
  moving_boxes: (g) => {
    const a = new THREE.Group(); g.add(a); carton(a, 0.55, 0.42, 0.42, tr('CUISINE', 'KITCHEN'));
    const b = new THREE.Group(); b.position.set(0.05, 0.42, 0.02); b.rotation.y = 0.15; g.add(b); carton(b, 0.48, 0.36, 0.38, tr('FILLES', 'GIRLS'));
    const c2 = new THREE.Group(); c2.position.set(0.6, 0, 0.05); c2.rotation.y = -0.2; g.add(c2); carton(c2, 0.5, 0.48, 0.4, tr('SALON', 'LIVING'));
    const d = new THREE.Group(); d.position.set(0.62, 0.48, 0.05); d.rotation.y = 0.3; g.add(d); carton(d, 0.36, 0.26, 0.3, '', true);
    for (let i = 0; i < 3; i++) mesh(box(0.06, 0.18, 0.12), T(['#e83a3a', '#3a6aff', '#f2c12e'][i]), d, [-0.1 + i * 0.08, 0.3, 0], [0, 0, 0.15 * (i - 1)]);   // livres d'enfant
  },
  // montre en or (gros plan)
  gold_watch: (g) => {
    for (const s of [-1, 1]) for (let i = 0; i < 6; i++) mesh(box(0.024, 0.006, 0.014), T(i % 2 ? '#e8b830' : '#d0a020'), g, [0, 0.006, s * (0.03 + i * 0.015)]);
    mesh(cyl(0.024, 0.024, 0.012, 24), T('#e8b830'), g, [0, 0.012, 0]); mesh(cyl(0.019, 0.019, 0.002, 24), glow('#fdf6e0'), g, [0, 0.019, 0]);
    for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; mesh(box(0.002, 0.001, 0.004), basic('#1a1a22'), g, [Math.cos(a) * 0.016, 0.0205, Math.sin(a) * 0.016], [0, -a, 0]); }
    mesh(box(0.0015, 0.001, 0.013), basic('#1a1a22'), g, [0, 0.021, -0.005]); mesh(box(0.0015, 0.001, 0.01), basic('#1a1a22'), g, [0.004, 0.021, 0.002], [0, 0.9, 0]);
    mesh(box(0.006, 0.006, 0.004), T('#e8b830'), g, [0.026, 0.012, 0]);
  },
  // champagne + 2 coupes (table de nuit du penthouse)
  champagne: (g) => { mesh(cyl(0.04, 0.045, 0.24, 16), T('#1a3a2a'), g, [0, 0.12, 0]); mesh(cyl(0.015, 0.04, 0.08, 16), T('#1a3a2a'), g, [0, 0.28, 0]); mesh(cyl(0.017, 0.017, 0.04, 12), T('#e8c23a'), g, [0, 0.33, 0]); mesh(box(0.06, 0.06, 0.002), T('#f4ead0'), g, [0, 0.12, 0.044]);
    for (const x of [0.1, 0.16]) { mesh(cyl(0.025, 0.025, 0.004, 12), T('#e8f4ff', { transparent: true, opacity: 0.6 }), g, [x, 0.002, 0.03]); mesh(cyl(0.003, 0.003, 0.08, 6), T('#e8f4ff', { transparent: true, opacity: 0.6 }), g, [x, 0.04, 0.03]); mesh(cyl(0.035, 0.01, 0.06, 12), T('#ffe8a0', { transparent: true, opacity: 0.75 }), g, [x, 0.11, 0.03]); } },
};
export const PROP_ALIASES6 = {
  sms: 'phone_sms', texto: 'phone_sms',
  messages: 'phone_hate', telephone_haine: 'phone_hate', sms_conseil: 'phone_board', conseil: 'phone_board', mail: 'laptop_mail', email: 'laptop_mail',
  lettre_julien: 'julien_letter', lettre_froissee: 'julien_letter', expulsion: 'eviction_notice', avis_expulsion: 'eviction_notice', lettres: 'letter_stack',
  carton_bureau: 'office_box', photo_famille: 'family_photo', dessin_sapin: 'tree_drawing', sapin: 'xmas_tree_bare', christmas_tree: 'xmas_tree_bare',
  cartons: 'moving_boxes', demenagement: 'moving_boxes', montre_or: 'gold_watch', rolex: 'gold_watch',
};
