// 14/12 Lieux de la longue « Et si tu pouvais COPIER n'importe quel TALENT ? » (même recette que sets_real3.js :
// modèles / textures / ciels CC0 Poly Haven + éléments construits, persos 2D posés dedans ; sol y = 0, caméra côté +z).
// Persos autour de l'origine : décor riche DERRIÈRE eux (-z) ET devant (+z) pour les contrechamps.
// crêperie de Mamie, cuisine de restaurant, amphi, hall de gare avec piano, plateau télé, coulisses du studio.
import { THREE, canvasTex } from './core.js';
import { model, pbr, plain, plane, boxR, wallWithHoles, firstTex, firstHdri } from './real.js';
import { rng } from './paint.js';
import { NEEDS_REAL } from './sets_real.js';

const std = (map, rough = 0.85) => { const m = new THREE.MeshStandardMaterial({ map, roughness: rough }); m.userData.outlineParameters = { visible: false }; return m; };
const glow = (color, opacity = 1) => { const m = new THREE.MeshBasicMaterial({ color, transparent: opacity < 1, opacity }); m.userData.outlineParameters = { visible: false }; return m; };
const label = (txt, { w = 1024, h = 160, bg = '#1a3f8a', fg = '#ffd23a', font = 'bold 96px sans-serif' } = {}) =>
  std(canvasTex(w, h, (c, W, H) => { c.fillStyle = bg; c.fillRect(0, 0, W, H); c.fillStyle = fg; c.font = font; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(txt, W / 2, H / 2 + 4); }), 0.6);
const point = (g, color, I, dist, pos, decay = 1.5) => { const l = new THREE.PointLight(color, I, dist, decay); l.position.set(...pos); g.add(l); return l; };
function sun(g, color, I, pos, half = 8) {
  const s = new THREE.DirectionalLight(color, I); s.position.set(...pos); s.target.position.set(0, 0, -1); g.add(s, s.target);
  s.castShadow = true; s.shadow.mapSize.set(2048, 2048); Object.assign(s.shadow.camera, { left: -half, right: half, top: half, bottom: -half, near: 1, far: 60 });
  s.shadow.bias = -0.0004; s.shadow.normalBias = 0.03; s.shadow.radius = 4; return s;
}
const cyl = (parent, rt, rb, h, mat, pos, seg = 20) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), mat); m.position.set(...pos); m.castShadow = true; m.receiveShadow = true; parent.add(m); return m; };
const room = (g, w, d, h, floorTex, floorTint, wallTex, wallTint, tile = 1.2) => {
  plane(g, w, d, pbr(firstTex(floorTex), w, d, { tile, tint: floorTint, rough: 0.5 }), [0, 0, 0], [-Math.PI / 2, 0, 0]);
  plane(g, w, d, plain('#f4efe6', 0.9), [0, h, 0], [Math.PI / 2, 0, 0]);
  const W = (L, t = wallTint) => pbr(firstTex(wallTex), L, h, { tile: 1.5, tint: t, rough: 0.9 });
  plane(g, d, h, W(d), [-w / 2, h / 2, 0], [0, Math.PI / 2, 0]); plane(g, d, h, W(d), [w / 2, h / 2, 0], [0, -Math.PI / 2, 0]);
  return W;
};
// petit piano droit noir laqué (clavier vers +z du groupe)
function piano(parent, pos, rotY = 0, col = '#1a1418') {
  const p = new THREE.Group(); p.position.set(...pos); p.rotation.y = rotY; parent.add(p); const lac = plain(col, 0.2, 0.1);
  boxR(p, 1.5, 1.25, 0.55, lac, [0, 0.625, -0.1]); boxR(p, 1.56, 0.06, 0.62, lac, [0, 1.28, -0.1]);
  boxR(p, 1.4, 0.08, 0.32, lac, [0, 0.72, 0.3]); boxR(p, 1.32, 0.03, 0.18, plain('#f6f2ea', 0.3), [0, 0.77, 0.38]);
  for (let i = 0; i < 22; i++) if (i % 7 !== 2 && i % 7 !== 6) boxR(p, 0.028, 0.025, 0.1, plain('#111', 0.3), [-0.63 + i * 0.06 + 0.03, 0.79, 0.34]);
  for (const x of [-0.66, 0.66]) boxR(p, 0.06, 0.7, 0.4, lac, [x, 0.35, 0.22]);
  boxR(p, 0.6, 0.3, 0.02, plain('#f4ecd8', 0.8), [0, 1.0, 0.19]);   // partition
  const bench = new THREE.Group(); bench.position.set(0, 0, 0.75); p.add(bench); boxR(bench, 0.8, 0.08, 0.35, plain('#3a2418', 0.5), [0, 0.48, 0]);
  for (const x of [-0.35, 0.35]) for (const z of [-0.14, 0.14]) boxR(bench, 0.04, 0.46, 0.04, plain('#2a1a12', 0.5), [x, 0.23, z]);
  return p;
}
// fenêtre vue de l'intérieur : ciel clair, façades, croisillons blancs
const windowTex = (seed = 1, cols = 2, rows = 3) => canvasTex(256, 384, (c, W, H) => { const r = rng(seed); const gr = c.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#8cc0ec'); gr.addColorStop(1, '#e4f0f8'); c.fillStyle = gr; c.fillRect(0, 0, W, H);
  for (let i = 0; i < 4; i++) { c.fillStyle = ['#d8c4a8', '#c4ae94', '#e6d8c2'][i % 3]; const x = i * 70 - 10, y = H * (0.35 + r() * 0.2); c.fillRect(x, y, 66, H - y); c.fillStyle = '#5a6a7a'; for (let k = 0; k < 8; k++) c.fillRect(x + 8 + (k % 2) * 30, y + 14 + Math.floor(k / 2) * 34, 18, 20); }
  c.fillStyle = '#f4f4f0'; for (let i = 0; i <= cols; i++) c.fillRect(i * (W - 12) / cols, 0, 12, H); for (let k = 0; k <= rows; k++) c.fillRect(0, k * (H - 12) / rows, W, 12); });
// tableau de la photo « Mamie et Rose, 1965 » (deux jeunes femmes, même bague)
const photoTex = () => canvasTex(300, 220, (c, W, H) => { c.fillStyle = '#e8dcc0'; c.fillRect(0, 0, W, H); c.fillStyle = '#b8a888'; c.fillRect(14, 14, W - 28, H - 46);
  for (const [x, hair] of [[110, '#4a2a18'], [190, '#c89a4a']]) { c.fillStyle = '#f2d8c0'; c.beginPath(); c.arc(x, 90, 26, 0, 7); c.fill(); c.fillStyle = hair; c.beginPath(); c.arc(x, 80, 28, Math.PI, 0); c.fill();
    c.fillStyle = x < 150 ? '#a83a3a' : '#3a6aa8'; c.fillRect(x - 30, 118, 60, 70); }
  c.fillStyle = '#5a4a3a'; c.font = 'italic 22px serif'; c.textAlign = 'center'; c.fillText('Odette & Rose · 1965', W / 2, H - 12); });

