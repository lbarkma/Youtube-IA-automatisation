// Décors 3D de la série « QI infini » (09/12). Fusionnés dans SETS (sets.js). Même convention que sets.js.
// house_across : la maison d'en face, à l'aube d'hiver. Pelouse givrée au premier plan, route, maison gris-bleu,
// fenêtre de l'étage allumée avec un rideau entrouvert et une silhouette derrière, traces de pas qui brillent
// dans le givre jusqu'à sa porte.
import { THREE, toon, basic, glow, mesh, box, cyl, sph, canvasTex } from './core.js';
import { put, slots } from './sets.js';

const frostTex = () => canvasTex(256, 256, (c, W, H) => {
  c.fillStyle = '#b8c8d0'; c.fillRect(0, 0, W, H);
  for (let i = 0; i < 900; i++) { c.fillStyle = i % 3 ? 'rgba(255,255,255,0.35)' : 'rgba(90,120,110,0.25)'; c.fillRect((i * 53) % W, (i * 97) % H, 2, 3); }
}, [10, 10]);

export const SETS_QI = {
  house_across(g, v) {
    mesh(new THREE.PlaneGeometry(40, 9), toon('#ffffff', { map: frostTex(), cache: false }), g, [0, 0, 3.5], [-Math.PI / 2, 0, 0]);   // pelouse givrée (chez toi)
    mesh(new THREE.PlaneGeometry(40, 1.2), toon('#b0aaa4'), g, [0, 0.01, -1.4], [-Math.PI / 2, 0, 0]);   // trottoir
    mesh(new THREE.PlaneGeometry(40, 5), toon('#3a3d48'), g, [0, 0, -4.4], [-Math.PI / 2, 0, 0]);   // route
    for (let i = -8; i < 8; i++) mesh(box(1.2, 0.01, 0.12), toon('#f4f4f4', { ov: false }), g, [i * 2.4, 0.01, -4.4]);
    mesh(new THREE.PlaneGeometry(40, 12), toon('#ffffff', { map: frostTex(), cache: false }), g, [0, 0, -13], [-Math.PI / 2, 0, 0]);   // jardin d'en face
    // la maison d'en face (gris-bleu, toit ardoise), porte rouge sombre
    const hx = 0.6, hz = -11;
    mesh(box(7, 5, 4), toon('#7a8aa0'), g, [hx, 2.5, hz]);
    mesh(new THREE.ConeGeometry(5.4, 2.4, 4), toon('#3a3a4a'), g, [hx, 6.2, hz], [0, Math.PI / 4, 0], [1, 1, 0.62]);
    mesh(box(1.1, 2.1, 0.1), toon('#6a1a1a'), g, [hx, 1.05, hz + 2.02]); mesh(sph(0.05, 10, 8), toon('#e8c23a'), g, [hx + 0.4, 1.05, hz + 2.1]);
    mesh(new THREE.PlaneGeometry(1.4, 1.1), basic('#1a2030'), g, [hx - 2.2, 1.6, hz + 2.01]); mesh(new THREE.PlaneGeometry(1.4, 1.1), basic('#1a2030'), g, [hx + 2.2, 1.6, hz + 2.01]);   // fenêtres éteintes en bas
    mesh(new THREE.PlaneGeometry(1.4, 1.1), basic('#1a2030'), g, [hx - 2.2, 3.7, hz + 2.01]);
    // fenêtre allumée de l'étage : lumière jaune, silhouette noire, rideau entrouvert
    mesh(new THREE.PlaneGeometry(1.5, 1.2), glow('#ffd27a'), g, [hx + 2.2, 3.7, hz + 2.01]);
    const sil = new THREE.Group(); sil.position.set(hx + 2.35, 3.25, hz + 2.03); g.add(sil);
    mesh(sph(0.2, 16, 12), basic('#0a0a10'), sil, [0, 0.55, 0], [0, 0, 0], [1, 1.1, 0.2]); mesh(box(0.62, 0.5, 0.02, 0.1), basic('#0a0a10'), sil, [0, 0.18, 0]);
    mesh(box(0.7, 1.2, 0.03), toon('#c8c0e0'), g, [hx + 1.75, 3.7, hz + 2.05]);   // rideau tiré d'un côté
    for (const [x, y, w, h] of [[hx + 2.2, 4.32, 1.6, 0.08], [hx + 2.2, 3.08, 1.6, 0.08], [hx + 1.42, 3.7, 0.08, 1.3], [hx + 2.98, 3.7, 0.08, 1.3]]) mesh(box(w, h, 0.08), toon('#f4f0e8'), g, [x, y, hz + 2.05]);
    // lampadaire + arbres nus
    mesh(cyl(0.06, 0.06, 4), toon('#2a2a34'), g, [-3.4, 2, -2.2]); mesh(sph(0.2, 10, 8), glow('#fff3c0'), g, [-3.4, 4, -2.2]);
    for (const x of [-6, 7]) { mesh(cyl(0.12, 0.18, 3, 8), toon('#4a3a30'), g, [x, 1.5, -9]); for (let k = 0; k < 4; k++) mesh(cyl(0.03, 0.06, 1.4, 6), toon('#4a3a30'), g, [x + Math.cos(k * 1.6) * 0.4, 3.2, -9 + Math.sin(k * 1.6) * 0.3], [Math.sin(k) * 0.6, 0, Math.cos(k * 1.6) * 0.7]); }
    // traces de pas : de chez toi (premier plan) jusqu'à la porte d'en face
    const m = basic('#c8f6ff', { transparent: true, opacity: 0.95, depthWrite: false });
    for (let i = 0; i < 26; i++) { const z = 3.2 - i * 0.55; if (z < hz + 2.3) break; const x = hx * (i / 24) + (i % 2 ? 0.15 : -0.15); mesh(new THREE.CircleGeometry(0.11, 14), m, g, [x - 0.6 + 0.6 * (i / 24), 0.02, z], [-Math.PI / 2, 0, 0], [0.8, 1.6, 1]); }
    const sky = [basic('#2a3460', { side: THREE.BackSide })]; mesh(sph(40, 16, 10), sky[0], g);
    return { sky, room: { w: 10, d: 8, h: 8 }, outdoor: true, slots: slots(1.6, 1.2), mood: 'night' };
  },
};
export const SET_ALIASES_QI = { maison_en_face: 'house_across', en_face: 'house_across' };
