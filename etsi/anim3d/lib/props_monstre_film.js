// Objets 3D ajoutés pour la vidéo longue « Le monstre » (06/12) : camionnette blanche de Momo, nouveau dessin de la
// petite (papa SANS monstre), porte-clés photo de Karim, croissant de Mme Rose, rideau de fer de la boulangerie.
// Même convention : (g = groupe, label), posé sur y = 0, taille réelle en mètres, primitives toon détaillées.
import { THREE, toon, basic, glow, mesh, box, cyl, sph, cap, canvasTex, tr } from './core.js';

const T = (c, o) => toon(c, o);
const texCache = new Map();
const tex = (key, w, h, draw) => { if (!texCache.has(key)) texCache.set(key, canvasTex(w, h, draw)); return texCache.get(key); };
const F = 'Montserrat, DejaVu Sans';

// nouveau dessin : papa souriant (sans cornes) qui tient la main de maman et de la petite, grand soleil, cœurs, « PAPA »
const heroDrawingTex = () => tex('kid_drawing_papa', 420, 300, (c, W, H) => {
  c.fillStyle = '#fdfcf6'; c.fillRect(0, 0, W, H); c.lineCap = 'round'; c.lineJoin = 'round';
  c.strokeStyle = '#f2b81e'; c.fillStyle = '#ffd83a'; c.lineWidth = 5; c.beginPath(); c.arc(360, 52, 28, 0, 7); c.fill(); c.stroke();
  for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5; c.beginPath(); c.moveTo(360 + Math.cos(a) * 36, 52 + Math.sin(a) * 36); c.lineTo(360 + Math.cos(a) * 50, 52 + Math.sin(a) * 50); c.stroke(); }
  c.strokeStyle = '#3aa84a'; c.lineWidth = 6; c.beginPath(); c.moveTo(10, 272); for (let x = 10; x < W; x += 20) c.lineTo(x + 10, 268 + Math.sin(x) * 4); c.stroke();
  const person = (x, y, s, col, hair) => {
    c.fillStyle = '#f6c8a0'; c.strokeStyle = '#3a2a1a'; c.lineWidth = 3; c.beginPath(); c.arc(x, y, 20 * s, 0, 7); c.fill(); c.stroke();
    c.fillStyle = '#1a1a1e'; for (const d of [-7, 7]) { c.beginPath(); c.arc(x + d * s, y - 3 * s, 2.6 * s, 0, 7); c.fill(); }
    c.beginPath(); c.arc(x, y + 4 * s, 9 * s, 0.15 * Math.PI, 0.85 * Math.PI); c.stroke();   // grand sourire
    if (hair) { c.strokeStyle = hair; c.lineWidth = 5; c.beginPath(); c.arc(x, y - 4 * s, 21 * s, Math.PI * 1.05, Math.PI * 1.95); c.stroke(); }
    c.fillStyle = col; c.beginPath(); c.moveTo(x - 18 * s, y + 70 * s); c.lineTo(x, y + 20 * s); c.lineTo(x + 18 * s, y + 70 * s); c.fill();
    c.strokeStyle = '#3a2a1a'; c.lineWidth = 4; for (const d of [-8, 8]) { c.beginPath(); c.moveTo(x + d * s, y + 70 * s); c.lineTo(x + d * s, y + 100 * s); c.stroke(); }
  };
  person(130, 120, 1.25, '#3a7ad8', '#5a3a22');   // papa, chemise bleue, cheveux bruns
  person(240, 130, 1.1, '#e8507a', '#3a2416');    // maman
  person(320, 170, 0.8, '#f2c12e', '#8a5a2a');    // la petite
  c.strokeStyle = '#3a2a1a'; c.lineWidth = 4;     // les mains qui se tiennent
  c.beginPath(); c.moveTo(152, 170); c.lineTo(222, 176); c.stroke(); c.beginPath(); c.moveTo(258, 182); c.lineTo(308, 200); c.stroke();
  c.fillStyle = '#ff3a6a'; for (const [x, y] of [[60, 60], [200, 60], [280, 90]]) { c.beginPath(); c.moveTo(x, y + 8); c.bezierCurveTo(x - 16, y - 6, x - 6, y - 16, x, y - 6); c.bezierCurveTo(x + 6, y - 16, x + 16, y - 6, x, y + 8); c.fill(); }
  c.fillStyle = '#d8302a'; c.font = `900 40px ${F}`; c.textAlign = 'center'; c.fillText('PAPA', 130, 40);
});

