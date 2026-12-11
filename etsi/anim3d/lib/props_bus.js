// Objets 3D de la série « Le bus de 8h15 » (10/12) : téléphone « appel terminé » (la police raccroche), radio de
// cuisine (VERGLAS D12), poignée d'urgence rouge, rétroviseur avec les yeux du chauffeur, deux mains qui se lâchent
// sous l'eau, vue du pare-brise sur le pont qui approche, bus scolaire jaune détaillé.
// Même convention que props.js : (g = groupe, label), posé sur y = 0, taille en mètres, primitives toon.
import { THREE, toon, basic, glow, mesh, box, cyl, sph, cap, canvasTex, tr } from './core.js';

const T = (c, o) => toon(c, o);
const F = 'Montserrat, DejaVu Sans';
const cache = new Map();
const tex = (key, w, h, draw) => { if (!cache.has(key)) cache.set(key, canvasTex(w, h, draw)); return cache.get(key); };

// écran : appel vers le 17 terminé (label « Nom|durée »)
const callTex = (label) => tex('call_' + label, 300, 600, (c, W, H) => {
  const [who, dur] = String(label || 'Police 17|00:09').split('|');
  const gr = c.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#2a3a5a'); gr.addColorStop(1, '#101626'); c.fillStyle = gr; c.fillRect(0, 0, W, H);
  c.fillStyle = '#5a6a8a'; c.beginPath(); c.arc(W / 2, 150, 58, 0, 7); c.fill();
  c.fillStyle = '#dfe6f4'; c.beginPath(); c.arc(W / 2, 135, 22, 0, 7); c.fill(); c.beginPath(); c.ellipse(W / 2, 192, 38, 26, 0, Math.PI, 0); c.fill();
  c.textAlign = 'center'; c.textBaseline = 'middle';
  c.fillStyle = '#ffffff'; c.font = `900 34px ${F}`; c.fillText(who || '', W / 2, 260);
  c.fillStyle = '#ff4a4a'; c.font = `900 30px ${F}`; c.fillText(tr('Appel terminé', 'Call ended'), W / 2, 312);
  c.fillStyle = '#b8c4dc'; c.font = `700 24px ${F}`; c.fillText(dur || '', W / 2, 352);
  c.fillStyle = '#e8302a'; c.beginPath(); c.arc(W / 2, H - 110, 44, 0, 7); c.fill();
  c.strokeStyle = '#ffffff'; c.lineWidth = 10; c.lineCap = 'round'; c.beginPath(); c.arc(W / 2, H - 96, 24, Math.PI * 1.15, Math.PI * 1.85); c.stroke();
});
// écran LCD de la radio
const radioTex = (label) => tex('radio_' + label, 256, 96, (c, W, H) => {
  c.fillStyle = '#1a2a1a'; c.fillRect(0, 0, W, H); c.fillStyle = '#8aff7a'; c.font = `900 34px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle';
  c.fillText(label || tr('VERGLAS D12', 'ICE ON D12'), W / 2, H / 2 + 2);
});
// les yeux du chauffeur dans le rétroviseur : sourcils bas, regard fixe, plis de sourire
const eyesTex = () => tex('eyes', 512, 160, (c, W, H) => {
  const gr = c.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#9aa6b8'); gr.addColorStop(1, '#6a768a'); c.fillStyle = gr; c.fillRect(0, 0, W, H);
  c.fillStyle = '#e8b890'; c.beginPath(); c.ellipse(W / 2, H * 0.62, W * 0.42, H * 0.62, 0, 0, 7); c.fill();
  for (const s of [-1, 1]) {
    const x = W / 2 + s * 92, y = H * 0.56;
    c.fillStyle = '#ffffff'; c.beginPath(); c.ellipse(x, y, 52, 24, 0, 0, 7); c.fill();
    c.fillStyle = '#3a2a1a'; c.beginPath(); c.arc(x - s * 6, y + 2, 19, 0, 7); c.fill();
    c.fillStyle = '#0a0a0a'; c.beginPath(); c.arc(x - s * 6, y + 2, 9, 0, 7); c.fill();
    c.fillStyle = '#ffffff'; c.beginPath(); c.arc(x - s * 6 + 6, y - 4, 4, 0, 7); c.fill();
    c.strokeStyle = '#1a1a1a'; c.lineWidth = 6; c.beginPath(); c.ellipse(x, y, 52, 24, 0, 0, 7); c.stroke();
    c.fillStyle = '#2a1a12'; c.beginPath(); c.moveTo(x - 62, y - 30 + (s > 0 ? 18 : 0)); c.lineTo(x + 62, y - 30 + (s > 0 ? 0 : 18)); c.lineTo(x + 58, y - 44 + (s > 0 ? 0 : 18)); c.lineTo(x - 58, y - 44 + (s > 0 ? 18 : 0)); c.fill();   // sourcils froncés vers le nez
    c.strokeStyle = '#a8705a'; c.lineWidth = 4; for (let k = 0; k < 3; k++) { c.beginPath(); c.moveTo(x + s * 56, y + 4 + k * 9); c.lineTo(x + s * 78, y + 12 + k * 12); c.stroke(); }   // pattes d'oie (il sourit)
  }
});
// vue du pare-brise : route givrée, pont à rambarde rouge et blanche, panneau D12, fleuve gris, ciel d'hiver
const windshieldTex = () => tex('windshield', 640, 360, (c, W, H) => {
  const sky = c.createLinearGradient(0, 0, 0, H * 0.55); sky.addColorStop(0, '#9fb4cc'); sky.addColorStop(1, '#dfe8f0'); c.fillStyle = sky; c.fillRect(0, 0, W, H);
  c.fillStyle = '#7a8a9a'; for (let i = 0; i < 9; i++) { const x = i * 80 - 20, h = 30 + (i * 37) % 40; c.fillRect(x, H * 0.5 - h, 60, h); }   // ville au loin
  c.fillStyle = '#5a6e84'; c.fillRect(0, H * 0.5, W, H * 0.5);   // fleuve
  c.fillStyle = 'rgba(255,255,255,0.25)'; for (let i = 0; i < 30; i++) c.fillRect((i * 97) % W, H * 0.55 + (i * 41) % (H * 0.4), 30, 2);
  // route qui file vers le pont (perspective)
  c.fillStyle = '#c8ccd4'; c.beginPath(); c.moveTo(W * 0.05, H); c.lineTo(W * 0.43, H * 0.5); c.lineTo(W * 0.57, H * 0.5); c.lineTo(W * 0.95, H); c.fill();
  c.fillStyle = '#e8f2fa'; for (let i = 0; i < 40; i++) c.fillRect(W * 0.2 + (i * 53) % (W * 0.6), H * 0.62 + (i * 29) % (H * 0.36), 14, 3);   // givre
  c.fillStyle = '#f4f4f4'; for (let i = 0; i < 5; i++) { const t = i / 5, y = H * 0.52 + t * t * H * 0.5, w = 3 + t * 14; c.fillRect(W / 2 - w / 2, y, w, 6 + t * 20); }
  // rambardes du pont rouge/blanc
  for (const s of [-1, 1]) { c.strokeStyle = '#d8302a'; c.lineWidth = 7; c.beginPath(); c.moveTo(W / 2 + s * W * 0.075, H * 0.5); c.lineTo(W / 2 + s * W * 0.47, H * 0.9); c.stroke();
    c.strokeStyle = '#ffffff'; c.lineWidth = 3; c.setLineDash([12, 12]); c.beginPath(); c.moveTo(W / 2 + s * W * 0.075, H * 0.49); c.lineTo(W / 2 + s * W * 0.47, H * 0.88); c.stroke(); c.setLineDash([]);
    for (let k = 0; k < 7; k++) { const t = k / 7; c.fillStyle = '#9a9aa4'; c.fillRect(W / 2 + s * W * (0.075 + t * 0.395) - 2, H * (0.5 + t * 0.4) - 18 * (0.3 + t), 4, 18 * (0.3 + t)); } }
  // panneau D12
  c.fillStyle = '#ffffff'; c.fillRect(W * 0.72, H * 0.3, 70, 40); c.strokeStyle = '#1a1a1a'; c.lineWidth = 3; c.strokeRect(W * 0.72, H * 0.3, 70, 40); c.fillStyle = '#e8b81a'; c.fillRect(W * 0.72 + 6, H * 0.3 + 6, 58, 28);
  c.fillStyle = '#1a1a1a'; c.font = `900 22px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('D12', W * 0.72 + 35, H * 0.3 + 21); c.fillRect(W * 0.72 + 33, H * 0.3 + 40, 4, 50);
});

