// Objets FORÊT (03/12) pour la longue « perdus dans la forêt » : boussole, téléphone et sa batterie, couverture de survie,
// barre de céréales, chips, gourde, briquet, couteau suisse, carnet, carte, bouleau, sapin tombé, SOS en branches,
// hélicoptère, feu de camp, brancard, page arrachée, sanglier, laie et marcassins.
// Même convention : (g = groupe, label), posé sur y = 0, taille réelle en mètres, primitives toon + textures peintes.
import { THREE, toon, basic, glow, mesh, box, cyl, sph, canvasTex, tr } from './core.js';
import { pine, birch as birchTree, campfire as fire, log } from './forest_kit.js';

const T = (c, o) => toon(c, o);
const texC = new Map();
const tex = (key, w, h, draw) => { if (!texC.has(key)) texC.set(key, canvasTex(w, h, draw)); return texC.get(key); };
const F = 'Montserrat, DejaVu Sans';

const compassTex = () => tex('compass', 256, 256, (c, W, H) => {
  c.fillStyle = '#f4ecd8'; c.beginPath(); c.arc(W / 2, H / 2, 124, 0, 7); c.fill();
  c.strokeStyle = '#2a2026'; c.lineWidth = 4; for (let i = 0; i < 36; i++) { const a = i / 36 * 6.283, r0 = i % 9 === 0 ? 92 : 104; c.beginPath(); c.moveTo(W / 2 + Math.cos(a) * r0, H / 2 + Math.sin(a) * r0); c.lineTo(W / 2 + Math.cos(a) * 116, H / 2 + Math.sin(a) * 116); c.stroke(); }
  c.fillStyle = '#2a2026'; c.font = `900 34px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle';
  c.fillText('N', W / 2, 52); c.fillText('S', W / 2, H - 52); c.fillText(tr('O', 'W'), 52, H / 2); c.fillText(tr('E', 'E'), W - 52, H / 2);
});
const phoneTex = (label) => tex('phb' + label, 160, 300, (c, W, H) => {
  c.fillStyle = '#10131c'; c.fillRect(0, 0, W, H); const pct = parseInt(label) || 12, low = pct <= 15;
  c.fillStyle = '#e8eaf0'; c.font = `700 40px ${F}`; c.textAlign = 'center'; c.fillText('9:30', W / 2, 70);
  c.strokeStyle = low ? '#ff3a2a' : '#5ae07a'; c.lineWidth = 6; c.strokeRect(34, 110, 80, 40); c.fillStyle = c.strokeStyle; c.fillRect(116, 120, 8, 20); c.fillRect(40, 116, 68 * pct / 100, 28);
  c.fillStyle = low ? '#ff5a4a' : '#ffffff'; c.font = `900 46px ${F}`; c.fillText((label || '12 %').replace('%', ' %').replace('  ', ' '), W / 2, 210);
  c.fillStyle = '#8a8a96'; c.font = `600 18px ${F}`; c.fillText(tr('Pas de réseau', 'No signal'), W / 2, 250);
});
const mapTex = () => tex('fmap', 256, 200, (c, W, H) => {
  c.fillStyle = '#eef0d8'; c.fillRect(0, 0, W, H);
  for (let i = 0; i < 14; i++) { c.strokeStyle = `rgba(160,110,60,0.5)`; c.lineWidth = 1.5; c.beginPath(); c.ellipse(W * 0.5 + Math.sin(i) * 20, H * 0.5, 20 + i * 9, 12 + i * 6, 0.4, 0, 7); c.stroke(); }
  c.fillStyle = 'rgba(80,160,80,0.35)'; c.fillRect(20, 20, 90, 70); c.fillRect(150, 110, 90, 70);
  c.strokeStyle = '#3a7ad8'; c.lineWidth = 4; c.beginPath(); c.moveTo(0, 150); c.bezierCurveTo(80, 120, 160, 180, W, 140); c.stroke();
  c.strokeStyle = '#d8302a'; c.lineWidth = 3; c.setLineDash([6, 5]); c.beginPath(); c.moveTo(30, 180); c.lineTo(90, 110); c.lineTo(170, 70); c.lineTo(220, 40); c.stroke(); c.setLineDash([]);
  for (const [x, y, n] of [[90, 110, 1], [170, 70, 2], [220, 40, 3]]) { c.strokeStyle = '#d8302a'; c.lineWidth = 3; c.beginPath(); c.arc(x, y, 9, 0, 7); c.stroke(); c.fillStyle = '#d8302a'; c.font = `800 14px ${F}`; c.fillText(n, x + 12, y - 8); }
  c.strokeStyle = '#2a2026'; c.lineWidth = 4; c.strokeRect(2, 2, W - 4, H - 4);
});
const pageTex = (label) => tex('page' + label, 200, 260, (c, W, H) => {
  c.fillStyle = '#fbf8ee'; c.fillRect(0, 0, W, H); c.strokeStyle = 'rgba(90,140,220,0.45)'; c.lineWidth = 1.5; for (let y = 40; y < H; y += 22) { c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); }
  c.strokeStyle = 'rgba(220,80,80,0.5)'; c.beginPath(); c.moveTo(26, 0); c.lineTo(26, H); c.stroke();
  c.fillStyle = '#2a3a8a'; c.font = `italic 600 19px ${F}`; const words = (label || tr('Je dois lui dire avant lundi…', 'I have to tell him before Monday…')).split(' '); let line = '', y = 58;
  for (const w of words) { const t = line ? line + ' ' + w : w; if (c.measureText(t).width > W - 46 && line) { c.fillText(line, 34, y); y += 22; line = w; } else line = t; } c.fillText(line, 34, y);
  c.fillStyle = '#d8d0c0'; c.beginPath(); c.moveTo(0, 0); for (let x = 0; x <= W; x += 10) c.lineTo(x, 6 + (x / 10 % 2) * 6); c.lineTo(W, 0); c.fill();   // bord arraché
});
const wrapTex = (key, col, text, fg = '#ffffff') => tex(key, 256, 128, (c, W, H) => { c.fillStyle = col; c.fillRect(0, 0, W, H); c.fillStyle = 'rgba(255,255,255,0.25)'; c.fillRect(0, 10, W, 14); c.fillStyle = fg; c.font = `900 40px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(text, W / 2, H / 2 + 6); });

