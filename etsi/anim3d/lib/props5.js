// Objets 3D ajoutés pour la série « Tu te réveilles dans le corps de… », ép. 1 le collégien harcelé (02/12) :
// téléphone aux messages de menace, table gravée « LUCAS LE BOLOSS », bras couvert de bleus, mot pour maman jamais donné,
// téléphone qui filme dans les toilettes, verrou de cabine, casier cabossé. Fusionnés dans PROPS (props.js).
// Même convention : (g = groupe, label), posé sur y = 0, taille réelle en mètres, primitives toon détaillées.
import { THREE, toon, basic, glow, mesh, box, cyl, sph, cap, canvasTex, tr } from './core.js';

const T = (c, o) => toon(c, o);
const texCache = new Map();
const tex = (key, w, h, draw) => { if (!texCache.has(key)) texCache.set(key, canvasTex(w, h, draw)); return texCache.get(key); };
const F = 'Montserrat, DejaVu Sans';

function phoneBody(g, w = 0.078, h = 0.16, col = '#2a3a5a') {
  mesh(box(w, h, 0.011, 0.012), T(col), g, [0, h / 2, 0]);
  mesh(box(w - 0.008, h - 0.008, 0.002, 0.008), T('#0a0a10', { ov: false }), g, [0, h / 2, 0.0055]);
  mesh(cyl(0.0035, 0.0035, 0.002, 10), T('#3a3a44', { ov: false }), g, [0, h - 0.008, 0.0065], [Math.PI / 2, 0, 0]);
  mesh(box(0.003, 0.02, 0.004), T('#3a3a44'), g, [w / 2 + 0.001, h * 0.7, 0]);
}