// porte-clés de Karim : anneau + petite photo plastifiée d'une fillette qui sourit
const keyPhotoTex = () => tex('karim_keychain', 160, 200, (c, W, H) => {
  c.fillStyle = '#ffffff'; c.fillRect(0, 0, W, H); c.fillStyle = '#9fd0ff'; c.fillRect(10, 10, W - 20, H - 50);
  c.fillStyle = '#6ab04a'; c.fillRect(10, 110, W - 20, 40);
  c.fillStyle = '#f0c4a0'; c.beginPath(); c.arc(W / 2, 75, 32, 0, 7); c.fill();
  c.fillStyle = '#1a1a1e'; c.beginPath(); c.arc(W / 2, 62, 36, Math.PI, 0); c.fill();
  for (const s of [-1, 1]) { c.beginPath(); c.arc(W / 2 + s * 36, 74, 12, 0, 7); c.fill(); }   // couettes
  c.beginPath(); c.arc(W / 2 - 11, 78, 3.5, 0, 7); c.arc(W / 2 + 11, 78, 3.5, 0, 7); c.fill();
  c.strokeStyle = '#1a1a1e'; c.lineWidth = 3; c.beginPath(); c.arc(W / 2, 86, 10, 0.15 * Math.PI, 0.85 * Math.PI); c.stroke();
  c.fillStyle = '#e8507a'; c.fillRect(W / 2 - 24, 107, 48, 40);
  c.fillStyle = '#3a2a1a'; c.font = `700 22px ${F}`; c.textAlign = 'center'; c.fillText('Nour · 6 ans', W / 2, 182);
});

