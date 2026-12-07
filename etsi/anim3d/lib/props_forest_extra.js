// Objets 3D en plus de props_forest.js pour la longue « perdus dans la forêt » (03/12) : boussole qui s'affole, aimant,
// coque à rabat, carte sur l'écran, cheville gonflée, mains serrées, « 3 3 3 3 » dans la terre, racines géantes, rochers
// moussus, ruisseau, balise, panneau, SOS, camionnette de gendarmerie, ambulance, gourde qui bout…
// Même convention : (g = groupe, label), posé sur y = 0, taille réelle en mètres, primitives toon.
import { THREE, toon, basic, glow, mesh, box, cyl, sph, cap, canvasTex, tr } from './core.js';

const T = (c, o) => toon(c, o);
const texCache = new Map();
const tex = (key, w, h, draw) => { if (!texCache.has(key)) texCache.set(key, canvasTex(w, h, draw)); return texCache.get(key); };
const F = 'Montserrat, DejaVu Sans';

function wrap(c, text, x, y, maxW, lh) { const words = String(text).split(' '); let line = ''; for (const w of words) { const t = line ? line + ' ' + w : w; if (c.measureText(t).width > maxW && line) { c.fillText(line, x, y); y += lh; line = w; } else line = t; } if (line) c.fillText(line, x, y); return y; }
function phoneBody(g, w = 0.078, h = 0.16, col = '#20222c') {
  mesh(box(w, h, 0.011, 0.012), T(col), g, [0, h / 2, 0]);
  mesh(box(w - 0.008, h - 0.008, 0.002, 0.008), T('#0a0a10', { ov: false }), g, [0, h / 2, 0.0055]);
}
const screenOn = (g, texture, w = 0.068, h = 0.15) => mesh(new THREE.PlaneGeometry(w, h), glow('#ffffff', { map: texture }), g, [0, 0.08, 0.0068]);