// écran : groupe « 6ème B 😂 », 47 messages non lus, menaces en bulles rouges/grises, dernier : « Toilettes. 10h. Viens seul. »
const threatsTex = () => tex('threats', 300, 600, (c, W, H) => {
  c.fillStyle = '#10141c'; c.fillRect(0, 0, W, H);
  c.fillStyle = '#1c2230'; c.fillRect(0, 0, W, 78);
  c.fillStyle = '#e8302a'; c.beginPath(); c.arc(36, 39, 22, 0, 7); c.fill();
  c.fillStyle = '#fff'; c.font = `900 20px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('47', 36, 40);
  c.textAlign = 'left'; c.font = `800 21px ${F}`; c.fillText(tr('6ème B', 'Year 7 B'), 68, 30);
  c.fillStyle = '#8a92a8'; c.font = `600 15px ${F}`; c.fillText(tr('Dylan, Kevin, Sami…', 'Dylan, Kevin, Sami…'), 68, 54);
  const msgs = tr([
    ['Dylan', 'lucas le boloss mdr'], ['Kevin', 'personne t\'aime frère'], ['Sami', 'regardez sa tête'],
    ['Dylan', 'demain tu payes'], ['Kevin', 'pleure pas ce soir'],
  ], [
    ['Dylan', 'lucas the loser lol'], ['Kevin', 'nobody likes u bro'], ['Sami', 'look at his face'],
    ['Dylan', 'tomorrow u pay'], ['Kevin', 'dont cry tonight'],
  ]);
  let y = 100;
  for (const [who, txt] of msgs) {
    c.fillStyle = '#2a3042'; c.beginPath(); c.roundRect(12, y, 230, 58, 14); c.fill();
    c.fillStyle = who === 'Dylan' ? '#ff6a4a' : who === 'Kevin' ? '#5ad1ff' : '#f2c12e'; c.font = `800 14px ${F}`; c.fillText(who, 24, y + 17);
    c.fillStyle = '#f4f4f8'; c.font = `600 17px ${F}`; c.fillText(txt, 24, y + 41); y += 68;
  }
  // dernier message, en grand et en rouge
  c.fillStyle = '#c8202a'; c.beginPath(); c.roundRect(12, y + 4, 276, 126, 16); c.fill();
  c.fillStyle = '#ffd0c8'; c.font = `800 15px ${F}`; c.fillText('Dylan', 26, y + 24);
  c.fillStyle = '#ffffff'; c.font = `900 30px ${F}`;
  tr(['Toilettes. 10h.', 'Viens seul.'], ['Toilets. 10am.', 'Come alone.']).forEach((l, i) => c.fillText(l, 26, y + 60 + i * 38));
});
// table du collège vue de près : bois clair, gravure « LUCAS LE BOLOSS » + dessin moqueur, chewing-gum, rayures
const deskTex = () => tex('desk_carved', 520, 340, (c, W, H) => {
  c.fillStyle = '#d8b07a'; c.fillRect(0, 0, W, H);
  for (let i = 0; i < 26; i++) { c.strokeStyle = `rgba(140,96,50,${0.18 + (i % 4) * 0.06})`; c.lineWidth = 2 + (i % 3); c.beginPath(); c.moveTo(0, i * 14 + 4); c.bezierCurveTo(W * 0.3, i * 14 + 10, W * 0.6, i * 14 - 6, W, i * 14 + 6); c.stroke(); }
  const carve = (txt, x, y, size, rot) => { c.save(); c.translate(x, y); c.rotate(rot); c.font = `900 ${size}px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle';
    c.lineWidth = 7; c.strokeStyle = '#5a3818'; c.strokeText(txt, 0, 0); c.lineWidth = 3; c.strokeStyle = '#f0d4a8'; c.strokeText(txt, 2, 2); c.fillStyle = '#7a4c22'; c.fillText(txt, 0, 0); c.restore(); };
  carve('LUCAS', W / 2, 110, 74, -0.05); carve(tr('LE BOLOSS', 'THE LOSER'), W / 2 + 6, 196, 66, 0.04);
  // petit bonhomme qui pleure + flèche
  c.strokeStyle = '#5a3818'; c.lineWidth = 5; c.beginPath(); c.arc(440, 270, 26, 0, 7); c.stroke();
  for (const s of [-1, 1]) { c.beginPath(); c.moveTo(440 + s * 10, 262); c.lineTo(440 + s * 10, 290); c.stroke(); }
  c.beginPath(); c.moveTo(370, 280); c.lineTo(410, 272); c.stroke(); c.beginPath(); c.moveTo(398, 262); c.lineTo(410, 272); c.lineTo(400, 284); c.stroke();
  c.fillStyle = '#f07aa8'; c.beginPath(); c.ellipse(70, 280, 22, 16, 0.3, 0, 7); c.fill();   // chewing-gum collé
  c.strokeStyle = 'rgba(90,56,24,0.6)'; c.lineWidth = 2; for (let i = 0; i < 6; i++) { c.beginPath(); c.moveTo(20 + i * 40, 20 + i * 5); c.lineTo(80 + i * 40, 40 + i * 3); c.stroke(); }
});
// mot plié jamais donné, écriture d'enfant
const momNoteTex = () => tex('mom_note', 320, 260, (c, W, H) => {
  c.fillStyle = '#fdfdf6'; c.fillRect(0, 0, W, H);
  c.strokeStyle = '#a8c8ef'; c.lineWidth = 2; for (let y = 50; y < H; y += 44) { c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); }
  c.strokeStyle = '#ef8a8a'; c.beginPath(); c.moveTo(30, 0); c.lineTo(30, H); c.stroke();
  c.fillStyle = '#2a3a8a'; c.font = `italic 700 34px ${F}`; c.textAlign = 'left'; c.textBaseline = 'alphabetic';
  tr(['Maman,', 'je veux plus', 'y aller.'], ['Mom,', "I don't want", 'to go anymore.']).forEach((l, i) => c.fillText(l, 42, 42 + i * 44));
  c.fillStyle = 'rgba(80,120,200,0.35)'; for (const [x, y, r] of [[230, 150, 16], [120, 200, 11]]) { c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); }   // larmes sur l'encre
  c.fillStyle = '#d8302a'; c.font = `900 34px ${F}`; c.fillText('♥', 250, 228);
});
// écran : on filme en douce depuis la poche, les trois silhouettes dans les toilettes, REC
const recToiletsTex = () => tex('rec_toilets', 600, 300, (c, W, H) => {
  c.fillStyle = '#8fb8a8'; c.fillRect(0, 0, W, H);
  for (let x = 0; x < W; x += 40) for (let y = 0; y < H * 0.7; y += 40) { c.strokeStyle = 'rgba(255,255,255,0.35)'; c.strokeRect(x, y, 40, 40); }
  c.fillStyle = '#c8ccd0'; c.fillRect(0, H * 0.7, W, H * 0.3);
  for (const [x, col, hc] of [[W * 0.32, '#c8302a', '#1a1a1a'], [W * 0.5, '#2f8a4a', '#1a1a1a'], [W * 0.68, '#7a7a84', '#e8c23a']]) {
    c.fillStyle = col; c.fillRect(x - 26, H * 0.42, 52, 110); c.fillStyle = '#f0c8a8'; c.beginPath(); c.arc(x, H * 0.33, 30, 0, 7); c.fill();
    c.fillStyle = hc; c.beginPath(); c.arc(x, H * 0.3, 30, Math.PI, 0); c.fill();
  }
  c.strokeStyle = 'rgba(255,255,255,0.95)'; c.lineWidth = 4;
  for (const [x, y, sx, sy] of [[20, 20, 1, 1], [W - 20, 20, -1, 1], [20, H - 20, 1, -1], [W - 20, H - 20, -1, -1]]) { c.beginPath(); c.moveTo(x, y + sy * 34); c.lineTo(x, y); c.lineTo(x + sx * 34, y); c.stroke(); }
  c.fillStyle = '#ff2a2a'; c.beginPath(); c.arc(48, 52, 13, 0, 7); c.fill();
  c.fillStyle = '#fff'; c.font = `900 30px ${F}`; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillText('REC  00:12', 72, 53);
});
// peau du bras avec des bleus violets, jaunes (anciens) et rouges (récents)
const bruiseArmTex = () => tex('arm_bruises', 512, 160, (c, W, H) => {
  c.fillStyle = '#f6d2b0'; c.fillRect(0, 0, W, H);
  const blot = (x, y, r0, inner, outer) => { const r = r0 * 1.35; const gr = c.createRadialGradient(x, y, 2, x, y, r); gr.addColorStop(0, inner); gr.addColorStop(0.6, outer); gr.addColorStop(1, 'rgba(246,210,176,0)'); c.fillStyle = gr; c.beginPath(); c.ellipse(x, y, r * 1.3, r * 0.8, 0.3, 0, 7); c.fill(); c.fillStyle = inner; c.beginPath(); c.ellipse(x, y, r * 0.45, r * 0.3, 0.3, 0, 7); c.fill(); };
  const cols = [['rgba(110,50,150,0.95)', 'rgba(150,90,170,0.6)'], ['rgba(185,165,50,0.9)', 'rgba(170,160,90,0.45)'], ['rgba(205,55,60,0.9)', 'rgba(210,110,110,0.5)']];
  for (let i = 0; i < 12; i++) { const [a1, a2] = cols[i % 3]; blot(i * 43 + 20, 30 + (i * 53) % 100, 16 + (i % 4) * 4, a1, a2); }   // vieux (jaunes), violets, tout neufs (rouges), tout autour du bras
  // marques de doigts (on l'a serré fort)
  for (let i = 0; i < 4; i++) { c.fillStyle = 'rgba(140,60,90,0.55)'; c.beginPath(); c.ellipse(120 + i * 26, 128, 9, 16, 0.2, 0, 7); c.fill(); }
});

