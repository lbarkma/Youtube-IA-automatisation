// 12/12 Décors RÉALISTES en plus de la classe (comme TOI : une longue change de lieu) : couloir, cour, cantine, chambre.
// Même méthode que sets_real.js : modèles / textures / ciels CC0 Poly Haven + éléments construits (casiers, façades…),
// persos 2D posés dedans. Convention : sol y = 0, caméra du côté +z.
import { THREE, canvasTex } from './core.js';
import { model, pbr, plain, plane, boxR, wallWithHoles, firstTex, firstHdri } from './real.js';
import { rng } from './paint.js';
import { NEEDS_REAL } from './sets_real.js';

const std = (map, rough = 0.85) => { const m = new THREE.MeshStandardMaterial({ map, roughness: rough }); m.userData.outlineParameters = { visible: false }; return m; };

// affiche / feuille punaisée (texte dessiné)
function noticeTex(seed, kind = 'notice') {
  return canvasTex(300, 400, (c, W, H) => { const r = rng(seed);
    const bg = ['#ffffff', '#fff6b0', '#d6f0ff', '#ffd6e4', '#e4ffd6'][Math.floor(r() * 5)]; c.fillStyle = bg; c.fillRect(0, 0, W, H);
    c.fillStyle = ['#c0302a', '#2a4a9a', '#2a7a4a', '#8a3ab0'][Math.floor(r() * 4)]; c.font = 'bold 46px sans-serif'; c.textAlign = 'center';
    const T = kind === 'club' ? ['CLUB', 'THÉÂTRE', 'BASKET', 'ÉCHECS', 'MUSIQUE'] : ['INFO', 'SORTIE', 'BAL', 'MENU', 'EXAMENS'];
    c.fillText(T[Math.floor(r() * T.length)], W / 2, 70);
    c.fillStyle = 'rgba(40,40,60,0.55)'; for (let i = 0; i < 9; i++) c.fillRect(30, 110 + i * 28, (W - 60) * (0.5 + r() * 0.5), 10);
    c.fillStyle = 'rgba(0,0,0,0.25)'; c.beginPath(); c.arc(W / 2, 16, 8, 0, 7); c.fill(); });
}
// rangée de casiers métalliques (texture : portes, aérations, poignées, numéros)
function lockerTex(seed, color) {
  return canvasTex(512, 512, (c, W, H) => { const r = rng(seed); c.fillStyle = color; c.fillRect(0, 0, W, H);
    const n = 4; for (let i = 0; i < n; i++) { const x = i * W / n;
      c.strokeStyle = 'rgba(0,0,0,0.35)'; c.lineWidth = 5; c.strokeRect(x + 3, 3, W / n - 6, H - 6);
      c.fillStyle = 'rgba(0,0,0,0.28)'; for (let k = 0; k < 5; k++) c.fillRect(x + 22, 30 + k * 12, W / n - 44, 5);   // aérations
      c.fillStyle = '#d8dde4'; c.fillRect(x + W / n - 30, H * 0.45, 10, 46);   // poignée
      c.fillStyle = '#ffffff'; c.fillRect(x + 20, H * 0.3, 40, 22); c.fillStyle = '#222'; c.font = 'bold 18px sans-serif'; c.fillText(String(100 + Math.floor(r() * 300)), x + 22, H * 0.3 + 18);
      c.fillStyle = 'rgba(255,255,255,0.08)'; c.fillRect(x + 8, 8, 10, H - 16); } }, [1, 1]);
}
// porte de salle avec hublot + plaque
function classDoor(parent, x, z, rotY, label) {
  const dw = new THREE.Group(); dw.position.set(x, 0, z); dw.rotation.y = rotY; parent.add(dw);
  boxR(dw, 1.0, 2.15, 0.06, plain('#b88a5e', 0.55), [0, 1.075, 0.03]); boxR(dw, 1.14, 2.24, 0.04, plain('#7a8088', 0.4, 0.5), [0, 1.12, 0.0]);
  boxR(dw, 0.26, 0.5, 0.02, plain('#bcd6e8', 0.1, 0.2), [0.18, 1.5, 0.065]); boxR(dw, 0.14, 0.04, 0.06, plain('#c8ccd2', 0.3, 0.8), [-0.36, 1.05, 0.08]);
  plane(dw, 0.46, 0.15, std(canvasTex(256, 84, (c, W, H) => { c.fillStyle = '#2a4a8a'; c.fillRect(0, 0, W, H); c.fillStyle = '#fff'; c.font = 'bold 40px sans-serif'; c.textAlign = 'center'; c.fillText(label, W / 2, 56); }), 0.6), [0, 2.4, 0.02]);
  return dw;
}
// plafonniers dalles (même style que la classe)
function ceilingLights(g, h, xs, zs, w = 0.6, d = 1.2) {
  for (const x of xs) for (const z of zs) { boxR(g, w + 0.06, 0.05, d + 0.06, plain('#ecebe6', 0.5), [x, h - 0.025, z]);
    const p = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshBasicMaterial({ color: '#fffef8' })); p.position.set(x, h - 0.055, z); p.rotation.x = Math.PI / 2; g.add(p); }
}
function tileCeiling(g, w, d, h) {
  const ceil = canvasTex(512, 512, (c, W, H) => { c.fillStyle = '#f4f3ee'; c.fillRect(0, 0, W, H); const r3 = rng(33); for (let i = 0; i < 2500; i++) { c.fillStyle = 'rgba(150,145,130,0.12)'; c.fillRect(r3() * W, r3() * H, 2, 2); }
    c.strokeStyle = '#c9c6bc'; c.lineWidth = 6; c.strokeRect(0, 0, W, H); }, [w / 0.6, d / 0.6]);
  plane(g, w, d, std(ceil, 0.95), [0, h - 0.002, 0], [Math.PI / 2, 0, 0]);
}
const twoTone = (tex, W, H, up, low) => [pbr(tex, W, H, { tile: 2.5, tint: up, nor: 0.6 }), pbr(tex, W, H, { tile: 2.5, tint: low, nor: 0.6 })];