function phoneBody(g, w, h, col) {
  mesh(box(w, h, 0.011, 0.012), T(col), g, [0, h / 2, 0]);
  mesh(box(w - 0.008, h - 0.008, 0.002, 0.008), T('#0a0a10', { ov: false }), g, [0, h / 2, 0.0055]);
}
function hand(g, skin, x, rot) {
  const h = new THREE.Group(); h.position.set(x, 0, 0); h.rotation.z = rot; g.add(h);
  mesh(box(0.09, 0.1, 0.03, 0.012), skin, h, [0, 0, 0]);
  for (let i = 0; i < 4; i++) mesh(cap(0.011, 0.05, 6, 8), skin, h, [-0.03 + i * 0.02, 0.075 + (i === 1 || i === 2 ? 0.008 : 0), 0]);
  mesh(cap(0.012, 0.035, 6, 8), skin, h, [Math.sign(-x) * 0.05, 0.01, 0.005], [0, 0, Math.sign(x) * 0.9]);
  mesh(box(0.08, 0.12, 0.035, 0.012), T(x < 0 ? '#d8302a' : '#3a6ad8'), h, [0, -0.1, 0]);   // manches : veste rouge (toi), bleue (Lila)
  return h;
}

export const PROPS_BUS = {
  // téléphone : « Police 17 — Appel terminé » (label « Nom|durée »)
  call_ended: (g, label) => { phoneBody(g, 0.078, 0.16, '#1a1a1e'); mesh(new THREE.PlaneGeometry(0.068, 0.15), glow('#ffffff', { map: callTex(label) }), g, [0, 0.08, 0.0068]); },
  // radio de cuisine rétro, écran vert « VERGLAS D12 », antenne, haut-parleur
  kitchen_radio: (g, label) => {
    mesh(box(0.3, 0.17, 0.1, 0.02), T('#c84a3a'), g, [0, 0.085, 0]);
    mesh(new THREE.CircleGeometry(0.055, 24), T('#3a2a2a'), g, [-0.08, 0.085, 0.051]);
    for (let i = 0; i < 4; i++) mesh(box(0.08, 0.004, 0.002), T('#1a1a1a'), g, [-0.08, 0.06 + i * 0.016, 0.053]);
    mesh(new THREE.PlaneGeometry(0.13, 0.05), glow('#ffffff', { map: radioTex(label) }), g, [0.06, 0.11, 0.051]);
    for (const x of [0.03, 0.09]) mesh(cyl(0.012, 0.012, 0.015, 14), T('#e8e4dc'), g, [x, 0.05, 0.055], [Math.PI / 2, 0, 0]);
    mesh(cyl(0.004, 0.004, 0.26, 6), T('#c8ccd6'), g, [0.12, 0.28, -0.02], [0, 0, -0.4]);
    g.userData.bigScale = 1.3;
  },
  // poignée d'urgence rouge sur plaque jaune « URGENCE »
  emergency_handle: (g) => {
    mesh(box(0.24, 0.3, 0.02, 0.01), T('#f2c12e'), g, [0, 0.15, 0]);
    const lab = canvasTex(256, 64, (c, W, H) => { c.fillStyle = '#f2c12e'; c.fillRect(0, 0, W, H); c.fillStyle = '#1a1a1a'; c.font = `900 40px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(tr('URGENCE', 'EMERGENCY'), W / 2, H / 2 + 2); });
    mesh(new THREE.PlaneGeometry(0.2, 0.05), basic('#ffffff', { map: lab }), g, [0, 0.265, 0.011]);
    mesh(box(0.04, 0.12, 0.05, 0.01), T('#5a5a64'), g, [0, 0.13, 0.03]);
    mesh(box(0.16, 0.04, 0.05, 0.015), T('#e8262a'), g, [0, 0.07, 0.07], [0.5, 0, 0]);
    g.userData.bigScale = 1.2;
  },
  // rétroviseur intérieur : les yeux du chauffeur qui te fixent et sourient
  rearview_eyes: (g) => {
    mesh(box(0.5, 0.17, 0.04, 0.05), T('#1a1a1e'), g, [0, 0.3, 0]);
    mesh(new THREE.PlaneGeometry(0.46, 0.14), basic('#ffffff', { map: eyesTex() }), g, [0, 0.3, 0.021]);
    mesh(cyl(0.012, 0.012, 0.2, 8), T('#2a2a30'), g, [0, 0.42, -0.02]);
    g.userData.bigScale = 1.1; g.userData.bigSwing = 0.05;
  },
  // deux mains qui se lâchent sous l'eau (souvenir de l'accident) : bulles, eau bleue sombre
  hands_water: (g) => {
    mesh(new THREE.PlaneGeometry(0.9, 0.7), basic('#1a4a6a'), g, [0, 0.2, -0.05]);
    for (let i = 0; i < 6; i++) mesh(new THREE.PlaneGeometry(0.7, 0.01), basic('#5ab0d8', { transparent: true, opacity: 0.35 }), g, [0, 0.0 + i * 0.08, -0.04], [0, 0, 0.05 * Math.sin(i)]);
    const skin = T('#f0c8a0');
    hand(g, skin, -0.1, -0.5); hand(g, skin, 0.12, 0.55);
    for (let i = 0; i < 12; i++) mesh(sph(0.006 + (i % 3) * 0.004, 8, 6), basic('#bfe8ff', { transparent: true, opacity: 0.7 }), g, [-0.2 + (i * 0.037) % 0.4, 0.08 + (i * 0.061) % 0.32, 0.03]);
    g.userData.bigSwing = 0.08; g.userData.bigScale = 1.5;
  },
  // pare-brise du bus vu de l'intérieur : montants, essuie-glaces, tableau de bord, volant, le pont qui approche
  windshield_bridge: (g) => {
    mesh(new THREE.PlaneGeometry(0.64, 0.36), basic('#ffffff', { map: windshieldTex() }), g, [0, 0.28, -0.01]);
    for (const x of [-0.33, 0.33]) mesh(box(0.03, 0.4, 0.03), T('#2a2a30'), g, [x, 0.28, 0]);
    mesh(box(0.7, 0.03, 0.03), T('#2a2a30'), g, [0, 0.47, 0]);
    for (const x of [-0.12, 0.16]) mesh(box(0.2, 0.006, 0.006), T('#1a1a1a'), g, [x, 0.14, 0.01], [0, 0, 0.5]);
    mesh(box(0.72, 0.1, 0.12, 0.02), T('#34343d'), g, [0, 0.05, 0.05]);
    mesh(new THREE.TorusGeometry(0.1, 0.014, 8, 28), T('#1a1a1e'), g, [-0.16, 0.12, 0.12], [-0.6, 0, 0]);
    mesh(box(0.08, 0.04, 0.01), glow('#8aff7a'), g, [0.12, 0.08, 0.111]);
    g.userData.bigScale = 1.15; g.userData.bigSwing = 0.06;
  },
  // bus scolaire jaune détaillé (taille réelle, ~9 m) : vitres avec silhouettes d'élèves, bandeau TRANSPORT SCOLAIRE
  school_bus: (g) => {
    const y = T('#f2c12e');
    mesh(box(9, 2.6, 2.5, 0.25), y, g, [0, 1.6, 0]); mesh(box(9.02, 0.3, 2.52), T('#1a1a1a'), g, [0, 0.45, 0]);
    mesh(box(1.4, 1.4, 2.4, 0.2), y, g, [5.0, 1.1, 0]);   // capot
    for (const s of [-1, 1]) for (let i = 0; i < 6; i++) { mesh(box(1.1, 0.8, 0.02), basic('#9fd0ff'), g, [-3.6 + i * 1.4, 2.25, s * 1.26]); if (i % 2 === 0) mesh(sph(0.22, 10, 8), T('#3a2a2a'), g, [-3.5 + i * 1.4, 2.1, s * 1.2]); }
    mesh(box(0.02, 1.0, 2.1), basic('#9fd0ff'), g, [4.51, 2.3, 0]);
    for (const x of [-3, 3.6]) for (const z of [-1.2, 1.2]) mesh(cyl(0.48, 0.48, 0.32, 20), T('#1a1a22'), g, [x, 0.48, z], [Math.PI / 2, 0, 0]);
    const lab = canvasTex(512, 64, (c, W, H) => { c.fillStyle = '#1a1a1a'; c.fillRect(0, 0, W, H); c.fillStyle = '#f2c12e'; c.font = `900 40px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(tr('TRANSPORT SCOLAIRE', 'SCHOOL BUS'), W / 2, H / 2 + 2); });
    mesh(new THREE.PlaneGeometry(5, 0.6), basic('#ffffff', { map: lab }), g, [0, 1.15, 1.26]);
    for (const z of [-0.9, 0.9]) mesh(sph(0.16, 12, 10), glow('#fff2b0'), g, [5.72, 1.2, z]);
  },
};
export const PROP_ALIASES_BUS = {
  appel_termine: 'call_ended', radio: 'kitchen_radio', poignee_urgence: 'emergency_handle', retroviseur: 'rearview_eyes',
  mains_eau: 'hands_water', pare_brise: 'windshield_bridge', bus_scolaire: 'school_bus',
};