export const SETS_REAL5 = {
  // ------------------------------------------------------------------ crêperie « Chez Odette » (comptoir aux billigs, nappes vichy, photo de 1965)
  crepe_real(g) {
    const w = 6.0, d = 5.4, h = 2.9, R = rng(21);
    const W = room(g, w, d, h, ['old_wood_floor', 'wood_floor', 'oak_wood_planks'], '#a89480', ['painted_plaster_wall', 'plastered_wall'], '#f4ece0');
    const back = new THREE.Group(); back.position.set(0, 0, -d / 2); g.add(back);
    plane(back, w, h, pbr(firstTex(['brick_wall_001', 'red_brick', 'painted_brick']), w, h, { tile: 1.6, tint: '#d0c8c4', rough: 0.9 }), [0, h / 2, 0]);
    // comptoir en bois + 2 billigs (plaques rondes noires) + pot de sucre + bols
    const ct = new THREE.Group(); ct.position.set(0.2, 0, 1.05); back.add(ct);
    boxR(ct, 3.4, 0.92, 0.7, pbr(firstTex(['fine_grained_wood', 'wood_table_001']), 3.4, 0.92, { tile: 1, tint: '#b07a4a', rough: 0.6 }), [0, 0.46, 0]);
    boxR(ct, 3.5, 0.06, 0.78, plain('#e8e0d0', 0.3), [0, 0.95, 0]);
    for (const x of [-0.9, 0.1]) { cyl(ct, 0.24, 0.24, 0.05, plain('#1a1a1a', 0.35, 0.4), [x, 1.0, 0.02], 32); cyl(ct, 0.2, 0.2, 0.012, plain('#e8b860', 0.6), [x, 1.03, 0.02], 32); }   // crêpe sur la 1re
    cyl(ct, 0.08, 0.08, 0.14, plain('#f4f4f4', 0.2), [1.0, 1.05, 0.05]); cyl(ct, 0.085, 0.085, 0.03, plain('#c83a2e', 0.4), [1.0, 1.13, 0.05]);   // pot de sucre (la lettre est dessous)
    boxR(ct, 0.2, 0.004, 0.13, plain('#fbfbf6', 0.8), [1.12, 0.985, 0.12], [0, 0.4, 0]);
    for (let i = 0; i < 5; i++) cyl(ct, 0.07, 0.05, 0.06, plain(['#3a6ab0', '#e8e0d0', '#c8602e'][i % 3], 0.4), [1.35 + (i % 2) * 0.1, 1.01 + Math.floor(i / 2) * 0.03, -0.15 + i * 0.03]);
    cyl(ct, 0.13, 0.13, 0.22, plain('#d8d8d8', 0.3, 0.6), [-1.45, 1.09, -0.1]);   // pot de pâte
    // étagère à cidre et bolées, ardoise du menu, enseigne, photo de 1965, casseroles de cuivre
    for (let k = 0; k < 2; k++) { boxR(back, 2.4, 0.05, 0.25, plain('#7a5232', 0.6), [-0.6, 1.55 + k * 0.45, 0.13]);
      for (let i = 0; i < 9; i++) (i % 3 ? cyl(back, 0.06, 0.05, 0.08, plain(['#3a6ab0', '#c8602e', '#e8e0d0'][i % 3], 0.4), [-1.6 + i * 0.25, 1.62 + k * 0.45, 0.15])
        : cyl(back, 0.04, 0.04, 0.3, plain('#3a7a2a', 0.15), [-1.6 + i * 0.25, 1.73 + k * 0.45, 0.15])); }
    plane(back, 1.1, 0.8, std(canvasTex(360, 260, (c, W2, H2) => { c.fillStyle = '#22302a'; c.fillRect(0, 0, W2, H2); c.strokeStyle = '#8a6440'; c.lineWidth = 12; c.strokeRect(0, 0, W2, H2); c.fillStyle = '#f4f0e6'; c.font = 'bold 30px Caveat, cursive';
      ['Beurre-sucre .... 4', 'Complète ........ 8', 'Caramel maison .. 6', 'Bolée de cidre .. 3', 'La spéciale Odette'].forEach((t, i) => c.fillText(t, 22, 46 + i * 44)); }), 0.9), [1.85, 1.75, 0.02]);
    plane(back, 3.4, 0.46, label('CHEZ ODETTE · CRÊPERIE · 1971', { w: 1400, h: 180, bg: '#1e3a6a', fg: '#f4e2b0', font: 'bold 92px serif' }), [-0.1, 2.55, 0.03]);
    { const f = new THREE.Group(); f.position.set(2.55, 1.15, 0.03); back.add(f); boxR(f, 0.56, 0.44, 0.03, plain('#6a4a2a', 0.5), [0, 0, 0]); plane(f, 0.48, 0.36, std(photoTex(), 0.8), [0, 0, 0.02]); }
    for (let i = 0; i < 4; i++) { const pan = new THREE.Group(); pan.position.set(-2.6 + i * 0.32, 2.15, 0.06); back.add(pan); cyl(pan, 0.12, 0.1, 0.05, plain('#c87a3a', 0.25, 0.8), [0, 0, 0]).rotation.x = Math.PI / 2; boxR(pan, 0.03, 0.22, 0.02, plain('#3a2a1a', 0.5), [0, 0.16, 0]); }
    // côté rue (+z) : vitrine à carreaux, porte, petites tables à nappe vichy
    const fr = new THREE.Group(); fr.position.set(0, 0, d / 2); fr.rotation.y = Math.PI; g.add(fr);
    wallWithHoles(fr, w, h, W(w, '#1e3a6a'), [{ x: 0.8, y: 0.6, w: 3.0, h: 1.7 }, { x: -2.0, y: 0, w: 1.0, h: 2.3 }], [0, 0, 0], 0);
    for (let i = 1; i < 4; i++) boxR(fr, 0.03, 1.7, 0.04, plain('#1e3a6a', 0.5), [0.8 - 1.5 + i * 0.75, 1.45, 0]);
    plane(g, 20, 8, std(canvasTex(512, 200, (c, W2, H2) => { const gr = c.createLinearGradient(0, 0, 0, H2); gr.addColorStop(0, '#b8d4e8'); gr.addColorStop(0.6, '#e8dccc'); gr.addColorStop(1, '#8a8a84'); c.fillStyle = gr; c.fillRect(0, 0, W2, H2);
      for (let i = 0; i < 6; i++) { c.fillStyle = ['#e8d0b0', '#c8b098', '#f0e4d0'][i % 3]; c.fillRect(i * 90, 30 - (i % 2) * 20, 82, 150); c.fillStyle = '#4a5a6a'; for (let k = 0; k < 6; k++) c.fillRect(i * 90 + 10 + (k % 2) * 36, 52 + Math.floor(k / 2) * 34, 24, 22); } }), 0.9), [0, 3, d / 2 + 4], [0, Math.PI, 0]);
    const vichy = canvasTex(128, 128, (c, W2, H2) => { c.fillStyle = '#fbfbf6'; c.fillRect(0, 0, W2, H2); c.fillStyle = 'rgba(200,40,40,0.55)'; for (let i = 0; i < 8; i += 2) { c.fillRect(i * 16, 0, 16, H2); c.fillRect(0, i * 16, W2, 16); } }, [3, 3]);
    for (const [x, z] of [[-1.9, 1.5], [1.9, 1.4], [2.2, -0.2]]) { cyl(g, 0.42, 0.42, 0.74, plain('#7a5232', 0.6), [x, 0.37, z], 24); const cl = cyl(g, 0.48, 0.48, 0.02, std(vichy, 0.8), [x, 0.75, z], 32); cl.castShadow = false;
      cyl(g, 0.03, 0.03, 0.12, plain('#3a7a2a', 0.15), [x + 0.1, 0.82, z]); cyl(g, 0.12, 0.12, 0.012, plain('#e8b860', 0.6), [x - 0.15, 0.77, z + 0.05], 24);
      for (const a of [0.6, 3.7]) model(g, 'dining_chair_02', { pos: [x + Math.cos(a) * 0.62, 0, z + Math.sin(a) * 0.62], rotY: -a + Math.PI / 2, h: 0.95 }); }
    model(g, 'wall_clock', { pos: [-w / 2 + 0.04, 2.2, -0.5], rotY: Math.PI / 2, h: 0.4 }); model(g, 'potted_plant_04', { pos: [w / 2 - 0.4, 0, d / 2 - 0.5], h: 1.1 });
    for (const x of [-1.2, 1.2]) { cyl(g, 0.2, 0.05, 0.16, plain('#e8b860', 0.5), [x, h - 0.4, 0.2]); point(g, '#fff2e4', 1.2, 5, [x, h - 0.55, 0.2]); }
    sun(g, '#fff6ec', 1.8, [2, 5, 9], 6); g.add(new THREE.AmbientLight('#f6f4f0', 0.5));
    return { real: true, hdri: firstHdri(['reading_room', 'hotel_room']), env: 0.7, room: { w, d, h }, sky: [],
      slots: SLOTS5.crepe_real, seated: {}, faceOpp: {}, extras: [[-2.0, 2.1], [2.4, 1.9]], extrasStand: true, interior: true, mood: 'real', exposure: 0.78,
      grade: { tintH: [-0.2, -0.02, 0.18], sat: [1.08, 1.08, 1.08] } };
  },

  // ------------------------------------------------------------------ cuisine de restaurant (inox, feux, hotte, passe aux lampes chauffantes, plonge)
  resto_kitchen_real(g) {
    const w = 6.4, d = 5.6, h = 3.0, R = rng(5);
    const W = room(g, w, d, h, ['floor_tiles_06', 'floor_tiles_02', 'tiled_floor_001'], '#a4a6aa', ['long_white_tiles', 'square_tiled_wall', 'rounded_square_tiled_wall'], '#f8f8f4', 1.6);
    const inox = plain('#c8ccd2', 0.25, 0.85), dark = plain('#2a2c30', 0.4, 0.5);
    const back = new THREE.Group(); back.position.set(0, 0, -d / 2); g.add(back); plane(back, w, h, W(w), [0, h / 2, 0]);
    // piano de cuisson : bloc inox, 6 feux, casseroles qui fument, hotte
    boxR(back, 4.2, 0.9, 0.85, inox, [-0.4, 0.45, 0.45]); boxR(back, 4.3, 0.05, 0.9, plain('#dde0e4', 0.2, 0.9), [-0.4, 0.92, 0.45]);
    for (let i = 0; i < 6; i++) { const x = -2.0 + i * 0.62; cyl(back, 0.12, 0.12, 0.02, dark, [x, 0.95, 0.4], 16); cyl(back, 0.09, 0.09, 0.004, glow(i % 2 ? '#4a7aff' : '#ff8a2a', 0.8), [x, 0.962, 0.4], 16);
      if (i % 2 === 0) { cyl(back, 0.15, 0.14, 0.18, inox, [x, 1.06, 0.4]); } else { const p = cyl(back, 0.16, 0.13, 0.05, dark, [x, 0.99, 0.4]); boxR(back, 0.3, 0.025, 0.03, dark, [x + 0.28, 1.0, 0.4]); void p; } }
    boxR(back, 4.4, 0.55, 1.0, inox, [-0.4, 2.55, 0.5]); boxR(back, 4.4, 0.06, 1.05, dark, [-0.4, 2.27, 0.5]);
    for (let i = 0; i < 5; i++) { const s = new THREE.Mesh(new THREE.SphereGeometry(0.1 + R() * 0.05, 8, 6), glow('#ffffff', 0.25)); s.position.set(-2.0 + i * 1.24, 1.3 + R() * 0.3, -d / 2 + 0.4); g.add(s); }
    // rail à bons de commande + ustensiles suspendus
    boxR(back, 2.6, 0.03, 0.04, inox, [-0.4, 1.85, 0.06]);
    for (let i = 0; i < 9; i++) plane(back, 0.13, 0.2, std(canvasTex(64, 100, (c, W2, H2) => { c.fillStyle = '#fbfbf2'; c.fillRect(0, 0, W2, H2); c.fillStyle = '#333'; for (let k = 0; k < 6; k++) c.fillRect(6, 10 + k * 14, 30 + (k * 13 + i * 7) % 24, 3); }), 0.9), [-1.6 + i * 0.3, 1.74, 0.07], [0, 0, (R() - 0.5) * 0.12]);
    for (let i = 0; i < 7; i++) { const u = new THREE.Group(); u.position.set(1.4 + (i % 4) * 0.22 - 3.8 * (i > 3), 2.05, 0.08); back.add(u); boxR(u, 0.025, 0.3, 0.012, inox, [0, -0.15, 0]); cyl(u, 0.06, 0.06, 0.012, inox, [0, -0.32, 0]).rotation.x = Math.PI / 2; }
    // côté gauche : plonge (bac inox, pile d'assiettes, douchette) ; côté droit : étagères inox pleines
    const sink = new THREE.Group(); sink.position.set(-w / 2 + 0.45, 0, -0.4); sink.rotation.y = Math.PI / 2; g.add(sink);
    boxR(sink, 1.8, 0.9, 0.7, inox, [0, 0.45, 0]); boxR(sink, 0.8, 0.1, 0.5, dark, [-0.3, 0.88, 0]);
    for (let i = 0; i < 12; i++) cyl(sink, 0.14, 0.13, 0.015, plain('#fbfbfb', 0.2), [0.55, 0.93 + i * 0.022, 0], 24);
    cyl(sink, 0.015, 0.015, 0.9, inox, [-0.3, 1.35, -0.25]);
    model(g, 'steel_frame_shelves_01', { pos: [w / 2 - 0.35, 0, -0.6], rotY: -Math.PI / 2, h: 1.9 });
    { const fz = new THREE.Group(); fz.position.set(w / 2 - 0.4, 0, 0.9); fz.rotation.y = -Math.PI / 2; g.add(fz); boxR(fz, 1.2, 2.0, 0.7, inox, [0, 1.0, 0]); boxR(fz, 0.02, 1.9, 0.02, dark, [0, 1.0, 0.36]);
      for (const x of [-0.08, 0.08]) boxR(fz, 0.03, 0.5, 0.05, dark, [x, 1.2, 0.38]); plane(fz, 0.3, 0.2, label('FROID', { w: 300, h: 200, bg: '#2a6ad8', fg: '#ffffff', font: 'bold 80px sans-serif' }), [-0.35, 1.7, 0.36]); }
    for (let k = 0; k < 3; k++) { boxR(g, 0.3, 0.03, 1.8, inox, [-w / 2 + 0.17, 1.4 + k * 0.4, 1.3]); for (let i = 0; i < 7; i++) cyl(g, 0.05, 0.05, 0.14, plain(['#c83a2e', '#e8a82e', '#5a8a3a', '#8a4a2a', '#f4f0e0'][(i + k) % 5], 0.4), [-w / 2 + 0.17, 1.49 + k * 0.4, 0.55 + i * 0.24]); }
    for (let i = 0; i < 10; i++) cyl(g, 0.09, 0.09, 0.2, plain(['#c83a2e', '#e8c84a', '#3a8a3a', '#f4f4f4'][i % 4], 0.5), [w / 2 - 0.3, 0.55 + Math.floor(i / 5) * 0.62, -1.2 + (i % 5) * 0.28]);
    // côté salle (+z) : la passe, lampes chauffantes orange, assiettes dressées, porte battante à hublot
    const fr = new THREE.Group(); fr.position.set(0, 0, d / 2); fr.rotation.y = Math.PI; g.add(fr);
    wallWithHoles(fr, w, h, W(w), [{ x: 0.6, y: 1.05, w: 3.0, h: 0.9 }, { x: -2.2, y: 0, w: 1.0, h: 2.2 }], [0, 0, 0], 0);
    boxR(fr, 3.1, 0.06, 0.6, inox, [0.6, 1.05, 0]);
    for (let i = 0; i < 4; i++) { const x = -0.6 + i * 0.8; cyl(fr, 0.15, 0.15, 0.015, plain('#fbfbfb', 0.2), [x, 1.09, 0.05], 24); cyl(fr, 0.06, 0.07, 0.05, plain(['#c8602e', '#6a9a3a'][i % 2], 0.6), [x, 1.12, 0.05]);
      cyl(fr, 0.12, 0.05, 0.12, plain('#2a2c30', 0.4), [x, 1.75, 0.05]); cyl(fr, 0.09, 0.09, 0.01, glow('#ff7a2a'), [x, 1.69, 0.05]); point(fr, '#ff8a3a', 0.9, 1.6, [x, 1.55, 0.05]); }
    { const door = new THREE.Group(); door.position.set(-2.2, 0, 0.02); fr.add(door); boxR(door, 0.95, 2.15, 0.05, inox, [0, 1.075, 0]); cyl(door, 0.17, 0.17, 0.06, glow('#ffe8c0'), [0, 1.55, 0], 24).rotation.x = Math.PI / 2; }
    plane(g, 8, 4, std(canvasTex(256, 128, (c, W2, H2) => { c.fillStyle = '#5a3a2a'; c.fillRect(0, 0, W2, H2); for (let i = 0; i < 12; i++) { c.fillStyle = 'rgba(255,200,120,0.55)'; c.beginPath(); c.arc(R() * W2, 20 + R() * 40, 6, 0, 7); c.fill(); } }), 0.9), [0, 2, d / 2 + 1.5], [0, Math.PI, 0]);
    // îlot central bas derrière les persos (planches, couteaux, oignons)
    boxR(g, 1.6, 0.88, 0.7, inox, [-0.2, 0.44, -1.15]);
    boxR(g, 0.5, 0.03, 0.32, plain('#d8b07a', 0.6), [-0.5, 0.9, -1.1]); for (let i = 0; i < 4; i++) { const o = new THREE.Mesh(new THREE.SphereGeometry(0.05, 10, 8), plain('#e8c890', 0.6)); o.position.set(0.1 + i * 0.1, 0.93, -1.1); g.add(o); }
    for (const x of [-1.5, 0, 1.5]) { boxR(g, 1.2, 0.04, 0.2, glow('#f8fbff'), [x, h - 0.05, 0]); point(g, '#f4f8ff', 1.2, 5, [x, h - 0.3, 0]); }
    sun(g, '#f8fbff', 1.6, [1, 6, 8], 6); g.add(new THREE.AmbientLight('#f4f6ff', 0.55));
    return { real: true, hdri: firstHdri(['newman_cafeteria', 'school_hall', 'photo_studio_loft_hall']), env: 0.6, room: { w, d, h }, sky: [],
      slots: SLOTS5.resto_kitchen_real, seated: {}, faceOpp: {}, extras: [[-1.6, -1.6], [1.4, -1.7], [2.3, 1.2]], extrasStand: true, interior: true, mood: 'real', exposure: 0.5,
      grade: { tintH: [-0.12, 0.0, 0.12], sat: [1.15, 1.15, 1.15] } };
  },

  // ------------------------------------------------------------------ amphi de fac (grand tableau à craie, écran de projection, gradins pleins vers la caméra)
  amphi_real(g) {
    const w = 11, d = 9, h = 5.0, R = rng(9);
    plane(g, w, d, pbr(firstTex(['laminate_floor', 'wood_floor', 'herringbone_parquet']), w, d, { tile: 2, tint: '#a89a8a', rough: 0.6 }), [0, 0, 0], [-Math.PI / 2, 0, 0]);
    const W = (L, t = '#e8e2d6') => pbr(firstTex(['painted_plaster_wall', 'beige_wall_001']), L, h, { tile: 2, tint: t, rough: 0.9 });
    const back = new THREE.Group(); back.position.set(0, 0, -2.6); g.add(back); plane(back, w, h, W(w, '#d8d0c0'), [0, h / 2, 0]);
    // tableau à craie long (3 panneaux) couvert d'équations, écran de projection, bureau du prof
    const chalk = canvasTex(1400, 380, (c, W2, H2) => { c.fillStyle = '#1e3a2e'; c.fillRect(0, 0, W2, H2); c.fillStyle = 'rgba(240,240,230,0.85)'; c.font = '44px Caveat, cursive';
      ['47 × 38 = ?', '√7569 = ?', 'f(x) = 3x² − 2x + 1', 'lim (1 + 1/n)ⁿ = e', '∫ x dx = x²/2', 'Σ k = n(n+1)/2', 'Δ = b² − 4ac'].forEach((t, i) => c.fillText(t, 40 + (i % 3) * 460, 80 + Math.floor(i / 3) * 110)); c.fillStyle = 'rgba(255,255,255,0.12)'; c.fillRect(980, 250, 300, 60); });
    plane(back, 7.0, 1.9, std(chalk, 0.95), [0, 1.85, 0.03]); boxR(back, 7.2, 0.06, 0.1, plain('#7a5232', 0.6), [0, 0.88, 0.06]);
    plane(back, 2.6, 1.5, glow('#f4f6fa'), [0, 3.9, 0.05]);
    plane(back, 2.4, 1.3, std(canvasTex(400, 220, (c, W2, H2) => { c.fillStyle = '#ffffff'; c.fillRect(0, 0, W2, H2); c.fillStyle = '#1a3f8a'; c.font = 'bold 30px sans-serif'; c.fillText('ANALYSE 1 · Chap. 4', 20, 44); c.fillStyle = '#333'; c.font = '22px sans-serif'; ['Calcul mental', 'Racines carrées', 'Exercices 12 à 18'].forEach((t, i) => c.fillText('• ' + t, 30, 96 + i * 36)); }), 0.9), [0, 3.9, 0.06]);
    { const desk = new THREE.Group(); desk.position.set(1.6, 0, 0.9); back.add(desk); boxR(desk, 2.2, 0.95, 0.7, pbr(firstTex(['fine_grained_wood', 'wood_table_001']), 2.2, 1, { tint: '#9a6a3a', rough: 0.6 }), [0, 0.475, 0]);
      model(desk, 'classic_laptop', { pos: [-0.4, 0.95, 0], rotY: Math.PI, h: 0.25 }); model(desk, 'binder_notebook', { pos: [0.5, 0.95, 0.05], h: 0.05 }); cyl(desk, 0.04, 0.035, 0.1, plain('#c83a2e', 0.4), [0.8, 1.0, -0.1]); }
    // gradins : 6 rangées qui montent vers +z, longues tables, étudiants assis (figurants à leur hauteur)
    const step = 0.42, rise = 0.32, rows = 6, wood = pbr(firstTex(['fine_grained_wood', 'wood_planks']), 9, 0.6, { tile: 3, tint: '#9a8270', rough: 0.6 }), extras = [];
    for (let r = 0; r < rows; r++) { const z = 1.6 + r * 0.95, y = r * rise;
      boxR(g, 10, y + 0.01, 0.95, plain('#6a6470', 0.8), [0, (y + 0.01) / 2, z + 0.2]);
      boxR(g, 9, 0.05, 0.45, wood, [0, y + 0.78, z - 0.05]); boxR(g, 9, 0.7, 0.04, plain('#7a5232', 0.6), [0, y + 0.4, z - 0.27]);
      for (let i = 0; i < 12; i++) { if ((r * 7 + i * 3) % 5 === 0) continue; const x = -4.1 + i * 0.75 + (r % 2) * 0.2; if (Math.abs(x) < 0.5 && r < 2) continue; extras.push([x, z + 0.35, y]); } }
    void step;
    plane(g, d, h, W(d), [-w / 2, h / 2, 1.9], [0, Math.PI / 2, 0]); plane(g, d, h, W(d), [w / 2, h / 2, 1.9], [0, -Math.PI / 2, 0]);
    for (const x of [-w / 2 + 0.02, w / 2 - 0.02]) for (const z of [0.5, 3.5]) plane(g, 1.4, 2.4, std(windowTex(z * 3 + (x > 0)), 0.6), [x, 2.6, z], [0, x < 0 ? Math.PI / 2 : -Math.PI / 2, 0]);
    plane(g, w, 4, W(w), [0, h / 2 + 1, 6.6], [0, Math.PI, 0]);
    for (const x of [-3, 0, 3]) for (const z of [0, 3.5]) { boxR(g, 1.4, 0.05, 0.25, glow('#f8fbff'), [x, h - 0.05, z]); point(g, '#f6f8ff', 1.3, 7, [x, h - 0.4, z]); }
    sun(g, '#fffaf0', 1.4, [3, 8, 9], 9); g.add(new THREE.AmbientLight('#fbf6ee', 0.55));
    return { real: true, hdri: firstHdri(['school_hall', 'reading_room']), env: 0.6, room: { w, d, h }, sky: [],
      slots: SLOTS5.amphi_real, seated: {}, faceOpp: {}, extras: extras.slice(0, 48), extrasStand: false, interior: true, mood: 'real', exposure: 0.8,
      grade: { tintH: [-0.12, 0.0, 0.12], sat: [1.1, 1.1, 1.08] } };
  },

  // ------------------------------------------------------------------ hall de gare (verrière, tableau des départs, horloge, piano en libre-service)
  station_real(g) {
    const w = 16, d = 14, h = 9, R = rng(13);
    plane(g, w, d, pbr(firstTex(['marble_tiles', 'marble_01', 'floor_tiles_08']), w, d, { tile: 3, tint: '#d4d6d8', rough: 0.35 }), [0, 0, 0], [-Math.PI / 2, 0, 0]);
    const stone = (L, H2) => pbr(firstTex(['painted_plaster_wall', 'concrete_block_wall', 'beige_wall_002']), L, H2, { tile: 3, tint: '#d8d4cc', rough: 0.9 });
    const back = new THREE.Group(); back.position.set(0, 0, -4.2); g.add(back);
    wallWithHoles(back, w, h, stone(w, h), [{ x: 0, y: 3.4, w: 9, h: 5.0 }], [0, 0, 0], 0);
    // verrière (arc vitré) sur le quai : ciel clair, structure métallique verte
    plane(back, 9, 5, std(canvasTex(512, 300, (c, W2, H2) => { const gr = c.createLinearGradient(0, 0, 0, H2); gr.addColorStop(0, '#9cc8ec'); gr.addColorStop(1, '#eaf2f8'); c.fillStyle = gr; c.fillRect(0, 0, W2, H2);
      c.fillStyle = '#c8c8c8'; c.fillRect(0, H2 * 0.72, W2, H2 * 0.28); c.fillStyle = '#e8e4dc'; for (let i = 0; i < 3; i++) c.fillRect(30 + i * 170, H2 * 0.6, 140, H2 * 0.2); c.fillStyle = '#3a4a6a'; for (let i = 0; i < 3; i++) for (let k = 0; k < 5; k++) c.fillRect(40 + i * 170 + k * 26, H2 * 0.63, 16, 18); }), 0.9), [0, 5.9, -0.6]);
    for (let i = 0; i <= 6; i++) boxR(back, 0.08, 5.0, 0.08, plain('#2a5a3a', 0.4, 0.6), [-4.5 + i * 1.5, 5.9, 0.02]); for (let k = 0; k <= 3; k++) boxR(back, 9, 0.08, 0.08, plain('#2a5a3a', 0.4, 0.6), [0, 3.4 + k * 1.66, 0.02]);
    // tableau des départs (lettres jaunes sur noir) + horloge ronde
    const board = canvasTex(1024, 420, (c, W2, H2) => { c.fillStyle = '#0e1418'; c.fillRect(0, 0, W2, H2); c.font = 'bold 34px monospace'; c.fillStyle = '#ffd23a';
      c.fillText('DÉPARTS', 24, 46); [['17:12', 'LYON PART-DIEU', 'VOIE 4'], ['17:20', 'MARSEILLE', 'VOIE 7'], ['17:34', 'BORDEAUX', 'VOIE 2'], ['17:41', 'LILLE', 'VOIE 9'], ['17:55', 'NANTES', 'VOIE 1'], ['18:03', 'STRASBOURG', 'VOIE 6']]
        .forEach((r, i) => { c.fillStyle = i ? '#ffd23a' : '#ff6a3a'; c.fillText(r[0], 24, 104 + i * 52); c.fillText(r[1], 170, 104 + i * 52); c.fillText(r[2], 760, 104 + i * 52); }); });
    plane(back, 4.2, 1.7, std(board, 0.4), [-4.6, 2.7, 0.06]); boxR(back, 4.4, 1.9, 0.12, plain('#1a1a1a', 0.5), [-4.6, 2.7, 0.0]);
    { const ck = new THREE.Group(); ck.position.set(4.8, 3.0, 0.1); back.add(ck); cyl(ck, 0.6, 0.6, 0.1, plain('#f8f4e8', 0.4), [0, 0, 0], 40).rotation.x = Math.PI / 2; cyl(ck, 0.64, 0.64, 0.08, plain('#2a5a3a', 0.4, 0.6), [0, 0, -0.02], 40).rotation.x = Math.PI / 2;
      boxR(ck, 0.04, 0.42, 0.02, plain('#111', 0.4), [0.1, 0.15, 0.07], [0, 0, -0.5]); boxR(ck, 0.05, 0.3, 0.02, plain('#111', 0.4), [-0.08, -0.08, 0.07], [0, 0, 2.6]); }
    plane(back, 3.0, 0.5, label('GARE CENTRALE', { w: 1200, h: 200, bg: '#2a5a3a', fg: '#f4ecd8', font: 'bold 110px serif' }), [0, 3.0, 0.07]);
    // le piano (au pied du mur, un peu à gauche) avec son petit panneau « JOUEZ-MOI »
    piano(g, [-1.0, 0, -2.05], 0, '#1a1418'); plane(g, 0.5, 0.3, label('JOUEZ-MOI !', { w: 400, h: 240, bg: '#d23a3a', fg: '#ffffff', font: 'bold 70px sans-serif' }), [-1.0, 1.45, -2.33]);
    // bancs, poubelle, plantes, valises ; côté caméra (+z) : sortie vitrée sur la ville + guichets
    for (const [x, z, r] of [[2.4, -1.4, 0], [3.8, 0.6, -Math.PI / 2], [-3.6, 0.8, Math.PI / 2]]) model(g, 'painted_wooden_bench', { pos: [x, 0, z], rotY: r, h: 0.9 });
    model(g, 'metal_trash_can', { pos: [1.4, 0, -2.4], h: 0.85 }); model(g, 'vintage_suitcase', { pos: [2.9, 0, -1.2], rotY: 0.4, h: 0.5 }); model(g, 'potted_plant_02', { pos: [-2.6, 0, -2.6], h: 1.6 });
    const fr = new THREE.Group(); fr.position.set(0, 0, 4.6); fr.rotation.y = Math.PI; g.add(fr);
    wallWithHoles(fr, w, h, stone(w, h), [{ x: -2.5, y: 0, w: 5, h: 3.2 }, { x: 3.5, y: 1.0, w: 4, h: 1.4 }], [0, 0, 0], 0);
    plane(fr, 4, 0.5, label('BILLETS · GUICHETS', { w: 1024, h: 140, bg: '#1e3a6a', fg: '#ffffff', font: 'bold 70px sans-serif' }), [3.5, 2.8, 0.03]);
    plane(g, 30, 14, std(canvasTex(512, 220, (c, W2, H2) => { c.fillStyle = '#c8dcec'; c.fillRect(0, 0, W2, H2); for (let i = 0; i < 7; i++) { c.fillStyle = ['#e0ccb0', '#cdb498', '#ece0cc'][i % 3]; c.fillRect(i * 75, 40 + (i % 2) * 20, 70, 180); c.fillStyle = '#4a5a6a'; for (let k = 0; k < 8; k++) c.fillRect(i * 75 + 8 + (k % 2) * 32, 60 + Math.floor(k / 2) * 34, 22, 22); } }), 0.9), [0, 5, 10], [0, Math.PI, 0]);
    plane(g, w, d, plain('#efe6d8', 0.9), [0, h, 0], [Math.PI / 2, 0, 0]);
    for (const sx of [-1, 1]) { const sw = new THREE.Group(); sw.position.set(sx * w / 2, 0, 0.2); sw.rotation.y = -sx * Math.PI / 2; g.add(sw);
      wallWithHoles(sw, 8.8, h, stone(8.8, h), [{ x: -1.5, y: 3.2, w: 2.2, h: 3.6 }, { x: 1.8, y: 3.2, w: 2.2, h: 3.6 }], [0, 0, 0], 0);
      for (const x of [-1.5, 1.8]) plane(sw, 2.2, 3.6, std(windowTex(sx * 7 + x, 3, 4), 0.6), [x, 5.0, 0.02], [0, 0, 0]); }
    for (const x of [-4, 0, 4]) { const l = new THREE.Mesh(new THREE.SphereGeometry(0.35, 16, 10), glow('#fff4d8')); l.position.set(x, h - 1.2, 0); g.add(l); point(g, '#fff0d0', 2.0, 14, [x, h - 1.4, 0]); }
    sun(g, '#fff6e4', 2.0, [3, 10, 10], 9); g.add(new THREE.AmbientLight('#fff4e8', 0.55));
    const extras = []; for (let i = 0; i < 14; i++) { const x = (R() - 0.5) * 9, z = -1.0 + R() * 3.6; if (Math.abs(x) < 1.3 && z > -0.3 && z < 1.5) continue; extras.push([+x.toFixed(2), +z.toFixed(2)]); }
    return { real: true, hdri: firstHdri(['potsdamer_platz', 'urban_street_01', 'school_hall']), env: 0.7, room: { w, d, h }, sky: [],
      slots: SLOTS5.station_real, seated: {}, faceOpp: {}, extras, extrasStand: true, interior: true, mood: 'real', exposure: 0.58,
      grade: { tintH: [-0.02, 0.0, 0.04], sat: [1.18, 1.15, 1.12] } };
  },

  // ------------------------------------------------------------------ plateau télé « Le Grand Talent » (sol brillant, écran géant, projecteurs, jury, public en gradins)
  tv_stage_real(g) {
    const w = 18, d = 16, h = 8, R = rng(31);
    const floorTex = canvasTex(512, 512, (c, W2, H2) => { c.fillStyle = '#141826'; c.fillRect(0, 0, W2, H2); c.strokeStyle = 'rgba(120,150,255,0.25)'; c.lineWidth = 3; for (let i = 0; i <= 8; i++) { c.beginPath(); c.moveTo(i * 64, 0); c.lineTo(i * 64, H2); c.stroke(); c.beginPath(); c.moveTo(0, i * 64); c.lineTo(W2, i * 64); c.stroke(); } }, [6, 6]);
    plane(g, w, d, new THREE.MeshStandardMaterial({ map: floorTex, roughness: 0.12, metalness: 0.4 }), [0, 0, 0], [-Math.PI / 2, 0, 0]);
    // cercle de scène lumineux
    { const ring = new THREE.Mesh(new THREE.RingGeometry(1.9, 2.05, 64), glow('#ffd23a')); ring.rotation.x = -Math.PI / 2; ring.position.set(0, 0.01, 0); g.add(ring);
      const disc = new THREE.Mesh(new THREE.CircleGeometry(1.9, 64), new THREE.MeshStandardMaterial({ color: '#2a2a4a', roughness: 0.15, metalness: 0.5 })); disc.rotation.x = -Math.PI / 2; disc.position.y = 0.005; g.add(disc); }
    // fond : écran géant « LE GRAND TALENT » + colonnes LED + étoiles
    const back = new THREE.Group(); back.position.set(0, 0, -4.0); g.add(back); plane(back, w, h, plain('#0a0c18', 0.6), [0, h / 2, -0.2]);
    plane(back, 8.5, 3.6, std(canvasTex(1024, 440, (c, W2, H2) => { const gr = c.createLinearGradient(0, 0, W2, H2); gr.addColorStop(0, '#4a1a8a'); gr.addColorStop(0.5, '#c8286a'); gr.addColorStop(1, '#ff9a2a'); c.fillStyle = gr; c.fillRect(0, 0, W2, H2);
      for (let i = 0; i < 40; i++) { c.fillStyle = 'rgba(255,255,255,' + (0.2 + R() * 0.6) + ')'; c.beginPath(); c.arc(R() * W2, R() * H2, 2 + R() * 4, 0, 7); c.fill(); }
      c.fillStyle = '#ffffff'; c.font = 'bold 120px sans-serif'; c.textAlign = 'center'; c.strokeStyle = '#1a0a2a'; c.lineWidth = 14; c.strokeText('LE GRAND', W2 / 2, 170); c.fillText('LE GRAND', W2 / 2, 170);
      c.fillStyle = '#ffd23a'; c.strokeText('TALENT', W2 / 2, 320); c.fillText('TALENT', W2 / 2, 320); }), 0.4), [0, 3.6, 0]);
    for (const x of [-5.2, 5.2]) for (let k = 0; k < 8; k++) boxR(back, 0.5, 0.42, 0.1, glow(['#3a6aff', '#c8286a', '#ffd23a'][(k + (x > 0)) % 3]), [x, 0.4 + k * 0.6, 0]);
    // projecteurs suspendus (cônes de lumière colorés)
    boxR(g, 14, 0.2, 0.2, plain('#3a3a44', 0.4, 0.7), [0, h - 1.2, -1]); boxR(g, 14, 0.2, 0.2, plain('#3a3a44', 0.4, 0.7), [0, h - 1.2, 3]);
    for (let i = 0; i < 6; i++) { const x = -5 + i * 2, col = ['#ff4a8a', '#4a8aff', '#ffd23a'][i % 3];
      const cone = new THREE.Mesh(new THREE.ConeGeometry(1.1, h - 1.3, 24, 1, true), glow(col, 0.035)); cone.position.set(x * 0.7, (h - 1.3) / 2, -1 + (i % 2) * 1.2); g.add(cone);
      cyl(g, 0.18, 0.14, 0.35, plain('#1a1a1a', 0.4), [x, h - 1.4, -1]); const sp = new THREE.SpotLight(col, 18, 14, 0.4, 0.6, 1.2); sp.position.set(x, h - 1.4, -1); sp.target.position.set(x * 0.3, 0, 0); g.add(sp, sp.target); }
    // jury (côté caméra +z) : long pupitre avec 3 gros boutons, 3 fauteuils ; derrière, le public en gradins
    const jury = new THREE.Group(); jury.position.set(0, 0, 3.2); g.add(jury);
    boxR(jury, 4.4, 1.0, 0.7, plain('#1a1a2a', 0.3, 0.3), [0, 0.5, 0]); boxR(jury, 4.5, 0.06, 0.8, plain('#ffd23a', 0.3, 0.6), [0, 1.03, 0]);
    plane(jury, 4.2, 0.5, label('JURY', { w: 900, h: 110, bg: '#1a1a2a', fg: '#ffd23a', font: 'bold 80px sans-serif' }), [0, 0.6, -0.36], [0, Math.PI, 0]);
    for (const x of [-1.4, 0, 1.4]) { cyl(jury, 0.12, 0.14, 0.08, glow('#e0283a'), [x, 1.1, 0]); model(jury, 'modern_arm_chair_01', { pos: [x, 0, 0.75], rotY: Math.PI, h: 1.0 }); }
    const extras = []; for (let r = 0; r < 5; r++) { const z = 5.4 + r * 0.9, y = r * 0.45; boxR(g, 14, y + 0.4, 0.9, plain('#2a2a3a', 0.7), [0, (y + 0.4) / 2, z]);
      for (let i = 0; i < 14; i++) if ((i * 5 + r * 3) % 7) extras.push([-6.2 + i * 0.95 + (r % 2) * 0.3, z + 0.1, y + 0.4]); }
    plane(g, w, h, plain('#0a0c18', 0.6), [0, h / 2, 10], [0, Math.PI, 0]);
    plane(g, d, h, plain('#0e1020', 0.7), [-w / 2, h / 2, 2], [0, Math.PI / 2, 0]); plane(g, d, h, plain('#0e1020', 0.7), [w / 2, h / 2, 2], [0, -Math.PI / 2, 0]);
    point(g, '#ffe8d0', 2.2, 9, [0, 4.5, 2.5]); point(g, '#c8286a', 1.2, 10, [-4, 2.5, -2]); point(g, '#3a6aff', 1.2, 10, [4, 2.5, -2]);
    g.add(new THREE.AmbientLight('#b8b8e8', 0.45));
    return { real: true, hdri: firstHdri(['photo_studio_loft_hall', 'modern_buildings_night']), env: 0.35, room: { w, d, h }, sky: [],
      slots: SLOTS5.tv_stage_real, seated: {}, faceOpp: {}, extras: extras.slice(0, 50), extrasStand: false, interior: true, mood: 'real', exposure: 1.3,
      grade: { tintH: [-0.08, 0.0, 0.12], sat: [1.12, 1.1, 1.1] } };
  },

  // ------------------------------------------------------------------ coulisses / loge du studio (miroir à ampoules, portes étoilées, portant, caisses, « ON AIR »)
  tv_backstage_real(g) {
    const w = 5.2, d = 7.0, h = 2.9, R = rng(17);
    const W = room(g, w, d, h, ['concrete_floor', 'brushed_concrete', 'painted_concrete'], '#7a7a84', ['grey_plaster', 'plaster_grey_04', 'painted_plaster_wall'], '#b4b4c4', 1.6);
    const back = new THREE.Group(); back.position.set(0, 0, -d / 2 + 0.6); g.add(back); plane(back, w, h, W(w, '#9a9aac'), [0, h / 2, 0]);
    // miroir de loge entouré d'ampoules + tablette de maquillage
    { const m = new THREE.Group(); m.position.set(-1.1, 1.55, 0.05); back.add(m); plane(m, 1.3, 0.9, new THREE.MeshStandardMaterial({ color: '#cfd8e0', roughness: 0.05, metalness: 0.9 }), [0, 0, 0]);
      for (let i = 0; i < 18; i++) { const a = i / 18, x = a < 0.33 ? -0.7 + a * 3 * 1.4 : a < 0.5 ? 0.72 : a < 0.83 ? 0.7 - (a - 0.5) * 3 * 1.4 : -0.72, y = a < 0.33 ? 0.5 : a < 0.5 ? 0.5 - (a - 0.33) * 6 : a < 0.83 ? -0.5 : -0.5 + (a - 0.83) * 6;
        const b = new THREE.Mesh(new THREE.SphereGeometry(0.045, 10, 8), glow('#fff2c8')); b.position.set(x, y, 0.03); m.add(b); }
      point(m, '#fff0c8', 1.2, 3, [0, 0, 0.4]); }
    boxR(back, 1.6, 0.05, 0.45, plain('#e8e0d0', 0.4), [-1.1, 0.95, 0.22]);
    for (let i = 0; i < 6; i++) cyl(back, 0.025, 0.025, 0.1 + R() * 0.08, plain(['#e04a8a', '#2a2a2a', '#f4c8a0'][i % 3], 0.3), [-1.6 + i * 0.18, 1.02, 0.25]);
    // porte de loge avec étoile + « ON AIR » rouge allumé
    { const dr = new THREE.Group(); dr.position.set(1.3, 0, 0.03); back.add(dr); boxR(dr, 1.0, 2.15, 0.06, plain('#6a2a3a', 0.5), [0, 1.075, 0]);
      plane(dr, 0.5, 0.5, std(canvasTex(200, 200, (c) => { c.fillStyle = 'rgba(0,0,0,0)'; c.clearRect(0, 0, 200, 200); c.fillStyle = '#ffd23a'; c.beginPath(); for (let k = 0; k < 10; k++) { const r2 = k % 2 ? 40 : 95, a = -Math.PI / 2 + k * Math.PI / 5; c.lineTo(100 + Math.cos(a) * r2, 100 + Math.sin(a) * r2); } c.fill(); c.fillStyle = '#1a1a1a'; c.font = 'bold 28px sans-serif'; c.textAlign = 'center'; c.fillText('LOGE 3', 100, 112); }), 0.6), [0, 1.55, 0.04]); }
    boxR(back, 0.9, 0.3, 0.08, plain('#1a1a1a', 0.5), [1.3, 2.55, 0.05]); plane(back, 0.82, 0.24, label('ON AIR', { w: 400, h: 120, bg: '#e0182a', fg: '#ffffff', font: 'bold 80px sans-serif' }), [1.3, 2.55, 0.1]); point(back, '#ff2a3a', 0.8, 2.5, [1.3, 2.4, 0.4]);
    // portant à costumes (côté gauche), caisses de transport, câbles ; côté caméra : rideau noir et lumière de scène
    { const rk = new THREE.Group(); rk.position.set(-w / 2 + 0.5, 0, 0.4); rk.rotation.y = Math.PI / 2; g.add(rk); cyl(rk, 0.02, 0.02, 1.8, plain('#aaa', 0.3, 0.8), [0, 1.75, 0]).rotation.z = Math.PI / 2;
      for (const x of [-0.85, 0.85]) cyl(rk, 0.02, 0.02, 1.75, plain('#aaa', 0.3, 0.8), [x, 0.875, 0]);
      for (let i = 0; i < 8; i++) boxR(rk, 0.06, 0.9, 0.5, plain(['#c8286a', '#ffd23a', '#2a6ad8', '#1a1a1a', '#f4f4f4', '#3a9a5a'][i % 6], 0.7), [-0.7 + i * 0.2, 1.25, 0]); }
    for (const [x, z, s] of [[w / 2 - 0.5, -0.8, 1], [w / 2 - 0.55, 0.1, 0.8], [w / 2 - 0.5, 0.1, 0.6]]) { boxR(g, 0.8 * s, 0.6 * s, 0.6 * s, plain('#1a1a1e', 0.4, 0.3), [x, 0.3 * s + (s < 0.7 ? 0.48 : 0), z]); boxR(g, 0.82 * s, 0.04, 0.62 * s, plain('#b8b8c0', 0.3, 0.9), [x, 0.6 * s + (s < 0.7 ? 0.48 : 0), z]); }
    boxR(g, 0.62, 0.88, 0.52, plain('#1a1a1e', 0.4, 0.3), [w / 2 - 0.6, 0.44, 1.4]); boxR(g, 0.64, 0.04, 0.54, plain('#b8b8c0', 0.3, 0.9), [w / 2 - 0.6, 0.9, 1.4]);   // 16/12 la caméra vintage flottait à 90 cm : posée sur une caisse
    model(g, 'Camera_01', { pos: [w / 2 - 0.6, 0.92, 1.4], rotY: -2.2, h: 0.4 });
    for (let i = 0; i < 3; i++) { const c = new THREE.Mesh(new THREE.TorusGeometry(0.25 + i * 0.05, 0.015, 6, 24), plain('#111', 0.5)); c.rotation.x = Math.PI / 2; c.position.set(-0.4 + i * 0.3, 0.02, 1.6); g.add(c); }
    const fr = new THREE.Group(); fr.position.set(0, 0, d / 2); fr.rotation.y = Math.PI; g.add(fr);
    const curtain = canvasTex(256, 128, (c, W2, H2) => { for (let x = 0; x < W2; x++) { const v = 20 + 14 * Math.sin(x / 6); c.fillStyle = `rgb(${v},${v},${v + 6})`; c.fillRect(x, 0, 1, H2); } });
    plane(fr, w, h, std(curtain, 0.95), [0, h / 2, 0]); plane(fr, 1.2, h, glow('#ffe0a0', 0.55), [-1.4, h / 2, 0.02]);
    point(g, '#ffd8a0', 1.6, 6, [-1.4, 1.8, d / 2 - 0.6]);
    for (const z of [-1.5, 1.0]) { boxR(g, 1.0, 0.04, 0.2, glow('#f0f4ff'), [0, h - 0.04, z]); point(g, '#e8f0ff', 1.0, 4, [0, h - 0.3, z]); }
    g.add(new THREE.AmbientLight('#e8e8f4', 0.8)); sun(g, '#f4f4ff', 1.2, [1, 5, 6], 5);
    return { real: true, hdri: firstHdri(['photo_studio_loft_hall', 'small_empty_room_3']), env: 0.6, room: { w, d, h }, sky: [],
      slots: SLOTS5.tv_backstage_real, seated: {}, faceOpp: {}, extras: [[1.8, -1.6], [-1.6, 2.2]], extrasStand: true, interior: true, mood: 'real', exposure: 1.05,
      grade: { tintH: [0.0, 0.0, 0.04], sat: [1.2, 1.15, 1.15] } };
  },
};