export const PROPS5 = {
  // téléphone, écran = groupe de classe avec les menaces (« Toilettes. 10h. Viens seul. »)
  phone_threats: (g) => { g.userData.bigScale = 2.3; g.userData.bigSwing = 0.12; g.userData.bigDrop = 0.35; phoneBody(g); mesh(new THREE.PlaneGeometry(0.068, 0.15), glow('#ffffff', { map: threatsTex() }), g, [0, 0.08, 0.0068]);
    mesh(sph(0.0028, 8, 6), glow('#ff3a2a'), g, [0.03, 0.152, 0.007]); },   // voyant de notification
  // dessus de table de collège avec la gravure (posé à plat ; redressé face caméra en « big »)
  desk_carved: (g) => {
    mesh(box(0.52, 0.03, 0.34, 0.01), T('#b88a52'), g, [0, 0.015, 0]);
    mesh(new THREE.PlaneGeometry(0.5, 0.326), basic('#ffffff', { map: deskTex() }), g, [0, 0.031, 0], [-Math.PI / 2, 0, 0]);
    mesh(box(0.14, 0.012, 0.025, 0.005), T('#2f6bd8'), g, [0.19, 0.04, 0.14], [0, 0.4, 0]); mesh(cyl(0.004, 0.0, 0.02, 8), T('#1a1a22'), g, [0.12, 0.04, 0.17], [0, 0, Math.PI / 2]);   // compas posé
  },
  // avant-bras d'enfant, manche du sweat remontée, couvert de bleus (vieux jaunes, violets, tout neufs rouges)
  arm_bruises: (g) => {
    g.userData.bigScale = 1.25; g.userData.bigSwing = 0.15;
    const a = new THREE.Group(); a.position.set(0, 0.06, 0); a.rotation.z = Math.PI / 2; g.add(a);
    const skin = basic('#ffffff', { map: bruiseArmTex() });
    const geo = new THREE.CylinderGeometry(0.042, 0.05, 0.3, 28, 1, true); mesh(geo, skin, a, [0, 0, 0], [0, Math.PI, 0]);
    mesh(sph(0.042, 16, 12), T('#f6d2b0'), a, [0, -0.15, 0]);
    // main (paume + doigts)
    mesh(box(0.08, 0.06, 0.03, 0.012), T('#f6d2b0'), a, [0, -0.2, 0]);
    for (let i = 0; i < 4; i++) mesh(cap(0.009, 0.035, 4, 8), T('#f6d2b0'), a, [-0.027 + i * 0.018, -0.25, 0]);
    mesh(cap(0.01, 0.03, 4, 8), T('#f6d2b0'), a, [0.045, -0.2, 0.012], [0, 0, -0.7]);
    // manche du sweat gris-bleu retroussée (bourrelets)
    for (let i = 0; i < 3; i++) mesh(new THREE.TorusGeometry(0.058 + i * 0.002, 0.018, 8, 22), T('#5a6a8a'), a, [0, 0.16 + i * 0.025, 0], [Math.PI / 2, 0, 0]);
    mesh(cyl(0.062, 0.066, 0.12, 22), T('#5a6a8a'), a, [0, 0.25, 0]);
  },
  // mot plié pour maman, jamais donné (posé à plat ; redressé en « big »)
  mom_note: (g) => {
    mesh(box(0.16, 0.002, 0.13), T('#fdfdf6', { ov: false }), g, [0, 0.001, 0]);
    mesh(new THREE.PlaneGeometry(0.16, 0.13), basic('#ffffff', { map: momNoteTex() }), g, [0, 0.0025, 0], [-Math.PI / 2, 0, 0]);
    mesh(box(0.002, 0.003, 0.125), T('#d8d4c4', { ov: false }), g, [0, 0.004, 0]);   // pli
  },
  // téléphone dans la poche qui filme en douce (écran : les trois dans les toilettes, REC)
  phone_rec_toilets: (g) => {
    g.userData.bigScale = 2.0; g.userData.bigSwing = 0.12;
    const p = new THREE.Group(); p.position.set(0, 0.045, 0); p.rotation.z = Math.PI / 2; g.add(p);
    mesh(box(0.08, 0.165, 0.012, 0.012), T('#2a3a5a'), p, [0, 0, 0]);
    mesh(new THREE.PlaneGeometry(0.152, 0.07), glow('#ffffff', { map: recToiletsTex() }), g, [0, 0.045, 0.0068]);
    mesh(sph(0.006, 8, 6), glow('#ff2a2a'), g, [-0.068, 0.075, 0.007]);
  },
  // casier de collège cabossé (là où on te plaque)
  locker_dented: (g) => {
    mesh(box(0.5, 1.8, 0.45, 0.02), T('#3a7ad8'), g, [0, 0.9, 0]);
    for (let i = 0; i < 4; i++) mesh(box(0.3, 0.012, 0.01), T('#1a1a22', { ov: false }), g, [0, 1.5 + i * 0.03, 0.226]);
    mesh(box(0.04, 0.12, 0.03), T('#c8ccd4'), g, [0.18, 1.0, 0.235]);
    mesh(sph(0.12, 12, 8), T('#2f62b0'), g, [-0.05, 1.25, 0.2], [0, 0, 0], [1, 1, 0.25]);   // bosse
  },
};
export const PROP_ALIASES5 = {
  menaces: 'phone_threats', messages: 'phone_threats', threats: 'phone_threats', table_gravee: 'desk_carved', gravure: 'desk_carved',
  bleus: 'arm_bruises', bruises: 'arm_bruises', bras: 'arm_bruises', mot_maman: 'mom_note', lettre_maman: 'mom_note',
  filme_toilettes: 'phone_rec_toilets', casier: 'locker_dented', locker: 'locker_dented',
};