// ---- « QI infini » partie 2 (11/12) : appel entrant « Nathalie », GPS qui tourne vers la forêt, semelle givrée taille 43 ----
const incomingTex = (label) => tex('in_' + label, 300, 600, (c, W, H) => {
  const [who, sub] = String(label || 'Nathalie|mobile').split('|');
  const gr = c.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#1a2a4a'); gr.addColorStop(1, '#0a0e1a'); c.fillStyle = gr; c.fillRect(0, 0, W, H);
  c.textAlign = 'center'; c.textBaseline = 'middle';
  c.fillStyle = '#b8c4dc'; c.font = `700 22px ${F}`; c.fillText(tr('Appel entrant', 'Incoming call'), W / 2, 90);
  c.fillStyle = '#ffffff'; c.font = `900 44px ${F}`; c.fillText(who || '', W / 2, 150);
  c.fillStyle = '#b8c4dc'; c.font = `600 20px ${F}`; c.fillText(sub || '', W / 2, 190);
  c.fillStyle = '#e8b0a0'; c.beginPath(); c.arc(W / 2, 300, 62, 0, 7); c.fill(); c.fillStyle = '#5a3a2a'; c.beginPath(); c.arc(W / 2, 270, 50, Math.PI, 0); c.fill();
  for (const [x, col] of [[W * 0.28, '#e8302a'], [W * 0.72, '#2ac84a']]) { c.fillStyle = col; c.beginPath(); c.arc(x, H - 100, 40, 0, 7); c.fill(); }
});
const gpsTex = () => tex('gps', 400, 300, (c, W, H) => {
  c.fillStyle = '#e8eef4'; c.fillRect(0, 0, W, H);
  c.fillStyle = '#3a8a3a'; c.fillRect(W * 0.62, 0, W * 0.38, H * 0.75);
  c.strokeStyle = '#ffffff'; c.lineWidth = 26; c.beginPath(); c.moveTo(W * 0.45, H); c.lineTo(W * 0.45, H * 0.45); c.lineTo(W * 0.0, H * 0.45); c.stroke(); c.beginPath(); c.moveTo(W * 0.45, H * 0.45); c.lineTo(W, H * 0.45); c.stroke();
  c.strokeStyle = '#2a7aff'; c.lineWidth = 16; c.beginPath(); c.moveTo(W * 0.45, H); c.lineTo(W * 0.45, H * 0.45); c.lineTo(W * 0.95, H * 0.45); c.stroke();
  c.fillStyle = '#1a1a1a'; c.font = `900 30px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle';
  c.fillText(tr('FORÊT', 'FOREST'), W * 0.82, H * 0.22); c.fillStyle = '#5a5a66'; c.font = `800 22px ${F}`; c.fillText(tr('Commissariat', 'Police station'), W * 0.2, H * 0.32);
  c.fillStyle = '#2a7aff'; c.fillRect(0, H - 56, W, 56); c.fillStyle = '#ffffff'; c.font = `900 30px ${F}`; c.fillText(tr('→ À DROITE', '→ TURN RIGHT'), W / 2, H - 28);
});
const soleTex = () => tex('sole43', 256, 512, (c, W, H) => {
  c.fillStyle = '#2a2a30'; c.beginPath(); c.ellipse(W / 2, H * 0.3, W * 0.42, H * 0.26, 0, 0, 7); c.fill(); c.beginPath(); c.ellipse(W / 2, H * 0.78, W * 0.34, H * 0.19, 0, 0, 7); c.fill(); c.fillRect(W * 0.2, H * 0.3, W * 0.6, H * 0.45);
  c.strokeStyle = '#5a5a66'; c.lineWidth = 8; for (let y = 60; y < H - 30; y += 34) { c.beginPath(); c.moveTo(W * 0.18, y); c.lineTo(W * 0.82, y + 10); c.stroke(); }
  c.fillStyle = 'rgba(220,244,255,0.85)'; for (let i = 0; i < 70; i++) c.fillRect((i * 53) % W, (i * 97) % H, 6, 3);
  c.fillStyle = '#ffffff'; c.font = `900 70px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('43', W / 2, H * 0.55);
});
Object.assign(PROPS_BUS, {
  call_incoming: (g, label) => { phoneBody(g, 0.078, 0.16, '#1a1a1e'); mesh(new THREE.PlaneGeometry(0.068, 0.15), glow('#ffffff', { map: incomingTex(label) }), g, [0, 0.08, 0.0068]); },
  gps_forest: (g) => { mesh(box(0.42, 0.32, 0.03, 0.02), T('#1a1a1e'), g, [0, 0.18, 0]); mesh(new THREE.PlaneGeometry(0.38, 0.28), glow('#ffffff', { map: gpsTex() }), g, [0, 0.18, 0.016]); g.userData.bigScale = 1.2; g.userData.bigSwing = 0.05; },
  boot_sole_43: (g) => { mesh(new THREE.PlaneGeometry(0.16, 0.32), basic('#ffffff', { map: soleTex(), transparent: true }), g, [0, 0.17, 0]); mesh(box(0.15, 0.06, 0.3, 0.02), T('#3a3a44'), g, [0, 0.17, -0.04], [Math.PI / 2, 0, 0]); g.userData.bigScale = 1.4; g.userData.bigSwing = 0.1; },
});
Object.assign(PROP_ALIASES_BUS, { appel_entrant: 'call_incoming', gps: 'gps_forest', semelle: 'boot_sole_43' });

