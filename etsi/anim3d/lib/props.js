// Objets 3D (props) en primitives toon. BIBLIOTHÈQUE : ajouter ici chaque nouvel objet (et son nom dans library.json).
// Chaque fonction reçoit (g = groupe parent, label) et construit l'objet posé sur y = 0, taille réelle en mètres.
import { PROPS2, PROP_ALIASES2 } from './props2.js';
import { PROPS3, PROP_ALIASES3 } from './props3.js';
import { PROPS4, PROP_ALIASES4 } from './props4.js';
import { PROPS5, PROP_ALIASES5 } from './props5.js';
import { PROPS6, PROP_ALIASES6 } from './props6.js';
import { PROPS_BUS, PROP_ALIASES_BUS } from './props_bus.js';
import { PROPS_FOREST, PROP_ALIASES_FOREST } from './props_forest.js';
import { PROPS_MONSTRE, PROP_ALIASES_MONSTRE } from './props_monstre.js';
import { PROPS_MONSTRE_FILM, PROP_ALIASES_MONSTRE_FILM } from './props_monstre_film.js';
import { PROPS_FOREST_EXTRA, PROP_ALIASES_FOREST_EXTRA } from './props_forest_extra.js';
import { PROPS_QI, PROP_ALIASES_QI } from './props_qi.js';
import { THREE, toon, basic, glow, mesh, box, cyl, sph, cap, canvasTex, textPanel, tr } from './core.js';

const T = (c, o) => toon(c, o);
function screen(g, w, h, pos, color = '#3fb6ff', text = '') {
  const tex = canvasTex(256, Math.round(256 * h / w), (c, W, H) => {
    const gr = c.createLinearGradient(0, 0, W, H); gr.addColorStop(0, color); gr.addColorStop(1, '#1a2a6a');
    c.fillStyle = gr; c.fillRect(0, 0, W, H);
    if (text) { c.fillStyle = '#fff'; let fs = H / 4; c.font = `bold ${fs}px DejaVu Sans`; while (fs > 8 && c.measureText(text).width > W * 0.88) { fs *= 0.9; c.font = `bold ${fs}px DejaVu Sans`; } c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(text, W / 2, H / 2); }
  });
  return mesh(new THREE.PlaneGeometry(w, h), glow('#ffffff', { map: tex }), g, pos);
}

// Cadran d'horloge dessiné (texture) : graduations, chiffres 12/3/6/9, aiguilles dessinées à part en 3D.
const _faces = new Map();
function clockFace(label = '') {
  if (_faces.has(label)) return _faces.get(label);
  const t = canvasTex(512, 512, (c, W) => {
    const r = W / 2; c.fillStyle = '#fffaf0'; c.fillRect(0, 0, W, W);
    const gr = c.createRadialGradient(r, r, r * 0.2, r, r, r); gr.addColorStop(0, '#ffffff'); gr.addColorStop(1, '#efe4cc'); c.fillStyle = gr; c.beginPath(); c.arc(r, r, r, 0, 7); c.fill();
    c.strokeStyle = '#1a1a22'; c.lineWidth = 14; c.beginPath(); c.arc(r, r, r - 8, 0, 7); c.stroke();
    for (let i = 0; i < 60; i++) { const a = i * Math.PI / 30, big = i % 5 === 0; c.lineWidth = big ? 9 : 3; c.beginPath(); c.moveTo(r + Math.sin(a) * (r - 22), r - Math.cos(a) * (r - 22)); c.lineTo(r + Math.sin(a) * (r - (big ? 58 : 38)), r - Math.cos(a) * (r - (big ? 58 : 38))); c.stroke(); }
    c.fillStyle = '#1a1a22'; c.font = 'bold 84px Montserrat, DejaVu Sans'; c.textAlign = 'center'; c.textBaseline = 'middle';
    for (const [n, a] of [[12, 0], [3, 1], [6, 2], [9, 3]]) { const ang = a * Math.PI / 2; c.fillText(String(n), r + Math.sin(ang) * (r - 110), r - Math.cos(ang) * (r - 110) + 4); }
    if (label) { c.fillStyle = '#d8302a'; c.font = 'bold 40px Montserrat, DejaVu Sans'; c.fillText(String(label).slice(0, 12), r, r + r * 0.42); }
  });
  _faces.set(label, t); return t;
}

