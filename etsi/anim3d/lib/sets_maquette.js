// Décors 3D du Short « La maquette de ta ville » (12/12, idée de Bryan) : ton garage avec la maquette de ta ville sur
// l'établi ; la maquette vue de près (rue inondée par un verre renversé, ta petite maison où l'on voit un petit toi
// penché sur une petite maquette) ; la vraie rue inondée ; le bout du monde = une immense vitre, et derrière, un visage
// géant à CONTRE-JOUR (on ne le voit pas : le spectateur s'imagine que c'est lui devant son téléphone).
// Même convention que sets.js (centré en 0, sol y = 0, persos tournés vers +z).
import { THREE, toon, basic, glow, mesh, box, cyl, sph, canvasTex } from './core.js';
import { put, slots, room, SETS } from './sets.js';

const COLS = ['#e8b07a', '#c8d8e8', '#e8c8c8', '#b8d8b0', '#d8c0e8', '#f0d890'];
const WATER = () => glow('#3a8aff', { transparent: true, opacity: 0.9 });

// la maquette : quadrillage de rues grises, immeubles colorés, arbres boules, ta maison (toit rouge) au centre.
// s = taille d'un pâté (m). flood : la rue du milieu (z = 0) est sous l'eau. tiny : un petit toi dans ta maison.
function city(g, { s = 0.12, n = 5, flood = false, tiny = false, base = '#6a6a72' } = {}) {
  const W = s * (n * 2 + 1);
  mesh(box(W, s * 0.15, W), toon(base), g, [0, -s * 0.075, 0]);
  for (let i = -n; i <= n; i++) for (let j = -n; j <= n; j++) {
    if (i % 2 === 0 || j % 2 === 0) continue;             // rues sur les lignes paires
    if (tiny && j > 1) continue;                            // rien devant ta maison quand on regarde par sa fenêtre
    const x = i * s, z = j * s, k = Math.abs(i * 7 + j * 13);
    if (i === 1 && j === 1) {                              // TA maison : murs crème, toit rouge, fenêtre allumée face caméra
      mesh(box(s * 0.8, s * 0.6, s * 0.8), toon('#f4ecd8'), g, [x, s * 0.3, z]);
      mesh(new THREE.ConeGeometry(s * 0.62, s * 0.4, 4), toon('#d83a2a'), g, [x, s * 0.8, z], [0, Math.PI / 4, 0]);
      mesh(new THREE.PlaneGeometry(s * 0.34, s * 0.24), glow('#ffd27a'), g, [x, s * 0.32, z + s * 0.405]);
      if (tiny) {   // un petit toi (tête beige, corps bleu) penché sur une toute petite maquette, vu par la fenêtre
        const t = new THREE.Group(); t.position.set(x - s * 0.02, s * 0.02, z + s * 0.415); t.scale.setScalar(0.85); g.add(t);
        mesh(box(s * 0.16, s * 0.05, s * 0.1), toon('#6a6a72'), t, [s * 0.08, s * 0.16, -s * 0.02]);
        for (let q = 0; q < 4; q++) mesh(box(s * 0.025, s * (0.02 + (q % 2) * 0.03), s * 0.025), toon(COLS[q]), t, [s * (0.04 + q * 0.03), s * 0.2, -s * 0.02]);
        mesh(cyl(s * 0.035, s * 0.04, s * 0.14, 10), toon('#2a5ad8'), t, [-s * 0.04, s * 0.15, 0], [0, 0, -0.35]);
        mesh(sph(s * 0.045, 12, 10), toon('#f4d8b8'), t, [-s * 0.01, s * 0.25, 0]);
      }
      continue;
    }
    if (k % 5 === 0) { mesh(cyl(s * 0.03, s * 0.03, s * 0.2, 6), toon('#7a5236'), g, [x, s * 0.1, z]); mesh(sph(s * 0.28, 10, 8), toon('#5aa848'), g, [x, s * 0.42, z]); continue; }
    const h = s * (0.6 + (k % 4) * 0.55);
    mesh(box(s * 0.8, h, s * 0.8), toon(COLS[k % COLS.length]), g, [x, h / 2, z]);
    for (let f = 0; f < Math.floor(h / (s * 0.35)); f++) mesh(new THREE.PlaneGeometry(s * 0.5, s * 0.12), basic('#9fd0ff'), g, [x, s * 0.25 + f * s * 0.35, z + s * 0.401]);
  }
  for (let i = -n; i <= n; i += 2) {                       // lignes blanches des rues
    mesh(new THREE.PlaneGeometry(W, s * 0.03), basic('#e8e8e8'), g, [0, 0.001, i * s], [-Math.PI / 2, 0, 0]);
    mesh(new THREE.PlaneGeometry(s * 0.03, W), basic('#e8e8e8'), g, [i * s, 0.001, 0], [-Math.PI / 2, 0, 0]);
  }
  if (flood) {   // la « rue des Lilas » (z = 0) sous l'eau + le verre renversé au bout de la rue
    for (const zz of [0, 2 * s]) mesh(new THREE.PlaneGeometry(W * 0.95, s * 1.15), WATER(), g, [0, s * 0.06, zz], [-Math.PI / 2, 0, 0]);
    for (let q = 0; q < 8; q++) mesh(sph(s * 0.12, 8, 6), WATER(), g, [W * 0.38 + (q % 3) * s * 0.2, s * 0.05, (q - 4) * s * 0.12], [0, 0, 0], [1.4, 0.15, 1]);
    const glass = put(g, 'glass', [W * 0.5 + s * 0.4, s * 0.4, 0], 0, '', s * 4); glass.rotation.z = Math.PI / 2;
  }
}

