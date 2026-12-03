// Décors 3D de la série « Le patron tyran » (02/12) : penthouse du patron, open space vidé (40 bureaux, cartons),
// cité HLM la nuit, cage d'escalier (ascenseur en panne), palier de Julien, salon en cartons avec sapin sans cadeaux.
// Fusionnés dans SETS (sets.js). Même convention que sets.js (centré en 0, sol y = 0, persos tournés vers +z).
import { THREE, toon, basic, glow, mesh, box, cyl, sph, canvasTex, textPanel, patternTex, tr } from './core.js';
import { makeProp } from './props.js';
import { room, put, slots, grime } from './sets.js';

// panorama de gratte-ciel de nuit (vitre du penthouse)
const skylineTex = (dawn) => canvasTex(1024, 384, (c, W, H) => {
  const gr = c.createLinearGradient(0, 0, 0, H); if (dawn) { gr.addColorStop(0, '#2a3a7a'); gr.addColorStop(0.6, '#c87a8a'); gr.addColorStop(1, '#ffb070'); } else { gr.addColorStop(0, '#060a24'); gr.addColorStop(1, '#2a2a5a'); }
  c.fillStyle = gr; c.fillRect(0, 0, W, H);
  let x = 0, k = 1; while (x < W) { const w = 40 + (k * 37) % 70, h = 90 + (k * 53) % 220; c.fillStyle = k % 3 ? '#121830' : '#1a2040'; c.fillRect(x, H - h, w, h);
    for (let yy = H - h + 10; yy < H - 8; yy += 16) for (let xx = x + 6; xx < x + w - 6; xx += 12) if (((xx * 7 + yy * 13 + k) % 5) > 1) { c.fillStyle = ((xx + yy) % 3) ? 'rgba(255,214,120,0.9)' : 'rgba(180,220,255,0.8)'; c.fillRect(xx, yy, 6, 8); }
    if (k % 4 === 0) { c.fillStyle = '#ff3a3a'; c.beginPath(); c.arc(x + w / 2, H - h - 6, 4, 0, 7); c.fill(); }
    x += w + 4; k++; }
});
// mur de béton tagué (cage d'escalier)
const tagTex = () => canvasTex(512, 256, (c, W, H) => {
  c.fillStyle = '#9a9a94'; c.fillRect(0, 0, W, H); for (let i = 0; i < 500; i++) { c.fillStyle = `rgba(${60 + (i % 40)},${60 + (i % 40)},60,0.08)`; c.fillRect((i * 37) % W, (i * 91) % H, 3, 3); }
  c.fillStyle = '#6a7a8a'; c.fillRect(0, H * 0.55, W, H * 0.45);   // soubassement peint
  c.lineWidth = 8; c.lineJoin = 'round';
  c.font = '900 italic 64px Montserrat, DejaVu Sans'; c.strokeStyle = '#1a1a22'; c.fillStyle = '#e83a8a'; c.strokeText('NIK', 30, 120); c.fillText('NIK', 30, 120);
  c.font = '900 52px Montserrat, DejaVu Sans'; c.fillStyle = '#3ad8a8'; c.strokeText('LV', 420, 200); c.fillText('LV', 420, 200);
  c.strokeStyle = '#2a2a2a'; c.lineWidth = 3; c.beginPath(); c.moveTo(220, 40); c.bezierCurveTo(260, 10, 300, 70, 280, 110); c.stroke();
});

