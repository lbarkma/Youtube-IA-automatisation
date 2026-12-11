// Décors RÉALISTES (11/12) comme la chaîne TOI : vrais modèles 3D, textures PBR et ciels HDRI (Poly Haven, CC0),
// éclairage physique et ombres douces. Persos 2D dessinés posés dedans. Convention : sol y = 0, caméra du côté +z.
// Chaque décor déclare ce qu'il charge dans NEEDS_REAL (préchargé par real.js avant la 1re image).
import { THREE, canvasTex } from './core.js';
import { model, pbr, plain, plane, boxR, wallWithHoles, firstTex, firstHdri, hasModel } from './real.js';
import { rng } from './paint.js';

const MODELS_CLASS = ['SchoolDesk_01', 'SchoolChair_01', 'mounted_fluorescent_lights', 'wall_clock', 'steel_frame_shelves_01', 'potted_plant_01',
  'potted_plant_02', 'potted_plant_04', 'book_encyclopedia_set_01', 'decorative_book_set_01', 'cardboard_box_01', 'metal_trash_can', 'metal_office_desk',
  'drawer_cabinet', 'classic_laptop', 'binder_notebook', 'stationery_supplies', 'office_notepads', 'island_tree_01', 'jacaranda_tree', 'tree_small_02',
  'shrub_01', 'shrub_02', 'painted_wooden_shelves', 'desk_lamp_arm_01', 'projector_screen'];

export const NEEDS_REAL = {};

// tableau vert écrit à la craie (texture dessinée) : texte en Caveat, parabole, etc.
function chalkboardTex(lines, drawing = 'parabola') {
  return canvasTex(2048, 680, (c, W, H) => {
    const gr = c.createLinearGradient(0, 0, W, H); gr.addColorStop(0, '#1f4a36'); gr.addColorStop(1, '#173d2c'); c.fillStyle = gr; c.fillRect(0, 0, W, H);
    const r = rng(17); for (let i = 0; i < 900; i++) { c.fillStyle = `rgba(255,255,255,${0.015 + r() * 0.03})`; c.beginPath(); c.ellipse(r() * W, r() * H, 30 + r() * 120, 6 + r() * 20, r() * 3, 0, 7); c.fill(); }   // traces d'effaçage
    c.fillStyle = 'rgba(245,245,235,0.92)'; c.font = `700 ${H * 0.1}px Caveat, cursive`; c.fillText(lines[0] || '', W * 0.05, H * 0.17);
    c.fillRect(W * 0.05, H * 0.2, W * 0.33, 3);
    c.font = `400 ${H * 0.085}px Caveat, cursive`; (lines.slice(1)).forEach((t, i) => c.fillText(t, W * 0.06, H * (0.36 + i * 0.13)));
    if (drawing === 'parabola') { c.strokeStyle = 'rgba(245,245,235,0.9)'; c.lineWidth = 5; c.beginPath(); c.moveTo(W * 0.6, H * 0.85); c.lineTo(W * 0.92, H * 0.85); c.moveTo(W * 0.76, H * 0.95); c.lineTo(W * 0.76, H * 0.12); c.stroke();
      c.beginPath(); for (let x = -1; x <= 1.001; x += 0.02) { const px = W * (0.76 + x * 0.12), py = H * (0.85 - 0.62 * (1 - x * x)); x === -1 ? c.moveTo(px, py) : c.lineTo(px, py); } c.stroke();
      c.font = `400 ${H * 0.07}px Caveat, cursive`; c.fillText('y', W * 0.77, H * 0.12); c.fillText('x', W * 0.93, H * 0.84); }
  });
}
function posterTex(kind, seed) {
  const r = rng(seed);
  return canvasTex(400, 560, (c, W, H) => {
    const bg = ['#f6f0e0', '#e8f4ff', '#fff4d0', '#f0e8ff'][seed % 4]; c.fillStyle = bg; c.fillRect(0, 0, W, H);
    if (kind === 'table') { const cols = ['#e85a4a', '#f2b230', '#4aa86a', '#3a7ad8', '#8a5ad8']; for (let y = 0; y < 10; y++) for (let x = 0; x < 6; x++) { c.fillStyle = cols[(x + y) % 5]; c.globalAlpha = 0.55 + r() * 0.4; c.fillRect(20 + x * 60, 90 + y * 44, 56, 40); } c.globalAlpha = 1; }
    else if (kind === 'map') { c.fillStyle = '#9ad0f0'; c.fillRect(20, 80, W - 40, H - 120); c.fillStyle = '#7ab86a'; for (let i = 0; i < 6; i++) { c.beginPath(); c.ellipse(60 + r() * (W - 120), 140 + r() * (H - 240), 30 + r() * 60, 20 + r() * 50, r() * 3, 0, 7); c.fill(); } }
    else { c.fillStyle = '#3a7ad8'; c.beginPath(); c.arc(W / 2, H * 0.45, W * 0.28, 0, 7); c.fill(); c.fillStyle = '#f2b230'; c.fillRect(W * 0.2, H * 0.78, W * 0.6, 30); }
    c.fillStyle = '#2a2a3a'; c.font = 'bold 40px sans-serif'; c.fillText(['TABLEAU', 'CARTE', 'SCIENCES', 'RÈGLES'][seed % 4], 24, 56);
  });
}
const std = (map, rough = 0.85) => { const m = new THREE.MeshStandardMaterial({ map, roughness: rough }); m.userData.outlineParameters = { visible: false }; return m; };