// ---------- textures ----------
const mapScreenTex = () => tex('phone_map', 300, 600, (c, W, H) => {
  c.fillStyle = '#3f8f4a'; c.fillRect(0, 0, W, H);
  for (let i = 0; i < 260; i++) { c.fillStyle = i % 2 ? '#357d40' : '#4a9a52'; c.beginPath(); c.arc((i * 73) % W, (i * 131) % H, 10 + (i % 5) * 3, 0, 7); c.fill(); }
  c.strokeStyle = 'rgba(255,255,255,0.18)'; c.lineWidth = 2; for (let x = 0; x < W; x += 60) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, H); c.stroke(); } for (let y = 0; y < H; y += 60) { c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); }
  c.fillStyle = 'rgba(40,120,255,0.25)'; c.beginPath(); c.arc(W / 2, H / 2, 60, 0, 7); c.fill(); c.fillStyle = '#ffffff'; c.beginPath(); c.arc(W / 2, H / 2, 20, 0, 7); c.fill(); c.fillStyle = '#2a7aff'; c.beginPath(); c.arc(W / 2, H / 2, 14, 0, 7); c.fill();
  c.fillStyle = 'rgba(16,16,24,0.85)'; c.fillRect(0, H - 90, W, 90); c.fillStyle = '#ffffff'; c.font = `800 24px ${F}`; c.textAlign = 'center'; c.fillText(tr('Aucune route à proximité', 'No road nearby'), W / 2, H - 40);
});
const dialTex = (spin) => tex('dial_' + spin, 512, 512, (c, W, H) => {
  const r = W / 2; c.fillStyle = '#f6ecd0'; c.beginPath(); c.arc(r, r, r - 6, 0, 7); c.fill();
  c.strokeStyle = '#3a2a1a'; c.lineWidth = 4; for (let i = 0; i < 72; i++) { const a = i * Math.PI / 36, l = i % 9 === 0 ? 40 : 18; c.beginPath(); c.moveTo(r + Math.cos(a) * (r - 14), r + Math.sin(a) * (r - 14)); c.lineTo(r + Math.cos(a) * (r - 14 - l), r + Math.sin(a) * (r - 14 - l)); c.stroke(); }
  c.fillStyle = '#3a2a1a'; c.font = `900 64px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle';
  [['N', 0], ['E', 1], ['S', 2], [tr('O', 'W'), 3]].forEach(([t, k]) => { const a = -Math.PI / 2 + k * Math.PI / 2; c.fillStyle = k === 0 ? '#c0121a' : '#3a2a1a'; c.fillText(t, r + Math.cos(a) * (r - 100), r + Math.sin(a) * (r - 100)); });
  // aiguille : nord rouge ; folle = traits de mouvement
  c.save(); c.translate(r, r); c.rotate(spin ? 1.9 : 0);
  c.fillStyle = '#d8202a'; c.beginPath(); c.moveTo(0, -r * 0.62); c.lineTo(26, 0); c.lineTo(-26, 0); c.fill();
  c.fillStyle = '#e8e8ec'; c.beginPath(); c.moveTo(0, r * 0.62); c.lineTo(26, 0); c.lineTo(-26, 0); c.fill(); c.restore();
  if (spin) { c.strokeStyle = 'rgba(216,32,42,0.55)'; c.lineWidth = 8; for (const a0 of [-0.6, 0.9, 2.6]) { c.beginPath(); c.arc(r, r, r * 0.5, a0, a0 + 0.9); c.stroke(); } }
  c.fillStyle = '#b88a3a'; c.beginPath(); c.arc(r, r, 18, 0, 7); c.fill();
});
const dirtTex = () => tex('dirt3333', 512, 256, (c, W, H) => {
  c.fillStyle = '#6a4a2e'; c.fillRect(0, 0, W, H); for (let i = 0; i < 400; i++) { c.fillStyle = i % 3 ? '#5a3e26' : '#7a5838'; c.fillRect((i * 37) % W, (i * 91) % H, 4, 4); }
  c.strokeStyle = '#2a1a0e'; c.lineWidth = 14; c.lineCap = 'round'; c.font = `900 150px "Comic Sans MS", "Patrick Hand", cursive`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = '#2a1a0e';
  c.fillText('3  3  3  3', W / 2, H / 2 + 6);
});
const signTex = (label) => tex('sign_' + label, 512, 256, (c, W, H) => {
  c.fillStyle = '#7a4a22'; c.fillRect(0, 0, W, H); for (let y = 0; y < H; y += 32) { c.fillStyle = y % 64 ? '#6a3e1a' : '#845226'; c.fillRect(0, y, W, 30); }
  c.fillStyle = '#f6ecd0'; c.font = `900 44px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle';
  const words = String(label || tr('SENTIER', 'TRAIL')).split(' '); const mid = Math.ceil(words.length / 2);
  c.fillText(words.slice(0, mid).join(' '), W / 2, H * 0.36); c.fillText(words.slice(mid).join(' '), W / 2, H * 0.68);
});
const vanTex = () => tex('gendarmerie', 512, 128, (c, W, H) => { c.fillStyle = '#1f3a8a'; c.fillRect(0, 0, W, H); c.fillStyle = '#ffffff'; c.font = `900 56px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(tr('GENDARMERIE', 'POLICE'), W / 2, H / 2 + 4); });
const ambuTex = () => tex('ambulance', 512, 128, (c, W, H) => { c.fillStyle = '#ffffff'; c.fillRect(0, 0, W, H); c.fillStyle = '#e8262a'; c.font = `900 50px ${F}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(tr('POMPIERS', 'AMBULANCE'), W / 2, H / 2 + 4); });

function bottle(g) { mesh(cyl(0.04, 0.04, 0.22, 18), T('#9aa4b4'), g, [0, 0.11, 0]); mesh(cyl(0.03, 0.04, 0.04, 18), T('#9aa4b4'), g, [0, 0.24, 0]); mesh(cyl(0.025, 0.025, 0.03, 14), T('#2a2a34'), g, [0, 0.275, 0]); }