/** Animal à quatre pattes stylisé (corps ovale poilu, groin, défenses, oreilles, queue). */
function boarBody(g, s, { col = '#3a2a22', stripes = false, tusks = true } = {}) {
  const m = T(col), dk = T('#1e1612');
  mesh(sph(0.5 * s, 18, 14), m, g, [0, 0.55 * s, 0]).scale.set(1.5, 1, 1);
  mesh(sph(0.36 * s, 14, 12), m, g, [0.72 * s, 0.6 * s, 0]).scale.set(1.2, 0.95, 0.95);   // tête
  mesh(cyl(0.12 * s, 0.14 * s, 0.22 * s, 12), T('#5a3e34'), g, [1.08 * s, 0.52 * s, 0], [0, 0, Math.PI / 2]);   // groin
  for (const z of [-0.05, 0.05]) mesh(sph(0.025 * s, 6, 5), basic('#1a1010'), g, [1.2 * s, 0.53 * s, z * s]);
  for (const z of [-0.16, 0.16]) { mesh(new THREE.ConeGeometry(0.09 * s, 0.22 * s, 6), dk, g, [0.68 * s, 0.92 * s, z * s], [z > 0 ? 0.3 : -0.3, 0, -0.2]); mesh(sph(0.04 * s, 8, 6), basic('#ffd84a'), g, [0.98 * s, 0.7 * s, z * 1.3 * s]); mesh(sph(0.02 * s, 6, 5), basic('#1a1010'), g, [1.01 * s, 0.7 * s, z * 1.32 * s]); }
  if (tusks) for (const z of [-0.1, 0.1]) mesh(new THREE.ConeGeometry(0.025 * s, 0.14 * s, 6), T('#f4ecd8'), g, [1.1 * s, 0.46 * s, z * s], [0, 0, -0.6]);
  for (let i = 0; i < 9; i++) mesh(new THREE.ConeGeometry(0.05 * s, 0.2 * s, 4), dk, g, [(0.5 - i * 0.12) * s, 1.0 * s, 0], [0, 0, 0.2]);   // crête de poils
  for (const [x, z] of [[0.45, -0.22], [0.45, 0.22], [-0.45, -0.22], [-0.45, 0.22]]) mesh(cyl(0.07 * s, 0.06 * s, 0.4 * s, 8), dk, g, [x * s, 0.2 * s, z * s]);
  mesh(cyl(0.015 * s, 0.02 * s, 0.25 * s, 5), dk, g, [-0.78 * s, 0.6 * s, 0], [0, 0, 1.0]);
  if (stripes) for (let i = 0; i < 4; i++) mesh(box(0.9 * s, 0.035 * s, 0.03 * s), T('#e8d0a0'), g, [0, 0.6 * s + (i - 1.5) * 0.12 * s, 0.5 * s - Math.abs(i - 1.5) * 0.03 * s]);   // rayures de marcassin
  return g;
}