export const SETS_REAL2 = {
  // ------------------------------------------------------------------ couloir du lycée (casiers, portes de salles, panneaux)
  hallway_real(g) {
    const w = 3.8, d = 18, h = 3.0, plaster = firstTex(['painted_plaster_wall', 'beige_wall_001', 'plaster']);
    plane(g, w, d, pbr(firstTex(['floor_tiles_02', 'floor_tiles_04', 'concrete_tiles']), w, d, { tile: 2, tint: '#e2dccf', rough: 0.3 }), [0, 0, 0], [-Math.PI / 2, 0, 0]);
    tileCeiling(g, w, d, h);
    const [up, low] = twoTone(plaster, d, h, '#e4e6e2', '#6b7f97');   // 13/12 mur plus neutre (TOI)
    const side = (x, rotY) => { const grp = new THREE.Group(); grp.position.set(x, 0, 0); grp.rotation.y = rotY; g.add(grp);
      plane(grp, d, h, up, [0, h / 2, 0]); const lo = plane(grp, d, 1.0, low, [0, 0.5, 0.005]); lo.receiveShadow = true;
      boxR(grp, d, 0.05, 0.03, plain('#3e4c5e', 0.5), [0, 1.0, 0.015]); return grp; };
    const L = side(-w / 2, Math.PI / 2), R = side(w / 2, -Math.PI / 2);
    // fond du couloir : grande fenêtre sur la cour (ciel HDRI)
    const back = new THREE.Group(); back.position.set(0, 0, -d / 2); g.add(back);
    wallWithHoles(back, w, h, pbr(plaster, w, h, { tile: 2.5, tint: '#efe6d4', nor: 0.6 }), [{ x: 0, y: 0.9, w: 2.6, h: 1.8 }], [0, 0, 0], 0);
    for (const [x, y, ww, hh] of [[0, 0.9, 2.7, 0.06], [0, 2.7, 2.7, 0.06], [-1.3, 1.8, 0.06, 1.8], [1.3, 1.8, 0.06, 1.8], [0, 1.8, 0.05, 1.8]]) boxR(back, ww, hh, 0.1, plain('#eceff2', 0.4, 0.3), [x, y, 0]);
    plane(g, w, h, pbr(plaster, w, h, { tile: 2.5, tint: '#efe6d4', nor: 0.6 }), [0, h / 2, d / 2], [0, Math.PI, 0]);
    // casiers (mur gauche) : rangées de 4 portes, 2 couleurs qui alternent
    const lockM = [lockerTex(3, '#2f5f9a'), lockerTex(7, '#c04a3a')];
    for (let i = 0; i < 7; i++) { const z0 = -6.6 + i * 1.62; const m = std(lockM[i % 2], 0.45); m.metalness = 0.35;
      const lk = new THREE.Mesh(new THREE.BoxGeometry(0.45, 1.85, 1.6), [plain('#2a3a4a', 0.5, 0.3), plain('#2a3a4a', 0.5, 0.3), plain('#3a4a5a', 0.5, 0.3), plain('#3a4a5a', 0.5, 0.3), m, m]);
      lk.position.set(-w / 2 + 0.23, 0.925, z0); lk.castShadow = lk.receiveShadow = true; g.add(lk);
      const mat2 = std(lockM[i % 2], 0.45); mat2.polygonOffset = true; mat2.polygonOffsetFactor = -2; mat2.polygonOffsetUnits = -2;   // 13/12 Bryan : la face était au même endroit que la boîte → les deux textures se battaient (scintillement)
      plane(g, 1.6, 1.85, mat2, [-w / 2 + 0.47, 0.925, z0], [0, Math.PI / 2, 0]); }
    // portes de salles + panneaux d'affichage (mur droit)
    [[-5.5, '108'], [-0.6, '110'], [4.6, '112']].forEach(([z, lab]) => classDoor(R, -z, 0.0, 0, 'Salle ' + lab));
    [[-3.1, 5], [2.0, 9], [7.2, 13]].forEach(([z, sd]) => { boxR(R, 1.8, 1.05, 0.03, plain('#8a6a48', 0.7), [-z, 1.6, 0.015]);
      const cork = canvasTex(600, 350, (c, W, H) => { c.fillStyle = '#c49a64'; c.fillRect(0, 0, W, H); const r = rng(sd); for (let i = 0; i < 2000; i++) { c.fillStyle = `rgba(${r() < 0.5 ? '90,60,30' : '230,200,150'},0.25)`; c.fillRect(r() * W, r() * H, 3, 3); } });
      plane(R, 1.7, 0.95, std(cork, 0.95), [-z, 1.6, 0.035]);
      for (let k = 0; k < 4; k++) plane(R, 0.3, 0.4, std(noticeTex(sd * 10 + k, k % 2 ? 'club' : 'notice'), 0.9), [-z - 0.6 + k * 0.4, 1.62 + (k % 2) * 0.06, 0.05], [0, 0, (k - 1.5) * 0.04]); });
    // bancs, poubelle, plante, extincteur, panneau sol mouillé
    model(g, 'painted_wooden_bench', { pos: [w / 2 - 0.35, 0, -2.0], rotY: -Math.PI / 2, h: 0.48 });
    model(g, 'metal_trash_can', { pos: [w / 2 - 0.3, 0, 1.2], h: 0.55 });
    model(g, 'potted_plant_01', { pos: [w / 2 - 0.35, 0, -8.2], h: 1.2 });
    model(g, 'WetFloorSign_01', { pos: [0.7, 0, -4.6], rotY: 0.4, h: 0.65 });
    boxR(g, 0.16, 0.45, 0.16, plain('#c8202a', 0.4, 0.3), [w / 2 - 0.12, 1.1, 2.6]);
    model(g, 'wall_clock', { pos: [0, 2.6, -d / 2 + 0.03], h: 0.34 });
    ceilingLights(g, h, [0], [-7, -4, -1, 2, 5, 8], 0.6, 1.2);
    // lumière : jour par la fenêtre du fond + plafonniers chauds
    const sunL = new THREE.DirectionalLight('#ffd8a8', 2.4); sunL.position.set(1.5, 5, -14); sunL.target.position.set(0, 0, 0); g.add(sunL, sunL.target);
    sunL.castShadow = true; sunL.shadow.mapSize.set(2048, 2048); Object.assign(sunL.shadow.camera, { left: -4, right: 4, top: 10, bottom: -10, near: 1, far: 40 }); sunL.shadow.bias = -0.0004; sunL.shadow.normalBias = 0.02;
    for (const z of [-6, -1, 4]) { const p = new THREE.PointLight('#fff2e0', 2.0, 7, 1.5); p.position.set(0, h - 0.4, z); g.add(p); }
    g.add(new THREE.AmbientLight('#eef2ff', 0.5));
    // dehors (vu par la fenêtre)
    model(g, 'island_tree_01', { pos: [-2, -0.4, -16], h: 7, tint: '#ffb070' }); model(g, 'island_tree_01', { pos: [3, -0.4, -19], h: 8, tint: '#ffb070' });
    plane(g, 30, 20, pbr(firstTex(['grass', 'leafy_grass']), 30, 20, { tile: 4, tint: '#c8d8b0' }), [0, -0.02, -20], [-Math.PI / 2, 0, 0]);
    // figurants : petits groupes debout le long des murs (casiers, panneaux)
    const extras = [[-1.25, -6.8], [-0.75, -6.3], [1.25, -4.2], [0.85, -3.7], [-1.3, -1.8], [1.3, 0.6], [-1.25, 3.2], [-0.8, 3.6], [1.2, 5.6], [0.2, -8.0], [-1.0, 6.8],
      [1.25, -1.7], [0.85, -2.3], [-1.3, -0.5], [-0.5, -3.0], [1.3, 3.6]];   // 12/12 plus d'élèves près de l'action (TOI : couloir plein)
    for (const e of extras) if (e[0] < -0.95) e[0] = -0.95;   // 13/12 Bryan : têtes dans les casiers (façade à x = -1,23) → figurants devant les casiers, pas dedans
    return { real: true, hdri: firstHdri(['school_hall', 'school', 'park']), env: 0.9, room: { w, d, h }, sky: [],
      slots: SLOTS_HALL, seated: {}, faceOpp: {}, extras, extrasStand: true, interior: true, mood: 'real', exposure: 0.85, grade: { tintH: [-0.08, -0.01, 0.08] } };   // 13/12 calé par qc_lieu.py sur TOI
  },

  // ------------------------------------------------------------------ cour du lycée (bâtiment en brique, bancs, arbres, ciel réel)
  schoolyard_real(g) {
    plane(g, 60, 60, pbr(firstTex(['clean_asphalt', 'asphalt_02']), 60, 60, { tile: 5, tint: '#d8d2c8', rough: 0.9 }), [0, 0, 0], [-Math.PI / 2, 0, 0]);
    // marquages de jeux au sol
    const lines = canvasTex(1024, 1024, (c, W, H) => { c.clearRect(0, 0, W, H); c.strokeStyle = 'rgba(255,255,255,0.75)'; c.lineWidth = 10; c.strokeRect(120, 200, 780, 600); c.beginPath(); c.moveTo(510, 200); c.lineTo(510, 800); c.stroke(); c.beginPath(); c.arc(510, 500, 90, 0, 7); c.stroke(); });
    { const m = new THREE.MeshStandardMaterial({ map: lines, transparent: true, roughness: 0.9 }); m.userData.outlineParameters = { visible: false }; plane(g, 16, 16, m, [0, 0.005, -3], [-Math.PI / 2, 0, 0]); }
    // bâtiment du lycée au fond : brique + fenêtres + porte d'entrée + nom
    const bld = new THREE.Group(); bld.position.set(0, 0, -14); g.add(bld); const W = 34, H = 9;
    const holes = []; for (let f = 0; f < 2; f++) for (let i = -6; i <= 6; i++) if (!(f === 0 && Math.abs(i) < 1)) holes.push({ x: i * 2.5, y: 1.0 + f * 3.6, w: 1.6, h: 1.9 });
    wallWithHoles(bld, W, H, pbr(firstTex(['red_brick', 'brick_wall_001', 'brick']), W, H, { tile: 2.2, tint: '#e8c8b0' }), holes, [0, 0, 0], 0);
    plane(bld, W, H, plain('#2a3440', 0.3, 0.2), [0, H / 2, -0.4]);   // vitres sombres derrière
    for (const o of holes) { boxR(bld, o.w + 0.12, 0.08, 0.14, plain('#eceff2', 0.4, 0.3), [o.x, o.y, 0]); boxR(bld, o.w + 0.12, 0.08, 0.14, plain('#eceff2', 0.4, 0.3), [o.x, o.y + o.h, 0]); boxR(bld, 0.06, o.h, 0.1, plain('#eceff2', 0.4, 0.3), [o.x, o.y + o.h / 2, 0]); }
    boxR(bld, 3.2, 2.7, 0.1, plain('#3a4a5a', 0.3, 0.4), [0, 1.35, 0.02]); boxR(bld, 1.4, 2.4, 0.05, plain('#9ac0d8', 0.1, 0.2), [-0.75, 1.2, 0.08]); boxR(bld, 1.4, 2.4, 0.05, plain('#9ac0d8', 0.1, 0.2), [0.75, 1.2, 0.08]);
    plane(bld, 7, 0.9, std(canvasTex(1024, 128, (c, W2, H2) => { c.fillStyle = '#f2efe6'; c.fillRect(0, 0, W2, H2); c.fillStyle = '#1a2a5a'; c.font = 'bold 84px serif'; c.textAlign = 'center'; c.fillText('LYCÉE JEAN MOULIN', W2 / 2, 96); }), 0.7), [0, 3.25, 0.05]);
    boxR(bld, W + 0.4, 0.4, 0.5, plain('#c8bca8', 0.7), [0, H, 0.1]);
    // préau à gauche (toit + poteaux), grillage à droite
    const pr = new THREE.Group(); pr.position.set(-9, 0, -6); g.add(pr);
    boxR(pr, 7, 0.15, 4, plain('#7a8088', 0.5, 0.4), [0, 3.1, 0]); for (const [x, z] of [[-3.3, -1.8], [3.3, -1.8], [-3.3, 1.8], [3.3, 1.8]]) boxR(pr, 0.14, 3.1, 0.14, plain('#5a6470', 0.5, 0.5), [x, 1.55, z]);
    for (let i = 0; i < 9; i++) boxR(g, 0.05, 2.2, 0.05, plain('#4a5a4a', 0.5, 0.6), [12, 1.1, -10 + i * 2.5]);
    { const fence = canvasTex(256, 256, (c, W2, H2) => { c.clearRect(0, 0, W2, H2); c.strokeStyle = 'rgba(60,80,60,0.9)'; c.lineWidth = 3; for (let i = -256; i < 256; i += 20) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i + 256, 256); c.stroke(); c.beginPath(); c.moveTo(i + 256, 0); c.lineTo(i, 256); c.stroke(); } }, [10, 1]);
      const m = new THREE.MeshStandardMaterial({ map: fence, transparent: true, side: THREE.DoubleSide, roughness: 0.6 }); m.userData.outlineParameters = { visible: false }; plane(g, 22, 2.2, m, [12, 1.1, 0], [0, -Math.PI / 2, 0]); }
    // arbres (automne), bancs, poubelles, lampadaires
    const R2 = rng(9);
    [[-6, -10], [6, -10.5], [10, 4], [-11, 3], [-4, 9], [8, 10]].forEach(([x, z]) => model(g, 'island_tree_01', { pos: [x, -0.4, z], rotY: R2() * 6, h: 7 + R2() * 2, tint: '#ffb070' }));
    [[-3.5, 1.5, 0.2], [4, 2.2, -0.3], [-7.5, -2, 1.3], [7, -7, Math.PI]].forEach(([x, z, r]) => model(g, 'painted_wooden_bench', { pos: [x, 0, z], rotY: r, h: 0.48 }));
    [[-2.2, 2.2], [5.3, -8]].forEach(([x, z]) => model(g, 'metal_trash_can', { pos: [x, 0, z], h: 0.6 }));
    [[-5.5, -1], [5.5, 5]].forEach(([x, z]) => model(g, 'street_lamp_01', { pos: [x, 0, z], h: 4.2 }));
    ['shrub_01', 'shrub_02', 'shrub_03'].forEach((m, i) => model(g, m, { pos: [-12 + i * 1.4, 0, -12.6], h: 1.1 }));
    ['shrub_02', 'shrub_04'].forEach((m, i) => model(g, m, { pos: [9 + i * 1.6, 0, -12.6], h: 1.2 }));
    // soleil (ombres longues de fin de journée) + ciel
    const sunL = new THREE.DirectionalLight('#ffd6a0', 4.2); sunL.position.set(-12, 10, 8); sunL.target.position.set(0, 0, -2); g.add(sunL, sunL.target);
    sunL.castShadow = true; sunL.shadow.mapSize.set(2048, 2048); Object.assign(sunL.shadow.camera, { left: -16, right: 16, top: 16, bottom: -16, near: 1, far: 60 }); sunL.shadow.bias = -0.0004; sunL.shadow.normalBias = 0.03; sunL.shadow.radius = 4;
    g.add(new THREE.HemisphereLight('#cfe2ff', '#8a7a60', 0.6));
    // figurants : groupes dans la cour (debout)
    const extras = [[-3.2, -3.5], [-2.6, -3.9], [-2.9, -2.9], [3.4, -4.6], [3.9, -4.1], [-6.2, 0.8], [-5.6, 1.3], [6.2, 1.4], [0.6, -7.5], [1.2, -7.9], [-8.5, -5.5], [-9.6, -5.2], [7.5, -2.6],
      [-2.2, -1.4], [-1.7, -1.9], [2.3, -1.1], [2.8, -0.6], [2.1, -2.1], [-2.4, 2.7], [-1.9, 3.2], [1.9, 3.3], [-1.3, -3.4], [1.2, -3.6], [3.0, 1.6], [-3.1, 0.4]];   // 12/12 groupes d'élèves près de l'action
    return { real: true, hdri: firstHdri(['school_quad', 'autumn_park', 'kloofendal_48d_partly_cloudy_puresky']), env: 1.0, skyBg: true, room: null, sky: [],
      slots: SLOTS_YARD, seated: {}, faceOpp: {}, extras, extrasStand: true, interior: false, mood: 'real', grade: { tintH: [-0.08, -0.01, 0.08] } };   // 13/12 calé par qc_lieu.py sur TOI
  },

  // ------------------------------------------------------------------ cantine (longues tables, plateaux, comptoir du self)
  cafeteria_real(g) {
    const w = 14, d = 12, h = 3.4, plaster = firstTex(['painted_plaster_wall', 'beige_wall_002', 'plaster']);
    plane(g, w, d, pbr(firstTex(['floor_tiles_08', 'floor_tiles_06', 'floor_tiles_02']), w, d, { tile: 1.6, tint: '#e8e2d6', rough: 0.3 }), [0, 0, 0], [-Math.PI / 2, 0, 0]);
    tileCeiling(g, w, d, h);
    const wallM = (W) => pbr(plaster, W, h, { tile: 2.5, tint: '#f2e2c4', nor: 0.6 });
    const back = new THREE.Group(); back.position.set(0, 0, -d / 2); g.add(back);
    const WIN = [-4.5, -1.5, 1.5, 4.5].map(x => ({ x, y: 0.9, w: 2.2, h: 2.0 }));
    wallWithHoles(back, w, h, wallM(w), WIN, [0, 0, 0], 0);
    for (const o of WIN) for (const [x, y, ww, hh] of [[o.x, o.y, o.w + 0.08, 0.06], [o.x, o.y + o.h, o.w + 0.08, 0.06], [o.x - o.w / 2, o.y + o.h / 2, 0.06, o.h], [o.x + o.w / 2, o.y + o.h / 2, 0.06, o.h], [o.x, o.y + o.h / 2, 0.045, o.h]]) boxR(back, ww, hh, 0.1, plain('#eceff2', 0.4, 0.3), [x, y, 0]);
    plane(g, d, h, wallM(d), [-w / 2, h / 2, 0], [0, Math.PI / 2, 0]); plane(g, d, h, wallM(d), [w / 2, h / 2, 0], [0, -Math.PI / 2, 0]);
    plane(g, w, h, wallM(w), [0, h / 2, d / 2], [0, Math.PI, 0]);
    // carrelage mural bas
    for (const [x, z, r, W2] of [[0, -d / 2 + 0.01, 0, w], [-w / 2 + 0.01, 0, Math.PI / 2, d], [w / 2 - 0.01, 0, -Math.PI / 2, d]]) plane(g, W2, 1.1, pbr(firstTex(['blue_floor_tiles_01', 'floor_tiles_04']), W2, 1.1, { tile: 1, tint: '#a8c8d8', rough: 0.25 }), [x, 0.55, z], [0, r, 0]);
    // comptoir du self (mur de droite) : vitrine, plateaux, menu
    const ct = new THREE.Group(); ct.position.set(w / 2 - 0.6, 0, -1); ct.rotation.y = -Math.PI / 2; g.add(ct);
    boxR(ct, 6, 0.95, 0.8, plain('#c8ccd2', 0.3, 0.7), [0, 0.475, 0]); boxR(ct, 6, 0.05, 0.9, plain('#e8eaee', 0.25, 0.6), [0, 0.97, 0]);
    boxR(ct, 5.6, 0.4, 0.04, plain('#cfe6f2', 0.05, 0.1), [0, 1.3, -0.05]);
    for (let i = 0; i < 5; i++) boxR(ct, 0.42, 0.02, 0.32, plain(['#e05040', '#4aa86a', '#f2b230', '#3a7ad8', '#e05040'][i], 0.5), [-2 + i * 1, 1.0, 0.1]);
    plane(ct, 2.4, 0.9, std(canvasTex(512, 200, (c, W2, H2) => { c.fillStyle = '#1e2a24'; c.fillRect(0, 0, W2, H2); c.fillStyle = '#f2efe6'; c.font = 'bold 44px sans-serif'; c.textAlign = 'center'; c.fillText('MENU DU JOUR', W2 / 2, 56);
      c.font = '30px sans-serif'; ['Poulet frites', 'Yaourt / fruit', 'Pain'].forEach((t, i) => c.fillText(t, W2 / 2, 104 + i * 34)); }), 0.6), [0, 2.4, -0.38]);
    model(g, 'vintage_microwave', { pos: [w / 2 - 0.6, 0.98, -3.2], rotY: -Math.PI / 2, h: 0.32 });
    // longues tables + bancs, plateaux repas, bouteilles
    const seats = [], R3 = rng(12);
    for (const x of [-4.2, 0, 4.2]) for (const z of [-3.2, 0.2, 3.4]) {
      boxR(g, 2.8, 0.05, 0.9, plain('#d8c8a8', 0.5), [x, 0.74, z]); for (const sx of [-1.2, 1.2]) boxR(g, 0.06, 0.72, 0.06, plain('#8a9098', 0.4, 0.6), [x + sx, 0.36, z]);
      for (const sz of [-0.68, 0.68]) { boxR(g, 2.8, 0.05, 0.32, plain('#6a7a9a', 0.5), [x, 0.44, z + sz]); boxR(g, 0.06, 0.42, 0.06, plain('#8a9098', 0.4, 0.6), [x - 1.2, 0.21, z + sz]); boxR(g, 0.06, 0.42, 0.06, plain('#8a9098', 0.4, 0.6), [x + 1.2, 0.21, z + sz]); }
      for (let k = 0; k < 4; k++) { const tx = x - 1.05 + k * 0.7, side = k % 2 ? 0.22 : -0.22;
        boxR(g, 0.42, 0.02, 0.3, plain(['#e8503a', '#3a7ad8', '#4aa86a', '#f2b230'][Math.floor(R3() * 4)], 0.5), [tx, 0.775, z + side]);
        const pl = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.09, 0.02, 20), plain('#fbfbf8', 0.3)); pl.position.set(tx - 0.05, 0.795, z + side); g.add(pl);
        if (R3() < 0.5) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.2, 12), plain('#bfe0f2', 0.1, 0.1)); b.position.set(tx + 0.14, 0.88, z + side); g.add(b); } }
      for (const k of [-1, 0, 1]) { seats.push([x + k * 0.8, z - 0.68]); }
      for (const k of [-0.4, 0.4]) seats.push([x + k * 1.2, z + 0.68]); }
    model(g, 'potted_plant_02', { pos: [-w / 2 + 0.5, 0, -d / 2 + 0.5], h: 1.3 }); model(g, 'metal_trash_can', { pos: [-w / 2 + 0.4, 0, 2.5], h: 0.7 });
    model(g, 'wall_clock', { pos: [0, 2.9, -d / 2 + 0.03], h: 0.4 });
    ceilingLights(g, h, [-4.2, 0, 4.2], [-3.2, 0.2, 3.4], 0.6, 1.2);
    const sunL = new THREE.DirectionalLight('#ffd8a8', 3.0); sunL.position.set(-3, 6, -14); sunL.target.position.set(0, 0, 0); g.add(sunL, sunL.target);
    sunL.castShadow = true; sunL.shadow.mapSize.set(2048, 2048); Object.assign(sunL.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9, near: 1, far: 40 }); sunL.shadow.bias = -0.0004; sunL.shadow.normalBias = 0.02;
    for (const x of [-4, 4]) { const p = new THREE.PointLight('#fff2e0', 2.4, 10, 1.5); p.position.set(x, h - 0.4, 0); g.add(p); }
    g.add(new THREE.AmbientLight('#eef2ff', 0.5));
    model(g, 'island_tree_01', { pos: [-3, -0.4, -14], h: 7, tint: '#ffb070' }); model(g, 'island_tree_01', { pos: [4, -0.4, -16], h: 8, tint: '#ffb070' });
    plane(g, 40, 20, pbr(firstTex(['grass', 'leafy_grass']), 40, 20, { tile: 4, tint: '#c8d8b0' }), [0, -0.02, -18], [-Math.PI / 2, 0, 0]);
    // les élèves mangent face caméra (+z) d'un côté, de dos de l'autre : on met les figurants côté -z (face caméra)
    const used = Object.values(SLOTS_CAF);
    const extras = seats.filter(([x, z]) => !used.some(([a, b]) => Math.abs(a - x) < 0.3 && Math.abs(b - z) < 0.3));
    return { real: true, hdri: firstHdri(['newman_cafeteria', 'school_hall', 'school']), env: 0.9, room: { w, d, h }, sky: [],
      slots: SLOTS_CAF, seated: { caf_a: true, caf_b: true, caf_c: true, caf_d: true }, faceOpp: {}, seatY: 0.47, desks: true, surfaceY: 0.77,
      extras, interior: true, mood: 'real', exposure: 0.78, grade: { tintH: [-0.07, -0.01, 0.07] } };   // 13/12 calé par qc_lieu.py sur TOI
  },

  // ------------------------------------------------------------------ chambre d'ado (lit, bureau, affiches, fenêtre, lampe)
  teen_bedroom_real(g) {
    const w = 4.6, d = 4.4, h = 2.6, plaster = firstTex(['painted_plaster_wall', 'plastered_wall', 'plaster']);
    plane(g, w, d, pbr(firstTex(['herringbone_parquet', 'wood_floor', 'laminate_floor']), w, d, { tile: 1.6, tint: '#f0dcc0', rough: 0.45 }), [0, 0, 0], [-Math.PI / 2, 0, 0]);
    plane(g, w, d, plain('#fbfaf6', 0.9), [0, h, 0], [Math.PI / 2, 0, 0]);
    const wallM = (W, tint) => pbr(plaster, W, h, { tile: 2.2, tint, nor: 0.5 });
    const back = new THREE.Group(); back.position.set(0, 0, -d / 2); g.add(back);
    wallWithHoles(back, w, h, wallM(w, '#bcd4e8'), [{ x: 1.0, y: 0.9, w: 1.4, h: 1.3 }], [0, 0, 0], 0);
    for (const [x, y, ww, hh] of [[1.0, 0.9, 1.5, 0.06], [1.0, 2.2, 1.5, 0.06], [0.3, 1.55, 0.06, 1.3], [1.7, 1.55, 0.06, 1.3], [1.0, 1.55, 0.045, 1.3]]) boxR(back, ww, hh, 0.1, plain('#f4f4f2', 0.4), [x, y, 0]);
    // rideaux
    for (const x of [0.05, 1.95]) boxR(back, 0.3, 1.7, 0.06, plain('#e8a030', 0.9), [x, 1.45, 0.1]);
    plane(g, d, h, wallM(d, '#bcd4e8'), [-w / 2, h / 2, 0], [0, Math.PI / 2, 0]); plane(g, d, h, wallM(d, '#bcd4e8'), [w / 2, h / 2, 0], [0, -Math.PI / 2, 0]);
    plane(g, w, h, wallM(w, '#bcd4e8'), [0, h / 2, d / 2], [0, Math.PI, 0]);
    // lit (cadre + matelas + couette + oreiller) contre le mur gauche
    const bed = new THREE.Group(); bed.position.set(-w / 2 + 0.55, 0, -0.6); g.add(bed);
    boxR(bed, 1.0, 0.3, 2.0, plain('#8a6a48', 0.6), [0, 0.15, 0]); boxR(bed, 0.96, 0.18, 1.96, plain('#f4f2ec', 0.9), [0, 0.39, 0]);
    boxR(bed, 1.0, 0.12, 1.4, plain('#3a6ab0', 0.95), [0, 0.52, 0.28]); boxR(bed, 0.7, 0.12, 0.38, plain('#fbfbf8', 0.95), [0, 0.53, -0.75]);
    boxR(bed, 1.04, 0.9, 0.08, plain('#8a6a48', 0.6), [0, 0.45, -1.0]);
    model(g, 'throw_pillows_01', { pos: [-w / 2 + 0.6, 0.5, -1.2], h: 0.3 });
    // bureau + chaise + lampe + ordi + livres (mur du fond, sous la fenêtre)
    model(g, 'WoodenTable_01', { pos: [1.0, 0, -d / 2 + 0.45], h: 0.75 });
    model(g, 'desk_lamp_arm_01', { pos: [1.55, 0.75, -d / 2 + 0.35], h: 0.45 });
    model(g, 'classic_laptop', { pos: [0.9, 0.75, -d / 2 + 0.45], h: 0.22 });
    model(g, 'dining_chair_02', { pos: [1.0, 0, -d / 2 + 1.17], rotY: 0, h: 0.85 });   // retournée vers la pièce : on le voit assis de face (dos de la chaise contre le bureau)
    model(g, 'alarm_clock_01', { pos: [0.35, 0.75, -d / 2 + 0.3], h: 0.1 });
    // étagère + livres, console, ballon, sac
    model(g, 'steel_frame_shelves_02', { pos: [w / 2 - 0.25, 0, -0.6], rotY: -Math.PI / 2, h: 1.6 });
    model(g, 'book_encyclopedia_set_01', { pos: [w / 2 - 0.3, 0.8, -0.6], rotY: -Math.PI / 2 });
    model(g, 'gaming_console', { pos: [w / 2 - 0.3, 1.2, -0.9], rotY: -Math.PI / 2, h: 0.1 });
    model(g, 'football', { pos: [0.4, 0, 1.0], h: 0.22 });
    boxR(g, 0.32, 0.42, 0.18, plain('#8a2a2a', 0.8), [-0.6, 0.21, -1.7], [0, 0.3, 0]);
    // tapis + affiches au mur (groupe, ciné, sport) + guirlande lumineuse
    plane(g, 1.8, 1.2, plain('#d8506a', 0.95), [-0.3, 0.004, 0.4], [-Math.PI / 2, 0, 0]);
    const posters = [[-1.2, 1.7, 0.6, 0.85, 31], [-0.35, 1.75, 0.5, 0.7, 37]];
    for (const [x, y, ww, hh, sd] of posters) plane(back, ww, hh, std(canvasTex(300, 420, (c, W2, H2) => { const r = rng(sd);
      const gr = c.createLinearGradient(0, 0, 0, H2); gr.addColorStop(0, ['#ff5a3a', '#3a8aff', '#ffb030'][sd % 3]); gr.addColorStop(1, '#1a1a3a'); c.fillStyle = gr; c.fillRect(0, 0, W2, H2);
      c.fillStyle = '#fff'; c.font = 'bold 54px sans-serif'; c.textAlign = 'center'; c.fillText(['TOUR', 'MATCH', 'FILM'][sd % 3], W2 / 2, H2 * 0.82);
      c.fillStyle = 'rgba(255,255,255,0.8)'; c.beginPath(); c.arc(W2 / 2, H2 * 0.4, 70 + r() * 20, 0, 7); c.fill(); }), 0.8), [x, y, 0.012]);
    for (let i = 0; i < 14; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.025, 8, 8), new THREE.MeshBasicMaterial({ color: '#ffe6a0' })); b.position.set(-w / 2 + 0.03, 2.1 - Math.sin(i / 13 * Math.PI) * 0.18, -1.9 + i * 0.22); g.add(b); }
    // 13/12 recette commune : plus de vie (TOI : chambres pleines d'objets) — armoire, miroir, table de nuit + lampe, pouf, vêtements, tableau de liège, plante, lampe de plafond
    const front = new THREE.Group(); front.position.set(0, 0, d / 2); front.rotation.y = Math.PI; g.add(front);
    boxR(g, 1.1, 2.0, 0.55, plain('#e8e0d0', 0.6), [w / 2 - 0.3, 1.0, 0.8], [0, -Math.PI / 2, 0]);   // armoire (mur droit, près de la porte)
    for (const dz of [-0.27, 0.27]) boxR(g, 0.02, 1.9, 0.5, plain('#d8cdb8', 0.55), [w / 2 - 0.58, 1.0, 0.8 + dz]);
    for (const dz of [-0.06, 0.06]) boxR(g, 0.03, 0.18, 0.02, plain('#9a8a70', 0.3, 0.6), [w / 2 - 0.6, 1.05, 0.8 + dz]);
    boxR(g, 0.03, 1.1, 0.45, plain('#cfe6f2', 0.05, 0.6), [-w / 2 + 0.03, 1.25, 1.2]); boxR(g, 0.04, 1.18, 0.53, plain('#8a6a48', 0.6), [-w / 2 + 0.02, 1.25, 1.2]);   // miroir
    boxR(g, 0.45, 0.5, 0.4, plain('#8a6a48', 0.6), [-w / 2 + 0.3, 0.25, -1.75]);   // table de nuit
    { const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.13, 0.18, 16, 1, true), plain('#f2d8a8', 0.8)); sh.position.set(-w / 2 + 0.3, 0.8, -1.75); g.add(sh);
      boxR(g, 0.03, 0.25, 0.03, plain('#3a3a3a', 0.5), [-w / 2 + 0.3, 0.62, -1.75]); const l = new THREE.PointLight('#ffcf8a', 0.7, 2.5, 1.6); l.position.set(-w / 2 + 0.35, 0.8, -1.65); g.add(l); }
    { const bb = new THREE.Mesh(new THREE.SphereGeometry(0.42, 20, 14), plain('#3ab07a', 0.9)); bb.scale.set(1, 0.6, 1); bb.position.set(-1.3, 0.25, 1.4); bb.castShadow = true; bb.receiveShadow = true; g.add(bb); }   // pouf
    const R5 = rng(77); for (let i = 0; i < 4; i++) boxR(g, 0.4 + R5() * 0.2, 0.04, 0.3, plain(['#2a2a3a', '#c83a3a', '#f2f2f2', '#3a6ab0'][i], 0.95), [0.4 + R5() * 0.6, 0.02 + i * 0.03, 1.2 + R5() * 0.3], [0, R5() * 2, 0]);   // vêtements par terre
    plane(back, 0.9, 0.6, std(canvasTex(360, 240, (c, W2, H2) => { const r = rng(9); c.fillStyle = '#b8895a'; c.fillRect(0, 0, W2, H2); for (let i = 0; i < 9; i++) { c.save(); c.translate(30 + r() * (W2 - 60), 30 + r() * (H2 - 60)); c.rotate((r() - 0.5) * 0.5);
      c.fillStyle = '#fff'; c.fillRect(-34, -26, 68, 52); c.fillStyle = ['#e8a060', '#60a8e8', '#e86080', '#70c870'][i % 4]; c.fillRect(-29, -21, 58, 34); c.fillStyle = '#d83a3a'; c.beginPath(); c.arc(0, -26, 4, 0, 7); c.fill(); c.restore(); } }), 0.9), [-1.65, 1.2, 0.012]);   // liège + photos
    plane(back, 0.45, 0.6, std(canvasTex(200, 280, (c, W2, H2) => { c.fillStyle = '#1a1a2a'; c.fillRect(0, 0, W2, H2); c.fillStyle = '#ffd23a'; c.font = 'bold 40px sans-serif'; c.textAlign = 'center'; c.fillText('GAME', W2 / 2, 60); c.fillStyle = '#e03a8a'; c.beginPath(); c.arc(W2 / 2, 160, 60, 0, 7); c.fill(); }), 0.8), [0.25, 2.05, 0.012]);
    model(g, 'potted_plant_01', { pos: [-0.3, 0, -d / 2 + 0.3], h: 0.9 });
    { const cl = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.06, 24), new THREE.MeshBasicMaterial({ color: '#fff6e0' })); cl.position.set(0, h - 0.03, 0.2); g.add(cl); }   // plafonnier
    boxR(g, 0.3, 0.3, 0.03, plain('#2a2a2a', 0.4), [1.0, 1.05, -d / 2 + 0.3], [-0.2, 0, 0]);   // écran sur le bureau
    for (let i = 0; i < 3; i++) boxR(g, 0.2, 0.03, 0.28, plain(['#e8503a', '#3a7ad8', '#f2f2f2'][i], 0.7), [0.45, 0.77 + i * 0.03, -d / 2 + 0.55], [0, 0.2 * i, 0]);   // cahiers
    // lumière : fin d'après-midi par la fenêtre + lampe de bureau chaude
    const sunL = new THREE.DirectionalLight('#ffc88a', 3.4); sunL.position.set(2.5, 4, -8); sunL.target.position.set(-0.5, 0, 0.5); g.add(sunL, sunL.target);
    sunL.castShadow = true; sunL.shadow.mapSize.set(2048, 2048); Object.assign(sunL.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 1, far: 20 }); sunL.shadow.bias = -0.0004; sunL.shadow.normalBias = 0.02;
    { const l = new THREE.PointLight('#ffd8a0', 1.6, 4, 1.6); l.position.set(1.5, 1.2, -d / 2 + 0.5); g.add(l); }
    { const l = new THREE.PointLight('#fff2e0', 1.4, 6, 1.4); l.position.set(0, h - 0.3, 0.3); g.add(l); }
    g.add(new THREE.AmbientLight('#eef2ff', 0.45));
    model(g, 'island_tree_01', { pos: [3, -2, -9], h: 7, tint: '#ffb070' });
    return { real: true, hdri: firstHdri(['residential_garden', 'pretoria_gardens', 'hotel_room']), env: 0.85, room: { w, d, h }, sky: [],
      slots: SLOTS_ROOM, seated: { desk_chair: true }, faceOpp: {}, seatY: 0.47, surfaceY: 0.75, extras: [], interior: true, mood: 'real', grade: { sat: [1.15, 1.15, 1.15] } };   // 13/12 calé par qc_lieu.py
  },

  // ------------------------------------------------------------------ 13/12 piscine couverte (bassin carrelé, lignes d'eau, plongeoirs, gradins, baies vitrées)
  // 1er lieu fait avec la « recette commune » (voir RECETTE_LIEU plus bas) et validé par qc_lieu.py.
  pool_real(g) {
    const w = 16, d = 24, h = 6.5, bx0 = -6.5, bx1 = 2.5, bz0 = -10, bz1 = 5, depth = 1.8, wl = -0.12;   // bassin x∈[bx0,bx1], z∈[bz0,bz1]
    const tilesW = firstTex(['square_tiled_wall', 'rounded_square_tiled_wall', 'interior_tiles', 'marble_mosaic_tiles', 'long_white_tiles', 'floor_tiles_04']);
    const deckT = firstTex(['tiled_floor_001', 'floor_tiles_04', 'floor_tiles_02', 'concrete_tiles']);
    // carrelages propres dessinés (les textures Poly Haven de carrelage sont brunes / usées) : petits carreaux à joints, léger grain
    const tileTex = (base, joint, n, W, H, seed) => canvasTex(256, 256, (c, W2, H2) => { const r = rng(seed); c.fillStyle = base; c.fillRect(0, 0, W2, H2);
      const s2 = W2 / n; for (let a = 0; a < n; a++) for (let b = 0; b < n; b++) { c.fillStyle = `rgba(${r() < 0.5 ? '255,255,255' : '0,20,40'},${0.03 + r() * 0.05})`; c.fillRect(a * s2, b * s2, s2, s2); }
      c.strokeStyle = joint; c.lineWidth = 2; for (let k = 0; k <= n; k++) { c.beginPath(); c.moveTo(k * s2, 0); c.lineTo(k * s2, H2); c.stroke(); c.beginPath(); c.moveTo(0, k * s2); c.lineTo(W2, k * s2); c.stroke(); } }, [W, H]);
    const tileM = (base, joint, n, W, H, seed, rough = 0.25) => { const m = new THREE.MeshStandardMaterial({ map: tileTex(base, joint, n, W, H, seed), roughness: rough, metalness: 0.0 }); m.userData.outlineParameters = { visible: false }; return m; };
    const deckM = (W, D) => tileM('#c4c9ca', '#9aa3a6', 4, W / 1.0, D / 1.0, 3, 0.45);
    // plage autour du bassin (4 bandes) + rebord blanc arrondi
    for (const [x0, x1, z0, z1] of [[-w / 2, w / 2, bz1, d / 2], [-w / 2, w / 2, -d / 2, bz0], [-w / 2, bx0, bz0, bz1], [bx1, w / 2, bz0, bz1]])
      plane(g, x1 - x0, z1 - z0, deckM(x1 - x0, z1 - z0), [(x0 + x1) / 2, 0, (z0 + z1) / 2], [-Math.PI / 2, 0, 0]);
    const BW = bx1 - bx0, BD = bz1 - bz0;
    for (const [x, z, ww, dd] of [[(bx0 + bx1) / 2, bz1 + 0.15, BW + 0.6, 0.3], [(bx0 + bx1) / 2, bz0 - 0.15, BW + 0.6, 0.3], [bx0 - 0.15, (bz0 + bz1) / 2, 0.3, BD], [bx1 + 0.15, (bz0 + bz1) / 2, 0.3, BD]])
      boxR(g, ww, 0.06, dd, plain('#f4f4f0', 0.3), [x, 0.03, z]);
    // goulotte (grille) le long du bord
    const grate = std(canvasTex(256, 32, (c, W2, H2) => { c.fillStyle = '#d8dcde'; c.fillRect(0, 0, W2, H2); c.fillStyle = '#7a8a94'; for (let i = 0; i < 32; i++) c.fillRect(i * 8 + 2, 4, 4, H2 - 8); }, [BW / 0.8, 1]), 0.4);
    plane(g, BW, 0.18, grate, [(bx0 + bx1) / 2, 0.065, bz1 + 0.42], [-Math.PI / 2, 0, 0]);
    // cuve carrelée bleu clair (fond + 4 parois) + lignes de nage foncées au fond
    const wallT = (W, H) => tileM('#5fc0e8', '#c8ecf8', 8, W / 1.0, H / 1.0, 4, 0.15);
    plane(g, BW, BD, wallT(BW, BD), [(bx0 + bx1) / 2, -depth, (bz0 + bz1) / 2], [-Math.PI / 2, 0, 0]);
    plane(g, BW, depth, wallT(BW, depth), [(bx0 + bx1) / 2, -depth / 2, bz0], [0, 0, 0]);
    plane(g, BW, depth, wallT(BW, depth), [(bx0 + bx1) / 2, -depth / 2, bz1], [0, Math.PI, 0]);
    plane(g, BD, depth, wallT(BD, depth), [bx0, -depth / 2, (bz0 + bz1) / 2], [0, Math.PI / 2, 0]);
    plane(g, BD, depth, wallT(BD, depth), [bx1, -depth / 2, (bz0 + bz1) / 2], [0, -Math.PI / 2, 0]);
    const nL = 5, lane = BW / nL;
    for (let i = 0; i < nL; i++) { const x = bx0 + lane * (i + 0.5);
      plane(g, 0.22, BD - 2, plain('#1c3a7a', 0.4), [x, -depth + 0.004, (bz0 + bz1) / 2], [-Math.PI / 2, 0, 0]);
      for (const z of [bz0 + 1.2, bz1 - 1.2]) plane(g, 0.9, 0.22, plain('#1c3a7a', 0.4), [x, -depth + 0.004, z], [-Math.PI / 2, 0, 0]); }
    // lignes d'eau : flotteurs rouges / blancs / bleus
    const fl = new THREE.SphereGeometry(0.07, 10, 8);
    for (let i = 1; i < nL; i++) { const x = bx0 + lane * i;
      for (let k = 0; k < BD / 0.16; k++) { const z = bz0 + 0.08 + k * 0.16, edge = k < 30 || k > BD / 0.16 - 30;
        const m = new THREE.Mesh(fl, plain(edge ? '#e03a2e' : (Math.floor(k / 6) % 2 ? '#2a5ad8' : '#f4f4f4'), 0.35)); m.scale.set(1, 0.8, 1.1); m.position.set(x, wl + 0.03, z); m.castShadow = true; m.userData.real = true; g.add(m); } }
    // eau : surface brillante, transparente, ondes et reflets de caustiques qui bougent
    const waterTex = canvasTex(512, 512, (c, W2, H2) => { const r = rng(5); c.fillStyle = '#2aa6d8'; c.fillRect(0, 0, W2, H2);
      c.strokeStyle = 'rgba(255,255,255,0.35)'; c.lineWidth = 3; for (let i = 0; i < 160; i++) { const x = r() * W2, y = r() * H2, R = 10 + r() * 34; c.beginPath(); c.ellipse(x, y, R, R * (0.35 + r() * 0.3), r() * 3, 0, Math.PI * (0.6 + r())); c.stroke(); } }, [BW / 3, BD / 3]);
    const water = new THREE.Mesh(new THREE.PlaneGeometry(BW, BD), new THREE.MeshStandardMaterial({ map: waterTex, color: '#5ccbf0', transparent: true, opacity: 0.9, roughness: 0.05, metalness: 0.2, envMapIntensity: 1.2 }));   // assez opaque : on ne voit pas les jambes des nageurs
    water.renderOrder = 999; water.material.userData.outlineParameters = { visible: false }; water.rotation.x = -Math.PI / 2; water.position.set((bx0 + bx1) / 2, wl, (bz0 + bz1) / 2); water.userData.real = true; g.add(water);
    // fanions de dos crawlé tendus au-dessus du bassin (couleur + détail, comme toutes les piscines)
    for (const z of [bz0 + 5, bz1 - 5]) { const cord = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, BW + 1.2, 6), plain('#f4f4f4', 0.5)); cord.rotation.z = Math.PI / 2; cord.position.set((bx0 + bx1) / 2, 1.9, z); g.add(cord);
      for (const sx of [bx0 - 0.6, bx1 + 0.6]) boxR(g, 0.05, 1.95, 0.05, plain('#f4f4f4', 0.4), [sx, 0.975, z]);
      for (let k = 0; k < Math.floor(BW / 0.3); k++) { const tri = new THREE.Shape(); tri.moveTo(-0.12, 0); tri.lineTo(0.12, 0); tri.lineTo(0, -0.26); tri.closePath();
        const f = new THREE.Mesh(new THREE.ShapeGeometry(tri), new THREE.MeshStandardMaterial({ color: ['#e03a2e', '#f2d23a', '#2a6ad8', '#3ab86a', '#f4f4f4'][k % 5], roughness: 0.6, side: THREE.DoubleSide }));
        f.material.userData.outlineParameters = { visible: false }; f.position.set(bx0 + 0.15 + k * 0.3, 1.89, z); f.castShadow = true; f.userData.real = true; g.add(f); } }
    // échelles chromées + plots de départ numérotés + plongeoir
    const chrome = plain('#e4e8ec', 0.15, 1.0);
    for (const [x, z] of [[bx1 - 0.6, bz1], [bx0 + 0.6, bz1], [bx1 - 0.6, bz0]]) { const s2 = z === bz1 ? -1 : 1;
      for (const dx of [-0.25, 0.25]) { const t1 = new THREE.Mesh(new THREE.TorusGeometry(0.35, 0.025, 8, 20, Math.PI), chrome); t1.position.set(x + dx, 0.05, z + s2 * 0.0); t1.rotation.y = Math.PI / 2; t1.castShadow = true; g.add(t1);
        boxR(g, 0.05, 1.6, 0.05, chrome, [x + dx, -0.75, z + s2 * 0.17]); }
      for (let k = 0; k < 3; k++) boxR(g, 0.5, 0.03, 0.1, chrome, [x, -0.35 - k * 0.4, z + s2 * 0.12]); }
    for (let i = 0; i < nL; i++) { const x = bx0 + lane * (i + 0.5), blk = new THREE.Group(); blk.position.set(x, 0, bz0 - 0.3); g.add(blk);
      boxR(blk, 0.55, 0.7, 0.6, plain('#f2f2f0', 0.4), [0, 0.35, 0]); boxR(blk, 0.6, 0.05, 0.7, plain('#2a5ad8', 0.6), [0, 0.72, 0.03], [-0.17, 0, 0]);
      plane(blk, 0.3, 0.3, std(canvasTex(64, 64, (c, W2, H2) => { c.fillStyle = '#fff'; c.fillRect(0, 0, W2, H2); c.fillStyle = '#1a2a6a'; c.font = 'bold 48px sans-serif'; c.textAlign = 'center'; c.fillText(String(i + 1), W2 / 2, 50); }), 0.5), [0, 0.4, 0.305]); }
    { const dv = new THREE.Group(); dv.position.set(bx0 + 1.4, 0, bz0 - 0.6); g.add(dv);
      boxR(dv, 0.8, 1.2, 0.8, plain('#d8dde2', 0.4), [0, 0.6, -0.6]); boxR(dv, 0.5, 0.06, 3.2, plain('#2a6ad8', 0.5), [0, 1.22, 0.8]);
      for (const dx of [-0.3, 0.3]) boxR(dv, 0.04, 1.0, 0.04, chrome, [dx, 1.7, -0.3]); }
    // murs : carrelage blanc jusqu'à 2,4 m, enduit au-dessus ; baies vitrées sur le côté gauche (lumière du jour)
    const plaster = firstTex(['painted_plaster_wall', 'white_plaster', 'plaster']);
    const wallUp = (W, H) => pbr(plaster, W, H, { tile: 2.5, tint: '#6c9cc4', nor: 0.5 }), wallTile = (W) => tileM('#e2e8e6', '#aeb8b8', 5, W / 1.0, 2.4, 6, 0.2);
    const left = new THREE.Group(); left.position.set(-w / 2, 0, 0); left.rotation.y = Math.PI / 2; g.add(left);
    const WIN = [-8, -3.5, 1, 5.5].map(x => ({ x, y: 1.0, w: 3.6, h: 4.6 }));
    wallWithHoles(left, d, h, wallUp(d, h), WIN, [0, 0, 0], 0);
    for (const o of WIN) { for (const [x, y, ww, hh] of [[o.x, o.y, o.w + 0.1, 0.1], [o.x, o.y + o.h, o.w + 0.1, 0.1], [o.x - o.w / 2, o.y + o.h / 2, 0.1, o.h], [o.x + o.w / 2, o.y + o.h / 2, 0.1, o.h], [o.x, o.y + o.h / 2, 0.06, o.h], [o.x, o.y + o.h * 0.5, o.w, 0.06]]) boxR(left, ww, hh, 0.12, plain('#dfe3e6', 0.4, 0.4), [x, y, 0]); }
    const back = new THREE.Group(); back.position.set(0, 0, -d / 2); g.add(back);
    plane(back, w, h - 2.4, wallUp(w, h - 2.4), [0, 2.4 + (h - 2.4) / 2, 0]); plane(back, w, 2.4, wallTile(w), [0, 1.2, 0.005]);
    plane(g, d, h - 2.4, wallUp(d, h - 2.4), [w / 2, 2.4 + (h - 2.4) / 2, 0], [0, -Math.PI / 2, 0]); plane(g, d, 2.4, wallTile(d), [w / 2 - 0.005, 1.2, 0], [0, -Math.PI / 2, 0]);
    // frise bleue + grande horloge + tableau des records + panneaux de consignes
    for (const [grp, W2] of [[back, w]]) boxR(grp, W2, 0.12, 0.02, plain('#2a6ad8', 0.5), [0, 2.46, 0.01]);
    boxR(g, 0.02, 0.12, d, plain('#2a6ad8', 0.5), [w / 2 - 0.01, 2.46, 0]);
    model(g, 'wall_clock', { pos: [-1.5, 3.6, -d / 2 + 0.04], h: 0.9 });
    plane(back, 3.2, 1.3, std(canvasTex(640, 260, (c, W2, H2) => { c.fillStyle = '#10202e'; c.fillRect(0, 0, W2, H2); c.fillStyle = '#ffd23a'; c.font = 'bold 40px sans-serif'; c.textAlign = 'center'; c.fillText('RECORDS DU CLUB', W2 / 2, 48);
      c.fillStyle = '#e8f0f4'; c.font = '28px monospace'; ['50 m NL    24.81', '100 m NL   54.30', '100 m DOS  1:01.7', '200 m 4N   2:15.2'].forEach((t, i) => c.fillText(t, W2 / 2, 100 + i * 40)); }), 0.5), [3.6, 3.7, 0.01]);
    const sign = (txt, col) => std(canvasTex(300, 400, (c, W2, H2) => { c.fillStyle = '#fff'; c.fillRect(0, 0, W2, H2); c.fillStyle = col; c.fillRect(0, 0, W2, 90); c.fillStyle = '#fff'; c.font = 'bold 44px sans-serif'; c.textAlign = 'center'; c.fillText(txt, W2 / 2, 62);
      c.fillStyle = '#333'; for (let i = 0; i < 7; i++) c.fillRect(30, 130 + i * 34, (W2 - 60) * (0.55 + (i * 37 % 40) / 100), 12); }), 0.6);
    plane(g, 0.75, 1.0, sign('INTERDIT', '#d8382a'), [w / 2 - 0.012, 1.7, -4], [0, -Math.PI / 2, 0]); plane(g, 0.75, 1.0, sign('DOUCHE', '#2a6ad8'), [w / 2 - 0.012, 1.7, 2.5], [0, -Math.PI / 2, 0]);
    plane(back, 0.75, 1.0, sign('PROFONDEUR 1,80 m', '#2a6ad8'), [-4.5, 1.7, 0.012]);
    { const fr = new THREE.Group(); fr.position.set(0, 0, d / 2); fr.rotation.y = Math.PI; g.add(fr);   // 13/12 mur d'entrée : n'était qu'un aplat sombre dans les gros plans
      plane(fr, w, h - 2.4, wallUp(w, h - 2.4), [0, 2.4 + (h - 2.4) / 2, 0]); plane(fr, w, 2.4, wallTile(w), [0, 1.2, 0.005]);
      boxR(fr, w, 0.12, 0.02, plain('#2a6ad8', 0.5), [0, 2.46, 0.01]);
      const door = (x, txt, col) => { boxR(fr, 1.2, 2.2, 0.05, plain(col, 0.45), [x, 1.1, 0.03]); boxR(fr, 0.06, 0.3, 0.06, plain('#e4e8ec', 0.2, 1.0), [x + 0.45, 1.05, 0.08]);
        plane(fr, 1.3, 0.35, std(canvasTex(390, 105, (c, W2, H2) => { c.fillStyle = '#fff'; c.fillRect(0, 0, W2, H2); c.fillStyle = col; c.font = 'bold 40px sans-serif'; c.textAlign = 'center'; c.fillText(txt, W2 / 2, 66); }), 0.5), [x, 2.6, 0.02]);
        boxR(fr, 0.36, 0.36, 0.02, plain('#fff', 0.5), [x, 1.6, 0.06]); };
      door(-4.8, 'VESTIAIRES F', '#e04a8a'); door(-2.6, 'VESTIAIRES G', '#2a6ad8'); door(5.6, 'INFIRMERIE', '#3ab86a');
      plane(fr, 5.0, 1.1, std(canvasTex(1000, 220, (c, W2, H2) => { c.fillStyle = '#1a3f8a'; c.fillRect(0, 0, W2, H2); c.fillStyle = '#ffd23a'; c.font = 'bold 92px sans-serif'; c.textAlign = 'center'; c.fillText('CLUB DE NATATION', W2 / 2, 120);
        c.fillStyle = '#fff'; c.font = '44px sans-serif'; c.fillText('Entraînements lun · mer · ven', W2 / 2, 185); }), 0.6), [1.4, 3.9, 0.02]);
      plane(fr, 0.75, 1.0, sign('HORAIRES', '#f08a24'), [3.6, 1.6, 0.012]); plane(fr, 0.75, 1.0, sign('BONNET OBLIGATOIRE', '#d8382a'), [0.2, 1.6, 0.012]);
      for (let k = 0; k < 5; k++) { const bag = ['#e03a2e', '#2a2a3a', '#3ab86a', '#f2d23a', '#7a4ad8'][k]; boxR(fr, 0.5, 0.35, 0.3, plain(bag, 0.7), [-0.2 + k * 0.62, 0.62, 0.45]); }
      boxR(fr, 3.4, 0.08, 0.5, plain('#c8a070', 0.6), [1.05, 0.42, 0.4]); for (const x of [-0.5, 2.6]) boxR(fr, 0.08, 0.42, 0.4, plain('#9aa4ae', 0.4, 0.5), [x, 0.21, 0.4]); }
    // gradins (côté droit) + bancs + chaise du maître-nageur + bouées, frites, planches, serviettes
    for (let k = 0; k < 4; k++) { boxR(g, 0.9, 0.45, 9, plain('#c8ccd2', 0.5, 0.2), [w / 2 - 0.5 - k * 0.0 - (3 - k) * 0.9, 0.225 + k * 0.45, -3.5]);
      boxR(g, 0.9, 0.05, 9, plain(['#e8503a', '#f2b230', '#3a7ad8', '#4aa86a'][k], 0.5), [w / 2 - 0.5 - (3 - k) * 0.9, 0.47 + k * 0.45, -3.5]); }
    model(g, 'painted_wooden_bench', { pos: [bx1 + 1.8, 0, 7.5], rotY: Math.PI / 2, h: 0.45 }); model(g, 'painted_wooden_bench', { pos: [-4.5, 0, 9.5], rotY: Math.PI, h: 0.45 });
    { const lg = new THREE.Group(); lg.position.set(bx1 + 1.2, 0, -7.5); lg.rotation.y = -Math.PI / 2; g.add(lg);
      for (const [dx, dz] of [[-0.35, -0.3], [0.35, -0.3], [-0.35, 0.3], [0.35, 0.3]]) boxR(lg, 0.06, 2.0, 0.06, plain('#f4f4f0', 0.4), [dx, 1.0, dz]);
      boxR(lg, 0.8, 0.08, 0.7, plain('#e03a2e', 0.5), [0, 1.9, 0]); boxR(lg, 0.8, 0.7, 0.06, plain('#e03a2e', 0.5), [0, 2.25, -0.33]);
      for (let k = 0; k < 5; k++) boxR(lg, 0.7, 0.04, 0.08, plain('#f4f4f0', 0.4), [0, 0.35 + k * 0.35, 0.36]);
      plane(lg, 0.7, 0.3, std(canvasTex(256, 100, (c, W2, H2) => { c.fillStyle = '#e03a2e'; c.fillRect(0, 0, W2, H2); c.fillStyle = '#fff'; c.font = 'bold 44px sans-serif'; c.textAlign = 'center'; c.fillText('SECOURS', W2 / 2, 66); }), 0.5), [0, 2.35, -0.29]); }
    model(g, 'lifebuoy', { pos: [w / 2 - 0.08, 1.6, 6], rotY: -Math.PI / 2, h: 0.7 }); model(g, 'lifebuoy', { pos: [-w / 2 + 0.12, 0.6, 9.5], rotY: Math.PI / 2, h: 0.7 });
    const R4 = rng(41);
    for (let i = 0; i < 9; i++) { const c = ['#ff5a8a', '#ffd23a', '#3ad87a', '#3a9aff', '#ff8a3a'][i % 5];   // frites en mousse appuyées au mur du fond
      const n = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 1.6, 10), plain(c, 0.7)); n.position.set(5.2 + i * 0.13, 0.78, -d / 2 + 0.2); n.rotation.z = 0.08 * (R4() - 0.5); n.castShadow = true; g.add(n); }
    for (let i = 0; i < 6; i++) boxR(g, 0.32, 0.04, 0.48, plain(['#2a6ad8', '#ffd23a', '#e03a2e'][i % 3], 0.6), [2.9 + i * 0.36, 0.06 + (i % 2) * 0.04, -d / 2 + 0.4], [0, 0.2 * (R4() - 0.5), 0]);
    for (const [x, z, c] of [[bx1 + 1.2, 6.3, '#ff7a3a'], [bx1 + 2.5, 8.2, '#3ab0e8'], [-5.2, 7.4, '#f2d23a'], [-2.6, 9.1, '#e04a8a']]) {   // serviettes posées
      plane(g, 0.7, 1.5, std(canvasTex(128, 256, (cc, W2, H2) => { cc.fillStyle = c; cc.fillRect(0, 0, W2, H2); cc.fillStyle = 'rgba(255,255,255,0.75)'; for (let k = 0; k < 4; k++) cc.fillRect(0, 30 + k * 60, W2, 14); }), 0.95), [x, 0.008, z], [-Math.PI / 2, 0, 0.3 * (R4() - 0.5)]); }
    model(g, 'potted_plant_02', { pos: [-w / 2 + 0.6, 0, d / 2 - 0.6], h: 1.6 }); model(g, 'potted_plant_01', { pos: [w / 2 - 0.6, 0, d / 2 - 0.6], h: 1.4 });
    model(g, 'metal_trash_can', { pos: [w / 2 - 0.4, 0, 9.0], h: 0.7 });
    // plafond : charpente métallique + grands luminaires
    plane(g, w, d, plain('#e8e6e0', 0.9), [0, h, 0], [Math.PI / 2, 0, 0]);
    for (let z = -d / 2 + 2; z < d / 2; z += 4) boxR(g, w, 0.35, 0.18, plain('#9aa4ae', 0.5, 0.5), [0, h - 0.2, z]);
    ceilingLights(g, h - 0.35, [-4.5, 0, 4.5], [-9, -3, 3, 9], 1.0, 1.0);
    // lumière (recette commune) : soleil chaud par les baies + lumières de salle + rebond bleuté de l'eau
    const sunL = new THREE.DirectionalLight('#fff0dc', 2.4); sunL.position.set(-14, 9, 3); sunL.target.position.set(0, 0, 0); g.add(sunL, sunL.target);
    sunL.castShadow = true; sunL.shadow.mapSize.set(2048, 2048); Object.assign(sunL.shadow.camera, { left: -14, right: 14, top: 14, bottom: -14, near: 1, far: 50 }); sunL.shadow.bias = -0.0004; sunL.shadow.normalBias = 0.02;
    for (const [x, z] of [[-3, -5], [3, -5], [-3, 5], [3, 5]]) { const p = new THREE.PointLight('#f4f6ff', 1.5, 14, 1.4); p.position.set(x, h - 0.8, z); g.add(p); }
    { const p = new THREE.PointLight('#7fd4ff', 1.6, 9, 1.5); p.position.set((bx0 + bx1) / 2, 0.4, (bz0 + bz1) / 2); g.add(p); }
    g.add(new THREE.AmbientLight('#e6f0ff', 0.3));
    model(g, 'island_tree_01', { pos: [-14, -0.4, -4], h: 8, tint: '#ffb070' }); model(g, 'island_tree_01', { pos: [-15, -0.4, 6], h: 7, tint: '#ffb070' });
    plane(g, 30, 40, pbr(firstTex(['grass', 'leafy_grass']), 30, 40, { tile: 4, tint: '#c8d8b0' }), [-22, -0.02, 0], [-Math.PI / 2, 0, 0]);
    // figurants : nageurs dans l'eau (seule la tête et les épaules dépassent), élèves sur la plage et dans les gradins
    const SW = -1.1, extras = [[-5.6, -6.0, SW, 'swim'], [-3.8, -2.0, SW, 'swim'], [-2.0, -5.5, SW, 'swim'], [-0.2, -4.2, SW, 'swim'], [-5.6, 1.0, SW, 'swim'], [-0.2, 1.2, SW, 'swim'], [-2.0, 0.6, SW, 'swim'],
      [bx1 + 1.0, 0.9], [bx1 + 1.5, 0.3], [bx1 + 2.6, 0.6], [bx1 + 3.0, 1.2], [bx1 + 1.2, -2.8], [bx1 + 1.7, -3.4],
      [-5.6, 6.6], [-5.0, 7.2], [-3.1, 6.4], [0.4, 9.4], [1.0, 9.9], [-1.6, 10.2],
      [w / 2 - 1.3, -1.0, 0.9], [w / 2 - 1.3, -4.5, 0.9], [w / 2 - 0.4, -2.5, 1.35], [w / 2 - 0.4, -6.0, 1.35], [w / 2 - 2.2, -5.5, 0.45]];
    return { real: true, hdri: firstHdri(['indoor_pool', 'pool', 'newman_locker_room', 'school_hall']), env: 0.7, room: { w, d, h }, sky: [],
      slots: SLOTS_POOL, seated: {}, faceOpp: {}, extras, extrasStand: true, interior: true, mood: 'real', exposure: 0.5, waterY: wl,
      tick: (t) => { waterTex.offset.set(Math.sin(t * 0.35) * 0.04, t * 0.03); } };
  },
};
export const SLOTS_HALL = { hall_a: [-0.5, 2.0], hall_b: [0.5, 1.6], locker: [-0.95, 0.4], door: [1.25, -0.8], hall_far: [0.0, -4.5], hall_near: [0.2, 4.2] };
export const SLOTS_YARD = { yard_a: [-0.6, 0.6], yard_b: [0.6, 0.3], bench: [-3.5, 1.9], yard_far: [0.0, -6.0], entrance: [0.0, -12.5], yard_c: [1.4, 1.6] };
export const SLOTS_CAF = { caf_a: [0.0, 2.72], caf_b: [-0.8, 2.72], caf_c: [0.8, 2.72], caf_d: [0.0, 4.08], counter: [5.6, -1.0], caf_aisle: [2.1, 1.8] };
export const SLOTS_POOL = { pool_a: [3.6, 4.2], pool_b: [4.6, 3.6], pool_edge: [3.1, 2.2], pool_front: [-1.5, 6.4], pool_block: [-2.0, -10.9], pool_bench: [4.4, 7.5] };
export const SLOTS_ROOM = { bed: [-0.95, -0.1], desk_chair: [1.0, -1.0], room_mid: [0.0, 0.6], door_room: [1.6, 1.6], window: [1.0, -1.5] };
NEEDS_REAL.hallway_real = { models: ['painted_wooden_bench', 'metal_trash_can', 'potted_plant_01', 'WetFloorSign_01', 'wall_clock', 'island_tree_01'], textures: 'ALL', hdris: ['school_hall', 'school', 'park'] };
NEEDS_REAL.schoolyard_real = { models: ['island_tree_01', 'painted_wooden_bench', 'metal_trash_can', 'street_lamp_01', 'shrub_01', 'shrub_02', 'shrub_03', 'shrub_04'], textures: 'ALL', hdris: ['school_quad', 'autumn_park', 'kloofendal_48d_partly_cloudy_puresky'] };
NEEDS_REAL.cafeteria_real = { models: ['vintage_microwave', 'potted_plant_02', 'metal_trash_can', 'wall_clock', 'island_tree_01'], textures: 'ALL', hdris: ['newman_cafeteria', 'school_hall', 'school'] };
NEEDS_REAL.teen_bedroom_real = { models: ['throw_pillows_01', 'WoodenTable_01', 'desk_lamp_arm_01', 'classic_laptop', 'dining_chair_02', 'alarm_clock_01', 'steel_frame_shelves_02', 'book_encyclopedia_set_01', 'gaming_console', 'football', 'island_tree_01'], textures: 'ALL', hdris: ['residential_garden', 'pretoria_gardens', 'hotel_room'] };
NEEDS_REAL.pool_real = { models: ['wall_clock', 'painted_wooden_bench', 'lifebuoy', 'potted_plant_01', 'potted_plant_02', 'metal_trash_can', 'island_tree_01'], textures: 'ALL', hdris: ['indoor_pool', 'pool', 'newman_locker_room'] };
export const SET_ALIASES_REAL2 = { piscine_real: 'pool_real',  couloir_real: 'hallway_real', cour_real: 'schoolyard_real', cantine_real: 'cafeteria_real', chambre_real: 'teen_bedroom_real' };
