// Objets 3D ajoutés pour « Le monstre », partie 3 (02/12) : batte de Karim, sacs de ciment, mains abîmées, billets du jour,
// brioche dorée, bassine d'eau, verre de bière mousseux, gourde. Fusionnés dans PROPS (props.js).
// Même convention : (g = groupe, label), posé sur y = 0, taille réelle en mètres, primitives toon détaillées.
import { THREE, toon, basic, glow, mesh, box, cyl, sph, cap, canvasTex, tr } from './core.js';

const T = (c, o) => toon(c, o);
const texCache = new Map();
const tex = (key, w, h, draw) => { if (!texCache.has(key)) texCache.set(key, canvasTex(w, h, draw)); return texCache.get(key); };
const F = 'Montserrat, DejaVu Sans';

// sac de ciment 35 kg (papier kraft, bande rouge, texte)
const cementTex = () => tex('cement_bag', 256, 160, (c, W, H) => {
  c.fillStyle = '#d8c49a'; c.fillRect(0, 0, W, H);
  c.fillStyle = '#c8302a'; c.fillRect(0, 18, W, 34);
  c.fillStyle = '#fff'; c.font = `900 26px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(tr('CIMENT', 'CEMENT'), W / 2, 36);
  c.fillStyle = '#3a2a1a'; c.font = `900 54px ${F}`; c.fillText('35 kg', W / 2, 100);
  c.fillStyle = 'rgba(120,110,100,0.35)'; for (let i = 0; i < 30; i++) { c.beginPath(); c.arc(Math.random() * W, Math.random() * H, 2 + Math.random() * 6, 0, 7); c.fill(); }
});
function cementBag(g) {
  const m = T('#ffffff', { map: cementTex(), cache: false });
  const b = mesh(box(0.48, 0.13, 0.32, 0.05), T('#d8c49a'), g, [0, 0.065, 0]);
  mesh(new THREE.PlaneGeometry(0.42, 0.26), m, g, [0, 0.132, 0], [-Math.PI / 2, 0, 0]);
  for (const s of [-1, 1]) mesh(box(0.04, 0.1, 0.3, 0.02), T('#c8b48a'), g, [s * 0.25, 0.06, 0]);   // coins pliés
  return b;
}
// mains ouvertes, paumes vers le haut, écorchées et en sang (ampoules, coupures, poussière de ciment)
function hand(g, x, mirror) {
  const h = new THREE.Group(); h.position.set(x, 0, 0); h.scale.x = mirror ? -1 : 1; g.add(h);
  const skin = T('#f0c4a0');
  mesh(box(0.1, 0.025, 0.11, 0.012), skin, h, [0, 0.02, 0]);
  for (let i = 0; i < 4; i++) mesh(cap(0.011, 0.055 - Math.abs(i - 1.5) * 0.006, 4, 8), skin, h, [-0.036 + i * 0.024, 0.022, -0.085], [Math.PI / 2, 0, 0]);
  mesh(cap(0.012, 0.04, 4, 8), skin, h, [0.06, 0.02, -0.01], [Math.PI / 2, 0, -0.9]);
  mesh(cap(0.03, 0.06, 4, 8), skin, h, [0, 0.02, 0.08], [Math.PI / 2, 0, 0]);   // poignet
  const blood = T('#b0141a', { ov: false }), raw = T('#e86a6a', { ov: false }), dust = basic('#d8d4c8', { transparent: true, opacity: 0.5, depthWrite: false });
  for (const [px, pz, r] of [[-0.02, -0.02, 0.016], [0.025, 0.01, 0.012], [-0.03, -0.1, 0.008], [0.012, -0.11, 0.008]]) { mesh(cyl(r, r, 0.004, 14), raw, h, [px, 0.034, pz]); mesh(cyl(r * 0.55, r * 0.55, 0.005, 12), blood, h, [px, 0.035, pz]); }
  mesh(box(0.06, 0.004, 0.005), blood, h, [0.0, 0.035, 0.03], [0, 0.6, 0]);
  for (let i = 0; i < 4; i++) mesh(sph(0.006, 6, 4), blood, h, [0.02 - i * 0.012, 0.03 - i * 0.004, 0.05 + i * 0.012]);   // gouttes qui coulent
  mesh(new THREE.PlaneGeometry(0.09, 0.09), dust, h, [0.01, 0.036, -0.03], [-Math.PI / 2, 0, 0.4]);
}
// billets (50 + 20 + 10 = 80 €)
const noteTex = (v, col) => tex('note' + v, 200, 100, (c, W, H) => {
  c.fillStyle = col; c.fillRect(0, 0, W, H); c.fillStyle = 'rgba(255,255,255,0.35)'; c.fillRect(10, 10, W - 20, H - 20);
  c.fillStyle = '#2a2a30'; c.font = `900 46px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(v + ' €', W / 2, H / 2 + 2);
  c.strokeStyle = 'rgba(0,0,0,0.25)'; c.lineWidth = 3; c.strokeRect(6, 6, W - 12, H - 12);
});

