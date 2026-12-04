// Objets 3D ajoutés pour la série « Le pire petit-fils » (03/12) : SMS de la dette, porte-monnaie de mamie Jeanne,
// boîte de médicaments pour le cœur vide, pain trempé dans l'eau, enveloppe « pour Papi », chaîne en or,
// sac de pharmacie, assiette chaude.
// Même convention : (g = groupe, label), posé sur y = 0, taille réelle en mètres, primitives toon détaillées.
import { THREE, toon, basic, glow, mesh, box, cyl, sph, canvasTex, tr } from './core.js';

const T = (c, o) => toon(c, o);
const texCache = new Map();
const tex = (key, w, h, draw) => { if (!texCache.has(key)) texCache.set(key, canvasTex(w, h, draw)); return texCache.get(key); };
const F = 'Montserrat, DejaVu Sans';

function bubble(c, x, y, w, h, col) { c.fillStyle = col; c.beginPath(); c.roundRect(x, y, w, h, 22); c.fill(); }
function wrap(c, text, x, y, maxW, lh) { const words = text.split(' '); let line = ''; for (const w of words) { const t = line ? line + ' ' + w : w; if (c.measureText(t).width > maxW && line) { c.fillText(line, x, y); y += lh; line = w; } else line = t; } if (line) c.fillText(line, x, y); return y; }
function phoneBody(g, w = 0.078, h = 0.16, col = '#1a1a1e') {
  mesh(box(w, h, 0.011, 0.012), T(col), g, [0, h / 2, 0]);
  mesh(box(w - 0.008, h - 0.008, 0.002, 0.008), T('#0a0a10', { ov: false }), g, [0, h / 2, 0.0055]);
  mesh(cyl(0.0035, 0.0035, 0.002, 10), T('#3a3a44', { ov: false }), g, [0, h - 0.008, 0.0065], [Math.PI / 2, 0, 0]);
}