export const SETS_PATRON = {
  // penthouse : baie vitrée panoramique sur la ville, lit king size, tables de nuit dorées, champagne, tableau
  penthouse(g, v) {
    const r = room(g, { w: 8, d: 6, h: 3.2, wall: '#e8e4dc', wall2: '#d8d2c6', floor: ['planks', '#4a3428', '#3a281e'], ceiling: '#f4f2ee', windows: [], lamp: false });
    const sky = basic('#ffffff', { map: skylineTex(v === 1) }); mesh(new THREE.PlaneGeometry(8, 3.0), sky, g, [0, 1.6, -2.98]);
    for (let i = 0; i <= 5; i++) mesh(box(0.06, 3.2, 0.08), toon('#1a1a20'), g, [-4 + i * 1.6, 1.6, -2.94]); mesh(box(8, 0.08, 0.1), toon('#1a1a20'), g, [0, 0.12, -2.93]);
    // lit king size : tête de lit capitonnée, draps blancs, couette anthracite, coussins
    mesh(box(2.4, 1.2, 0.14, 0.04), toon('#2a2a32'), g, [0, 0.6, -2.55]); for (let i = 0; i < 5; i++) for (let j = 0; j < 2; j++) mesh(sph(0.03, 6, 4), toon('#1a1a20'), g, [-0.9 + i * 0.45, 0.55 + j * 0.35, -2.47]);
    mesh(box(2.2, 0.3, 2.2, 0.05), toon('#2a2a32'), g, [0, 0.15, -1.4]); mesh(box(2.1, 0.22, 2.1, 0.08), toon('#f8f6f2'), g, [0, 0.41, -1.4]);
    mesh(box(2.16, 0.08, 1.3, 0.04), toon('#3a3e4a'), g, [0, 0.55, -0.98]); for (const x of [-0.55, 0.55]) mesh(box(0.75, 0.18, 0.4, 0.08), toon('#ffffff'), g, [x, 0.62, -2.25], [-0.3, 0, 0]);
    // tables de nuit, lampes dorées, champagne, montre
    for (const s of [-1, 1]) { mesh(box(0.55, 0.5, 0.45, 0.02), toon('#1a1a20'), g, [s * 1.55, 0.25, -2.2]); mesh(cyl(0.08, 0.12, 0.05, 16), toon('#d8a830'), g, [s * 1.55, 0.53, -2.2]); mesh(cyl(0.015, 0.015, 0.4, 8), toon('#d8a830'), g, [s * 1.55, 0.75, -2.2]); mesh(cyl(0.14, 0.2, 0.22, 20, 1), glow('#fff0c8'), g, [s * 1.55, 1.0, -2.2]); }
    put(g, 'champagne', [-1.62, 0.5, -2.2]); put(g, 'gold_watch', [1.5, 0.5, -2.1], 0.6);
    // tableau abstrait, tapis, fauteuil, plante
    const art = canvasTex(256, 192, (c, W, H) => { c.fillStyle = '#f4f0e8'; c.fillRect(0, 0, W, H); for (const [x, y, rr, col] of [[70, 80, 60, '#d8302a'], [170, 110, 70, '#1a1a22'], [120, 60, 30, '#e8b830']]) { c.fillStyle = col; c.beginPath(); c.arc(x, y, rr, 0, 7); c.fill(); } });
    mesh(box(1.5, 1.1, 0.04), toon('#d8a830'), g, [-3.97, 1.7, -0.4], [0, Math.PI / 2, 0]); mesh(new THREE.PlaneGeometry(1.4, 1.0), basic('#fff', { map: art }), g, [-3.94, 1.7, -0.4], [0, Math.PI / 2, 0]);
    mesh(cyl(1.4, 1.4, 0.01, 32), toon('#c8c0b0'), g, [0, 0.005, 0.5]);
    mesh(box(0.8, 0.45, 0.8, 0.1), toon('#8a2a3a'), g, [2.9, 0.22, 0.3]); mesh(box(0.8, 0.5, 0.18, 0.08), toon('#8a2a3a'), g, [2.9, 0.65, -0.02]);
    put(g, 'plant', [3.4, 0, -2.4], 0, '', 1.6);
    for (let i = 0; i < 6; i++) mesh(cyl(0.05, 0.05, 0.02, 12), glow('#fff6dc'), g, [-3 + i * 1.2, 3.18, 0.3]);   // spots encastrés
    return { ...r, sky: [], slots: slots(0.4), bed: [0, 0.52, -1.75], bedZ: 2.15, surfaceY: 0.5, mood: v === 1 ? 'morning' : 'night' };
  },
  // open space vidé : 12 bureaux, écrans éteints, cartons, chaises de travers, logo DELORME INDUSTRIES, guirlande décrochée
  open_office(g, v) {
    const r = room(g, { w: 11, d: 9, h: 3, wall: '#e4e8ee', wall2: '#d4dae4', floor: ['tiles', '#7a8496', '#6e7888'], ceiling: '#f0f2f4', windows: [{ wall: 'left', x: -2, y: 1.6, w: 2.2, h: 1.6 }, { wall: 'left', x: 1.5, y: 1.6, w: 2.2, h: 1.6 }], lamp: false });
    const deskM = toon('#f4f4f2'), legM = toon('#5a5e68'), scr = toon('#16181e');
    let k = 0;
    for (let row = 0; row < 3; row++) for (let col = 0; col < 4; col++) {
      const x = -3.3 + col * 2.2, z = -3.4 + row * 1.7; k++;
      mesh(box(1.6, 0.05, 0.8, 0.01), deskM, g, [x, 0.75, z]); for (const [dx, dz] of [[-0.75, -0.35], [0.75, -0.35], [-0.75, 0.35], [0.75, 0.35]]) mesh(box(0.04, 0.74, 0.04), legM, g, [x + dx, 0.37, z + dz]);
      mesh(box(0.55, 0.34, 0.03, 0.01), scr, g, [x, 1.0, z - 0.25]); mesh(box(0.05, 0.18, 0.05), legM, g, [x, 0.84, z - 0.27]);
      mesh(box(1.6, 0.45, 0.03), toon('#8aa0b8'), g, [x, 1.0, z - 0.42]);   // cloison basse
      const ch = makeProp('chair'); ch.position.set(x + Math.sin(k * 3) * 0.4, 0, z + 0.65); ch.rotation.y = Math.PI + Math.sin(k * 7) * 0.9; g.add(ch);
      if (k % 3 !== 0) { const b = makeProp('office_box'); b.position.set(x + 0.35 * (k % 2 ? 1 : -1), 0.775, z + 0.05); b.rotation.y = Math.sin(k) * 0.4; b.scale.setScalar(0.8); g.add(b); }
      else { const b = makeProp('office_box'); b.position.set(x - 0.3, 0, z + 0.7); b.rotation.y = k; g.add(b); }
    }
    // logo sur le mur du fond
    mesh(box(4.2, 0.9, 0.06), toon('#1c2236'), g, [0, 2.3, -4.46]); textPanel(g, 'DELORME / INDUSTRIES', 4.0, 0.8, { bg: '#1c2236', fg: '#e8c23a', pos: [0, 2.3, -4.42], size: 0.7 });
    // guirlande de Noël à moitié décrochée
    for (let i = 0; i < 24; i++) { const x = -5 + i * 0.32, sag = i < 14 ? 2.85 - Math.sin(i / 13 * Math.PI) * 0.25 : 2.6 - (i - 14) * 0.16; mesh(sph(0.05, 8, 6), toon(i % 2 ? '#d8302a' : '#2a9a4a'), g, [x, Math.max(0.3, sag), -4.4]); }
    // néons du plafond (la moitié éteints)
    for (let i = 0; i < 4; i++) for (let j = 0; j < 2; j++) mesh(box(1.4, 0.04, 0.3), (i + j) % 2 ? toon('#c8ccd4') : glow('#f4faff'), g, [-3.3 + i * 2.2, 2.97, -2.5 + j * 2.5]);
    // poste de l'assistante au premier plan (lampe, téléphone fixe, plante)
    if (v === 1) { mesh(box(1.8, 0.05, 0.75, 0.01), toon('#3a2a20'), g, [1.4, 0.75, 1.6]); for (const dx of [-0.85, 0.85]) mesh(box(0.05, 0.74, 0.7), toon('#2a1e16'), g, [1.4 + dx, 0.37, 1.6]); put(g, 'laptop', [1.2, 0.775, 1.5], Math.PI); put(g, 'plant', [2.1, 0.775, 1.5], 0, '', 0.6); textPanel(g, 'N. BENALI', 0.4, 0.1, { bg: '#e8c23a', fg: '#1a1a22', pos: [1.4, 0.83, 1.99], size: 0.8 }); }
    return { ...r, slots: slots(v === 1 ? 2.3 : 1.2, 1.1), surfaceY: 0.775, mood: 'gloomy' };
  },
  // cité HLM la nuit : 3 tours, fenêtres allumées, lampadaires orange, voitures, neige
  cite(g, v) {
    mesh(new THREE.PlaneGeometry(60, 30), toon('#d8dde8'), g, [0, 0, 2], [-Math.PI / 2, 0, 0]);   // neige au sol
    mesh(new THREE.PlaneGeometry(40, 3), toon('#4a4e5a'), g, [0, 0.01, 3.2], [-Math.PI / 2, 0, 0]);
    const tower = (x, z, w, h, col) => { mesh(box(w, h, 4), toon(col), g, [x, h / 2, z]);
      for (let f = 0; f < Math.floor(h / 1.4) - 1; f++) for (let i = 0; i < Math.floor(w / 1.1); i++) { const lit = ((f * 7 + i * 3 + x) % 5) > 1; mesh(box(0.6, 0.75, 0.05), lit ? glow(((f + i) % 4) ? '#ffd27a' : '#a8d0ff') : toon('#2a3040'), g, [x - w / 2 + 0.6 + i * 1.1, 1.1 + f * 1.4, z + 2.01]); }
      for (let f = 1; f < Math.floor(h / 1.4) - 1; f += 2) mesh(box(w, 0.08, 0.3), toon('#8a8e98'), g, [x, 0.75 + f * 1.4, z + 2.1]); };
    tower(0, -5, 9, 15, '#b8a890'); tower(-12, -9, 8, 19, '#a89a88'); tower(11, -8, 8, 13, '#c0b4a0');
    // hall d'entrée éclairé
    mesh(box(2.2, 2.4, 0.1), glow('#e8f0d8'), g, [0, 1.2, -2.94]); mesh(box(2.6, 0.2, 0.6), toon('#5a5e68'), g, [0, 2.5, -2.7]);
    textPanel(g, tr('BÂT. C', 'BLDG C'), 1.0, 0.3, { bg: '#1f3a8a', fg: '#fff', pos: [0, 2.85, -2.95], size: 0.8 });
    for (const x of [-6, 6]) { mesh(cyl(0.07, 0.09, 4.5, 10), toon('#3a3a44'), g, [x, 2.25, 0]); mesh(box(0.5, 0.15, 0.25), toon('#3a3a44'), g, [x + 0.2, 4.5, 0]); mesh(sph(0.18, 12, 10), glow('#ffb04a'), g, [x + 0.35, 4.4, 0]);
      mesh(new THREE.CircleGeometry(2.2, 24), basic('#ffb04a', { transparent: true, opacity: 0.18, depthWrite: false }), g, [x, 0.02, 0], [-Math.PI / 2, 0, 0]); }
    put(g, 'car', [-4, 0, 3.2], Math.PI / 2, '', 1); put(g, 'car', [4.5, 0, 3.4], -Math.PI / 2, '', 1);
    for (const x of [-9, 8]) put(g, 'pine', [x, 0, -1.5], 0, '', 1.3);
    const skyM = basic('#0e1640', { side: THREE.BackSide }); mesh(sph(60, 16, 10), skyM, g);
    for (let i = 0; i < 30; i++) mesh(sph(0.06, 4, 3), glow('#ffffff'), g, [Math.sin(i * 7) * 40, 22 + (i * 3) % 12, -30 + Math.cos(i * 5) * 8]);
    return { sky: [skyM], room: { w: 24, d: 14, h: 20 }, outdoor: true, slots: slots(0.8, 1.1), mood: 'night' };
  },
  // cage d'escalier de la cité : béton tagué, ascenseur « EN PANNE », numéro d'étage peint, néon qui grésille
  stairwell(g, v) {
    const floorN = v === 9 ? '9' : '1';
    const r = room(g, { w: 5, d: 4.5, h: 3, wall: '#9a9a94', floor: ['tiles', '#7a7672', '#6a6662'], ceiling: '#b8b8b2', windows: [], lamp: false });
    mesh(new THREE.PlaneGeometry(5, 3), toon('#ffffff', { map: tagTex(), cache: false }), g, [0, 1.5, -2.24]);
    // volée de marches qui monte vers la droite + rampe
    for (let i = 0; i < 10; i++) mesh(box(1.3, 0.18, 0.3), toon(i % 2 ? '#8a8680' : '#96928c'), g, [1.6, 0.09 + i * 0.18, 1.6 - i * 0.3]);
    mesh(box(1.3, 1.8, 3.0), toon('#7a7670'), g, [1.6, 0.0, 0.25], [0.54, 0, 0], [1, 0.01, 1]);
    for (let i = 0; i < 6; i++) mesh(box(0.03, 0.9, 0.03), toon('#3a4a5a'), g, [0.92, 0.45 + i * 0.36, 1.5 - i * 0.55]);
    mesh(box(0.05, 0.05, 3.4), toon('#d8302a'), g, [0.92, 1.25, 0.15], [0.54, 0, 0]);
    // ascenseur à gauche, scotch et pancarte « EN PANNE »
    mesh(box(1.3, 2.2, 0.08), toon('#8a9098'), g, [-1.4, 1.1, -2.2]); mesh(box(0.02, 2.1, 0.09), toon('#5a6068'), g, [-1.4, 1.1, -2.18]);
    mesh(box(1.5, 0.08, 0.02), toon('#f2c12e', { ov: false }), g, [-1.4, 1.3, -2.14], [0, 0, 0.5]); mesh(box(1.5, 0.08, 0.02), toon('#f2c12e', { ov: false }), g, [-1.4, 1.3, -2.13], [0, 0, -0.5]);
    textPanel(g, tr('EN PANNE', 'OUT OF ORDER'), 1.1, 0.55, { bg: '#ffffff', fg: '#d8302a', pos: [-1.4, 1.6, -2.11], size: 0.9 });
    mesh(box(0.12, 0.2, 0.04), toon('#3a3a44'), g, [-0.6, 1.2, -2.2]); mesh(sph(0.025, 8, 6), toon('#5a2020'), g, [-0.6, 1.22, -2.17]);
    // numéro d'étage peint en grand
    textPanel(g, floorN, 0.7, 0.9, { bg: '#e8c23a', fg: '#1a1a22', pos: [0.4, 2.1, -2.22], size: 1.2 });
    // néon et poubelle, boîtes aux lettres
    mesh(box(1.2, 0.05, 0.12), glow('#e8fff0'), g, [0, 2.97, 0]);
    put(g, 'trash_bag', [-2.1, 0, 0.6]);
    return { ...r, slots: slots(0.6, 0.8, { right: 1.0, far_right: 1.0 }), mood: 'gloomy' };
  },
  // palier de l'appartement de Julien : porte entrouverte (lumière chaude), plaque MOREL, paillasson, néon du couloir
  landing(g, v) {
    const r = room(g, { w: 6, d: 4.5, h: 2.8, wall: '#c8bea8', floor: ['tiles', '#a8a098', '#98908a'], ceiling: '#c8c4bc', windows: [], lamp: false });
    grime(g, r.room, 11);
    // embrasure et porte ouverte vers l'intérieur
    mesh(new THREE.PlaneGeometry(1.0, 2.1), glow('#ffcf8a'), g, [0, 1.05, -2.23]);
    for (const [x, y, w, h] of [[-0.56, 1.05, 0.12, 2.2], [0.56, 1.05, 0.12, 2.2], [0, 2.16, 1.24, 0.12]]) mesh(box(w, h, 0.1), toon('#6a5a48'), g, [x, y, -2.2]);
    const door = new THREE.Group(); door.position.set(0.5, 0, -2.2); door.rotation.y = -1.1;   // ouverte vers l'intérieur (ne cache pas les persos) g.add(door);
    mesh(box(0.98, 2.08, 0.06, 0.01), toon('#5a3a2a'), door, [-0.49, 1.04, 0]); mesh(sph(0.035, 10, 8), toon('#c8c8d0'), door, [-0.88, 1.0, 0.05]);
    mesh(new THREE.PlaneGeometry(1.2, 2.0), basic('#ffcf8a', { transparent: true, opacity: 0.22, depthWrite: false }), g, [0, 0.01, -1.2], [-Math.PI / 2, 0, 0]);
    textPanel(g, 'MOREL', 0.32, 0.1, { bg: '#e8d8a8', fg: '#1a1a22', pos: [0.85, 1.5, -2.23], size: 0.9 });
    textPanel(g, '94', 0.2, 0.16, { bg: '#2a2a30', fg: '#fff', pos: [0, 2.35, -2.23], size: 0.9 });
    mesh(box(0.9, 0.02, 0.5), toon('#6a4a2a'), g, [0, 0.01, -1.85]);
    // autres portes du couloir, compteur, néon
    for (const x of [-2.2, 2.2]) { mesh(box(0.95, 2.05, 0.06), toon('#4a5a6a'), g, [x, 1.03, -2.2]); mesh(sph(0.03, 8, 6), toon('#c8c8d0'), g, [x + 0.35, 1.0, -2.16]); }
    mesh(box(1.2, 0.05, 0.12), glow('#e8f4ff'), g, [0, 2.77, 0.4]);
    return { ...r, slots: { far_left: [-1.4, 0.4], left: [-0.6, 0.6], center: [0, -1.6], right: [0.9, 0.7], far_right: [1.7, 0.5] }, mood: 'gloomy' };
  },
  // salon de Julien en cartons : sapin allumé SANS cadeau, canapé bâché, dessins d'enfants, factures, fenêtre de nuit enneigée
  flat_moving(g, v) {
    const r = room(g, { w: 6.4, d: 5, h: 2.6, wall: '#c4cee0', wall2: '#b4bed4', floor: ['planks', '#9a8468', '#86704e'], ceiling: '#dde2ea', windows: [], lamp: false });
    // fenêtre de nuit (neige)
    mesh(new THREE.PlaneGeometry(1.4, 1.2), glow('#1a2a5a'), g, [-1.6, 1.5, -2.48]); for (let i = 0; i < 18; i++) mesh(sph(0.018, 4, 3), glow('#ffffff'), g, [-2.2 + (i * 0.37) % 1.2, 1.0 + (i * 0.29) % 1.0, -2.47]);
    for (const [x, y, w, h] of [[-1.6, 2.13, 1.5, 0.07], [-1.6, 0.88, 1.6, 0.09], [-2.33, 1.5, 0.07, 1.3], [-0.87, 1.5, 0.07, 1.3], [-1.6, 1.5, 0.05, 1.2]]) mesh(box(w, h, 0.06), toon('#f0f0ec'), g, [x, y, -2.46]);
    if (v !== 2) put(g, 'xmas_tree_bare', [1.8, 0, -1.6], 0, '', 0.95);   // v = 2 : sans le sapin du décor (gros plan sur le sapin)
    put(g, 'moving_boxes', [-2.4, 0, -1.2], 0.3);
    put(g, 'moving_boxes', [0.1, 0, -2.0], -0.1, '', 0.9);
    // canapé recouvert d'un drap blanc
    mesh(box(1.8, 0.5, 0.8, 0.15), toon('#eeeae2'), g, [-0.9, 0.25, 1.9]); mesh(box(1.8, 0.45, 0.22, 0.1), toon('#eeeae2'), g, [-0.9, 0.62, 2.25]);
    // dessins scotchés au mur, pile de factures rouges sur une petite table
    const draw = makeProp('tree_drawing'); draw.position.set(0.6, 1.5, -2.47); draw.rotation.x = Math.PI / 2; draw.scale.setScalar(0.9); g.add(draw);
    const draw2 = makeProp('kid_drawing'); draw2.position.set(1.15, 1.75, -2.47); draw2.rotation.set(Math.PI / 2, 0, 0.1); draw2.scale.setScalar(0.6); g.add(draw2);
    mesh(box(0.7, 0.05, 0.5, 0.02), toon('#7a5a3a'), g, [-2.4, 0.45, 0.6]); for (const [x, z] of [[-2.7, 0.4], [-2.1, 0.4], [-2.7, 0.8], [-2.1, 0.8]]) mesh(box(0.04, 0.44, 0.04), toon('#5a3a2a'), g, [x, 0.22, z]);
    for (let i = 0; i < 3; i++) { const l = makeProp('red_letter'); l.position.set(-2.4 + i * 0.05, 0.48 + i * 0.004, 0.6); l.rotation.y = i * 0.3; l.scale.setScalar(0.9); g.add(l); }
    put(g, 'bare_bulb', [0, 2.1, 0]);
    return { ...r, slots: slots(0.6, 0.9), surfaceY: 0.48, mood: 'gloomy' };
  },
};
export const SET_ALIASES_PATRON = { penthouse_dawn: 'penthouse', open_office_nadia: 'open_office', open_space: 'open_office', stairwell_top: 'stairwell', palier: 'landing', appartement_cartons: 'flat_moving', flat_moving_tree: 'flat_moving', cite_nuit: 'cite' };
export const ALIAS_VARIANT_PATRON = { penthouse_dawn: 1, open_office_nadia: 1, stairwell_top: 9, flat_moving_tree: 2 };