export const PROPS = {
  phone: (g, l) => { mesh(box(0.075, 0.15, 0.012, 0.01), T('#20222c'), g, [0, 0.075, 0]); screen(g, 0.064, 0.13, [0, 0.075, 0.0065], '#5ad1ff', l); },
  phone_cracked: (g, l) => { PROPS.phone(g, l); const t = canvasTex(64, 128, (c) => { c.strokeStyle = '#fff'; c.lineWidth = 3; c.beginPath(); c.moveTo(10, 20); c.lineTo(34, 60); c.lineTo(20, 100); c.moveTo(34, 60); c.lineTo(56, 80); c.stroke(); }); mesh(new THREE.PlaneGeometry(0.064, 0.13), basic('#fff', { map: t, transparent: true }), g, [0, 0.075, 0.008]); },
  book: (g, l) => { mesh(box(0.17, 0.035, 0.24, 0.006), T('#c8302a'), g, [0, 0.0175, 0]); mesh(box(0.16, 0.03, 0.23), T('#f4efe2', { ov: false }), g, [0.008, 0.0175, 0]); if (l) textPanel(g, l, 0.14, 0.08, { bg: '#c8302a', fg: '#fff', pos: [0, 0.036, 0], rot: [-Math.PI / 2, 0, 0] }); },
  paper: (g, l) => { mesh(box(0.21, 0.004, 0.297), T('#ffffff'), g, [0, 0.002, 0]); textPanel(g, l || '', 0.19, 0.27, { bg: '#ffffff', fg: '#d8302a', pos: [0, 0.005, 0], rot: [-Math.PI / 2, 0, 0], size: 0.8 }); },
  envelope: (g, l) => { mesh(box(0.22, 0.01, 0.12), T('#f4e8c8'), g, [0, 0.005, 0]); mesh(new THREE.ConeGeometry(0.11, 0.06, 3), T('#e8d8b0'), g, [0, 0.012, -0.03], [Math.PI / 2, 0, Math.PI]); if (l) textPanel(g, l, 0.16, 0.05, { bg: '#f4e8c8', pos: [0, 0.012, 0.02], rot: [-Math.PI / 2, 0, 0] }); },
  laptop: (g, l) => { mesh(box(0.34, 0.02, 0.24, 0.01), T('#b8c0cc'), g, [0, 0.01, 0]); const s = new THREE.Group(); s.position.set(0, 0.02, -0.12); s.rotation.x = -0.3; g.add(s); mesh(box(0.34, 0.23, 0.012, 0.008), T('#b8c0cc'), s, [0, 0.115, 0]); screen(s, 0.31, 0.2, [0, 0.115, 0.007], '#4a7bd8', l); },
  tv: (g, l) => { mesh(box(1.1, 0.65, 0.06, 0.02), T('#1a1a22'), g, [0, 0.45, 0]); screen(g, 1.02, 0.57, [0, 0.45, 0.031], '#ff7a3a', l); mesh(box(0.3, 0.12, 0.2), T('#1a1a22'), g, [0, 0.06, 0]); },
  console: (g) => { mesh(box(0.3, 0.06, 0.22, 0.02), T('#f4f4f4'), g, [0, 0.03, 0]); mesh(box(0.2, 0.01, 0.15), T('#1a1a22', { ov: false }), g, [0, 0.061, 0]); },
  console_broken: (g) => { PROPS.console(g); mesh(box(0.06, 0.04, 0.05), T('#f4f4f4'), g, [0.22, 0.02, 0.1], [0.3, 0.7, 0.2]); },
  controller: (g) => { mesh(cap(0.035, 0.1, 4, 10), T('#2a2a34'), g, [0, 0.035, 0], [0, 0, Math.PI / 2]); for (const [x, c] of [[0.03, '#ff4a4a'], [0.05, '#4aff7a']]) mesh(sph(0.009), basic(c), g, [x, 0.07, 0.005]); },
  cup: (g) => { mesh(cyl(0.045, 0.038, 0.1, 18), T('#f4f4f4'), g, [0, 0.05, 0]); mesh(new THREE.TorusGeometry(0.025, 0.008, 6, 12), T('#f4f4f4'), g, [0.05, 0.05, 0], [0, 0, 0]); mesh(cyl(0.04, 0.04, 0.005), T('#6a3a1a', { ov: false }), g, [0, 0.096, 0]); },
  glass: (g) => { mesh(cyl(0.04, 0.034, 0.12, 18), basic('#bfe6ff', { transparent: true, opacity: 0.55 }), g, [0, 0.06, 0]); mesh(cyl(0.036, 0.032, 0.08, 18), T('#ff9a3a', { ov: false }), g, [0, 0.042, 0]); },
  bowl: (g) => { mesh(new THREE.SphereGeometry(0.09, 20, 10, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), T('#f4f4f4', { side: THREE.DoubleSide }), g, [0, 0.09, 0]); mesh(cyl(0.085, 0.085, 0.01, 20), T('#e8c23a', { ov: false }), g, [0, 0.07, 0]); },
  pizza: (g) => { mesh(cyl(0.18, 0.18, 0.02, 28), T('#e8b05a'), g, [0, 0.01, 0]); mesh(cyl(0.16, 0.16, 0.01, 28), T('#e85a3a', { ov: false }), g, [0, 0.021, 0]); for (let i = 0; i < 6; i++) mesh(cyl(0.025, 0.025, 0.012, 12), T('#a8302a', { ov: false }), g, [Math.cos(i) * 0.09, 0.026, Math.sin(i * 1.3) * 0.09]); },
  burger: (g) => { mesh(new THREE.SphereGeometry(0.07, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2), T('#e0a050'), g, [0, 0.07, 0]); mesh(cyl(0.072, 0.072, 0.025, 20), T('#6a3a1a'), g, [0, 0.055, 0]); mesh(cyl(0.076, 0.076, 0.01, 20), T('#5ac85a', { ov: false }), g, [0, 0.068, 0]); mesh(cyl(0.068, 0.07, 0.035, 20), T('#e0a050'), g, [0, 0.022, 0]); },
  fries: (g) => { mesh(box(0.09, 0.1, 0.05), T('#d8302a'), g, [0, 0.05, 0]); for (let i = 0; i < 7; i++) mesh(box(0.012, 0.08, 0.012), T('#f4c83a', { ov: false }), g, [-0.03 + i * 0.01, 0.12, (i % 2) * 0.01], [0, 0, (i - 3) * 0.06]); },
  cake: (g, l) => { mesh(cyl(0.16, 0.16, 0.12, 28), T('#f6d27a'), g, [0, 0.06, 0]); mesh(cyl(0.165, 0.165, 0.025, 28), T('#fff4e8'), g, [0, 0.125, 0]); for (let i = 0; i < 5; i++) mesh(cyl(0.006, 0.006, 0.06), T('#7ac8ff'), g, [Math.cos(i * 1.25) * 0.08, 0.17, Math.sin(i * 1.25) * 0.08]); if (l) textPanel(g, l, 0.2, 0.06, { bg: '#fff4e8', fg: '#d8433a', pos: [0, 0.07, 0.162] }); },
  cookie: (g) => { mesh(cyl(0.05, 0.05, 0.012, 18), T('#c8904a'), g, [0, 0.006, 0]); },
  apple: (g) => { mesh(sph(0.045), T('#d8302a'), g, [0, 0.045, 0]); mesh(cyl(0.004, 0.004, 0.03), T('#5a3a1a'), g, [0, 0.095, 0]); },
  backpack: (g) => { mesh(box(0.3, 0.4, 0.16, 0.06), T('#2a7ad8'), g, [0, 0.2, 0]); mesh(box(0.22, 0.15, 0.04, 0.02), T('#1f5aa8'), g, [0, 0.14, 0.09]); },
  school_bag: (g) => PROPS.backpack(g),
  ball: (g) => { mesh(sph(0.11), T('#f4f4f4'), g, [0, 0.11, 0]); mesh(sph(0.112, 12, 8), T('#1a1a1a', { wireframe: true, ov: false }), g, [0, 0.11, 0]); },
  gift: (g, l) => { mesh(box(0.25, 0.2, 0.25, 0.01), T('#d8433a'), g, [0, 0.1, 0]); mesh(box(0.04, 0.205, 0.255), T('#f0c23a', { ov: false }), g, [0, 0.1, 0]); mesh(box(0.255, 0.205, 0.04), T('#f0c23a', { ov: false }), g, [0, 0.1, 0]); if (l) textPanel(g, l, 0.12, 0.05, { bg: '#fff', pos: [0.06, 0.12, 0.128] }); },
  heart: (g) => { const s = new THREE.Shape(); s.moveTo(0, -0.1); s.bezierCurveTo(-0.16, 0.02, -0.08, 0.14, 0, 0.06); s.bezierCurveTo(0.08, 0.14, 0.16, 0.02, 0, -0.1); mesh(new THREE.ExtrudeGeometry(s, { depth: 0.04, bevelEnabled: true, bevelSize: 0.01, bevelThickness: 0.01 }), T('#ff4a7a'), g, [0, 0.12, 0]); },
  heart_broken: (g) => { PROPS.heart(g); mesh(box(0.012, 0.2, 0.07), T('#1a1a22', { ov: false }), g, [0, 0.1, 0.02], [0, 0, 0.3]); },
  money: (g) => { for (let i = 0; i < 5; i++) mesh(box(0.16, 0.008, 0.07), T('#6ac86a'), g, [0, 0.004 + i * 0.009, 0], [0, i * 0.15, 0]); },
  coin: (g) => { mesh(cyl(0.025, 0.025, 0.006, 20), T('#f0c23a'), g, [0, 0.003, 0]); },
  wallet: (g) => { mesh(box(0.11, 0.02, 0.09, 0.008), T('#6a3a1a'), g, [0, 0.01, 0]); },
  key: (g) => { mesh(new THREE.TorusGeometry(0.02, 0.006, 6, 14), T('#e8c23a'), g, [0, 0.006, 0], [Math.PI / 2, 0, 0]); mesh(box(0.06, 0.008, 0.01), T('#e8c23a'), g, [0.045, 0.006, 0]); },
  // Horloge refaite (30/11, retour de Bryan) : cadran dessiné (chiffres, graduations), aiguilles à 10h10, trotteuse rouge,
  // cerclage doré épais, vitre brillante, anneau + 2 cloches en haut ; lisible même en gros plan.
  clock: (g, l) => {
    const R = 0.16, c = [0, R + 0.02, 0];
    mesh(cyl(R + 0.025, R + 0.025, 0.06, 40), T('#d8a83a'), g, c, [Math.PI / 2, 0, 0]);
    mesh(new THREE.TorusGeometry(R + 0.012, 0.012, 10, 40), T('#f4d06a'), g, [0, c[1], 0.032]);
    mesh(new THREE.CircleGeometry(R, 48), basic('#fff', { map: clockFace(l) }), g, [0, c[1], 0.031]);
    const H = (len, w, ang, col, z) => { const p = new THREE.Group(); p.position.set(0, c[1], z); p.rotation.z = -ang; g.add(p); mesh(box(w, len, 0.006), T(col, { ov: false }), p, [0, len / 2 - 0.015, 0]); return p; };
    H(R * 0.55, 0.016, -Math.PI / 3, '#1a1a22', 0.036); H(R * 0.8, 0.011, Math.PI / 3, '#1a1a22', 0.04); H(R * 0.85, 0.004, Math.PI * 0.9, '#d8302a', 0.044);
    mesh(cyl(0.012, 0.012, 0.012, 16), T('#d8302a'), g, [0, c[1], 0.046], [Math.PI / 2, 0, 0]);
    mesh(new THREE.SphereGeometry(R, 32, 12, 0, Math.PI * 2, 0, 0.5), basic('#cfe8ff', { transparent: true, opacity: 0.18 }), g, [0, c[1], 0.0], [Math.PI / 2, 0, 0], [1, 0.25, 1]);
    for (const sgn of [-1, 1]) { mesh(sph(0.045, 16, 10), T('#d8a83a'), g, [sgn * 0.12, c[1] + R + 0.02, -0.005], [0, 0, 0], [1, 0.7, 1]); mesh(box(0.012, 0.05, 0.012), T('#b8882a'), g, [sgn * 0.09, c[1] + R + 0.01, 0], [0, 0, sgn * 0.6]); }
    mesh(new THREE.TorusGeometry(0.025, 0.007, 8, 16), T('#b8882a'), g, [0, c[1] + R + 0.045, 0]);
  },
  // Montre de poignet (bracelet + boîtier rond), pour « montres », « horloge sur la paume », etc.
  watch: (g, l) => {
    mesh(box(0.024, 0.006, 0.2, 0.003), T('#3a2a22'), g, [0, 0.003, 0]);
    mesh(cyl(0.024, 0.024, 0.012, 32), T('#c8ccd4'), g, [0, 0.012, 0]);
    mesh(new THREE.CircleGeometry(0.02, 32), basic('#fff', { map: clockFace(l) }), g, [0, 0.0185, 0], [-Math.PI / 2, 0, 0]);
    mesh(box(0.006, 0.006, 0.006), T('#c8ccd4'), g, [0.026, 0.012, 0]);
  },
  alarm_clock: (g) => { mesh(cyl(0.07, 0.07, 0.05, 20), T('#d8433a'), g, [0, 0.08, 0], [Math.PI / 2, 0, 0]); for (const s of [-1, 1]) mesh(sph(0.025), T('#f0c23a'), g, [s * 0.05, 0.15, 0]); mesh(cyl(0.055, 0.055, 0.01, 20), T('#fff', { ov: false }), g, [0, 0.08, 0.026], [Math.PI / 2, 0, 0]); },
  calendar: (g, l) => { mesh(box(0.26, 0.3, 0.01), T('#ffffff'), g, [0, 0.15, 0]); textPanel(g, l || tr('LUNDI', 'MONDAY'), 0.24, 0.24, { bg: '#fff', fg: '#d8302a', pos: [0, 0.13, 0.006] }); mesh(box(0.26, 0.06, 0.012), T('#d8302a', { ov: false }), g, [0, 0.28, 0.001]); },
  trophy: (g) => { mesh(cyl(0.08, 0.03, 0.12, 20), T('#f0c23a'), g, [0, 0.2, 0]); mesh(cyl(0.015, 0.015, 0.08), T('#f0c23a'), g, [0, 0.1, 0]); mesh(box(0.1, 0.04, 0.1), T('#5a3a1a'), g, [0, 0.02, 0]); },
  crown: (g) => { mesh(cyl(0.09, 0.09, 0.06, 6, 1), T('#f0c23a'), g, [0, 0.03, 0]); for (let i = 0; i < 5; i++) mesh(new THREE.ConeGeometry(0.02, 0.05, 6), T('#f0c23a'), g, [Math.cos(i * 1.26) * 0.08, 0.08, Math.sin(i * 1.26) * 0.08]); },
  star: (g) => { const s = new THREE.Shape(); for (let i = 0; i < 10; i++) { const r = i % 2 ? 0.05 : 0.12, a = i / 10 * Math.PI * 2 + Math.PI / 2; (i ? s.lineTo : s.moveTo).call(s, Math.cos(a) * r, Math.sin(a) * r); } mesh(new THREE.ExtrudeGeometry(s, { depth: 0.03, bevelEnabled: false }), T('#f0c23a'), g, [0, 0.12, 0]); },
  bulb: (g) => { mesh(sph(0.07), glow('#fff3a0'), g, [0, 0.12, 0]); mesh(cyl(0.03, 0.03, 0.05), T('#9a9aa0'), g, [0, 0.04, 0]); },
  umbrella: (g) => { mesh(new THREE.SphereGeometry(0.45, 16, 8, 0, Math.PI * 2, 0, 1.1), T('#d8433a', { side: THREE.DoubleSide }), g, [0, 0.55, 0]); mesh(cyl(0.01, 0.01, 0.9), T('#2a2a2a'), g, [0, 0.45, 0]); },
  guitar: (g) => { mesh(sph(0.16), T('#c8803a'), g, [0, 0.2, 0], [0, 0, 0], [1, 1.1, 0.35]); mesh(box(0.05, 0.5, 0.03), T('#5a3a1a'), g, [0, 0.55, 0]); },
  mic: (g) => { mesh(sph(0.04), T('#9a9aa0'), g, [0, 0.2, 0]); mesh(cyl(0.015, 0.02, 0.16), T('#1a1a22'), g, [0, 0.09, 0]); },
  headphones: (g) => { mesh(new THREE.TorusGeometry(0.1, 0.012, 6, 18, Math.PI), T('#1a1a22'), g, [0, 0.1, 0]); for (const s of [-1, 1]) mesh(cyl(0.035, 0.035, 0.03), T('#d8433a'), g, [s * 0.1, 0.1, 0], [0, 0, Math.PI / 2]); },
  syringe: (g) => { mesh(cyl(0.015, 0.015, 0.12), basic('#cfefff', { transparent: true, opacity: 0.8 }), g, [0, 0.06, 0], [0, 0, Math.PI / 2]); },
  plant: (g) => { mesh(cyl(0.12, 0.09, 0.2, 16), T('#c8703a'), g, [0, 0.1, 0]); for (let i = 0; i < 6; i++) mesh(sph(0.1, 10, 8), T('#4aa84a'), g, [Math.cos(i) * 0.08, 0.3 + (i % 3) * 0.07, Math.sin(i * 1.7) * 0.08], [0, 0, 0], [0.6, 1.4, 0.6]); },
  lamp: (g) => { mesh(cyl(0.1, 0.12, 0.03), T('#3a3a44'), g, [0, 0.015, 0]); mesh(cyl(0.012, 0.012, 0.45), T('#3a3a44'), g, [0, 0.24, 0]); mesh(cyl(0.08, 0.16, 0.16, 16, 1), T('#f4d27a', { side: THREE.DoubleSide }), g, [0, 0.5, 0]); mesh(sph(0.05), glow('#fff3c0'), g, [0, 0.47, 0]); },
  cat: (g) => { mesh(sph(0.12), T('#e8903a'), g, [0, 0.12, 0], [0, 0, 0], [1.4, 0.9, 0.9]); mesh(sph(0.08), T('#e8903a'), g, [0.17, 0.2, 0]); for (const z of [-0.04, 0.04]) mesh(new THREE.ConeGeometry(0.03, 0.06, 4), T('#e8903a'), g, [0.18, 0.28, z]); mesh(cap(0.015, 0.15), T('#e8903a'), g, [-0.18, 0.2, 0], [0, 0, 0.6]); },
  dog: (g) => { mesh(sph(0.15), T('#c8a06a'), g, [0, 0.2, 0], [0, 0, 0], [1.5, 0.9, 0.9]); mesh(sph(0.1), T('#c8a06a'), g, [0.24, 0.3, 0]); for (const z of [-0.06, 0.06]) mesh(cap(0.03, 0.06), T('#6a4a2a'), g, [0.22, 0.32, z]); for (const [x, z] of [[-0.12, -0.06], [-0.12, 0.06], [0.12, -0.06], [0.12, 0.06]]) mesh(cyl(0.03, 0.03, 0.12), T('#c8a06a'), g, [x, 0.06, z]); },
  desk: (g) => { mesh(box(1.2, 0.05, 0.6, 0.01), T('#a0704a'), g, [0, 0.74, 0]); for (const [x, z] of [[-0.55, -0.25], [0.55, -0.25], [-0.55, 0.25], [0.55, 0.25]]) mesh(box(0.05, 0.72, 0.05), T('#7a5236'), g, [x, 0.36, z]); },
  table: (g) => PROPS.desk(g),
  chair: (g) => { mesh(box(0.45, 0.05, 0.45, 0.01), T('#8a5a3c'), g, [0, 0.45, 0]); mesh(box(0.45, 0.5, 0.05, 0.01), T('#8a5a3c'), g, [0, 0.72, -0.2]); for (const [x, z] of [[-0.2, -0.2], [0.2, -0.2], [-0.2, 0.2], [0.2, 0.2]]) mesh(box(0.04, 0.44, 0.04), T('#6a4228'), g, [x, 0.22, z]); },
  stool: (g) => { mesh(cyl(0.18, 0.18, 0.05, 18), T('#d8433a'), g, [0, 0.62, 0]); mesh(cyl(0.03, 0.03, 0.6), T('#9a9aa0'), g, [0, 0.3, 0]); },
  bed: (g) => { mesh(box(1.0, 0.35, 2.0, 0.03), T('#6a4a7a'), g, [0, 0.175, 0]); mesh(box(0.95, 0.15, 1.9, 0.06), T('#e8eef8'), g, [0, 0.42, 0]); mesh(box(0.6, 0.12, 0.35, 0.06), T('#ffffff'), g, [0, 0.55, -0.75]); mesh(box(0.98, 0.12, 1.2, 0.05), T('#4a7ad8'), g, [0, 0.5, 0.35]); mesh(box(1.0, 0.8, 0.08, 0.02), T('#6a4a7a'), g, [0, 0.4, -1.0]); },
  sofa: (g) => { mesh(box(1.8, 0.4, 0.8, 0.08), T('#c8603a'), g, [0, 0.25, 0]); mesh(box(1.8, 0.5, 0.2, 0.08), T('#c8603a'), g, [0, 0.65, -0.32]); for (const s of [-1, 1]) mesh(box(0.2, 0.55, 0.8, 0.08), T('#b0502e'), g, [s * 0.9, 0.35, 0]); },
  fridge: (g) => { mesh(box(0.7, 1.8, 0.65, 0.05), T('#e8eef4'), g, [0, 0.9, 0]); mesh(box(0.04, 0.4, 0.04), T('#9a9aa0'), g, [-0.28, 1.2, 0.34]); mesh(box(0.68, 0.01, 0.01), T('#9a9aa0', { ov: false }), g, [0, 1.25, 0.33]); },
  door: (g) => { mesh(box(0.9, 2.0, 0.06, 0.01), T('#b07a4a'), g, [0, 1.0, 0]); mesh(sph(0.04), T('#e8c23a'), g, [0.35, 1.0, 0.05]); },
  trash: (g) => { mesh(cyl(0.18, 0.15, 0.45, 18), T('#5a6a5a'), g, [0, 0.225, 0]); },
  bike: (g) => { for (const x of [-0.5, 0.5]) mesh(new THREE.TorusGeometry(0.3, 0.03, 8, 24), T('#1a1a22'), g, [x, 0.33, 0]); mesh(box(1.0, 0.05, 0.05), T('#d8433a'), g, [0, 0.55, 0], [0, 0, 0.2]); },
  car: (g) => { mesh(box(3.8, 0.7, 1.7, 0.2), T('#d8433a'), g, [0, 0.6, 0]); mesh(box(2.0, 0.6, 1.55, 0.2), T('#d8433a'), g, [-0.2, 1.2, 0]); mesh(box(2.02, 0.45, 1.5, 0.15), basic('#9fd8ff'), g, [-0.2, 1.22, 0]); for (const x of [-1.2, 1.2]) for (const z of [-0.8, 0.8]) mesh(cyl(0.34, 0.34, 0.25, 20), T('#1a1a22'), g, [x, 0.34, z], [Math.PI / 2, 0, 0]); },
  bus: (g) => { mesh(box(9, 2.6, 2.5, 0.25), T('#f0c23a'), g, [0, 1.6, 0]); for (let i = 0; i < 6; i++) mesh(box(1.1, 0.8, 2.52), basic('#9fd8ff'), g, [-3.5 + i * 1.4, 2.1, 0]); for (const x of [-3, 3]) for (const z of [-1.2, 1.2]) mesh(cyl(0.45, 0.45, 0.3, 20), T('#1a1a22'), g, [x, 0.45, z], [Math.PI / 2, 0, 0]); },
  tree: (g) => { mesh(cyl(0.15, 0.2, 1.5, 12), T('#7a5236'), g, [0, 0.75, 0]); for (const [x, y, r] of [[0, 2.0, 0.8], [0.4, 1.7, 0.55], [-0.45, 1.75, 0.55]]) mesh(sph(r, 14, 10), T('#4aa84a'), g, [x, y, 0]); },
  pine: (g) => { mesh(cyl(0.1, 0.14, 0.6, 10), T('#6a4a2a'), g, [0, 0.3, 0]); for (let i = 0; i < 3; i++) mesh(new THREE.ConeGeometry(0.75 - i * 0.18, 0.9, 10), T('#2f7a4a'), g, [0, 0.9 + i * 0.5, 0]); },
  house: (g) => { mesh(box(3, 2.4, 3), T('#f4e8c8'), g, [0, 1.2, 0]); mesh(new THREE.ConeGeometry(2.4, 1.4, 4), T('#c8503a'), g, [0, 3.1, 0], [0, Math.PI / 4, 0]); },
  sun: (g) => { mesh(sph(0.5), glow('#ffd84a'), g, [0, 0.5, 0]); },
  moon: (g) => { mesh(sph(0.4), glow('#f4f4e0'), g, [0, 0.4, 0]); },
  cloud: (g) => { for (const [x, y, r] of [[0, 0.3, 0.3], [0.3, 0.25, 0.22], [-0.3, 0.25, 0.22]]) mesh(sph(r, 12, 10), T('#ffffff'), g, [x, y, 0]); },
  earth: (g) => { mesh(sph(0.4, 24, 16), T('#3a8ad8'), g, [0, 0.4, 0]); for (let i = 0; i < 5; i++) mesh(sph(0.14, 10, 8), T('#4ab84a', { ov: false }), g, [Math.cos(i * 1.3) * 0.33, 0.4 + Math.sin(i * 2.1) * 0.2, Math.sin(i * 1.3) * 0.33 + 0.05], [0, 0, 0], [1, 0.6, 0.4]); },
  planet: (g) => { mesh(sph(0.35), T('#c88aff'), g, [0, 0.4, 0]); mesh(new THREE.TorusGeometry(0.55, 0.04, 6, 32), T('#f0c23a'), g, [0, 0.4, 0], [1.2, 0, 0.2]); },
  rocket: (g) => { mesh(cyl(0.15, 0.15, 0.8, 18), T('#f4f4f4'), g, [0, 0.5, 0]); mesh(new THREE.ConeGeometry(0.15, 0.3, 18), T('#d8433a'), g, [0, 1.05, 0]); mesh(sph(0.06), basic('#7ac8ff'), g, [0, 0.65, 0.13]); },
  plane: (g) => { mesh(cap(0.18, 1.6, 6, 14), T('#f4f4f4'), g, [0, 0.5, 0], [0, 0, Math.PI / 2]); mesh(box(0.4, 0.04, 2.0, 0.02), T('#d8e0ea'), g, [0, 0.5, 0]); },
  boat: (g) => { mesh(box(1.6, 0.4, 0.6, 0.12), T('#c8503a'), g, [0, 0.2, 0]); mesh(cyl(0.02, 0.02, 1.2), T('#5a3a1a'), g, [0, 0.9, 0]); mesh(new THREE.ConeGeometry(0.4, 0.9, 3), T('#ffffff'), g, [0.15, 0.95, 0], [0, 0, 0]); },
  fire: (g) => { for (const [x, h, c] of [[0, 0.5, '#ff7a1a'], [0.1, 0.35, '#ffb41a'], [-0.1, 0.3, '#ff4a1a']]) mesh(new THREE.ConeGeometry(0.12, h, 10), glow(c), g, [x, h / 2, 0]); },
  ghost: (g) => { mesh(cap(0.25, 0.4, 8, 14), basic('#f4f4ff', { transparent: true, opacity: 0.85 }), g, [0, 0.6, 0]); for (const s of [-1, 1]) mesh(sph(0.04), basic('#1a1a22'), g, [s * 0.08, 0.75, 0.24]); },
  skull: (g) => { mesh(sph(0.12), T('#f4f0e0'), g, [0, 0.12, 0]); for (const s of [-1, 1]) mesh(sph(0.03), basic('#1a1a22'), g, [s * 0.045, 0.13, 0.1]); },
  brain: (g) => { mesh(sph(0.15), T('#f4a0b8'), g, [0, 0.15, 0], [0, 0, 0], [1.2, 0.85, 1]); },
  bottle: (g) => { mesh(cyl(0.035, 0.035, 0.2, 14), T('#8fd0ff'), g, [0, 0.1, 0]); mesh(cyl(0.015, 0.015, 0.05), T('#3a7ad8'), g, [0, 0.22, 0]); },
  sandwich: (g) => { mesh(box(0.12, 0.012, 0.12), T('#f0d8a0'), g, [0, 0.006, 0]); mesh(box(0.125, 0.012, 0.125), T('#5ac85a', { ov: false }), g, [0, 0.018, 0]); mesh(box(0.12, 0.012, 0.12), T('#f0d8a0'), g, [0, 0.03, 0]); },
  cards: (g) => { for (let i = 0; i < 4; i++) mesh(box(0.06, 0.003, 0.09), T(i % 2 ? '#ffffff' : '#f4e8c8'), g, [i * 0.004, 0.002 + i * 0.003, 0], [0, i * 0.2, 0]); },
  blanket: (g) => { mesh(box(1.4, 0.05, 1.0, 0.02), T('#d8603a'), g, [0, 0.025, 0]); },
  snowman: (g) => { mesh(sph(0.3), T('#ffffff'), g, [0, 0.3, 0]); mesh(sph(0.2), T('#ffffff'), g, [0, 0.72, 0]); mesh(new THREE.ConeGeometry(0.03, 0.15, 8), T('#ff8a1a'), g, [0, 0.72, 0.22], [Math.PI / 2, 0, 0]); },
  // --- ajoutés pour « coincés 3 jours dans un ascenseur » (28/11)
  projector: (g) => { mesh(box(0.3, 0.12, 0.25, 0.03), T('#e8e8ee'), g, [0, 0.06, 0]); mesh(cyl(0.05, 0.05, 0.05), T('#2a2a33'), g, [0, 0.06, 0.14], [Math.PI / 2, 0, 0]); mesh(cyl(0.035, 0.035, 0.01), glow('#bfe8ff'), g, [0, 0.06, 0.168], [Math.PI / 2, 0, 0]); },
  button: (g, l) => { mesh(box(0.14, 0.14, 0.03, 0.02), T('#c5ccd8'), g, [0, 0.07, 0]); mesh(cyl(0.045, 0.045, 0.03), T('#e8433a'), g, [0, 0.07, 0.02], [Math.PI / 2, 0, 0]); if (l) textPanel(g, l, 0.12, 0.03, { bg: '#c5ccd8', fg: '#222', pos: [0, 0.015, 0.016] }); },
  speaker: (g) => { mesh(box(0.2, 0.2, 0.04, 0.03), T('#c5ccd8'), g, [0, 0.1, 0]); for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) mesh(cyl(0.008, 0.008, 0.01, 8), T('#2a2a33'), g, [-0.06 + c * 0.04, 0.04 + r * 0.04, 0.022], [Math.PI / 2, 0, 0]); },
  fishing_rod: (g) => { mesh(cyl(0.008, 0.015, 1.4, 8), T('#3a6ad8'), g, [0, 0.7, 0], [0, 0, 0.35]); mesh(cyl(0.03, 0.03, 0.04, 12), T('#c8ccd6'), g, [-0.2, 0.25, 0.02], [Math.PI / 2, 0, 0]); mesh(cyl(0.002, 0.002, 0.6, 4), basic('#ffffff'), g, [0.24, 1.05, 0]); mesh(sph(0.025), T('#e8433a'), g, [0.24, 0.74, 0]); },
  hatch: (g) => { mesh(box(0.7, 0.03, 0.7, 0.01), T('#8c9bb3'), g, [0, 0.015, 0]); mesh(box(0.74, 0.02, 0.04), T('#5d6678'), g, [0, 0.03, 0.35]); mesh(box(0.74, 0.02, 0.04), T('#5d6678'), g, [0, 0.03, -0.35]); mesh(box(0.15, 0.03, 0.03, 0.01), T('#2a2a33'), g, [0, 0.04, 0.2]); },
  bird: (g) => { mesh(sph(0.06), T('#4aa8e8'), g, [0, 0.07, 0], [0, 0, 0], [1.3, 1, 1]); mesh(sph(0.04), T('#4aa8e8'), g, [0.07, 0.12, 0]); mesh(new THREE.ConeGeometry(0.015, 0.04, 6), T('#f2b51c'), g, [0.12, 0.12, 0], [0, 0, -Math.PI / 2]); for (const z of [-0.05, 0.05]) mesh(box(0.08, 0.01, 0.05), T('#2f7ac8'), g, [-0.01, 0.09, z], [z * 6, 0, 0]); },
  rabbit: (g) => { mesh(sph(0.1), T('#f4f0ea'), g, [0, 0.1, 0], [0, 0, 0], [1.3, 1, 1]); mesh(sph(0.07), T('#f4f0ea'), g, [0.12, 0.17, 0]); for (const z of [-0.03, 0.03]) mesh(cap(0.018, 0.1), T('#f4f0ea'), g, [0.12, 0.29, z], [z * 4, 0, -0.2]); mesh(sph(0.03), T('#ffffff'), g, [-0.13, 0.12, 0]); mesh(sph(0.012), T('#ff8aa8'), g, [0.19, 0.17, 0]); },
  dinosaur: (g) => { const c = T('#5ac85a'); mesh(sph(0.3), c, g, [0, 0.45, 0], [0, 0, 0], [1.4, 1, 0.9]); mesh(cap(0.1, 0.3), c, g, [0.35, 0.75, 0], [0, 0, -0.5]); mesh(sph(0.14), c, g, [0.5, 0.95, 0], [0, 0, 0], [1.4, 1, 1]); mesh(cap(0.08, 0.5), c, g, [-0.5, 0.4, 0], [0, 0, 1.2]); for (const z of [-0.15, 0.15]) mesh(cap(0.07, 0.2), c, g, [0.05, 0.15, z]); for (let i = 0; i < 4; i++) mesh(new THREE.ConeGeometry(0.05, 0.12, 4), T('#f2b51c'), g, [-0.2 + i * 0.15, 0.77 - Math.abs(i - 1.5) * 0.02, 0]); },
  gratin: (g) => { mesh(box(0.34, 0.07, 0.24, 0.03), T('#f4efe2'), g, [0, 0.035, 0]); mesh(box(0.3, 0.02, 0.2, 0.02), T('#e8a83a'), g, [0, 0.07, 0]); for (let i = 0; i < 6; i++) mesh(sph(0.025), T('#c87a2a'), g, [-0.1 + (i % 3) * 0.1, 0.08, -0.05 + (i >> 1 & 1) * 0.1]); },
  // ajoutés pour la vidéo de l'ascenseur (passe « on voit ce qu'on entend »)
  pencil_case: (g) => { mesh(cap(0.045, 0.16, 6, 14), T('#7b4bb3'), g, [0, 0.045, 0], [0, 0, Math.PI / 2], [1, 1, 0.8]); mesh(box(0.2, 0.008, 0.012), T('#e8e8ee', { ov: false }), g, [0, 0.088, 0]); mesh(box(0.02, 0.03, 0.01), T('#c8ccd6'), g, [0.1, 0.085, 0.01]); },
  chewing_gum: (g, l) => { mesh(box(0.08, 0.02, 0.04, 0.006), T('#3ab0e8'), g, [0, 0.01, 0]); mesh(box(0.07, 0.022, 0.03), T('#f4f4f4', { ov: false }), g, [0.012, 0.011, 0]); textPanel(g, l || 'GUM', 0.05, 0.025, { bg: '#3ab0e8', fg: '#fff', pos: [-0.008, 0.022, 0], rot: [-Math.PI / 2, 0, 0] }); },
  ruler: (g) => { mesh(box(0.3, 0.004, 0.035), T('#f2d23a'), g, [0, 0.002, 0]); for (let i = 0; i < 15; i++) mesh(box(0.002, 0.005, i % 5 ? 0.008 : 0.016), basic('#1a1a22'), g, [-0.14 + i * 0.02, 0.004, -0.01]); },
  photo: (g, l) => { mesh(box(0.15, 0.004, 0.18), T('#ffffff'), g, [0, 0.002, 0]); const t = canvasTex(128, 128, (c, W, H) => { c.fillStyle = '#9fd0ff'; c.fillRect(0, 0, W, H); c.fillStyle = '#6ab04a'; c.fillRect(0, H * 0.7, W, H * 0.3); c.fillStyle = '#1a1a22'; for (const x of [0.35, 0.65]) { c.beginPath(); c.arc(W * x, H * 0.45, W * 0.12, 0, 7); c.fill(); c.fillRect(W * x - W * 0.08, H * 0.55, W * 0.16, H * 0.2); } }); mesh(new THREE.PlaneGeometry(0.13, 0.13), basic('#fff', { map: t }), g, [0, 0.005, -0.01], [-Math.PI / 2, 0, 0]); if (l) textPanel(g, l, 0.13, 0.025, { bg: '#ffffff', fg: '#1a1a22', pos: [0, 0.005, 0.07], rot: [-Math.PI / 2, 0, 0] }); },
  cables: (g) => { for (const [c, z] of [['#d8433a', -0.03], ['#2a7ad8', 0], ['#f2c12e', 0.03]]) { const pts = []; for (let i = 0; i <= 12; i++) pts.push(new THREE.Vector3(-0.3 + i * 0.05, 0.6 - Math.sin(i / 12 * Math.PI) * 0.25 + Math.sin(i * 1.7 + z * 40) * 0.03, z)); mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, 0.012, 6), T(c), g, [0, 0, 0]); } mesh(box(0.14, 0.1, 0.06, 0.01), T('#5d6678'), g, [0.3, 0.6, 0]); },
  stairs: (g) => { for (let i = 0; i < 8; i++) { mesh(box(1.2, 0.17, 0.3), T(i % 2 ? '#c8bfae' : '#d6cdbc'), g, [0, 0.085 + i * 0.17, -i * 0.28]); } mesh(box(0.05, 1.4, 0.05), T('#5d6678'), g, [0.62, 0.9, -1.0], [0.55, 0, 0]); },
  crowbar: (g) => { const m = T('#d8433a'); mesh(cyl(0.015, 0.015, 0.7, 8), m, g, [0, 0.35, 0]); mesh(new THREE.TorusGeometry(0.05, 0.015, 6, 12, Math.PI), m, g, [0.05, 0.7, 0]); mesh(box(0.06, 0.015, 0.02), m, g, [-0.025, 0.005, 0], [0, 0, 0.3]); },
};
// ajoutés pour le Short 3D « figer le temps » (29/11)
PROPS.fly_insect = (g) => {   // mouche (figée en plein vol quand le temps s'arrête) : agrandie pour rester lisible
  const f = new THREE.Group(); f.position.y = 0.05; f.scale.setScalar(2.2); g.add(f);
  mesh(sph(0.012, 12, 8), T('#22242c'), f, [0, 0, 0], [0, 0, 0], [1, 0.8, 1.4]); mesh(sph(0.008, 10, 8), T('#22242c'), f, [0, 0.002, 0.016]);
  for (const s of [-1, 1]) { mesh(sph(0.004, 8, 6), basic('#d8302a'), f, [s * 0.006, 0.006, 0.021]);
    mesh(new THREE.CircleGeometry(0.014, 14), basic('#cfe8ff', { transparent: true, opacity: 0.7, side: THREE.DoubleSide }), f, [s * 0.014, 0.01, -0.004], [-1.2, s * 0.5, 0], [1, 0.55, 1]); }
};
PROPS.flan = (g) => {   // dessert de cantine (flan caramel dans sa coupelle)
  mesh(cyl(0.06, 0.05, 0.02, 20), T('#f4f4f4'), g, [0, 0.01, 0]);
  mesh(cyl(0.035, 0.045, 0.045, 20), T('#f6d27a'), g, [0, 0.042, 0]); mesh(cyl(0.035, 0.035, 0.008, 20), T('#a8641a', { ov: false }), g, [0, 0.067, 0]);
};
PROPS.goal = (g) => {   // cage de foot avec filet
  const W = 3, H = 1.6, D = 1.0, m = T('#f4f4f4');
  for (const x of [-W / 2, W / 2]) mesh(cyl(0.05, 0.05, H, 10), m, g, [x, H / 2, 0]);
  mesh(cyl(0.05, 0.05, W + 0.1, 10), m, g, [0, H, 0], [0, 0, Math.PI / 2]);
  const net = basic('#ffffff', { wireframe: true, transparent: true, opacity: 0.5 });
  mesh(new THREE.PlaneGeometry(W, H, 14, 8), net, g, [0, H / 2, -D]); mesh(new THREE.PlaneGeometry(W, D, 14, 5), net, g, [0, H, -D / 2], [Math.PI / 2, 0, 0]);
  for (const x of [-W / 2, W / 2]) mesh(new THREE.PlaneGeometry(D, H, 5, 8), net, g, [x, H / 2, -D / 2], [0, Math.PI / 2, 0]);
};