// ---------- arbres / nature ----------
function pine(g, h = 4, col = '#2a6a3a') {
  mesh(cyl(0.12, 0.18, h * 0.3, 10), T('#5a3a22'), g, [0, h * 0.15, 0]);
  [[1.1, 0.42], [0.9, 0.58], [0.68, 0.74], [0.45, 0.88]].forEach(([r, y], i) => mesh(new THREE.ConeGeometry(r * h / 4, h * 0.32, 12), T(i % 2 ? col : '#24603a'), g, [0, h * y, 0]));
}
function flames(g, s = 1) {
  mesh(new THREE.ConeGeometry(0.16 * s, 0.5 * s, 10), glow('#ff8a1a', { transparent: true, opacity: 0.92 }), g, [0, 0.3 * s, 0]);
  mesh(new THREE.ConeGeometry(0.1 * s, 0.36 * s, 10), glow('#ffd84a'), g, [0.04 * s, 0.24 * s, 0.02]);
  mesh(new THREE.ConeGeometry(0.08 * s, 0.3 * s, 8), glow('#ff5a1a', { transparent: true, opacity: 0.85 }), g, [-0.1 * s, 0.2 * s, -0.04]);
  const l = new THREE.PointLight('#ff9a3a', 3.2, 6, 1.6); l.position.set(0, 0.5 * s, 0); g.add(l);
}
function logs(g, burnt = false) {
  for (let i = 0; i < 5; i++) { const a = i * Math.PI * 2 / 5; mesh(cyl(0.045, 0.05, 0.6, 8), T(burnt ? '#2a2420' : '#6a4422'), g, [Math.cos(a) * 0.12, 0.12, Math.sin(a) * 0.12], [Math.sin(a) * 0.9, 0, -Math.cos(a) * 0.9]); }
  for (let i = 0; i < 9; i++) { const a = i * Math.PI * 2 / 9; mesh(sph(0.07, 8, 6), T('#7a7a80'), g, [Math.cos(a) * 0.38, 0.04, Math.sin(a) * 0.38], [0, 0, 0], [1, 0.6, 1]); }
}