export const PROPS_FOREST = {
  compass: (g) => { mesh(cyl(0.05, 0.05, 0.018, 28), T('#b87a3a'), g, [0, 0.009, 0]); mesh(new THREE.TorusGeometry(0.05, 0.006, 8, 28), T('#d89a4a'), g, [0, 0.018, 0], [Math.PI / 2, 0, 0]);
    mesh(new THREE.CircleGeometry(0.044, 28), basic('#ffffff', { map: compassTex() }), g, [0, 0.0185, 0], [-Math.PI / 2, 0, 0]);
    mesh(new THREE.ConeGeometry(0.008, 0.04, 4), basic('#e8262a'), g, [0, 0.021, -0.02], [-Math.PI / 2, 0, 0]); mesh(new THREE.ConeGeometry(0.008, 0.04, 4), basic('#2a2a34'), g, [0, 0.021, 0.02], [Math.PI / 2, 0, 0]);
    mesh(new THREE.TorusGeometry(0.012, 0.003, 6, 12), T('#d89a4a'), g, [0, 0.01, -0.058]); g.userData.flat = true; },
  phone_battery: (g, label) => { mesh(box(0.075, 0.008, 0.15, 0.01), T('#1a1a22'), g, [0, 0.004, 0]); mesh(new THREE.PlaneGeometry(0.068, 0.138), basic('#ffffff', { map: phoneTex(label || '12 %') }), g, [0, 0.0085, 0], [-Math.PI / 2, 0, 0]); g.userData.flat = true; },
  survival_blanket: (g) => { const m = T('#e8b830', { side: THREE.DoubleSide }); const geo = new THREE.PlaneGeometry(1.4, 1.0, 10, 8); const p = geo.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 9) * 0.03 + Math.cos(p.getY(i) * 11) * 0.03); geo.computeVertexNormals(); mesh(geo, m, g, [0, 0.05, 0], [-Math.PI / 2, 0, 0]); mesh(geo, T('#c8ccd4', { side: THREE.DoubleSide }), g, [0, 0.04, 0], [-Math.PI / 2, 0, 0.02]); },
  cereal_bar: (g) => { mesh(box(0.12, 0.02, 0.035, 0.005), T('#ffffff', { map: wrapTex('bar', '#2a7ad8', tr('CÉRÉALES', 'GRANOLA')) }), g, [0, 0.01, 0]); },
  chips_bag: (g) => { mesh(box(0.2, 0.06, 0.28, 0.03), T('#ffffff', { map: wrapTex('chips', '#e8302a', 'CHIPS', '#ffe04a') }), g, [0, 0.03, 0], [0, 0, 0.1]); for (let i = 0; i < 4; i++) mesh(sph(0.018, 6, 4), T('#f2c84a'), g, [0.12 + i * 0.03, 0.01, 0.05 * (i % 2)]); },
  water_bottle: (g) => { mesh(cyl(0.038, 0.04, 0.22, 16), T('#b8c4cc'), g, [0, 0.11, 0]); mesh(cyl(0.022, 0.03, 0.03, 12), T('#a8b4bc'), g, [0, 0.235, 0]); mesh(cyl(0.024, 0.024, 0.03, 12), T('#1a1a22'), g, [0, 0.26, 0]); mesh(new THREE.TorusGeometry(0.02, 0.004, 6, 12), T('#1a1a22'), g, [0, 0.285, 0]); mesh(box(0.06, 0.05, 0.002), T('#e8302a'), g, [0, 0.12, 0.04]); },
  lighter: (g) => { mesh(box(0.022, 0.07, 0.012, 0.004), T('#e8302a'), g, [0, 0.035, 0]); mesh(box(0.02, 0.015, 0.012), T('#c8c8d0'), g, [0, 0.077, 0]); },
  swiss_knife: (g) => { mesh(box(0.09, 0.02, 0.025, 0.008), T('#d8262a'), g, [0, 0.012, 0]); mesh(box(0.012, 0.004, 0.012), T('#ffffff'), g, [0, 0.0225, 0]); mesh(box(0.07, 0.004, 0.016), T('#d8dce0'), g, [0.07, 0.014, 0.0], [0, 0.4, 0]); },
  notebook: (g) => { mesh(box(0.15, 0.02, 0.2, 0.006), T('#3a2a4a'), g, [0, 0.01, 0]); mesh(box(0.14, 0.016, 0.19), T('#f4ecd8'), g, [0.004, 0.01, 0]); mesh(box(0.152, 0.003, 0.02), T('#e8c23a'), g, [0, 0.021, 0.05]); },
  map: (g) => { mesh(new THREE.PlaneGeometry(0.4, 0.31), basic('#ffffff', { map: mapTex(), side: THREE.DoubleSide }), g, [0, 0.003, 0], [-Math.PI / 2, 0, 0.05]); g.userData.flat = true; },
  birch: (g) => { birchTree(g, 0, 0, 5); },
  fallen_pine: (g) => { const t = new THREE.Group(); t.rotation.z = Math.PI / 2 - 0.15; t.position.set(-2.5, 0.25, 0); g.add(t); pine(t, 0, 0, 6, 9); },
  pine_tree: (g) => { pine(g, 0, 0, 7, 4); },
  sos_branches: (g) => { const m = T('#6a4a32'); const seg = (x0, z0, x1, z1) => { const L = Math.hypot(x1 - x0, z1 - z0); mesh(cyl(0.05, 0.06, L, 6), m, g, [(x0 + x1) / 2, 0.05, (z0 + z1) / 2], [0, -Math.atan2(z1 - z0, x1 - x0), Math.PI / 2]); };
    const S = (ox) => { seg(ox + 0.5, -0.6, ox - 0.4, -0.6); seg(ox - 0.4, -0.6, ox - 0.4, 0); seg(ox - 0.4, 0, ox + 0.5, 0); seg(ox + 0.5, 0, ox + 0.5, 0.6); seg(ox + 0.5, 0.6, ox - 0.4, 0.6); };
    S(-1.6); for (let i = 0; i < 10; i++) { const a = i / 10 * 6.283; seg(Math.cos(a) * 0.55, Math.sin(a) * 0.65, Math.cos(a + 0.63) * 0.55, Math.sin(a + 0.63) * 0.65); } S(1.6); },
  helicopter: (g) => { const r = new THREE.Group(); r.scale.setScalar(0.7); g.add(r);
    mesh(sph(1.0, 18, 14), T('#d8302a'), r, [0, 0, 0]).scale.set(1.6, 1, 1); mesh(sph(0.75, 16, 12), basic('#9fd0ff'), r, [1.0, 0.1, 0]).scale.set(0.8, 0.8, 0.9);
    mesh(cyl(0.18, 0.08, 3.2, 10), T('#d8302a'), r, [-2.5, 0.3, 0], [0, 0, Math.PI / 2]); mesh(box(0.1, 0.9, 0.1), T('#2a2a30'), r, [-4.0, 0.6, 0]);
    mesh(cyl(0.05, 0.05, 0.4, 6), T('#2a2a30'), r, [0, 1.15, 0]); const rot = mesh(box(6, 0.05, 0.25), T('#2a2a30'), r, [0, 1.35, 0]); const rot2 = mesh(box(0.25, 0.05, 6), T('#2a2a30'), r, [0, 1.35, 0]);
    for (const z of [-0.7, 0.7]) mesh(box(2.4, 0.08, 0.08), T('#2a2a30'), r, [0, -1.1, z]); mesh(box(1.6, 0.25, 0.02), T('#ffffff'), r, [0, -0.1, 1.0]);
    r.userData.tick = (t) => { rot.rotation.y = t * 30; rot2.rotation.y = t * 30; }; g.userData.tick = r.userData.tick; },
  campfire: (g) => { const f = fire(g, 0, 0, { lit: true }); g.userData.tick = f.userData.tick; },
  campfire_dead: (g) => { const f = fire(g, 0, 0, { lit: false, dead: true }); g.userData.tick = f.userData.tick; },
  stretcher: (g) => { mesh(box(0.6, 0.06, 2.0, 0.02), T('#e8302a'), g, [0, 0.45, 0]); mesh(box(0.56, 0.08, 1.9), T('#f4f4f4'), g, [0, 0.5, 0]); for (const x of [-0.3, 0.3]) mesh(cyl(0.02, 0.02, 2.3, 6), T('#c8ccd4'), g, [x, 0.46, 0], [Math.PI / 2, 0, 0]);
    for (const x of [-0.25, 0.25]) for (const z of [-0.8, 0.8]) { mesh(cyl(0.015, 0.015, 0.42, 6), T('#c8ccd4'), g, [x, 0.22, z]); mesh(cyl(0.05, 0.05, 0.03, 10), T('#1a1a1a'), g, [x, 0.05, z], [0, 0, Math.PI / 2]); } },
  torn_page: (g, label) => { mesh(new THREE.PlaneGeometry(0.2, 0.26), basic('#ffffff', { map: pageTex(label), side: THREE.DoubleSide }), g, [0, 0.003, 0], [-Math.PI / 2, 0, 0.1]); g.userData.flat = true; },
  boar: (g) => { boarBody(g, 1.0); },
  sow: (g) => { boarBody(g, 0.9, { col: '#4a362a', tusks: false }); },
  piglet: (g) => { const a = new THREE.Group(); g.add(a); boarBody(a, 0.38, { col: '#8a5a3a', stripes: true, tusks: false });
    const b = new THREE.Group(); b.position.set(-0.5, 0, 0.45); b.rotation.y = 0.5; g.add(b); boarBody(b, 0.34, { col: '#8a5a3a', stripes: true, tusks: false }); },
  firewood: (g) => { for (let i = 0; i < 5; i++) mesh(cyl(0.04, 0.05, 0.6, 6), T('#6a4a32'), g, [(i % 3) * 0.1, 0.05 + Math.floor(i / 3) * 0.09, 0], [Math.PI / 2, 0, 0]); },
  log: (g) => { log(g, 0, 0, 2.2, 0, 0.2); },
};
export const PROP_ALIASES_FOREST = {
  boussole: 'compass', batterie: 'phone_battery', phone_low: 'phone_battery', couverture_survie: 'survival_blanket', emergency_blanket: 'survival_blanket',
  barre_cereales: 'cereal_bar', granola_bar: 'cereal_bar', chips: 'chips_bag', gourde: 'water_bottle', briquet: 'lighter', couteau_suisse: 'swiss_knife', knife: 'swiss_knife',
  carnet: 'notebook', diary: 'notebook', carte: 'map', bouleau: 'birch', sapin_tombe: 'fallen_pine', sos: 'sos_branches', helico: 'helicopter', helicoptere: 'helicopter',
  feu: 'campfire', feu_de_camp: 'campfire', brancard: 'stretcher', page: 'torn_page', page_arrachee: 'torn_page', sanglier: 'boar', laie: 'sow', marcassins: 'piglet', marcassin: 'piglet',
  bois: 'firewood', tronc: 'log',
};