export const PROP_ALIASES = { telephone: 'phone', livre: 'book', copie: 'paper', gateau: 'cake', tasse: 'cup', sac: 'backpack', chat: 'cat', chien: 'dog', lit: 'bed', canape: 'sofa', voiture: 'car', arbre: 'tree', bouteille: 'bottle', plaid: 'blanket', cartes: 'cards', projecteur: 'projector', bouton: 'button', haut_parleur: 'speaker', interphone: 'speaker', canne_a_peche: 'fishing_rod', trappe: 'hatch', oiseau: 'bird', lapin: 'rabbit', dinosaure: 'dinosaur', pied_de_biche: 'crowbar', trousse: 'pencil_case', chewing_gum_pack: 'chewing_gum', gum: 'chewing_gum', regle: 'ruler', cables_ascenseur: 'cables', escalier: 'stairs', escaliers: 'stairs', horloge: 'clock', pendule: 'clock', montre: 'watch', wristwatch: 'watch', polaroid: 'photo', mouche: 'fly_insect', insect: 'fly_insect', dessert: 'flan', pudding: 'flan', but: 'goal', cage: 'goal' };
Object.assign(PROPS, PROPS2); Object.assign(PROP_ALIASES, PROP_ALIASES2);   // série « Le monstre » (01/12)
Object.assign(PROPS, PROPS3); Object.assign(PROP_ALIASES, PROP_ALIASES3);   // série « TA crush » (01/12)
Object.assign(PROPS, PROPS4); Object.assign(PROP_ALIASES, PROP_ALIASES4);   // « Le monstre » partie 2 (01/12)
Object.assign(PROPS, PROPS5); Object.assign(PROP_ALIASES, PROP_ALIASES5);   // « Tu te réveilles dans le corps de… » ép. 1 (02/12)
Object.assign(PROPS, PROPS6); Object.assign(PROP_ALIASES, PROP_ALIASES6); Object.assign(PROPS, PROPS_BUS); Object.assign(PROP_ALIASES, PROP_ALIASES_BUS);   // série « Le patron tyran » (02/12)
Object.assign(PROPS, PROPS_FOREST); Object.assign(PROP_ALIASES, PROP_ALIASES_FOREST);   // forêt (03/12)
Object.assign(PROPS, PROPS_MONSTRE); Object.assign(PROP_ALIASES, PROP_ALIASES_MONSTRE);   // « Le monstre » P3 (02/12)
Object.assign(PROPS, PROPS_MONSTRE_FILM); Object.assign(PROP_ALIASES, PROP_ALIASES_MONSTRE_FILM);   // vidéo longue « Le monstre » (06/12)
Object.assign(PROPS, PROPS_FOREST_EXTRA); Object.assign(PROP_ALIASES, PROP_ALIASES_FOREST_EXTRA);   // vidéo longue « perdus dans la forêt » (03/12)
Object.assign(PROPS, PROPS_QI); Object.assign(PROP_ALIASES, PROP_ALIASES_QI);   // série « QI infini » (09/12)

/** Construit l'objet (repli : paquet-cadeau avec étiquette si le nom est inconnu). */
export function makeProp(name, label = '') {
  const g = new THREE.Group(); g.name = 'prop:' + name;
  const key = PROPS[name] ? name : PROP_ALIASES[name];
  if (key) PROPS[key](g, label);
  else { PROPS.gift(g, label || name); g.userData.missing = true; }
  return g;
}
Object.assign(PROPS, PROPS5); Object.assign(PROP_ALIASES, PROP_ALIASES5);   // « Le monstre » partie 3 (02/12)