// établi + outils au mur, porte basculante : le garage, maquette posée sur la table
function garage(g, v) {
  const r = room(g, { w: 7, d: 6, h: 3, wall: '#b8b8b0', wall2: '#a8a8a0', floor: ['tiles', '#8a8a86', '#7a7a76'], ceiling: '#9a9a94', windows: [], lamp: true });
  mesh(box(3.4, 0.1, 1.7, 0.02), toon('#9a6a3a'), g, [0, 0.82, -1.3]);                 // table de la maquette
  for (const [x, z] of [[-1.6, -2.05], [1.6, -2.05], [-1.6, -0.55], [1.6, -0.55]]) mesh(box(0.08, 0.8, 0.08), toon('#7a5236'), g, [x, 0.4, z]);
  const m = new THREE.Group(); m.position.set(0, 0.88, -1.3); g.add(m);
  city(m, { s: 0.13, n: 5, flood: v % 3 === 1 });
  // panneau d'outils, étagère avec pots de peinture, porte basculante à droite
  mesh(box(2.2, 1.0, 0.04), toon('#c89a5a'), g, [-1.8, 1.9, -2.96]);
  for (let i = 0; i < 6; i++) mesh(box(0.06, 0.35 + (i % 3) * 0.1, 0.03), toon(['#d83a2a', '#3a6ad8', '#e8b81a'][i % 3]), g, [-2.6 + i * 0.32, 1.9, -2.92]);
  mesh(box(1.4, 0.04, 0.35), toon('#7a7a76'), g, [2.1, 1.7, -2.8]);
  for (let i = 0; i < 4; i++) mesh(cyl(0.1, 0.1, 0.18, 12), toon(COLS[i]), g, [1.6 + i * 0.32, 1.81, -2.8]);
  mesh(box(0.05, 2.4, 2.6), toon('#d8d8d0'), g, [3.47, 1.2, 0.2]);
  for (let i = 0; i < 6; i++) mesh(box(0.06, 0.03, 2.6), toon('#b8b8b0'), g, [3.44, 0.3 + i * 0.38, 0.2]);
  mesh(new THREE.PlaneGeometry(1.4, 0.5), glow('#fff3d0'), g, [0, 2.98, -0.6], [Math.PI / 2, 0, 0]);   // néon au-dessus de la maquette
  return { ...r, slots: slots(0.2), mood: v % 3 === 2 ? 'gloomy' : '' };
}

