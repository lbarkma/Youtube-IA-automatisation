// Objets 3D ajoutés pour « Le monstre », partie 2 (01/12) : ménage, douche à l'eau noire, rasage, dessin « PAPA »,
// dernière tomate, assiette vide, carnet de dettes, serpillière. Fusionnés dans PROPS (props.js).
// Même convention : (g = groupe, label), posé sur y = 0, taille réelle en mètres, primitives toon détaillées.
import { THREE, toon, basic, glow, mesh, box, cyl, sph, cap, canvasTex, tr } from './core.js';

const T = (c, o) => toon(c, o);
const texCache = new Map();
const tex = (key, w, h, draw) => { if (!texCache.has(key)) texCache.set(key, canvasTex(w, h, draw)); return texCache.get(key); };
const F = 'Montserrat, DejaVu Sans';

// dessin d'enfant aux feutres : un monstre noir à cornes « PAPA », maman et la petite qui pleurent, soleil barré
const drawingTex = () => tex('kid_drawing', 420, 300, (c, W, H) => {
  c.fillStyle = '#fdfcf6'; c.fillRect(0, 0, W, H);
  c.lineCap = 'round'; c.lineJoin = 'round';
  // soleil gribouillé
  c.strokeStyle = '#f2b81e'; c.lineWidth = 5; c.beginPath(); c.arc(370, 46, 22, 0, 7); c.stroke();
  for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; c.beginPath(); c.moveTo(370 + Math.cos(a) * 30, 46 + Math.sin(a) * 30); c.lineTo(370 + Math.cos(a) * 42, 46 + Math.sin(a) * 42); c.stroke(); }
  // sol vert
  c.strokeStyle = '#3aa84a'; c.lineWidth = 6; c.beginPath(); c.moveTo(10, 272); for (let x = 10; x < W; x += 20) c.lineTo(x + 10, 268 + Math.sin(x) * 4); c.stroke();
  // le monstre : gros corps noir gribouillé, cornes rouges, yeux rouges, dents
  c.fillStyle = '#1a1a1e'; c.beginPath(); c.ellipse(130, 170, 62, 90, 0, 0, 7); c.fill();
  c.strokeStyle = '#1a1a1e'; c.lineWidth = 9; for (const [x1, y1, x2, y2] of [[80, 160, 30, 120], [180, 160, 228, 118], [105, 250, 95, 268], [155, 250, 165, 268]]) { c.beginPath(); c.moveTo(x1, y1); c.lineTo(x2, y2); c.stroke(); }
  c.fillStyle = '#d8302a'; for (const s of [-1, 1]) { c.beginPath(); c.moveTo(130 + s * 22, 92); c.lineTo(130 + s * 44, 50); c.lineTo(130 + s * 40, 98); c.fill(); }
  c.fillStyle = '#ff3a2a'; for (const s of [-1, 1]) { c.beginPath(); c.arc(130 + s * 20, 128, 9, 0, 7); c.fill(); }
  c.fillStyle = '#ffffff'; c.beginPath(); c.moveTo(102, 160); for (let i = 0; i <= 6; i++) c.lineTo(102 + i * 9.3, 160 + (i % 2 ? 14 : 0)); c.lineTo(158, 160); c.fill();
  // bouteille dans sa main
  c.fillStyle = '#2f7a3a'; c.fillRect(20, 102, 16, 34); c.fillRect(24, 90, 8, 14);
  // maman et la petite (bonshommes bâtons) qui pleurent
  const stick = (x, y, s, col, hair) => {
    c.strokeStyle = col; c.lineWidth = 5; c.beginPath(); c.arc(x, y, 16 * s, 0, 7); c.stroke();
    c.beginPath(); c.moveTo(x, y + 16 * s); c.lineTo(x, y + 60 * s); c.moveTo(x - 24 * s, y + 34 * s); c.lineTo(x + 24 * s, y + 34 * s);
    c.moveTo(x, y + 60 * s); c.lineTo(x - 16 * s, y + 90 * s); c.moveTo(x, y + 60 * s); c.lineTo(x + 16 * s, y + 90 * s); c.stroke();
    c.strokeStyle = hair; c.lineWidth = 4; c.beginPath(); c.moveTo(x - 16 * s, y - 4 * s); c.quadraticCurveTo(x, y - 26 * s, x + 16 * s, y - 4 * s); c.stroke();
    c.fillStyle = '#3a8aff'; for (const sx of [-1, 1]) { c.beginPath(); c.ellipse(x + sx * 7 * s, y + 8 * s, 3, 7, 0, 0, 7); c.fill(); }
    c.strokeStyle = col; c.lineWidth = 3; c.beginPath(); c.arc(x, y + 11 * s, 6 * s, Math.PI * 1.15, Math.PI * 1.85); c.stroke();
  };
  stick(285, 150, 1.15, '#8a2a3a', '#120c0a'); stick(345, 182, 0.8, '#e8a01a', '#a8642a');
  // « PAPA » en rouge, en lettres d'enfant
  c.fillStyle = '#d8302a'; c.font = `900 50px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle';
  [...tr('PAPA', 'DADDY')].forEach((l, i) => { c.save(); c.translate(56 + i * 38, 30); c.rotate((i % 2 ? 0.12 : -0.1)); c.fillText(l, 0, 0); c.restore(); });
  c.strokeStyle = '#d8302a'; c.lineWidth = 3; c.beginPath(); c.moveTo(118, 58); c.lineTo(128, 86); c.stroke();   // flèche vers le monstre
  c.fillStyle = '#7a3ad8'; c.font = `700 18px ${F}`; c.fillText(tr('Inès', 'Inès'), 380, 280);
});

// carnet de dettes ouvert : page gauche griffonnée, page droite « KARIM 3 000 € MARDI 10H » souligné en rouge
const notebookTex = () => tex('debt_notebook', 520, 340, (c, W, H) => {
  c.fillStyle = '#f6f1dc'; c.fillRect(0, 0, W, H);
  c.strokeStyle = '#b8cde8'; c.lineWidth = 1.5; for (let y = 40; y < H; y += 30) { c.beginPath(); c.moveTo(12, y); c.lineTo(W - 12, y); c.stroke(); }
  c.fillStyle = 'rgba(0,0,0,0.12)'; c.fillRect(W / 2 - 6, 0, 12, H);
  c.font = `italic 600 20px ${F}`; c.fillStyle = '#3a3a44'; c.textAlign = 'left'; c.textBaseline = 'alphabetic';
  const left = tr(['Momo — 50 €', 'Tonton — 120 €', 'Bar Le Zinc — 85 €', 'Loyer — 640 €', 'EDF — 190 €', 'Sami — 40 €'], ['Momo — €50', 'Uncle — €120', 'Bar Le Zinc — €85', 'Rent — €640', 'Power — €190', 'Sami — €40']);
  left.forEach((l, i) => { c.fillText(l, 22, 64 + i * 30); c.strokeStyle = '#3a3a44'; c.lineWidth = 2; if (i % 3 === 1) { c.beginPath(); c.moveTo(20, 58 + i * 30); c.lineTo(220, 58 + i * 30); c.stroke(); } });
  c.fillStyle = '#1a1a22'; c.font = `900 44px ${F}`; c.fillText('KARIM', W / 2 + 26, 84);
  c.fillStyle = '#d8302a'; c.font = `900 56px ${F}`; c.fillText(tr('3 000 €', '€3,000'), W / 2 + 26, 160);
  c.fillStyle = '#1a1a22'; c.font = `italic 800 34px ${F}`; c.fillText(tr('MARDI 10H', 'TUESDAY 10AM'), W / 2 + 26, 226);
  c.strokeStyle = '#d8302a'; c.lineWidth = 5; c.beginPath(); c.moveTo(W / 2 + 22, 176); c.lineTo(W - 30, 170); c.stroke(); c.beginPath(); c.moveTo(W / 2 + 22, 240); c.lineTo(W - 40, 236); c.stroke();
  c.font = `900 40px ${F}`; c.fillText('!!!', W - 70, 300);
});

// eau noire qui tourbillonne vers la bonde
const swirlTex = () => tex('swirl_black', 256, 256, (c, W, H) => {
  c.clearRect(0, 0, W, H);
  const gr = c.createRadialGradient(128, 128, 10, 128, 128, 128); gr.addColorStop(0, 'rgba(10,10,12,0.95)'); gr.addColorStop(0.6, 'rgba(30,26,22,0.8)'); gr.addColorStop(1, 'rgba(40,34,28,0)');
  c.fillStyle = gr; c.fillRect(0, 0, W, H);
  c.strokeStyle = 'rgba(120,110,100,0.55)'; c.lineWidth = 3;
  for (let k = 0; k < 4; k++) { c.beginPath(); for (let a = 0; a < 9; a += 0.1) { const r = 12 + a * 11; const x = 128 + Math.cos(a + k * 1.57) * r, y = 128 + Math.sin(a + k * 1.57) * r; a ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke(); }
});

const steel = () => T('#c8ccd4');

export const PROPS4 = {
  // gros plan sur le bac de douche : eau noire qui tourne vers la bonde, filets d'eau sale qui tombent, éclaboussures
  drain_black: (g) => {
    mesh(box(0.62, 0.06, 0.62, 0.02), T('#e8e4da'), g, [0, 0.03, 0]);
    mesh(box(0.54, 0.01, 0.54), T('#d4cfc2', { ov: false }), g, [0, 0.061, 0]);
    mesh(new THREE.PlaneGeometry(0.56, 0.56), basic('#ffffff', { map: swirlTex(), transparent: true, depthWrite: false }), g, [0, 0.067, 0], [-Math.PI / 2, 0, 0]);
    mesh(cyl(0.045, 0.045, 0.006, 20), steel(), g, [0, 0.068, 0]); for (let i = -2; i <= 2; i++) mesh(box(0.06, 0.004, 0.006), T('#3a3a40', { ov: false }), g, [0, 0.072, i * 0.014]);
    const wm = basic('#2a241e', { transparent: true, opacity: 0.75 });
    for (let i = 0; i < 9; i++) { const a = i * 2.39, r = 0.06 + (i % 3) * 0.05; mesh(cyl(0.004, 0.004, 0.5, 6), wm, g, [Math.cos(a) * r, 0.32, Math.sin(a) * r]); }
    for (let i = 0; i < 14; i++) { const a = i * 1.7, r = 0.05 + (i % 5) * 0.04; mesh(sph(0.009, 8, 6), basic('#3a322a'), g, [Math.cos(a) * r, 0.08 + (i % 4) * 0.012, Math.sin(a) * r]); }
    for (let i = 0; i < 6; i++) mesh(sph(0.012, 8, 6), basic('#d8dce4', { transparent: true, opacity: 0.8 }), g, [Math.cos(i) * 0.2, 0.07, Math.sin(i) * 0.2]);   // mousse grise
  },
  // rasoir couvert de mousse et de poils, bombe de mousse, posé sur le bord du lavabo
  razor_foam: (g) => {
    const r = new THREE.Group(); r.position.set(-0.04, 0.012, 0); r.rotation.y = 0.5; g.add(r);
    mesh(cap(0.008, 0.11, 4, 10), T('#2a6ad8'), r, [0, 0, 0], [0, 0, Math.PI / 2]);
    for (let i = 0; i < 5; i++) mesh(box(0.004, 0.017, 0.017), T('#1a3a8a', { ov: false }), r, [-0.04 + i * 0.012, 0, 0]);
    mesh(box(0.016, 0.022, 0.05, 0.004), T('#e8ecf0'), r, [0.07, 0.006, 0]); mesh(box(0.004, 0.004, 0.046), steel(), r, [0.078, 0.012, 0]);
    for (let i = 0; i < 6; i++) mesh(sph(0.012 - (i % 3) * 0.002, 10, 8), T('#ffffff', { ov: false }), r, [0.074 + (i % 2) * 0.006, 0.02, -0.02 + i * 0.008]);
    for (let i = 0; i < 12; i++) mesh(box(0.0015, 0.008, 0.0015), basic('#2a1d14'), r, [0.07 + (i % 3) * 0.006, 0.026, -0.022 + i * 0.004], [0.4 * (i % 2 ? 1 : -1), 0, 0]);
    const can = new THREE.Group(); can.position.set(0.09, 0, -0.05); g.add(can);
    mesh(cyl(0.028, 0.028, 0.16, 18), T('#f4f4f8'), can, [0, 0.08, 0]); mesh(cyl(0.028, 0.028, 0.05, 18), T('#2a8ad8'), can, [0, 0.09, 0]);
    mesh(cyl(0.02, 0.026, 0.02, 14), T('#d8dce4'), can, [0, 0.17, 0]); mesh(box(0.012, 0.014, 0.02), T('#2a8ad8'), can, [0, 0.188, 0.01]);
    for (let i = 0; i < 4; i++) mesh(sph(0.016, 10, 8), T('#ffffff', { ov: false }), g, [-0.02 + i * 0.022, 0.012, 0.05 + (i % 2) * 0.01]);   // tas de mousse
    for (let i = 0; i < 20; i++) mesh(box(0.0015, 0.006, 0.0015), basic('#2a1d14'), g, [-0.08 + (i * 0.37 % 0.16), 0.003, 0.03 + (i * 0.23 % 0.06)], [0, i, 1.2]);   // poils de barbe
  },
  // dessin d'enfant collé par un aimant (posé à plat ; redressé face caméra en « big »)
  kid_drawing: (g) => {
    mesh(box(0.3, 0.002, 0.215), T('#fdfcf6', { ov: false }), g, [0, 0.001, 0]);
    mesh(new THREE.PlaneGeometry(0.3, 0.214), basic('#ffffff', { map: drawingTex() }), g, [0, 0.0025, 0], [-Math.PI / 2, 0, 0]);
    mesh(cyl(0.014, 0.014, 0.008, 16), T('#ff5a8c'), g, [0, 0.006, -0.09]);   // aimant cœur rose
    mesh(box(0.06, 0.001, 0.02), basic('#e8dca8', { transparent: true, opacity: 0.7 }), g, [0.13, 0.004, 0.1], [0, 0.6, 0]);   // scotch
  },
  // carnet à spirale ouvert : la liste des dettes
  debt_notebook: (g) => {
    mesh(box(0.34, 0.012, 0.23, 0.004), T('#3a2a1e'), g, [0, 0.006, 0]);
    for (const s of [-1, 1]) mesh(box(0.165, 0.008, 0.215), T('#f6f1dc', { ov: false }), g, [s * 0.084, 0.016, 0], [0, 0, s * -0.03]);
    mesh(new THREE.PlaneGeometry(0.33, 0.215), basic('#ffffff', { map: notebookTex() }), g, [0, 0.022, 0], [-Math.PI / 2, 0, 0]);
    for (let i = 0; i < 11; i++) mesh(new THREE.TorusGeometry(0.006, 0.0015, 6, 12), steel(), g, [0, 0.019, -0.1 + i * 0.02], [0, Math.PI / 2, 0]);
  },
  // seau jaune avec essoreuse + serpillière dedans
  mop_bucket: (g) => {
    mesh(new THREE.CylinderGeometry(0.2, 0.16, 0.3, 24, 1, true), T('#f2c12e', { side: THREE.DoubleSide }), g, [0, 0.17, 0]);
    mesh(cyl(0.16, 0.16, 0.01, 24), T('#e0ac1a'), g, [0, 0.025, 0]);
    mesh(cyl(0.18, 0.18, 0.01, 24), basic('#8aa0a8', { transparent: true, opacity: 0.85 }), g, [0, 0.24, 0]);   // eau savonneuse
    for (let i = 0; i < 6; i++) mesh(sph(0.025, 8, 6), T('#ffffff', { ov: false }), g, [Math.cos(i * 1.1) * 0.1, 0.25, Math.sin(i * 1.1) * 0.1]);
    mesh(new THREE.TorusGeometry(0.2, 0.012, 6, 24), T('#e0ac1a'), g, [0, 0.32, 0], [Math.PI / 2, 0, 0]);
    mesh(box(0.18, 0.12, 0.14, 0.01), T('#d8302a'), g, [0.1, 0.36, 0]);   // essoreuse
    for (const [x, z] of [[-0.16, 0.12], [0.16, 0.12], [-0.16, -0.12], [0.16, -0.12]]) mesh(sph(0.02, 8, 6), T('#2a2a30'), g, [x, 0.02, z]);   // roulettes
    mesh(cyl(0.012, 0.012, 1.25, 10), T('#3a7ad8'), g, [-0.05, 0.75, 0], [0, 0, 0.12]);
    for (let i = 0; i < 12; i++) mesh(cap(0.012, 0.16, 3, 6), T('#e8e4d4'), g, [-0.05 + Math.cos(i) * 0.04, 0.2, Math.sin(i) * 0.04], [Math.cos(i) * 0.3, 0, Math.sin(i) * 0.3]);
  },
  // serpillière tenue en main (le manche part VERS LE BAS depuis la main)
  mop: (g) => {
    mesh(cyl(0.013, 0.013, 1.1, 10), T('#3a7ad8'), g, [0, -0.5, 0]);
    mesh(box(0.08, 0.04, 0.05, 0.01), T('#2a2a30'), g, [0, -1.06, 0]);
    for (let i = 0; i < 14; i++) mesh(cap(0.012, 0.14, 3, 6), T('#e8e4d4'), g, [Math.cos(i) * 0.05, -1.14, Math.sin(i) * 0.05], [Math.cos(i) * 0.5, 0, Math.sin(i) * 0.5]);
  },
  // la dernière tomate, coupée en rondelles sur une assiette (+ couteau)
  plate_tomato: (g) => {
    mesh(cyl(0.12, 0.1, 0.02, 28), T('#f8f8f8'), g, [0, 0.01, 0]); mesh(cyl(0.085, 0.085, 0.004, 28), T('#e8eef2', { ov: false }), g, [0, 0.021, 0]);
    for (let i = 0; i < 5; i++) { const s = new THREE.Group(); s.position.set(-0.05 + i * 0.024, 0.03, 0.01 * Math.sin(i)); s.rotation.set(-1.25, 0, 0.1); g.add(s);
      mesh(cyl(0.032, 0.032, 0.008, 20), T('#e8302a'), s); mesh(cyl(0.024, 0.024, 0.009, 20), T('#ff7a5a', { ov: false }), s);
      for (let k = 0; k < 4; k++) mesh(sph(0.004, 6, 4), T('#f8e8a0', { ov: false }), s, [Math.cos(k * 1.57) * 0.012, 0.005, Math.sin(k * 1.57) * 0.012]); }
    mesh(sph(0.012, 8, 6), T('#3a8a2a'), g, [0.07, 0.03, -0.04]);   // le pédoncule
    const kn = new THREE.Group(); kn.position.set(0.02, 0.025, 0.09); kn.rotation.y = 0.3; g.add(kn);
    mesh(box(0.11, 0.003, 0.02), steel(), kn, [0.04, 0, 0]); mesh(box(0.08, 0.012, 0.018, 0.004), T('#3a2416'), kn, [-0.055, 0, 0]);
  },
  // assiette vide (quelques miettes)
  plate_empty: (g) => {
    mesh(cyl(0.12, 0.1, 0.02, 28), T('#f8f8f8'), g, [0, 0.01, 0]); mesh(cyl(0.085, 0.085, 0.004, 28), T('#e8eef2', { ov: false }), g, [0, 0.021, 0]);
    for (let i = 0; i < 7; i++) mesh(sph(0.004, 6, 4), T('#d8a860', { ov: false }), g, [Math.cos(i * 2.1) * 0.05, 0.024, Math.sin(i * 2.1) * 0.05]);
    mesh(box(0.012, 0.004, 0.15), steel(), g, [0.13, 0.004, 0], [0, 0.1, 0]);   // fourchette posée
  },
};
export const PROP_ALIASES4 = {
  douche: 'drain_black', bonde: 'drain_black', eau_noire: 'drain_black', rasoir: 'razor_foam', razor: 'razor_foam', mousse: 'razor_foam',
  dessin: 'kid_drawing', drawing: 'kid_drawing', carnet: 'debt_notebook', dettes: 'debt_notebook', notebook: 'debt_notebook',
  seau: 'mop_bucket', bucket: 'mop_bucket', serpilliere: 'mop', tomate_coupee: 'plate_tomato', assiette_vide: 'plate_empty',
};