// ---- « Pause le monde » (11/12) : berline rouge lisible (l'objet « car » ressemble à un canapé) ----
Object.assign(PROPS_BUS, {
  sedan: (g) => {
    const red = T('#d8302a'), dark = T('#1a1a22'), glass = basic('#9fd0ff');
    mesh(box(1.8, 0.62, 4.0, 0.18), red, g, [0, 0.62, 0]);
    mesh(box(1.6, 0.55, 2.0, 0.2), red, g, [0, 1.18, -0.25]);
    mesh(box(1.5, 0.45, 0.02), glass, g, [0, 1.2, 0.76], [-0.35, 0, 0]);
    mesh(box(1.5, 0.4, 0.02), glass, g, [0, 1.2, -1.26], [0.35, 0, 0]);
    for (const s of [-1, 1]) { mesh(box(0.02, 0.38, 0.8), glass, g, [s * 0.81, 1.2, 0.2]); mesh(box(0.02, 0.38, 0.8), glass, g, [s * 0.81, 1.2, -0.7]); }
    for (const x of [-0.85, 0.85]) for (const z of [-1.3, 1.3]) { mesh(cyl(0.36, 0.36, 0.26, 20), dark, g, [x, 0.36, z], [0, 0, Math.PI / 2]); mesh(cyl(0.18, 0.18, 0.27, 12), T('#c8ccd6'), g, [x, 0.36, z], [0, 0, Math.PI / 2]); }
    for (const x of [-0.6, 0.6]) mesh(sph(0.14, 12, 10), glow('#fff6c8'), g, [x, 0.72, 2.0]);
    mesh(box(1.2, 0.18, 0.04), T('#e8e8ee'), g, [0, 0.5, 2.01]);
  },
});
Object.assign(PROP_ALIASES_BUS, { berline: 'sedan', voiture_rouge: 'sedan' });