// la maquette vue de près, à hauteur de toit : pas de perso, la caméra glisse au-dessus des rues
function model_close(g, v) {
  mesh(new THREE.PlaneGeometry(40, 40), toon('#8a8a86'), g, [0, -0.5, 0], [-Math.PI / 2, 0, 0]);   // sol du garage tout en bas
  mesh(box(16, 0.4, 12, 0.05), toon('#9a6a3a'), g, [0, -0.25, -2]);                                  // plateau de la table
  const S = v % 3 === 2 ? 1.5 : 0.42;   // v2 : on colle la caméra à la fenêtre de ta petite maison
  const m = new THREE.Group(); m.position.set(-S, v % 3 === 2 ? 0.55 : 0.25, -S - (v % 3 === 2 ? 0.9 : 0.6)); g.add(m);
  city(m, { s: S, n: 5, flood: v % 3 === 1, tiny: v % 3 === 2 });
  mesh(box(30, 12, 0.3), toon('#b8b8b0'), g, [0, 5, -14]);                                           // mur du garage, géant, au fond
  mesh(box(6, 1.2, 0.2), glow('#fff3d0'), g, [0, 9, -10], [0.6, 0, 0]);
  const sky = [basic('#a8a8a0', { side: THREE.BackSide })]; mesh(sph(45, 16, 10), sky[0], g);
  return { sky, room: { w: 14, d: 10, h: 10 }, outdoor: true, slots: slots(1.5, 1.2), mood: v % 3 === 2 ? 'night' : '' };
}

// la vraie rue, inondée d'un coup : la rue de sets.js + eau bleue jusqu'aux genoux, voitures à moitié noyées
function street_flood(g, v) {
  const r = SETS.street(g, 0);
  mesh(new THREE.PlaneGeometry(40, 12), WATER(), g, [0, 0.32, 1.5], [-Math.PI / 2, 0, 0]);
  for (let i = 0; i < 40; i++) mesh(box(0.5 + (i % 3) * 0.4, 0.01, 0.05), basic('#d8ecff', { transparent: true, opacity: 0.6 }), g, [((i * 37) % 30) - 15, 0.33, -1 + ((i * 13) % 7)]);
  put(g, 'sedan', [-3.2, -0.15, -0.4], 0.3, '', 1);
  put(g, 'trash', [2.6, 0.2, 0.6], 0.8, '', 1);
  return { ...r, mood: 'gloomy' };
}