export const PROPS_FOREST_EXTRA = {
  // boussole en cuivre du grand-père (label « N » : aiguille sur le nord)
  // la même, aiguille qui s'affole (aimant à côté)
  compass_spin: (g) => { mesh(cyl(0.06, 0.062, 0.022, 32), T('#b87a2a'), g, [0, 0.011, 0]); mesh(new THREE.TorusGeometry(0.058, 0.006, 8, 32), T('#d8a040'), g, [0, 0.022, 0], [Math.PI / 2, 0, 0]); mesh(new THREE.CircleGeometry(0.054, 32), basic('#ffffff', { map: dialTex(true) }), g, [0, 0.0225, 0], [-Math.PI / 2, 0, 0]); },
  // téléphone qui affiche sa batterie (label : « 12 % », « 9 % · AUCUN RÉSEAU », « 0 % »)
  phone_map: (g) => { phoneBody(g); screenOn(g, mapScreenTex()); },
  // téléphone éteint dans une coque à rabat… qui ferme avec un aimant
  phone_flip_case: (g) => { phoneBody(g, 0.078, 0.16, '#101014'); mesh(box(0.082, 0.165, 0.006, 0.01), T('#8a2a3a'), g, [-0.085, 0.08, -0.004]); mesh(box(0.03, 0.02, 0.016, 0.004), T('#8a2a3a'), g, [0.045, 0.12, 0.002]); mesh(cyl(0.008, 0.008, 0.004, 12), T('#c8c8d0'), g, [0.055, 0.12, 0.011], [Math.PI / 2, 0, 0]); },
  // aimant en fer à cheval (gros plan de la révélation)
  magnet: (g) => { const m = T('#e8262a'); mesh(new THREE.TorusGeometry(0.05, 0.018, 10, 24, Math.PI), m, g, [0, 0.1, 0]); for (const x of [-0.05, 0.05]) { mesh(cyl(0.018, 0.018, 0.05, 12), m, g, [x, 0.075, 0]); mesh(cyl(0.018, 0.018, 0.022, 12), T('#d8d8e0'), g, [x, 0.04, 0]); } },
  // carte papier pliée (label : texte en rouge sur la carte)
  // le carnet « privé » d'Inès (couverture violette, élastique)
  // page arrachée du carnet : adresse à Marseille + « Elle n'a jamais perdu personne. Viens me retrouver. »
  // vivres
  water_bottle_boil: (g) => { logs(g); flames(g, 0.7); const b = new THREE.Group(); b.position.set(0, 0.28, 0); b.rotation.z = 0.1; g.add(b); bottle(b); for (let i = 0; i < 6; i++) mesh(sph(0.035 + i * 0.008, 10, 8), basic('#ffffff', { transparent: true, opacity: 0.55 - i * 0.07, depthWrite: false }), g, [0.02 * Math.sin(i * 2), 0.62 + i * 0.07, 0]); },
  pebble: (g) => { mesh(sph(0.03, 14, 10), T('#9a9aa4'), g, [0, 0.02, 0], [0, 0, 0], [1.3, 0.7, 1]); mesh(box(0.02, 0.001, 0.003), T('#f4f4f4', { ov: false }), g, [0, 0.042, 0], [0, 0.5, 0]); },
  stick: (g) => { mesh(cyl(0.012, 0.016, 0.7, 8), T('#6a4422'), g, [0, 0.35, 0], [0, 0, 0.15]); },
  branch: (g) => { mesh(cyl(0.025, 0.035, 1.2, 8), T('#6a4422'), g, [0, 0.03, 0], [0, 0, Math.PI / 2]); for (let i = 0; i < 4; i++) mesh(cyl(0.008, 0.012, 0.3, 6), T('#6a4422'), g, [-0.4 + i * 0.25, 0.08, 0.05 * (i % 2 ? 1 : -1)], [0.6 * (i % 2 ? 1 : -1), 0, 0.5]); for (let i = 0; i < 4; i++) mesh(new THREE.ConeGeometry(0.08, 0.2, 8), T('#2a6a3a'), g, [-0.4 + i * 0.25, 0.2, 0.12 * (i % 2 ? 1 : -1)]); },
  sweater: (g) => { mesh(box(0.42, 0.06, 0.34, 0.03), T('#1fb8b0'), g, [0, 0.03, 0]); for (const s of [-1, 1]) mesh(box(0.16, 0.05, 0.1, 0.02), T('#1fb8b0'), g, [s * 0.26, 0.025, 0.08], [0, s * 0.4, 0]); },
  socks: (g) => { for (const s of [-1, 1]) { mesh(cap(0.035, 0.14, 4, 10), T('#f4f4f4'), g, [s * 0.06, 0.035, 0], [Math.PI / 2, 0, 0]); mesh(sph(0.04, 10, 8), T('#f4f4f4'), g, [s * 0.06, 0.035, 0.1]); mesh(cyl(0.037, 0.037, 0.03, 10), T('#1fb8b0', { ov: false }), g, [s * 0.06, 0.035, -0.08], [Math.PI / 2, 0, 0]); } },
  sneakers: (g) => { for (const s of [-1, 1]) { mesh(box(0.1, 0.07, 0.27, 0.03), T('#f8f8f8'), g, [s * 0.08, 0.04, 0]); mesh(box(0.105, 0.025, 0.275, 0.01), T('#d8d8e0'), g, [s * 0.08, 0.012, 0]); mesh(box(0.09, 0.012, 0.08), T('#c8c8d0', { ov: false }), g, [s * 0.08, 0.08, 0.03]); for (let i = 0; i < 3; i++) mesh(cyl(0.004, 0.004, 0.006, 8), T('#7a5a3a', { ov: false }), g, [s * 0.08 + 0.03, 0.03, 0.1 - i * 0.03]); } },
  beanie: (g) => { mesh(new THREE.SphereGeometry(0.11, 18, 10, 0, Math.PI * 2, 0, Math.PI / 2), T('#e8262a'), g, [0, 0.04, 0]); mesh(cyl(0.112, 0.112, 0.05, 18), T('#c81a20'), g, [0, 0.03, 0]); mesh(sph(0.035, 10, 8), T('#f4f4f4'), g, [0, 0.16, 0]); },
  // la cheville d'Inès, gonflée et violette
  ankle_swollen: (g) => { mesh(cap(0.06, 0.25, 6, 12), T('#e8b890'), g, [0, 0.2, 0]); mesh(sph(0.1, 16, 12), T('#8a4aa8'), g, [0, 0.06, 0.02], [0, 0, 0], [1, 0.8, 1.2]); mesh(box(0.1, 0.06, 0.22, 0.04), T('#e8b890'), g, [0, 0.03, 0.1]); },
  hands_holding: (g) => { mesh(cap(0.045, 0.1, 6, 12), T('#e8b890'), g, [-0.06, 0.06, 0], [0, 0, Math.PI / 2.4]); mesh(cap(0.042, 0.1, 6, 12), T('#d8a07a'), g, [0.06, 0.07, 0.01], [0, 0, -Math.PI / 2.4]); mesh(cyl(0.05, 0.05, 0.2, 12), T('#1fb8b0'), g, [-0.22, 0.04, 0], [0, 0, Math.PI / 2]); mesh(cyl(0.05, 0.05, 0.2, 12), T('#d86a2a'), g, [0.22, 0.05, 0], [0, 0, Math.PI / 2]); },
  // terre où Inès écrit « 3 3 3 3 » au bâton
  dirt_3333: (g) => { mesh(new THREE.PlaneGeometry(0.8, 0.4), basic('#ffffff', { map: dirtTex() }), g, [0, 0.004, 0], [-Math.PI / 2, 0, 0]); },
  // feu de camp (bûches + flammes + lumière orange) / feu éteint (fumée)
  birch_bark: (g) => { for (let i = 0; i < 6; i++) { const geo = new THREE.CylinderGeometry(0.03, 0.03, 0.14, 10, 1, true, 0, Math.PI * 1.3); mesh(geo, T('#f4f0e4', { side: THREE.DoubleSide }), g, [-0.12 + i * 0.05, 0.03, (i % 2) * 0.04], [0, i, Math.PI / 2]); } },
  pine_needles: (g) => { const geo = new THREE.SphereGeometry(0.5, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2); geo.scale(1.2, 0.25, 0.8); mesh(geo, T('#8a5a2a'), g, [0, 0, 0]); for (let i = 0; i < 40; i++) mesh(box(0.08, 0.004, 0.006), T('#6a3a1a', { ov: false }), g, [Math.cos(i * 2.4) * 0.45 * (i / 40), 0.1 + (i % 3) * 0.01, Math.sin(i * 2.4) * 0.3 * (i / 40)], [0, i, 0]); },
  falling_pine: (g) => { const p = new THREE.Group(); p.rotation.z = -0.5; g.add(p); pine(p, 5); },
  giant_roots: (g) => { for (let i = 0; i < 7; i++) { const a = -0.6 + i * 0.2; mesh(new THREE.TorusGeometry(0.9 + (i % 3) * 0.15, 0.09 + (i % 2) * 0.03, 8, 16, Math.PI * 0.85), T(i % 2 ? '#5a3a22' : '#6a4426'), g, [Math.sin(a) * 0.3, 0, Math.cos(a) * 0.2 - 0.3], [0, a, 0]); } mesh(cyl(0.6, 0.8, 2.5, 14), T('#5a3a22'), g, [0, 1.6, -0.9]); },
  ferns: (g) => { for (let i = 0; i < 9; i++) { const a = i * 0.7; const f = new THREE.Group(); f.position.set(Math.cos(a) * 0.3 * (i % 3), 0, Math.sin(a) * 0.2); f.rotation.set(0.9 * (i % 2 ? 1 : -1) * 0.6, a, 0); g.add(f); mesh(new THREE.ConeGeometry(0.12, 0.9, 4), T(i % 2 ? '#3a8a3a' : '#2a7a3a'), f, [0, 0.45, 0], [0, 0, 0], [1, 1, 0.2]); } },
  mossy_rocks: (g) => { for (const [x, z, s] of [[-0.9, 0, 0.35], [-0.2, 0.2, 0.3], [0.5, -0.1, 0.32], [1.1, 0.1, 0.28]]) { mesh(sph(s, 14, 10), T('#7a7a84'), g, [x, s * 0.4, z], [0, 0, 0], [1.3, 0.7, 1]); mesh(sph(s * 0.9, 12, 8), T('#5a9a3a'), g, [x, s * 0.62, z], [0, 0, 0], [1.1, 0.25, 0.9]); } },
  stream_water: (g) => { mesh(new THREE.PlaneGeometry(1.6, 1), T('#5ab8e8', { transparent: true, opacity: 0.85 }), g, [0, 0.01, 0], [-Math.PI / 2, 0, 0]); for (let i = 0; i < 8; i++) mesh(sph(0.08 + (i % 3) * 0.03, 10, 8), T('#8a8a94'), g, [-0.7 + i * 0.2, 0.02, Math.sin(i * 2) * 0.35], [0, 0, 0], [1.3, 0.5, 1]); for (let i = 0; i < 6; i++) mesh(box(0.18, 0.003, 0.012), glow('#ffffff', { transparent: true, opacity: 0.7 }), g, [-0.6 + i * 0.25, 0.015, 0.1 * Math.cos(i * 3)]); },
  beacon: (g) => { mesh(cyl(0.025, 0.025, 1, 8), T('#7a5230'), g, [0, 0.5, 0]); const k = new THREE.Group(); k.position.y = 0.95; g.add(k); for (let i = 0; i < 3; i++) { mesh(box(0.24, 0.24, 0.002), T('#ffffff'), k, [0, 0, 0], [0, i * Math.PI / 3, 0]); mesh(new THREE.PlaneGeometry(0.24, 0.24), basic('#ff6a1a', { side: THREE.DoubleSide, map: tex('beacon', 64, 64, (c) => { c.fillStyle = '#ffffff'; c.fillRect(0, 0, 64, 64); c.fillStyle = '#ff6a1a'; c.beginPath(); c.moveTo(64, 0); c.lineTo(64, 64); c.lineTo(0, 64); c.fill(); }) }), k, [0, 0, 0.002], [0, i * Math.PI / 3, 0]); } },
  trail_sign: (g, l) => { for (const x of [-0.35, 0.35]) mesh(cyl(0.04, 0.05, 1.4, 8), T('#5a3a1a'), g, [x, 0.7, 0]); mesh(box(1.0, 0.5, 0.05, 0.02), T('#7a4a22'), g, [0, 1.15, 0]); mesh(new THREE.PlaneGeometry(0.96, 0.46), basic('#ffffff', { map: signTex(l || tr('NE PAS QUITTER LES SENTIERS', 'STAY ON THE TRAILS')) }), g, [0, 1.15, 0.027]); },
  // virage du sentier : poteau balisé avec une flèche vers la droite
  trail_bend: (g) => { mesh(cyl(0.05, 0.06, 1.2, 8), T('#7a5230'), g, [0, 0.6, 0]); mesh(box(0.45, 0.14, 0.03, 0.02), T('#f2c12e'), g, [0.15, 1.05, 0]); mesh(new THREE.ConeGeometry(0.1, 0.16, 3), T('#f2c12e'), g, [0.42, 1.05, 0], [0, 0, -Math.PI / 2]); const geo = new THREE.PlaneGeometry(3, 0.8, 10, 1); const p = geo.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, p.getY(i) + Math.pow(p.getX(i) / 1.5, 2) * 0.8); mesh(geo, T('#a8865a'), g, [1.2, 0.01, 0.6], [-Math.PI / 2, 0, 0]); },
  // animaux
  // ciel / véhicules
  police_van: (g) => {
    const b = T('#1f3a8a');
    mesh(box(4.6, 1.8, 1.9, 0.18), b, g, [0, 1.3, 0]); mesh(box(1.2, 1.0, 1.85, 0.12), b, g, [2.5, 0.9, 0]);
    mesh(box(0.08, 0.7, 1.6), basic('#9ad0ff'), g, [3.1, 1.3, 0]); for (const z of [-0.96, 0.96]) mesh(new THREE.PlaneGeometry(2.8, 0.7), basic('#ffffff', { map: vanTex(), side: THREE.DoubleSide }), g, [-0.4, 1.3, z * 1.002]);
    for (const [x, z] of [[-1.5, 0.95], [-1.5, -0.95], [2.0, 0.95], [2.0, -0.95]]) mesh(cyl(0.38, 0.38, 0.25, 18), T('#1a1a1a'), g, [x, 0.38, z], [Math.PI / 2, 0, 0]);
    mesh(box(1.0, 0.16, 0.4, 0.05), T('#2a2a34'), g, [0.8, 2.28, 0]); mesh(box(0.42, 0.14, 0.36), glow('#3a6aff'), g, [0.6, 2.4, 0]); mesh(box(0.42, 0.14, 0.36), glow('#ff3a3a'), g, [1.05, 2.4, 0]);
    const l = new THREE.PointLight('#3a6aff', 2.5, 8, 1.5); l.position.set(0.8, 2.8, 0); g.add(l);
  },
  ambulance: (g) => {
    const r = T('#e8262a'), w = T('#f4f4f4');
    mesh(box(4.4, 2.0, 2.0, 0.16), r, g, [0, 1.4, 0]); mesh(box(1.2, 1.1, 1.95, 0.12), r, g, [2.5, 0.95, 0]);
    mesh(box(0.08, 0.7, 1.6), basic('#9ad0ff'), g, [3.1, 1.35, 0]); mesh(box(4.42, 0.3, 2.02), w, g, [0, 1.0, 0]);
    for (const z of [-1.0, 1.0]) mesh(new THREE.PlaneGeometry(2.6, 0.62), basic('#ffffff', { map: ambuTex(), side: THREE.DoubleSide }), g, [-0.3, 1.75, z * 1.002]);
    for (const [x, z] of [[-1.5, 1.0], [-1.5, -1.0], [2.0, 1.0], [2.0, -1.0]]) mesh(cyl(0.38, 0.38, 0.25, 18), T('#1a1a1a'), g, [x, 0.38, z], [Math.PI / 2, 0, 0]);
    mesh(box(0.4, 0.16, 0.6), glow('#3a6aff'), g, [1.6, 2.5, 0]); mesh(box(0.06, 1.7, 1.9), T('#c81a20'), g, [-2.22, 1.4, 0]);
  },
};
// petites corrections : la barre de céréales « 1 » / « 2 » reste une seule barre (le compteur est dans l'étiquette du coin)

export const PROP_ALIASES_FOREST_EXTRA = {
  boussole_folle: 'compass_spin', gps: 'phone_map', coque: 'phone_flip_case', aimant: 'magnet', gourde_qui_bout: 'water_bottle_boil',
  caillou: 'pebble', baton: 'stick', branche: 'branch', sweat: 'sweater', chaussettes: 'socks', baskets: 'sneakers', bonnet: 'beanie',
  cheville: 'ankle_swollen', mains: 'hands_holding', terre_3333: 'dirt_3333', ecorce: 'birch_bark', aiguilles: 'pine_needles',
  sapin_qui_tombe: 'falling_pine', racines: 'giant_roots', fougeres: 'ferns', rochers: 'mossy_rocks', ruisseau: 'stream_water',
  balise: 'beacon', panneau: 'trail_sign', virage: 'trail_bend', gendarmerie: 'police_van', camionnette: 'police_van',
};