export const PROPS_MONSTRE = {
  // batte de baseball en bois, scotch noir sur le manche
  baseball_bat: (g) => {
    const b = new THREE.Group(); b.rotation.x = Math.PI; b.position.y = 0.0; g.add(b);
    mesh(cyl(0.035, 0.016, 0.62, 16), T('#b8844a'), b, [0, 0.31, 0]); mesh(cyl(0.035, 0.035, 0.18, 16), T('#c8945a'), b, [0, 0.7, 0]); mesh(sph(0.035, 14, 10), T('#c8945a'), b, [0, 0.79, 0]);
    mesh(cyl(0.019, 0.019, 0.2, 12), T('#1a1a1e'), b, [0, 0.1, 0]); mesh(cyl(0.026, 0.026, 0.02, 14), T('#1a1a1e'), b, [0, -0.005, 0]);
    for (let i = 0; i < 3; i++) mesh(box(0.004, 0.03, 0.002), T('#5a3a1a', { ov: false }), b, [0.034, 0.6 + i * 0.07, 0], [0, 0, 0.3]);   // éraflures
  },
  cement_bag: (g) => { cementBag(g); },
  cement_pile: (g) => { for (let k = 0; k < 4; k++) for (let i = 0; i < 4 - k; i++) { const s = new THREE.Group(); s.position.set(-0.36 + i * 0.5 + k * 0.25, k * 0.13, (i % 2) * 0.04); s.rotation.y = (i * 0.37 % 0.2) - 0.1; g.add(s); cementBag(s); }
    mesh(box(1.8, 0.1, 0.9), T('#a8845a'), g, [0.4, -0.05, 0]); },   // palette
  hands_blood: (g) => { hand(g, -0.07, false); hand(g, 0.07, true); },
  money_80: (g) => {
    [[50, '#e8a04a'], [20, '#5a8ad8'], [10, '#e86a6a']].forEach(([v, col], i) => { mesh(box(0.14, 0.002, 0.07), T('#ffffff', { map: noteTex(v, col), cache: false }), g, [i * 0.03 - 0.03, 0.004 + i * 0.003, i * 0.02 - 0.02], [0, -0.25 + i * 0.25, 0]); });
    for (let i = 0; i < 3; i++) mesh(cyl(0.012, 0.012, 0.004, 16), T('#c8a83a'), g, [0.1 + i * 0.012, 0.004 + i * 0.004, 0.05]);
  },
  // brioche dorée tressée, sucre perlé, dans un papier de boulangerie
  brioche: (g) => {
    mesh(box(0.2, 0.006, 0.16, 0.002), T('#f4ecd8'), g, [0, 0.003, 0]);
    const gold = T('#c88a48'), top = T('#e0a860');
    for (let i = 0; i < 3; i++) mesh(sph(0.045, 16, 12), i === 1 ? top : gold, g, [-0.05 + i * 0.05, 0.045, 0], [0, 0, 0], [1, 0.85, 1.1]);
    mesh(sph(0.04, 14, 10), top, g, [0, 0.09, 0], [0, 0, 0], [1, 0.8, 1]);
    for (let i = 0; i < 18; i++) mesh(sph(0.005, 5, 4), T('#ffffff', { ov: false }), g, [Math.cos(i * 2.4) * 0.06, 0.08 + (i % 3) * 0.015, Math.sin(i * 2.4) * 0.03]);
    mesh(sph(0.13, 12, 8), basic('#ffd87a', { transparent: true, opacity: 0.12, depthWrite: false }), g, [0, 0.07, 0]);   // halo doré
  },
  // bassine d'eau tiède + serviette, pour soigner les mains
  water_basin: (g) => {
    mesh(cyl(0.2, 0.15, 0.12, 28), T('#5a8ad8'), g, [0, 0.06, 0]); mesh(cyl(0.18, 0.18, 0.005, 28), basic('#bfe6ff', { transparent: true, opacity: 0.85 }), g, [0, 0.1, 0]);
    mesh(cyl(0.05, 0.05, 0.006, 16), basic('#e88a8a', { transparent: true, opacity: 0.5, depthWrite: false }), g, [0.05, 0.103, 0.03]);   // traînée rosée
    mesh(box(0.2, 0.03, 0.08, 0.012), T('#f4f0e8'), g, [0.12, 0.125, -0.12], [0, 0.4, -0.3]);
  },
  // grand verre de bière mousseux (pinte), gouttes de condensation
  beer_glass: (g) => {
    mesh(cyl(0.042, 0.034, 0.15, 20), basic('#e8a01a', { transparent: true, opacity: 0.9 }), g, [0, 0.075, 0]);
    mesh(cyl(0.046, 0.036, 0.16, 20, 1, true), basic('#ffffff', { transparent: true, opacity: 0.25, side: THREE.DoubleSide, depthWrite: false }), g, [0, 0.08, 0]);
    mesh(cyl(0.046, 0.044, 0.035, 20), T('#fffaf0'), g, [0, 0.165, 0]); mesh(sph(0.03, 10, 8), T('#fffaf0'), g, [0.012, 0.185, 0.005]);
    for (let i = 0; i < 8; i++) mesh(sph(0.004, 5, 4), basic('#ffffff', { transparent: true, opacity: 0.6 }), g, [Math.cos(i * 0.8) * 0.044, 0.04 + (i * 13 % 10) * 0.01, Math.sin(i * 0.8) * 0.044]);
  },
  // gourde métallique cabossée du vieux collègue
  canteen: (g) => {
    mesh(cyl(0.05, 0.05, 0.2, 18), T('#7a8a6a'), g, [0, 0.1, 0]); mesh(cyl(0.02, 0.02, 0.03, 12), T('#c8ccd4'), g, [0, 0.215, 0]);
    mesh(new THREE.TorusGeometry(0.035, 0.006, 6, 14), T('#3a3a30'), g, [0, 0.2, -0.04]);
  },
  hard_hat: (g) => { mesh(new THREE.SphereGeometry(0.13, 18, 10, 0, Math.PI * 2, 0, Math.PI / 2), T('#f2c12e'), g, [0, 0.02, 0]); mesh(cyl(0.16, 0.16, 0.02, 20), T('#f2c12e'), g, [0, 0.02, 0.02]); },
};
export const PROP_ALIASES_MONSTRE = {
  batte: 'baseball_bat', bat: 'baseball_bat', ciment: 'cement_bag', sac_ciment: 'cement_bag', sacs_ciment: 'cement_pile', mains: 'hands_blood', mains_sang: 'hands_blood',
  billets: 'money_80', paie: 'money_80', viennoiserie: 'brioche', bassine: 'water_basin', basin: 'water_basin', pinte: 'beer_glass', verre_biere: 'beer_glass', gourde: 'canteen', casque: 'hard_hat',
};