// visage géant à CONTRE-JOUR (idée de Bryan) : tête + épaules noires découpées sur une forte lumière blanc-bleu,
// on ne voit aucun trait → le spectateur s'imagine que c'est lui devant son téléphone.
const faceTex = () => canvasTex(1024, 1280, (c, W, H) => {
  const gr = c.createRadialGradient(W / 2, H * 0.38, 60, W / 2, H * 0.4, W * 0.8);
  gr.addColorStop(0, '#ffffff'); gr.addColorStop(0.3, '#cfe0ff'); gr.addColorStop(0.65, '#4a6ab0'); gr.addColorStop(1, '#0a0e1c');
  c.fillStyle = gr; c.fillRect(0, 0, W, H);
  c.shadowColor = 'rgba(190,215,255,0.9)'; c.shadowBlur = 40; c.fillStyle = '#04050a';
  c.beginPath(); c.ellipse(W / 2, H * 0.42, W * 0.25, H * 0.25, 0, 0, 7); c.fill();                       // tête
  c.beginPath(); c.ellipse(W / 2, H * 0.93, W * 0.5, H * 0.24, 0, 0, 7); c.fill();                        // épaules
  c.beginPath(); c.moveTo(W * 0.4, H * 0.6); c.lineTo(W * 0.6, H * 0.6); c.lineTo(W * 0.66, H * 0.72); c.lineTo(W * 0.34, H * 0.72); c.fill();                                             // cou
  for (const sd of [-1, 1]) { c.beginPath(); c.ellipse(W / 2 + sd * W * 0.25, H * 0.44, W * 0.04, H * 0.05, 0, 0, 7); c.fill(); }   // oreilles
  c.shadowBlur = 0;
});
const crackTex = () => canvasTex(512, 512, (c, W, H) => {
  c.clearRect(0, 0, W, H); c.strokeStyle = 'rgba(235,245,255,0.85)'; c.lineWidth = 2.5; const cx = W / 2, cy = H / 2;
  for (let i = 0; i < 9; i++) { const a = i / 9 * Math.PI * 2 + (i % 3) * 0.25; let x = cx, y = cy; c.beginPath(); c.moveTo(x, y);
    for (let k = 1; k < 5; k++) { const r = k * (40 + (i % 3) * 12); x = cx + Math.cos(a + (k % 2 ? 0.15 : -0.12)) * r; y = cy + Math.sin(a + (k % 2 ? 0.15 : -0.12)) * r; c.lineTo(x, y); } c.stroke(); }
});
// le bout du monde : la rue s'arrête contre une immense vitre. face : 0 = noir derrière, 1 = visage à contre-jour,
// 2 = gros plan sur le visage (sans perso). crack : fissures là où tu as tapé.
function glassWall(g, face, crack) {
  mesh(new THREE.PlaneGeometry(40, 20), toon('#3a3d48'), g, [0, 0, 6], [-Math.PI / 2, 0, 0]);
  for (let i = -6; i <= 6; i++) { if (Math.abs(i) < 2) continue; const h = 4 + (Math.abs(i * 7) % 3) * 1.5; mesh(box(3.4, h, 3), toon(COLS[(i + 12) % 6]), g, [i * 3.6, h / 2, 1.5]); }
  const z = -1.4;
  if (face === 0) mesh(new THREE.PlaneGeometry(30, 20), basic('#05070e'), g, [0, 8, z - 0.5]);
  else if (face === 1) mesh(new THREE.PlaneGeometry(7.2, 9), basic('#ffffff', { map: faceTex() }), g, [0, 2.7, z - 4]);
  else mesh(new THREE.PlaneGeometry(4.4, 5.5), basic('#ffffff', { map: faceTex() }), g, [0, 1.9, z - 1]);
  if (face) mesh(new THREE.PlaneGeometry(40, 24), basic('#0a0e1c'), g, [0, 8, z - 4.2 + (face === 2 ? 3 : 0)]);
  mesh(new THREE.PlaneGeometry(30, 20), basic('#8ab4ff', { transparent: true, opacity: 0.1 }), g, [0, 9, z]);   // la vitre
  for (let i = 0; i < 4; i++) mesh(new THREE.PlaneGeometry(0.1, 14), basic('#ffffff', { transparent: true, opacity: 0.16 }), g, [-4 + i * 2.6, 6, z + 0.01], [0, 0, 0.5]);   // reflets
  if (crack) mesh(new THREE.PlaneGeometry(2.6, 2.6), basic('#ffffff', { map: crackTex(), transparent: true }), g, [0.1, 1.5, z + 0.02]);
  mesh(box(30, 0.3, 0.3), toon('#1a1a22'), g, [0, 0.15, z]);
  const sky = [basic('#05070e', { side: THREE.BackSide })]; mesh(sph(45, 16, 10), sky[0], g);
  return { sky, room: { w: 14, d: 10, h: 12 }, outdoor: true, slots: slots(0.6, 1.1), mood: 'night' };
}
const glass_dark = (g) => glassWall(g, 0, false);
const glass_face = (g) => glassWall(g, 1, true);
const face_close = (g) => glassWall(g, 2, true);

export const SETS_MAQUETTE = { garage, model_close, street_flood, glass_dark, glass_face, face_close };
export const SET_ALIASES_MAQUETTE = {
  garage_flood: 'garage', garage_cold: 'garage', maquette: 'model_close', maquette_flood: 'model_close', maquette_moi: 'model_close',
  rue_inondee: 'street_flood', vitre: 'glass_dark', vitre_visage: 'glass_face', visage: 'face_close',
};
export const ALIAS_VARIANT_MAQUETTE = { garage: 0, model_close: 0, maquette: 0, garage_flood: 1, garage_cold: 2, maquette_flood: 1, maquette_moi: 2 };