export const SLOTS5 = {
  crepe_real: { a: [-0.6, 0.6], b: [0.6, 0.3], c: [1.4, 1.2], d: [-1.4, 1.3], far: [0, -1.6], counter: [0.3, -1.1], table: [1.7, 0.9], door_c: [-2.0, 2.0] },
  resto_kitchen_real: { a: [-0.6, 0.6], b: [0.6, 0.3], c: [1.4, 1.2], d: [-1.4, 1.3], far: [0, -1.7], pass: [0.6, 1.8], sink: [-2.2, -0.4], stove: [-0.4, -1.8] },
  amphi_real: { a: [-0.6, 1.25], b: [0.6, 0.9], c: [1.4, 0.6], d: [-1.4, 0.9], far: [0, -1.6], board: [-0.8, -1.7], desk_p: [1.6, -1.2] },
  station_real: { a: [-0.6, 0.6], b: [0.6, 0.3], c: [1.4, 1.2], d: [-1.4, 1.3], far: [0, -3], piano: [-1.0, -1.2], bench_s: [2.4, -0.9] },
  tv_stage_real: { a: [-0.6, 0.4], b: [0.6, 0.2], c: [1.4, 1.0], d: [-1.4, 1.0], far: [0, -2.5], host: [2.3, 0.6], jury: [0, 4.0], center: [0, 0] },
  tv_backstage_real: { a: [-0.6, 0.6], b: [0.6, 0.3], c: [1.2, 1.2], d: [-1.2, 1.3], far: [0, -2.0], mirror: [-1.1, -2.2], door_l: [1.3, -2.2] },
};
NEEDS_REAL.crepe_real = { models: ['dining_chair_02', 'wall_clock', 'potted_plant_04'], textures: 'ALL', hdris: ['warm_restaurant_night', 'hotel_room'] };
NEEDS_REAL.resto_kitchen_real = { models: ['steel_frame_shelves_01'], textures: 'ALL', hdris: ['newman_cafeteria', 'school_hall'] };
NEEDS_REAL.amphi_real = { models: ['classic_laptop', 'binder_notebook'], textures: 'ALL', hdris: ['school_hall', 'reading_room'] };
NEEDS_REAL.station_real = { models: ['painted_wooden_bench', 'metal_trash_can', 'vintage_suitcase', 'potted_plant_02'], textures: 'ALL', hdris: ['potsdamer_platz', 'urban_street_01'] };
NEEDS_REAL.tv_stage_real = { models: ['modern_arm_chair_01'], textures: 'ALL', hdris: ['photo_studio_loft_hall', 'modern_buildings_night'] };
NEEDS_REAL.tv_backstage_real = { models: ['Camera_01'], textures: 'ALL', hdris: ['photo_studio_loft_hall', 'small_empty_room_3'] };
export const SET_ALIASES_REAL5 = { creperie_real: 'crepe_real', cuisine_resto_real: 'resto_kitchen_real', amphi_fac_real: 'amphi_real', gare_real: 'station_real',
  plateau_tv_real: 'tv_stage_real', coulisses_real: 'tv_backstage_real', loge_real: 'tv_backstage_real' };