export const SETS_REAL = {
  // salle de classe réaliste (comme TOI « payer pour respirer » / « dormi en cours ») : murs plâtre beige + soubassement
  // bleu-gris, tableau vert écrit, néons, fenêtres sur la cour (ciel HDRI + arbres), tables et chaises d'école.
  classroom_real(g) {
    const w = 9.6, d = 8.6, h = 3.1;
    const plaster = firstTex(['painted_plaster_wall', 'beige_wall_001', 'plaster', 'painted']), floorT = firstTex(['floor_tiles_02', 'floor_tiles_04', 'tiles']);
    const wallUp = (W, H) => pbr(plaster, W, H, { tile: 2.5, tint: '#f1e7d3', nor: 0.6 });
    const wallLow = (W, H) => pbr(plaster, W, H, { tile: 2.5, tint: '#6b7f97', nor: 0.6 });
    // sol, plafond
    plane(g, w, d, pbr(floorT, w, d, { tile: 2.2, tint: '#efe2cc', rough: 0.5 }), [0, 0, 0], [-Math.PI / 2, 0, 0]);
    plane(g, w, d, plain('#fbfbf8', 0.9), [0, h, 0], [Math.PI / 2, 0, 0]);
    // murs : fond (tableau), droite (porte, liège), arrière ; gauche = fenêtres (mur percé)
    const LOW = 1.05;
    const wall = (W, pos, rotY, holes = []) => { wallWithHoles(g, W, h, wallUp(W, h), holes, pos, rotY);
      const low = new THREE.Mesh(new THREE.PlaneGeometry(W, LOW), wallLow(W, LOW)); low.position.set(0, LOW / 2, 0.006); low.receiveShadow = true;
      const grp = new THREE.Group(); grp.position.set(...pos); grp.rotation.y = rotY; grp.add(low); g.add(grp);
      boxR(grp, W, 0.05, 0.03, plain('#3e4c5e', 0.5), [0, LOW, 0.015]); return grp; };
    const back = wall(w, [0, 0, -d / 2], 0);
    wall(w, [0, 0, d / 2], Math.PI);
    wall(d, [w / 2, 0, 0], -Math.PI / 2);
    const WIN = [-2.6, 0, 2.6].map(x => ({ x, y: 1.0, w: 2.1, h: 1.75 }));
    const left = wall(d, [-w / 2, 0, 0], Math.PI / 2, WIN);
    // cadres de fenêtres (alu blanc) + rebord
    for (const o of WIN) { const f = plain('#eceff2', 0.4, 0.3);
      for (const [x, y, ww, hh] of [[o.x, o.y, o.w + 0.08, 0.06], [o.x, o.y + o.h, o.w + 0.08, 0.06], [o.x - o.w / 2, o.y + o.h / 2, 0.06, o.h], [o.x + o.w / 2, o.y + o.h / 2, 0.06, o.h], [o.x, o.y + o.h / 2, 0.045, o.h], [o.x, o.y + o.h * 0.68, o.w, 0.04]])
        boxR(left, ww, hh, 0.1, f, [x, y, 0]);
      boxR(left, o.w + 0.2, 0.04, 0.28, plain('#d8d4cc', 0.5), [o.x, o.y - 0.02, 0.12]); }
    // dehors : arbres de la cour (vus par les fenêtres)
    const R = rng(5);
    [['island_tree_01', -9.5, -2.5], ['island_tree_01', -11, 3.2], ['island_tree_01', -12, -7]].forEach(([m, x, z]) => model(g, m, { pos: [x, -0.4, z], rotY: R() * 6, h: 7 + R() * 2, tint: '#ffb070' })   /* feuillage d'automne (TOI) */);
    ['shrub_01', 'shrub_02'].forEach((m, i) => model(g, m, { pos: [-6.4, 0, -2 + i * 3.5], h: 1.2 }));
    plane(g, 40, 40, pbr(firstTex(['grass', 'aerial_grass']), 40, 40, { tile: 4, tint: '#c8d8b0' }), [-25, -0.02, 0], [-Math.PI / 2, 0, 0]);
    // tableau vert + rebord à craie + cadre alu
    const board = std(chalkboardTex(['Fonctions du second degré', 'f(x) = ax² + bx + c', 'Δ = b² − 4ac', 'sommet : x = −b / 2a']), 0.92);
    boxR(back, 4.3, 1.45, 0.05, plain('#b8bec6', 0.35, 0.6), [-0.2, 1.62, 0.03]);
    plane(back, 4.15, 1.32, board, [-0.2, 1.62, 0.06]);
    boxR(back, 4.2, 0.04, 0.12, plain('#b8bec6', 0.35, 0.6), [-0.2, 0.9, 0.09]);
    for (let i = 0; i < 4; i++) boxR(back, 0.08, 0.012, 0.012, plain(['#ffffff', '#f2e05a', '#f4a0c0', '#ffffff'][i], 0.9), [-1.5 + i * 0.12, 0.925, 0.1]);
    model(back, 'wall_clock', { pos: [2.6, 2.55, 0.02], h: 0.34 });
    [['table', 2.7, 1.55], ['map', 3.45, 1.55]].forEach(([k, x, y], i) => plane(back, 0.6, 0.84, std(posterTex(k, i)), [x, y, 0.012]));
    // bureau du prof + ordi + plante
    model(g, 'metal_office_desk', { pos: [2.2, 0, -3.3], rotY: Math.PI, h: 0.76 });
    model(g, 'classic_laptop', { pos: [2.0, 0.77, -3.25], rotY: Math.PI * 0.9 });
    model(g, 'binder_notebook', { pos: [2.6, 0.77, -3.2] });
    model(g, 'potted_plant_01', { pos: [4.1, 0, -3.8], h: 1.1 });
    // côté droit : étagères de livres, liège, poubelle, cartons
    model(g, 'steel_frame_shelves_01', { pos: [4.45, 0, 0.6], rotY: -Math.PI / 2, h: 1.9 });
    model(g, 'book_encyclopedia_set_01', { pos: [4.35, 0.83, 0.6], rotY: -Math.PI / 2 });
    model(g, 'decorative_book_set_01', { pos: [4.35, 1.33, 0.3], rotY: -Math.PI / 2 });
    model(g, 'cardboard_box_01', { pos: [4.2, 0, 2.2], rotY: 0.3, h: 0.45 });
    model(g, 'metal_trash_can', { pos: [3.9, 0, -2.4], h: 0.5 });
    model(g, 'potted_plant_04', { pos: [-4.2, 0, -3.8], h: 1.0 });
    model(g, 'potted_plant_02', { pos: [-4.3, 0.98, 0], h: 0.45 });
    const cork = canvasTex(900, 500, (c, W, H) => { c.fillStyle = '#c49a64'; c.fillRect(0, 0, W, H); const r = rng(8); for (let i = 0; i < 3000; i++) { c.fillStyle = `rgba(${r() < 0.5 ? '90,60,30' : '230,200,150'},0.25)`; c.fillRect(r() * W, r() * H, 3, 3); }
      for (let i = 0; i < 9; i++) { c.save(); c.translate(60 + (i % 5) * 170 + r() * 20, 60 + Math.floor(i / 5) * 220 + r() * 30); c.rotate((r() - 0.5) * 0.2); c.fillStyle = ['#fff', '#fff6a0', '#d0f0ff', '#ffd0e0'][i % 4]; c.fillRect(0, 0, 130, 170); c.fillStyle = 'rgba(40,40,60,0.6)'; for (let k = 0; k < 6; k++) c.fillRect(14, 24 + k * 22, 60 + r() * 50, 6); c.fillStyle = '#e83a3a'; c.beginPath(); c.arc(65, 8, 7, 0, 7); c.fill(); c.restore(); } });
    const rw = new THREE.Group(); rw.position.set(w / 2 - 0.01, 0, -1.6); rw.rotation.y = -Math.PI / 2; g.add(rw);
    boxR(rw, 2.1, 1.2, 0.03, plain('#8a6a48', 0.7), [0, 1.65, 0.015]); plane(rw, 2.0, 1.1, std(cork, 0.95), [0, 1.65, 0.035]);
    // néons au plafond
    for (const x of [-2.4, 0, 2.4]) for (const z of [-2.2, 1.0]) {
      boxR(g, 0.62, 0.06, 1.24, plain('#ecebe6', 0.5), [x, h - 0.03, z]);   // plafonnier encastré type dalle (TOI)
      const p = new THREE.Mesh(new THREE.PlaneGeometry(0.54, 1.16), new THREE.MeshBasicMaterial({ color: '#fffef8' })); p.position.set(x, h - 0.065, z); p.rotation.x = Math.PI / 2; g.add(p);
    }
    // tables + chaises d'élèves (4 colonnes x 4 rangs). Comme chez TOI les élèves sont filmés DEPUIS le tableau :
    // ils regardent la caméra (+z), la table est devant eux (elle cache le bas du corps), la chaise derrière.
    const seats = [];
    for (const x of [-3.0, -2.2, -0.4, 0.4, 2.2, 3.0]) for (const z of [-2.7, -1.25, 0.2, 1.65]) {   // tables par deux, classe pleine
      const dk = model(g, 'SchoolDesk_01', { pos: [x, 0, z + 0.5], rotY: 0, h: 0.76 });
      if (dk) { const bb = new THREE.Box3().setFromObject(dk);   // panneau de façade : cache les jambes des élèves assis (tables TOI)
        boxR(g, (bb.max.x - bb.min.x) * 0.96, 0.46, 0.015, plain('#9aa6b2', 0.6, 0.3), [x, 0.43, bb.max.z - 0.03]); }
      model(g, 'SchoolChair_01', { pos: [x, 0, z - 0.08], rotY: 0, h: 0.85 });
      seats.push([x, z]);
    }
    // lumière : soleil par les fenêtres (ombres), plafonniers
    const sunL = new THREE.DirectionalLight('#ffd49a', 3.8); sunL.position.set(-9, 6.5, 2); sunL.target.position.set(0, 0, 0); g.add(sunL, sunL.target);
    sunL.castShadow = true; sunL.shadow.mapSize.set(2048, 2048); Object.assign(sunL.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: 1, far: 30 }); sunL.shadow.bias = -0.0004; sunL.shadow.normalBias = 0.02; sunL.shadow.radius = 4;
    for (const x of [-2.4, 2.4]) { const p = new THREE.PointLight('#fff6e8', 2.2, 9, 1.6); p.position.set(x, h - 0.4, -0.6); g.add(p); }
    g.add(new THREE.AmbientLight('#eef2ff', 0.45)); { const up = new THREE.PointLight('#ffffff', 1.6, 7, 1.2); up.position.set(0, 1.6, 0.5); g.add(up); }
    return { real: true, hdri: firstHdri(HDRI_CLASS), env: 0.95, room: { w, d, h }, sky: [],
      slots: SLOTS_CLASS, seated: { far_left: true, left: true, center: true, right: true, far_right: true }, seatY: 0.47, desks: true,
      extras: seats.filter(([x, z]) => !Object.values(SLOTS_CLASS).some(([a, b]) => Math.abs(a - x) < 0.1 && Math.abs(b - z) < 0.1)),
      surfaceY: 0.76, interior: true, mood: 'real' };
  },
};
const SLOTS_CLASS = { far_left: [-2.2, 1.65], left: [-0.4, 0.2], center: [-0.4, 1.65], right: [0.4, 1.65], far_right: [2.2, 1.65] };
const HDRI_CLASS = ['school', 'park', 'sunny', 'skies', 'partly'];
NEEDS_REAL.classroom_real = { models: MODELS_CLASS, textures: 'ALL', hdris: HDRI_CLASS };
export const SET_ALIASES_REAL = { classe_real: 'classroom_real' };