// écran : messages de « Steve » : l'argent de la vieille, 800 €, ce soir 20h, sinon on monte chez elle
const debtTex = () => tex('debt_sms', 300, 600, (c, W, H) => {
  c.fillStyle = '#121218'; c.fillRect(0, 0, W, H);
  c.fillStyle = '#1e1e26'; c.fillRect(0, 0, W, 86);
  c.fillStyle = '#e8262a'; c.beginPath(); c.arc(40, 44, 24, 0, 7); c.fill(); c.fillStyle = '#fff'; c.font = `900 22px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('S', 40, 45);
  c.textAlign = 'left'; c.fillStyle = '#f2f2f6'; c.font = `800 24px ${F}`; c.fillText('Steve 💀', 76, 44);
  c.textBaseline = 'alphabetic';
  c.font = `700 22px ${F}`;
  bubble(c, 14, 120, 250, 80, '#2c2c36'); c.fillStyle = '#f2f2f6'; wrap(c, tr("T'as l'argent de la vieille ?", "Got the old lady's money?"), 30, 154, 220, 28);
  bubble(c, 14, 214, 230, 90, '#2c2c36'); c.fillStyle = '#ffd23a'; c.font = `900 34px ${F}`; c.fillText('800 €', 30, 256); c.fillStyle = '#f2f2f6'; c.font = `700 22px ${F}`; c.fillText(tr('Ce soir 20h.', 'Tonight 8pm.'), 30, 290);
  bubble(c, 14, 318, 268, 120, '#5a0c10'); c.fillStyle = '#ffffff'; c.font = `900 26px ${F}`; wrap(c, tr('Sinon on monte chez elle.', "Or we go to her place."), 30, 358, 236, 34);
  c.fillStyle = '#7a7a86'; c.font = `600 14px ${F}`; c.textAlign = 'right'; c.fillText(tr('reçu 07:42', 'received 7:42'), 282, 462);
  c.fillStyle = '#1e1e26'; c.fillRect(0, H - 64, W, 64);
});
// porte-monnaie de mamie : fleurs brodées + « Jeanne »
const purseTex = () => tex('purse_jeanne', 320, 220, (c, W, H) => {
  c.fillStyle = '#b8506a'; c.fillRect(0, 0, W, H);
  for (let i = 0; i < 5; i++) { const x = 40 + i * 60, y = 60 + (i % 2) * 20; c.fillStyle = ['#ffd8e0', '#fff2a8', '#d8f0ff'][i % 3]; for (let k = 0; k < 5; k++) { c.beginPath(); c.arc(x + Math.cos(k * 1.26) * 12, y + Math.sin(k * 1.26) * 12, 9, 0, 7); c.fill(); } c.fillStyle = '#f2c12e'; c.beginPath(); c.arc(x, y, 7, 0, 7); c.fill(); }
  c.fillStyle = '#fff6e8'; c.font = `italic 800 54px Georgia, DejaVu Serif`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('Jeanne', W / 2, 160);
});
// boîte de médicaments pour le cœur
const pillTex = (full) => tex('pills_' + full, 320, 160, (c, W, H) => {
  c.fillStyle = '#ffffff'; c.fillRect(0, 0, W, H);
  c.fillStyle = '#c0121a'; c.fillRect(0, 0, 18, H); c.font = `900 70px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('♥', 70, H / 2 + 4);
  c.textAlign = 'left'; c.fillStyle = '#1a1a22'; c.font = `900 30px ${F}`; c.fillText(tr('CARDIO 5 mg', 'CARDIO 5 mg'), 118, 56);
  c.font = `700 20px ${F}`; c.fillStyle = '#3a3a44'; c.fillText(tr('1 comprimé par jour', '1 pill a day'), 118, 96);
  c.fillStyle = full ? '#2a9a4a' : '#c0121a'; c.font = `900 22px ${F}`; c.fillText(full ? tr('NOUVELLE BOÎTE', 'NEW BOX') : tr('VIDE', 'EMPTY'), 118, 132);
});
// enveloppe manuscrite « Pour Papi »
const envTex = () => tex('env_papi', 360, 200, (c, W, H) => {
  c.fillStyle = '#f4ead0'; c.fillRect(0, 0, W, H);
  c.strokeStyle = '#d8c8a0'; c.lineWidth = 3; c.beginPath(); c.moveTo(0, 0); c.lineTo(W / 2, H * 0.55); c.lineTo(W, 0); c.stroke();
  c.fillStyle = '#1f2a6a'; c.font = `italic 700 34px Georgia, DejaVu Serif`; c.textAlign = 'center'; c.textBaseline = 'middle';
  c.fillText(tr("Pour l'enterrement", 'For the funeral'), W / 2, H * 0.68); c.fillText(tr('de Papi ♥', "of Grandpa ♥"), W / 2, H * 0.88);
});
// sac en papier de la pharmacie (croix verte)
const pharmaTex = () => tex('pharma_bag', 240, 300, (c, W, H) => {
  c.fillStyle = '#f6f6f2'; c.fillRect(0, 0, W, H);
  c.fillStyle = '#1fa84a'; c.fillRect(W / 2 - 22, 50, 44, 130); c.fillRect(W / 2 - 65, 93, 130, 44);
  c.fillStyle = '#1a7a3a'; c.font = `900 34px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(tr('PHARMACIE', 'PHARMACY'), W / 2, 240);
});

// série « Ton père a 17 ans » (04/12) : le dernier mot d'une mère à son fils, plié et un peu froissé
const lastNoteTex = () => tex('last_note', 320, 260, (c, W, H) => {
  c.fillStyle = '#fbf6e6'; c.fillRect(0, 0, W, H);
  c.strokeStyle = 'rgba(160,130,90,0.35)'; c.lineWidth = 2; c.beginPath(); c.moveTo(W / 2, 0); c.lineTo(W / 2, H); c.stroke();
  c.fillStyle = '#2a3a8a'; c.font = `italic 700 30px ${F}`; c.textAlign = 'left'; c.textBaseline = 'alphabetic';
  tr(['Mon petit lion,', 'je suis fière', 'de toi. Maman'], ['My little lion,', "I'm so proud", 'of you. Mom']).forEach((l, i) => c.fillText(l, 24, 56 + i * 52));
  c.fillStyle = '#d8302a'; c.font = `900 34px ${F}`; c.fillText('♥', 250, 228);
});


// série « Ta mère, un an avant » (04/12) : écran « Maman ❤️ » avec 47 messages non lus
const momMsgsTex = () => tex('mom_msgs', 300, 600, (c, W, H) => {
  c.fillStyle = '#121218'; c.fillRect(0, 0, W, H);
  c.fillStyle = '#1e1e26'; c.fillRect(0, 0, W, 86);
  c.fillStyle = '#e85a8a'; c.beginPath(); c.arc(40, 44, 24, 0, 7); c.fill(); c.fillStyle = '#fff'; c.font = `900 22px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('M', 40, 45);
  c.textAlign = 'left'; c.fillStyle = '#f2f2f6'; c.font = `800 24px ${F}`; c.fillText(tr('Maman ❤️', 'Mom ❤️'), 76, 44);
  c.fillStyle = '#e8262a'; c.beginPath(); c.roundRect(214, 26, 70, 36, 18); c.fill(); c.fillStyle = '#fff'; c.font = `900 24px ${F}`; c.textAlign = 'center'; c.fillText('47', 249, 45);
  c.textAlign = 'left'; c.textBaseline = 'alphabetic'; c.font = `600 21px ${F}`;
  const msgs = tr(['Tu rentres manger ?', 'Je t\'ai laissé une assiette', 'Bonne nuit mon cœur', 'Tu me manques', 'Réponds-moi stp ❤️'], ['Coming home for dinner?', 'I left you a plate', 'Good night sweetie', 'I miss you', 'Please answer ❤️']);
  let y = 110; for (const m of msgs) { bubble(c, 16, y, 250, 70, '#2e2e3a'); c.fillStyle = '#f2f2f6'; wrap(c, m, 32, y + 42, 220, 26); y += 88; }
  c.fillStyle = '#8a8a96'; c.font = `600 18px ${F}`; c.fillText(tr('Non lu', 'Unread'), 200, H - 22);
});
// lettre de l'hôpital : prise de sang URGENTE, jamais faite
const hospLetterTex = () => tex('hosp_letter', 256, 360, (c, W, H) => {
  c.fillStyle = '#ffffff'; c.fillRect(0, 0, W, H);
  c.fillStyle = '#1f6fd0'; c.fillRect(0, 0, W, 56); c.fillStyle = '#fff'; c.font = `900 30px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('+', 26, 29); c.font = `900 22px ${F}`; c.fillText(tr('HÔPITAL', 'HOSPITAL'), W / 2 + 10, 29);
  c.fillStyle = '#1a1a22'; c.font = `800 20px ${F}`; c.fillText(tr('Prise de sang', 'Blood test'), W / 2, 96);
  c.fillStyle = '#b8b8c0'; for (let i = 0; i < 6; i++) c.fillRect(24, 130 + i * 22, W - 48 - (i % 2) * 40, 8);
  c.save(); c.translate(W / 2, 290); c.rotate(-0.18); c.strokeStyle = '#e8262a'; c.lineWidth = 5; c.strokeRect(-92, -26, 184, 52); c.fillStyle = '#e8262a'; c.font = `900 30px ${F}`; c.fillText(tr('URGENT', 'URGENT'), 0, 2); c.restore();
});

export const PROPS7 = {
  // dernier mot d'une mère (posé à plat ; redressé en « big »)
  last_note: (g) => {
    mesh(box(0.16, 0.002, 0.13), T('#fbf6e6', { ov: false }), g, [0, 0.001, 0]);
    mesh(new THREE.PlaneGeometry(0.16, 0.13), basic('#ffffff', { map: lastNoteTex() }), g, [0, 0.0025, 0], [-Math.PI / 2, 0, 0]);
  },
  // téléphone : 47 messages non lus de « Maman ❤️ »
  phone_mom: (g) => { g.userData.bigScale = 2.3; g.userData.bigSwing = 0.12; g.userData.bigDrop = 0.35; phoneBody(g); mesh(new THREE.PlaneGeometry(0.068, 0.15), glow('#ffffff', { map: momMsgsTex() }), g, [0, 0.08, 0.0068]); },
  // lettre de l'hôpital (posée à plat ; redressée en « big »)
  hospital_letter: (g) => { mesh(new THREE.PlaneGeometry(0.21, 0.297), basic('#fff', { map: hospLetterTex(), side: THREE.DoubleSide }), g, [0, 0.003, 0], [-Math.PI / 2, 0, 0]); mesh(box(0.215, 0.002, 0.3), T('#e8e4da'), g, [0, 0.001, 0]); },
  // téléphone : SMS de Steve (la dette de 800 €, ce soir 20h, « sinon on monte chez elle »)
  phone_debt: (g) => { g.userData.bigScale = 2.3; g.userData.bigSwing = 0.12; g.userData.bigDrop = 0.35; phoneBody(g); mesh(new THREE.PlaneGeometry(0.068, 0.15), glow('#ffffff', { map: debtTex() }), g, [0, 0.08, 0.0068]); },
  // porte-monnaie à fermoir de mamie Jeanne (brodé de fleurs), entrouvert, quelques pièces
  granny_purse: (g) => {
    const body = new THREE.Group(); body.position.y = 0.075; g.add(body);
    mesh(box(0.16, 0.11, 0.035, 0.02), T('#b8506a'), body, [0, 0, 0]);
    mesh(new THREE.PlaneGeometry(0.155, 0.105), basic('#ffffff', { map: purseTex() }), body, [0, 0, 0.0185]);
    mesh(box(0.165, 0.012, 0.04, 0.004), T('#e8c23a'), body, [0, 0.058, 0]);
    for (const s of [-1, 1]) mesh(sph(0.009, 10, 8), T('#f2d24a'), body, [s * 0.008, 0.07, 0.006]);
    for (let i = 0; i < 3; i++) mesh(cyl(0.012, 0.012, 0.003, 14), T(i % 2 ? '#e8c23a' : '#c8ccd4'), g, [0.1 + i * 0.022, 0.002, 0.04 + (i % 2) * 0.015]);
  },
  // boîte de médicaments pour le cœur, ouverte, plaquette entièrement vide
  pill_box_empty: (g) => {
    mesh(box(0.16, 0.05, 0.08, 0.004), T('#ffffff'), g, [0, 0.025, -0.05]);
    mesh(new THREE.PlaneGeometry(0.155, 0.048), basic('#ffffff', { map: pillTex(false) }), g, [0, 0.025, -0.0095]);
    mesh(box(0.14, 0.004, 0.07), T('#c8ccd4'), g, [0.01, 0.002, 0.05], [0, 0.2, 0]);
    for (let i = 0; i < 10; i++) { const x = -0.045 + (i % 5) * 0.022, z = 0.03 + Math.floor(i / 5) * 0.03; mesh(cyl(0.008, 0.008, 0.006, 10), T('#9aa0aa'), g, [x + 0.01, 0.006, z + 0.01]); mesh(cyl(0.0075, 0.0075, 0.001, 10), basic('#4a4a52'), g, [x + 0.01, 0.0095, z + 0.01]); }
  },
  // bol d'eau chaude avec du pain dur trempé dedans : le dîner de mamie
  bread_water: (g) => {
    mesh(new THREE.SphereGeometry(0.1, 20, 10, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), T('#e8e4dc', { side: THREE.DoubleSide }), g, [0, 0.1, 0]);
    mesh(cyl(0.095, 0.095, 0.004, 24), T('#d8d4c0', { ov: false }), g, [0, 0.07, 0]);
    for (let i = 0; i < 4; i++) mesh(box(0.05, 0.025, 0.04, 0.008), T('#c8a060'), g, [Math.cos(i * 1.7) * 0.04, 0.074, Math.sin(i * 1.7) * 0.04], [0.2, i, 0.1]);
    for (let i = 0; i < 3; i++) mesh(sph(0.012, 6, 4), basic('#ffffff', { transparent: true, opacity: 0.35, depthWrite: false }), g, [-0.02 + i * 0.02, 0.13 + i * 0.03, 0]);   // vapeur
  },
  // enveloppe « Pour l'enterrement de Papi », des billets dépassent
  funeral_envelope: (g) => {
    mesh(box(0.22, 0.008, 0.12), T('#f4ead0'), g, [0, 0.004, 0]);
    mesh(new THREE.PlaneGeometry(0.22, 0.12), basic('#ffffff', { map: envTex() }), g, [0, 0.0085, 0], [-Math.PI / 2, 0, 0]);
    for (let i = 0; i < 3; i++) mesh(box(0.14, 0.003, 0.065), T(['#6ac86a', '#5aa8e8', '#e8a84a'][i]), g, [0.03 + i * 0.01, 0.002, -0.07 - i * 0.008], [0, 0.1 * i, 0]);
  },
  // grosse chaîne en or (celle de Théo), enroulée
  gold_chain: (g) => {
    for (let i = 0; i < 26; i++) { const a = i * 0.48, r = 0.05 + i * 0.0025; mesh(new THREE.TorusGeometry(0.009, 0.0032, 6, 12), T(i % 2 ? '#f2c12e' : '#d8a020'), g, [Math.cos(a) * r, 0.004, Math.sin(a) * r], [Math.PI / 2, 0, a + (i % 2) * Math.PI / 2]); }
  },
  // sac de la pharmacie + nouvelle boîte de médicaments
  pharmacy_bag: (g) => {
    mesh(box(0.2, 0.26, 0.1, 0.006), T('#f6f6f2'), g, [0, 0.13, 0]);
    mesh(new THREE.PlaneGeometry(0.19, 0.24), basic('#ffffff', { map: pharmaTex() }), g, [0, 0.13, 0.051]);
    const b = new THREE.Group(); b.position.set(0.16, 0, 0.04); b.rotation.y = -0.3; g.add(b);
    mesh(box(0.16, 0.05, 0.08, 0.004), T('#ffffff'), b, [0, 0.025, 0]); mesh(new THREE.PlaneGeometry(0.155, 0.048), basic('#ffffff', { map: pillTex(true) }), b, [0, 0.025, 0.0405]);
  },
  // assiette chaude : poulet rôti, purée, haricots (le vrai repas)
  hot_meal: (g) => {
    mesh(cyl(0.14, 0.12, 0.02, 28), T('#f8f8f4'), g, [0, 0.01, 0]); mesh(cyl(0.11, 0.11, 0.003, 28), T('#ececE4', { ov: false }), g, [0, 0.021, 0]);
    mesh(sph(0.05, 12, 8), T('#f2e6a8'), g, [-0.04, 0.03, 0.03], [0, 0, 0], [1, 0.45, 1]);
    const leg = new THREE.Group(); leg.position.set(0.04, 0.035, -0.01); leg.rotation.y = 0.6; g.add(leg);
    mesh(sph(0.045, 12, 8), T('#c8742a'), leg, [0, 0, 0], [0, 0, 0], [1.3, 0.7, 0.9]); mesh(cyl(0.008, 0.01, 0.06, 8), T('#f4ead8'), leg, [0.07, 0, 0], [0, 0, Math.PI / 2]);
    for (let i = 0; i < 7; i++) mesh(cyl(0.005, 0.005, 0.06, 6), T('#3a9a3a'), g, [-0.02 + (i % 4) * 0.012, 0.028, -0.06 + Math.floor(i / 4) * 0.01], [Math.PI / 2, 0, 0.3 * i]);
    for (let i = 0; i < 3; i++) mesh(sph(0.012, 6, 4), basic('#ffffff', { transparent: true, opacity: 0.35, depthWrite: false }), g, [-0.02 + i * 0.03, 0.09 + i * 0.03, 0]);   // fumée chaude
  },
};
export const PROP_ALIASES7 = {
  dernier_mot: 'last_note', messages_maman: 'phone_mom', lettre_hopital: 'hospital_letter', prise_de_sang: 'hospital_letter', mot_mere: 'last_note',
  sms_dette: 'phone_debt', dette: 'phone_debt', porte_monnaie_mamie: 'granny_purse', porte_monnaie: 'granny_purse', purse: 'granny_purse',
  medicaments: 'pill_box_empty', boite_medicaments: 'pill_box_empty', pain_trempe: 'bread_water', enveloppe_papi: 'funeral_envelope',
  chaine_or: 'gold_chain', pharmacie: 'pharmacy_bag', repas: 'hot_meal', assiette_chaude: 'hot_meal',
};
