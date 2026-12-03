// Briques de la forêt (03/12) partagées par les décors (sets_forest.js) et les objets (props_forest.js) :
// sapin, bouleau, rocher, fougère, champignon, tronc couché, feu de camp. Pas d'import de sets.js (évite les cycles).
import { THREE, toon, basic, glow, mesh, box, cyl, sph, canvasTex } from './core.js';
import { rng, sh } from './paint.js';

const texC = new Map();
export const tex = (key, w, h, draw) => { if (!texC.has(key)) texC.set(key, canvasTex(w, h, draw)); return texC.get(key); };
export const barkTex = (col = '#5a3e2a', key = 'bark') => tex(key + col, 64, 256, (c, W, H) => {
  const r = rng(5); c.fillStyle = col; c.fillRect(0, 0, W, H);
  for (let i = 0; i < 26; i++) { c.strokeStyle = `rgba(20,10,5,${0.35 + r() * 0.35})`; c.lineWidth = 1.5 + r() * 2.5; const x = r() * W; c.beginPath(); c.moveTo(x, 0); for (let y = 0; y < H; y += 16) c.lineTo(x + (r() - 0.5) * 6, y); c.stroke(); }
  for (let i = 0; i < 30; i++) { c.fillStyle = `rgba(255,230,200,${0.05 + r() * 0.08})`; c.fillRect(r() * W, r() * H, 3 + r() * 6, 8 + r() * 20); }
  const g = c.createLinearGradient(0, 0, W, 0); g.addColorStop(0, 'rgba(0,0,0,0.35)'); g.addColorStop(0.45, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.25)'); c.fillStyle = g; c.fillRect(0, 0, W, H);
});
const birchTex = () => tex('birch', 64, 256, (c, W, H) => {
  const r = rng(9); c.fillStyle = '#efece2'; c.fillRect(0, 0, W, H);
  for (let i = 0; i < 34; i++) { c.fillStyle = '#1e1a1a'; const y = r() * H, x = r() * W; c.fillRect(x, y, 6 + r() * 20, 2 + r() * 4); }
  const g = c.createLinearGradient(0, 0, W, 0); g.addColorStop(0, 'rgba(60,60,90,0.35)'); g.addColorStop(0.5, 'rgba(0,0,0,0)'); c.fillStyle = g; c.fillRect(0, 0, W, H);
});
/** Feuillage de sapin peint : étages sombres en bas, liseré clair en haut, touches d'aiguilles. */
export const needleTex = (col) => tex('needle' + col, 128, 128, (c, W, H) => {
  const r = rng(3); const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, sh(col, 1.25)); g.addColorStop(0.7, col); g.addColorStop(1, sh(col, 0.55)); c.fillStyle = g; c.fillRect(0, 0, W, H);
  for (let i = 0; i < 260; i++) { c.strokeStyle = r() < 0.5 ? `rgba(10,30,20,${0.25 + r() * 0.3})` : `rgba(200,255,180,${0.08 + r() * 0.12})`; c.lineWidth = 1.2; const x = r() * W, y = r() * H; c.beginPath(); c.moveTo(x, y); c.lineTo(x + (r() - 0.5) * 8, y + 4 + r() * 8); c.stroke(); }
});
const rockTex = () => tex('rock', 128, 128, (c, W, H) => {
  const r = rng(11); c.fillStyle = '#8a8a86'; c.fillRect(0, 0, W, H);
  for (let i = 0; i < 60; i++) { const x = r() * W, y = r() * H, rr = 4 + r() * 18; c.fillStyle = r() < 0.5 ? 'rgba(40,40,50,0.18)' : 'rgba(255,255,240,0.12)'; c.beginPath(); c.arc(x, y, rr, 0, 7); c.fill(); }
  for (let i = 0; i < 20; i++) { c.fillStyle = `rgba(80,120,40,${0.3 + r() * 0.3})`; c.beginPath(); c.arc(r() * W, r() * H * 0.4, 3 + r() * 8, 0, 7); c.fill(); }   // mousse
  c.strokeStyle = 'rgba(30,26,30,0.6)'; c.lineWidth = 2; for (let i = 0; i < 4; i++) { c.beginPath(); let x = r() * W, y = r() * H; c.moveTo(x, y); for (let k = 0; k < 4; k++) { x += (r() - 0.5) * 30; y += 8 + r() * 12; c.lineTo(x, y); } c.stroke(); }
});
const NEEDLE = ['#2a6a3a', '#2f7a44', '#24603a', '#3a7a3a'];
/** Sapin dessiné : tronc écorcé + 4-5 étages coniques peints (taille réelle ~ h m). */
export function pine(g, x, z, h = 6, seed = 1, col) {
  const r = rng(seed), grp = new THREE.Group(); grp.position.set(x, 0, z); grp.rotation.y = r() * 6; g.add(grp);
  mesh(cyl(h * 0.025, h * 0.04, h * 0.5, 8), toon('#ffffff', { map: barkTex() }), grp, [0, h * 0.25, 0]);
  const m = toon('#ffffff', { map: needleTex(col || NEEDLE[Math.floor(r() * 4)]) }), n = 4 + Math.floor(r() * 2);
  for (let i = 0; i < n; i++) { const k = i / n, rad = h * (0.24 - k * 0.16) * (0.9 + r() * 0.2), hh = h * 0.3; mesh(new THREE.ConeGeometry(rad, hh, 9), m, grp, [0, h * (0.28 + k * 0.62), 0], [0, r(), (r() - 0.5) * 0.06]); }
  return grp;
}
export function birch(g, x, z, h = 5, lean = 0) {
  const grp = new THREE.Group(); grp.position.set(x, 0, z); grp.rotation.z = lean; g.add(grp);
  mesh(cyl(0.07, 0.11, h * 0.75, 10), toon('#ffffff', { map: birchTex() }), grp, [0, h * 0.375, 0]);
  const lm = toon('#d8b83a'), lm2 = toon('#c8a02a');
  for (let i = 0; i < 6; i++) mesh(sph(0.55 + (i % 3) * 0.15, 10, 8), i % 2 ? lm : lm2, grp, [Math.cos(i * 1.7) * 0.5, h * 0.72 + (i % 3) * 0.35, Math.sin(i * 1.7) * 0.5]);   // feuillage d'automne
  return grp;
}
export function rock(g, x, z, s = 1, seed = 1) {
  const r = rng(seed), geo = new THREE.DodecahedronGeometry(0.5 * s, 1); const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { const k = 0.8 + r() * 0.35; p.setXYZ(i, p.getX(i) * k, Math.max(-0.1, p.getY(i) * k * 0.7), p.getZ(i) * k); }
  geo.computeVertexNormals(); return mesh(geo, toon('#ffffff', { map: rockTex() }), g, [x, 0.12 * s, z], [0, r() * 6, 0]);
}
export function fern(g, x, z, s = 1) { const m = toon('#4a8a3a'); for (let i = 0; i < 7; i++) { const a = i * 0.9; mesh(new THREE.ConeGeometry(0.06 * s, 0.6 * s, 4), m, g, [x + Math.cos(a) * 0.18 * s, 0.22 * s, z + Math.sin(a) * 0.18 * s], [Math.sin(a) * 0.9, 0, -Math.cos(a) * 0.9]); } }
export function mushroom(g, x, z) { mesh(cyl(0.025, 0.03, 0.1, 8), toon('#f0e8d8'), g, [x, 0.05, z]); mesh(new THREE.SphereGeometry(0.07, 10, 6, 0, 6.3, 0, 1.5), toon('#d83a2a'), g, [x, 0.1, z]); }
export function log(g, x, z, L = 3, rotY = 0, rad = 0.22) {
  const grp = new THREE.Group(); grp.position.set(x, rad, z); grp.rotation.y = rotY; g.add(grp);
  mesh(cyl(rad, rad * 1.1, L, 12), toon('#ffffff', { map: barkTex('#6a4a32', 'barkL') }), grp, [0, 0, 0], [0, 0, Math.PI / 2]);
  for (const s of [-1, 1]) { mesh(new THREE.CircleGeometry(rad * (s > 0 ? 1 : 1.1), 14), toon('#d8b088'), grp, [s * L / 2 + s * 0.002, 0, 0], [0, s * Math.PI / 2, 0]); mesh(new THREE.RingGeometry(rad * 0.3, rad * 0.36, 14), basic('#8a5a3a'), grp, [s * L / 2 + s * 0.004, 0, 0], [0, s * Math.PI / 2, 0]); }
  for (let i = 0; i < 5; i++) mesh(sph(0.1, 8, 6), toon('#5a8a3a'), grp, [-L / 2 + 0.3 + i * L / 6, rad * 0.8, (i % 2 - 0.5) * 0.15]);   // mousse
  return grp;
}
/** Feu de camp : cercle de pierres, bûches croisées, flammes animées (tick), braises, lumière orange qui vacille. */
export function campfire(g, x, z, { lit = true, dead = false } = {}) {
  const grp = new THREE.Group(); grp.position.set(x, 0, z); g.add(grp);
  for (let i = 0; i < 10; i++) { const a = i / 10 * 6.28; mesh(new THREE.DodecahedronGeometry(0.11, 0), toon('#7a7a76'), grp, [Math.cos(a) * 0.42, 0.06, Math.sin(a) * 0.42], [i, i * 2, 0]); }
  for (let i = 0; i < 4; i++) mesh(cyl(0.045, 0.055, 0.7, 7), toon('#ffffff', { map: barkTex('#4a3020', 'barkF') }), grp, [0, 0.12, 0], [0.35, i * 0.8, Math.PI / 2 - 0.35]);
  mesh(new THREE.CircleGeometry(0.35, 16), basic(dead ? '#2a2420' : '#ff6a1a'), grp, [0, 0.02, 0], [-Math.PI / 2, 0, 0]);
  const flames = [];
  if (lit && !dead) {
    for (const [s, col, y] of [[1, '#ff5a1a', 0.32], [0.72, '#ffa21a', 0.36], [0.42, '#fff08a', 0.34]]) { const f = mesh(new THREE.ConeGeometry(0.22 * s, 0.75 * s, 10), glow(col), grp, [0, y, 0]); f.userData.noink = true; flames.push(f); }
    const L = new THREE.PointLight('#ff8a3a', 2.4, 9, 1.6); L.position.set(0, 0.8, 0); grp.add(L); grp.userData.light = L;
  } else if (dead) for (let i = 0; i < 4; i++) { const s = mesh(sph(0.06, 6, 5), basic('#b0a8a0', { transparent: true, opacity: 0.5, depthWrite: false }), grp, [0, 0.3 + i * 0.25, 0]); s.userData.noink = true; flames.push(s); }
  grp.userData.tick = (t) => { flames.forEach((f, i) => { if (dead) { f.position.y = 0.3 + ((t * 0.3 + i * 0.25) % 1); f.position.x = Math.sin(t + i) * 0.1; return; } const k = 1 + Math.sin(t * 13 + i * 2) * 0.12 + Math.sin(t * 7.3 + i) * 0.08; f.scale.set(1 + Math.sin(t * 9 + i) * 0.08, k, 1); f.rotation.y = t * (1 + i); });
    if (grp.userData.light) grp.userData.light.intensity = 2.2 + Math.sin(t * 11) * 0.35 + Math.sin(t * 17.3) * 0.25; };
  return grp;
}