const shutterTex = () => tex('bakery_shutter', 512, 360, (c, W, H) => {
  c.fillStyle = '#9aa0a8'; c.fillRect(0, 0, W, H);
  for (let y = 0; y < H; y += 14) { c.fillStyle = y % 28 ? '#8a9098' : '#b0b6be'; c.fillRect(0, y, W, 7); }
  c.fillStyle = 'rgba(40,40,50,0.35)'; for (let i = 0; i < 18; i++) c.fillRect(Math.random() * W, Math.random() * H, 30 + Math.random() * 60, 3);
});
const signTex = () => tex('bakery_sign', 512, 120, (c, W, H) => {
  c.fillStyle = '#7a2a3a'; c.fillRect(0, 0, W, H); c.strokeStyle = '#f2d89a'; c.lineWidth = 6; c.strokeRect(8, 8, W - 16, H - 16);
  c.fillStyle = '#f8e8c0'; c.font = `900 56px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(tr('BOULANGERIE ROSE', 'ROSE BAKERY'), W / 2, H / 2 + 4);
});

export const PROPS_MONSTRE_FILM = {
  // camionnette blanche banalisée de Momo (même gabarit que la camionnette de gendarmerie, sans gyrophare)
  white_van: (g) => {
    const b = T('#eef0f2'), d = T('#c8ccd2');
    mesh(box(4.6, 1.8, 1.9, 0.18), b, g, [0, 1.3, 0]); mesh(box(1.2, 1.0, 1.85, 0.12), b, g, [2.5, 0.9, 0]);
    mesh(box(0.08, 0.7, 1.6), basic('#6a8aa8'), g, [3.1, 1.3, 0]);
    for (const z of [-0.96, 0.96]) { mesh(box(0.02, 1.2, 0.02), d, g, [0.6, 1.25, z * 1.0]); mesh(box(1.0, 0.04, 0.02), d, g, [-1.4, 0.55, z * 1.0]); }
    mesh(box(4.62, 0.12, 1.92), T('#8a8e96'), g, [0, 0.42, 0]);   // bas de caisse sale
    for (let i = 0; i < 10; i++) mesh(sph(0.12 + (i % 3) * 0.05, 8, 6), basic('#9a8a70', { transparent: true, opacity: 0.5, depthWrite: false }), g, [-2 + i * 0.45, 0.55 + (i % 2) * 0.1, 0.97], [0, 0, 0], [1.6, 0.6, 0.05]);
    for (const [x, z] of [[-1.5, 0.95], [-1.5, -0.95], [2.0, 0.95], [2.0, -0.95]]) mesh(cyl(0.38, 0.38, 0.25, 18), T('#1a1a1a'), g, [x, 0.38, z], [Math.PI / 2, 0, 0]);
    for (const z of [-0.6, 0.6]) mesh(box(0.06, 0.18, 0.32), glow('#fff6c8'), g, [3.12, 0.75, z]);   // phares
    const l = new THREE.SpotLight('#fff6d8', 6, 12, 0.5, 0.5); l.position.set(3.2, 0.8, 0); l.target.position.set(9, 0, 0); g.add(l); g.add(l.target);
  },
  // le nouveau dessin de la petite
  kid_drawing_papa: (g) => {
    mesh(box(0.3, 0.002, 0.215), T('#fdfcf6', { ov: false }), g, [0, 0.001, 0]);
    mesh(new THREE.PlaneGeometry(0.3, 0.214), basic('#ffffff', { map: heroDrawingTex() }), g, [0, 0.0025, 0], [-Math.PI / 2, 0, 0]);
    g.userData.flat = true;
  },
  keychain_photo: (g) => {
    g.userData.bigScale = 2.4; g.userData.bigSwing = 0.25;
    mesh(new THREE.TorusGeometry(0.03, 0.005, 8, 20), T('#c8ccd2'), g, [0, 0.003, -0.08], [Math.PI / 2, 0, 0]);
    mesh(box(0.064, 0.004, 0.08, 0.004), T('#ffffff'), g, [0, 0.002, 0]);
    mesh(new THREE.PlaneGeometry(0.06, 0.075), basic('#ffffff', { map: keyPhotoTex() }), g, [0, 0.0045, 0], [-Math.PI / 2, 0, 0]);
    for (const x of [-0.04, 0.04]) mesh(box(0.012, 0.003, 0.05), T('#c8ccd2'), g, [x, 0.002, -0.12], [0, x * 6, 0]);   // clés
    g.userData.flat = true;
  },
  croissant: (g) => {
    for (let i = 0; i < 5; i++) { const a = (i - 2) * 0.42; const r = 0.05 - Math.abs(i - 2) * 0.012;
      mesh(sph(r, 14, 10), T(i % 2 ? '#d8902a' : '#e8a840'), g, [Math.sin(a) * 0.09, r * 0.8, Math.cos(a) * 0.05 - 0.04], [0, a, 0], [1, 0.8, 1.4]); }
  },
  // devanture de la boulangerie, rideau de fer à moitié levé (de nuit) + enseigne
  bakery_front: (g) => {
    mesh(box(3.6, 3.0, 0.3), T('#e8dcc4'), g, [0, 1.5, -0.2]);
    mesh(new THREE.PlaneGeometry(3.0, 0.7), basic('#ffffff', { map: signTex() }), g, [0, 2.6, -0.04]);
    mesh(box(2.8, 1.9, 0.05), basic('#2a3040'), g, [0, 1.15, -0.04]);
    mesh(new THREE.PlaneGeometry(2.8, 1.4), T('#ffffff', { map: shutterTex(), ov: false }), g, [0, 1.4, 0.0]);
    mesh(box(2.9, 0.08, 0.12), T('#6a7078'), g, [0, 0.72, 0.02]);
    mesh(box(0.5, 0.5, 0.02), glow('#ffd88a'), g, [1.2, 2.95, -0.04]);   // fenêtre de l'étage (Mme Rose dort au-dessus)
  },
};

export const PROP_ALIASES_MONSTRE_FILM = {
  camionnette_blanche: 'white_van', van: 'white_van', nouveau_dessin: 'kid_drawing_papa', porte_cles: 'keychain_photo',
  keychain: 'keychain_photo', rideau_boulangerie: 'bakery_front', boulangerie_devanture: 'bakery_front',
};
