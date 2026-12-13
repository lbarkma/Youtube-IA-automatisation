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
// tableau à moitié effacé (traces de maths) + consigne en grosses capitales à la craie, révélée lettre par lettre
let BOARD = null, PEN0 = null;
function writableBoard(SB) {
  const tex = canvasTex(2048, 680, null), { c } = tex.userData;
  const draw = (k) => { const g = c.getContext('2d'), W = c.width, H = c.height;
    const gr = g.createLinearGradient(0, 0, W, H); gr.addColorStop(0, '#2c5e45'); gr.addColorStop(1, '#245239'); g.fillStyle = gr; g.fillRect(0, 0, W, H);
    const r = rng(17); for (let i = 0; i < 140; i++) { g.fillStyle = `rgba(255,255,255,${0.006 + r() * 0.016})`; g.beginPath(); g.ellipse(r() * W, r() * H, 30 + r() * 120, 6 + r() * 20, r() * 3, 0, 7); g.fill(); }
    g.fillStyle = 'rgba(245,245,235,0.07)'; g.font = `400 ${H * 0.13}px Caveat, cursive`; g.fillText('ax² + bx + c', W * 0.06, H * 0.3); g.fillText('Δ = b² − 4ac', W * 0.08, H * 0.62); g.fillText('x = −b / 2a', W * 0.55, H * 0.85);
    const lines = String(SB.text || '').split('\n'), total = lines.join('').length; let left = Math.round(total * k);
    g.fillStyle = 'rgba(236,240,230,0.93)'; g.font = `700 ${H * 0.27}px Caveat, "DejaVu Sans", sans-serif`; try { g.letterSpacing = `${H * 0.006}px`; } catch (e) {}   /* 11/12 TOI : capitales manuscrites à la craie, grandes */   // TOI : capitales nettes à la craie g.textAlign = 'center';
    const tc = document.createElement('canvas'); tc.width = W; tc.height = H; const q = tc.getContext('2d'); q.font = g.font; q.fillStyle = g.fillStyle; try { q.letterSpacing = g.letterSpacing; } catch (e) {}
    q.lineJoin = 'round'; q.strokeStyle = q.fillStyle; q.lineWidth = H * 0.008;   // trait de craie arrondi
    let pen = null;
    lines.forEach((ln, i) => { const part = ln.slice(0, Math.max(0, left)); left -= ln.length; const x0 = W * 0.42 - q.measureText(ln).width / 2, y0 = H * (0.3 + i * 0.29);
      if (!pen && (part.length < ln.length || i === lines.length - 1)) pen = [(x0 + q.measureText(part).width) / W, (y0 - H * 0.1) / H];   // 12/12 où la craie écrit en ce moment (la prof suit)
      if (!part) return; q.fillText(part, x0, y0); q.strokeText(part, x0, y0); });
    if (BOARD) BOARD.pen = pen; else PEN0 = pen;
    q.globalCompositeOperation = 'destination-out'; const rr = rng(5); for (let i = 0; i < 9000; i++) { q.fillStyle = `rgba(0,0,0,${0.25 + rr() * 0.6})`; q.fillRect(rr() * W, rr() * H, 1 + rr() * 2.5, 1 + rr() * 1.5); }   // grain de craie
    g.drawImage(tc, 0, 0);
    g.textAlign = 'left'; tex.needsUpdate = true; };
  BOARD = { k: -1, pen: PEN0, mesh: null, draw, set(k) { k = Math.max(0, Math.min(1, k)); if (Math.abs(k - this.k) > 1e-3) { this.k = k; draw(k); } } };
  draw(0); BOARD.k = 0; return tex;
}
/** 12/12 point du tableau où la prof écrit (monde), écarté de `out` m vers la salle et de `dx` m le long du tableau */
export function boardPen(out = 0.45, dx = 0) { if (!BOARD || !BOARD.mesh || !BOARD.pen) return null; const [u, v] = BOARD.pen, [w, h] = BOARD.size;
  BOARD.mesh.updateWorldMatrix(true, false); return BOARD.mesh.localToWorld(new THREE.Vector3((u - 0.5) * w + dx, (0.5 - v) * h, out)); }
export function updateBoard(t) { const SB = (window.SPEC || {}).board; if (!BOARD || !SB) return; const a = SB.write_start ?? 0, b = SB.write_end ?? a; BOARD.set(b > a ? (t - a) / (b - a) : (t >= a ? 1 : 0)); }
function signTex(lines, bg = '#2a4a8a', fg = '#ffffff') { return canvasTex(512, 160, (c, W, H) => { c.fillStyle = bg; c.fillRect(0, 0, W, H); c.fillStyle = fg; c.textAlign = 'center';
  c.font = `bold ${H * 0.42}px sans-serif`; c.fillText(lines[0], W / 2, H * 0.52); if (lines[1]) { c.font = `${H * 0.2}px sans-serif`; c.fillText(lines[1], W / 2, H * 0.82); } }); }
function phonePosterTex() { return canvasTex(300, 420, (c, W, H) => { c.fillStyle = '#ffffff'; c.fillRect(0, 0, W, H); c.fillStyle = '#1a2a6a'; c.font = 'bold 40px sans-serif'; c.textAlign = 'center'; c.fillText('EN CLASSE', W / 2, 52);
  c.fillStyle = '#2a3a8a'; c.fillRect(W / 2 - 40, 110, 80, 150); c.strokeStyle = '#e02a2a'; c.lineWidth = 16; c.beginPath(); c.arc(W / 2, 185, 95, 0, 7); c.stroke(); c.beginPath(); c.moveTo(W / 2 - 67, 118); c.lineTo(W / 2 + 67, 252); c.stroke();
  c.fillStyle = '#1a2a6a'; c.font = 'bold 30px sans-serif'; c.fillText('PORTABLE', W / 2, 340); c.fillText('INTERDIT', W / 2, 378); }); }
function timetableTex() { return canvasTex(480, 340, (c, W, H) => { c.fillStyle = '#fbfbf6'; c.fillRect(0, 0, W, H); c.fillStyle = '#1a1a2a'; c.font = 'bold 26px sans-serif'; c.textAlign = 'center'; c.fillText('EMPLOI DU TEMPS – 2de 3', W / 2, 32);
  const cols = ['#f07a6a', '#f6c04a', '#7ac87a', '#6aa8e8', '#b08ae0', '#f0a0c8'], r = rng(4); for (let y = 0; y < 8; y++) for (let x = 0; x < 5; x++) { c.fillStyle = cols[Math.floor(r() * 6)]; c.fillRect(40 + x * 86, 52 + y * 34, 80, 28); }
  c.fillStyle = '#e8403a'; c.beginPath(); c.arc(14, 14, 9, 0, 7); c.fill(); c.fillStyle = '#3a7ad8'; c.beginPath(); c.arc(W - 14, 14, 9, 0, 7); c.fill(); }); }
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
    const front = wall(w, [0, 0, d / 2], Math.PI);   // mur du TABLEAU : les élèves le regardent (+z), comme dans une vraie classe
    wall(d, [w / 2, 0, 0], -Math.PI / 2);
    const WIN = [0, 2.6].map(x => ({ x, y: 1.0, w: 2.1, h: 1.75 }));
    const left = wall(d, [-w / 2, 0, 0], Math.PI / 2, WIN);
    // cadres de fenêtres (alu blanc) + rebord
    for (const o of WIN) { const f = plain('#eceff2', 0.4, 0.3);
      for (const [x, y, ww, hh] of [[o.x, o.y, o.w + 0.08, 0.06], [o.x, o.y + o.h, o.w + 0.08, 0.06], [o.x - o.w / 2, o.y + o.h / 2, 0.06, o.h], [o.x + o.w / 2, o.y + o.h / 2, 0.06, o.h], [o.x, o.y + o.h / 2, 0.045, o.h], [o.x, o.y + o.h * 0.68, o.w, 0.04]])
        boxR(left, ww, hh, 0.1, f, [x, y, 0]);
      boxR(left, o.w + 0.2, 0.04, 0.28, plain('#d8d4cc', 0.5), [o.x, o.y - 0.02, 0.12]); }
    // 12/12 habillage comme TOI : radiateurs sous les fenêtres, patères avec sacs et vestes, affiches, faux plafond à dalles
    for (const o of WIN) { const rad = new THREE.Group(); rad.position.set(o.x, 0.18, 0.09); left.add(rad);
      boxR(rad, o.w * 0.8, 0.55, 0.08, plain('#eef0f2', 0.45, 0.2), [0, 0.3, 0]);
      for (let i = 0; i < 16; i++) boxR(rad, 0.035, 0.52, 0.1, plain('#dfe2e6', 0.5, 0.2), [-o.w * 0.38 + i * o.w * 0.76 / 15, 0.3, 0.01]);
      boxR(rad, 0.05, 0.18, 0.05, plain('#c8ccd2', 0.4, 0.5), [o.w * 0.42, 0.06, 0]); }
    { const rwl = new THREE.Group(); rwl.position.set(w / 2 - 0.01, 0, 0); rwl.rotation.y = -Math.PI / 2; g.add(rwl);   // mur de droite
      boxR(rwl, 3.2, 0.08, 0.04, plain('#6a5a48', 0.6), [-1.6, 1.62, 0.02]);
      const BAG = ['#3a3a6a', '#8a2a2a', '#2a5a4a', '#e8a030', '#6a3a8a', '#2a4a8a'], JK = ['#e8503a', '#2a3a5a', '#4aa86a', '#f2b230'], r2 = rng(21);
      for (let i = 0; i < 8; i++) { const x = -3.0 + i * 0.4; boxR(rwl, 0.03, 0.03, 0.12, plain('#b8bcc4', 0.3, 0.8), [x, 1.6, 0.07]);
        if (r2() < 0.55) boxR(rwl, 0.3, 0.4, 0.16, plain(BAG[Math.floor(r2() * BAG.length)], 0.8), [x, 1.33, 0.1], [0, 0, (r2() - 0.5) * 0.15]);   // sac à dos
        else if (r2() < 0.8) boxR(rwl, 0.34, 0.7, 0.08, plain(JK[Math.floor(r2() * JK.length)], 0.85), [x, 1.22, 0.07], [0, 0, (r2() - 0.5) * 0.08]); }   // veste
      [['map', -0.2, 1.7], ['sci', 0.6, 1.7], ['table', 1.5, 1.7]].forEach(([k, x, y], i) => plane(rwl, 0.56, 0.78, std(posterTex(k, i + 5)), [x, y, 0.012], [0, 0, (i - 1) * 0.02])); }
    [['sci', -3.6, 1.7], ['table', -2.8, 1.75]].forEach(([k, x, y], i) => plane(back, 0.5, 0.7, std(posterTex(k, i + 9)), [x, y, 0.012]));
    { const ceil = canvasTex(512, 512, (c, W, H) => { c.fillStyle = '#f4f3ee'; c.fillRect(0, 0, W, H); const r3 = rng(33); for (let i = 0; i < 2500; i++) { c.fillStyle = 'rgba(150,145,130,0.12)'; c.fillRect(r3() * W, r3() * H, 2, 2); }
        c.strokeStyle = '#c9c6bc'; c.lineWidth = 6; c.strokeRect(0, 0, W, H); }, [w / 0.6, d / 0.6]);   // faux plafond à dalles de 60 cm (TOI)
      plane(g, w, d, std(ceil, 0.95), [0, h - 0.002, 0], [Math.PI / 2, 0, 0]); }
    // dehors : arbres de la cour (vus par les fenêtres)
    const R = rng(5);
    [['island_tree_01', -9.5, -2.5], ['island_tree_01', -11, 3.2], ['island_tree_01', -12, -7]].forEach(([m, x, z]) => model(g, m, { pos: [x, -0.4, z], rotY: R() * 6, h: 7 + R() * 2, tint: '#ffb070' })   /* feuillage d'automne (TOI) */);
    ['shrub_01', 'shrub_02'].forEach((m, i) => model(g, m, { pos: [-6.4, 0, -2 + i * 3.5], h: 1.2 }));
    plane(g, 40, 40, pbr(firstTex(['grass', 'aerial_grass']), 40, 40, { tile: 4, tint: '#c8d8b0' }), [-25, -0.02, 0], [-Math.PI / 2, 0, 0]);
    // tableau vert + rebord à craie + cadre alu
    const SB = (window.SPEC || {}).board;   // 11/12 tableau qui s'écrit (SPEC.board = { text, write_start, write_end })
    const board = std(SB ? writableBoard(SB) : chalkboardTex(['Fonctions du second degré', 'f(x) = ax² + bx + c', 'Δ = b² − 4ac', 'sommet : x = −b / 2a']), 0.92);
    boxR(front, 4.3, 1.45, 0.05, plain('#b8bec6', 0.35, 0.6), [-0.2, 1.62, 0.03]);
    const bm = plane(front, 4.15, 1.32, board, [-0.2, 1.62, 0.06]); if (SB && BOARD) { BOARD.mesh = bm; BOARD.size = [4.15, 1.32]; }
    boxR(front, 4.2, 0.04, 0.12, plain('#b8bec6', 0.35, 0.6), [-0.2, 0.9, 0.09]);
    for (let i = 0; i < 4; i++) boxR(front, 0.08, 0.012, 0.012, plain(['#ffffff', '#f2e05a', '#f4a0c0', '#ffffff'][i], 0.9), [-1.5 + i * 0.12, 0.925, 0.1]);
    model(front, 'wall_clock', { pos: [1.55, 2.62, 0.02], h: 0.36 });
    plane(front, 0.62, 0.44, std(timetableTex(), 0.9), [2.65, 1.75, 0.012]);   // emploi du temps à côté du tableau (TOI)
    plane(front, 0.34, 0.48, std(phonePosterTex(), 0.9), [3.55, 1.6, 0.012]);
    [['map', -3.0, 1.75], ['sci', -3.75, 1.65]].forEach(([k, x, y], i) => plane(front, 0.55, 0.77, std(posterTex(k, i + 13)), [x, y, 0.012], [0, 0, (i - 0.5) * 0.04]));   // 12/12 mur du tableau habillé (TOI)
    boxR(front, 0.9, 0.06, 0.25, plain('#8a6a48', 0.6), [3.1, 1.0, 0.13]); model(front, 'decorative_book_set_01', { pos: [3.0, 1.03, 0.13] });
    { const wl = new THREE.PointLight('#ffe8c8', 1.4, 6, 1.4); wl.position.set(0, 2.5, 2.4); g.add(wl); }   // le mur du tableau n'est plus gris dans l'ombre
    { // porte de la salle (mur de droite, près du tableau) + plaque « Salle 112 »
      const dw = new THREE.Group(); dw.position.set(-w / 2 + 0.01, 0, 3.0); dw.rotation.y = Math.PI / 2;   /* 11/12 calibrage TOI : porte à droite du tableau vu de la classe */ g.add(dw);
      boxR(dw, 1.06, 2.16, 0.06, plain('#c9a27a', 0.6), [0, 1.08, 0.02]); boxR(dw, 1.18, 2.24, 0.04, plain('#8a8f98', 0.4, 0.5), [0, 1.12, 0.0]);
      boxR(dw, 0.3, 0.5, 0.02, plain('#cfe4f2', 0.1, 0.2), [0.18, 1.55, 0.06]); boxR(dw, 0.14, 0.04, 0.06, plain('#b8bcc4', 0.3, 0.8), [-0.38, 1.05, 0.08]);
      plane(dw, 0.5, 0.16, std(signTex(['Salle 112', '2de 3']), 0.6), [0, 2.45, 0.02]); }
    [['table', 2.7, 1.55], ['map', 3.45, 1.55]].forEach(([k, x, y], i) => plane(back, 0.6, 0.84, std(posterTex(k, i)), [x, y, 0.012]));
    // bureau du prof + ordi + plante
    model(g, 'metal_office_desk', { pos: [-2.2, 0, 3.35], rotY: 0, h: 0.76 });
    // (11/12 plus d'ordinateur sur le bureau de la prof : il cachait l'échange de la pièce)
    model(g, 'binder_notebook', { pos: [-2.6, 0.77, 3.25] });
    model(g, 'potted_plant_01', { pos: [-4.1, 0, 3.8], h: 1.1 });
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
    const rw = new THREE.Group(); rw.position.set(1.2, 0, -d / 2 + 0.01); g.add(rw);   // liège + affiches au mur du fond (vu derrière les élèves, comme chez TOI)
    [['table', -1.4, 1.55], ['map', -2.2, 1.55]].forEach(([k, x, y], i) => plane(rw, 0.6, 0.84, std(posterTex(k, i + 2)), [x, y, 0.012]));
    boxR(rw, 2.1, 1.2, 0.03, plain('#8a6a48', 0.7), [0, 1.65, 0.015]); plane(rw, 2.0, 1.1, std(cork, 0.95), [0, 1.65, 0.035]);
    // néons au plafond
    for (const x of [-2.4, 0, 2.4]) for (const z of [-2.2, 1.0]) {
      boxR(g, 0.62, 0.06, 1.24, plain('#ecebe6', 0.5), [x, h - 0.03, z]);   // plafonnier encastré type dalle (TOI)
      const p = new THREE.Mesh(new THREE.PlaneGeometry(0.54, 1.16), new THREE.MeshBasicMaterial({ color: '#fffef8' })); p.position.set(x, h - 0.065, z); p.rotation.x = Math.PI / 2; g.add(p);
    }
    // tables + chaises d'élèves (4 colonnes x 4 rangs). Comme chez TOI les élèves sont filmés DEPUIS le tableau :
    // ils regardent la caméra (+z), la table est devant eux (elle cache le bas du corps), la chaise derrière.
    const seats = [];
    for (const x of [-3.0, -2.2, -1.2, -0.4, 0.4, 1.2, 2.2, 3.0]) for (const z of [-2.7, -1.25, 0.2, 1.65]) {   // tables par deux, classe pleine
      const dk = model(g, 'SchoolDesk_01', { pos: [x, 0, z + 0.5], rotY: 0, h: 0.76 });
      if (dk) { const bb = new THREE.Box3().setFromObject(dk);   // panneau de façade : cache les jambes des élèves assis (tables TOI)
        boxR(g, (bb.max.x - bb.min.x) * 0.96, 0.46, 0.015, plain('#9aa6b2', 0.6, 0.3), [x, 0.43, bb.max.z - 0.03]); }
      model(g, 'SchoolChair_01', { pos: [x, 0, z - 0.08], rotY: 0, h: 0.85 });
      {   // 11/12 affaires sur les tables (TOI : cahier ouvert, trousse, gourde, sac au pied)
        const r = rng(Math.round((x + 5) * 31 + (z + 5) * 97)), top = 0.765, NB = ['#3a7ad8', '#e8609a', '#4aa86a', '#f2b230', '#8a5ad8'];
        boxR(g, 0.3, 0.012, 0.22, plain(NB[Math.floor(r() * NB.length)], 0.7), [x - 0.05 + r() * 0.1, top, z + 0.55], [0, (r() - 0.5) * 0.5, 0]);
        boxR(g, 0.28, 0.004, 0.2, plain('#f6f4ee', 0.8), [x - 0.05, top + 0.009, z + 0.55], [0, (r() - 0.5) * 0.3, 0]);
        if (r() < 0.6) boxR(g, 0.2, 0.05, 0.07, plain(NB[Math.floor(r() * NB.length)], 0.6), [x + 0.18 * (r() < 0.5 ? -1 : 1), top + 0.025, z + 0.72], [0, (r() - 0.5) * 0.6, 0]);
        if (r() < 0.35) { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.2, 16), plain(['#2f6a8a', '#e8c030', '#e05040'][Math.floor(r() * 3)], 0.4, 0.3)); b.position.set(x + 0.25, top + 0.1, z + 0.45); b.castShadow = true; g.add(b); }
        if (r() < 0.5) boxR(g, 0.3, 0.34, 0.16, plain(['#3a3a6a', '#6a3a8a', '#2a5a4a', '#8a2a2a'][Math.floor(r() * 4)], 0.8), [x + 0.32, 0.17, z + 0.15], [0, (r() - 0.5), 0]);
      }
      seats.push([x, z]);
    }
    // lumière : soleil par les fenêtres (ombres), plafonniers
    const sunL = new THREE.DirectionalLight('#ffd49a', 3.8); sunL.position.set(-9, 6.5, 2); sunL.target.position.set(0, 0, 0); g.add(sunL, sunL.target);
    sunL.castShadow = true; sunL.shadow.mapSize.set(2048, 2048); Object.assign(sunL.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: 1, far: 30 }); sunL.shadow.bias = -0.0004; sunL.shadow.normalBias = 0.02; sunL.shadow.radius = 4;
    for (const x of [-2.4, 2.4]) { const p = new THREE.PointLight('#fff6e8', 2.2, 9, 1.6); p.position.set(x, h - 0.4, -0.6); g.add(p); }
    g.add(new THREE.AmbientLight('#eef2ff', 0.45)); { const up = new THREE.PointLight('#ffffff', 1.6, 7, 1.2); up.position.set(0, 1.6, 0.5); g.add(up); }
    return { real: true, hdri: firstHdri(HDRI_CLASS), env: 0.95, room: { w, d, h }, sky: [],
      slots: SLOTS_CLASS, seated: { far_left: true, left: true, center: true, right: true, far_right: true }, faceOpp: { board: true, teacher_desk: true, board_right: true }, seatY: 0.47, desks: true,
      extras: seats.filter(([x, z]) => !Object.values(SLOTS_CLASS).some(([a, b]) => Math.abs(a - x) < 0.1 && Math.abs(b - z) < 0.1)),
      surfaceY: 0.76, interior: true, mood: 'real', exposure: 0.88 };   // 13/12 calé par qc_lieu.py sur TOI
  },
};
const SLOTS_CLASS = { far_left: [-2.2, 1.65], left: [-1.2, 1.65], center: [-0.4, 1.65], right: [0.4, 1.65], far_right: [2.2, 1.65], board: [0.5, 3.75], board_write: [0.3, 3.95], board_right: [-1.75, 2.9], board_mid: [0.9, 3.85], teacher_desk: [-2.2, 3.85], at_desk: [-2.25, 2.5] };
const HDRI_CLASS = ['school', 'park', 'sunny', 'skies', 'partly'];
NEEDS_REAL.classroom_real = { models: MODELS_CLASS, textures: 'ALL', hdris: HDRI_CLASS };
export const SET_ALIASES_REAL = { classe_real: 'classroom_real' };
